#!/usr/bin/env python3
"""Scouting reports on rookies (docs/offseason_design.md, section 7).

A report grades a player on the 20-80 scouting scale, in steps of 5:
  current   ability now: 50 = a typical rookie, each 10 points = one
            standard deviation of rookie entry ratings (about 29)
  upside    how good they could become: 50 = the median rookie ceiling,
            each 10 points = one standard deviation of ceiling percentile
  attrs     a current grade for each of Aim, Speed, Throw, Hands
  text      a short line, built from the grades
Grades are the only scouting information a GM gets; ratings stay hidden.

Every report is wrong in two ways:
  hype   one error per player that every team shares (a player can be
         overhyped or under the radar); it fades as years pass
  team   each team's own error, smaller for a team that scouts well
         (skill 0-1; GMs will carry this, section 6.2)

  python scouting.py     a sample rookie class: the consensus (average)
                         report for each player next to the truth
"""
import math
from dataclasses import dataclass

import numpy as np
from statistics import NormalDist

from development import (ATTRS, ROOKIE_MEAN, ROOKIE_SD, DevParams,
                         _ceiling_percentile, overall)

_NORMAL = NormalDist()


@dataclass
class ScoutParams:
    # Errors in rating points: (hype sd, team sd at skill 1, team sd at skill 0)
    current: tuple = (15.0, 10.0, 25.0)
    upside: tuple = (75.0, 50.0, 110.0)
    attr: tuple = (12.0, 12.0, 28.0)
    hype_fade: float = 0.6          # hype left after each year in the league


def draw_hype(rng, params=ScoutParams()):
    """A player's shared scouting error, drawn once when they enter."""
    return {'current': rng.normal(0, params.current[0]),
            'upside': rng.normal(0, params.upside[0]),
            'attrs': {a: rng.normal(0, params.attr[0]) for a in ATTRS}}


def _grade(z):
    return int(min(80, max(20, 5 * round((50 + 10 * z) / 5))))


def current_grade(rating):
    return _grade((rating - ROOKIE_MEAN) / ROOKIE_SD)


def upside_grade(ceiling, dev=DevParams()):
    p = min(0.999, max(0.001, _ceiling_percentile(ceiling, dev)))
    return _grade(_NORMAL.inv_cdf(p))


def _team_sd(spec, skill):
    _, best, worst = spec
    return worst + (best - worst) * skill


PHRASES = {   # attribute: (strength, weakness)
    'Aim': ('pinpoint aim', 'scattershot aim'),
    'Speed': ('quick feet', 'heavy feet'),
    'Throw': ('live arm', 'soft arm'),
    'Hands': ('soft hands', 'stone hands'),
}


def report_text(current, upside, attrs, background):
    best = max(ATTRS, key=lambda a: attrs[a])
    worst = min(ATTRS, key=lambda a: attrs[a])
    parts = []
    if attrs[best] >= 55 or attrs[best] - attrs[worst] >= 10:
        parts.append(PHRASES[best][0])
    if attrs[worst] <= 40 or attrs[best] - attrs[worst] >= 10:
        parts.append(PHRASES[worst][1])
    if upside >= 65:
        parts.append('star upside')
    elif upside >= 55:
        parts.append('room to grow')
    elif upside <= 35:
        parts.append('limited ceiling')
    if current >= 60:
        parts.append('ready now')
    elif current <= 35:
        parts.append('raw')
    if background == 'College' and current >= 50:
        parts.append('college-polished')
    elif background == 'HS' and upside >= 55 and current < 50:
        parts.append('high-school project')
    text = ', '.join(parts) or 'no standout tools'
    return text[0].upper() + text[1:]


def scout(player, team, skill, rng, years=0, params=ScoutParams(), dev=DevParams()):
    """One team's report on a player (a rookies.make_rookie dict).
    years: seasons since the player entered (re-scouting an unsigned player);
    the shared hype fades by hype_fade each year."""
    fade = params.hype_fade ** years
    hype = player['hype']
    true_ceiling = overall(player['traits']['ceiling'])
    cur = current_grade(overall(player['attrs']) + fade * hype['current']
                        + rng.normal(0, _team_sd(params.current, skill)))
    ups = upside_grade(true_ceiling + fade * hype['upside']
                       + rng.normal(0, _team_sd(params.upside, skill)), dev)
    attrs = {a: current_grade(player['attrs'][a] + fade * hype['attrs'][a]
                              + rng.normal(0, _team_sd(params.attr, skill)))
             for a in ATTRS}
    return {'pid': player['pid'], 'team': team, 'current': cur, 'upside': ups,
            'attrs': attrs, 'text': report_text(cur, ups, attrs, player['background'])}


