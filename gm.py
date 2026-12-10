"""General managers: philosophy, how they value players, and cuts
(docs/offseason_design.md, sections 6 and 8).

A GM never sees ratings. A player's value comes from:
  stats      the last 3 seasons' impact per game above the tier average
             (season_stats.py), converted to a common scale with the GM's own
             guess at how the tiers compare, and pulled toward the average for
             thin samples
  scouting   the GM's own reports, for players with no stats yet
  aging      the GM's belief about how players change with age
  philosophy horizon, risk appetite, loyalty, offense/defense emphasis
Values are in "rating-equivalent" points, so stats, reports and tiers compare
directly; they are the GM's estimate, often wrong.

Everything is vectorized: value_matrix() values every player for every GM at
once, as a (GMs x players) array.
"""
from dataclasses import dataclass, field
from statistics import NormalDist

import numpy as np

from development import ROOKIE_MEAN, ROOKIE_SD, TIER_TARGETS, TIERS, DevParams

TRAITS = ('horizon', 'trust_stats', 'offense_weight', 'patience', 'loyalty',
          'risk', 'skill', 'scouting')

_NORMAL = NormalDist()

# What everyone in the league believes about aging: the average change from
# one season to the next (offseason plus in-season), by the career season
# about to be played. Each GM scales it by their own bias.
# (Measured in offseason_harness.py runs: players still in the league.)
PUBLIC_AGING = {1: 0, 2: 27, 3: 22, 4: 18, 5: 15, 6: 12, 7: 11, 8: 10, 9: 8, 10: 7,
                11: 5, 12: 3, 13: 1, 14: 0, 15: -2, 16: -2}
AGING_LATE = -3             # season 17 and later


@dataclass
class GMParams:
    # Common rule of thumb for each tier's level, and each GM's error on it
    # (2033's tier averages: the levels the league is tuned to hold, so the
    # rule of thumb stays right as long as the league does)
    public_tier_offsets: tuple = tuple(float(TIER_TARGETS[t][0]) for t in TIERS)
    tier_bias_sd: float = 25.0       # at skill 0 (none at skill 1)
    # Converting impact per game above the tier average into rating points:
    # the league's rule of thumb (it matches season_stats.EMU)
    offense_slope: float = 0.0016
    defense_slope: float = 0.0010
    recency: tuple = (1.0, 0.6, 0.35)   # weight of last season, the one before, ...
    prior_sd: float = 30.0           # spread of true level within a tier
    k_games: float = 150.0           # games' worth of trust in the tier average
    k_error_sd: float = 0.7          # GM's error on k, log scale, at skill 0
    aging_bias_sd: float = 0.3       # GM's error on PUBLIC_AGING, as a share, at skill 0
    judgment_sd: float = 25.0        # misjudging each player, at skill 0 (none at skill 1)
    # Scouting reports -> rating points
    report_trust_cut: float = 0.4    # a GM who fully trusts stats discounts reports by this
    rookie_growth_3y: float = 0.45   # share of the gap to the upside closed in 3 seasons
    in_season: float = 6.0
    # Philosophy
    risk_scale: float = 0.5          # value per point of uncertainty, at risk 0 or 1
    loyalty_per_season: float = 2.0
    loyalty_max_seasons: int = 6
    cut_threshold: float = 8.0       # extra cuts: a realistic signing must beat the player by this
    max_cuts: int = 3
    min_cuts: int = 1
    floor_search: int = 4            # the required cut comes from the weakest this many
    # Where in its own ranking of available players a GM expects its n-th
    # signing to come from: base + per_tier x tier index + step x n
    realistic_base: int = 8
    realistic_per_tier: int = 40
    realistic_step: int = 10


@dataclass
class GM:
    team: str
    hired: int
    traits: dict
    name: str = None
    tier_offsets: np.ndarray = None     # this GM's belief about each tier's level
    k: float = None                     # games' worth of trust in the tier average
    aging_scale: float = 1.0
    record: list = field(default_factory=list)


