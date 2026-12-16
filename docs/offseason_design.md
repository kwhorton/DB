# Offseason Design: Player Development and Roster Moves

Status: **steps 1–3 built**: development (`development.py`); rookies,
scouting and retirement (`rookies.py`, `scouting.py`, `retirement.py`,
`season_stats.py`); GMs, cuts and signing rounds (`gm.py`, `market.py`), all
tested together with `offseason_harness.py`. Steps 4–6 are still designs. This is the reference for moving from one
season to the next, starting with 2033 → 2034.

Every number marked *(start)* is a starting value to be tuned in the test
harness (section 9) before the real offseason is run.

---

## 1. Decisions so far

| Topic | Decision |
|---|---|
| Development model | Age curve + hidden per-player traits + attribute-specific aging + small random breakouts/collapses |
| Randomness | About ±14 (one standard deviation) in overall yearly change, as in the 2032→2033 offseason |
| In-season growth | Keep the current weekly updates (`get_improvements`) for every player, whatever their age (about +6 a season) |
| Hidden traits | Never shown to GMs or in the app |
| Tier bonus | Players on stronger teams develop slightly faster |
| League drift | A report each offseason; no automatic correction at first |
| Who evaluates players | One GM per team, with a philosophy, who cannot see ratings, only stats, impact scores and scouting reports |
| Roster size | 8 per team, always |
| Cuts | Every GM cuts at least 1 and at most 3 players each offseason; retirements don't count |
| Cut players | Can sign anywhere, including another team in the same tier, if invited; or leave the league |
| Unsigned players | Stay in the free-agent pool and can sign in a later offseason |
| Signing order | All teams offer at the same time; the player's preference settles competing offers. Offers are held: a player keeps the best one and trades up if a better one arrives (section 8) |
| Call-ups | A team may sign a player from a team in a lower tier; the player always accepts. Without this the tiers stop being tiers within a few seasons (section 8) |
| Contested signings | Within a tier, the better-known team (Notoriety) wins a player both want |
| Spread within tiers | Wider than 2033 is accepted: rosters change a few players a year, so each tier keeps some players who belong a level up or down |
| GM names | Generated from `Names.xlsx`, like player names |
| Retirement | The player decides, based on age and declining performance |
| Rookies | Come from high school or college and can start in any tier; GMs see scouting reports, not ratings |
| Reveal | The offseason is revealed step by step in the app |
| Deferred | Firing GMs, trades, contracts (section 11) |

---

## 2. Background: what the 2033 data shows

These measurements drove the design. They come from `player_db.pkl` (2032 end
of season), `roster2033.csv` (2033 start) and `season_all_tiers.pkl` (2033
season).

**The 2032→2033 offseason change by career season**

| Season entering | 2nd | 3rd | 4th | 5th–6th | 7th–12th | 13th–15th | 16th+ |
|---|---|---|---|---|---|---|---|
| Average change | +21.5 | +14.5 | +10.8 | about +5 | about 0 | −5 to −10 | about −20 |

- The spread is about ±14 around those averages.
- A player's four ratings mostly moved together (about 6 points apart on average).
- Among players of the same age, higher-rated players gained slightly less.

**The 2033 in-season change** was about +6 for every age group and every tier.

**Last year's numbers can't sustain the league.** A forward projection using
last year's curve takes an average rookie (134) to only about 253 after 10
seasons (306 for the top 10%), and the best 2033 rookie (200) to about 319.
Tier 1 averages 364 today. Today's age pattern seems to come from how the
league was first populated, not from growth: cohort sizes rise with age. So
young players need much more room to grow, and that is what the hidden
ceiling provides (section 3).

**What stats reveal about true rating**

| | Tier 1 | Tier 2 | Tier 3 | Tier 4 |
|---|---|---|---|---|
| Full season impact per game vs. true rating (correlation) | 0.68 | 0.72 | 0.64 | 0.61 |
| One half of the season vs. the other (correlation) | 0.38 | 0.34 | 0.23 | 0.37 |

A full season is informative but noisy. Half a season tells very little. Impact
is measured against the tier's average, so it does not compare directly across
tiers.

**Today's tiers**

| Tier | Mean | Std | Min | Max |
|---|---|---|---|---|
| Tier 1 | 366 | 33 | 291 | 452 |
| Tier 2 | 272 | 34 | 195 | 356 |
| Tier 3 | 189 | 25 | 133 | 256 |
| Tier 4 | 123 | 22 | 87 | 183 |

These are the targets the league should stay near over the long run.

---

## 3. Player development

### 3.1 Career season

`season = year − (2000 + last two digits of the ID)`. In 2034 a `…33` player is
in their 2nd season.

### 3.2 Hidden traits (set once, when the player enters the league)

| Trait | Meaning | Draw *(start)* |
|---|---|---|
| `ceiling[attr]` | The rating each attribute is growing toward | Overall ceiling is skewed toward high values and correlated with entry rating (≈0.5); each attribute is offset from the overall by N(0, 15) |
| `peak_shift` | Early bloomer (−) or late bloomer (+), in seasons | N(0, 1.2), clipped to ±3 |
| `background` | High school or college (this one is visible) | About 60% HS, 40% college |

Overall ceiling for a whole rookie class *(tuned in step 3)*: 30% ≤ 85,
37% ≤ 130, 47.5% ≤ 245, 65% ≤ 350, 82.5% ≤ 405, 93% ≤ 420, 98.6% ≤ 435,
highest 450. The bottom third are players GMs' scouting mostly screens out:
they go unsigned. Signed rookies' ceilings average about 270, unsigned
rookies' about 105. A ceiling can sit up to 30 below a rookie's entry rating; those
players never grow much. Players settle
about 15–20 above their ceiling, because in-season gains keep pushing them up
(see "growth" below).

