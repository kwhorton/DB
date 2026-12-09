"""League history: every season from 2010 to the present.

    python history_app/build_history.py   # once, and after each new season
    python history_app/app.py             # then open http://localhost:5001

Reads only history_app/data/history.json, which build_history.py writes.
"""
import json
import os
from collections import Counter, defaultdict

from flask import Flask, abort, redirect, render_template, request, url_for

HERE = os.path.dirname(os.path.abspath(__file__))

with open(os.path.join(HERE, 'data', 'history.json')) as f:
    H = json.load(f)

YEARS = H['years']
CURRENT = H['current_year']
LEAGUES = {int(y): v for y, v in H['leagues'].items()}
ERAS = {int(y): v for y, v in H['eras'].items()}
SEASONS = H['seasons']
HONORS = H['honors']
PLAYERS = H['players']
PLAYER_SEASONS = H['player_seasons']

by_year_league = defaultdict(list)
by_team = defaultdict(list)
for s in SEASONS:
    by_year_league[(s['year'], s['league'])].append(s)
    by_team[s['team']].append(s)
for v in by_team.values():
    v.sort(key=lambda s: s['year'])
TEAMS = sorted(by_team)
season_of = {(s['team'], s['year']): s for s in SEASONS}

honors_by_team = defaultdict(list)
honors_by_year_league = defaultdict(list)
for h in HONORS:
    honors_by_team[h['team']].append(h)
    honors_by_year_league[(h['year'], h['league'])].append(h)

player_lines = defaultdict(list)
roster = defaultdict(list)                     # (team, year) -> player lines
for p in PLAYER_SEASONS:
    player_lines[p['id']].append(p)
    roster[(p['team'], p['year'])].append(p)
for v in player_lines.values():
    v.sort(key=lambda p: p['year'])
PLAYER_YEARS = sorted({p['year'] for p in PLAYER_SEASONS})

app = Flask(__name__, root_path=HERE)
app.config['TEMPLATES_AUTO_RELOAD'] = True


# ---------------------------------------------------------------- helpers

def ordinal(n):
    if n is None:
        return ''
    n = int(n)
    suffix = 'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')
    return f'{n}{suffix}'


FINISH_NAMES = {1: 'Champion', 2: 'Runner-up', 3: 'Third place', 4: 'Fourth place'}


def finish_label(place):
    if place is None:
        return ''
    return FINISH_NAMES.get(place, f'Playoffs ({ordinal(place)})')


def player_name(pid):
    p = PLAYERS.get(pid) or {}
    return (p.get('name') or pid).title() if p.get('name') else pid


def pct(a, b):
    return a / b if b else 0


app.jinja_env.filters['ordinal'] = ordinal
app.jinja_env.filters['finish'] = finish_label
app.jinja_env.globals.update(player_name=player_name, CURRENT=CURRENT, YEARS=YEARS,
                             ERAS=ERAS, PLAYER_YEARS=PLAYER_YEARS)


def week_labels(season):
    return season.get('week_labels') or [str(i + 1) for i in range(len(season['weeks']))]


def league_summary(year, league):
    """Champion, finish places, scoring leaders and division winners for one league-season."""
    hs = honors_by_year_league[(year, league)]
    out = {'finish': {}, 'scoring': {}, 'divisions': defaultdict(dict), 'playoffs': []}
    for h in hs:
        if h['award'] == 'Finish':
            out['finish'][h['place']] = h
        elif h['award'] == 'Scoring':
            out['scoring'][h['place']] = h
        elif h['award'] == 'Division':
            out['divisions'][h['division']][h['place']] = h
        elif h['award'] == 'Playoffs':
            out['playoffs'].append(h)
    out['divisions'] = dict(out['divisions'])
    return out


def champions_table():
    """[(year, [(league, champion honor), ...])] newest first."""
    rows = []
    for y in reversed(YEARS):
        cells = []
        for lg in LEAGUES[y]:
            champ = next((h for h in honors_by_year_league[(y, lg['name'])]
                          if h['award'] == 'Finish' and h['place'] == 1), None)
            cells.append((lg['name'], champ))
        rows.append((y, cells))
    return rows


