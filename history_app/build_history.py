"""Build history_app/data/history.json from every era's source files.

Run from the repository root:

    python history_app/build_history.py

Sources
  history/TeamsTier1-4.xlsx  one sheet per franchise: a row per season 2010-2032
                             (tier, division, points, ranks, playoff finish,
                             tournament wins, weekly points), plus the
                             "Wall of Fame" sheet of every season's honors
  history/mmb30.xlsm         the rule-change notes on its "All Teams" sheet
  season_all_tiers.pkl       the 2033 season (Python simulation)
  player_db.pkl              player names, and 2032 player stats
  2031Archive/SeasonStats.csv  2031 player stats (R simulation)

The app only reads the JSON this writes, so none of the source files are
needed to run it.
"""
import json
import os
import pickle
import sys
from collections import defaultdict

import openpyxl
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'history_app', 'data', 'history.json')
sys.path.insert(0, ROOT)            # the 2033 pickles refer to the simulation's classes

FIRST_YEAR, LAST_SHEET_YEAR, CURRENT_YEAR = 2010, 2032, 2033

# Names the Wall of Fame spells differently from the franchise sheets.
# NE States and Wyo-Mt are the earlier names of Manchester and Billings.
ALIASES = {
    'Sacremento': 'Sacramento', 'Tuscon': 'Tucson', 'Colo Spgs': 'Colo Springs',
    'Colorado Springs': 'Colo Springs', 'Fort Worth': 'Ft. Worth',
    'NE States': 'Manchester', 'Wyo-Mt': 'Billings',
}

# 2023-2026: Tier 1 plus four regional leagues, which the franchise sheets
# record by region and the Wall of Fame by "Western", "Southern", ...
REGIONALS = {'West': 'Western', 'South': 'Southern', 'Midwest': 'Midwestern', 'East': 'Eastern'}
REGION_OF = {v: k for k, v in REGIONALS.items()}


def league_name(tier):
    return f'{REGIONALS[tier]} Regional' if tier in REGIONALS else tier


def league_level(tier):
    """1 for Tier 1, 2 for Tier 2 and the regionals, and so on."""
    return 2 if tier in REGIONALS else int(tier.split()[-1])


def era_of(year):
    if year <= 2022:
        return 'Three tiers'
    if year <= 2026:
        return 'Tier 1 and regional leagues'
    return 'Four tiers'


def clean(v):
    """JSON-friendly numbers: whole floats become ints, numpy scalars become Python."""
    if v is None:
        return None
    if hasattr(v, 'item'):
        v = v.item()
    if isinstance(v, float):
        if v != v:
            return None
        return int(v) if v.is_integer() else round(v, 4)
    return v


# ---------------------------------------------------------------- franchises

def read_franchise_sheets():
    seasons = []
    for i in range(1, 5):
        wb = openpyxl.load_workbook(os.path.join(ROOT, 'history', f'TeamsTier{i}.xlsx'),
                                    read_only=True, data_only=True)
        for ws in wb.worksheets:
            if ws.title in ('Stats', 'Wall of Fame'):
                continue
            team = ws.title
            prev = None
            for r in ws.iter_rows(min_row=2, values_only=True):
                if not isinstance(r[0], (int, float)) or r[0] < FIRST_YEAR:
                    continue
                year = int(r[0])
                if prev is not None and year <= prev:
                    year = prev + 1          # a mislabelled year (Philadelphia's 2033 row reads 2032)
                prev = year
                if year > LAST_SHEET_YEAR or r[3] is None:
                    continue                 # the 2033 row is blank; 2033 comes from the pickle
                weeks = [clean(v) for v in r[8:28]]
                while weeks and weeks[-1] is None:
                    weeks.pop()
                po = r[6]
                seasons.append({
                    'team': team, 'year': year, 'tier': r[1], 'division': r[2],
                    'points': clean(r[3]), 'div_rank': clean(r[4]), 'tier_rank': clean(r[5]),
                    'playoff': clean(po) if isinstance(po, (int, float)) else None,
                    'relegated': po == 'R',
                    'tourney_wins': clean(r[7]),
                    'weeks': weeks,
                })
    return seasons