def scout_grades(players, skills, rng, year, params=ScoutParams(), dev=DevParams()):
    """Every team's current and upside grades for every player, as two
    (teams x players) arrays: the same model as scout(), vectorized and
    without attribute grades or text. skills: each team's scouting skill."""
    skills = np.asarray(skills, dtype=float)[:, None]
    fade = np.array([params.hype_fade ** (year - p['entry']) for p in players])[None]
    cur_true = np.array([overall(p['attrs']) for p in players])[None]
    ceil_true = np.array([overall(p['traits']['ceiling']) for p in players])[None]
    hype_cur = np.array([p['hype']['current'] for p in players])[None]
    hype_ups = np.array([p['hype']['upside'] for p in players])[None]
    shape = (len(skills), len(players))

    def team_sd(spec):
        _, best, worst = spec
        return worst + (best - worst) * skills

    cur = cur_true + fade * hype_cur + rng.normal(size=shape) * team_sd(params.current)
    ups = ceil_true + fade * hype_ups + rng.normal(size=shape) * team_sd(params.upside)
    cur_g = (cur - ROOKIE_MEAN) / ROOKIE_SD
    ps, vals = zip(*dev.ceiling_points)
    pct = np.clip(np.interp(ups, vals, ps), 0.001, 0.999)
    ups_g = np.array([_NORMAL.inv_cdf(x) for x in pct.ravel()]).reshape(shape)

    def grade(z):
        return np.clip(5 * np.round((50 + 10 * z) / 5), 20, 80)

    return grade(cur_g), grade(ups_g)


def consensus(reports, background):
    """The average of every team's report on one player (what the app shows)."""
    n = len(reports)
    cur = round(sum(r['current'] for r in reports) / n)
    ups = round(sum(r['upside'] for r in reports) / n)
    attrs = {a: round(sum(r['attrs'][a] for r in reports) / n) for a in ATTRS}
    return {'pid': reports[0]['pid'], 'team': None, 'current': cur, 'upside': ups,
            'attrs': attrs, 'text': report_text(cur, ups, attrs, background)}


def main():
    import numpy as np

    from rookies import make_class

    rng = np.random.default_rng(2034)
    rookies = make_class(2034, 80, rng, set())
    skills = rng.uniform(0, 1, 128)       # one scouting skill per team until GMs exist
    rows = []
    for p in rookies:
        reports = [scout(p, t, skills[t], rng) for t in range(len(skills))]
        c = consensus(reports, p['background'])
        spread = np.std([r['upside'] for r in reports])
        rows.append((p, c, spread))
    rows.sort(key=lambda r: -(r[1]['current'] + r[1]['upside']))

    print('Sample 2034 rookie class: consensus of 128 team reports vs. the truth\n')
    print(f'{"ID":<9} {"Bkgd":<7} {"Cur":>3} {"Up":>3} {"(spread)":>8}  '
          f'{"true now":>8} {"true ceil":>9}  Report')
    for p, c, spread in rows[:15] + rows[-5:]:
        print(f'{p["pid"]:<9} {p["background"]:<7} {c["current"]:>3} {c["upside"]:>3} '
              f'{spread:>8.1f}  {overall(p["attrs"]):>8.0f} '
              f'{overall(p["traits"]["ceiling"]):>9.0f}  {c["text"]}')
        if p is rows[14][0]:
            print('  ...')
    cur = [r[1]['current'] for r in rows]
    ups = [r[1]['upside'] for r in rows]
    print(f'\nConsensus vs. truth (correlation): current {np.corrcoef(cur, [overall(r[0]["attrs"]) for r in rows])[0, 1]:.2f}, '
          f'upside {np.corrcoef(ups, [overall(r[0]["traits"]["ceiling"]) for r in rows])[0, 1]:.2f}')
    one = [scout(r[0], 0, 0.5, rng) for r in rows]
    print(f'One average team vs. truth:      current {np.corrcoef([o["current"] for o in one], [overall(r[0]["attrs"]) for r in rows])[0, 1]:.2f}, '
          f'upside {np.corrcoef([o["upside"] for o in one], [overall(r[0]["traits"]["ceiling"]) for r in rows])[0, 1]:.2f}')


if __name__ == '__main__':
    main()
