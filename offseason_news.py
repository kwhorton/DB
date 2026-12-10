"""News articles for the Offseason tab, one set per step (offseason_view.STEPS).

Like news.py, each article is {'kind', 'headline', 'paragraphs'} and the
prose is template text with a few variants, picked by a random generator
seeded from the year and step, so an article reads the same each visit.
Articles use only what fans could know: moves, ratings, last season's stat
lines, scouting reports and GMs' stated reasons."""
import random
import zlib
from collections import Counter

from news import counted, join, number
from offseason_view import KIND_LABELS, TIERS

TAGS = {'lead': 'Top story', 'story': 'Offseason', 'roundup': 'Roundup'}


def article(kind, headline, *paragraphs):
    return {'kind': kind, 'headline': headline, 'paragraphs': [p for p in paragraphs if p]}


def pick(rng, *options):
    return rng.choice(options)


def seasons(n):
    return counted(n, 'season')


def step_news(o, key, tier):
    rng = random.Random(zlib.crc32(f'{o.year}:{key}:{tier}'.encode()))
    if key.startswith('signings-'):
        return signings_news(o, TIERS[int(key.split('-')[1]) - 1], rng)
    return globals()[f'{key}_news'](o, tier, rng)


# ---------------------------------------------------------------- steps

def moves_news(o, tier, rng):
    out = []
    up = {t: [m['team'] for m in o.log['moves'] if m['to'] == t and TIERS.index(m['to']) < TIERS.index(m['from'])]
          for t in TIERS}
    down = {t: [m['team'] for m in o.log['moves'] if m['to'] == t and TIERS.index(m['to']) > TIERS.index(m['from'])]
            for t in TIERS}
    if up['Tier 1']:
        out.append(article('lead', f"{join(up['Tier 1'])} reach Tier 1",
                           pick(rng, f"The top flight has new faces for {o.year}.",
                                f"Four clubs earned their place among the league's elite for {o.year}."),
                           f"They replace {join(down['Tier 2'])}, who drop to Tier 2." if down['Tier 2'] else None))
    for t in TIERS[1:]:
        if up[t] or down[t]:
            parts = ([f'{number(len(up[t]))} up from below'] if up[t] else []) + \
                    ([f'{number(len(down[t]))} down from above'] if down[t] else [])
            out.append(article('story', f'{t} welcomes {counted(len(up[t]) + len(down[t]), "team")}: '
                                        + ', '.join(parts),
                               f"Up from {TIERS[TIERS.index(t) + 1]}: {join(up[t])}." if up[t] else None,
                               f"Down from {TIERS[TIERS.index(t) - 1]}: {join(down[t])}." if down[t] else None))
    data = o.moves(tier)
    changed = [r for r in data['new_divisions'] if not r['moved_tier']]
    if data['new_divisions']:
        out.append(article('roundup', 'Divisions redrawn',
                           *[f"{r['team']} ({r['tier']}): {r['from']} to {r['to']}"
                             for r in data['new_divisions']][:12],
                           f"{counted(len(changed), 'team')} that stayed in their tier changed division "
                           "to keep every division at eight." if changed else None))
    return out


def retirements_news(o, tier, rng):
    data = o.retirements(tier)
    rows = data['rows']
    out = []
    if not rows:
        return [article('lead', 'No retirements this offseason', 'Every player is coming back.')]
    star = max(rows, key=lambda r: (TIERS.index(r['tier']) == 0, r['rating']))
    out.append(article(
        'lead', pick(rng, f"{star['name']} retires after {seasons(star['seasons'])}",
                     f"{star['name']} calls it a career"),
        f"The {star['team']} veteran leaves the game rated {star['rating']:.0f}"
        + (f"; last season they {o.line_phrase(star['pid'])}." if o.line_phrase(star['pid']) else '.'),
        pick(rng, f"{star['team']} now have an extra opening to fill.",
             f"It leaves a hole on the {star['team']} roster.")))
    longest = max((r for r in rows if r is not star), key=lambda r: r['seasons'], default=None)
    if longest and longest['seasons'] >= 15:
        out.append(article('story', f"{longest['name']} retires after {seasons(longest['seasons'])}",
                           f"One of the league's longest careers ends at {longest['team']} ({longest['tier']})."))
    relegated = [r for r in rows if 'relegated' in r['reason']]
    if relegated:
        out.append(article('story', 'Relegation prompts retirements',
                           f"{join([r['name'] + ' (' + r['team'] + ')' for r in relegated[:5]])} "
                           f"{'retires' if len(relegated) == 1 else 'retire'} rather than drop a tier."))
    out.append(article('roundup', f"{counted(len(rows), 'player')} retire",
                       *[f"{t}: {n}" for t, n in data['by_tier']],
                       f"{counted(len(data['gave_up']), 'unsigned player')} gave up on a return."
                       if data['gave_up'] else None))
    return out