def franchise_summary(team):
    ss = by_team[team]
    hs = honors_by_team[team]
    fin = [h for h in hs if h['award'] == 'Finish']
    t1 = [s for s in ss if s['level'] == 1]
    return {
        'team': team,
        'current': ss[-1]['league'] if ss else None,
        'current_level': ss[-1]['level'] if ss else 9,
        'seasons': len(ss),
        'tier1_seasons': len(t1),
        'titles': sum(1 for h in fin if h['place'] == 1),
        'tier1_titles': sum(1 for h in fin if h['place'] == 1 and h['league'] == 'Tier 1'),
        'final_fours': len(fin),
        'scoring_titles': sum(1 for h in hs if h['award'] == 'Scoring' and h['place'] == 1),
        'division_titles': sum(1 for h in hs if h['award'] == 'Division' and h['place'] == 1),
        'playoffs': sum(1 for s in ss if s['playoff'] is not None),
        'promotions': sum(1 for s in ss if s['move'] == 'up'),
        'relegations': sum(1 for s in ss if s['move'] == 'down'),
        'tourney_wins': sum(s['tourney_wins'] or 0 for s in ss),
        'best': min((s['tier_rank'] for s in t1 if s['tier_rank']), default=None),
    }


def career_line(lines):
    keys = ['GP', 'Throws', 'Hits', 'Caught', 'Blocked', 'Misses',
            'Targeted', 'HitA', 'Dodges', 'Blocks', 'Catches']
    tot = {k: sum(l[k] for l in lines) for k in keys}
    return with_rates(tot)


def with_rates(line):
    line = dict(line)
    line['HitPct'] = pct(line['Hits'], line['Throws'])
    line['DodgePct'] = pct(line['Dodges'] + line['Blocks'] + line['Catches'], line['Targeted'])
    return line


# ---------------------------------------------------------------- pages

@app.route('/')
def home():
    counts = Counter()
    t1 = Counter()
    for h in HONORS:
        if h['award'] == 'Finish' and h['place'] == 1:
            counts[h['team']] += 1
            if h['league'] == 'Tier 1':
                t1[h['team']] += 1
    latest = CURRENT
    return render_template(
        'home.html',
        latest=latest,
        latest_summary=[(lg['name'], league_summary(latest, lg['name'])) for lg in LEAGUES[latest]],
        tier1_leaders=t1.most_common(10),
        title_leaders=counts.most_common(10),
        champions=champions_table()[:6],
        n_teams=len(TEAMS), n_players=len(PLAYERS),
    )


@app.route('/champions')
def champions():
    return render_template('champions.html', rows=champions_table())


@app.route('/season')
def season_pick():
    return redirect(url_for('season', year=request.args.get('year', CURRENT)))


@app.route('/season/<int:year>')
def season(year):
    if year not in LEAGUES:
        abort(404)
    league = request.args.get('league')
    leagues = [lg['name'] for lg in LEAGUES[year]]
    if league not in leagues:
        league = leagues[0]
    lg = next(l for l in LEAGUES[year] if l['name'] == league)
    rows = by_year_league[(year, league)]
    divisions = []
    for div in lg['divisions']:
        teams = sorted([s for s in rows if s['division'] == div], key=lambda s: s['div_rank'] or 99)
        divisions.append((div, teams))
    overall = sorted(rows, key=lambda s: s['tier_rank'] or 99)
    labels = week_labels(rows[0]) if rows else []
    weekly_max = [max((s['weeks'][i] or 0) for s in rows if i < len(s['weeks'])) for i in range(len(labels))]
    rules = next((r for r in H['rule_changes'] if r['year'] == year), None)
    has_players = year in PLAYER_YEARS
    return render_template('season.html', year=year, league=league, leagues=leagues,
                           summary=league_summary(year, league), divisions=divisions,
                           overall=overall, labels=labels, weekly_max=weekly_max,
                           rules=rules, has_players=has_players,
                           top_players=season_player_leaders(year, league) if has_players else None)


def season_player_leaders(year, league, n=5):
    lines = [p for p in PLAYER_SEASONS if p['year'] == year and p['tier'] == league]
    cats = [('Hits', 'Hits'), ('Catches', 'Catches'), ('Dodges', 'Dodges'), ('Blocks', 'Blocks')]
    return [(label, sorted(lines, key=lambda p: -p[key])[:n], key) for label, key in cats]


