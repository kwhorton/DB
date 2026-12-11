from flask import Flask, redirect, render_template, request, session, url_for
import pickle
from show_results import *
from show_standings import *
from itertools import groupby
from league import H2H_WEEKS, TOURNEY_TYPES, FIRST_TOURNEY_WEEK, PLAYOFF_WEEKS, PLAYOFF_ROUND_NAMES
from tourney import subtype_of, backfill_game_records
from playoffs import playoff_seeds
from news import league_news
from promotion import promotion_picture, LAST_REGULAR_WEEK
from awards import (TierAwards, KINDS, OFFENSE_WEIGHTS, DEFENSE_WEIGHTS,
                    QUALIFY_SHARE, HOT_WEEKS, MATCH_WIN_BONUS, match_mvp, event_leaders)
from trends import player_trends, team_trends
from team_locations import TEAM_LOCATIONS
from head_to_head import head_to_head
import offseason_view

# Load all tiers data
with open("season_all_tiers.pkl", "rb") as f:
    all_tiers_data = pickle.load(f)

# Seasons saved before game records were kept get them rebuilt from their matches
for tier_data in all_tiers_data.values():
    backfill_game_records(tier_data['teams'], tier_data['schedule'], tier_data['all_tourneys'])

# Impact scores and leaderboards for each tier, built once from the game logs
tier_awards = {tier: TierAwards(data['teams'], data['schedule'], data['all_tourneys'],
                               data.get('playoff_rounds', []))
               for tier, data in all_tiers_data.items()}

# Home page articles, written the first time each (tier, week) is shown
_news = {}


def news_for(tier, week):
    if (tier, week) not in _news:
        _news[(tier, week)] = league_news(tier, all_tiers_data[tier], tier_awards[tier], week)
    return _news[(tier, week)]

# Available tiers
AVAILABLE_TIERS = ['Tier 1', 'Tier 2', 'Tier 3', 'Tier 4']

app = Flask(__name__)
app.secret_key = 'your_secret_key'  # Set a proper secret key

app.config["TEMPLATES_AUTO_RELOAD"] = True

def format_full_name(name):
    """Convert 'JOHN DOE' to 'John Doe'"""
    return name.title()

def format_short_name(name):
    """Convert 'JOHN DOE' to 'J. Doe'"""
    parts = name.split()
    if len(parts) >= 2:
        return f"{parts[0][0]}. {parts[-1].title()}"
    return name.title()

app.jinja_env.filters['ordinal'] = ordinal
app.jinja_env.filters['full_name'] = format_full_name
app.jinja_env.filters['short_name'] = format_short_name

def award_info(pid, player, team, impact, **extra):
    """An MVP or leaderboard row as plain values, for templates and JSON."""
    return dict(pid=pid,
                name=format_short_name(player.name),
                team=team.team_name,
                overall=impact.overall,
                hits=impact.hits,
                hit_by=impact.hit_by,
                catches=impact.catches,
                stat_line=stat_line(impact),
                **extra)

def plural(n, one, many):
    return f"{n} {one if n == 1 else many}"

def stat_line(impact):
    """'3 hits · hit 2 times · 1 catch'"""
    return ' · '.join([plural(impact.hits, 'hit', 'hits'),
                       'hit ' + plural(impact.hit_by, 'time', 'times'),
                       plural(impact.catches, 'catch', 'catches')])

def series_info(team_a, team_b, week, current_week):
    """The two teams' season series entering `week`, with links to watch
    each earlier meeting."""
    tier = session.get('current_tier', 'Tier 1')
    series = head_to_head(tier, all_tiers_data[tier], team_a, team_b, week, current_week)
    for m in series['meetings']:
        endpoint, args = m.pop('link') or (None, None)
        m['url'] = url_for(endpoint, **args) if endpoint else None
    return series

def match_mvp_info(match):
    mvp = match_mvp(match)
    if mvp is None:
        return None
    return award_info(mvp['pid'], mvp['player'], mvp['team'], mvp['impact'])

def event_leaders_info(matches, top=5):
    """Top players across a tournament or playoff run; the first is its MVP."""
    return [award_info(row['pid'], row['player'], row['team'], row['impact'],
                       rank=row['rank'], match_wins=row['match_wins'], score=row['score'])
            for row in event_leaders(matches)[:top]]

