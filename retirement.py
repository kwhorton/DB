#!/usr/bin/env python3
"""Who retires, and why (docs/offseason_design.md, sections 5.1 and 5.4).

Players can't see their ratings either, so they decide from their career
season and their own stat lines (season_stats.py), never from ratings.

  chance = base chance for the career season just finished
           x 1.5 if their impact per game fell clearly from the season before
           x 1.5 if they were in the bottom quarter of their tier
           x 1.3 if their team was relegated
An unsigned player may also give up: 25% after one unsigned year, 50% after
two or more, on top of the age-based chance.

  python retirement.py     the retirement outlook for the 2033 -> 2034
                           offseason, from the real 2032 and 2033 seasons
                           (a preview: chances, not a draw; writes nothing)
"""
from dataclasses import dataclass, field

from development import career_season
# player_db.pkl stores older entries as __main__.PlayerDB, so a script that
# loads it must have PlayerDB at module level
from player import PlayerDB  # noqa: F401


@dataclass
class RetireParams:
    # (last career season, chance): seasons 1-8 1%, 9-11 3%, 12 8%, ...
    base: tuple = ((8, 0.01), (11, 0.03), (12, 0.08), (13, 0.15), (14, 0.25), (15, 0.40))
    late: float = 0.60               # season 16 and later
    fell_margin: float = 0.03        # impact per game must drop by this much
    fell_factor: float = 1.5
    bottom_pct: float = 0.25
    bottom_factor: float = 1.5
    relegated_factor: float = 1.3
    give_up: dict = field(default_factory=lambda: {1: 0.25, 2: 0.50})  # by unsigned years (2 = 2+)


def base_chance(season, params):
    for last, chance in params.base:
        if season <= last:
            return chance
    return params.late


def retirement_chance(season, line=None, prev_line=None, relegated=False,
                      unsigned_years=0, params=RetireParams()):
    """(chance, reasons) for one player at the end of career season `season`.
    line / prev_line: this season's and last season's stat lines (or None).
    Reasons are short phrases for the transactions log."""
    chance = base_chance(season, params)
    reasons = [f'season {season}'] if chance >= 0.08 else []
    if line and prev_line and line['tier'] == prev_line['tier'] \
            and line['overall_pg'] is not None and prev_line['overall_pg'] is not None \
            and line['overall_pg'] < prev_line['overall_pg'] - params.fell_margin:
        chance *= params.fell_factor
        reasons.append('impact fell')
    if line and (line['tier_pct'] is None or line['tier_pct'] < params.bottom_pct):
        chance *= params.bottom_factor
        reasons.append('bottom quarter of tier' if line['tier_pct'] is not None else 'few games played')
    if relegated:
        chance *= params.relegated_factor
        reasons.append('team relegated')
    chance = min(1.0, chance)
    if unsigned_years:
        give_up = params.give_up[min(unsigned_years, max(params.give_up))]
        chance = 1 - (1 - chance) * (1 - give_up)
        reasons.append(f'unsigned {unsigned_years} year' + ('s' if unsigned_years > 1 else ''))
    return chance, reasons


def decide(rng, *args, **kwargs):
    """(retires, chance, reasons): one draw of retirement_chance."""
    chance, reasons = retirement_chance(*args, **kwargs)
    return rng.random() < chance, chance, reasons


def outlook(year, seasons, relegated_teams=()):
    """[(pid, tier, season, chance, reasons)] for every player with a stat
    line in `year`, highest chance first."""
    rows = []
    for pid, line in seasons[year].items():
        season = career_season(pid, year)
        chance, reasons = retirement_chance(season, line, seasons.get(year - 1, {}).get(pid),
                                            relegated=line['team'] in relegated_teams)
        rows.append((pid, line['tier'], season, chance, reasons))
    return sorted(rows, key=lambda r: -r[3])


def main():
    from collections import Counter

    import pandas as pd

    from season_stats import load_history_lines
    from development import TIERS

    seasons = load_history_lines()
    year = max(seasons)
    names = {}
    try:
        import pickle
        with open('player_db.pkl', 'rb') as f:
            names = {p.player_id: p.name for p in pickle.load(f)}
    except (OSError, ImportError):
        pass
    # Relegated teams, from the history data's promotion marks
    import json
    with open('history_app/data/history.json') as f:
        relegated = {s['team'] for s in json.load(f)['seasons']
                     if s['year'] == year and s.get('relegated')}

    rows = outlook(year, seasons, relegated)
    print(f'Retirement outlook after the {year} season ({len(rows)} players, '
          f'{len(relegated)} relegated teams)\n')
    print(f'Expected retirements: {sum(r[3] for r in rows):.0f}')
    by_tier = Counter()
    for r in rows:
        by_tier[r[1]] += r[3]
    print('  by tier: ' + ', '.join(f'{t} {by_tier[t]:.1f}' for t in TIERS))
    df = pd.DataFrame(rows, columns=['pid', 'tier', 'season', 'chance', 'reasons'])
    print('  by career season: ' + ', '.join(
        f'{s}: {g.chance.sum():.1f}' for s, g in df.groupby(df.season.clip(upper=16))))
    print('\nMost likely to retire:')
    for pid, tier, season, chance, reasons in rows[:25]:
        print(f'  {names.get(pid, pid):<24} {pid}  {tier}  season {season:>2}  '
              f'{chance:>5.0%}  {", ".join(reasons)}')


if __name__ == '__main__':
    main()