def read_wall_of_fame(known_teams):
    """[{year, league, award, place, team, name}] from the Wall of Fame sheet:
    three blocks of label + year columns, one block per league format."""
    ws = openpyxl.load_workbook(os.path.join(ROOT, 'history', 'TeamsTier1.xlsx'),
                                read_only=True, data_only=True)['Wall of Fame']
    rows = list(ws.iter_rows(values_only=True))
    blocks = [(0, range(1, 14)), (15, range(16, 20)), (21, range(22, 28))]
    honors, unknown = [], set()
    for label_col, cols in blocks:
        years = {c: int(rows[0][c]) for c in cols}
        playoff_count = defaultdict(int)
        for r in rows[2:]:
            label = r[label_col] if label_col < len(r) else None
            if not label:
                continue
            league, award, place, division = parse_label(label)
            for c in cols:
                name = r[c] if c < len(r) else None
                if not name:
                    continue
                name = str(name).strip()
                team = ALIASES.get(name, name)
                if team not in known_teams:
                    unknown.add(name)
                year = years[c]
                entry = {'year': year, 'league': league, 'award': award, 'place': place,
                         'division': division, 'team': team}
                if name != team and name in ('NE States', 'Wyo-Mt'):
                    entry['as_name'] = name
                if award == 'Playoffs':
                    playoff_count[(year, league)] += 1
                honors.append(entry)
    if unknown:
        print('Wall of Fame names with no franchise sheet:', sorted(unknown))
    return honors


PLACES = [('Scoring Champions', 'Scoring', 1), ('Scoring Runners-Up', 'Scoring', 2),
          ('Scoring Third Place', 'Scoring', 3), ('Second Place', 'Finish', 2),
          ('Third Place', 'Finish', 3), ('Fourth Place', 'Finish', 4),
          ('Runners-Up', 'Division', 2), ('Playoffs', 'Playoffs', None),
          ('Champions', 'Finish', 1)]


def parse_label(label):
    """'Tier 2 West Runners-Up' -> ('Tier 2', 'Division', 2, 'West');
    'Northwest Champions' (a regional sub-division) -> ('?', 'Division', 1, 'Northwest')."""
    for suffix, award, place in PLACES:
        if label.endswith(suffix):
            head = label[: -len(suffix)].strip()
            break
    else:
        raise ValueError(label)
    if head.startswith('Tier '):
        league, division = head[:6], head[6:].strip() or None
    elif head in REGION_OF:
        league, division = f'{head} Regional', None
    else:                                          # a regional's own division
        league, division = None, head
    if division and award == 'Finish':
        award = 'Division'
    return league, award, place, division


def attach_regional_divisions(honors, seasons):
    """Regional sub-division honors (e.g. 'Northwest Champions') name no league;
    take it from the team's league that season."""
    tier_of = {(s['team'], s['year']): s['tier'] for s in seasons}
    for h in honors:
        if h['league'] is None:
            tier = tier_of.get((h['team'], h['year']))
            h['league'] = league_name(tier) if tier else 'Regional'


def read_rule_changes():
    ws = openpyxl.load_workbook(os.path.join(ROOT, 'history', 'mmb30.xlsm'),
                                read_only=True, data_only=True)['All Teams']
    lines = [r[22] for r in ws.iter_rows(values_only=True) if len(r) > 22 and r[22]]
    changes, current = [], None
    for line in lines:
        text = str(line)
        head = text.strip()
        if head[:4].isdigit() and ('Change' in head):
            current = {'year': int(head[:4]), 'changes': []}
            changes.append(current)
        elif current is not None:
            indent = len(text) - len(text.lstrip())
            current['changes'].append({'text': head.lstrip('-').strip(), 'sub': indent > 0})
    return changes


# ---------------------------------------------------------------- 2033