@app.before_request
def set_current_week_and_tier():
    # Get current week from session or default to 1
    if 'current_week' not in session:
        session['current_week'] = 1
    
    # Get current tier from session or default to Tier 1
    if 'current_tier' not in session:
        session['current_tier'] = 'Tier 1'
    
    # Check if week is being changed
    if request.args.get('set_week'):
        session['current_week'] = float(request.args.get('set_week'))
    
    # Check if tier is being changed
    if request.args.get('set_tier'):
        new_tier = request.args.get('set_tier')
        if new_tier in AVAILABLE_TIERS:
            session['current_tier'] = new_tier
    
    return None

@app.context_processor
def inject_globals():
    return {
        'current_week': session.get('current_week', 1),
        'current_tier': session.get('current_tier', 'Tier 1'),
        'available_tiers': AVAILABLE_TIERS
    }

def get_current_tier_data():
    """Helper function to get current tier's data"""
    tier = session.get('current_tier', 'Tier 1')
    return all_tiers_data[tier]

@app.route("/")
def home():
    current_week = session.get('current_week', 1)
    tier_data = get_current_tier_data()

    teams = tier_data['teams']
    schedule = tier_data['schedule']
    all_tourneys = tier_data['all_tourneys']

    # Playoff seeds beside each team, once any results are in
    n = results_through(current_week)
    seed_of = {team.team_name: seed for seed, team in enumerate(playoff_seeds(teams, n), start=1)} if n else {}

    recent_weeks, recent = recent_results(teams, schedule, current_week)

    return render_template("home.html",
                           recent_weeks=recent_weeks, recent=recent,
                           news=news_for(session.get('current_tier', 'Tier 1'), current_week),
                           standings_data=get_standings_by_division(teams, schedule, all_tourneys, current_week),
                           seed_of=seed_of,
                           promo=promotion_info(current_week),
                           upcoming=upcoming_info(teams, schedule, all_tourneys, current_week))

def promotion_info(current_week):
    """Promotion/relegation picture for the current tier as of current_week."""
    tier = session.get('current_tier', 'Tier 1')
    data = all_tiers_data[tier]
    n = results_through(min(current_week, LAST_REGULAR_WEEK))
    return promotion_picture(tier, AVAILABLE_TIERS, data['teams'], n,
                             data.get('playoff_rounds', []), current_week)

def upcoming_info(teams, schedule, all_tourneys, current_week):
    """The next week's head-to-head matchups or projected tournament seeds,
    the next playoff round, or None once the season is over."""
    next_week = next((w for w in WEEKS + PLAYOFF_WEEKS if w > current_week), None)
    if next_week is None:
        return None
    if next_week in PLAYOFF_WEEKS:
        return {'week': next_week, 'kind': 'playoffs',
                'name': PLAYOFF_ROUND_NAMES[PLAYOFF_WEEKS.index(next_week)]}

    n, rating_week = snapshot(next_week, current_week)

    def side(team):
        return {'team': team.team_name,
                'score': sum(team.score[:n]),
                'division': team.division,
                'place': division_place(team, teams, n, rating_week)}

    if next_week in H2H_WEEKS:
        return {'week': next_week, 'kind': 'h2h',
                'matches': [(side(m.team1), side(m.team2))
                            for m in schedule if m.week == next_week]}

    # Seeds projected from what's known so far, as the schedule page does
    groups = [{'id': t.id,
               'subtype': subtype_of(t, all_tourneys),
               'teams': [side(team) for team, _ in ranked(t.team_list, n, rating_week)]}
              for t in all_tourneys if t.week == next_week]
    return {'week': next_week, 'kind': 'tournament',
            'type': TOURNEY_TYPES[int(next_week) - FIRST_TOURNEY_WEEK], 'groups': groups}

@app.route("/standings")
def index():
    current_week = session.get('current_week', 1)
    tier_data = get_current_tier_data()
    
    teams = tier_data['teams']
    schedule = tier_data['schedule']
    all_tourneys = tier_data['all_tourneys']
    
    standings_data = get_standings_by_division(teams, schedule, all_tourneys, current_week)
    playoff_standings = get_playoff_standings(teams, schedule, all_tourneys, current_week)

    return render_template("index.html", standings_data=standings_data, playoff_standings=playoff_standings,
                           promo=promotion_info(current_week),
                           player_of_week=player_of_week_info(current_week))

def player_of_week_info(current_week, runners_up=4):
    """The latest played week's Player of the Week (top overall impact above
    that week's tier average) and the next few, or None before Week 1."""
    awards = tier_awards[session.get('current_tier', 'Tier 1')]
    weeks = awards.weeks_through(current_week)
    if not weeks:
        return None
    week = weeks[-1]
    lines = awards.by_week[week]
    rows = [award_info(r['pid'], r['player'], r['team'], lines[r['pid']],
                       above_avg=r['above_avg'], games=r['games'])
            for r in awards.player_of_week(week)[:runners_up + 1]]
    return {'week': week, 'winner': rows[0], 'runners_up': rows[1:]}

