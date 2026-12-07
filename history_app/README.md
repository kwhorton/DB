# League History app

A separate Flask app for every season since 2010: champions, standings, the
Wall of Fame, franchise histories, records, and player stats from 2031 on.

## Run it

From the repository root:

```
pip install flask
python history_app/app.py
```

Then open http://localhost:5001. Set `PORT` to use another port.

The app only reads `history_app/data/history.json`, which is committed, so it
runs without any of the season files.

## Rebuild the data (after each season)

```
pip install openpyxl pandas
python history_app/build_history.py
```

| Seasons   | Source |
|-----------|--------|
| 2010–2032 | `history/TeamsTier1-4.xlsx`: one sheet per franchise, plus the Wall of Fame |
| 2033      | `season_all_tiers.pkl` (the current season's simulation) |
| Players   | 2031: `2031Archive/SeasonStats.csv`; 2032: `player_db.pkl`; 2033: `season_all_tiers.pkl` |
| Rules     | the rule-change notes on `history/mmb30.xlsm` "All Teams" |

To add a finished season, update `CURRENT_YEAR` in `build_history.py`. Then
either point the 2033 reader at the new season's pickle, or add that season's
row to the franchise sheets and Wall of Fame and raise `LAST_SHEET_YEAR`.

## Notes on the data

- The Wall of Fame's older or variant names are matched to franchises:
  NE States → Manchester, Wyo-Mt → Billings, and the spellings Sacremento,
  Tuscon, Colo Spgs / Colorado Springs and Fort Worth.
- Philadelphia's blank 2033 row is labelled 2032 in its sheet; it's read as 2033.
- 2033 playoff places 5–12 are the Round 2 and Round 1 exits, ordered by seed.
  2033 tournament wins count first-place (21-point) finishes.
- Player totals add up every game in the stats each era saved.