@app.route('/teams')
def teams():
    rows = [franchise_summary(t) for t in TEAMS]
    rows.sort(key=lambda r: (r['current_level'], -r['tier1_titles'], -r['titles'], r['team']))
    return render_template('teams.html', rows=rows)


def honor_level(h):
    """1 for Tier 1, 2 for Tier 2 and the regional leagues, and so on."""
    league = h['league']
    return int(league.split()[-1]) if league.startswith('Tier ') else 2


# (award, place) -> trophy title, icon, metal; listed in display order
TROPHIES = {
    ('Finish', 1): ('Champions', '🏆', 'gold'),
    ('Finish', 2): ('Runners-Up', '🏆', 'silver'),
    ('Finish', 3): ('Third Place', '🏆', 'bronze'),
    ('Finish', 4): ('Fourth Place', '🏆', 'steel'),
    ('Scoring', 1): ('Scoring Champions', '🎯', 'gold'),
    ('Scoring', 2): ('Scoring Runners-Up', '🎯', 'silver'),
    ('Scoring', 3): ('Scoring Third Place', '🎯', 'bronze'),
    ('Division', 1): ('Division Champions', '🚩', 'gold'),
    ('Division', 2): ('Division Runners-Up', '🚩', 'silver'),
}
TROPHY_ORDER = list(TROPHIES)


def trophy_case(honors, seasons):
    """[{level, leagues, trophies}] best tier first, each tier's trophies newest
    first; within a year, playoff finishes come first, then scoring, then
    division honors. A season in the playoffs with no other trophy that year
    gets a playoff-appearance trophy."""
    groups = defaultdict(list)
    won = set()                             # years with at least one trophy
    for h in honors:
        key = (h['award'], h['place'])
        if key not in TROPHIES:
            continue                        # 'Playoffs' honors are handled below
        title, icon, metal = TROPHIES[key]
        if h['award'] == 'Division':
            title = f"{h['division']} {'Champions' if h['place'] == 1 else 'Runners-Up'}"
        groups[honor_level(h)].append({
            'year': h['year'], 'league': h['league'], 'title': title, 'icon': icon,
            'metal': metal, 'order': TROPHY_ORDER.index(key),
        })
        won.add(h['year'])

    # Playoff appearances: from the season's playoff finish, or the Wall of Fame's
    # list of playoff teams
    made = {s['year']: s['league'] for s in seasons if s['playoff'] is not None}
    for h in honors:
        if h['award'] == 'Playoffs':
            made.setdefault(h['year'], h['league'])
    for year, league in made.items():
        if year not in won:
            groups[honor_level({'league': league})].append({
                'year': year, 'league': league, 'title': 'Playoff Appearance', 'icon': '🎟️',
                'metal': 'playoff', 'order': len(TROPHY_ORDER),
            })

    out = []
    for level in sorted(groups):
        items = sorted(groups[level], key=lambda t: (-t['year'], t['order']))
        leagues = []
        for t in sorted(items, key=lambda t: t['league']):
            if t['league'] not in leagues:
                leagues.append(t['league'])
        out.append({'level': level, 'leagues': leagues, 'trophies': items})
    return out


@app.route('/team/<path:team>')
def team(team):
    if team not in by_team:
        abort(404)
    ss = by_team[team]
    hs = sorted(honors_by_team[team], key=lambda h: (h['year'], h['league']))
    trophies = trophy_case(hs, ss)
    # Path through the tiers, for the journey chart
    journey = [{'year': s['year'], 'level': s['level'], 'league': s['league'],
                'rank': s['tier_rank'], 'playoff': s['playoff']} for s in ss]
    players = []
    for y in PLAYER_YEARS:
        r = sorted(roster.get((team, y), []), key=lambda p: -p['Overall'])
        if r:
            players.append((y, r))
    honors_by_year = defaultdict(list)
    for h in hs:
        honors_by_year[h['year']].append(h)
    return render_template('team.html', team=team, seasons=list(reversed(ss)),
                           summary=franchise_summary(team), honors=hs, trophies=trophies,
                           honors_by_year=honors_by_year, journey=journey,
                           max_level=max(s['level'] for s in SEASONS), players=players,
                           week_labels=week_labels)