@app.route('/team/<team_name>')
def team_page(team_name):
    current_week = session.get('current_week', 1)
    tier_data = get_current_tier_data()
    
    teams = tier_data['teams']
    schedule = tier_data['schedule']
    all_tourneys = tier_data['all_tourneys']

    # Get the team object
    team = [team for team in teams if team.team_name == team_name][0]
    
    # Check if we're in preseason (Week 0)
    if current_week == 0:
        # Preseason mode - show preview
        players = []
        for player in team.players:
            # Use initial stats (aimmax, speedmax, etc.)
            s = player.get_start_stats()
            players.append({
                'pid': player.pid,
                'name': player.name,
                'avg_stats': 0.25*(s['Aim']+s['Speed']+s['Throw']+s['Hands']),
                'aim': s['Aim'],
                'speed': s['Speed'],
                'throw': s['Throw'],
                'hands': s['Hands'],
                'games_played': 0
            })
        
        # Get schedule preview for this team
        team_schedule = []
        
        # Get H2H matches
        for week in H2H_WEEKS:
            week_matches = [m for m in schedule if m.week == week and 
                          (m.team1.team_name == team_name or m.team2.team_name == team_name)]
            if week_matches:
                match = week_matches[0]
                opponent = match.team2.team_name if match.team1.team_name == team_name else match.team1.team_name
                home_away = "vs" if match.team1.team_name == team_name else "@"
                team_schedule.append({
                    'week': week,
                    'type': 'H2H',
                    'opponent': opponent,
                    'home_away': home_away
                })
        
        # Get tournament schedule
        for week, tourney_type in enumerate(TOURNEY_TYPES, start=FIRST_TOURNEY_WEEK):
            team_schedule.append({
                'week': week,
                'type': 'Tournament',
                'tournament_type': tourney_type,
                'opponent': None,
                'home_away': None
            })
        
        return render_template('team.html',
                             team=team,
                             players=players,
                             results_html=None,
                             is_preseason=True,
                             team_schedule=team_schedule)
    
    else:
        # Regular season mode - show results and current stats
        results_html = results(team_name, teams, schedule, all_tourneys, current_week)
        
        # Get player roster
        players = []
        for player in team.players:
            
            gp_total = 0
            for stat in player.all_stats:
                if stat['Week'] <= current_week:
                    gp_total += stat['GP']

                if stat['Week'] == current_week:
                    stats = [stat['Aim'],stat['Speed'],stat['Throw'],stat['Hands']]
            avg_stats = sum(stats)/len(stats)

                    
            players.append({
                'pid': player.pid,
                'name': player.name,
                'avg_stats': avg_stats,
                'aim': stats[0],
                'speed': stats[1],
                'throw': stats[2],
                'hands': stats[3],
                'games_played': gp_total
                })
        
        return render_template('team.html',
                             team=team,
                             players=players,
                             results_html=results_html,
                             is_preseason=False,
                             team_schedule=None,
                             trends=team_trends(team, teams,
                                                tier_awards[session.get('current_tier', 'Tier 1')],
                                                current_week))