def read_2033():
    from league import record_key, H2H_WEEKS, FIRST_TOURNEY_WEEK, TOURNEY_TYPES
    from playoffs import playoff_seeds
    with open(os.path.join(ROOT, 'season_all_tiers.pkl'), 'rb') as f:
        data = pickle.load(f)

    week_labels = [str(w) for w in H2H_WEEKS] + [str(FIRST_TOURNEY_WEEK + i) for i in range(len(TOURNEY_TYPES))]
    seasons, honors, player_rows = [], [], []
    tiers = sorted(data)
    for tier in tiers:
        d = data[tier]
        teams = d['teams']
        ranked = sorted(teams, key=lambda t: record_key(t.score, t.games))
        tier_rank = {t: i + 1 for i, t in enumerate(ranked)}
        div_rank = {}
        by_div = defaultdict(list)
        for t in ranked:
            by_div[t.division].append(t)
        for div, ts in by_div.items():
            for i, t in enumerate(ts):
                div_rank[t] = i + 1

        # Playoff finish: Final Four order, then Round 2 and Round 1 exits by seed
        seeds = d.get('playoff_seeds') or playoff_seeds(teams)
        rounds = d.get('playoff_rounds', [])
        finish = {}
        if len(rounds) == 3:
            for i, t in enumerate(rounds[2].finish_order):
                finish[t] = i + 1
            nxt = 5
            for rnd in (rounds[1], rounds[0]):
                for t in sorted([t for t in rnd.team_list if t not in rnd.advancers], key=seeds.index):
                    finish[t] = nxt
                    nxt += 1
        relegate = set(ranked[-4:]) if tier != tiers[-1] else set()

        for t in teams:
            seasons.append({
                'team': t.team_name, 'year': CURRENT_YEAR, 'tier': tier, 'division': t.division,
                'points': clean(sum(t.score)), 'div_rank': div_rank[t], 'tier_rank': tier_rank[t],
                'playoff': finish.get(t), 'relegated': t in relegate,
                'tourney_wins': t.score[len(H2H_WEEKS):].count(21),
                'weeks': [clean(v) for v in t.score], 'week_labels': week_labels,
            })

        def add(award, place, team, division=None):
            honors.append({'year': CURRENT_YEAR, 'league': tier, 'award': award, 'place': place,
                           'division': division, 'team': team.team_name})
        if len(rounds) == 3:
            for i, t in enumerate(rounds[2].finish_order[:4]):
                add('Finish', i + 1, t)
            for t in seeds:
                if t not in rounds[2].finish_order:
                    add('Playoffs', None, t)
        for i, t in enumerate(ranked[:3]):
            add('Scoring', i + 1, t)
        for div, ts in by_div.items():
            for i, t in enumerate(ts[:2]):
                add('Division', i + 1, t, div)

        for t in teams:
            for p in t.players:
                for s in p.all_stats:
                    player_rows.append({'id': p.pid, 'name': p.name, 'team': t.team_name,
                                        'tier': tier, 'week': s['Week'], **{k: s.get(k) for k in (
                                            'GP', 'Throws', 'Hits', 'Blocked', 'Caught', 'Targeted',
                                            'Hit', 'Blocks', 'Catches', 'Aim', 'Throw', 'Speed', 'Hands')}})
    return seasons, honors, player_rows


# ---------------------------------------------------------------- players

STAT_KEYS = ['GP', 'Throws', 'Hits', 'Caught', 'Blocked', 'Misses',
             'Targeted', 'HitA', 'Dodges', 'Blocks', 'Catches']
RATING_KEYS = ['Aim', 'Throw', 'Speed', 'Hands']


def season_line(df):
    """Sum a player's weekly rows into one season line; ratings are the last week's."""
    line = {k: int(df[k].sum()) for k in STAT_KEYS}
    last = df.iloc[-1]
    line.update({k: clean(round(float(last[k]), 1)) for k in RATING_KEYS})
    line['Overall'] = clean(round(sum(line[k] for k in RATING_KEYS) / 4, 1))
    return line


