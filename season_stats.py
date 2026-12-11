"""Season stat lines: what players and GMs can see about a season.

One line per player per season, in the same form whether the season was
played (read from history_app/data/history.json) or produced by the fast
emulator used in offseason_harness.py:

  pid, year, tier, team, games,
  offense, defense, overall          impact totals (Classic scoring, awards.py)
  offense_pg, defense_pg, overall_pg impact per game ABOVE the tier average
  tier_pct                           0-1 rank of overall_pg within the tier
                                     (1 = best); None under MIN_GAMES games

Impact is measured against the tier average each season, so a rule change
(2033's catch rule tripled catches) or a stronger tier doesn't distort it.
No ratings appear here: GMs and players never see them.
"""
import json
from collections import defaultdict

import numpy as np

from awards import DEFENSE_WEIGHTS, OFFENSE_WEIGHTS
from development import ATTRS

HISTORY_FILE = 'history_app/data/history.json'
MIN_GAMES = 40      # fewer games than this: too few to rank

# Emulator, fitted to 2033 (offseason_harness.py uses it, not the real season):
# per-game impact above the tier average rises with the gap between the
# player's ratings and the tier's average overall, plus noise that shrinks
# with games played. Offense follows Aim and Throw, defense Speed and Hands.
EMU = {
    'offense_slope': 0.0016, 'defense_slope': 0.0010,
    'offense_var': (0.0008, 0.68),   # residual variance = a + b / games
    'defense_var': (0.0006, 0.35),
    'resid_corr': 0.27,              # offense and defense luck move together
    'games_mean': 226, 'games_sd': 83, 'games_min': 20, 'games_max': 450,
}


def impact_from_counts(row):
    """(offense, defense) impact totals from a season's counting stats."""
    offense = (row['Hits'] * OFFENSE_WEIGHTS['Hit'] + row['Blocked'] * OFFENSE_WEIGHTS['Block']
               + row['Misses'] * OFFENSE_WEIGHTS['Miss'] + row['Caught'] * OFFENSE_WEIGHTS['Catch'])
    defense = (row['Catches'] * DEFENSE_WEIGHTS['Catch'] + row['Blocks'] * DEFENSE_WEIGHTS['Block']
               + row['Dodges'] * DEFENSE_WEIGHTS['Miss'] + row['HitA'] * DEFENSE_WEIGHTS['Hit'])
    return offense, defense


def add_tier_context(lines):
    """Fill in the per-game figures above the tier average and tier_pct for
    one season's lines ({pid: line} with totals and games), in place."""
    by_tier = defaultdict(list)
    for line in lines.values():
        by_tier[line['tier']].append(line)
    for tier_lines in by_tier.values():
        games = sum(l['games'] for l in tier_lines)
        for kind in ('offense', 'defense', 'overall'):
            avg = sum(l[kind] for l in tier_lines) / games if games else 0.0
            for l in tier_lines:
                l[kind + '_pg'] = l[kind] / l['games'] - avg if l['games'] else None
        ranked = sorted((l for l in tier_lines if l['games'] >= MIN_GAMES),
                        key=lambda l: l['overall_pg'])
        for l in tier_lines:
            l['tier_pct'] = None
        for i, l in enumerate(ranked):
            l['tier_pct'] = (i + 0.5) / len(ranked)
    return lines


def load_history_lines(path=HISTORY_FILE):
    """{year: {pid: line}} for every season with player stats (2031 on)."""
    with open(path) as f:
        rows = json.load(f)['player_seasons']
    seasons = defaultdict(dict)
    for row in rows:
        offense, defense = impact_from_counts(row)
        seasons[row['year']][row['id']] = {
            'pid': row['id'], 'year': row['year'], 'tier': row['tier'], 'team': row['team'],
            'games': row['GP'], 'offense': offense, 'defense': defense,
            'overall': offense + defense}
    for lines in seasons.values():
        add_tier_context(lines)
    return dict(seasons)


def emulate_season(players, year, rng, emu=EMU):
    """Season lines for players [{pid, tier, attrs}] from their true ratings,
    for the harness. Unsigned players (tier None) get no line."""
    tier_mean = defaultdict(list)
    for p in players:
        if p['tier'] is not None:
            tier_mean[p['tier']].append(sum(p['attrs'][a] for a in ATTRS) / 4)
    tier_mean = {t: np.mean(v) for t, v in tier_mean.items()}
    corr = emu['resid_corr']
    lines = {}
    for p in players:
        if p['tier'] is None:
            continue
        a = p['attrs']
        games = int(np.clip(rng.normal(emu['games_mean'], emu['games_sd']),
                            emu['games_min'], emu['games_max']))
        z1, z2 = rng.normal(size=2)
        z2 = corr * z1 + np.sqrt(1 - corr**2) * z2
        off_sd = np.sqrt(emu['offense_var'][0] + emu['offense_var'][1] / games)
        def_sd = np.sqrt(emu['defense_var'][0] + emu['defense_var'][1] / games)
        off_pg = emu['offense_slope'] * ((a['Aim'] + a['Throw']) / 2 - tier_mean[p['tier']]) + off_sd * z1
        def_pg = emu['defense_slope'] * ((a['Speed'] + a['Hands']) / 2 - tier_mean[p['tier']]) + def_sd * z2
        lines[p['pid']] = {'pid': p['pid'], 'year': year, 'tier': p['tier'], 'team': None,
                           'games': games, 'offense': off_pg * games,
                           'defense': def_pg * games, 'overall': (off_pg + def_pg) * games}
    return add_tier_context(lines)