@app.route("/schedule")
@app.route("/schedule/<week>")
def wkschedule(week = None):
    current_week = session.get('current_week', 16)  # "Today's date"
    tier_data = get_current_tier_data()
    
    teams = tier_data['teams']
    schedule = tier_data['schedule']
    all_tourneys = tier_data['all_tourneys']
    
    week_num = float(week) if week is not None else 1

    if week_num in PLAYOFF_WEEKS:
        return render_template('wkschedule.html', week=week_num, is_tournament=False,
                               is_playoffs=True, playoff=playoff_week_info(week_num, current_week),
                               show_results=week_num <= current_week, tourney_show=None)

    # Determine if results should be shown
    show_results = week_num <= current_week
    tourney_show = True if show_results else week_num not in [7, 11, 14]

    # Each team as it enters week_num, limited to what's known as of current_week:
    #   n           = number of score entries to count
    #   rating_week = which all_stats entry to use for ratings
    n, rating_week = snapshot(week_num, current_week)

    if week_num in H2H_WEEKS:
        filtered_schedule = [match for match in schedule if match.week==week_num]

        for event in filtered_schedule:
            event.schedule_index = schedule.index(event)
            event.team1_ratings = get_week_rating(event.team1, rating_week)
            event.team2_ratings = get_week_rating(event.team2, rating_week)
            event.team1_rating = sum(event.team1_ratings.values()) / 4
            event.team2_rating = sum(event.team2_ratings.values()) / 4
            event.team1_score = sum(event.team1.score[:n])
            event.team2_score = sum(event.team2.score[:n])
            event.team1_division = event.team1.division
            event.team2_division = event.team2.division
            event.team1_place = division_place(event.team1, teams, n, rating_week)
            event.team2_place = division_place(event.team2, teams, n, rating_week)
            event.mvp = match_mvp_info(event) if show_results else None
            event.series = series_info(event.team1.team_name, event.team2.team_name,
                                       week_num, current_week)
          

        return render_template('wkschedule.html', week=week_num, is_tournament=False,
                               events=filtered_schedule, show_results=show_results,
                               tourney_show=None)

    else:
        tournaments = []
        for tourney in all_tourneys:
            if tourney.week == week_num:
                # Played weeks list the bracket's actual seeds. Future weeks project
                # them from what's known so far (score, tourney wins, H2H wins, game %),
                # since the actual seeding would reveal results not yet played.
                if show_results:
                    seeded = tourney.team_list
                else:
                    seeded = [team for team, _ in ranked(tourney.team_list, n, rating_week)]
                teams_info = []
                for team in seeded:
                    team_ratings = get_week_rating(team, rating_week)
                    s = team.score[:n]
                    teams_info.append({
                        'team': team.team_name,
                        'score': sum(s),
                        'division': team.division,
                        'place': division_place(team, teams, n, rating_week),
                        'ratings': team_ratings,
                        'rating': sum(team_ratings.values()) / 4,
                        'FP': s.count(21),
                        'H2H': s[:4].count(15)
                    })

                tournaments.append({
                    'id': tourney.id,
                    'type': getattr(tourney, 'type', None),
                    'subtype': subtype_of(tourney, all_tourneys),
                    'teams_info': teams_info
                })

        return render_template('wkschedule.html', week=week_num, is_tournament=True,
                               tournaments=tournaments, show_results=show_results,
                               tourney_show=tourney_show)

def playoff_week_info(week_num, current_week):
    """One playoff round for the schedule page, match by match in the order
    played. A team that got to a match by winning or losing an earlier match
    of the round carries that match as its feeder, so the page can show
    "Winner of Match 3" until that match's result has been revealed."""
    tier_data = get_current_tier_data()
    teams = tier_data['teams']
    rounds = tier_data.get('playoff_rounds', [])
    round_num = PLAYOFF_WEEKS.index(week_num) + 1
    info = {'num': round_num, 'name': PLAYOFF_ROUND_NAMES[round_num - 1],
            'has_playoffs': bool(rounds), 'field_known': False, 'played': False,
            'stages': [], 'advancers': [], 'eliminated': [], 'finish_order': []}
    if not rounds:
        return info
    rnd = rounds[round_num - 1]

    # Each round's field is set once the one before it has been played
    prev_week = PLAYOFF_WEEKS[round_num - 2] if round_num > 1 else LAST_REGULAR_WEEK
    info['field_known'] = current_week >= prev_week
    info['played'] = week_num <= current_week
    if not info['field_known']:
        return info

    seed_of = {team: seed for seed, team in enumerate(playoff_seeds(teams), start=1)}
    rating_week = week_num if info['played'] else rating_week_for(current_week)

    def entry(team):
        return {'seed': seed_of[team], 'team_name': team.team_name}

    def side(team, feeder):
        return dict(entry(team),
                    score=sum(team.score[:results_through(LAST_REGULAR_WEEK)]),
                    division=team.division,
                    rating=team_rating(team, rating_week),
                    feeder=feeder)

    matches = []
    for i, (m, label) in enumerate(zip(rnd.matches, rnd.labels)):
        feeders = []
        for team in (m.team1, m.team2):
            # The team's latest earlier match in this round, and how it went
            prev = next((j for j in range(i - 1, -1, -1)
                         if team in (rnd.matches[j].team1, rnd.matches[j].team2)), None)
            if prev is None:
                feeders.append(None)
            else:
                pm = rnd.matches[prev]
                won = (pm.winner == 1) == (team is pm.team1)
                feeders.append({'match': prev, 'won': won})
        # A rematch (Championship, game 2) only exists because of how the
        # match before it went, so it stays hidden until that is revealed
        rematch = (all(feeders) and feeders[0]['match'] == feeders[1]['match'])
        if rematch and not info['played']:
            continue
        matches.append({
            'index': i,
            'label': label,
            'team1': side(m.team1, feeders[0]),
            'team2': side(m.team2, feeders[1]),
            'rematch': rematch,
            'score': m.match_score,
            'winner': m.winner,
            'games': [g.winner for g in m.games],
            'mvp': match_mvp_info(m) if info['played'] else None,
            'series': series_info(m.team1.team_name, m.team2.team_name, week_num, current_week),
        })
    info['stages'] = [{'label': label, 'matches': list(group)}
                      for label, group in groupby(matches, key=lambda m: m['label'])]

    if info['played']:
        info['advancers'] = [entry(t) for t in sorted(rnd.advancers, key=seed_of.get)]
        info['eliminated'] = [entry(t) for t in rnd.team_list
                              if t not in rnd.advancers and rnd.advancers]
        info['finish_order'] = [entry(t) for t in rnd.finish_order]
    return info

