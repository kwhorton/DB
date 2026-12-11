"""The app's Offseason tab: the offseason log (offseason/offseason_{year}.json,
written by offseason.py --write) arranged as steps to reveal one at a time.

Each step is shown as news articles (offseason_news.py) and tables. What the
app shows is what the league's fans could know: moves, ratings, stat lines,
scouting reports and the GMs' stated reasons. Hidden traits (ceilings, peak
timing), GM philosophies and the GMs' private valuations are never shown.
Nothing here knows about Flask; app.py serves it."""
import glob
import json
import os
import re
from collections import Counter, defaultdict

import pandas as pd

from team_locations import TEAM_LOCATIONS

TIERS = ['Tier 1', 'Tier 2', 'Tier 3', 'Tier 4']
DIVISIONS = ['East', 'Midwest', 'South', 'West']

# (key, title, one-line description), in the order they're revealed. Signings
# are revealed a tier at a time, top-down, the order they were settled in
STEPS = [
    ('moves', 'Promotion & relegation', 'Teams move up and down, and divisions are redrawn'),
    ('retirements', 'Retirements', 'Players who hang it up'),
    ('rookies', 'Rookie class', 'The new class and the scouts\' consensus reports'),
    ('cuts', 'Cuts', 'Every GM cuts one to three players'),
    ('decisions', 'Cut players decide', 'Look for a new team, or leave the league'),
] + [(f'signings-{i}', f'Signings: {t}', f'{t} teams fill their openings, round by round')
     for i, t in enumerate(TIERS, start=1)] + [
    ('camp', 'Training camp', 'Ratings change over the offseason'),
    ('rosters', 'Opening day', 'Final rosters for the new season'),
]
STEP_KEYS = [k for k, _, _ in STEPS]

KIND_LABELS = {'call-up': 'Call-up', 'rookie': 'Rookie', 'cut this year': 'Free agent',
               'unsigned pool': 'Returning'}


def latest_year():
    years = [int(m.group(1)) for f in glob.glob(os.path.join('offseason', 'offseason_*.json'))
             if (m := re.fullmatch(r'offseason_(\d{4})\.json', os.path.basename(f)))]
    return max(years) if years else None


def title_name(name):
    return name.title() if name else '(unnamed)'


def short_name(name):
    parts = (name or '').split()
    return f'{parts[0][0]}. {parts[-1].title()}' if len(parts) >= 2 else title_name(name)


def gm_reason(reason):
    """The GM's stated reason, without the private valuation behind it."""
    if reason.startswith('expects a better signing'):
        return 'Made room for an upgrade'
    if reason == 'lowest value on the roster':
        return 'Weakest fit on the roster'
    return reason[:1].upper() + reason[1:]


RETIRE_REASONS = {'impact fell': 'impact fell', 'bottom quarter of tier': 'bottom quarter of the tier',
                  'few games played': 'few games played', 'team relegated': 'team relegated'}


DIVISION_ORDER = ['West', 'Midwest', 'South', 'East']      # roughly west to east, for the tier layout


def where_in_tier(pct):
    """'top 8%', 'middle', 'bottom 14%' for a tier percentile (0-1)."""
    if 0.4 <= pct <= 0.6:
        return 'middle'
    if pct > 0.6:
        return f'top {max(round(100 * (1 - pct)), 1)}%'
    return f'bottom {max(round(100 * pct), 1)}%'


def retire_reasons(reasons):
    out = [RETIRE_REASONS.get(r, r) for r in reasons if not r.startswith('season ')]
    return ', '.join(out) if out else 'age'


