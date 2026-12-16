#!/usr/bin/env python3
"""The offseason (docs/offseason_design.md, section 4), real and simulated.

run_offseason() is the sequence itself, shared by the test harness
(offseason_harness.py) and the real league, so both run the same logic:

  1. promotion and relegation        5. cut players leave or look for a team
  2. retirements                     6. signing rounds (with call-ups)
  3. the rookie class, scouted       7. development
  4. GM cuts

  python offseason.py [--year 2034]            dry run: prints a summary
  python offseason.py [--year 2034] --write    also writes the files below

The real offseason before season Y reads the league as it stood at the end of
season Y-1:
  season_all_tiers.pkl     end-of-season ratings, rosters, standings, playoffs
  allteams{Y-1}.csv        teams, divisions and notoriety
  player_db.pkl            names, and (after the first offseason) hidden traits,
                           unsigned players and history
  gms.json                 the GMs (made on the first offseason)
  history_app/data/history.json   stat lines (the 3 seasons before Y)

The first run for a year copies the files it reads into snapshots/pre{Y}/
and every later run for that year reads the copies, so a rerun gives the same
offseason (the random seed is the year) and the originals stay backed up.

--write writes:
  roster{Y}.csv, allteams{Y}.csv   rosters and teams for main.py
  player_db.pkl                    + rookies; traits, status, ratings, history
  gms.json                         every team's GM
  offseason/offseason_{Y}.json     every step, for the app's reveal

The dry run prints only counts, so the offseason's news is kept for the app.
"""
import argparse
import json
import os
import pickle
import random
import shutil
from collections import Counter, defaultdict

import numpy as np

from development import (ATTRS, TIERS, DevParams, drift_report,
                         existing_player_traits, offseason_change, overall)
from contracts import ContractParams, negotiate, new_contract, under_contract
from gm import GM, GMParams, build_features, choose_cuts, make_gm, value_matrix
from market import leaves_after_cut, signing_rounds
from retirement import decide
from rookies import class_size, make_class, make_rookie
from scouting import ScoutParams, consensus, current_grade, draw_hype, report_text, scout_grades

TEAM_SIZE = 8
TIER_IDX = {t: i for i, t in enumerate(TIERS)}
DIVISIONS = ('East', 'Midwest', 'South', 'West')
# The first offseason with multi-year contracts. The 2034 offseason ran before
# they existed, so everyone on a 2034 roster is on a one-year deal
CONTRACTS_FROM = 2035
# How many players the tier above may still call up from each team it just
# relegated (the rest stay for a season: market.signing_rounds)
RELEGATED_CALL_UPS = 2
CALL_UP_CAP = 3            # most players any team loses to call-ups in one offseason (0: no limit)
STAY_PENALTY = 1.0     # degrees (about 110 km): a small preference for staying put (assign_divisions)


def season_of(p, year):
    return year - p['entry'] + 1


# ---------------------------------------------------------------- the sequence

