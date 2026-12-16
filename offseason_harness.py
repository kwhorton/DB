#!/usr/bin/env python3
"""Test harness for the offseason (docs/offseason_design.md, section 9).

Starts from the real league at the end of 2033 (season_all_tiers.pkl) and
never writes any file.

  python offseason_harness.py check
      One offseason, 2033 -> 2034: the average change and spread by career
      season, next to what the real 2032 -> 2033 offseason did.

  python offseason_harness.py run [--years 20] [--seeds 3]
      Many seasons in a row with all 128 teams and their GMs. Each offseason
      follows the design: promotion and relegation, retirements, a rookie
      class scouted by every team, GM cuts, cut players deciding, signing
      rounds (with call-ups), development. Each season adds in-season growth,
      emulated stat lines and standings. Prints each tier's level over time,
      careers, transactions, and how GMs' traits relate to their results.

  Options: --set NAME=VALUE (a DevParams value), --gm NAME=VALUE (a GMParams
  value), --no-call-ups (players move only when cut), --verbose.

The first offseason uses the real 2032 and 2033 stat lines and the real 2033
promotions and relegations. Stand-ins for things the harness doesn't simulate:
  - the in-season weekly updates are approximated as +6 a season per player
  - stat lines come from season_stats.emulate_season
  - standings are team strength (average overall) plus noise, set so they
    track strength as closely as 2033's did; the top 2 of Tiers 2-4 go up,
    2 more through a playoff stand-in, the bottom 4 of Tiers 1-3 go down
"""
import argparse
import ast
import pickle
from collections import Counter, defaultdict

import numpy as np

from development import (ATTRS, TIERS, UNSIGNED, DevParams, drift_report,
                         existing_player_traits, offseason_change, overall)
from scouting import draw_hype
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
                    'team': t.team_name,
                    'attrs': {'Aim': p.aimmax, 'Speed': p.speedmax,
                              'Throw': p.throwmax, 'Hands': p.handsmax}})
    return players


def season_of(p, year):
    return year - p['entry'] + 1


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

TEAM_SIZE = 8
CALL_UPS = True       # teams may sign players from lower-tier teams (market.signing_rounds)
CONTRACTS = True      # multi-year contracts (contracts.py); False: one-year deals
CALL_UPS_BY_LAST_TIER = True   # call-ups only of players who played in a lower tier last season
from offseason import RELEGATED_CALL_UPS  # ...apart from this many per relegated team
from offseason import CALL_UP_CAP         # most players any team loses to call-ups
TEAM_NOISE = 0.67     # standings noise, as a share of the tier's spread in team strength
                      # (2033: team rating vs. points correlated 0.83 within a tier)


def load_teams(players, path='allteams2033.csv'):
    """{name: team dict} for 2033, with rosters from the end-of-season players."""
    import pandas as pd
    df = pd.read_csv(path)
    teams = {r.Team: {'name': r.Team, 'tier': r.Level, 'notoriety': float(r.Notoriety),
                      'roster': []} for r in df.itertuples()}
    for p in players:
        teams[p['team']]['roster'].append(p)
    return teams


def team_since(pid, team, history, last_season=START_YEAR):
    """First season of the player's current unbroken stay with `team` (their
    team in `last_season`), from the stat lines (2031 on)."""
    year = last_season
    while history.get(year - 1, {}).get(pid, {}).get('team') == team:
        year -= 1
    return year


def real_2033_moves():
    import player, team, match, tourney  # noqa: F401  (classes for unpickling)
    from promotion import season_moves
    with open('season_all_tiers.pkl', 'rb') as f:
        data = pickle.load(f)
    return season_moves(data, list(TIERS))


def emulate_standings(teams, rng):
    """{team name: next tier}: each tier's standings are team strength (mean
    overall) plus noise; the top 2 go up, then 2 of the next 8 by a playoff
    (strength plus more noise); the bottom 4 go down."""
    moves = {}
    for ti, tier in enumerate(TIERS):
        tier_teams = [t for t in teams.values() if t['tier'] == tier]
        strength = np.array([np.mean([overall(p['attrs']) for p in t['roster']]) for t in tier_teams])
        score = strength + rng.normal(0, TEAM_NOISE * strength.std(), len(strength))
        order = list(np.argsort(-score))
        for t in tier_teams:
            moves[t['name']] = tier
        if ti > 0:
            up = order[:2]
            playoff = sorted(order[2:10], key=lambda i: -(strength[i] + rng.normal(0, strength.std())))[:2]
            for i in up + playoff:
                moves[tier_teams[i]['name']] = TIERS[ti - 1]
        if ti < len(TIERS) - 1:
            for i in order[-4:]:
                moves[tier_teams[i]['name']] = TIERS[ti + 1]
    return moves


