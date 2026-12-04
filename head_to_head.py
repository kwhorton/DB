"""Season series between two teams: every earlier meeting this season, from
the head-to-head weeks, the weekly tournaments and the playoffs."""
from collections import defaultdict

from league import H2H_WEEKS, TOURNEY_TYPES, FIRST_TOURNEY_WEEK, PLAYOFF_ROUND_NAMES


def week_label(week):
    return f"Week {week:g}"


def _meetings_by_pair(tier_data):
    """{frozenset of the two team names: [meeting, ...]} in the order played.
    Each meeting says where to watch it as (endpoint, url arguments)."""
    where = {}
    for tid, tourney in enumerate(tier_data['all_tourneys']):
        for i, m in enumerate(tourney.matches):
            if m:
                where[id(m)] = ('animate_tournament_match',
                                {'tournament_id': tid, 'match_index': i})

    played = []
    for idx, m in enumerate(tier_data['schedule']):
        if m.week in H2H_WEEKS:
            event = 'Head-to-head'
            link = ('animate_match', {'match_index': idx})
        else:
            kind = TOURNEY_TYPES[int(m.week) - FIRST_TOURNEY_WEEK]
            event = f'{kind} tournament'
            link = where.get(id(m))
        played.append((m, event, link))

    for r, rnd in enumerate(tier_data.get('playoff_rounds', []), start=1):
        for i, m in enumerate(rnd.matches):
            played.append((m, PLAYOFF_ROUND_NAMES[r - 1],
                           ('animate_playoff_match', {'round_num': r, 'match_index': i})))

    pairs = defaultdict(list)
    for m, event, link in played:
        if m.winner not in (1, 2) or not m.match_score:
            continue
        t1, t2 = m.team1.team_name, m.team2.team_name
        pairs[frozenset((t1, t2))].append({
            'week': m.week,
            'event': event,
            'scores': {t1: m.match_score[0], t2: m.match_score[1]},
            'winner': t1 if m.winner == 1 else t2,
            'link': link,
        })
    return pairs


_cache = {}


def head_to_head(tier, tier_data, team_a, team_b, week, current_week):
    """team_a vs team_b entering `week`, as known on `current_week`.

    Only meetings from weeks before `week` count, so a bracket or playoff
    round that reveals its results match by match gives nothing away."""
    if tier not in _cache:
        _cache[tier] = _meetings_by_pair(tier_data)
    meetings = [m for m in _cache[tier].get(frozenset((team_a, team_b)), [])
                if m['week'] < week and m['week'] <= current_week]

    wins_a = sum(m['winner'] == team_a for m in meetings)
    wins_b = len(meetings) - wins_a
    leader = team_a if wins_a > wins_b else team_b
    if not meetings:
        summary = 'First meeting this season'
    elif len(meetings) == 1:
        summary = f'{leader} won the only meeting'
    elif wins_a == wins_b:
        summary = f'Tied {wins_a}–{wins_b}'
    else:
        summary = f'{leader} leads {max(wins_a, wins_b)}–{min(wins_a, wins_b)}'

    return {
        'team_a': team_a,
        'team_b': team_b,
        'wins_a': wins_a,
        'wins_b': wins_b,
        'summary': summary,
        # Newest first, each score told from team_a's side
        'meetings': [dict(week=m['week'], week_label=week_label(m['week']), event=m['event'],
                          score_a=m['scores'][team_a], score_b=m['scores'][team_b],
                          winner=m['winner'], won=m['winner'] == team_a, link=m['link'])
                     for m in reversed(meetings)],
    }