@app.route('/tournament/<int:tournament_id>')
def view_tournament(tournament_id):
    tier_data = get_current_tier_data()
    all_tourneys = tier_data['all_tourneys']
    
    tourney = all_tourneys[tournament_id]
    current_tier = session.get('current_tier', 'Tier 1')
    current_week = session.get('current_week', 1)

    tournament_type = getattr(tourney, 'type', None)
    tournament_subtype = subtype_of(tourney, all_tourneys)
    
    # Seeds in bracket order, with each team's score and rating entering the
    # week (limited to what's known as of current_week, as on the schedule page)
    n, rating_week = snapshot(tourney.week, current_week)
    teams_info = {}
    for seed, team in enumerate(tourney.team_list, start=1):
        teams_info[team.team_name] = {
            'seed': seed,
            'score': sum(team.score[:n]),
            'rating': team_rating(team, rating_week)
        }
    tournament_data = {
        'year': tourney.year,
        'week': tourney.week,
        'tier': current_tier,
        'tournament_type': tournament_type,
        'tournament_subtype': tournament_subtype,
        'tournament_id': tournament_id,
        'teams_info': teams_info,
        'leaders': event_leaders_info(tourney.matches),
        'win_bonus': MATCH_WIN_BONUS,
        'matches': []
    }
    
    for match in tourney.matches:
        if match:
            match_data = {
                'team1_name': match.team1.team_name,
                'team2_name': match.team2.team_name,
                'team1_score': match.match_score[0],
                'team2_score': match.match_score[1],
                'winner': match.winner,
                'games': [{'winner': game.winner} for game in match.games],
                'mvp': match_mvp_info(match),
                'series': series_info(match.team1.team_name, match.team2.team_name,
                                      tourney.week, current_week)
            }
            tournament_data['matches'].append(match_data)
        else:
            tournament_data['matches'].append(None)
    
    return render_template('tournament.html', tournament_data=tournament_data)


@app.route('/player/<pid>')
def player_page(pid):
    current_week = session.get('current_week', 16)
    tier_data = get_current_tier_data()
    teams = tier_data['teams']
    
    # Find the player
    player = None
    player_team = None
    
    for team in teams:
        for p in team.players:
            if p.pid == pid:
                player = p
                player_team = team
                break
        if player:
            break
    
    if not player:
        return "Player not found", 404
    
    # Get all stats up to current_week
    stats_history = []
    for stat in player.all_stats:
        if stat['Week'] <= current_week:
            stats_history.append({
                'week': stat['Week'],
                'gp': stat['GP'],
                'throws': stat['Throws'],
                'hits': stat['Hits'],
                'blocked': stat['Blocked'],
                'caught': stat['Caught'],
                'targeted': stat['Targeted'],
                'hit': stat['Hit'],
                'blocks': stat['Blocks'],
                'catches': stat['Catches']
            })

    stats_for_week = get_player_ranks(teams,current_week)
    current_stats = [stat for stat in stats_for_week if stat['pid'] == pid]

    # Trophy case: awards won and season-race standing as of current_week
    awards = tier_awards[session.get('current_tier', 'Tier 1')]
    trophies = awards.trophies(pid, current_week)
    trophies['tournament_mvps'] = [{
        'id': tourney.id,
        'week': tourney.week,
        'type': getattr(tourney, 'type', None),
        'subtype': subtype_of(tourney, tier_data['all_tourneys']),
        'won': tourney.finish_order[0] is player_team,
        'score': row['score']
    } for tourney, row in trophies['tournament_mvps']]
    played_weeks = awards.weeks_through(current_week)
    race = {}
    for kind in KINDS:
        row = next((r for r in awards.season_race(current_week, kind) if r['pid'] == pid), None)
        if row and row['games']:
            race[kind] = row

    return render_template('player.html',
                         player=player,
                         team=player_team,
                         current_stats=current_stats[0],
                         stats_history=stats_history,
                         trophies=trophies,
                         race=race,
                         race_through=played_weeks[-1] if played_weeks else None,
                         season_over=bool(played_weeks) and played_weeks[-1] == awards.weeks[-1],
                         trends=player_trends(awards, pid, current_week))


