# Cricket X

#### Video Demo: <URL https://youtu.be/VU17ZX-n5Dc>

A cricket analytics web application built with Python, Flask and MySQL to explore historical Pakistan Super League (PSL) data. Cricket X turns Cricsheet match and ball-by-ball CSV records into searchable player statistics, leaderboards, team comparisons and venue insights.

## Project overview

The project combines a Python data-import script, a relational MySQL database and a Flask web interface. The dataset contains **357 PSL matches** (about 83,000 deliveries) across multiple seasons, sourced from [Cricsheet](https://cricsheet.org/). The `data/` folder in this project already contains those files, so nothing needs to be downloaded to run it.

## Features

### Season leaderboard (`/`)
- Choose a year from the years in which matches were played.
- See the top 10 run scorers for that year, ranked by total runs.

### Player statistics (`/players`)
- Search for a player by (part of) the name, with name suggestions.
- See total runs, balls faced, fours, sixes, wickets and strike rate.
- Empty searches and names that match no player show a message.

### Player comparison (`/compare`)
- Enter two player names and see their statistics side by side.
- Missing names, unknown names and comparing a player with themselves are handled with messages.

### Team comparison (`/team_compare`)
- Enter two different teams to see their head-to-head record: matches played against each other and wins for each team.
- Unknown team names and choosing the same team twice are handled with messages.

### Venue insights (`/venue_insights`)
- Search for a venue by (part of) the name.
- See total matches, wins batting first, wins batting second, matches without a result, and the win percentage for batting first and batting second.

## How the statistics are defined

- **Runs:** sum of `runs_off_bat` for deliveries where the player was the striker.
- **Balls faced:** deliveries as striker, excluding wides (the batter does not face a wide). No-balls are counted.
- **Fours and sixes:** deliveries with 4 or 6 runs off the bat that were not flagged `non_boundary` (so running 4 or 6 does not count as a boundary).
- **Wickets:** dismissals credited to the bowler: bowled, caught, caught and bowled, lbw, stumped and hit wicket. Run outs and other dismissals are not counted for the bowler.
- **Strike rate:** runs ÷ balls faced × 100, rounded to two decimals (0 if the player never faced a ball).
- **Batting first:** worked out from the toss. If the toss winner chose to bat, they batted first; if they chose to field, the other team batted first.
- **Venue percentages:** calculated only from matches that have a winner who is one of the two teams, so matches with no result do not affect them.

## Technology stack

| Technology | Purpose |
| --- | --- |
| Python | Application logic and CSV import |
| Flask | Web routes and request handling |
| MySQL | Relational data storage and statistical queries |
| HTML / Jinja2 | Dynamic page templates |
| Bootstrap and CSS | Layout, navigation and a dark theme |
| mysql-connector-python | Python–MySQL connection |

## Project structure

```text
project/
├── app.py
├── import_data.py
├── schema.sql
├── requirements.txt
├── README.md
├── data/                  # 357 matches: <id>_info.csv and <id>.csv per match
├── static/
│   └── style.css
└── templates/
    ├── layout.html
    ├── index.html
    ├── players.html
    ├── compare.html
    ├── compare_team.html
    └── venue_insights.html
```

- `app.py` — the Flask app with one route per feature.
- `import_data.py` — reads the CSV files in `data/` and loads them into MySQL.
- `schema.sql` — creates the `psl` database and its six tables.
- `import_errors.log` — created by the import script while it runs, only if a match fails to import.

## Database design

The `psl` database has six related tables:

- `cities` — city names.
- `venues` — venues, each pointing to a city.
- `teams` — team names.
- `players` — player identifiers and names.
- `matches` — one row per match: date, season label, the two teams, toss winner and decision, winner, player of the match and venue.
- `ball_by_ball` — one row per delivery: runs, extras, wicket information, the match, the batting and bowling teams, and the players involved (striker, non-striker, bowler, dismissed players and fielders).

Teams, venues, cities and players are stored once and referenced by ID from `matches` and `ball_by_ball`. The queries use joins, aggregation, conditional counts and common table expressions (CTEs).

## Design decisions

- **Separate tables instead of one big table.** The ball-by-ball CSV repeats the venue, season and team names on every row. Storing each thing once means less repeated data, and a name only ever has to be fixed in one place.
- **Players and venues use Cricsheet's own IDs; teams and cities use auto-incremented IDs.** The Cricsheet info files give an ID for every player and venue, but not for teams or cities.
- **The leaderboard filters by `YEAR(date)`, not by the `season` label.** Cricsheet labels the same edition in different ways (for example `2020/21` and `2021`), so filtering by label would drop some matches. The year of the match date is consistent. The `season` column is still stored.
- **The importer checks before it inserts.** It looks up teams, cities, players, venues and matches before adding them, and skips deliveries already loaded for a match, so it can be run again without creating duplicates.
- **Names not found in the registry get a generated ID.** A few fielders in the ball-by-ball files (for example substitutes) are missing from the match's registry. For these the importer creates an `extra_` ID from a hash of the name, so the same name always gets the same ID. Guessing the name by prefix could attach the wrong person, so this was avoided.
- **Queries use `%s` placeholders.** User input is never pasted into SQL text.
- **Forms use `GET`.** The pages only read data, so the chosen values appear in the URL and pages can be bookmarked or refreshed.
- **Exact names for comparisons, partial names for search.** A comparison needs exactly one player per name, so names must match (the input suggests valid names). Player and venue search use partial matching so a surname is enough.
- **`COUNT` without `ELSE` for team wins.** Rows that do not match become `NULL` and are not counted, so two teams that never played give `0`, not `NULL`.
- **The MySQL connector runs in pure-Python mode (`use_pure=True`).** The default C version crashed on the developer's Windows machine.
- **The database password is read from an environment variable** (`MYSQL_PASSWORD`), so it is not stored in the code.

## Limitations

- The app uses one shared database connection and cursor. That is fine for local use, but a production app would use a connection per request.
- Player and venue search use partial matching, so a short name can return several rows.
- Wickets do not include run outs, and fielding statistics are not shown.
- The `season` column is stored but not used by the app.
- Cricsheet's names are short forms (for example `AM Hardie`), and a player with the same name as another in Cricsheet's register appears with a suffix such as `(2)`.
- Statistics are calculated live, from the full `ball_by_ball` table, on every request.

## Local setup

### Prerequisites

- Python 3
- MySQL Server running on `localhost`, and a MySQL account (the scripts connect as `root` to a database named `psl`; adjust the `host` and `user` values at the top of `app.py` and `import_data.py` if yours differ)

### 1. Install dependencies

From the project folder:

```bash
python -m venv .venv
```

Activate the virtual environment:

```powershell
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
```

```bash
# macOS / Linux
source .venv/bin/activate
```

Then:

```bash
pip install -r requirements.txt
```

### 2. Set the MySQL password

Both scripts read the `MYSQL_PASSWORD` environment variable.

PowerShell:

```powershell
$env:MYSQL_PASSWORD = "your_mysql_password"
```

macOS / Linux:

```bash
export MYSQL_PASSWORD="your_mysql_password"
```

Set it in the same terminal you will run the scripts from.

### 3. Create the database

Run `schema.sql` on a fresh MySQL server, for example in MySQL Workbench, or from a terminal:

```bash
mysql -u root -p < schema.sql
```

The script creates the `psl` database if it does not exist, and then the tables. Running it a second time gives "table already exists" errors; this is expected and means the database has already been created.

### 4. Import the data

```bash
python import_data.py
```

The script reads all 357 matches from `data/` and takes a few minutes. It prints a counter as it goes, and prints `Data already exists` for matches that were imported earlier, so it is safe to run again. Matches that fail to import are written to `import_errors.log`.

The files in `data/` come from Cricsheet's PSL download in the **"New" CSV format** (`psl_csv2.zip`: https://cricsheet.org/downloads/psl_csv2.zip). Each match has two files, `<id>_info.csv` (match information) and `<id>.csv` (ball by ball). The other Cricsheet CSV format ("Original") has different columns and will not work with this script.

### 5. Run the website

```bash
flask --app app run
```

Open http://127.0.0.1:5000/ in a browser.

## Data source and credits

Historical PSL match and ball-by-ball data: [Cricsheet](https://cricsheet.org/). Please refer to Cricsheet's licensing page for the terms of use of its data.

## Project purpose

Cricket X was built as a CS50 final project to practise relational database design, SQL analytics, Python data processing and Flask web development.
