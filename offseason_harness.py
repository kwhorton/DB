#!/usr/bin/env python3
"""Test harness for the offseason (docs/offseason_design.md, section 9).

Starts from the real league at the end of 2033 (season_all_tiers.pkl) and
never writes any file.

  python offseason_harness.py check
      One offseason, 2033 -> 2034: the average change and spread by career
      season, next to what the real 2032 -> 2033 offseason did.

  python offseason_harness.py run [--years 20] [--seeds 3]
      Many seasons in a row: retirements, a rookie class to replace them,
      development, and +6 in-season growth each year. Prints each tier's
      level and spread over time and the career figures.

Build step 1 stand-ins, to be replaced by the real steps as they're built:
  - tiers are filled by true rating (best 256 in Tier 1, and so on), as if
    every GM saw ratings perfectly; GMs, cuts and signings come in step 3
  - retirement uses the design's base chances, with the "bad season" and
    "bottom quarter" modifiers judged from true ratings instead of stats
  - the in-season weekly updates are approximated as +6 a season per player
"""
import argparse
import ast
import pickle
from collections import defaultdict

import numpy as np

from development import (ATTRS, TIERS, DevParams, career_season, drift_report,
                         existing_player_traits, offseason_change, overall,
                         rookie_entry_rating, rookie_traits)

START_YEAR = 2033
TIER_SIZE = 256

# The real 2032 -> 2033 offseason, by the career season being entered
OBSERVED = {2: (21.5, 14.4), 3: (14.5, 14.5), 4: (10.8, 13.6), 5: (4.4, 12.4),
            6: (5.1, 13.4), 7: (1.0, 10.9), 8: (0.8, 14.4), 9: (1.6, 12.8),
            10: (-0.7, 14.0), 11: (-0.5, 16.3), 12: (1.5, 14.6), 13: (-5.2, 12.5),
            14: (-6.2, 16.6), 15: (-10.0, 13.9)}

# Whole-league overall rating at the start of 2033, by percentile
LEAGUE_PCTS = (10, 25, 50, 75, 90, 98)
LEAGUE_2033 = (116, 153, 223, 320, 375, 414)

# Retirement base chance by career season (design section 5.1)
RETIRE_BASE = ((8, 0.01), (11, 0.03), (12, 0.08), (13, 0.15), (14, 0.25), (15, 0.40))
RETIRE_LATE = 0.60

# In-season growth in 2033: about +6 per player, spread 2.6
IN_SEASON_MEAN, IN_SEASON_SD, IN_SEASON_ATTR_SD = 6.0, 2.6, 1.5


def load_end_of_2033(path='season_all_tiers.pkl'):
    """[{pid, entry, tier, attrs}] for every player, ratings at season's end."""
    import player, team, match, tourney  # noqa: F401  (classes for unpickling)
    with open(path, 'rb') as f:
        data = pickle.load(f)
    players = []
    for tier, tier_data in data.items():
        for t in tier_data['teams']:
            for p in t.players:
                players.append({
                    'pid': p.pid,
                    'entry': 2000 + int(p.pid[-2:]),
                    'tier': tier,
                    'attrs': {'Aim': p.aimmax, 'Speed': p.speedmax,
                              'Throw': p.throwmax, 'Hands': p.handsmax}})
    return players


def season_of(p, year):
    return year - p['entry'] + 1


def retire_chance(season, params_bad, params_bottom):
    for last, chance in RETIRE_BASE:
        if season <= last:
            break
    else:
        chance = RETIRE_LATE
    return min(1.0, chance * (1.5 if params_bad else 1) * (1.5 if params_bottom else 1))


def make_rookie(year, n, rng, params):
    entry = rookie_entry_rating(rng)
    attrs = {a: round(max(params.floor, entry + rng.normal(0, 8)), 1) for a in ATTRS}
    return {'pid': f'R{n:05d}{year % 100:02d}', 'entry': year, 'tier': None,
            'attrs': attrs, 'traits': rookie_traits(attrs, rng, params),
            'last_overall': None}


