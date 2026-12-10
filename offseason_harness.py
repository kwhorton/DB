#!/usr/bin/env python3
"""Test harness for the offseason (docs/offseason_design.md, section 9).

Starts from the real league at the end of 2033 (season_all_tiers.pkl) and
never writes any file.

  python offseason_harness.py check
      One offseason, 2033 -> 2034: the average change and spread by career
      season, next to what the real 2032 -> 2033 offseason did.

  python offseason_harness.py run [--years 20] [--seeds 3]
      Many seasons in a row. Each offseason: retirements (from stat lines),
      a rookie class with scouting reports, signings, development; then a
      season (+6 in-season growth and emulated stat lines). Prints each
      tier's level over time, the career figures, and how the rookie
      classes, scouting and unsigned pool behave.

The first offseason uses the real 2032 and 2033 stat lines; later seasons'
stat lines come from season_stats.emulate_season.

Stand-ins, to be replaced by the real steps as they're built (step 3):
  - signings: openings go to the rookies and unsigned players with the best
    consensus scouting report, as if every GM agreed with the consensus
  - tiers are filled by true rating (best 256 in Tier 1, and so on), as if
    every GM saw ratings perfectly
  - nobody is cut, so the unsigned pool holds only rookies nobody signed
  - the in-season weekly updates are approximated as +6 a season per player
"""
import argparse
import ast
import pickle
from collections import defaultdict

import numpy as np

from development import (ATTRS, TIERS, UNSIGNED, DevParams, drift_report,
                         existing_player_traits, offseason_change, overall)
from retirement import RetireParams, decide
from rookies import RookieParams, class_size, make_class
from scouting import consensus, scout
from season_stats import emulate_season, load_history_lines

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

# In-season growth in 2033: about +6 per player, spread 2.6
IN_SEASON_MEAN, IN_SEASON_SD, IN_SEASON_ATTR_SD = 6.0, 2.6, 1.5

SCOUTING_TEAMS = 16     # reports averaged for the consensus (128 in the real offseason)
# Stand-in for GMs choosing rookies: weight on the current grade (the rest on upside)
SIGN_CURRENT_WEIGHT = 0.6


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


def assign_tiers(players):
    """Stand-in for GMs: the best 256 by true rating in Tier 1, and so on."""
    ranked = sorted(players, key=lambda p: -overall(p['attrs']))
    assert len(ranked) == TIER_SIZE * len(TIERS), len(ranked)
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

def relegated_2033():
    import json
    with open('history_app/data/history.json') as f:
        return {s['team'] for s in json.load(f)['seasons']
                if s['year'] == START_YEAR and s.get('relegated')}