AWARD_VIEWS = [
    ('finish', 'Final Four', 'Finish', [1, 2, 3, 4], ['Champion', 'Runner-up', 'Third', 'Fourth']),
    ('scoring', 'Scoring titles', 'Scoring', [1, 2, 3], ['Scoring champion', 'Runner-up', 'Third']),
]


@app.route('/honors')
def honors():
    leagues = []
    for y in YEARS:
        for lg in LEAGUES[y]:
            if lg['name'] not in leagues:
                leagues.append(lg['name'])
    league = request.args.get('league', 'Tier 1')
    if league not in leagues:
        league = 'Tier 1'
    years = [y for y in YEARS if any(lg['name'] == league for lg in LEAGUES[y])]
    rows = []
    for y in reversed(years):
        summ = league_summary(y, league)
        rows.append((y, summ))
    divisions = sorted({d for _, s in rows for d in s['divisions']})
    counts = defaultdict(Counter)
    for h in HONORS:
        if h['league'] == league:
            if h['award'] == 'Finish' and h['place'] == 1:
                counts['titles'][h['team']] += 1
            if h['award'] == 'Finish':
                counts['final_fours'][h['team']] += 1
            if h['award'] == 'Scoring' and h['place'] == 1:
                counts['scoring'][h['team']] += 1
            if h['award'] == 'Division' and h['place'] == 1:
                counts['divisions'][h['team']] += 1
    return render_template('honors.html', league=league, leagues=leagues, rows=rows,
                           divisions=divisions, counts=counts)


@app.route('/records')
def records():
    full = [s for s in SEASONS if s['points'] is not None]

    def per_week(s):
        return s['points'] / len(s['weeks']) if s['weeks'] else 0

    team_records = [
        ('Most points in a season', 'All tiers', sorted(full, key=lambda s: -s['points'])[:10], 'points'),
        ('Most points in a season', 'Tier 1', sorted([s for s in full if s['level'] == 1], key=lambda s: -s['points'])[:10], 'points'),
        ('Fewest points in a season', 'All tiers', sorted(full, key=lambda s: s['points'])[:10], 'points'),
        ('Most tournament wins in a season', 'All tiers', sorted(full, key=lambda s: -(s['tourney_wins'] or 0))[:10], 'tourney_wins'),
    ]
    for _, _, rows, _ in team_records:
        for s in rows:
            s['_per_week'] = per_week(s)

    fr = [franchise_summary(t) for t in TEAMS]
    franchise_records = [
        ('Most championships (any tier)', sorted(fr, key=lambda r: -r['titles'])[:10], 'titles'),
        ('Most Tier 1 championships', sorted(fr, key=lambda r: -r['tier1_titles'])[:10], 'tier1_titles'),
        ('Most Final Four finishes', sorted(fr, key=lambda r: -r['final_fours'])[:10], 'final_fours'),
        ('Most playoff appearances', sorted(fr, key=lambda r: -r['playoffs'])[:10], 'playoffs'),
        ('Most seasons in Tier 1', sorted(fr, key=lambda r: -r['tier1_seasons'])[:10], 'tier1_seasons'),
        ('Most tournament wins', sorted(fr, key=lambda r: -r['tourney_wins'])[:10], 'tourney_wins'),
        ('Most promotions', sorted(fr, key=lambda r: -r['promotions'])[:10], 'promotions'),
        ('Most relegations', sorted(fr, key=lambda r: -r['relegations'])[:10], 'relegations'),
    ]
    for _, rows, key in franchise_records:
        rows[:] = [r for r in rows if r[key]]

    streaks = tier1_streaks()

    pl = [with_rates(p) for p in PLAYER_SEASONS]
    player_records = [
        ('Most hits in a season', sorted(pl, key=lambda p: -p['Hits'])[:10], 'Hits', None),
        ('Most catches in a season', sorted(pl, key=lambda p: -p['Catches'])[:10], 'Catches', None),
        ('Most dodges in a season', sorted(pl, key=lambda p: -p['Dodges'])[:10], 'Dodges', None),
        ('Most blocks in a season', sorted(pl, key=lambda p: -p['Blocks'])[:10], 'Blocks', None),
        ('Best hit rate (100+ throws)', sorted([p for p in pl if p['Throws'] >= 100], key=lambda p: -p['HitPct'])[:10], 'HitPct', 'pct'),
        ('Highest overall rating', sorted(pl, key=lambda p: -p['Overall'])[:10], 'Overall', None),
    ]
    careers = []
    for pid, lines in player_lines.items():
        c = career_line(lines)
        c.update(id=pid, seasons=len(lines))
        careers.append(c)
    career_records = [
        ('Career hits', sorted(careers, key=lambda c: -c['Hits'])[:10], 'Hits'),
        ('Career catches', sorted(careers, key=lambda c: -c['Catches'])[:10], 'Catches'),
        ('Career games played', sorted(careers, key=lambda c: -c['GP'])[:10], 'GP'),
    ]
    return render_template('records.html', team_records=team_records,
                           franchise_records=franchise_records, streaks=streaks,
                           player_records=player_records, career_records=career_records)


