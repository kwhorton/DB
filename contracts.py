"""Contracts (docs/offseason_design.md, section 11.1).

A contract ties a player to a team for 1-4 seasons. While it runs:
  - the GM can't cut the player. It can ask for a release; the player
    agrees only sometimes (mutual_release_p), and the GM moves on to its
    next choice if they say no
  - another team can still call the player up from a lower tier: a move up
    is a move the player agrees to, so it isn't blocked. The player signs a
    new contract with the new team
  - retiring ends it
When it runs out, the player is out of contract: the GM either cuts them or
re-signs them to a new contract.

Length is a compromise between the two sides:
  GM      wants longer deals for players it expects to improve, and more so
          the longer its horizon; shorter ones for players it expects to
          decline
  player  young players want short deals and bet on themselves; veterans
          want security
The deal is the average of the two, rounded to the nearest year.

A contract is a dict: {'team', 'signed' (first season), 'through' (last
season), 'years'}. None means no contract (unsigned, or the one-year deals
everyone was on before contracts existed).
"""
from dataclasses import dataclass

import numpy as np


@dataclass
class ContractParams:
    min_years: int = 1
    max_years: int = 4
    # What the player wants, by the career season about to be played:
    # (last season, mean years wanted); later seasons use player_late
    player_wants: tuple = ((3, 1.3), (9, 2.3))
    player_late: float = 3.0
    player_sd: float = 1.0
    # What the GM wants: gm_base + gm_horizon x horizon (0-1) + how much more
    # than a typical player (gm_trend_typical) it expects this one to change
    # over the next two seasons, / gm_trend_scale (capped at gm_trend_cap)
    gm_base: float = 1.0
    gm_horizon: float = 1.5
    gm_trend_typical: float = 15.0
    gm_trend_scale: float = 20.0
    gm_trend_cap: float = 1.5
    # Chance a player under contract agrees to be released when asked
    mutual_release_p: float = 0.25


def under_contract(p, year):
    """True if the player's contract covers season `year`."""
    c = p.get('contract')
    return bool(c) and c['through'] >= year


def player_wants(season, rng, params=ContractParams()):
    for last, mean in params.player_wants:
        if season <= last:
            break
    else:
        mean = params.player_late
    return mean + rng.normal(0, params.player_sd)


def gm_wants(horizon, next_value, proj3_value, params=ContractParams()):
    trend = np.clip((proj3_value - next_value - params.gm_trend_typical) / params.gm_trend_scale,
                    -params.gm_trend_cap, params.gm_trend_cap)
    return params.gm_base + params.gm_horizon * horizon + trend


def negotiate(horizon, next_value, proj3_value, season, rng, params=ContractParams()):
    """The years agreed: the average of what each side wants, rounded to
    the nearest year (halves up), within min_years..max_years."""
    gm = gm_wants(horizon, next_value, proj3_value, params)
    player = player_wants(season, rng, params)
    years = int(np.floor((gm + player) / 2 + 0.5))
    return int(np.clip(years, params.min_years, params.max_years)), round(float(gm), 1), round(float(player), 1)


def new_contract(team, year, years):
    return {'team': team, 'signed': year, 'through': year + years - 1, 'years': years}
