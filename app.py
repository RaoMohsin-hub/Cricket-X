import mysql.connector
import os
from flask import Flask, render_template, request

# Configure application
app = Flask(__name__)


conn = mysql.connector.connect(
    host="localhost",      
    user="root",          
    password=os.getenv("MYSQL_PASSWORD"), 
    database="psl",   
    use_pure = True
)

cursor = conn.cursor()

@app.route("/")
def query():
    cursor.execute("SELECT DISTINCT YEAR(date) FROM matches")
    res = cursor.fetchall()
    n = []
    for t in res:
        n += list(t)
    year = request.args.get("text")
    cursor.execute("""SELECT p.name, sum(runs_off_bat) as total_runs
FROM players as p
JOIN ball_by_ball AS b
ON p.id = b.striker_id
JOIN matches as m
ON b.match_id = m.match_id
WHERE YEAR(m.date) = %s
GROUP by p.name
ORDER BY totaL_runs DESC
limit 10;""", (year,))
    result = cursor.fetchall()
    return render_template("index.html", seasons=n, year=year, result=result)


@app.route("/players")
def player_stats():
    # 1. Fetch all player names for the autocomplete dropdown
    cursor.execute("SELECT name FROM players ORDER BY name ASC;")
    players = [row[0] for row in cursor.fetchall()]

    # Helper so EVERY return automatically includes the players list
    def render_players(**kwargs):
        return render_template("players.html", players=players, **kwargs)

    if "name" not in request.args:
        return render_players()

    name = request.args.get("name", "").strip()

    if not name:
        return render_players(m="Enter a name!")

    cursor.execute("""
    WITH batting AS (
        SELECT
            striker_id AS player_id,
            SUM(runs_off_bat) AS total_runs,
            SUM(CASE WHEN wides = 0 THEN 1 ELSE 0 END) as balls_faced,
            SUM(CASE WHEN runs_off_bat = 4 AND non_boundary = 0 THEN 1 ELSE 0 END) AS fours,
            SUM(CASE WHEN runs_off_bat = 6 AND non_boundary = 0 THEN 1 ELSE 0 END) AS sixes
        FROM ball_by_ball
        GROUP BY striker_id
    ),

    bowling AS (
        SELECT
            bowler_id AS player_id,
            COUNT(*) AS total_wickets
        FROM ball_by_ball
        WHERE wicket_type IN (
            'bowled',
            'caught',
            'caught and bowled',
            'lbw',
            'stumped',
            'hit wicket'
        )
        GROUP BY bowler_id
    )

    SELECT
        p.name,
        COALESCE(b.total_runs, 0) AS total_runs,
        COALESCE(b.balls_faced, 0) AS balls_faced,
        COALESCE(b.fours, 0) AS fours,
        COALESCE(b.sixes, 0) AS sixes,
        COALESCE(w.total_wickets, 0) AS total_wickets,
        ROUND(COALESCE((total_runs / balls_faced) * 100, 0), 2) AS strike_rate
    FROM players AS p
    LEFT JOIN batting AS b
        ON p.id = b.player_id
    LEFT JOIN bowling AS w
        ON p.id = w.player_id
    WHERE p.name LIKE %s;
    """, ("%" + name + "%",))

    result = cursor.fetchall()
    if not result:
        return render_players(name=name, m="The name does not exist !")

    return render_players(name=name, result=result)


@app.route("/compare")
def compare():
    # 1. Fetch all player names for the autocomplete dropdown
    cursor.execute("SELECT name FROM players ORDER BY name ASC;")
    players = [row[0] for row in cursor.fetchall()]

    # Helper to render template while always keeping the autocomplete list available
    def render_compare(**kwargs):
        return render_template("compare.html", players=players, **kwargs)

    name = request.args.get("name", "").strip()
    name_2 = request.args.get("name_2", "").strip()

    if "name" not in request.args or "name_2" not in request.args:
        return render_compare()

    if not name or not name.strip():
        return render_compare(m="Enter first name !", name=name, name_2=name_2)
    
    if not name_2 or not name_2.strip():
        return render_compare(m="Enter second name !", name=name, name_2=name_2)

    cursor.execute("""WITH batting AS (
    SELECT
        striker_id AS player_id,
        SUM(runs_off_bat) AS total_runs,
        SUM(CASE WHEN wides = 0 THEN 1 ELSE 0 END) as balls_faced,
        SUM(CASE WHEN runs_off_bat = 4 AND non_boundary = 0 THEN 1 ELSE 0 END) AS fours,
        SUM(CASE WHEN runs_off_bat = 6 AND non_boundary = 0 THEN 1 ELSE 0 END) AS sixes
    FROM ball_by_ball
    GROUP BY striker_id
),

bowling AS (
    SELECT
        bowler_id AS player_id,
        COUNT(*) AS total_wickets
    FROM ball_by_ball
    WHERE wicket_type IN (
        'bowled',
        'caught',
        'caught and bowled',
        'lbw',
        'stumped',
        'hit wicket'
    )
    GROUP BY bowler_id
)

SELECT
    -- p.id,
    p.name,
    COALESCE(b.total_runs, 0) AS total_runs,
    COALESCE(b.balls_faced, 0) AS balls_faced,
    COALESCE(b.fours, 0) AS fours,
    COALESCE(b.sixes, 0) AS sixes,
    COALESCE(w.total_wickets, 0) AS total_wickets,
    ROUND(COALESCE((total_runs / balls_faced) * 100, 0), 2) AS strike_rate
FROM players AS p
LEFT JOIN batting AS b
    ON p.id = b.player_id
LEFT JOIN bowling AS w
    ON p.id = w.player_id
WHERE p.name IN (%s, %s)
ORDER BY FIELD(name, %s, %s);""", (name, name_2, name, name_2))
    result = cursor.fetchall()
    
    found_names = {row[0].lower() for row in result}
    
    missing = [n for n in (name, name_2) if n.lower() not in found_names]
    if missing:
        if len(missing) == 2:
            m = f"No data found for '{missing[0]}' and '{missing[1]}'!"
        else:
            m = f"No data found for '{missing[0]}'!"
        return render_compare(name=name, name_2=name_2, m=m)

    # Also prevent comparing a player against themselves if both inputs match
    if name.lower() == name_2.lower():
        m = "Please enter two different players to compare!"
        return render_compare(name=name, name_2=name_2, m=m)
    return render_compare(name=name, name_2=name_2, result=result)