def make_gm(team, year, rng, params=GMParams(), name=None):
    """A new GM with traits drawn at random (all 0-1; offense_weight 0.3-0.7)."""
    traits = {t: float(rng.random()) for t in TRAITS}
    traits['offense_weight'] = 0.3 + 0.4 * traits['offense_weight']
    miss = 1 - traits['skill']
    offsets = np.array(params.public_tier_offsets) + rng.normal(0, params.tier_bias_sd * miss, 4)
    k = params.k_games * 2 ** (2 * (traits['patience'] - 0.5)) \
        * np.exp(rng.normal(0, params.k_error_sd * miss))
    return GM(team=team, hired=year, traits=traits, name=name,
              tier_offsets=np.sort(offsets)[::-1], k=float(k),
              aging_scale=float(1 + rng.normal(0, params.aging_bias_sd * miss)))


def public_aging(seasons):
    seasons = np.asarray(seasons)
    table = np.array([PUBLIC_AGING.get(s, AGING_LATE if s > 16 else 0) for s in range(0, 41)])
    return table[np.clip(seasons, 0, 40)]


def build_features(players, year, lines_by_year, tier_index=None):
    """Arrays describing what GMs can see about `players` (a list of dicts with
    pid and entry), for valuing them in the offseason before `year`.
    lines_by_year: {season year: {pid: stat line}}; the 3 seasons before
    `year` are used."""
    tier_index = tier_index or {t: i for i, t in enumerate(TIERS)}
    n = len(players)
    tier = np.full((n, 3), -1)
    games = np.zeros((n, 3))
    off = np.zeros((n, 3))
    dfn = np.zeros((n, 3))
    for i, p in enumerate(players):
        for j in range(3):
            line = lines_by_year.get(year - 1 - j, {}).get(p['pid'])
            if line and line['games'] and line['offense_pg'] is not None:
                tier[i, j] = tier_index[line['tier']]
                games[i, j] = line['games']
                off[i, j] = line['offense_pg']
                dfn[i, j] = line['defense_pg']
    has = games.sum(axis=1) > 0
    last = np.argmax(games > 0, axis=1)          # most recent slot with stats
    prior = np.where(has, tier[np.arange(n), last], -1)
    season_next = np.array([year - p['entry'] + 1 for p in players])
    return {'tier': tier, 'games': games, 'off': off, 'def': dfn, 'has_stats': has,
            'prior_tier': prior, 'season_next': season_next}


def value_matrix(gms, feats, report_cur=None, report_ups=None, params=GMParams(),
                 dev=DevParams(), rng=None):
    """Every GM's value for every player, and the parts behind it.
    report_cur / report_ups: (GMs x players) scouting grades, NaN where a GM
    has no report (only players without stats need one). With rng, each GM
    also misjudges each player a little (less for a skilled GM).
    Returns a dict of (GMs x players) arrays: value, next (expected level next
    season), proj3 (in three seasons) and sd (how unsure the GM is)."""
    G, N = len(gms), len(feats['season_next'])
    tr = {t: np.array([g.traits[t] for g in gms])[:, None] for t in TRAITS}
    offsets = np.stack([g.tier_offsets for g in gms])            # (G, 4)
    k = np.array([g.k for g in gms])[:, None]
    aging = np.array([g.aging_scale for g in gms])[:, None]

    # --- players with stats
    ow = tr['offense_weight'][:, :, None]
    level = (offsets[:, np.clip(feats['tier'], 0, 3)]            # (G, N, 3)
             + ow * feats['off'][None] / params.offense_slope
             + (1 - ow) * feats['def'][None] / params.defense_slope)
    w = feats['games'] * np.array(params.recency)[None, :]       # (N, 3)
    prior = offsets[:, np.clip(feats['prior_tier'], 0, 3)]       # (G, N)
    wsum = w.sum(axis=1)[None]                                   # (1, N)
    est = prior + (w[None] * (level - prior[:, :, None])).sum(axis=2) / (wsum + k)
    s = feats['season_next'][None]
    stat_next = est + aging * public_aging(s)
    stat_proj3 = stat_next + aging * (public_aging(s + 1) + public_aging(s + 2))
    stat_sd = params.prior_sd * np.sqrt(k / (wsum + k))

    # --- players known only from scouting reports
    if report_cur is None:
        report_cur = np.full((G, N), np.nan)
        report_ups = np.full((G, N), np.nan)
    shrink = 1 - params.report_trust_cut * tr['trust_stats']
    cur = ROOKIE_MEAN + shrink * (report_cur - 50) / 10 * ROOKIE_SD
    pct = np.clip(np.vectorize(_NORMAL.cdf)(np.nan_to_num((report_ups - 50) / 10)), 0.001, 0.999)
    ps, vals = zip(*dev.ceiling_points)
    median_ceiling = np.interp(0.5, ps, vals)
    ceiling = median_ceiling + shrink * (np.interp(pct, ps, vals) - median_ceiling)
    gap = np.maximum(0.0, ceiling - cur)
    rep_next = cur + params.in_season / 2
    rep_proj3 = rep_next + params.rookie_growth_3y * gap + 2 * params.in_season
    rep_sd = 15 + 0.3 * gap

    use_stats = np.broadcast_to(feats['has_stats'][None], (G, N))
    nxt = np.where(use_stats, stat_next, rep_next)
    proj3 = np.where(use_stats, stat_proj3, rep_proj3)
    sd = np.where(use_stats, stat_sd, rep_sd)
    h = tr['horizon']
    value = (1 - 0.5 * h) * nxt + 0.5 * h * proj3 + (tr['risk'] - 0.5) * params.risk_scale * sd
    if rng is not None:
        value = value + rng.normal(size=(G, N)) * params.judgment_sd * (1 - tr['skill'])
    return {'value': value, 'next': nxt, 'proj3': proj3, 'sd': sd}