def run(params, years, seeds, verbose):
    history = load_history_lines()
    relegated_teams = relegated_2033()
    summaries = []
    for seed in range(seeds):
        rng = np.random.default_rng(seed)
        players = load_end_of_2033()
        for p in players:
            p['traits'] = existing_player_traits(p['attrs'], season_of(p, START_YEAR + 1), rng, params)
            p['unsigned_years'] = 0
            p['relegated'] = history[START_YEAR][p['pid']]['team'] in relegated_teams
        taken = {p['pid'] for p in players}
        lines, prev_lines = history[START_YEAR], history[START_YEAR - 1]
        pool = []                          # unsigned players
        team_skill = rng.uniform(0, 1, SCOUTING_TEAMS)
        retired_careers = []
        cohort_peak = defaultdict(list)    # entry year -> peak overall
        peak = {p['pid']: overall(p['attrs']) for p in players}
        rows = []

        for year in range(START_YEAR + 1, START_YEAR + 1 + years):
            # 2. Retirements: active players from their stat lines, unsigned
            #    players from age and years without a team
            stay, gave_up = [], 0
            for p in players + pool:
                retires, _, _ = decide(rng, season_of(p, year - 1), lines.get(p['pid']),
                                       prev_lines.get(p['pid']), relegated=p.get('relegated', False),
                                       unsigned_years=p['unsigned_years'])
                if retires:
                    if p['unsigned_years']:
                        gave_up += 1
                    else:
                        retired_careers.append(season_of(p, year - 1))
                    if p['entry'] > START_YEAR:
                        cohort_peak[p['entry']].append(peak[p['pid']])
                else:
                    stay.append(p)
            players = [p for p in stay if not p['unsigned_years']]
            pool = [p for p in stay if p['unsigned_years']]
            openings = TIER_SIZE * len(TIERS) - len(players)
            n_retired = openings

            # 3. Rookie class, scouted by every team; unsigned players re-scouted
            rookies = make_class(year, class_size(n_retired, len(pool)), rng, taken, dev=params)
            for r in rookies:
                peak[r['pid']] = overall(r['attrs'])
            candidates = rookies + pool
            for c in candidates:
                reports = [scout(c, t, team_skill[t], rng, years=year - c['entry'], dev=params)
                           for t in range(SCOUTING_TEAMS)]
                c['report'] = consensus(reports, c['background'])

            # 6. Signings (stand-in): best consensus reports fill the openings
            candidates.sort(key=lambda c: -(SIGN_CURRENT_WEIGHT * c['report']['current']
                                            + (1 - SIGN_CURRENT_WEIGHT) * c['report']['upside']))
            signed, pool = candidates[:openings], candidates[openings:]
            from_pool = sum(1 for c in signed if c['unsigned_years'])
            for c in signed:
                c['unsigned_years'] = 0
            for c in pool:
                c['unsigned_years'] += 1
            players += signed

            # 7. Development (tiers by true rating stand in for GMs)
            assign_tiers(players)
            changes = []
            for p in players + pool:
                season = season_of(p, year)
                if season > 1:   # rookies arrive with their entry ratings
                    tier = p['tier'] if not p['unsigned_years'] else UNSIGNED
                    p['attrs'], detail = offseason_change(p['attrs'], p['traits'], season, tier, rng, params)
                    changes.append(detail['change'])
            for p in pool:
                p['tier'] = None

            # The season: in-season growth, stat lines, tiers re-sorted
            for p in players:
                p['relegated'] = False
                in_season(p, rng)
                peak[p['pid']] = max(peak[p['pid']], overall(p['attrs']))
            prev_lines, lines = lines, emulate_season(players, year, rng)
            assign_tiers(players)

            by_tier = defaultdict(list)
            for p in players:
                by_tier[p['tier']].append(overall(p['attrs']))
            age = {t: np.mean([season_of(p, year) for p in players if p['tier'] == t]) for t in TIERS}
            league = np.percentile([overall(p['attrs']) for p in players], LEAGUE_PCTS)
            signed_rookies = [c for c in signed if c['entry'] == year]
            unsigned_rookies = [c for c in rookies if c['unsigned_years']]
            rows.append({'year': year, 'drift': drift_report(by_tier), 'age': age, 'league': league,
                         'retired': n_retired, 'gave_up': gave_up, 'class': len(rookies),
                         'pool': len(pool), 'from_pool': from_pool,
                         'signed_entry': np.mean([overall(c['attrs']) for c in signed_rookies]),
                         'signed_ceiling': np.mean([overall(c['traits']['ceiling']) for c in signed_rookies]),
                         'unsigned_ceiling': np.mean([overall(c['traits']['ceiling']) for c in unsigned_rookies])
                         if unsigned_rookies else np.nan,
                         'change_sd': np.std(changes)})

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
          + f' {"retired":>8} {"class":>6} {"pool":>5} {"T1 age":>7} {"T4 age":>7}')
    for r in rows:
        cells = ' '.join(f'{d["mean"]:>7.0f} / {d["sd"]:>3.0f}' + ('*' if d['flag'] else ' ')
                         for d in r['drift'])
        print(f'{r["year"]:>5} {cells} {r["retired"]:>8} {r["class"]:>6} {r["pool"]:>5}'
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
    rows = [r for s in summaries for r in s['rows']]
    print(f'  Rookie class: {np.mean([r["class"] for r in rows]):.0f} a year; unsigned pool '
          f'{np.mean([r["pool"] for r in rows]):.0f} on average (range {min(r["pool"] for r in rows)}-'
          f'{max(r["pool"] for r in rows)}); {np.mean([r["from_pool"] for r in rows]):.1f} a year signed '
          f'from the pool, {np.mean([r["gave_up"] for r in rows]):.1f} gave up')
    print(f'  Signed rookies: entry overall {np.nanmean([r["signed_entry"] for r in rows]):.0f} '
          f'(2033 rookies: 134)')
    print(f'  Ceiling of signed rookies {np.nanmean([r["signed_ceiling"] for r in rows]):.0f}, '
          f'of unsigned rookies {np.nanmean([r["unsigned_ceiling"] for r in rows]):.0f}')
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