def run_offseason(teams, pool, moves, lines_by_year, year, rng, taken,
                  dev=DevParams(), gm_params=GMParams(), call_ups=True,
                  name_gen=None, names=None, contracts=None, call_ups_by_last_tier=True,
                  relegated_call_ups=RELEGATED_CALL_UPS, call_up_cap=CALL_UP_CAP):
    """One offseason, before season `year`. Changes `teams` in place.

    teams: [team dict] in a fixed order (the rows of the GMs' value matrix):
        {'name', 'tier', 'notoriety', 'gm', 'roster': [player dict]}
    pool: [player dict] unsigned players
    moves: {team name: tier next season} (promotion and relegation)
    lines_by_year: {season: {pid: stat line}}
    taken: player IDs in use (rookies' IDs are added)
    call_ups_by_last_tier: a team can call up only players who played in a
        lower tier than its own last season (so relegated teams keep their
        players for a season), apart from relegated_call_ups players from
        each relegated team, by all higher tiers together;
        call_up_cap: no team loses more than this many players to call-ups
        (all higher tiers together; 0: no limit); False: any player on a lower-tier team
    contracts: ContractParams to use contracts (contracts.py), or None for
        one-year deals (everyone out of contract every offseason)
    A player dict: pid, entry, attrs, traits, hype, background,
        unsigned_years, team_since, contract, and name (None in the harness).

    Returns a log dict. Its lists hold the player dicts themselves; '_V',
    '_everyone' and '_changes' are for the harness's measurements.
    """
    gms = [t['gm'] for t in teams]
    skills = [g.traits['scouting'] for g in gms]
    log = {'year': year}

    # 1. Promotion and relegation. Each rostered player's tier last season
    #    is kept for call-ups (step 6)
    played_in = {p['pid']: TIER_IDX[t['tier']] for t in teams for p in t['roster']}
    relegated = {t['name'] for t in teams if TIER_IDX[moves[t['name']]] > TIER_IDX[t['tier']]}
    log['moves'] = [(t['name'], t['tier'], moves[t['name']]) for t in teams
                    if moves[t['name']] != t['tier']]
    for t in teams:
        t['tier'] = moves[t['name']]

    # 2. Retirements: rostered players, then the unsigned pool
    log['retired'], log['gave_up'] = [], []
    for t in teams:
        keep = []
        for p in t['roster']:
            retires, chance, reasons = decide(
                rng, season_of(p, year - 1), lines_by_year.get(year - 1, {}).get(p['pid']),
                lines_by_year.get(year - 2, {}).get(p['pid']), relegated=t['name'] in relegated)
            if retires:
                log['retired'].append({'player': p, 'team': t['name'], 'season': season_of(p, year - 1),
                                       'chance': chance, 'reasons': reasons,
                                       'contract': p.get('contract') if under_contract(p, year) else None})
                p['contract'] = None
            else:
                keep.append(p)
        t['roster'] = keep
    stay = []
    for p in pool:
        retires, chance, reasons = decide(rng, season_of(p, year - 1), None, None,
                                          unsigned_years=p['unsigned_years'])
        if retires:
            log['gave_up'].append({'player': p, 'season': season_of(p, year - 1),
                                   'chance': chance, 'reasons': reasons})
        else:
            stay.append(p)
    pool = stay

    # 3. Rookie class
    rookies = make_class(year, class_size(len(log['retired']), len(pool)), rng, taken,
                         dev=dev, name_gen=name_gen, names=names)
    log['rookies'] = rookies

    # Every GM values every player; players without stats (rookies, and
    # unsigned players who never played) are judged on scouting reports
    rostered = [p for t in teams for p in t['roster']]
    everyone = rostered + pool + rookies
    index = {p['pid']: i for i, p in enumerate(everyone)}
    feats = build_features(everyone, year, lines_by_year)
    no_stats = [i for i in range(len(everyone)) if not feats['has_stats'][i]]
    rc = np.full((len(gms), len(everyone)), np.nan)
    ru = np.full((len(gms), len(everyone)), np.nan)
    if no_stats:
        c, u = scout_grades([everyone[i] for i in no_stats], skills, rng, year, dev=dev)
        rc[:, no_stats], ru[:, no_stats] = c, u
    vm = value_matrix(gms, feats, rc, ru, gm_params, dev=dev, rng=rng)
    V = vm['value']
    log['scouted'] = [(everyone[i], rc[:, i], ru[:, i]) for i in no_stats]

    # 4. Cuts. Each GM knows who is available: rookies, the unsigned pool
    #    and (with call-ups) players on lower-tier teams
    known = [index[p['pid']] for p in pool + rookies]
    def callable_by(ti, p, t):
        return TIER_IDX[t['tier']] > ti and (not call_ups_by_last_tier or relegated_call_ups > 0
                                             or played_in[p['pid']] > ti)

    lower = {ti: [index[p['pid']] for t in teams for p in t['roster'] if callable_by(ti, p, t)]
             if call_ups else [] for ti in range(len(TIERS))}
    cut_by, cut_players, log['cuts'], log['refused'] = {}, [], [], []
    for ti, t in enumerate(teams):
        ri = [index[p['pid']] for p in t['roster']]
        tenure = [year - p['team_since'] for p in t['roster']]
        locked = [under_contract(p, year) for p in t['roster']] if contracts else None
        refused = []
        cuts = choose_cuts(t['gm'], TIER_IDX[t['tier']], V[ti, ri], tenure,
                           V[ti, known + lower[TIER_IDX[t['tier']]]],
                           TEAM_SIZE - len(t['roster']), gm_params, locked=locked, rng=rng,
                           release_p=contracts.mutual_release_p if contracts else 0.0, refused=refused)
        for i in refused:
            log['refused'].append({'player': t['roster'][i], 'team': t['name'],
                                   'through': t['roster'][i]['contract']['through']})
        gone = {i for i, _ in cuts}
        for i, reason in sorted(cuts):        # roster order
            p = t['roster'][i]
            cut_by[index[p['pid']]] = {ti}
            cut_players.append(p)
            log['cuts'].append({'player': p, 'team': t['name'], 'reason': reason,
                                'value': float(V[ti, index[p['pid']]]), 'tenure': year - p['team_since'],
                                'contract': p.get('contract') if locked and locked[i] else None})
            p['contract'] = None
        t['roster'] = [p for i, p in enumerate(t['roster']) if i not in gone]

    # 5. Cut players: leave the league, or look for a team
    free_agents, log['cut_left'] = [], []
    cut_team = {c['player']['pid']: c['team'] for c in log['cuts']}
    for p in cut_players:
        if leaves_after_cut(season_of(p, year - 1), rng):
            log['cut_left'].append({'player': p, 'team': cut_team[p['pid']],
                                    'season': season_of(p, year - 1)})
            del cut_by[index[p['pid']]]
        else:
            free_agents.append(p)

    # 6. Signing rounds
    available = [index[p['pid']] for p in pool + rookies + free_agents]
    infos = [{'name': t['name'], 'tier_idx': TIER_IDX[t['tier']], 'notoriety': t['notoriety']}
             for t in teams]
    openings = [TEAM_SIZE - len(t['roster']) for t in teams]
    roster_of = {index[p['pid']]: ti for ti, t in enumerate(teams) for p in t['roster']}
    last_tier = {index[p['pid']]: played_in[p['pid']] for t in teams for p in t['roster']} \
        if call_ups_by_last_tier else None
    signings, n_rounds = signing_rounds(infos, openings, V, available, cut_by, rng,
                                        roster_of if call_ups else None, last_tier,
                                        relegated_call_ups if call_ups_by_last_tier else 0,
                                        call_up_cap)
    log['signings'], log['rounds'] = [], n_rounds
    signed = set()
    for rnd, ti, pi, from_ti in signings:
        p = everyone[pi]
        if from_ti is not None:
            teams[from_ti]['roster'].remove(p)
        kind = ('call-up' if from_ti is not None else 'rookie' if p['entry'] == year else
                'cut this year' if pi in cut_by else 'unsigned pool')
        log['signings'].append({'player': p, 'team': teams[ti]['name'], 'round': rnd, 'kind': kind,
                                'from': teams[from_ti]['name'] if from_ti is not None else
                                cut_team.get(p['pid']), 'value': float(V[ti, pi]),
                                'was_under_contract': kind == 'call-up' and under_contract(p, year),
                                'old_contract': p.get('contract') if kind == 'call-up' and under_contract(p, year)
                                else None})
        p['team_since'] = year
        p['unsigned_years'] = 0
        teams[ti]['roster'].append(p)
        signed.add(pi)
    log['walk_ons'] = []
    for t in teams:
        while len(t['roster']) < TEAM_SIZE:
            name = name_gen.generate_unique(names) if name_gen else None
            if name:
                names.add(name)
            w = make_rookie(year, rng, taken, dev=dev, name=name)
            w['team_since'] = year
            t['roster'].append(w)
            log['walk_ons'].append({'player': w, 'team': t['name']})
    pool = [everyone[i] for i in available if i not in signed]
    for p in pool:
        p['unsigned_years'] += 1
        p['tier'] = None
        p['team'] = None
        p['contract'] = None
    log['unsigned'] = pool

    # Contracts: every signing gets one, as does every player the GM kept
    # whose contract had run out (re-signed); walk-ons get one season
    log['resigned'] = []
    if contracts:
        team_pos = {t['name']: ti for ti, t in enumerate(teams)}

        def sign(p, ti):
            pi = index[p['pid']]
            years, gm_w, pl_w = negotiate(teams[ti]['gm'].traits['horizon'], vm['next'][ti, pi],
                                          vm['proj3'][ti, pi], season_of(p, year), rng, contracts)
            p['contract'] = new_contract(teams[ti]['name'], year, years)
            return {'gm_wanted': gm_w, 'player_wanted': pl_w}

        for s in log['signings']:
            s.update(sign(s['player'], team_pos[s['team']]))
        for ti, t in enumerate(teams):
            for p in t['roster']:
                if p['team_since'] < year and not under_contract(p, year):
                    terms = sign(p, ti)
                    log['resigned'].append({'player': p, 'team': t['name'], **terms})
        for w in log['walk_ons']:
            w['player']['contract'] = new_contract(w['team'], year, 1)
    log['contracts_on'] = bool(contracts)

    # 7. Development (players past their first season)
    log['development'], changes = [], []
    for t in teams:
        for p in t['roster']:
            p['tier'] = t['tier']
            p['team'] = t['name']
    for p in [p for t in teams for p in t['roster']] + pool:
        season = season_of(p, year)
        if season > 1:
            before = dict(p['attrs'])
            p['attrs'], detail = offseason_change(p['attrs'], p['traits'], season, p['tier'], rng, dev)
            changes.append(detail['change'])
            log['development'].append({'player': p, 'before': before, 'after': dict(p['attrs']),
                                       'detail': detail})

    log['pool'] = pool
    log['_V'], log['_everyone'], log['_changes'] = V, everyone, changes
    return log