def read_players(seasons, player_rows_2033):
    from player import PlayerDB
    import __main__
    __main__.PlayerDB = PlayerDB      # older player_db entries were pickled from main.py
    with open(os.path.join(ROOT, 'player_db.pkl'), 'rb') as f:
        db = pickle.load(f)
    names = {p.player_id: p.name for p in db}
    tier_of = {(s['team'], s['year']): s['tier'] for s in seasons}

    lines = []

    # 2031: weekly rows from the R simulation
    s31 = pd.read_csv(os.path.join(ROOT, '2031Archive', 'SeasonStats.csv'))
    s31 = s31.sort_values('Week')
    for pid, df in s31.groupby('Name'):
        team = df.iloc[-1]['Team']
        lines.append({'id': pid, 'year': 2031, 'team': team, 'tier': tier_of.get((team, 2031)),
                      **season_line(df)})

    # 2032: the player database's weekly stats
    for p in db:
        if not p.seasons:
            continue
        s = p.seasons
        df = p.stats
        lines.append({'id': p.player_id, 'year': s['year'], 'team': s['team'], 'tier': s['tier'],
                      **season_line(df)})

    # 2033: the season pickle's weekly stats (the same counts under 2033's names)
    df33 = pd.DataFrame(player_rows_2033)
    df33['HitA'] = df33['Hit']
    df33['Misses'] = df33['Throws'] - df33['Hits'] - df33['Blocked'] - df33['Caught']
    df33['Dodges'] = df33['Targeted'] - df33['HitA'] - df33['Blocks'] - df33['Catches']
    for pid, df in df33.groupby('id', sort=False):
        df = df.sort_values('week')
        team = df.iloc[-1]['team']
        names.setdefault(pid, df.iloc[-1]['name'])
        lines.append({'id': pid, 'year': CURRENT_YEAR, 'team': team, 'tier': df.iloc[-1]['tier'],
                      **season_line(df)})

    players = {}
    for ln in lines:
        pid = ln['id']
        players.setdefault(pid, {'id': pid, 'name': names.get(pid)})
    yeargroups = {p.player_id: str(p.yeargroup) for p in db}
    for pid, p in players.items():
        yg = yeargroups.get(pid) or pid[-2:]
        p['rookie_year'] = 2000 + int(yg[-2:]) if yg[-2:].isdigit() else None
    return players, lines


# ---------------------------------------------------------------- assemble

def mark_movement(seasons):
    """Promoted / relegated / re-org between consecutive seasons."""
    by_team = defaultdict(dict)
    for s in seasons:
        by_team[s['team']][s['year']] = s
    for team, years in by_team.items():
        for year, s in years.items():
            nxt = years.get(year + 1)
            s['next_tier'] = nxt['tier'] if nxt else None
            s['move'] = None
            if not nxt:
                continue
            if year + 1 in (2023, 2027):       # the league was reorganised
                if league_level(nxt['tier']) != league_level(s['tier']) or nxt['tier'] != s['tier']:
                    s['move'] = 'reorg'
                continue
            a, b = league_level(s['tier']), league_level(nxt['tier'])
            if b < a:
                s['move'] = 'up'
            elif b > a:
                s['move'] = 'down'


def build():
    seasons = read_franchise_sheets()
    teams = sorted({s['team'] for s in seasons})
    honors = read_wall_of_fame(set(teams))
    attach_regional_divisions(honors, seasons)

    s33, h33, p33 = read_2033()
    seasons += s33
    honors += h33
    mark_movement(seasons)

    for s in seasons:
        s['league'] = league_name(s['tier'])
        s['level'] = league_level(s['tier'])
    for h in honors:
        if h['league'] in REGIONALS:
            h['league'] = league_name(h['league'])

    players, player_seasons = read_players(seasons, p33)

    years = sorted({s['year'] for s in seasons})
    leagues = {}
    for y in years:
        names = sorted({(s['level'], s['league']) for s in seasons if s['year'] == y})
        leagues[y] = [{'name': n, 'level': lv,
                       'divisions': sorted({s['division'] for s in seasons
                                            if s['year'] == y and s['league'] == n})}
                      for lv, n in names]

    out = {
        'years': years,
        'current_year': CURRENT_YEAR,
        'eras': {y: era_of(y) for y in years},
        'leagues': leagues,
        'teams': teams,
        'seasons': seasons,
        'honors': honors,
        'rule_changes': read_rule_changes(),
        'players': players,
        'player_seasons': player_seasons,
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w') as f:
        json.dump(out, f, separators=(',', ':'), default=clean)
    print(f'{len(seasons)} team seasons, {len(honors)} honors, {len(players)} players, '
          f'{len(player_seasons)} player seasons -> {os.path.relpath(OUT, ROOT)}')


if __name__ == '__main__':
    build()