def loyalty_bonus(gm, seasons_with_team, params=GMParams()):
    return gm.traits['loyalty'] * min(seasons_with_team, params.loyalty_max_seasons) \
        * params.loyalty_per_season


def realistic_value(gm, tier_idx, n, available_values, params=GMParams()):
    """The value of the player this GM expects to land with its n-th opening
    (n = 0, 1, ...), given its own values for the available players."""
    ranked = np.sort(available_values)[::-1]
    if not len(ranked):
        return -np.inf
    pos = params.realistic_base + params.realistic_per_tier * tier_idx + params.realistic_step * n
    return ranked[min(pos, len(ranked) - 1)]


def choose_cuts(gm, tier_idx, roster_values, tenure, available_values, openings,
                params=GMParams(), locked=None, rng=None, release_p=0.0, refused=None):
    """Indices into the roster to cut, with a reason for each.
    roster_values: this GM's values for its players; tenure: seasons with the
    team; available_values: this GM's values for the players it knows are
    available (rookies and the unsigned pool); openings: retirements so far.
    Always cuts the lowest (after loyalty), then up to max_cuts in all while
    a realistic signing beats the next-weakest by cut_threshold.

    Contracts (contracts.py): locked[i] is True for a player under contract.
    The GM asks them for a release instead; they agree with chance release_p
    (drawn from rng), and if they say no the GM moves on to the next player
    (appending the refusal to `refused`). The one required cut goes to the
    weakest player the GM can release among the weaker half of the roster
    (floor_search); if there is none, there is no required cut."""
    adj = np.array([v + loyalty_bonus(gm, t, params) for v, t in zip(roster_values, tenure)])
    order = list(np.argsort(adj))
    locked = [False] * len(order) if locked is None else list(locked)
    floor_pool = set(order[:params.floor_search])
    cuts = []
    for i in order:
        if len(cuts) >= params.max_cuts:
            break
        if cuts:
            margin = realistic_value(gm, tier_idx, openings + len(cuts), available_values, params) - adj[i]
            if margin <= params.cut_threshold:
                break
            reason = f'expects a better signing (by {margin:.0f})'
        elif i in floor_pool:
            reason = ('lowest value on the roster' if i == order[0]
                      else 'lowest value among players the GM could release')
        else:
            break
        if locked[i]:
            if rng is not None and rng.random() < release_p:
                cuts.append((i, 'released by mutual agreement'))
            elif refused is not None:
                refused.append(i)
            continue
        cuts.append((i, reason))
    return cuts