# ---------------------------------------------------------------- divisions

def assign_divisions(teams, old_division):
    """{team name: division} with 8 teams in each division of each tier, as
    build_schedule needs. A team's cost in a division is its distance (in
    degrees) from the division's centre (the teams staying in it, in this
    tier: divisions are loose regions that differ by tier), plus
    STAY_PENALTY for leaving its division if it stayed in its tier, so teams
    that changed tier are the first to move. Teams start in last season's
    division; while one has too many, the cheapest move out of it is made;
    then pairs of teams swap divisions while that lowers the total cost.
    teams: [team dict] with 'tier' (next season) and 'last_tier'."""
    from team_locations import TEAM_LOCATIONS as LOC

    def dist(a, b):
        (la1, lo1), (la2, lo2) = a, b
        return np.hypot(la1 - la2, (lo1 - lo2) * np.cos(np.radians((la1 + la2) / 2)))

    division = dict(old_division)
    per = 8                              # teams per division (build_schedule)
    for tier in TIERS:
        names = [t['name'] for t in teams if t['tier'] == tier]
        moved = {t['name'] for t in teams if t['tier'] == tier and t.get('last_tier') != tier}
        centre = {d: tuple(np.mean([LOC[n] for n in names if n not in moved and old_division[n] == d]
                                   or [LOC[n] for n in names if old_division[n] == d], axis=0))
                  for d in DIVISIONS}

        def cost(n, d):
            stay = 0 if d == old_division[n] or n in moved else STAY_PENALTY
            return dist(LOC[n], centre[d]) + stay

        while True:
            count = Counter(division[n] for n in names)
            over = [d for d in DIVISIONS if count[d] > per]
            if not over:
                break
            under = [d for d in DIVISIONS if count[d] < per]
            _, n, d = min((cost(n, d) - cost(n, division[n]), n, d)
                          for n in names if division[n] in over for d in under)
            division[n] = d
        improved = True
        while improved:
            improved = False
            for i, a in enumerate(names):
                for b in names[i + 1:]:
                    da, db = division[a], division[b]
                    if da != db and cost(a, db) + cost(b, da) < cost(a, da) + cost(b, db) - 1e-9:
                        division[a], division[b] = db, da
                        improved = True
    return division