def tier1_streaks(n=10):
    out = []
    for team, ss in by_team.items():
        run = []
        for s in ss + [None]:
            if s and s['level'] == 1 and (not run or s['year'] == run[-1]['year'] + 1):
                run.append(s)
            else:
                if run:
                    out.append({'team': team, 'length': len(run), 'start': run[0]['year'],
                                'end': run[-1]['year'], 'active': run[-1]['year'] == CURRENT})
                run = [s] if s and s['level'] == 1 else []
    return sorted(out, key=lambda r: (-r['length'], r['start']))[:n]


@app.route('/players')
def players():
    year = request.args.get('year', type=int)
    q = (request.args.get('q') or '').strip().lower()
    team_f = request.args.get('team') or ''
    rows = []
    for pid, lines in player_lines.items():
        sel = [l for l in lines if (year is None or l['year'] == year)]
        if not sel:
            continue
        name = player_name(pid)
        if q and q not in name.lower() and q not in pid.lower():
            continue
        last = sel[-1]
        if team_f and not any(l['team'] == team_f for l in sel):
            continue
        c = career_line(sel)
        c.update(id=pid, name=name, team=last['team'], tier=last['tier'],
                 seasons=len(sel), overall=last['Overall'],
                 years=f"{sel[0]['year']}" + (f"–{sel[-1]['year']}" if len(sel) > 1 else ''))
        rows.append(c)
    sort = request.args.get('sort', 'Hits')
    keys = {'Hits', 'Catches', 'Dodges', 'Blocks', 'GP', 'Throws', 'overall', 'HitPct', 'name'}
    if sort not in keys:
        sort = 'Hits'
    rows.sort(key=(lambda r: r['name']) if sort == 'name' else (lambda r: -r[sort]))
    return render_template('players.html', rows=rows[:300], total=len(rows), year=year, q=q,
                           sort=sort, team_f=team_f, teams=TEAMS)


@app.route('/player/<pid>')
def player(pid):
    if pid not in player_lines:
        abort(404)
    lines = [with_rates(l) for l in player_lines[pid]]
    for l in lines:
        s = season_of.get((l['team'], l['year']))
        l['team_season'] = s
        l['tier_hits_rank'] = 1 + sum(1 for p in PLAYER_SEASONS
                                      if p['year'] == l['year'] and p['tier'] == l['tier'] and p['Hits'] > l['Hits'])
    return render_template('player.html', pid=pid, info=PLAYERS[pid], lines=lines,
                           career=career_line(player_lines[pid]))


@app.route('/rules')
def rules():
    eras = []
    for y in YEARS:
        if not eras or eras[-1]['name'] != ERAS[y]:
            eras.append({'name': ERAS[y], 'start': y, 'end': y, 'leagues': [lg['name'] for lg in LEAGUES[y]]})
        eras[-1]['end'] = y
    return render_template('rules.html', eras=eras, changes=H['rule_changes'])


if __name__ == '__main__':
    app.run(debug=True, port=int(os.environ.get('PORT', 5001)))