def render_match_animation(match, match_index, game_index, tournament_id=None, playoff_round=None):
    """Render dodgeball_animation.html for one game of a match.

    tournament_id and playoff_round are None for regular season matches;
    playoff matches set playoff_round (1-3) instead of tournament_id."""
    if game_index is None:
        game_index = 0

    if not hasattr(match, 'games') or game_index >= len(match.games):
        return "Game not found", 404

    game = match.games[game_index]
    game_log = game.log if getattr(game, 'log', None) else []

    players = match.team1.players + match.team2.players
    player_names = {p.pid: p.name for p in players if getattr(p, 'name', None)}

    # Play logs of the match's earlier games; the page adds this game's
    # throws as they are shown
    all_games_logs = []
    for g in match.games[:game_index]:
        all_games_logs.extend(getattr(g, 'log', []))

    # Which set this game is in, and its position within that set
    current_set = 0
    game_in_set = 0
    games_counted = 0
    for set_idx, (wins1, wins2) in enumerate(match.set_results):
        if games_counted + wins1 + wins2 > game_index:
            current_set = set_idx
            game_in_set = game_index - games_counted + 1
            break
        games_counted += wins1 + wins2

    # Sets won so far (completed sets only)
    current_set_scores = [0, 0]
    for wins1, wins2 in match.set_results[:current_set]:
        current_set_scores[0 if wins1 > wins2 else 1] += 1

    # Game score within the current set BEFORE this game
    current_game_scores = [0, 0]
    set_start_game = sum(w1 + w2 for w1, w2 in match.set_results[:current_set])
    for g in match.games[set_start_game:game_index]:
        if g.winner in (1, 2):
            current_game_scores[g.winner - 1] += 1

    match_info = {
        'team1': match.team1.team_name,
        'team2': match.team2.team_name,
        'week': match.week,
        'game_number': game_index + 1,
        'total_games': len(match.games),
        'current_set': current_set + 1,
        'game_in_set': game_in_set,
        'set_scores': current_set_scores,
        'game_scores': current_game_scores,
        'is_tournament': tournament_id is not None or playoff_round is not None,
        'tournament': tournament_id,
        'playoff_round': playoff_round,
        'team1_roster': [p.pid for p in match.team1.players],
        'team2_roster': [p.pid for p in match.team2.players]
    }

    # The page tracks impact as the games play out and reveals the match MVP
    # only once the last game has finished
    return render_template('dodgeball_animation.html',
                         game_log=game_log,
                         all_games_logs=all_games_logs,
                         match_info=match_info,
                         match_index=match_index,
                         game_index=game_index,
                         player_names=player_names,
                         match_mvp=match_mvp_info(match),
                         offense_weights=OFFENSE_WEIGHTS,
                         defense_weights=DEFENSE_WEIGHTS)


@app.route('/animate/match/<int:match_index>')
@app.route('/animate/match/<int:match_index>/game/<int:game_index>')
def animate_match(match_index, game_index=None):
    """Animate a regular season match - shows all games in sequence"""
    schedule = get_current_tier_data()['schedule']

    if match_index >= len(schedule):
        return "Match not found", 404

    return render_match_animation(schedule[match_index], match_index, game_index)


@app.route('/animate/tournament/<int:tournament_id>/<int:match_index>')
@app.route('/animate/tournament/<int:tournament_id>/<int:match_index>/game/<int:game_index>')
def animate_tournament_match(tournament_id, match_index, game_index=None):
    all_tourneys = get_current_tier_data()['all_tourneys']

    if tournament_id >= len(all_tourneys):
        return "Tournament not found", 404

    tourney = all_tourneys[tournament_id]

    if match_index >= len(tourney.matches) or not tourney.matches[match_index]:
        return "Match not found", 404

    return render_match_animation(tourney.matches[match_index], match_index, game_index,
                                  tournament_id=tournament_id)


@app.route('/animate/playoffs/<int:round_num>/<int:match_index>')
@app.route('/animate/playoffs/<int:round_num>/<int:match_index>/game/<int:game_index>')
def animate_playoff_match(round_num, match_index, game_index=None):
    rounds = get_current_tier_data().get('playoff_rounds', [])

    if not 1 <= round_num <= len(rounds):
        return "Playoff round not found", 404

    matches = rounds[round_num - 1].matches
    if match_index >= len(matches):
        return "Match not found", 404

    return render_match_animation(matches[match_index], match_index, game_index,
                                  playoff_round=round_num)