# ---------------------------------------------------------------- the real league

SNAP_FILES = ('season_all_tiers.pkl', 'player_db.pkl', 'gms.json')


def snapshot(year):
    """Copy the files the offseason before `year` reads into snapshots/pre{year}/
    (once), and return that folder. A file that doesn't exist yet is recorded
    as missing, so a rerun doesn't pick up one this offseason wrote."""
    folder = os.path.join('snapshots', f'pre{year}')
    if not os.path.isdir(folder):
        os.makedirs(folder)
        missing = []
        for f in SNAP_FILES:
            if os.path.exists(f):
                shutil.copy2(f, folder)
            else:
                missing.append(f)
        with open(os.path.join(folder, 'missing.json'), 'w') as fh:
            json.dump(missing, fh)
        print(f'Backed up {", ".join(f for f in SNAP_FILES if f not in missing)} to {folder}/')
    return folder


def load_player_db(path):
    import __main__
    from player import PlayerDB
    __main__.PlayerDB = PlayerDB          # older entries were pickled from main.py
    with open(path, 'rb') as f:
        return pickle.load(f)


def load_league(year, folder, rng, dev):
    """The league at the end of season year-1, as run_offseason's inputs."""
    import player, team, match, tourney  # noqa: F401  (classes for unpickling)
    import pandas as pd
    from offseason_harness import team_since as team_since_from_lines
    from promotion import season_moves
    from season_stats import load_history_lines

    with open(os.path.join(folder, 'season_all_tiers.pkl'), 'rb') as f:
        season = pickle.load(f)
    db = load_player_db(os.path.join(folder, 'player_db.pkl'))
    by_id = {e.player_id: e for e in db}
    history = load_history_lines()
    lines_by_year = {y: dict(history[y]) for y in history}
    moves = season_moves(season, list(TIERS))

    players = []
    for tier, data in season.items():
        for t in data['teams']:
            for p in t.players:
                players.append({
                    'pid': p.pid, 'entry': 2000 + int(p.pid[-2:]), 'tier': tier, 'team': t.team_name,
                    'attrs': {'Aim': p.aimmax, 'Speed': p.speedmax, 'Throw': p.throwmax, 'Hands': p.handsmax}})
    # Hidden traits are drawn once, the first time a player goes through an
    # offseason, and kept in player_db after that (the same draw order as
    # the harness, so the harness with seed Y reproduces this offseason)
    for p in players:
        e = by_id.get(p['pid'])
        saved = getattr(e, 'traits', None) if e else None
        if saved:
            p['traits'] = saved
            p['team_since'] = e.team_since
            p['hype'] = e.hype
        else:
            p['traits'] = existing_player_traits(p['attrs'], season_of(p, year), rng, dev)
            p['team_since'] = team_since_from_lines(p['pid'], p['team'], history, year - 1)
            p['hype'] = draw_hype(rng)
        p['unsigned_years'] = 0
        p['background'] = p['traits']['background']
        p['name'] = e.name if e else None
        p['contract'] = getattr(e, 'contract', None) if e else None

    pool = []
    for e in db:
        if getattr(e, 'status', None) == 'unsigned':
            pool.append({'pid': e.player_id, 'name': e.name, 'entry': 2000 + int(e.player_id[-2:]),
                         'attrs': dict(e.ratings), 'traits': e.traits, 'hype': e.hype,
                         'background': e.background, 'unsigned_years': e.unsigned_years,
                         'team_since': None, 'tier': None, 'team': None, 'contract': None})

    df = pd.read_csv(f'allteams{year - 1}.csv')
    teams = [{'name': r.Team, 'tier': r.Level, 'last_tier': r.Level, 'division': r.Division,
              'notoriety': float(r.Notoriety), 'roster': []} for r in df.itertuples()]
    by_name = {t['name']: t for t in teams}
    for p in players:
        by_name[p['team']]['roster'].append(p)
    return teams, pool, moves, lines_by_year, db