@app.route("/team_compare")
def compare_team():
    # 1. Fetch all teams names for the autocomplete dropdown
    cursor.execute("SELECT name FROM teams ORDER BY name ASC;")
    teams = [row[0] for row in cursor.fetchall()]

    # Helper so EVERY return automatically includes the players list
    def render_teams(**kwargs):
        return render_template("compare_team.html", teams=teams, **kwargs)

    name = request.args.get("name", "").strip()
    name_2 = request.args.get("name_2", "").strip()

    if "name" not in request.args or "name_2" not in request.args:
        return render_teams()

    if not name or not name.strip():
        return render_teams(m="Enter first name !", name=name, name_2=name_2)
    
    if not name_2 or not name_2.strip():
        return render_teams(m="Enter second name !", name=name, name_2=name_2)

    if name not in teams:
        return render_teams(m="Please Enter a valid team name !", name=name, name_2=name_2)
    if name_2 not in teams:
        return render_teams(m="Please Enter a valid team name !", name=name, name_2=name_2)
    # Also prevent comparing a team against themselves if both inputs match
    if name.lower() == name_2.lower():
        return render_teams(name=name, name_2=name_2, m="Please enter two different teams to compare!")  
    cursor.execute("""SELECT
    COUNT(*) AS total_matches,
    COUNT(CASE WHEN m.match_winner_id = x.id THEN 1  END) AS team_1_wins,
    COUNT(CASE WHEN m.match_winner_id = y.id THEN 1 END) AS team_2_wins
FROM matches AS m
JOIN teams AS x ON x.name = %s
JOIN teams AS y ON y.name = %s
WHERE (m.team_1_id = x.id AND m.team_2_id = y.id)
   OR (m.team_1_id = y.id AND m.team_2_id = x.id);
""", (name, name_2))
    result = cursor.fetchall()

    return render_teams(name=name, name_2=name_2, result=result)


@app.route("/venue_insights")
def venue_insights():
    # 1. Fetch all player names for the autocomplete dropdown
    cursor.execute("SELECT name FROM venues ORDER BY name ASC;")
    venues = [row[0] for row in cursor.fetchall()]

    # Helper so EVERY return automatically includes the players list
    def render_venues(**kwargs):
        return render_template("venue_insights.html", venues=venues, **kwargs)

    if "name" not in request.args:
        return render_venues()

    name = request.args.get("name", "").strip()

    if not name:
        return render_venues(m="Enter a name !")

    cursor.execute("""
WITH innings_order AS (
    SELECT
        v.name AS venue_name,
        m.match_id,

        CASE
            WHEN m.toss_decision = 'bat'
                THEN m.toss_winner_id
            WHEN m.toss_decision = 'field'
                THEN CASE
                    WHEN m.toss_winner_id = m.team_1_id
                        THEN m.team_2_id
                    ELSE m.team_1_id
                END
        END AS batting_first_id,

        CASE
            WHEN m.toss_decision = 'field'
                THEN m.toss_winner_id
            WHEN m.toss_decision = 'bat'
                THEN CASE
                    WHEN m.toss_winner_id = m.team_1_id
                        THEN m.team_2_id
                    ELSE m.team_1_id
                END
        END AS batting_second_id,

        m.match_winner_id

    FROM matches AS m
    JOIN venues AS v
        ON m.venue_id = v.id

    WHERE v.name LIKE %s
)

SELECT
    venue_name,

    COUNT(*) AS total_matches,

    COUNT(CASE
        WHEN match_winner_id = batting_first_id THEN 1
    END) AS batting_first_wins,

    COUNT(CASE
        WHEN match_winner_id = batting_second_id THEN 1
    END) AS batting_second_wins,

    COUNT(CASE
        WHEN match_winner_id IS NULL THEN 1
    END) AS no_result_or_tied,

    ROUND(
        COUNT(CASE
            WHEN match_winner_id = batting_first_id THEN 1
        END) * 100.0 /
        NULLIF(
            COUNT(CASE
                WHEN match_winner_id IN (
                    batting_first_id,
                    batting_second_id
                ) THEN 1
            END), 0
        ), 2
    ) AS batting_first_percentage,

    ROUND(
        COUNT(CASE
            WHEN match_winner_id = batting_second_id THEN 1
        END) * 100.0 /
        NULLIF(
            COUNT(CASE
                WHEN match_winner_id IN (
                    batting_first_id,
                    batting_second_id
                ) THEN 1
            END), 0
        ), 2
    ) AS batting_second_percentage

FROM innings_order
GROUP BY venue_name;
""", ("%" + name + "%",))

    result = cursor.fetchall()
    if not result:
        return render_venues(name=name, m="The venue does not exist !")

    return render_venues(name=name, result=result)