@app.route('/playoffs')
def playoffs_page():
    current_week = session.get('current_week', 1)
    tier_data = get_current_tier_data()
    teams = tier_data['teams']
    rounds = tier_data.get('playoff_rounds', [])
    last_regular_week = FIRST_TOURNEY_WEEK + len(TOURNEY_TYPES) - 1

    # Seeds as of current_week; projected until the regular season is over.
    # Ratings are as of current_week, but no later than the end of the season
    # for seasons simulated without playoffs (no playoff-week player stats).
    n = results_through(min(current_week, last_regular_week))
    rw = rating_week_for(current_week if rounds else min(current_week, last_regular_week))
    seeds = playoff_seeds(teams, n)
    seed_of = {team: i for i, team in enumerate(seeds, start=1)}
    leaders = set()
    seen_divisions = set()
    for team, _ in ranked(teams, n, rw):
        if team.division not in seen_divisions:
            leaders.add(team)
        seen_divisions.add(team.division)

    seed_rows = [{
        'seed': seed,
        'team_name': team.team_name,
        'division': team.division,
        'score': sum(team.score[:n]),
        'rating': team_rating(team, rw),
        'is_leader': team in leaders,
        'has_bye': seed <= 4
    } for seed, team in enumerate(seeds, start=1)]

    def entry(team):
        return {'seed': seed_of[team], 'team_name': team.team_name}

    round_data = []
    field_known = current_week >= last_regular_week
    for round_num, (name, week) in enumerate(zip(PLAYOFF_ROUND_NAMES, PLAYOFF_WEEKS), start=1):
        rnd = rounds[round_num - 1] if round_num <= len(rounds) else None
        played = rnd is not None and week <= current_week
        data = {
            'num': round_num,
            'name': name,
            'week': week,
            'played': played,
            'field': [entry(t) for t in rnd.team_list] if rnd and field_known else None,
            'stages': [],
            'advancers': [],
            'eliminated': [],
            'finish_order': [],
            'mvp': None
        }
        if played:
            matches = [{
                'index': i,
                'label': label,
                'team1': entry(m.team1),
                'team2': entry(m.team2),
                'score1': m.match_score[0],
                'score2': m.match_score[1],
                'winner': m.winner,
                'mvp': match_mvp_info(m)
            } for i, (m, label) in enumerate(zip(rnd.matches, rnd.labels))]
            # Consecutive matches of the same stage form a bracket column
            data['stages'] = [{'label': label, 'matches': list(group)}
                              for label, group in groupby(matches, key=lambda m: m['label'])]
            data['advancers'] = [entry(t) for t in sorted(rnd.advancers, key=seed_of.get)]
            data['eliminated'] = [entry(t) for t in rnd.team_list
                                  if t not in rnd.advancers and rnd.advancers]
            data['finish_order'] = [entry(t) for t in rnd.finish_order]
            if rnd.finish_order:    # the Final Four
                data['mvp'] = event_leaders_info(rnd.matches, top=1)[0]
        # The next round's field is set once this one has been played
        field_known = played
        round_data.append(data)

    champion = round_data[-1]['finish_order'][0] if round_data[-1]['finish_order'] else None

    # Playoff MVP race over the rounds played so far; final once the Final Four is
    played_matches = [m for rnd, data in zip(rounds, round_data) if data['played']
                      for m in rnd.matches]
    playoff_leaders = event_leaders_info(played_matches) if played_matches else []
    rounds_played = sum(data['played'] for data in round_data)

    return render_template('playoffs.html',
                           seeds=seed_rows,
                           projected=current_week < last_regular_week,
                           has_playoffs=bool(rounds),
                           rounds=round_data,
                           champion=champion,
                           playoff_leaders=playoff_leaders,
                           rounds_played=rounds_played,
                           playoffs_complete=champion is not None,
                           win_bonus=MATCH_WIN_BONUS)