def load_gms(teams, year, folder, rng, gm_params, name_gen, names):
    """Every team's GM: from gms.json, or new ones (first offseason)."""
    path = os.path.join(folder, 'gms.json')
    saved = {}
    if os.path.exists(path):
        with open(path) as f:
            saved = {g['team']: g for g in json.load(f)}
    for t in teams:
        g = saved.get(t['name'])
        if g:
            t['gm'] = GM(team=g['team'], hired=g['hired'], traits=g['traits'], name=g['name'],
                         tier_offsets=np.array(g['tier_offsets']), k=g['k'],
                         aging_scale=g['aging_scale'], record=g.get('record', []))
        else:
            name = name_gen.generate_unique(names)
            names.add(name)
            t['gm'] = make_gm(t['name'], year, rng, gm_params, name=name.title())


def gm_json(g):
    return {'team': g.team, 'name': g.name, 'hired': g.hired,
            'traits': {k: round(v, 4) for k, v in g.traits.items()},
            'tier_offsets': [round(float(x), 2) for x in g.tier_offsets],
            'k': round(g.k, 2), 'aging_scale': round(g.aging_scale, 4), 'record': g.record}


def _num(x, nd=2):
    return None if x is None or (isinstance(x, float) and np.isnan(x)) else round(float(x), nd)


def _attrs(a):
    return {k: round(float(a[k]), 1) for k in ATTRS}