**Assigning traits to existing players.** Players already in the league get
traits once, when this is first run. A player still in their growth years gets
a ceiling drawn from the rookie ceiling distribution above their current
rating. A player whose growth years are over gets their current ratings as
their ceiling. `peak_shift` is drawn at random. This is stored,
so it never changes.

### 3.3 Offseason change for one attribute

Let `e = season − peak_shift` (effective career season) and `r` the current
rating.

```
change = growth + decline + tier_bonus + shared_noise + attr_noise + shock
growth       = rate(e) × (ceiling[attr] − r)        below the ceiling
             = 0.3 × (ceiling[attr] − r)            above it (negative)
decline      = −aging[attr](e)
tier_bonus   = by the tier of the team the player will play for next season
shared_noise = one draw per player, used by all four attributes
attr_noise   = one draw per attribute
shock        = a rare breakout or collapse, shared by all four attributes
```

The ceiling is a level a player settles around, not a hard cap. Above it, a
player loses 30% of the excess each offseason. Without that, the +6 in-season
gains would keep adding up for veterans and Tier 1 would run away (the first
harness run reached 583).

**Growth rate `rate(e)`** *(tuned)*: 0.14, 0.16 for e = 0, 1 (late bloomers
start slowly), then 0.18, 0.18, 0.17, 0.15, 0.13, 0.11, 0.09, 0.07, 0.05, 0.03
for e = 2 … 11, and 0 from e = 12. Lower rates spread over more seasons keep
the first jumps near last year's (about +25 rather than +40) while players
keep growing into their 9th season or so.

**Attribute aging** *(start)*. This is the drop per offseason once a player is
past onset. It grows by about 1.5 points each later season.

| Attribute | Onset (effective season) | First-year drop |
|---|---|---|
| Speed | 10 | −3 |
| Throw | 12 | −2 |
| Aim | 13 | −2 |
| Hands | 13 | −2 |

Fast players fade first. Aim and Hands, the veteran skills, last longest.

**Tier bonus** *(start)*: Tier 1 +3, Tier 2 +2, Tier 3 +1, Tier 4 0. It uses
the tier the player will play in next season, because they train with that
team. That means a call-up helps a player develop.

**Noise** *(tuned)*: shared N(0, 9), each attribute N(0, 3).

**Shocks** *(tuned)*: 2.5% chance of a breakout (+25 to +40), 2.5% chance of a
collapse (−20 to −35).

The yearly change has a spread of about ±11–13 for veterans. For young players
it's about ±16–18, because different ceilings show up as different growth.
That extra spread among young players is what separates future Tier 1 players
from their classmates.

**Floor**: no attribute below 75.

Development runs after signings (section 4). GMs always decide on last
season's stats, so a new signing can turn out to have peaked, or a cut player
can take off.

### 3.4 Harness results through step 2 (superseded by section 9)

Run with `python offseason_harness.py run --seeds 6`. Each simulated offseason
runs retirement from stat lines (section 5.1), a rookie class with scouting
reports (section 7), signings and development; each season adds +6 in-season
growth and emulated stat lines (section 9). Until GMs exist (step 3):
- openings go to the rookies and unsigned players with the best consensus
  scouting report,
- tiers are filled by true rating (the best 256 in Tier 1, and so on),
- nobody is cut, so the unsigned pool holds only rookies nobody signed.

After 20 seasons, averaged over 6 seeds:

| | Tier 1 | Tier 2 | Tier 3 | Tier 4 |
|---|---|---|---|---|
| Mean (2033) | 366 (366) | 270 (272) | 186 (189) | 120 (123) |
| Spread (2033) | 34 (33) | 25 (34) | 23 (25) | 18 (22) |

| Whole league percentile | 10% | 25% | 50% | 75% | 90% | 98% |
|---|---|---|---|---|---|---|
| After 20 seasons | 116 | 150 | 227 | 314 | 372 | 418 |
| 2033 | 116 | 153 | 223 | 320 | 375 | 414 |

- Year by year, tiers wander up to about 20 from their targets and come back.
  The biggest dip is around 2039–2043, as today's older Tier 1 players retire
  in a wave.