def assign_tiers(players):
    """Stand-in for GMs: the best 256 by true rating in Tier 1, and so on."""
    ranked = sorted(players, key=lambda p: -overall(p['attrs']))
    for i, p in enumerate(ranked):
        p['tier'] = TIERS[min(i // TIER_SIZE, len(TIERS) - 1)]


def in_season(p, rng):
    shared = rng.normal(IN_SEASON_MEAN, IN_SEASON_SD)
    for a in ATTRS:
        p['attrs'][a] = round(p['attrs'][a] + shared + rng.normal(0, IN_SEASON_ATTR_SD), 1)


# ---------------------------------------------------------------- check

def check(params, seeds):
    base = load_end_of_2033()
    year = START_YEAR + 1
    changes = defaultdict(list)
    spreads = []
    for seed in range(seeds):
        rng = np.random.default_rng(seed)
        for p in base:
            season = season_of(p, year)
            traits = existing_player_traits(p['attrs'], season, rng, params)
            new, detail = offseason_change(p['attrs'], traits, season, p['tier'], rng, params)
            changes[min(season, 16)].append(detail['change'])
            moves = [new[a] - p['attrs'][a] for a in ATTRS]
            spreads.append(max(moves) - min(moves))
    print(f'One offseason, {START_YEAR} -> {year} ({seeds} seeds), '
          f'next to the real 2032 -> 2033 offseason\n')
    print(f'{"Season":>7} {"n":>5} {"mean":>7} {"sd":>6}   {"real mean":>9} {"real sd":>7}')
    for s in sorted(changes):
        v = np.array(changes[s])
        real = OBSERVED.get(s)
        label = f'{s}+' if s == 16 else str(s)
        real_txt = f'{real[0]:>9.1f} {real[1]:>7.1f}' if real else f'{"":>9} {"":>7}'
        print(f'{label:>7} {len(v) // seeds:>5} {v.mean():>7.1f} {v.std():>6.1f}   {real_txt}')
    all_v = np.concatenate([np.array(v) for v in changes.values()])
    print(f'\nAll players: sd of overall change {all_v.std():.1f} '
          f'(real: about 14); spread between attributes {np.mean(spreads):.1f} (real: 6.2)')


# ---------------------------------------------------------------- run

def run(params, years, seeds, verbose):
    summaries = []
    for seed in range(seeds):
        rng = np.random.default_rng(seed)
        players = load_end_of_2033()
        for p in players:
            p['traits'] = existing_player_traits(p['attrs'], season_of(p, START_YEAR + 1), rng, params)
            p['last_overall'] = None
        retired_careers, rookie_n = [], 0
        cohort_peak = defaultdict(list)   # entry year -> peak overall
        peak = {p['pid']: overall(p['attrs']) for p in players}
        rows = []

        for year in range(START_YEAR + 1, START_YEAR + 1 + years):
            # Retirements, judged on the season just played
            cutoff = {t: np.percentile([overall(p['attrs']) for p in players if p['tier'] == t], 25)
                      for t in TIERS}
            stay = []
            for p in players:
                now = overall(p['attrs'])
                bad = p['last_overall'] is not None and now < p['last_overall']
                bottom = now < cutoff[p['tier']]
                if rng.random() < retire_chance(season_of(p, year - 1), bad, bottom):
                    retired_careers.append(season_of(p, year - 1))
                    if p['entry'] > START_YEAR:
                        cohort_peak[p['entry']].append(peak[p['pid']])
                else:
                    stay.append(p)
            n_retired = len(players) - len(stay)
            players = stay

            # Rookie class fills the league back to 1024
            for _ in range(TIER_SIZE * len(TIERS) - len(players)):
                rookie_n += 1
                r = make_rookie(year, rookie_n, rng, params)
                peak[r['pid']] = overall(r['attrs'])
                players.append(r)

            assign_tiers(players)
            changes = []
            for p in players:
                p['last_overall'] = overall(p['attrs'])
                season = season_of(p, year)
                if season > 1:   # rookies arrive with their entry ratings
                    p['attrs'], detail = offseason_change(
                        p['attrs'], p['traits'], season, p['tier'], rng, params)
                    changes.append(detail['change'])
                in_season(p, rng)
                peak[p['pid']] = max(peak[p['pid']], overall(p['attrs']))
            assign_tiers(players)

            by_tier = defaultdict(list)
            for p in players:
                by_tier[p['tier']].append(overall(p['attrs']))
            age = {t: np.mean([season_of(p, year) for p in players if p['tier'] == t]) for t in TIERS}
            league = np.percentile([overall(p['attrs']) for p in players], LEAGUE_PCTS)
            rows.append({'year': year, 'drift': drift_report(by_tier), 'age': age, 'league': league,
                         'retired': n_retired, 'change_sd': np.std(changes)})

        for p in players:   # still active: count the peak so far
            if p['entry'] > START_YEAR:
                cohort_peak[p['entry']].append(peak[p['pid']])
        summaries.append({'rows': rows, 'careers': retired_careers, 'cohort_peak': cohort_peak})

        if verbose or seed == 0:
            print_run(seed, rows)

    print_summary(summaries, years)


def print_run(seed, rows):
    print(f'\nSeed {seed}: end-of-season overall rating by tier (mean / spread), '
          f'targets T1 366/33  T2 272/34  T3 189/25  T4 123/22')
    print(f'{"Year":>5} ' + ' '.join(f'{t:>13}' for t in TIERS)
          + f' {"retired":>8} {"chg sd":>7} {"T1 age":>7} {"T4 age":>7}')
    for r in rows:
        cells = ' '.join(f'{d["mean"]:>7.0f} / {d["sd"]:>3.0f}' + ('*' if d['flag'] else ' ')
                         for d in r['drift'])
        print(f'{r["year"]:>5} {cells} {r["retired"]:>8} {r["change_sd"]:>7.1f}'
              f' {r["age"]["Tier 1"]:>7.1f} {r["age"]["Tier 4"]:>7.1f}')
    print('  * more than 10 off the target mean or spread')


def print_summary(summaries, years):
    last = [s['rows'][-1] for s in summaries]
    print(f'\nAfter {years} seasons, averaged over {len(summaries)} seeds:')
    for i, tier in enumerate(TIERS):
        mean = np.mean([r['drift'][i]['mean'] for r in last])
        sd = np.mean([r['drift'][i]['sd'] for r in last])
        tmax = np.mean([r['drift'][i]['max'] for r in last])
        t_mean, t_sd = last[0]['drift'][i]['target_mean'], last[0]['drift'][i]['target_sd']
        print(f'  {tier}: mean {mean:.0f} (target {t_mean}), spread {sd:.0f} '
              f'(target {t_sd}), best {tmax:.0f}')
    league = np.mean([r['league'] for r in last], axis=0)
    print('  Whole league by percentile (2033 in brackets): ' + ', '.join(
        f'{p}%: {v:.0f} ({t})' for p, v, t in zip(LEAGUE_PCTS, league, LEAGUE_2033)))
    careers = np.concatenate([s['careers'] for s in summaries])
    retired = np.mean([r['retired'] for s in summaries for r in s['rows']])
    print(f'  Retirements a year: {retired:.0f}; career length of retirees: '
          f'median {np.median(careers):.0f}, mean {careers.mean():.1f} seasons')
    # Peak rating of rookie classes that have had at least 10 seasons
    final_year = summaries[0]['rows'][-1]['year']
    peaks = np.concatenate([v for s in summaries for y, v in s['cohort_peak'].items()
                            if final_year - y >= 9])
    if len(peaks):
        q = np.percentile(peaks, [50, 75, 90, 98])
        print(f'  Peak overall of new rookies (classes with 10+ seasons): '
              f'median {q[0]:.0f}, 75% {q[1]:.0f}, 90% {q[2]:.0f}, 98% {q[3]:.0f}')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('mode', choices=['check', 'run'])
    ap.add_argument('--years', type=int, default=20)
    ap.add_argument('--seeds', type=int, default=3)
    ap.add_argument('--set', action='append', default=[], metavar='NAME=VALUE',
                    help='override a DevParams value, e.g. --set shared_noise=9')
    ap.add_argument('--verbose', action='store_true', help='print every seed, not just the first')
    args = ap.parse_args()
    params = DevParams()
    for item in args.set:
        name, value = item.split('=', 1)
        if not hasattr(params, name):
            ap.error(f'no DevParams value named {name}')
        setattr(params, name, ast.literal_eval(value))
    if args.mode == 'check':
        check(params, args.seeds)
    else:
        run(params, args.years, args.seeds, args.verbose)


if __name__ == '__main__':
    main()