def rookies_news(o, tier, rng):
    data = o.rookies(tier)
    rows = data['rows']
    if not rows:
        return []
    top = rows[0]
    out = [article('lead', f"{top['name']} heads the class of {o.year}",
                   f"Scouts grade the {top['background'].lower()} {pick(rng, 'prospect', 'product')} "
                   f"{top['current']} now and {top['upside']} for upside: \"{top['text']}\".",
                   f"The class numbers {len(rows)}, {number(data['college'])} of them from college.")]
    ready = max((r for r in rows if r is not top), key=lambda r: (r['current'], r['upside']), default=None)
    if ready and ready['current'] >= 55:
        out.append(article('story', f"{ready['name']} looks ready now",
                           f"The {ready['background'].lower()} player carries the class's "
                           f"{'top' if ready['current'] >= top['current'] else 'second-best'} current grade, "
                           f"{ready['current']}.", f"Scouts' notes: {ready['text']}."))
    project = max((r for r in rows if r['background'] == 'High school' and r not in (top, ready)),
                  key=lambda r: (r['upside'], -r['current']), default=None)
    if project and project['upside'] >= 60:
        out.append(article('story', f"Project with a ceiling: {project['name']}",
                           f"Graded only {project['current']} today, but {project['upside']} for upside.",
                           pick(rng, 'Someone will have to be patient.', 'A gamble for a patient GM.')))
    split = max((r for r in rows[:40] if r not in (top, ready, project)), key=lambda r: r['split'], default=None)
    if split and split['split_flag']:
        out.append(article('story', f"Scouts split on {split['name']}",
                           f"Teams' upside grades for {split['name']} run from {split['split_range'][0]} to "
                           f"{split['split_range'][1]}, the widest disagreement near the top of the class. "
                           "Some GM will be proven right."))
    return out


def cuts_news(o, tier, rng):
    cuts = [dict(c, tier=o.tier[c['team']]) for c in o.log['cuts']]
    out = []
    star = max(cuts, key=lambda c: c['rating'])
    out.append(article('lead', f"{star['team']} cut {title(star)}",
                       f"{star['team']} ({star['tier']}) let go of a player rated {star['rating']:.0f}"
                       + (f", who {o.line_phrase(star['pid'])} last season." if o.line_phrase(star['pid']) else '.'),
                       f"GM {o.gm.get(star['team'], '')}'s stated reason: {o_reason(star)}."))
    loyal = max((c for c in cuts if c is not star), key=lambda c: c['seasons_with_team'])
    if loyal['seasons_with_team'] >= 3:
        out.append(article('story', f"{title(loyal)} out after {seasons(loyal['seasons_with_team'])} "
                                    f"with {loyal['team']}",
                           pick(rng, 'Loyalty only goes so far.', 'A long stay comes to an end.')))
    teams = Counter(c['team'] for c in cuts)
    three = [t for t, n in teams.items() if n == 3 and o.tier[t] == tier] or \
            [t for t, n in teams.items() if n == 3]
    if three:
        t = three[0]
        out.append(article('story', f"Shake-up at {t}",
                           f"GM {o.gm.get(t, '')} cut three players: "
                           f"{join([title(c) for c in cuts if c['team'] == t])}."))
    if o.contracts_on:
        out += contract_cut_news(o, cuts, rng)
    hist = Counter(teams.values())
    no_cut = sum(1 for t in o.tier if t not in teams)
    out.append(article('roundup', f"{len(cuts)} cuts across the league",
                       f"{number(hist[1]).capitalize()} teams made a single cut; "
                       f"{number(hist[2])} cut two and {number(hist[3])} cut three.",
                       f"{counted(no_cut, 'team').capitalize()} couldn't cut anyone: "
                       "every player they wanted gone is under contract." if no_cut else None,
                       f"{counted(len(o.log.get('resigned', [])), 'player')} whose contracts ran out "
                       "were re-signed." if o.contracts_on else None))
    return out


