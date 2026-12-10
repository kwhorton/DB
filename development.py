"""Offseason player development: hidden traits and the yearly rating change.

See docs/offseason_design.md, section 3. Nothing here reads or writes files;
offseason_harness.py tests it, and the offseason pipeline will call it.

Every player has hidden traits, set once when they enter the league:
  ceiling     {attr: rating} that each attribute grows toward
  peak_shift  early (-) or late (+) bloomer, in seasons
and a visible background ('HS' or 'College').

Each offseason, for each attribute:
  change = growth + decline + tier_bonus + shared_noise + attr_noise + shock
  growth  = rate(e) * (ceiling - rating) below the ceiling, any age
            overshoot_pull * (ceiling - rating) above it (negative): the
            ceiling is the level a player settles around, so in-season gains
            beyond it only partly last
  e = career season - peak_shift
  decline = attribute aging once e passes that attribute's onset
The in-season weekly updates (player.update_players) are separate and unchanged.
"""
import math
from dataclasses import dataclass, field

import numpy as np

ATTRS = ('Aim', 'Speed', 'Throw', 'Hands')
TIERS = ('Tier 1', 'Tier 2', 'Tier 3', 'Tier 4')
UNSIGNED = None     # the "tier" of a player without a team

# Each tier's mean and spread of overall rating at the start of 2033: the
# levels the league should stay near (the drift report compares against these)
TIER_TARGETS = {'Tier 1': (366, 33), 'Tier 2': (272, 34),
                'Tier 3': (189, 25), 'Tier 4': (123, 22)}

# A typical rookie who makes a roster (2033's rookies averaged 134): the
# fixed reference for scouting grades (50 = this, 10 points = one ROOKIE_SD)
ROOKIE_MEAN, ROOKIE_SD = 137.5, 29.0


@dataclass
class DevParams:
    """All tunable numbers. The defaults are the design's starting values."""
    # Share of the gap to the ceiling closed each offseason, by effective
    # career season (interpolated; flat beyond either end). Late bloomers
    # (e below 2) start a little slower; growth ends at e = 12.
    rate_points: tuple = ((0, 0.14), (1, 0.16), (2, 0.18), (3, 0.18), (4, 0.17),
                          (5, 0.15), (6, 0.13), (7, 0.11), (8, 0.09), (9, 0.07),
                          (10, 0.05), (11, 0.03), (12, 0.0))
    # attr: (effective season decline starts, first year's drop)
    aging: dict = field(default_factory=lambda: {
        'Speed': (10, 3.0), 'Throw': (12, 2.0), 'Aim': (13, 2.0), 'Hands': (13, 2.0)})
    aging_step: float = 1.5          # extra drop for each season past onset
    overshoot_pull: float = 0.3      # share of the excess above the ceiling lost
    tier_bonus: dict = field(default_factory=lambda: {
        'Tier 1': 3.0, 'Tier 2': 2.0, 'Tier 3': 1.0, 'Tier 4': 0.0, UNSIGNED: -2.0})
    shared_noise: float = 9.0        # one draw per player, all attributes
    attr_noise: float = 3.0          # one draw per attribute
    breakout_p: float = 0.025
    breakout: tuple = (25.0, 40.0)
    collapse_p: float = 0.025
    collapse: tuple = (20.0, 35.0)
    floor: float = 75.0
    # Overall entry rating of a whole rookie class, as (share, mean, sd).
    # The class is bigger than the openings and teams sign the ones they
    # rate best, so the class starts below the rookies who make rosters.
    rookie_mix: tuple = ((0.88, 104, 20), (0.10, 155, 20), (0.02, 200, 20))
    # Rookie overall ceiling, as (percentile, rating) points. Tuned with
    # offseason_harness.py so the league keeps its 2033 shape: players settle
    # about 15-20 above their ceiling, because of in-season gains. The bottom
    # third mostly goes unsigned: teams' scouting screens them out.
    ceiling_points: tuple = ((0.0, 70), (0.30, 85), (0.37, 105), (0.475, 175),
                             (0.65, 290), (0.825, 385), (0.93, 405), (0.986, 425),
                             (1.0, 440))
    ceiling_entry_corr: float = 0.5  # better rookies tend to have higher ceilings
    ceiling_min_gap: float = -30.0   # a ceiling is never more than 30 below entry
    ceiling_attr_sd: float = 15.0    # each attribute's ceiling around the overall
    peak_shift_sd: float = 1.2
    peak_shift_max: float = 3.0
    college_share: float = 0.40
    college_peak_shift: float = -1.0  # college players bloom earlier


def career_season(pid, year):
    """Season number in `year` for a player whose ID ends in their start year
    (2 digits): a ...33 player is in season 1 in 2033 and season 2 in 2034."""
    return year - 2000 - int(str(pid)[-2:]) + 1


def overall(attrs):
    return sum(attrs[a] for a in ATTRS) / len(ATTRS)


def growth_rate(e, params):
    xs, ys = zip(*params.rate_points)
    return float(np.interp(e, xs, ys))


def aging_drop(attr, e, params):
    onset, first = params.aging[attr]
    return first + params.aging_step * (e - onset) if e >= onset else 0.0


def _norm_cdf(z):
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def _ceiling_at(p, params):
    ps, vals = zip(*params.ceiling_points)
    return float(np.interp(p, ps, vals))