def build_log(log, teams, division, year, skills, report_rng, scout_params=ScoutParams()):
    """The offseason as JSON for the app: every step, in order. Ratings and
    hidden traits are included (the app decides what to reveal); GMs' views
    are their values and scouting grades."""
    team_names = [t['name'] for t in teams]

    def who(p):
        return {'pid': p['pid'], 'name': p.get('name'), 'season': season_of(p, year)}

    # Scouting reports on players without stats: each team's grades, and the
    # consensus report (with attribute grades and text) the app shows.
    # Attribute grades use their own random stream, so they don't change
    # anything the GMs decided.
    reports = []
    for p, cur, ups in log['scouted']:
        fade = scout_params.hype_fade ** (year - p['entry'])
        attr_grades = {}
        for a in ATTRS:
            _, best, worst = scout_params.attr
            sd = worst + (best - worst) * np.asarray(skills)
            vals = p['attrs'][a] + fade * p['hype']['attrs'][a] + report_rng.normal(size=len(sd)) * sd
            attr_grades[a] = round(float(np.mean([current_grade(v) for v in vals])))
        cons_cur, cons_ups = round(float(np.mean(cur))), round(float(np.mean(ups)))
        reports.append({**who(p), 'background': p['background'], 'rookie': p['entry'] == year,
                        'consensus': {'current': cons_cur, 'upside': cons_ups, 'attrs': attr_grades,
                                      'text': report_text(cons_cur, cons_ups, attr_grades, p['background'])},
                        'by_team': {n: [int(c), int(u)] for n, c, u in zip(team_names, cur, ups)}})

    rosters = {t['name']: [p['pid'] for p in sorted(t['roster'], key=lambda p: -overall(p['attrs']))]
               for t in teams}
    by_tier = defaultdict(list)
    for t in teams:
        by_tier[t['tier']] += [overall(p['attrs']) for p in t['roster']]
    return {
        'year': year,
        'steps': ['moves', 'retirements', 'rookie_class', 'cuts', 'cut_decisions',
                  'signings', 'development', 'rosters'],
        'moves': [{'team': n, 'from': a, 'to': b, 'division': division[n]} for n, a, b in log['moves']],
        'retirements': [{**who(r['player']), 'season': r['season'], 'team': r['team'],
                         'chance': _num(r['chance'], 3), 'reasons': r['reasons'], 'contract': r.get('contract'),
                         'rating': _num(overall(r['player']['attrs']), 1)} for r in log['retired']],
        'gave_up': [{**who(r['player']), 'season': r['season'], 'chance': _num(r['chance'], 3),
                     'unsigned_years': r['player']['unsigned_years']} for r in log['gave_up']],
        'rookie_class': [{**who(p), 'background': p['background'], 'attrs': _attrs(p['attrs']),
                          'rating': _num(overall(p['attrs']), 1),
                          'ceiling': _num(overall(p['traits']['ceiling']), 1)} for p in log['rookies']],
        'scouting': reports,
        'cuts': [{**who(c['player']), 'team': c['team'], 'reason': c['reason'], 'gm_value': _num(c['value'], 1),
                  'seasons_with_team': c['tenure'], 'rating': _num(overall(c['player']['attrs']), 1),
                  'contract': c.get('contract')}
                 for c in log['cuts']],
        'contracts_on': log.get('contracts_on', False),
        'refused_release': [{**who(r['player']), 'team': r['team'], 'through': r['through'],
                             'rating': _num(overall(r['player']['attrs']), 1)} for r in log.get('refused', [])],
        'resigned': [{**who(r['player']), 'team': r['team'], **r['player']['contract'],
                      'gm_wanted': r['gm_wanted'], 'player_wanted': r['player_wanted'],
                      'rating': _num(overall(r['player']['attrs']), 1)} for r in log.get('resigned', [])],
        'contracts': {p['pid']: p['contract'] for t in teams for p in t['roster'] if p.get('contract')},
        'cut_decisions': [{**who(c['player']), 'team': c['team'], 'left_league': True}
                          for c in log['cut_left']],
        'signings': [{**who(s['player']), 'team': s['team'], 'round': s['round'], 'kind': s['kind'],
                      'from': s['from'], 'gm_value': _num(s['value'], 1),
                      'rating': _num(overall(s['player']['attrs']), 1),
                      'years': (s['player'].get('contract') or {}).get('years'),
                      'old_contract': s.get('old_contract')} for s in log['signings']],
        'signing_rounds': log['rounds'],
        'walk_ons': [{**who(w['player']), 'team': w['team']} for w in log['walk_ons']],
        'unsigned': [{**who(p), 'unsigned_years': p['unsigned_years'],
                      'rating': _num(overall(p['attrs']), 1)} for p in log['unsigned']],
        'development': [{**who(d['player']), 'team': d['player']['team'], 'tier': d['player']['tier'],
                         'before': _attrs(d['before']), 'after': _attrs(d['after']),
                         'change': _num(d['detail']['change'], 1),
                         'shock': _num(d['detail']['shock'], 1)} for d in log['development']],
        'rosters': rosters,
        'tiers': drift_report(by_tier),
    }