def contract_cut_news(o, cuts, rng):
    """Players under contract who said no to a release, or agreed to one."""
    out = []
    refused = o.log.get('refused_release', [])
    if refused:
        r = max(refused, key=lambda r: r['through'] * 1000 - r['rating'])
        out.append(article('story', f"{title(r)} isn't going anywhere",
                           f"{r['team']} asked {title(r)} to accept a release, but with a deal through "
                           f"{r['through']} the answer was no.",
                           pick(rng, 'The GM will have to make it work.', 'A contract is a contract.')))
    mutual = [c for c in cuts if c['reason'] == 'released by mutual agreement']
    if mutual:
        m = max(mutual, key=lambda c: c['rating'])
        left = (m['contract']['through'] - o.year + 1) if m.get('contract') else None
        out.append(article('story', f"{title(m)} and {m['team']} part ways",
                           f"A mutual release ends the deal"
                           + (f" with {counted(left, 'season')} still to run." if left else '.'),
                           f"{counted(len(mutual), 'player')} under contract agreed to a release this offseason."
                           if len(mutual) > 1 else None))
    return out


def decisions_news(o, tier, rng):
    data = o.decisions(tier)
    left = data['left']
    out = []
    if left:
        star = left[0]
        out.append(article('lead', f"{star['name']} walks away",
                           f"Cut by {star['team']}, the {seasons(star['seasons'])} veteran "
                           f"(rated {star['rating']:.0f}) is leaving the league instead of looking for a new team."))
    out.append(article('roundup', f"{counted(len(left), 'cut player')} leave; {data['looking']} look for work",
                       'The rest go into the signing rounds, where any team, even in the same tier, '
                       'can make an offer.'))
    return out


def signings_news(o, tier, rng):
    rows = [s for s in o.log['signings'] if o.tier[s['team']] == tier]
    if not rows:
        return [article('lead', f'A quiet market in {tier}', 'No openings to fill.')]
    out = []
    best = max(rows, key=lambda s: s['rating'])
    out.append(article('lead', f"{best['team']} land {title(best)}",
                       f"The biggest signing in {tier}: a player rated {best['rating']:.0f}, "
                       f"{o.origin(best)}." + (f" Last season they {o.line_phrase(best['pid'])}." if o.line_phrase(best['pid']) else '')))
    calls = [s for s in rows if s['kind'] == 'call-up' and s is not best]
    if calls:
        c = max(calls, key=lambda s: s['rating'])
        out.append(article('story', f"{c['from']} lose {title(c)} to {c['team']}",
                           f"Players never turn down a step up: {number(len(calls) + (best['kind'] == 'call-up'))} "
                           f"{tier} signings came from lower-tier rosters."))
    rookies = [s for s in rows if s['kind'] == 'rookie']
    if rookies:
        r = max(rookies, key=lambda s: o.report.get(s['pid'], {}).get('consensus', {}).get('upside', 0))
        rep = o.report.get(r['pid'], {}).get('consensus')
        out.append(article('story', f"{r['team']} take a chance on {title(r)}",
                           f"The rookie goes straight into {tier}"
                           + (f" with scouting grades of {rep['current']} now, {rep['upside']} upside." if rep else '.'),
                           f"{counted(len(rookies), 'rookie').capitalize()} signed in {tier} in all." if len(rookies) > 1 else None))
    same = [s for s in rows if s['kind'] == 'cut this year' and o.tier.get(s['from']) == tier and s is not best]
    if same:
        s = max(same, key=lambda s: s['rating'])
        out.append(article('story', f"{title(s)} stays in {tier}",
                           f"Cut by {s['from']}, signed by {s['team']}.",
                           pick(rng, "One GM's spare part is another's answer.", 'A second chance, same level.')))
    if o.contracts_on:
        featured = ' '.join(x['headline'] for x in out)       # one story per player
        long_deals = [s for s in rows if (s.get('years') or 0) >= 3 and title(s) not in featured]
        if long_deals:
            d = max(long_deals, key=lambda s: (s['years'], s['rating']))
            out.append(article('story', f"{d['team']} commit {number(d['years'])} years to {title(d)}",
                               f"The {pick(rng, 'longest', 'biggest')} commitment of the {tier} market: "
                               f"{title(d)} is signed through {o.year + d['years'] - 1}."))
    kinds = Counter(KIND_LABELS[s['kind']] for s in rows)
    years = Counter(s['years'] for s in rows if s.get('years'))
    out.append(article('roundup', f"{len(rows)} signings in {tier}",
                       *[f"{k}: {n}" for k, n in kinds.most_common()],
                       ('Contract lengths: ' + ', '.join(f"{n} of {k} year{'s' if k > 1 else ''}"
                                                          for k, n in sorted(years.items())))
                       if years else None))
    return out