def _ceiling_percentile(rating, params):
    ps, vals = zip(*params.ceiling_points)
    return float(np.interp(rating, vals, ps))


def _peak_shift(background, rng, params):
    shift = rng.normal(0, params.peak_shift_sd)
    if background == 'College':
        shift += params.college_peak_shift
    return float(np.clip(shift, -params.peak_shift_max, params.peak_shift_max))


def rookie_entry_rating(rng, params=DevParams()):
    """One rookie's true overall rating at entry, from params.rookie_mix."""
    weights = [w for w, _, _ in params.rookie_mix]
    _, mean, sd = params.rookie_mix[rng.choice(len(params.rookie_mix), p=weights)]
    return float(rng.normal(mean, sd))


def rookie_mix_stats(params):
    """(mean, sd) of the rookie entry rating mixture."""
    mean = sum(w * m for w, m, _ in params.rookie_mix)
    var = sum(w * (sd**2 + m**2) for w, m, sd in params.rookie_mix) - mean**2
    return mean, math.sqrt(var)


def rookie_traits(entry_attrs, rng, params=DevParams(), background=None):
    """Hidden traits for a new player, given their entry attributes.
    The overall ceiling is drawn from params.ceiling_points, correlated with
    the entry rating; each attribute's ceiling keeps half of that attribute's
    lean at entry, plus its own noise."""
    if background is None:
        background = 'College' if rng.random() < params.college_share else 'HS'
    entry = overall(entry_attrs)
    rho = params.ceiling_entry_corr
    mix_mean, mix_sd = rookie_mix_stats(params)
    z = rho * (entry - mix_mean) / mix_sd + math.sqrt(1 - rho**2) * rng.normal()
    ceiling = max(_ceiling_at(_norm_cdf(z), params), entry + params.ceiling_min_gap)
    return {
        'background': background,
        'peak_shift': _peak_shift(background, rng, params),
        'ceiling': {a: round(ceiling + 0.5 * (entry_attrs[a] - entry)
                             + rng.normal(0, params.ceiling_attr_sd), 1)
                    for a in ATTRS},
    }


def existing_player_traits(attrs, season, rng, params=DevParams()):
    """Hidden traits for a player already in the league, drawn once.
    A player still growing gets an overall ceiling drawn from the rookie
    ceiling distribution above their current rating; a player whose growth
    years are over (effective season 10+) gets their current ratings."""
    background = 'College' if rng.random() < params.college_share else 'HS'
    peak_shift = _peak_shift(background, rng, params)
    r = overall(attrs)
    if season - peak_shift >= 10:
        gap = 0.0
    else:
        p = _ceiling_percentile(r, params)
        gap = max(0.0, _ceiling_at(p + (1 - p) * rng.random(), params) - r)
    return {
        'background': background,
        'peak_shift': peak_shift,
        'ceiling': {a: round(attrs[a] + gap + (rng.normal(0, 8) if gap else 0.0), 1)
                    for a in ATTRS},
    }


def offseason_change(attrs, traits, season, tier, rng, params=DevParams()):
    """One player's offseason. `season` is the career season about to be
    played, `tier` the tier they'll play in (UNSIGNED if none).
    Returns (new attrs, detail), where detail records each part of the change."""
    e = season - traits['peak_shift']
    rate = growth_rate(e, params)
    bonus = params.tier_bonus[tier]
    shared = rng.normal(0, params.shared_noise)
    shock, u = 0.0, rng.random()
    if u < params.breakout_p:
        shock = rng.uniform(*params.breakout)
    elif u < params.breakout_p + params.collapse_p:
        shock = -rng.uniform(*params.collapse)

    new, parts = {}, {}
    for a in ATTRS:
        gap = traits['ceiling'][a] - attrs[a]
        growth = (rate if gap > 0 else params.overshoot_pull) * gap
        decline = -aging_drop(a, e, params)
        noise = rng.normal(0, params.attr_noise)
        new[a] = round(max(params.floor, attrs[a] + growth + decline + bonus
                           + shared + noise + shock), 1)
        parts[a] = {'growth': growth, 'decline': decline, 'noise': noise}
    detail = {'season': season, 'tier': tier, 'bonus': bonus, 'shared': shared,
              'shock': shock, 'attrs': parts,
              'change': overall(new) - overall(attrs)}
    return new, detail


def drift_report(ratings_by_tier, tolerance=10):
    """Compare each tier's overall ratings with TIER_TARGETS.
    ratings_by_tier: {tier: [overall rating, ...]}. Returns one row per tier;
    'flag' is set when the mean or spread is more than `tolerance` off."""
    rows = []
    for tier in TIERS:
        vals = np.asarray(ratings_by_tier.get(tier, []), dtype=float)
        if not len(vals):
            continue
        t_mean, t_sd = TIER_TARGETS[tier]
        mean, sd = vals.mean(), vals.std()
        rows.append({'tier': tier, 'mean': round(mean, 1), 'target_mean': t_mean,
                     'sd': round(sd, 1), 'target_sd': t_sd,
                     'min': round(vals.min(), 1), 'max': round(vals.max(), 1),
                     'flag': abs(mean - t_mean) > tolerance or abs(sd - t_sd) > tolerance})
    return rows