- About 82 retirements a year; median career 14 seasons.
- Rookie classes: about 118 a year. Signed rookies enter at 135 on average
  (2033's real rookies: 134).
- Scouting works but isn't perfect: signed rookies' average ceiling is 289,
  unsigned rookies' 123. About 7 a year sign later from the unsigned pool
  (late bloomers and players scouting missed); about 32 a year give up.
- The unsigned pool holds 65–103 players.
- Tiers 2 and 3 come out narrower than today because perfect sorting makes
  each tier a clean band. Real tiers overlap, which should return once GMs
  build rosters.

**Why step 2 changed the ceilings.** Once teams chose rookies by scouting
reports, they screened out the weakest third of every class. The league
drifted up by about 50 at the bottom until the class was redrawn: lower entry
ratings and a low-ceiling bottom third, so the rookies who sign match step 1's.
Cuts arrive in step 3 and screen players again, so the values will be checked
once more then.

`python offseason_harness.py check` compares one offseason with the real
2032 → 2033 one. Values can be tried without editing code, for example
`--set shared_noise=10`.

### 3.5 League drift report

After development, compare each tier's mean and standard deviation with the
targets in section 2. Show any tier more than 10 points off. This is a report
only, with no automatic correction.

---

## 4. The offseason sequence

| Step | What happens | Shown in the app |
|---|---|---|
| 1. Promotion and relegation | Existing `promotion.py` rules. Teams move with their rosters | Yes |
| 2. Retirements | Players decide (section 5.1), including unsigned free agents who give up (section 5.4) | Yes |
| 3. Rookie class | New players generated; each team gets its own scouting reports (section 7) | Yes, with an average of all teams' grades |
| 4. GM cuts | Each GM reviews the roster and makes cuts (section 6) | Yes, with reasons |
| 5. Cut players decide | Look for a team or leave the league (section 5.2) | Yes |
| 6. Signing rounds | Teams fill openings round by round from cut players, rookies and players left unsigned in earlier years (section 8) | Yes, round by round |
| 7. Training camp (development) | Section 3 runs for every player, signed or not | Rating changes only; traits stay hidden |
| 8. Write the new season | Divisions rebalanced to 8 teams each (section 10.2); `roster2034.csv`, `allteams2034.csv`, `player_db.pkl`, `gms.json`, `offseason/offseason_2034.json` | Final rosters |

The rookie class (step 3) comes before cuts, because GMs need to know who is
available before cutting anyone. They don't know who other teams will cut.

---

## 5. The player side

### 5.1 Retirement

Each player retires with probability `base(season) × modifiers`.

| Season | ≤8 | 9–11 | 12 | 13 | 14 | 15 | 16+ |
|---|---|---|---|---|---|---|---|
| Base chance *(start)* | 1% | 3% | 8% | 15% | 25% | 40% | 60% |

Modifiers *(start)*:
- ×1.5 if impact per game fell clearly from the previous season: by more than
  0.03 above-average points a game, in the same tier,
- ×1.5 if in the bottom quarter of their tier by impact per game, or if they
  played fewer than 40 games,
- ×1.3 if the team was relegated.

Players can't see their own rating either. They react to their own stats
(section 9's stat lines). Each retirement records its reasons for the
transactions log, for example "season 15, impact fell, bottom quarter of tier".

`python retirement.py` shows the outlook after the real 2033 season: about 59
expected retirements (34 from Tier 1, where most long-serving players are),
and the 25 most likely, with their chances and reasons. It's a preview of
chances, not a draw, and writes nothing.

### 5.2 After being cut

The player either leaves immediately or enters the free-agent pool.

| Season | ≤7 | 8–11 | 12+ |
|---|---|---|---|
| Chance of leaving immediately *(start)* | 5% | 20% | 50% |

A free agent with no offer by the end of the signing period stays in the pool as **unsigned** (section 5.4).

### 5.3 Choosing between offers

A player prefers, in order:
1. the higher tier,
2. the better-known team (the `Notoriety` column in `allteams`),
3. a random pick.

A cut player can sign with any team that invites them, including one in the
tier they were cut from.

### 5.4 Unsigned players

Unsigned players, both cut veterans and rookies nobody signed, stay in the
free-agent pool and can sign in any later offseason.

- **Giving up.** Each offseason, in step 2, an unsigned player may leave the
  league for good: the normal retirement chance for their age (5.1), plus 25%
  after one unsigned year and 50% after two or more *(start)*.
- **Development.** They still go through training camp (section 3). Instead of
  a tier bonus they get −2 *(start)*, for a year without a team.
- **What GMs see.** No new stats, so GMs rely on older seasons (which count for
  less as they age) and on scouting reports. Each team re-scouts unsigned
  rookies every year.
- Their career-season count keeps running from their entry year.

---

## 6. General managers

### 6.1 What a GM can see

| Visible | Hidden |
|---|---|
| Name, start year, background (HS/college) | All ratings (Aim, Speed, Throw, Hands, overall) |
| Team and tier history | Ceilings, peak timing and every other hidden trait |
| Season stat lines (GP, throws, hits, caught, blocks, catches, …) | Other teams' scouting reports |
| Impact: offense, defense, overall, points above the tier average | Development results until next season's stats arrive |
| Awards | |
| Their own scouting reports | |

All stats are public, so a GM can evaluate any player in the league.

### 6.2 Philosophy traits (hidden, set when the GM is created)

| Trait | Scale (0–1) |
|---|---|
| `horizon` | Win now (0) ↔ build for later (1): how much they weight projected future value, and so age |
| `trust_stats` | Trusts scouting (0) ↔ trusts stats (1) |
| `offense_weight` | How offense and defense impact are weighted (0.3–0.7; 0.5 is neutral) |
| `patience` | How many games before they trust a player's numbers (the shrinkage strength) |
| `loyalty` | Raises the bar for cutting long-tenured players |
| `risk` | Prefers a reliable known player (0) ↔ a player with high, uncertain upside (1) |
| `skill` | How close their beliefs are to the league's rule of thumb (tier levels, aging, how much to trust a sample), and how little they misjudge individual players |
| `scouting` | How noisy their scouting reports are |

Each GM also has a name (generated from `Names.xlsx` with the same generator
as player names), the year hired, and a record (left empty now, for GM
report cards and firing later).

### 6.3 How a GM values a player

Values are in rating-equivalent points, so stats from any tier and scouting
reports compare directly. They are the GM's estimate, often wrong. `gm.py`
values every player for every GM at once.

1. **Rate per season.** Impact per game above the tier average, offense
   divided by 0.0016 and defense by 0.0010 (the league's rule of thumb for
   converting impact to rating points), blended by `offense_weight`.
2. **Tier conversion.** Add the GM's belief about that tier's level. The
   league's rule of thumb is 2033's tier averages (366 / 272 / 189 / 123):
   those are the levels the league is tuned to hold, so the rule stays right
   as long as the league does. Each GM's belief is off by up to N(0, 25) per
   tier, less with skill.
3. **Shrinkage.** Combine the last 3 seasons (weights 1, 0.6, 0.35 times games)
   and pull toward the average of the player's most recent tier:
   `estimate = prior + Σ w·(level − prior) / (Σ w + k)`. The rule of thumb is
   `k` = 150 games; `patience` scales it from 75 to 300, and low skill adds
   random error.
4. **Aging belief.** Expected change to next season from the league's rule of
   thumb, measured from the harness (+27 entering season 2, +22, +18, +15,
   +12, +11, +10, +8, +7, +5, +3, +1, 0, then −2 to −3), scaled by up to
   ±30% for low-skill GMs.
5. **Players with no stats** (rookies, unsigned players who never played): the
   GM's own scouting report. Current grade → rating (137 + 2.9 per grade
   point); upside grade → ceiling. A GM who trusts stats shrinks reports up
   to 40% toward average.
6. **Value** = next season's expected level, blended toward the level in three
   seasons by `horizon`, plus or minus up to 0.25 × the GM's uncertainty by
   `risk`.
7. **Misjudgment.** Each GM also misjudges each player by N(0, 25) at skill 0,
   none at skill 1, drawn fresh each offseason.

### 6.4 Cutting players

Every GM cuts **at least 1 and at most 3** players each offseason.
Retirements don't count toward either limit.

- Rank the roster by value, adjusted for loyalty: +2 × `loyalty` per season
  with the team, up to 6 seasons.
- **Required cut:** the lowest-ranked player.
- **Further cuts (up to 2 more):** compare each of the next-weakest players
  with the player this GM expects to land. That's the GM's own ranking of who
  it knows is available (the rookie class, unsigned players, and players on
  lower-tier teams it could call up), taking the one at position
  8 + 40 × tier index + 10 × openings so far. Cut when that player is
  worth more than 8 more.
- GMs don't know who other teams will cut.
- Every cut records a reason, for example "lowest value on the roster" or
  "expects a better signing (by 14)".
- In the harness, about 161 players are cut a year: 107 teams cut 1, 8 cut 2,
  12 cut 3.

---

## 7. Rookies and scouting

**Class size** = retirements + expected cut players who leave (20) + 15
*(start)*, reduced when the unsigned pool is above 120 and raised when it is
below 30. Openings are higher than that, at least 128 a year because of the
required cuts, but most of them go to cut players signing elsewhere. Unsigned
players carry over, so the harness checks that the pool neither runs dry nor
balloons.

**True entry rating** *(tuned in step 3)*, an overall rating, with each
attribute N(0, 10) around it:
- about 88% from N(111, 20),
- about 10% from N(162, 20),
- about 2% from N(207, 20).

The class starts lower than the rookies who make rosters, because teams sign
the ones they rate best. Each rookie gets an ID like the existing ones (two
letters, four digits, the two-digit entry year) and, in the real offseason, a
name from `Names.xlsx`.

**Background.** College players come in more polished (+15 entry rating
*(start)*) with less growth ahead (−1 to `peak_shift`). High school players
come in rawer and later-blooming.

**Scouting reports (one per team per rookie):**
- Grades on the 20–80 scale, in steps of 5:
  - **current:** 50 = a typical rookie who makes a roster (137), each 10
    points = 29 rating points,
  - **upside:** 50 = the median ceiling, each 10 points = one standard
    deviation of ceiling percentile,
  - a current grade for each attribute.
- A short line of text built from the grades, for example "Quick feet, stone
  hands, star upside" or "Soft arm, limited ceiling, raw".
- Error = shared "hype" (every team misreads the same player the same way) +
  that team's own error, smaller for a team that scouts well (skill 0–1).
  In rating points *(tuned)*:

  | | Hype | Team, best scout | Team, worst scout |
  |---|---|---|---|
  | Current | 15 | 10 | 25 |
  | Upside | 75 | 50 | 110 |
  | Each attribute | 12 | 12 | 28 |

- Hype fades by 40% a year, so re-scouting an unsigned rookie a year later
  is more accurate.
- Accuracy (correlation with the truth): one average team's report 0.73 for
  current ability and 0.69 for upside; the consensus of all teams 0.88 and
  0.83. Upside is deliberately the least certain grade, which leaves room for
  busts and late bloomers.
- The app shows the consensus (the average of all teams' reports). Each GM's
  report stays private.

`python scouting.py` prints a sample class: each rookie's consensus report
next to their true rating and ceiling.

**Starting tier.** Whichever team signs them. A rookie with excellent reports
can sign straight to Tier 1, and one nobody rates waits for a Tier 4 offer.
Rookies who go unsigned stay in the pool (section 5.4) and can be signed in a
later year.

---

## 8. Signing rounds

1. Each round, every team with an opening offers it to its best remaining
   target, by its own GM's values. A team never re-signs a player it cut.
2. **Offers are held.** A player keeps the best offer they have (section 5.3:
   higher tier, then better-known team, then a coin flip) and trades up if a
   better one arrives in a later round. A team that is turned down or bumped
   offers to its next target in the next round.
3. **Call-ups.** Besides free agents, a team can offer a spot to a player on a
   team in a lower tier. The player always accepts, since it moves them up, and
   their old team gets an opening.
4. **Tiers are settled top-down.** Since every player prefers a higher tier,
   Tier 1's signings are final before Tier 2 starts, and so on, so the
   openings left by call-ups are filled in the same offseason. Talent moves up
   one level at a time, and openings cascade down to the rookies and the
   unsigned pool.
5. Anyone still available at the end stays in the pool as unsigned.
6. If any roster is still short, generate low-rated walk-on rookies to fill it.
   The harness never needed one in 120 simulated offseasons.

Rounds are the steps of the reveal in the app.

**Why offers are held.** In the first version, offers were all-or-nothing:
each player took the best offer of the round and every other team lost that
round. Skilled GMs, who tend to agree, all chased the same players, while
unskilled GMs, each with different opinions, quietly signed the others. Skill
made signings *worse* (correlation −0.5). With held offers, a team's standing
(tier, then notoriety) decides who gets a contested player, not how quickly
it moved, and skill helps as it should.

**Why call-ups.** Without them, players only change teams when cut, and the
players cut are the weakest. Tier 1 had to fill about 57 openings a year from
other teams' cast-offs and rookies, while the best Tier 2 players stayed put.
Within 3 simulated seasons Tier 4 averaged 191 and Tier 1 316, with spreads of
56–90 (`offseason_harness.py run --no-call-ups`). With call-ups, the tiers
stay sorted: about 1% of Tier 2 players are better than the Tier 1 median.
A contract (section 11.1) does not block a call-up: a move up is one the player agrees to.

**Relegated teams keep most of their players for a season.** A team can call
up any player who played in a lower tier than its own *last season*. Players
on a team that was just relegated are the exception: the higher tiers can
call up at most two of them in total, from each relegated team
(`RELEGATED_CALL_UPS = 2` in `offseason.py`). The limit covers every higher
tier together, so a team relegated from Tier 2 can't lose two players to
Tier 2 and more to Tier 1.

Under the first version, any player on a lower-tier team could be called up,
and that gutted relegated teams. Their players were suddenly on a lower-tier
team, so the tier they had just left took the best of them. In the first 2034
run, the 12 relegated teams lost 65 of the 179 call-ups and started near the
bottom of their new tier: Grand Rapids went from 357 to 217, last in Tier 2.
The second run protected relegated teams completely from the tier they left,
and they all started in the top 4. The limit of two sits between these: a
relegated team loses a couple of its best players, as a real one would, but
usually still starts near the top. Its own GM can still cut its players. A
year later they're fair game, unless the team has bounced straight back.

The harness measures where relegated teams start in their new tier, over 20
seasons and 4 seeds (`--any-call-ups` restores the old rule,
`--relegated-call-ups N` sets the limit, and 0 protects relegated teams from the tier they left):

| | Any call-ups (old) | Fully protected | Two in total (now) |
|---|---|---|---|
| Relegated teams' median rank in new tier | 21st | 3rd | 4th |
| ... in the top 8 / bottom 8 | 19% / 38% | 90% / 1% | 75% / 3% |
| Promoted teams' median rank | 29th | 25th | 27th |
| Call-ups a year | 173 | 142 | 154 |
| Tier means | 365 / 268 / 176 / 123 | 366 / 268 / 178 / 124 | 364 / 262 / 174 / 125 |
| Tier spreads | 42 / 43 / 45 / 29 | 44 / 52 / 51 / 32 | 45 / 49 / 47 / 32 |

The spreads widen because a relegated team's stars spend a season in the
lower tier. With contracts on, the results are much the same (the limit of two
gives a median of 4th, 72% in the top 8 and 3% in the bottom 8).

**No team loses more than three players to call-ups.** Protecting relegated
teams moved the problem: a strong team that just missed promotion became the
obvious place for the tier above to shop. In the 2034 run before this limit,
one Tier 3 team lost seven of its eight players to Tier 2 and fell from 3rd to
29th. Now any team loses at most three players to call-ups in one offseason,
counting every higher tier together (`CALL_UP_CAP = 3` in `offseason.py`,
`--call-up-cap N` in the harness, 0 for no limit). Relegated teams keep their
stricter limit of two.

Same harness, no contracts:

| Team limit | None | 2 | 3 (now) | 4 |
|---|---|---|---|---|
| Last season's top 8 that stayed: median rank after | 8th | 7th | 7th | 8th |
| ... still top 8 / bottom half / bottom 8 | 52% / 23% / 9% | 63% / 12% / 2% | 57% / 17% / 6% | 53% / 21% / 7% |
| Teams losing 0 / 1–2 / 3 / 4+ players to call-ups | 42 / 44 / 8 / 6% | 38 / 62 / 0 / 0% | 41 / 42 / 17 / 0% | 42 / 43 / 9 / 6% |
| Relegated teams' median rank (top 8 / bottom 8) | 4th (75% / 3%) | 5th (69% / 4%) | 4th (74% / 2%) | 4th (74% / 2%) |
| Promoted teams' median rank | 27th | 28th | 28th | 28th |
| Call-ups a year | 154 | 138 | 150 | 151 |
| Tier means | 364 / 262 / 174 / 125 | 364 / 261 / 173 / 124 | 368 / 267 / 176 / 124 | 365 / 262 / 169 / 122 |

Only about 6% of teams ever lost four or more, so the limit changes the league
little on average; it stops the rare gutting. With contracts on, the limit of
three gives 57% / 17% / 4% for the top-8 row and leaves relegated and promoted
teams where they were.

---

## 9. Test harness: many offseasons, fast

**Stat lines** (`season_stats.py`) are what players and GMs see of a season:
games, offense, defense and overall impact (Classic scoring, as in
`awards.py`), impact per game above the tier average, and the player's rank
within the tier. Real seasons (2031 on) are read from
`history_app/data/history.json`, rebuilding impact from the counting stats.
Measuring against the tier average each season keeps rule changes from
distorting comparisons: 2033's catch rule tripled catches.

Running the full game simulation 20 times to tune numbers would be too slow,
so the harness uses a **fast stat emulator** that produces stat lines in the
same form, fitted to 2033:
- per-game offense above the tier average = 0.0016 × (average of Aim and Throw
  − the tier's average overall) + noise,
- defense the same with Speed and Hands, and 0.0010,
- noise variance = a constant + a part that shrinks with games played; offense
  and defense noise are correlated (0.27),
- games played drawn as N(226, 83), between 20 and 450.

It then runs the whole offseason sequence about 20 times from the real 2033
league, with several seeds. It checks:

| Check | Target |
|---|---|
| Each tier's mean and std | Within about 10 of section 2's table, with no steady drift |
| Typical career length | 13–16 seasons |
| Players leaving the league per year | About equal to rookie signings (about 70) |
| Cuts per year | Between 128 (the floor) and 384 (the cap); most teams cut 1 or 2 |
| Unsigned pool | Stable, roughly 30–120 players |
| Walk-ons needed | Almost never |
| Average age by tier | Tier 1 oldest, Tier 4 youngest, as today |
| Yearly overall change | Std about 14; averages near section 3's curve |
| GM skill | Skilled GMs win more over decades, without dominating |
| Breakouts and collapses | A few a year, not more |

The harness is only for tuning. The real 2034 offseason uses the real 2033
season's stats.

### 9.1 Results with GMs, cuts and signing rounds (step 3)

`python offseason_harness.py run --seeds 6`: all 128 teams with GMs, the
full offseason sequence, emulated seasons and standings. After 20 seasons,
averaged over 6 seeds:

| | Tier 1 | Tier 2 | Tier 3 | Tier 4 |
|---|---|---|---|---|
| Mean (2033) | 365 (366) | 265 (272) | 173 (189) | 122 (123) |
| Spread (2033) | 43 (33) | 45 (34) | 45 (25) | 29 (22) |

| Whole league percentile | 10% | 25% | 50% | 75% | 90% | 98% |
|---|---|---|---|---|---|---|
| After 20 seasons | 107 | 136 | 221 | 315 | 375 | 425 |
| 2033 | 116 | 153 | 223 | 320 | 375 | 414 |

| Check | Result |
|---|---|
| Tier levels over time | Tiers 1, 2 and 4 within about 7 of target; Tier 3 about 16 low. A dip around 2038–2041 as today's veterans retire |
| Spread within tiers | Wider than 2033 (about 43–45 vs. 25–34): rosters change only a few players a year, so each tier keeps some players who belong a level up or down |
| Tier overlap | About 1% of Tier 2 players are better than the Tier 1 median |
| Careers | Median 13 seasons |
| Leaving the league a year | 63 retire, 26 cut players leave, 13 unsigned give up |
| Cuts a year | 161 (107 teams cut 1, 8 cut 2, 12 cut 3) |
| Signings a year | About 397: 172 call-ups, 118 cut players, 97 rookies, 9 from the unsigned pool |
| Rookies signed by tier | Tier 2: 4, Tier 3: 37, Tier 4: 56 |
| Signed rookies | Enter at 133 (2033: 134); ceiling about 270, unsigned rookies about 105 |
| Unsigned pool | 25–53 players |
| Walk-ons needed | None in 120 offseasons |
| GM accuracy | Their values correlate 0.92 with true ratings (most of that is knowing which tier a player is in) |
| GM skill | Correlates +0.19 with how much the team's strength rises; the most skilled quarter of GMs gain +0.06 of league percentile, the least skilled lose 0.07 |
| Aging belief | Within 3 of the measured change at every career season |

Calibration for step 3 changed the rookie class again (section 7): with GMs
choosing rookies by their own single report, the rookies who signed had lower
ceilings than in step 2 and the middle of the league sank about 40.

---

## 10. Data and files

**`player_db.pkl` (`PlayerDB`)** gains new fields once a player has been
through an offseason. Players who left before 2034 get only `status`
('left'), an empty `history` and `contract`. Existing `seasons` and `stats`
are untouched.
- `status`: 'active', 'unsigned', 'retired' or 'left'
- `ratings`: Aim, Speed, Throw, Hands at the start of the season (for unsigned
  players, the only place their ratings live)
- `traits`: `{background, peak_shift, ceiling: {Aim, Speed, Throw, Hands}}`, hidden
- `background`: 'HS' or 'College'
- `hype`: the shared scouting error (section 7), kept for re-scouting
- `unsigned_years`, `team_since`
- `history`: one entry per event, e.g. `{year, event: 'cut', team, reason}`,
  `'signed'` (with kind and from), `'entered'`, `'retired'`, `'left the league'`,
  `'unsigned'`
- `contract`: `None` for now (section 11)

Rookies are added with `yeargroup` = the year and names from `Names.xlsx`.
All entries are now pickled as `player.PlayerDB`.

**`gms.json`**: one entry per team: name (from `Names.xlsx`), year hired,
traits, tier beliefs (`tier_offsets`), `k`, `aging_scale`, `record`.

**`offseason/offseason_{year}.json`**: every step, for the app's reveal.
`steps` lists the order. Players appear by `pid`, `name` and career `season`.
- `moves`: teams changing tier, with their new division
- `retirements` (with chance and reasons), `gave_up`
- `rookie_class`: attributes, rating, hidden ceiling (the app decides what to
  show)
- `scouting`: for every player without stats, the consensus report (current
  and upside grades, attribute grades, text) and each team's grades
- `cuts` (reason, the GM's value, seasons with the team), `cut_decisions`
  (who left the league)
- `signings` (round, kind: call-up, rookie, cut this year or unsigned pool,
  from which team, the GM's value), `signing_rounds`, `walk_ons`, `unsigned`
- `development`: ratings before and after, change and any breakout or collapse
- `rosters` (final, best first) and `tiers` (the drift report)

The consensus report's attribute grades use their own random stream, seeded
from the year, so writing the reveal doesn't change any decision.

**New season files**: `roster{year}.csv` (same columns as 2033) and
`allteams{year}.csv` (Score is the team's average overall).

**Reproducible**: the random seed is the year, and the first `--write` copies
its inputs to `snapshots/pre{year}/`, which later runs read. Rerunning gives
byte-identical files. The snapshot is also the backup of 2033's
`season_all_tiers.pkl` and `player_db.pkl`. `gms.json` is listed as missing
in the 2034 snapshot, since it didn't exist yet. The harness with
`--first-seed 2034 --seeds 1` reproduces the real offseason too: its first
year matches the real one's counts.

**Year as a parameter**: `create_teams.py` loads the newest
`allteams{year}.csv` (or the `DB_YEAR` environment variable) as
`SEASON_YEAR`, and `main.py` uses it for the schedule, tournaments and
playoffs. `main.py` still saves to `season_all_tiers.pkl`, so the 2033 season
survives only in `snapshots/pre2034/`.

**Modules** (all built):
- `development.py`: section 3
- `season_stats.py`: stat lines, real and emulated
- `retirement.py`: section 5.1 and giving up
- `rookies.py`: rookie classes
- `scouting.py`: scouting reports
- `gm.py`: GM traits, valuation, cut decisions
- `market.py`: cut players' decisions and signing rounds
- `offseason.py`: `run_offseason()` (the sequence, shared with the harness),
  divisions, and the real offseason's inputs and files
- `offseason_harness.py`: section 9

### 10.1 Running it

```
python offseason.py              # dry run: counts only, writes nothing
python offseason.py --write      # writes the files above
python main.py                   # plays the 2034 season
```

The dry run prints only counts, so the news is saved for the app.

A later offseason (2035) reads gms.json, player_db's traits, unsigned players
and hype, `allteams2034.csv`, and stat lines from `history.json`. That means
`history_app/build_history.py` has to learn to read the 2034 season first.

### 10.2 Divisions

`build_schedule.py` needs 8 teams in each of East, Midwest, South and West in
every tier. The divisions are loose regions that differ by tier (Tier 1's
South runs from Tucson to Orlando), and promotion and relegation unbalance
them. In 2034 Tier 2's South loses four teams and gains one.

`assign_divisions` works on each tier separately:
1. Each division's centre is the average location of the teams staying in it.
2. A team's cost in a division is its distance from that centre, plus 1
   degree (about 110 km) if it stayed in its tier and would leave its
   division.
3. Teams start in last season's division, then the cheapest moves out of
   overfull divisions are made.
4. Pairs of teams then swap divisions while that lowers the total cost. This
   lets the fix pass through a chain of divisions (West → Midwest → South)
   instead of sending Fargo to the South.

A large stay penalty made the teams that changed tier take very odd spots
(Portland, ME to the Midwest, Houston to the Midwest). With 1 degree, 20
teams change division in 2034, most of them toward their region: Omaha,
Fargo, South Dakota and Lincoln to the Midwest; Tallahassee and Pensacola to
the South; Tucson and Mesa to the West. History shows divisions were
reshuffled freely before: 219 of 510 tier moves came with a new division.

### 10.4 The app's Offseason tab

`/offseason` (nav: Offseason) shows the newest `offseason/offseason_{year}.json`
in 11 steps, revealed one at a time:
1. Promotion & relegation
2. Retirements
3. Rookie class
4. Cuts
5. Cut players decide
6.–9. Signings: Tier 1, Tier 2, Tier 3, Tier 4
10. Training camp
11. Opening day

Signings are revealed a tier at a time, top-down, because that's the order
the market settles them in.

The first step also lays out the new tiers (each tier's four divisions of
eight, with promoted, relegated and re-divisioned teams marked) and maps where
the teams now sit, with a tier picker, like the Team Map page.

The session keeps how many steps are revealed (per year), like the week
selector:
- **Reveal** opens the next step.
- **Show everything** reveals all steps.
- **Start over** hides them again.

A step that isn't revealed can't be opened by URL.

Each step opens with two to five news articles (`offseason_news.py`), styled
like the home page's. Below them are its tables. Cuts, training camp and
opening day follow the tier selector; each signings step shows its own tier.

What's shown is what fans could know:
- moves and divisions;
- ratings and last season's stat lines (games, and where the player ranked in
  their tier by impact);
- consensus scouting reports, with "scouts split" on the tenth whose upside
  grades vary most between teams;
- GMs' names and stated reasons ("Weakest fit on the roster", "Made room for
  an upgrade");
- signing rounds and how each player arrived (call-up, rookie, free agent,
  returning).

Never shown: ceilings, peak timing, GM philosophies, and the GMs' private
valuations.

`offseason_view.py` arranges the log for the page; `offseason_news.py` writes
the articles. The prose is seeded from the year and step, so it reads the
same on every visit.

### 10.3 The 2034 offseason (counts)

- 24 teams changed tier and 20 changed division.
- 57 players retired.
- The rookie class had 122 players (46 from college).
- Teams made 158 cuts: 108 teams cut 1, 10 cut 2 and 10 cut 3. 28 cut players
  left the league.
- There were 370 signings over 344 rounds: 155 call-ups, 112 players cut this
  year and 103 rookies.
- No walk-ons were needed; 37 players are unsigned.
- Starting tier means and spreads: 360 / 46, 260 / 44, 190 / 43, 146 / 30.
- Every relegated team lost two players to higher tiers; no other team lost
  more than three. Ten of the 12 relegated teams start in the top 10 of their
  new tier (eight in the top 5); the other two start 21st and 24th. The
  promoted teams start between 18th and 32nd.
- Of the 21 teams that were in their tier's top 8 in 2033 and stayed in it,
  12 start in the top 8 again and none in the bottom 8 (five did before the
  team limit).

This is the fourth run of the 2034 offseason, with both call-up limits from
section 8. The first run (before any rule) had 394 signings and 179 call-ups,
and its relegated teams started 19th to 32nd, except one in 2nd. The second
run protected relegated teams completely: they all started in the top 4. The
third added the limit of two per relegated team, but no limit for other teams.

---

## 11. Contracts, and what's still to come

### 11.1 Contracts (built: `contracts.py`)

**Starting point.** Contracts start with the 2035 offseason
(`offseason.CONTRACTS_FROM`). The 2034 offseason ran before they existed, so
everyone on a 2034 roster is on a one-year deal (`contract` None). In 2035,
every player is out of contract: GMs cut or re-sign all of them, and from
then on deals run 1–4 years. `offseason.py --contracts on|off` overrides
this for testing.

A contract is `{team, signed, through, years}`, saved on the player in
`player_db.pkl`.

**While it runs:**
- **No cuts.** The GM can ask the player to accept a release. The player
  agrees 25% of the time (`mutual_release_p`); if not, the GM moves on to the
  next player. The release request comes from the same rules as a cut: the
  weakest player, then anyone a realistic signing beats by the cut threshold.
- **The one-cut floor** applies to players the GM can release, among the
  weaker half of the roster (`GMParams.floor_search` = 4). If all of them are
  under contract and refuse, the team makes no cut this year. The cap of 3
  still holds.
- **Call-ups still happen.** "Can't move a player unless the player agrees":
  a step up is always a move the player agrees to, so a higher-tier team can
  call a player up out of a contract. Their old team gets the opening, and the
  player signs a new deal with the new team. Without this the tiers would
  stop exchanging talent (section 8).
- **Retiring ends a contract.** There's no early exit after relegation.

**When it ends:** the player is out of contract. The GM either cuts them, by
the usual rules, or keeps them; a kept player re-signs to a new deal.

**Length: a compromise, the average of the two wishes rounded to the nearest
year.**
- The GM wants 1 + 1.5 × horizon, plus how much more than a typical player
  (+15 over two seasons) it expects this one to improve, per 20 points
  (capped at ±1.5). Long-horizon GMs lock up players they think are rising;
  they offer short deals to players they think are declining.
- The player wants about 1.3 years in seasons 1–3 (betting on themselves),
  2.3 in seasons 4–9, and 3.0 after that (security), each ±1.0.

So young players meet GMs who want them long, and veterans meet GMs who want
them short. The two pulls cancel out, and the average length barely changes
with age.

A contract isn't a factor when a player chooses between offers: tier, then
notoriety, decide as before.

**Harness** (`offseason_harness.py run`, contracts on by default;
`--no-contracts`; `--contract NAME=VALUE`). Measured over 15–20 seasons,
against the same runs without contracts:

| | Without contracts | With contracts |
|---|---|---|
| Tier means after 20 seasons | 365 / 268 / 176 / 123 | about the same |
| Cuts a year | 161 | about 141 |
| Signings a year | 397 | about 373 |
| Opening-day players still under an earlier deal | — | 40% |
| Re-signings a year | — | about 243 |
| Release requests a year (agreed) | — | 153 (38) |
| Teams with no cut | 0 | about 7 |
| New deals of 1 / 2 / 3 / 4 years | — | 16% / 60% / 24% / 1% |

Walk-ons are still never needed, and GM skill still pays off. With no player
under contract, the harness gives exactly the earlier results.

**Offseason log and app:**
- The log adds `contracts_on`, `resigned` (with what each side wanted),
  `refused_release`, each signing's `years` and any contract a call-up left,
  each cut's contract (for a mutual release), and `contracts` (every rostered
  player's deal).
- In the app:
  - Cuts: each team's card shows its re-signings, refused releases and how
    many players are under contract.
  - Signings: the length of each deal.
  - Opening day: "through 20xx" for every player.
  - Retirements: a deal a player walks away from.
- News adds stories on a refused release, a mutual release and the longest
  commitment in each tier's market.
- Logs written before contracts show as before.

### 11.2 Later (designed for, not built now)


**Firing GMs.**
- The GM record (each season's results, and later how their signings turned
  out using the hidden ratings) feeds a firing decision.
- Replacements get newly drawn philosophies.
- The history app can show GM report cards.

**Trades.** Only after the rest is settled.

---

## 12. Build order

1. **Development**: hidden traits (including assigning them to existing
   players), the offseason change, the drift report, and a first harness with
   fixed rosters. *(Done.)*
2. **Rookies, scouting, retirement**, and the fast stat emulator. *(Done.)*
3. **GMs, cuts, signing rounds**: the full harness and tuning to the section 9
   targets. *(Done.)*
4. **The real 2033 → 2034 offseason**: write the 2034 files; make the season
   year a parameter in `main.py` and the other scripts. *(Done: section 10.)*
5. **App Offseason tab** with the step-by-step reveal and news stories.
   *(Done: section 10.4.)*
6. **Contracts** *(Done: section 11.1.)*
7. **Later**: firing GMs, GM report cards, trades.

---

## 13. Questions still open

None. Settled after step 3: keep call-ups, keep notoriety as the tiebreak for
contested signings, and accept the wider spread within tiers.