def update_player_db(db, log, teams, year):
    """Add rookies to player_db and record every player's state: status
    (active / unsigned / retired / left), ratings, hidden traits, history.
    Existing seasons and stats are left as they are."""
    from player import PlayerDB
    by_id = {e.player_id: e for e in db}

    def entry(p):
        e = by_id.get(p['pid'])
        if e is None:
            e = PlayerDB(p['pid'], p['name'], year)
            db.append(e)
            by_id[p['pid']] = e
        if not hasattr(e, 'history'):
            e.history = []
        return e

    def store(p, status):
        e = entry(p)
        e.status = status
        e.ratings = _attrs(p['attrs'])
        e.traits = p['traits']
        e.background = p['background']
        e.hype = p['hype']
        e.unsigned_years = p['unsigned_years']
        e.team_since = p.get('team_since')
        e.contract = p.get('contract')
        return e

    def event(p, **kw):
        entry(p).history.append({'year': year, **kw})

    for r in log['retired']:
        store(r['player'], 'retired')
        event(r['player'], event='retired', team=r['team'])
    for r in log['gave_up']:
        store(r['player'], 'retired')
        event(r['player'], event='retired', team=None)
    for c in log['cuts']:
        event(c['player'], event='cut', team=c['team'], reason=c['reason'])
    for c in log['cut_left']:
        store(c['player'], 'left')
        event(c['player'], event='left the league', team=c['team'])
    for p in log['rookies']:
        event(p, event='entered', background=p['background'])
    for w in log['walk_ons']:
        event(w['player'], event='entered', background=w['player']['background'])
    for s in log['signings']:
        c = s['player'].get('contract')
        event(s['player'], event='signed', team=s['team'], kind=s['kind'], **{'from': s['from']},
              **({'years': c['years'], 'through': c['through']} if c else {}))
    for r in log.get('resigned', []):
        c = r['player']['contract']
        event(r['player'], event='re-signed', team=r['team'], years=c['years'], through=c['through'])
    for r in log.get('refused', []):
        event(r['player'], event='refused a release', team=r['team'], through=r['through'])
    for t in teams:
        for p in t['roster']:
            store(p, 'active')
    for p in log['unsigned']:
        store(p, 'unsigned')
        event(p, event='unsigned')
    for e in db:              # players who left before the offseasons began
        if not hasattr(e, 'status'):
            e.status = 'left'
            e.history = []
            e.contract = None


def write_outputs(year, teams, division, log, db, skills):
    json.dumps(build_log(log, teams, division, year, skills, np.random.default_rng([year, 1])),
               default=_json_default)     # fail here, before any file is written
    rows = []
    for t in teams:
        for p in sorted(t['roster'], key=lambda p: -overall(p['attrs'])):
            a = _attrs(p['attrs'])
            rows.append({'Name': p['pid'], 'Team': t['name'], 'Overall': round(overall(a), 2),
                         'Aim': a['Aim'], 'Throw': a['Throw'], 'Speed': a['Speed'], 'Hands': a['Hands']})
    import pandas as pd
    pd.DataFrame(rows).to_csv(f'roster{year}.csv', index=False)
    team_rows = [{'Team': t['name'], 'Level': t['tier'], 'Division': division[t['name']],
                  'Notoriety': t['notoriety'],
                  'Score': np.mean([overall(p['attrs']) for p in t['roster']])} for t in teams]
    team_rows.sort(key=lambda r: (r['Level'], DIVISIONS.index(r['Division']), -r['Score']))
    pd.DataFrame(team_rows).to_csv(f'allteams{year}.csv', index=False)

    update_player_db(db, log, teams, year)
    with open('player_db.pkl', 'wb') as f:
        pickle.dump(db, f)
    with open('gms.json', 'w') as f:
        json.dump([gm_json(t['gm']) for t in teams], f, indent=1)
    os.makedirs('offseason', exist_ok=True)
    out = build_log(log, teams, division, year, skills, np.random.default_rng([year, 1]))
    text = json.dumps(out, separators=(',', ':'), default=_json_default)
    with open(os.path.join('offseason', f'offseason_{year}.json'), 'w') as f:
        f.write(text)
    print(f'Wrote roster{year}.csv, allteams{year}.csv, player_db.pkl, gms.json, '
          f'offseason/offseason_{year}.json')


def _json_default(x):
    if isinstance(x, np.bool_):
        return bool(x)
    if isinstance(x, np.integer):
        return int(x)
    if isinstance(x, np.floating):
        return float(x)
    if isinstance(x, np.ndarray):
        return x.tolist()
    raise TypeError(type(x))


