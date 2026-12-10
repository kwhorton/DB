"""Rookie classes (docs/offseason_design.md, section 7).

Each rookie comes from high school or college, with true entry ratings and
hidden traits (development.py) and a persistent "hype" (scouting.py): the
error every team shares about that player. Rookies who go unsigned stay in
the free-agent pool and can sign in a later year.
"""
import string
from dataclasses import dataclass

from development import ATTRS, DevParams, rookie_entry_rating, rookie_traits
from scouting import draw_hype


@dataclass
class RookieParams:
    college_bonus: float = 15.0      # college players arrive more polished
    attr_sd: float = 10.0            # each attribute around the entry overall
    buffer: int = 15                 # extra players beyond expected departures
    expected_cut_leavers: int = 20   # cut players expected to leave the league
    pool_low: int = 30               # keep the unsigned pool in this band
    pool_high: int = 120


def class_size(retirements, pool_size, params=RookieParams()):
    """Rookies to generate this offseason: the players expected to leave the
    league (retirements, cut players who leave) plus a buffer, adjusted to
    keep the unsigned pool between pool_low and pool_high."""
    size = retirements + params.expected_cut_leavers + params.buffer
    if pool_size > params.pool_high:
        size -= (pool_size - params.pool_high) // 2
    elif pool_size < params.pool_low:
        size += params.pool_low - pool_size
    return max(0, size)


def new_player_id(year, rng, taken):
    """Two letters, four digits and the 2-digit entry year, like the
    existing IDs (e.g. SR807523), not already in `taken` (updated)."""
    letters = string.ascii_uppercase
    while True:
        pid = (letters[rng.integers(26)] + letters[rng.integers(26)]
               + f'{rng.integers(10000):04d}{year % 100:02d}')
        if pid not in taken:
            taken.add(pid)
            return pid


def make_rookie(year, rng, taken, params=RookieParams(), dev=DevParams(), name=None):
    background = 'College' if rng.random() < dev.college_share else 'HS'
    entry = rookie_entry_rating(rng, dev) + (params.college_bonus if background == 'College' else 0)
    attrs = {a: round(max(dev.floor, entry + rng.normal(0, params.attr_sd)), 1) for a in ATTRS}
    traits = rookie_traits(attrs, rng, dev, background)
    return {'pid': new_player_id(year, rng, taken), 'name': name, 'entry': year,
            'background': background, 'attrs': attrs, 'traits': traits,
            'hype': draw_hype(rng), 'tier': None, 'unsigned_years': 0}


def make_class(year, size, rng, taken, params=RookieParams(), dev=DevParams(),
               name_gen=None, names=None):
    """A rookie class of `size` players. `taken` is the set of player IDs in
    use (added to). name_gen: an add_new_players_to_db.NameGenerator, or None
    to leave names out (the harness doesn't need them); `names` is the set of
    names already in use (added to)."""
    names = set() if names is None else names
    rookies = []
    for _ in range(size):
        name = name_gen.generate_unique(names) if name_gen else None
        if name:
            names.add(name)
        rookies.append(make_rookie(year, rng, taken, params, dev, name))
    return rookies