class Offseason:
    """One offseason's log and the context needed to show it."""

    def __init__(self, year):
        self.year = year
        with open(os.path.join('offseason', f'offseason_{year}.json')) as f:
            self.log = json.load(f)
        old = pd.read_csv(f'allteams{year - 1}.csv')
        new = pd.read_csv(f'allteams{year}.csv')
        self.old_tier = dict(zip(old.Team, old.Level))
        self.old_division = dict(zip(old.Team, old.Division))
        self.old_score = dict(zip(old.Team, old.Score))
        self.tier = dict(zip(new.Team, new.Level))
        self.division = dict(zip(new.Team, new.Division))
        self.score = dict(zip(new.Team, new.Score))
        self.notoriety = dict(zip(new.Team, new.Notoriety))
        roster = pd.read_csv(f'roster{year}.csv')
        self.rating = dict(zip(roster.Name, roster.Overall))      # after training camp
        self.gm = {}
        if os.path.exists('gms.json'):
            with open('gms.json') as f:
                self.gm = {g['team']: g['name'] for g in json.load(f)}
        self.lines = self._stat_lines(year - 1)
        self.names = {}
        for key in ('retirements', 'gave_up', 'rookie_class', 'cuts', 'signings', 'unsigned',
                    'development', 'walk_ons'):
            for r in self.log[key]:
                self.names[r['pid']] = r['name']
        self.signing_of = {s['pid']: s for s in self.log['signings']}
        self.walk_on = {w['pid']: w for w in self.log['walk_ons']}
        self.report = {r['pid']: r for r in self.log['scouting']}
        # Contracts (from the 2035 offseason on; earlier logs have none)
        self.contracts_on = self.log.get('contracts_on', False)
        self.contract = self.log.get('contracts', {})
        for key in ('resigned', 'refused_release'):
            for r in self.log.get(key, []):
                self.names[r['pid']] = r['name']
        self._news = {}

    @staticmethod
    def _stat_lines(season):
        try:
            from season_stats import load_history_lines
            return load_history_lines().get(season, {})
        except (OSError, KeyError, ValueError):
            return {}

    # ------------------------------------------------------------ helpers

    def seasons_played(self, pid):
        """Seasons in the league before this offseason."""
        return self.year - (2000 + int(pid[-2:]))

    def line(self, pid):
        """Last season's stat line as text: '302 games · top 8% of Tier 1'."""
        line = self.lines.get(pid)
        if not line or not line.get('games'):
            return None
        pct = line.get('tier_pct')
        if pct is None:
            return f"{line['games']} games in {line['tier']} (too few to rank)"
        return f"{line['games']} games · {where_in_tier(pct)} of {line['tier']} by impact"

    def line_phrase(self, pid):
        """Last season in a sentence: 'played 302 games, in the top 8% of
        Tier 1 by impact', or None."""
        line = self.lines.get(pid)
        if not line or not line.get('games'):
            return None
        pct = line.get('tier_pct')
        if pct is None:
            return f"played only {line['games']} games in {line['tier']}"
        return f"played {line['games']} games, in the {where_in_tier(pct)} of {line['tier']} by impact"

    def pct(self, pid):
        line = self.lines.get(pid)
        return line.get('tier_pct') if line else None

    def player(self, pid, **extra):
        return {'pid': pid, 'name': title_name(self.names.get(pid)),
                'short': short_name(self.names.get(pid)),
                'seasons': self.seasons_played(pid), 'line': self.line(pid), **extra}

    # ------------------------------------------------------------ steps

    def step(self, key, tier):
        """Template data for one step; `tier` is the app's current tier, used
        by steps that show one tier at a time."""
        if key.startswith('signings-'):
            return self.signings(TIERS[int(key.split('-')[1]) - 1])
        return getattr(self, key)(tier)

    def moves(self, tier):
        rows = defaultdict(lambda: {'up': [], 'down': []})
        for m in self.log['moves']:
            up = TIERS.index(m['to']) < TIERS.index(m['from'])
            entry = {'team': m['team'], 'from': m['from'], 'to': m['to'], 'division': m['division']}
            rows[m['to']]['up' if up else 'down'].append(entry)
        new_div = [{'team': t, 'tier': self.tier[t], 'from': self.old_division[t], 'to': self.division[t],
                    'moved_tier': self.old_tier[t] != self.tier[t]}
                   for t in self.tier if self.division[t] != self.old_division.get(t)]
        new_div.sort(key=lambda r: (TIERS.index(r['tier']), r['to'], r['team']))
        arrivals = [{'tier': t, 'up': rows[t]['up'], 'down': rows[t]['down']} for t in TIERS]

        # The new tiers, division by division, and where every team sits on the map
        def status(t):
            old = self.old_tier.get(t, self.tier[t])
            return 'same' if old == self.tier[t] else ('up' if TIERS.index(self.tier[t]) < TIERS.index(old) else 'down')
        teams = [{'team': t, 'tier': self.tier[t], 'division': self.division[t], 'status': status(t),
                  'old_tier': self.old_tier.get(t), 'old_division': self.old_division.get(t),
                  'new_division': self.division[t] != self.old_division.get(t)}
                 for t in self.tier]
        order = [d for d in DIVISION_ORDER if d in self.division.values()]
        order += sorted(set(self.division.values()) - set(order))
        layout = [{'tier': tr, 'divisions': [
                      {'name': d, 'teams': sorted((x for x in teams if x['tier'] == tr and x['division'] == d),
                                                  key=lambda x: x['team'])}
                      for d in order]}
                  for tr in TIERS]
        pins = [dict(x, lat=TEAM_LOCATIONS[x['team']][0], lng=TEAM_LOCATIONS[x['team']][1])
                for x in teams if x['team'] in TEAM_LOCATIONS]
        return {'arrivals': arrivals, 'new_divisions': new_div, 'layout': layout, 'pins': pins,
                'divisions': order, 'unmapped': sorted(x['team'] for x in teams if x['team'] not in TEAM_LOCATIONS)}

    def retirements(self, tier):
        rows = [self.player(r['pid'], team=r['team'], tier=self.tier[r['team']], rating=r['rating'],
                            reason=retire_reasons(r['reasons']), seasons=r['season'],
                            years_left=(r['contract']['through'] - self.year + 1) if r.get('contract') else None)
                for r in self.log['retirements']]
        rows.sort(key=lambda r: (TIERS.index(r['tier']), -r['rating']))
        gave_up = [self.player(r['pid'], unsigned_years=r['unsigned_years'] - 0)
                   for r in self.log['gave_up']]
        by_tier = Counter(r['tier'] for r in rows)
        return {'rows': rows, 'gave_up': gave_up, 'by_tier': [(t, by_tier[t]) for t in TIERS]}

    def rookies(self, tier, show_landing=False):
        rows = []
        from scouting import report_text
        for r in self.log['scouting']:
            c = dict(r['consensus'])
            c['text'] = report_text(c['current'], c['upside'], c['attrs'], r['background'])
            ups = [u for _, u in r['by_team'].values()]
            mean = sum(ups) / len(ups)
            spread = (sum((u - mean) ** 2 for u in ups) / len(ups)) ** 0.5
            rows.append(self.player(
                r['pid'], background='College' if r['background'] == 'College' else 'High school',
                rookie=r['rookie'], current=c['current'], upside=c['upside'], attrs=c['attrs'],
                text=c['text'], split=round(spread, 1), split_range=(min(ups), max(ups)),
                landed=self.landed(r['pid']) if show_landing else None))
        rows.sort(key=lambda r: (-(r['current'] + r['upside']), -r['upside'], r['name']))
        # 'Scouts split': the tenth of those scouted whose upside grades vary
        # most between teams (standard deviation)
        cut = sorted((r['split'] for r in rows), reverse=True)[max(len(rows) // 10 - 1, 0)] if rows else 0
        for r in rows:
            r['split_flag'] = r['split'] >= cut
        rookies = [r for r in rows if r['rookie']]
        return {'rows': rookies, 'returning': [r for r in rows if not r['rookie']],
                'college': sum(r['background'] == 'College' for r in rookies)}

    def landed(self, pid):
        s = self.signing_of.get(pid)
        if s:
            return f"{s['team']} ({self.tier[s['team']]})"
        if pid in self.walk_on:
            return f"{self.walk_on[pid]['team']} (walk-on)"
        return 'Unsigned'

    def deal(self, pid):
        """'2 yrs, through 2036' for a player's current contract, or None."""
        c = self.contract.get(pid)
        return f"{c['years']} yr{'s' if c['years'] > 1 else ''}, through {c['through']}" if c else None

    def cuts(self, tier):
        teams = defaultdict(list)
        for c in self.log['cuts']:
            teams[c['team']].append(self.player(c['pid'], rating=c['rating'], reason=gm_reason(c['reason']),
                                                with_team=c['seasons_with_team']))
        refused, resigned = defaultdict(list), defaultdict(list)
        for r in self.log.get('refused_release', []):
            refused[r['team']].append(self.player(r['pid'], rating=r['rating'], through=r['through']))
        for r in self.log.get('resigned', []):
            resigned[r['team']].append(self.player(r['pid'], rating=r['rating'], years=r['years'],
                                                   through=r['through']))
        locked = Counter(team for team, pids in self.log['rosters'].items() for pid in pids
                         if (c := self.contract.get(pid)) and c['signed'] < self.year)
        rows = [{'team': t, 'gm': self.gm.get(t), 'division': self.division[t], 'cuts': teams[t],
                 'refused': refused[t], 'resigned': sorted(resigned[t], key=lambda r: -r['rating']),
                 'locked': locked[t]}
                for t in self.tier if self.tier[t] == tier]
        rows.sort(key=lambda r: (DIVISIONS.index(r['division']), -len(r['cuts']), r['team']))
        hist = Counter(len(v) for v in teams.values())
        return {'tier': tier, 'teams': rows, 'total': len(self.log['cuts']),
                'hist': [(n, hist[n]) for n in (1, 2, 3)],
                'contracts_on': self.contracts_on,
                'no_cut': sum(1 for t in self.tier if not teams[t]),
                'mutual': sum(c['reason'] == 'released by mutual agreement' for c in self.log['cuts']),
                'refused_total': len(self.log.get('refused_release', [])),
                'resigned_total': len(self.log.get('resigned', []))}

    def decisions(self, tier):
        left = {c['pid'] for c in self.log['cut_decisions']}
        rows = [self.player(c['pid'], team=c['team'], tier=self.tier[c['team']], rating=c['rating'])
                for c in self.log['cuts'] if c['pid'] in left]
        rows.sort(key=lambda r: -r['rating'])
        staying = [c for c in self.log['cuts'] if c['pid'] not in left]
        return {'left': rows, 'looking': len(staying)}

    def signings(self, tier):
        rows = [s for s in self.log['signings'] if self.tier[s['team']] == tier]
        # Rounds are counted across the whole market; number them within the tier
        order = {r: i for i, r in enumerate(sorted({s['round'] for s in rows}), start=1)}
        rounds = defaultdict(list)
        for s in sorted(rows, key=lambda s: (s['round'], s['team'])):
            rounds[order[s['round']]].append(self.player(
                s['pid'], team=s['team'], kind=KIND_LABELS[s['kind']], kind_key=s['kind'],
                origin=self.origin(s), rating=s['rating'], years=s.get('years'),
                broke_contract=bool(s.get('old_contract')),
                report=self.report.get(s['pid'], {}).get('consensus')))
        # Teams losing players to call-ups from this tier's teams, by tier below
        raided = [s for s in self.log['signings'] if s['kind'] == 'call-up' and self.tier[s['team']] == tier]
        walk_ons = [self.player(w['pid'], team=w['team']) for w in self.log['walk_ons']
                    if self.tier[w['team']] == tier]
        kinds = Counter(KIND_LABELS[s['kind']] for s in rows)
        return {'tier': tier, 'rounds': sorted(rounds.items()), 'total': len(rows),
                'kinds': kinds.most_common(), 'raided': len(raided), 'walk_ons': walk_ons}

    def origin(self, s):
        if s['kind'] == 'call-up':
            return f"from {s['from']} ({self.old_tier_now(s['from'])})"
        if s['kind'] == 'cut this year':
            return f"cut by {s['from']}"
        if s['kind'] == 'rookie':
            r = self.report.get(s['pid'])
            return ('College' if r and r['background'] == 'College' else 'High school') + ' rookie'
        return 'unsigned last season'

    def old_tier_now(self, team):
        return self.tier.get(team, '')

    def camp(self, tier):
        rows = []
        for d in self.log['development']:
            if d['tier'] != tier:
                continue
            before = sum(d['before'].values()) / 4
            after = sum(d['after'].values()) / 4
            rows.append(self.player(d['pid'], team=d['team'], before=round(before, 1), after=round(after, 1),
                                    change=d['change'],
                                    shock='breakout' if d['shock'] > 0 else 'collapse' if d['shock'] < 0 else None,
                                    attrs={a: round(d['after'][a] - d['before'][a], 1) for a in d['after']}))
        rows.sort(key=lambda r: -r['change'])
        by_season = defaultdict(list)
        for d in self.log['development']:
            by_season[min(d['season'], 15)].append(d['change'])
        curve = [(s, round(sum(v) / len(v), 1), len(v)) for s, v in sorted(by_season.items())]
        tiers = [{'tier': t['tier'], 'mean': round(t['mean']), 'sd': round(t['sd']),
                  'old_mean': round(sum(self.old_score[n] for n in self.old_score
                                        if self.old_tier[n] == t['tier']) / 32)}
                 for t in self.log['tiers']]
        # Last year's rookies, league-wide: their first training camp. This
        # year's rookies have none; their first growth comes during the season
        sophomores = []
        for d in self.log['development']:
            if d['season'] == 2:
                before = sum(d['before'].values()) / 4
                after = sum(d['after'].values()) / 4
                sophomores.append(self.player(
                    d['pid'], team=d['team'], tier=d['tier'], before=round(before, 1), after=round(after, 1),
                    change=d['change'], shock='breakout' if d['shock'] > 0 else 'collapse' if d['shock'] < 0 else None,
                    attrs={a: round(d['after'][a] - d['before'][a], 1) for a in d['after']}))
        sophomores.sort(key=lambda r: -r['change'])
        new_rookies = defaultdict(list)
        for team, pids in self.log['rosters'].items():
            for pid in pids:
                if self.seasons_played(pid) == 0 and pid in self.rating:
                    new_rookies[self.tier[team]].append(self.rating[pid])
        rookie_levels = [(t, len(v), round(sum(v) / len(v))) for t in TIERS if (v := new_rookies[t])]
        return {'tier': tier, 'risers': rows[:10], 'fallers': rows[::-1][:10], 'rows': rows,
                'curve': curve, 'tiers': tiers, 'sophomores': sophomores,
                'sophomore_mean': round(sum(r['change'] for r in sophomores) / len(sophomores), 1)
                if sophomores else None,
                'rookie_levels': rookie_levels, 'class_of': self.year - 1}

    def rosters(self, tier):
        teams = []
        for name, pids in self.log['rosters'].items():
            if self.tier[name] != tier:
                continue
            players = []
            for pid in pids:
                s = self.signing_of.get(pid)
                how = (KIND_LABELS[s['kind']] if s else 'Walk-on' if pid in self.walk_on else None)
                c = self.contract.get(pid)
                players.append(self.player(pid, rating=self.rating.get(pid), new=how,
                                           season_next=self.seasons_played(pid) + 1,
                                           through=c['through'] if c else None))
            teams.append({'team': name, 'gm': self.gm.get(name), 'division': self.division[name],
                          'score': round(self.score[name], 1), 'old_score': round(self.old_score[name], 1),
                          'old_tier': self.old_tier[name], 'players': players,
                          'new': sum(p['new'] is not None for p in players)})
        teams.sort(key=lambda t: (DIVISIONS.index(t['division']), -t['score']))
        divisions = [(d, [t for t in teams if t['division'] == d]) for d in DIVISIONS]
        unsigned = sorted((self.player(u['pid'], rating=u['rating'], unsigned_years=u['unsigned_years'])
                           for u in self.log['unsigned']), key=lambda r: -r['rating'])
        return {'tier': tier, 'divisions': divisions, 'unsigned': unsigned,
                'rookies': self.rookies(tier, show_landing=True)['rows'][:15]}

    # ------------------------------------------------------------ news

    def news(self, key, tier):
        from offseason_news import step_news
        if (key, tier) not in self._news:
            self._news[(key, tier)] = step_news(self, key, tier)
        return self._news[(key, tier)]


_cache = {}


def load(year=None):
    """The newest offseason (or `year`'s), cached; None if there is none."""
    year = year or latest_year()
    if year is None:
        return None
    if year not in _cache:
        _cache[year] = Offseason(year)
    return _cache[year]
