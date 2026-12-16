"""Cut players' decisions and the signing rounds (docs/offseason_design.md,
sections 5.2, 5.3 and 8).

Signing rounds: every team with an opening offers it to its top target among
the available players (by its own GM's values). Each player holds the best
offer: the higher tier, then the better-known team (Notoriety), then a random
pick, trading up if a better one arrives. Teams turned down or bumped try their
next target in the next round. A team never re-signs a player it cut this
offseason. Players still available at the end stay unsigned.

Call-ups: a team may also offer a spot to a player on a team in a lower tier.
The player always accepts (players prefer higher tiers), and their old team
gets an opening, so talent moves up the tiers and openings cascade down to the
rookies and the unsigned pool. A team can only call up players who played in a
lower tier than its own last season: a team just relegated keeps its players
for a season instead of losing them to the tier it left, apart from a few
(protected_cap, 2 in the league) that the tiers above may still call up
between them. No team loses more than call_up_cap players (3 in the league)
to call-ups in one offseason. A contract doesn't block a call-up: a move up is
one the player agrees to (contracts.py).
"""
from dataclasses import dataclass

import numpy as np


@dataclass
class MarketParams:
    # Chance a cut player leaves the league instead of looking for a team,
    # by career season: (last season, chance)
    leave_after_cut: tuple = ((7, 0.05), (11, 0.20))
    leave_after_cut_late: float = 0.50


def leaves_after_cut(season, rng, params=MarketParams()):
    for last, chance in params.leave_after_cut:
        if season <= last:
            break
    else:
        chance = params.leave_after_cut_late
    return rng.random() < chance


def signing_rounds(teams, openings, values, available, cut_by, rng, roster_of=None, last_tier=None,
                   protected_cap=0, call_up_cap=0):
    """Fill openings.
    teams: [{'name', 'tier_idx', 'notoriety'}] in GM order (rows of values)
    openings: [int] per team
    values: (teams x players) array, each GM's value for each player
    available: indices (columns of values) of free players: rookies, the
        unsigned pool and cut players
    cut_by: {player index: set of team indices that cut them}
    roster_of: {player index: team index} for players on rosters. A team may
        also call up a player from a team in a LOWER tier; the player always
        accepts, since it moves them up, and their old team gets an opening.
        None turns call-ups off.
    last_tier: {player index: tier index the player played in last season}.
        If given, a team may call up only players who played in a lower tier
        than its own last season, so a team just relegated keeps its players
        for a season: the tier it left can't call them up...
    protected_cap: ...except for up to this many from each such team, by any
        higher tier, in total. Offers to a team's protected players are turned
        away once this many of them are holding offers (held offers are never given up, only traded).

    Offers are held: each round, every team with an open spot offers it to its
    best remaining target. A player holds the best offer they have (higher
    tier, then better-known team, then a coin flip fixed per player) and
    trades up if a better one arrives later; a team that is turned down or
    bumped moves on to its next target. Since every player prefers a higher
    tier, the tiers are settled top-down: Tier 1's signings (and the call-ups
    they make) are final before Tier 2 starts, so the openings a call-up
    leaves are filled in the same offseason.

    Returns (signings, rounds): signings is [(round, team index, player
    index, from team index or None)]; rounds counts across all tiers. Free
    players left over are simply not in it."""
    openings = list(openings)
    n_players = values.shape[1]
    tier_of_team = np.array([t['tier_idx'] for t in teams])
    notoriety = np.array([t['notoriety'] for t in teams])
    free = np.zeros(n_players, dtype=bool)
    free[list(available)] = True
    owner = np.full(n_players, -1)                      # team index, for rostered players
    for pi, ti in (roster_of or {}).items():
        owner[pi] = ti
    played = np.full(n_players, 99)                     # last season's tier index (99: no limit)
    for pi, t in (last_tier or {}).items():
        played[pi] = t
    tie = rng.random((len(teams), n_players))           # each player's coin flips between teams
    signings, rnd = [], 0
    taken_from = {}                                     # relegated team -> its players called up, all tiers
    lost = {}                                           # any team -> its players called up, all tiers

    for tier in sorted(set(tier_of_team)):
        tier_teams = [ti for ti in range(len(teams)) if tier_of_team[ti] == tier]
        owner_tier = np.where(owner >= 0, tier_of_team[np.clip(owner, 0, None)], -1)
        callup = (owner >= 0) & (owner_tier > tier)
        # Players on a relegated team (they played in a higher tier than their team is in now)
        protected = callup & (played < owner_tier) if protected_cap else np.zeros(n_players, bool)
        eligible = free | (callup & ((played > tier) | protected))
        targets, pointer = {}, {}
        for ti in tier_teams:
            cand = np.flatnonzero(eligible)
            cand = cand[[ti not in cut_by.get(pi, ()) for pi in cand]] if cut_by else cand
            targets[ti] = cand[np.argsort(-values[ti, cand], kind='stable')]
            pointer[ti] = 0
        held = {}                                       # player -> (team, round)
        holding = {ti: 0 for ti in tier_teams}
        while True:
            proposers = [ti for ti in tier_teams
                         if holding[ti] < openings[ti] and pointer[ti] < len(targets[ti])]
            if not proposers:
                break
            rnd += 1
            for ti in proposers:
                pi = int(targets[ti][pointer[ti]])
                pointer[ti] += 1
                current = held.get(pi)
                if current is None:
                    if call_up_cap and callup[pi] and lost.get(owner[pi], 0) >= call_up_cap:
                        continue                        # their team has lost its limit
                    if protected[pi]:
                        if taken_from.get(owner[pi], 0) >= protected_cap:
                            continue                    # their (relegated) team has lost its limit
                        taken_from[owner[pi]] = taken_from.get(owner[pi], 0) + 1
                    if callup[pi]:
                        lost[owner[pi]] = lost.get(owner[pi], 0) + 1
                    held[pi] = (ti, rnd)
                    holding[ti] += 1
                elif (notoriety[ti], tie[ti, pi]) > (notoriety[current[0]], tie[current[0], pi]):
                    holding[current[0]] -= 1            # bumped: that team tries again
                    held[pi] = (ti, rnd)
                    holding[ti] += 1
        for pi, (ti, r) in sorted(held.items(), key=lambda kv: kv[1][1]):
            from_team = int(owner[pi]) if owner[pi] >= 0 else None
            signings.append((r, ti, pi, from_team))
            openings[ti] -= 1
            free[pi] = False
            owner[pi] = ti
            if from_team is not None:
                openings[from_team] += 1
    return signings, rnd