def run(params, years, seeds, verbose, gm_params=None, first_seed=0, contract_params=None):
    from gm import GMParams, make_gm
    from offseason import run_offseason

    gm_params = gm_params or GMParams()
    from contracts import ContractParams
    contract_params = contract_params or ContractParams()
    history = load_history_lines()
    tier_idx = {t: i for i, t in enumerate(TIERS)}
    summaries = []
    for seed in range(first_seed, first_seed + seeds):
        rng = np.random.default_rng(seed)
        players = load_end_of_2033()
        for p in players:
            p['traits'] = existing_player_traits(p['attrs'], season_of(p, START_YEAR + 1), rng, params)
            p['unsigned_years'] = 0
            p['team_since'] = team_since(p['pid'], p['team'], history)
            p['hype'] = draw_hype(rng)      # for scouting, if they have no stats
            p['background'] = p['traits']['background']
        teams = load_teams(players)
        team_list = list(teams.values())            # fixed order: rows of the value matrix
        for t in team_list:
            t['gm'] = make_gm(t['name'], START_YEAR + 1, rng, gm_params)
        gms = [t['gm'] for t in team_list]
        lines_by_year = {y: dict(history[y]) for y in history}
        taken = {p['pid'] for p in players}
        moves = real_2033_moves()
        pool = []
        retired_careers = []
        cohort_peak = defaultdict(list)
        peak = {p['pid']: overall(p['attrs']) for p in players}
        strength_pct = defaultdict(list)            # team -> league-wide strength percentile by year
        aging_seen = defaultdict(list)              # career season -> change over the year
        pick_quality = defaultdict(list)            # team index -> signings vs. same-tier average
        for p in players:
            p['last_end'] = overall(p['attrs'])
        start_pct = league_strength_pct(teams)
        rows = []

        for year in range(START_YEAR + 1, START_YEAR + 1 + years):
            def ranks_now():
                out = {}
                for tr in TIERS:
                    tt = sorted((t for t in team_list if t['tier'] == tr),
                                key=lambda t: -np.mean([overall(p['attrs']) for p in t['roster']]))
                    out.update({t['name']: (tr, i + 1) for i, t in enumerate(tt)})
                return out
            before_rank = ranks_now()
            log = run_offseason(team_list, pool, moves, lines_by_year, year, rng, taken,
                                params, gm_params, call_ups=CALL_UPS,
                                contracts=contract_params if CONTRACTS else None,
                                call_ups_by_last_tier=CALL_UPS_BY_LAST_TIER,
                                relegated_call_ups=RELEGATED_CALL_UPS, call_up_cap=CALL_UP_CAP)
            # Where teams that changed tier start in their new tier (1 = strongest)
            moved_rank = {'relegated': [], 'promoted': []}
            for name, old, new in log['moves']:
                tier_teams = sorted((t for t in team_list if t['tier'] == new),
                                    key=lambda t: -np.mean([overall(p['attrs']) for p in t['roster']]))
                rank = [t['name'] for t in tier_teams].index(name) + 1
                moved_rank['relegated' if TIERS.index(new) > TIERS.index(old) else 'promoted'].append(rank)
            # Teams that stayed in their tier: where last season's top 8 start this one
            after_rank = ranks_now()
            stayed_top = [after_rank[n][1] for n, (tr, rk) in before_rank.items()
                          if rk <= 8 and after_rank[n][0] == tr]
            lost_to_callups = Counter(s['from'] for s in log['signings'] if s['kind'] == 'call-up')
            pool = log['pool']
            for kind in ('retired', 'gave_up', 'cut_left'):
                for r in log[kind]:
                    p = r['player']
                    if kind != 'gave_up':
                        retired_careers.append(r['season'])
                    if p['entry'] > START_YEAR:
                        cohort_peak[p['entry']].append(peak[p['pid']])
            for p in log['rookies'] + [w['player'] for w in log['walk_ons']]:
                peak[p['pid']] = overall(p['attrs'])
            everyone, V, changes = log['_everyone'], log['_V'], log['_changes']
            kinds, rookie_tiers = defaultdict(int), defaultdict(int)
            for s in log['signings']:
                kinds[s['kind']] += 1
                if s['kind'] == 'rookie':
                    rookie_tiers[teams[s['team']]['tier']] += 1
            team_pos = {t['name']: ti for ti, t in enumerate(team_list)}
            index = {p['pid']: i for i, p in enumerate(everyone)}
            signings = [(s['round'], team_pos[s['team']], index[s['player']['pid']], None)
                        for s in log['signings']]
            n_retired, gave_up, cut_left = len(log['retired']), len(log['gave_up']), len(log['cut_left'])
            rookies, n_rounds, walk_ons = log['rookies'], log['rounds'], len(log['walk_ons'])
            cuts_by_team = Counter(c['team'] for c in log['cuts'])
            cuts_per_team = [cuts_by_team[t['name']] for t in team_list]
            unsigned_rookies = [p for p in pool if p['entry'] == year]
            signed_rookies = [s['player'] for s in log['signings'] if s['kind'] == 'rookie']
            # Contracts: how many players were locked in, and what was agreed
            on_roster = [p for t in team_list for p in t['roster']]
            lengths = [(season_of(p, year), p['contract']['years']) for p in on_roster
                       if p.get('contract') and p['contract']['signed'] == year]
            contract_row = {
                'locked_share': np.mean([p.get('contract') is not None and p['contract']['signed'] < year
                                         for p in on_roster]),
                'mutual': sum(c['reason'] == 'released by mutual agreement' for c in log['cuts']),
                'refused': len(log['refused']),
                'no_cut_teams': sum(n == 0 for n in cuts_per_team),
                'resigned': len(log['resigned']),
                'lengths': lengths,
                'retired_under': sum(r.get('contract') is not None for r in log['retired']),
                'callup_under': sum(1 for s in log['signings'] if s['kind'] == 'call-up'
                                    and s.get('was_under_contract')),
            }

            # The season
            rostered = [p for t in team_list for p in t['roster']]
            for p in rostered:
                p['before'] = p.get('last_end')
                in_season(p, rng)
                p['last_end'] = overall(p['attrs'])
                if p['before'] is not None:
                    aging_seen[season_of(p, year)].append(p['last_end'] - p['before'])
                peak[p['pid']] = max(peak[p['pid']], overall(p['attrs']))
            lines_by_year[year] = emulate_season(rostered, year, rng)

            # Decision quality: each signing's true rating at the end of the
            # season it played for its new team, against the average signing
            # by teams in the same tier this offseason
            by_tier_signed = defaultdict(list)
            for _, ti, pi, _ in signings:
                by_tier_signed[tier_idx[team_list[ti]['tier']]].append(overall(everyone[pi]['attrs']))
            for _, ti, pi, _ in signings:
                mean = np.mean(by_tier_signed[tier_idx[team_list[ti]['tier']]])
                pick_quality[ti].append(overall(everyone[pi]['attrs']) - mean)
            moves = emulate_standings(teams, rng)
            for name, pct in league_strength_pct(teams).items():
                strength_pct[name].append(pct)

            # Accuracy: each GM's values vs. the truth, over everyone they valued
            truth = np.array([overall(p['attrs']) for p in everyone])
            accuracy = np.array([np.corrcoef(V[g], truth)[0, 1] for g in range(len(gms))])

            by_tier = defaultdict(list)
            for p in rostered:
                by_tier[p['tier']].append(overall(p['attrs']))
            t1_median = np.median(by_tier['Tier 1'])
            age = {t: np.mean([season_of(p, year) for p in rostered if p['tier'] == t]) for t in TIERS}
            league = np.percentile([overall(p['attrs']) for p in rostered], LEAGUE_PCTS)
            rows.append({
                'year': year, 'drift': drift_report(by_tier), 'age': age, 'league': league,
                'retired': n_retired, 'gave_up': gave_up, 'class': len(rookies),
                'pool': len(pool), 'cuts': sum(cuts_per_team),
                'cut_hist': [cuts_per_team.count(k) for k in (1, 2, 3)],
                'cut_left': cut_left, 'signings': len(signings), 'rounds': n_rounds,
                'kinds': dict(kinds), 'rookie_tiers': dict(rookie_tiers), 'walk_ons': walk_ons,
                'from_pool': kinds['unsigned pool'],
                'signed_entry': np.mean([overall(p['attrs']) for p in signed_rookies]) if signed_rookies else np.nan,
                'signed_ceiling': np.mean([overall(p['traits']['ceiling']) for p in signed_rookies]) if signed_rookies else np.nan,
                'unsigned_ceiling': np.mean([overall(p['traits']['ceiling']) for p in unsigned_rookies])
                if unsigned_rookies else np.nan,
                'overlap': np.mean(np.array(by_tier['Tier 2']) > t1_median),
                'accuracy': accuracy, 'change_sd': np.std(changes), **contract_row,
                'moved_rank': moved_rank, 'stayed_top': stayed_top,
                'lost': [lost_to_callups[t['name']] for t in team_list]})

        for t in team_list:
            for p in t['roster']:
                if p['entry'] > START_YEAR:
                    cohort_peak[p['entry']].append(peak[p['pid']])
        gm_rows = [{**t['gm'].traits, 'gain': np.mean(strength_pct[t['name']][years // 2:]) - start_pct[t['name']],
                    'picks': np.mean(pick_quality[ti])}
                   for ti, t in enumerate(team_list)]
        summaries.append({'rows': rows, 'careers': retired_careers, 'cohort_peak': cohort_peak,
                          'gm_rows': gm_rows, 'aging': aging_seen})

        if verbose or seed == first_seed:
            print_run(seed, rows)

    print_summary(summaries, years)


def league_strength_pct(teams):
    """{team: percentile (0-1) of its strength among all 128 teams}."""
    strength = {n: np.mean([overall(p['attrs']) for p in t['roster']]) for n, t in teams.items()}
    order = sorted(strength, key=strength.get)
    return {n: (i + 0.5) / len(order) for i, n in enumerate(order)}


def print_run(seed, rows):
    print(f'\nSeed {seed}: end-of-season overall rating by tier (mean / spread), '
          f'targets T1 366/33  T2 272/34  T3 189/25  T4 123/22')
    print(f'{"Year":>5} ' + ' '.join(f'{t:>13}' for t in TIERS)
          + f' {"retired":>8} {"class":>6} {"cuts":>5} {"pool":>5} {"walk-on":>8} {"T1 age":>7} {"T4 age":>7}')
    for r in rows:
        cells = ' '.join(f'{d["mean"]:>7.0f} / {d["sd"]:>3.0f}' + ('*' if d['flag'] else ' ')
                         for d in r['drift'])
        print(f'{r["year"]:>5} {cells} {r["retired"]:>8} {r["class"]:>6} {r["cuts"]:>5} {r["pool"]:>5}'
              f' {r["walk_ons"]:>8} {r["age"]["Tier 1"]:>7.1f} {r["age"]["Tier 4"]:>7.1f}')
    print('  * more than 10 off the target mean or spread')


def print_summary(summaries, years):
    last = [s['rows'][-1] for s in summaries]
    rows = [r for s in summaries for r in s['rows']]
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
    print(f'  Tier 2 players better than the Tier 1 median: {np.mean([r["overlap"] for r in rows]):.0%}')

    careers = np.concatenate([s['careers'] for s in summaries])
    print(f'\n  Retirements a year: {np.mean([r["retired"] for r in rows]):.0f}; cut players who left: '
          f'{np.mean([r["cut_left"] for r in rows]):.0f}; unsigned who gave up: '
          f'{np.mean([r["gave_up"] for r in rows]):.0f}')
    print(f'  Career length of players leaving: median {np.median(careers):.0f}, mean {careers.mean():.1f} seasons')
    hist = np.mean([r['cut_hist'] for r in rows], axis=0)
    print(f'  Cuts a year: {np.mean([r["cuts"] for r in rows]):.0f} '
          f'(teams cutting 1 / 2 / 3: {hist[0]:.0f} / {hist[1]:.0f} / {hist[2]:.0f})')
    kinds = defaultdict(float)
    for r in rows:
        for k, v in r['kinds'].items():
            kinds[k] += v / len(rows)
    print(f'  Signings a year: {np.mean([r["signings"] for r in rows]):.0f} in about '
          f'{np.mean([r["rounds"] for r in rows]):.0f} rounds: '
          + ', '.join(f'{k} {v:.0f}' for k, v in sorted(kinds.items(), key=lambda kv: -kv[1])))
    rt = defaultdict(float)
    for r in rows:
        for k, v in r['rookie_tiers'].items():
            rt[k] += v / len(rows)
    print('  Rookies signed by tier: ' + ', '.join(f'{t} {rt[t]:.1f}' for t in TIERS))
    print(f'  Walk-ons needed: {sum(r["walk_ons"] for r in rows)} in {len(rows)} offseasons')
    print(f'  Rookie class: {np.mean([r["class"] for r in rows]):.0f} a year; unsigned pool '
          f'{np.mean([r["pool"] for r in rows]):.0f} on average (range {min(r["pool"] for r in rows)}-'
          f'{max(r["pool"] for r in rows)})')
    print(f'  Signed rookies: entry overall {np.nanmean([r["signed_entry"] for r in rows]):.0f} '
          f'(2033 rookies: 134); ceiling {np.nanmean([r["signed_ceiling"] for r in rows]):.0f}, '
          f'unsigned rookies\' ceiling {np.nanmean([r["unsigned_ceiling"] for r in rows]):.0f}')
    final_year = summaries[0]['rows'][-1]['year']
    peaks = np.concatenate([v for s in summaries for y, v in s['cohort_peak'].items()
                            if final_year - y >= 9] or [np.array([])])
    if len(peaks):
        q = np.percentile(peaks, [50, 75, 90, 98])
        print(f'  Peak overall of rookies who entered (classes with 10+ seasons): '
              f'median {q[0]:.0f}, 75% {q[1]:.0f}, 90% {q[2]:.0f}, 98% {q[3]:.0f}')

    for kind in ('relegated', 'promoted'):
        ranks = np.array([x for r in rows for x in r['moved_rank'][kind]])
        print(f'  {kind.capitalize()} teams\' rank in their new tier after the offseason (of 32): '
              f'median {np.median(ranks):.0f}, top 8: {np.mean(ranks <= 8):.0%}, bottom 8: {np.mean(ranks >= 25):.0%}')
    st = np.array([x for r in rows for x in r['stayed_top']])
    print(f'  Last season\'s top 8 that stayed in their tier, rank after the offseason: '
          f'median {np.median(st):.0f}, still top 8: {np.mean(st <= 8):.0%}, bottom half: {np.mean(st >= 17):.0%}, '
          f'bottom 8: {np.mean(st >= 25):.0%}')
    lost = np.array([x for r in rows for x in r['lost']])
    print(f'  Players a team lost to call-ups: mean {lost.mean():.1f}, most {lost.max()}; '
          f'teams losing 0 / 1-2 / 3 / 4+: {np.mean(lost == 0):.0%} / {np.mean((lost >= 1) & (lost <= 2)):.0%} / '
          f'{np.mean(lost == 3):.0%} / {np.mean(lost >= 4):.0%}')
    if CONTRACTS:
        print(f'\n  Contracts: {np.mean([r["locked_share"] for r in rows]):.0%} of opening-day players were '
              f'still under an earlier contract; re-signings {np.mean([r["resigned"] for r in rows]):.0f} a year')
        print(f'    release requests a year: {np.mean([r["mutual"] + r["refused"] for r in rows]):.1f} '
              f'(agreed {np.mean([r["mutual"] for r in rows]):.1f}); teams with no cut: '
              f'{np.mean([r["no_cut_teams"] for r in rows]):.1f}; retired under contract: '
              f'{np.mean([r["retired_under"] for r in rows]):.1f}; call-ups out of a contract: '
              f'{np.mean([r["callup_under"] for r in rows]):.0f}')
        by_season = defaultdict(list)
        for r in rows:
            for season, years in r['lengths']:
                by_season[min(season, 13)].append(years)
        print('    contract length by career season: ' + ', '.join(
            f'{k}{"+" if k == 13 else ""}: {np.mean(v):.1f}' for k, v in sorted(by_season.items())))
        allv = [y for v in by_season.values() for y in v]
        print('    lengths 1/2/3/4 years: ' + ' / '.join(f'{np.mean(np.array(allv) == k):.0%}' for k in (1, 2, 3, 4)))

    from gm import public_aging
    seen = defaultdict(list)
    for s in summaries:
        for k, v in s['aging'].items():
            seen[min(k, 17)] += v
    print('\n  Change over a year by career season, actual (GMs\' shared belief): ' + ', '.join(
        f'{k}{"+" if k == 17 else ""}: {np.mean(v):+.0f} ({public_aging(k):+d})'
        for k, v in sorted(seen.items()) if k >= 2))
    acc = np.concatenate([r['accuracy'][None] for r in rows])      # (years, GMs)
    print(f'\n  GM accuracy (correlation of their values with true ratings): '
          f'{acc.mean():.2f} on average')
    gm = [g for s in summaries for g in s['gm_rows']]
    gain = np.array([g['gain'] for g in gm])
    print('  Team strength gain (league percentile, second half vs. 2033) by GM trait, as correlations:')
    from gm import TRAITS
    print('    ' + ', '.join(f'{t} {np.corrcoef([g[t] for g in gm], gain)[0, 1]:+.2f}' for t in TRAITS))
    picks = np.array([g['picks'] for g in gm])
    print('  Signing quality (true rating vs. same-tier signings) by GM trait, as correlations:')
    print('    ' + ', '.join(f'{t} {np.corrcoef([g[t] for g in gm], picks)[0, 1]:+.2f}' for t in TRAITS))
    sk = np.array([g['skill'] for g in gm])
    print(f'    signings by the most skilled quarter: {picks[sk >= np.quantile(sk, .75)].mean():+.1f} rating points, '
          f'least skilled quarter: {picks[sk <= np.quantile(sk, .25)].mean():+.1f}')
    print(f'    most skilled quarter of GMs: {gain[sk >= np.quantile(sk, .75)].mean():+.2f}, '
          f'least skilled quarter: {gain[sk <= np.quantile(sk, .25)].mean():+.2f}')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('mode', choices=['check', 'run'])
    ap.add_argument('--years', type=int, default=20)
    ap.add_argument('--seeds', type=int, default=3)
    ap.add_argument('--set', action='append', default=[], metavar='NAME=VALUE',
                    help='override a DevParams value, e.g. --set shared_noise=9')
    ap.add_argument('--gm', action='append', default=[], metavar='NAME=VALUE',
                    help='override a GMParams value, e.g. --gm k_games=150')
    ap.add_argument('--no-call-ups', action='store_true', help='players move only when cut')
    ap.add_argument('--no-contracts', action='store_true', help='one-year deals (as before contracts)')
    ap.add_argument('--relegated-call-ups', type=int, default=None, metavar='N',
                    help='players the tiers above may call up, in total, from each relegated team '
                         '(default: offseason.RELEGATED_CALL_UPS)')
    ap.add_argument('--call-up-cap', type=int, default=None, metavar='N',
                    help='most players any team loses to call-ups in one offseason, 0 for no limit '
                         '(default: offseason.CALL_UP_CAP)')
    ap.add_argument('--any-call-ups', action='store_true',
                    help='call-ups of any player on a lower-tier team, even one just relegated (the old rule)')
    ap.add_argument('--contract', action='append', default=[], metavar='NAME=VALUE',
                    help='override a ContractParams value, e.g. --contract mutual_release_p=0.5')
    ap.add_argument('--first-seed', type=int, default=0,
                    help='seeds run from this one (offseason.py uses the year: --first-seed 2034 '
                         '--seeds 1 starts with the real 2034 offseason)')
    ap.add_argument('--verbose', action='store_true', help='print every seed, not just the first')
    args = ap.parse_args()
    global CALL_UPS, CONTRACTS, CALL_UPS_BY_LAST_TIER, RELEGATED_CALL_UPS, CALL_UP_CAP
    if args.call_up_cap is not None:
        CALL_UP_CAP = args.call_up_cap
    if args.relegated_call_ups is not None:
        RELEGATED_CALL_UPS = args.relegated_call_ups
    CALL_UPS_BY_LAST_TIER = not args.any_call_ups
    CALL_UPS = not args.no_call_ups
    CONTRACTS = not args.no_contracts
    from contracts import ContractParams
    contract_params = ContractParams()
    for item in args.contract:
        name, value = item.split('=', 1)
        if not hasattr(contract_params, name):
            ap.error(f'no ContractParams value named {name}')
        setattr(contract_params, name, ast.literal_eval(value))
    params = DevParams()
    for item in args.set:
        name, value = item.split('=', 1)
        if not hasattr(params, name):
            ap.error(f'no DevParams value named {name}')
        setattr(params, name, ast.literal_eval(value))
    from gm import GMParams
    gm_params = GMParams()
    for item in args.gm:
        name, value = item.split('=', 1)
        if not hasattr(gm_params, name):
            ap.error(f'no GMParams value named {name}')
        setattr(gm_params, name, ast.literal_eval(value))
    if args.mode == 'check':
        check(params, args.seeds)
    else:
        run(params, args.years, args.seeds, args.verbose, gm_params, args.first_seed, contract_params)


if __name__ == '__main__':
    main()