def camp_news(o, tier, rng):
    data = o.camp(tier)
    rows = data['rows']
    out = []
    if rows:
        up = data['risers'][0]
        out.append(article('lead', f"{up['name']} {'breaks out' if up['shock'] == 'breakout' else 'takes a leap'}",
                           f"The {up['team']} player gained {up['change']:+.0f} over the offseason, "
                           f"from {up['before']:.0f} to {up['after']:.0f}."))
        down = data['fallers'][0]
        if down['change'] < -15:
            out.append(article('story', f"Worrying camp for {down['name']}",
                               f"{down['team']} watched a {down['change']:.0f} drop, "
                               f"to {down['after']:.0f}."
                               + (' Scouts call it a sudden collapse.' if down['shock'] == 'collapse' else '')))
    young = [s for s in data['curve'] if s[0] == 2]
    old = [s for s in data['curve'] if s[0] >= 13]
    if young and old:
        out.append(article('story', 'Youth rises, veterans fade',
                           f"Players entering their second season gained {young[0][1]:+.0f} on average; "
                           f"those in their thirteenth or later moved {sum(s[1] * s[2] for s in old) / sum(s[2] for s in old):+.0f}.",
                           'Speed goes first for the older players.'))
    out.append(article('roundup', 'League levels after camp',
                       *[f"{t['tier']}: {t['mean']} average (last season started at {t['old_mean']})"
                         for t in data['tiers']]))
    return out


def rosters_news(o, tier, rng):
    data = o.rosters(tier)
    teams = [t for _, ts in data['divisions'] for t in ts]
    out = []
    best = max(teams, key=lambda t: t['score'])
    out.append(article('lead', f"{best['team']} open {o.year} as {tier}'s strongest team",
                       f"An average rating of {best['score']:.0f} ({best['old_score']:.0f} a year ago"
                       + (f", in {best['old_tier']}" if best['old_tier'] != tier else '') + ').'))
    gain = max(teams, key=lambda t: t['score'] - t['old_score'])
    if gain is not best:
        out.append(article('story', f"{gain['team']} rebuilt",
                           f"{gain['team']} added {counted(gain['new'], 'new player')} and lifted their average "
                           f"from {gain['old_score']:.0f} to {gain['score']:.0f}."))
    most = max(teams, key=lambda t: t['new'])
    if most['new'] >= 4 and most not in (best, gain):
        out.append(article('story', f"New look at {most['team']}",
                           f"{number(most['new']).capitalize()} of eight players are new this season."))
    out.append(article('roundup', f"{counted(len(data['unsigned']), 'player')} still unsigned",
                       'They can try again next offseason.'))
    return out


# ---------------------------------------------------------------- helpers

def title(r):
    return (r.get('name') or '').title()


def o_reason(c):
    from offseason_view import gm_reason
    return gm_reason(c['reason']).lower()