def summary(log, teams, division, old_division):
    """Counts only: who did what is for the app's reveal."""
    kinds = Counter(s['kind'] for s in log['signings'])
    cuts = Counter(Counter(c['team'] for c in log['cuts']).values())
    print(f'\nOffseason before {log["year"]}')
    print(f'  Teams changing tier: {len(log["moves"])}; changing division: '
          f'{sum(division[t["name"]] != old_division[t["name"]] for t in teams)}')
    print(f'  Retirements: {len(log["retired"])}; unsigned who gave up: {len(log["gave_up"])}')
    print(f'  Rookie class: {len(log["rookies"])} '
          f'({sum(p["background"] == "College" for p in log["rookies"])} from college)')
    print(f'  Cuts: {len(log["cuts"])} (teams cutting 1 / 2 / 3: {cuts[1]} / {cuts[2]} / {cuts[3]}); '
          f'cut players who left the league: {len(log["cut_left"])}')
    print(f'  Signings: {len(log["signings"])} in {log["rounds"]} rounds: '
          + ', '.join(f'{k} {v}' for k, v in kinds.most_common()))
    print(f'  Walk-ons: {len(log["walk_ons"])}; unsigned: {len(log["unsigned"])}')
    if log.get('contracts_on'):
        lengths = Counter(p['contract']['years'] for t in teams for p in t['roster']
                          if p['contract']['signed'] == log['year'])
        print(f'  Contracts: {len(log["resigned"])} re-signed; release requests turned down: '
              f'{len(log["refused"])}; mutual releases: '
              f'{sum(c["reason"] == "released by mutual agreement" for c in log["cuts"])}; '
              f'new deals of 1/2/3/4 years: ' + ' / '.join(str(lengths[k]) for k in (1, 2, 3, 4)))
    by_tier = defaultdict(list)
    for t in teams:
        by_tier[t['tier']] += [overall(p['attrs']) for p in t['roster']]
    print('  Tiers after development (mean / spread):')
    for r in drift_report(by_tier):
        print(f'    {r["tier"]}: {r["mean"]:.0f} / {r["sd"]:.0f} (2033 start: {r["target_mean"]} / {r["target_sd"]})')
    sizes = Counter(len(t['roster']) for t in teams)
    divs = Counter((t['tier'], division[t['name']]) for t in teams)
    print(f'  Check: roster sizes {dict(sizes)}; divisions of 8: '
          f'{all(v == 8 for v in divs.values()) and len(divs) == 16}')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--year', type=int, default=2034, help='the season the offseason leads into')
    ap.add_argument('--write', action='store_true', help='write the files (default: dry run)')
    ap.add_argument('--contracts', choices=['auto', 'on', 'off'], default='auto',
                    help=f'multi-year contracts: auto (from {CONTRACTS_FROM} on), on or off')
    args = ap.parse_args()
    year = args.year

    from add_new_players_to_db import NameGenerator
    folder = snapshot(year) if args.write else (
        os.path.join('snapshots', f'pre{year}') if os.path.isdir(os.path.join('snapshots', f'pre{year}')) else '.')
    if folder == '.' and os.path.exists(f'roster{year}.csv'):
        ap.error(f'roster{year}.csv exists but snapshots/pre{year}/ does not: the current files '
                 f'may already be after this offseason')
    rng = np.random.default_rng(year)
    random.seed(year)                      # NameGenerator draws from the random module
    dev, gm_params = DevParams(), GMParams()
    teams, pool, moves, lines_by_year, db = load_league(year, folder, rng, dev)
    names = {e.name for e in db}
    name_gen = NameGenerator()
    load_gms(teams, year, folder, rng, gm_params, name_gen, names)
    taken = {e.player_id for e in db}
    old_division = {t['name']: t['division'] for t in teams}

    use = args.contracts == 'on' or (args.contracts == 'auto' and year >= CONTRACTS_FROM)
    log = run_offseason(teams, pool, moves, lines_by_year, year, rng, taken, dev, gm_params,
                        name_gen=name_gen, names=names, contracts=ContractParams() if use else None)
    division = assign_divisions(teams, old_division)
    summary(log, teams, division, old_division)
    if args.write:
        write_outputs(year, teams, division, log, db, [t['gm'].traits['scouting'] for t in teams])
    else:
        print('\nDry run: nothing written (use --write).')


if __name__ == '__main__':
    main()