@app.route('/leaders')
def leaders_page():
    current_week = session.get('current_week', 1)
    tier_data = get_current_tier_data()
    awards = tier_awards[session.get('current_tier', 'Tier 1')]

    divisions = sorted({team.division for team in tier_data['teams']})
    division = request.args.get('division')
    if division not in divisions:
        division = None
    race_kind = request.args.get('race')
    if race_kind not in KINDS:
        race_kind = 'overall'
    show_all = request.args.get('show') == 'all'

    def scoped(rows):
        """Race rows in the selected division, placed within it; else the tier."""
        return [dict(row,
                     place=row['div_rank'] if division else row['rank'],
                     change=row['div_move'] if division else row['move'],
                     is_new=row['prev_rank'] is None)
                for row in rows if division is None or row['division'] == division]

    races = {kind: scoped(awards.season_race(current_week, kind)) for kind in KINDS}
    race_table = [row for row in races[race_kind] if row['games'] > 0]

    played_weeks = awards.weeks_through(current_week)
    groups = []
    for category in awards.stat_leaders(current_week, division):
        if not groups or groups[-1]['name'] != category['group']:
            groups.append({'name': category['group'], 'categories': []})
        groups[-1]['categories'].append(category)

    return render_template('leaders.html',
                           divisions=divisions,
                           division=division,
                           through_week=played_weeks[-1] if played_weeks else None,
                           season_over=bool(played_weeks) and played_weeks[-1] == awards.weeks[-1],
                           races=races,
                           race_kind=race_kind,
                           race_table=race_table if show_all else race_table[:25],
                           race_total=len(race_table),
                           show_all=show_all,
                           stat_groups=groups,
                           offense_weights=OFFENSE_WEIGHTS,
                           defense_weights=DEFENSE_WEIGHTS,
                           qualify_pct=round(QUALIFY_SHARE * 100),
                           hot_weeks=HOT_WEEKS)


@app.route('/awards')
def awards_page():
    current_week = session.get('current_week', 1)
    tier_data = get_current_tier_data()
    awards = tier_awards[session.get('current_tier', 'Tier 1')]
    honors = awards.season_honors(current_week)

    # Postseason honors, once the Final Four has been played
    postseason = None
    rounds = tier_data.get('playoff_rounds', [])
    if rounds and rounds[-1].week <= current_week:
        postseason = {
            'champion': rounds[-1].finish_order[0].team_name,
            'playoff_mvp': event_leaders_info([m for rnd in rounds for m in rnd.matches], top=1)[0],
            'final_four_mvp': event_leaders_info(rounds[-1].matches, top=1)[0],
        }

    return render_template('awards.html',
                           honors=honors,
                           qualify_pct=round(QUALIFY_SHARE * 100),
                           postseason=postseason,
                           has_playoffs=bool(rounds))


@app.route('/offseason')
@app.route('/offseason/<step>')
def offseason_page(step=None):
    """The offseason, revealed a step at a time (offseason_view.STEPS).
    ?reveal=next shows the next step, ?reveal=all every step, ?reset=1
    hides them all again. Steps not yet revealed can't be opened."""
    o = offseason_view.load()
    if o is None:
        return render_template('offseason.html', off=None)
    keys = offseason_view.STEP_KEYS
    state = f'offseason_{o.year}_revealed'
    revealed = session.get(state, 0)
    action = request.args.get('reveal')
    if action or request.args.get('reset'):
        revealed = (0 if request.args.get('reset') else len(keys) if action == 'all'
                    else min(revealed + 1, len(keys)))
        session[state] = revealed
        return redirect(url_for('offseason_page', step=keys[revealed - 1]) if revealed
                        else url_for('offseason_page'))
    if step is None and revealed:
        step = keys[revealed - 1]
    if step is not None and step not in keys:
        return "No such offseason step", 404
    locked = step is not None and keys.index(step) >= revealed
    tier = session.get('current_tier', 'Tier 1')
    shown = step if step and not locked else None
    return render_template('offseason.html', off=o, steps=offseason_view.STEPS, revealed=revealed,
                           step=step, locked=locked,
                           step_index=keys.index(step) if step else None,
                           data=o.step(shown, tier) if shown else None,
                           news=o.news(shown, tier) if shown else [],
                           tiers=offseason_view.TIERS)


@app.route('/map')
def map_page():
    """Every team pinned on a map, colored by division, filterable by tier."""
    teams = []
    missing = []
    for tier in AVAILABLE_TIERS:
        for team in all_tiers_data[tier]['teams']:
            loc = TEAM_LOCATIONS.get(team.team_name)
            if loc is None:
                missing.append(team.team_name)
                continue
            teams.append({'name': team.team_name, 'tier': tier, 'division': team.division,
                          'lat': loc[0], 'lng': loc[1],
                          'url': url_for('team_page', team_name=team.team_name, set_tier=tier)})
    divisions = sorted({t['division'] for t in teams})
    return render_template('map.html', teams=teams, divisions=divisions, missing=missing)


if __name__ == "__main__":
    app.run(debug=True)
