import csv
import glob
import mysql.connector
import logging
import hashlib
import os

logging.basicConfig(
    filename="import_errors.log",
    level=logging.ERROR,
    format="%(asctime)s - %(message)s"
)


conn = mysql.connector.connect(
    host="localhost",      
    user="root",          
    password=os.getenv("MYSQL_PASSWORD"), 
    database="psl",     
    use_pure = True
)


cursor = conn.cursor()

def import_match(info_path):
    with open(info_path) as f:
        reader = csv.reader(f)
        teams = []
        for row in reader:
            if row[1] == "team":
                teams.append(row[2])


    with open(info_path) as f:
        reader = csv.reader(f)
        cities = []
        for row in reader:
            if row[1] == "city":
                cities.append(row[2])



    teams_dict = {}

    for name in teams:
        cursor.execute(
            "SELECT id FROM teams WHERE name = %s",
            (name,)
        )

        result = cursor.fetchone()

        if result:
            teams_dict[name] = result[0]

        else:
            cursor.execute(
                "INSERT INTO teams (name) VALUES (%s)",
                (name,)
            )

            conn.commit()

            teams_dict[name] = cursor.lastrowid


    cities_dict = {}

    for name in cities:
        cursor.execute(
            "SELECT id FROM cities WHERE name = %s",
            (name,)
        )

        result = cursor.fetchone()

        if result:
            cities_dict[name] = result[0]

        else:
            cursor.execute(
                "INSERT INTO cities (name) VALUES (%s)",
                (name,)
            )

            conn.commit()

            cities_dict[name] = cursor.lastrowid

    with open(info_path) as f:
        reader = csv.reader(f)
        player_names = []
        for row in reader:
            if row[1] == "player":
                player_names.append(row[3])


    with open(info_path) as f:
        reader = csv.reader(f)
        people_ids = {}
        for row in reader:
            if len(row) > 4 and row[1] == "registry" and row[2] == "people":
                people_ids[row[3]] = row[4]


    players_dict = {}

    for name in player_names:
        player_id = people_ids[name]
        cursor.execute(
            "SELECT id FROM players WHERE id = %s",
            (player_id,)
        )

        result = cursor.fetchone()

        players_dict[name] = player_id

        if result:
            players_dict[name] = result[0]


        else:
            cursor.execute(
                "INSERT INTO players (id, name) VALUES (%s, %s)",
                (player_id, name)
            )

            conn.commit()
    def get_players_id(name):
        if not name:
            return None
        if name in players_dict:
            return players_dict[name]

        if name in people_ids:
            player_id = people_ids[name]
        else:
            player_id = "extra_" + hashlib.md5(name.encode()).hexdigest()[:12]

        cursor.execute(
            "SELECT id FROM players WHERE id = %s",
            (player_id,)
        )
        result = cursor.fetchone()

        if not result:
            cursor.execute(
                "INSERT INTO players (id, name) VALUES (%s, %s)",
                (player_id, name)
            )
            conn.commit()

        players_dict[name] = player_id
        return player_id

    with open(info_path) as f:
        reader = csv.reader(f)
        venues = []
        for row in reader:
            if len(row) > 2 and row[1] == "venue":
                venues.append(row[2])


    with open(info_path) as f:
        reader = csv.reader(f)
        venue_ids = {}
        for row in reader:
            if len(row) > 4 and row[1] == "registry" and row[2] == "venues":
                venue_ids[row[3]] = row[4]

    city_id = cities_dict[cities[0]]

    venues_dict = {}

    for name in venues:
        venue_id = venue_ids[name]
        cursor.execute(
            "SELECT id FROM venues WHERE id = %s",
            (venue_id,)
        )

        result = cursor.fetchone()

        venues_dict[name] = venue_id


        if result:
            venues_dict[name] = result[0]


        else:
            cursor.execute(
                "INSERT INTO venues (id, city_id, name) VALUES (%s, %s, %s)",
                (venue_id, city_id, name)
            )

            conn.commit()


    with open(info_path) as f:
        reader = csv.reader(f)
        match_id = []
        for row in reader:
            if len(row) > 2 and row[1] == "match_id":
                match_id.append(row[2])



    with open(info_path) as f:
        reader = csv.reader(f)
        season = []
        for row in reader:
            if len(row) > 2 and row[1] == "season":
                season.append(row[2])

    with open(info_path) as f:
        reader = csv.reader(f)
        toss_decision = []
        for row in reader:
            if len(row) > 2 and row[1] == "toss_decision":
                toss_decision.append(row[2])


    with open(info_path) as f:
        reader = csv.reader(f)
        date = []
        for row in reader:
            if len(row) > 2 and row[1] == "date":
                date.append(row[2].replace("/", "-"))     
            
    team_1_id = teams_dict[teams[0]]
    team_2_id = teams_dict[teams[1]]

    with open(info_path) as f:
        reader = csv.reader(f)
        toss_winner_id = []
        for row in reader:
            if len(row) > 2 and row[1] == "toss_winner":
                toss_winner_id.append(teams_dict[row[2]])


    with open(info_path) as f:
        reader = csv.reader(f)
        match_winner_id = []
        for row in reader:
            if len(row) > 2 and row[1] == "winner":
                match_winner_id.append(teams_dict[row[2]])
        if not match_winner_id:
            match_winner_id.append(None)

    with open(info_path) as f:
        reader = csv.reader(f)
        player_of_the_match_id = []
        for row in reader:
            if len(row) > 2 and row[1] == "player_of_match":
                player_of_the_match_id.append(players_dict[row[2]])
        if not player_of_the_match_id:
            player_of_the_match_id.append(None)

    venue_id = venues_dict[venues[0]]

    cursor.execute(
        "SELECT match_id FROM matches WHERE match_id = %s",
        (match_id[0],)
    )

    result = cursor.fetchone()


    if not result:
        cursor.execute(
            "INSERT INTO matches (match_id, team_1_id, team_2_id, toss_winner_id, toss_decision, match_winner_id, player_of_the_match_id, venue_id, date, season) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
            (match_id[0], team_1_id, team_2_id, toss_winner_id[0], toss_decision[0], match_winner_id[0], player_of_the_match_id[0], venue_id, date[0], season[0])
        )

        conn.commit()



    with open(info_path.replace("_info", "")) as file:
        reader = csv.DictReader(file)
        deliveries = []
        for row in reader:
            striker_id = get_players_id(row["striker"])
            non_striker_id = get_players_id(row["non_striker"])
            bowler_id = get_players_id(row["bowler"])
            player_dismissed_id = get_players_id(row["player_dismissed"]) if row["player_dismissed"] else None
            other_player_dismissed_id = get_players_id(row["other_player_dismissed"]) if row["other_player_dismissed"] else None
            fielder_1_id = get_players_id(row["fielder_1"]) if row["fielder_1"] else None
            fielder_2_id = get_players_id(row["fielder_2"]) if row["fielder_2"] else None
            fielder_3_id = get_players_id(row["fielder_3"]) if row["fielder_3"] else None
            batting_team_id = teams_dict[row["batting_team"]]
            bowling_team_id = teams_dict[row["bowling_team"]]
            extras = int(row["extras"]) if row["extras"] else 0
            wides = int(row["wides"]) if row["wides"] else 0
            noballs = int(row["noballs"]) if row["noballs"] else 0
            byes = int(row["byes"]) if row["byes"] else 0
            legbyes = int(row["legbyes"]) if row["legbyes"] else 0
            penalty = int(row["penalty"]) if row["penalty"] else 0
            non_boundary = bool(row["non_boundary"]) if row["non_boundary"] else 0
            innings = int(row["innings"])
            runs_off_bat = int(row["runs_off_bat"])
            ball = row["ball"]
            actual_delivery = row["actual_delivery"]
            wicket_type = row["wicket_type"] if row["wicket_type"] else None
            other_wicket_type = row["other_wicket_type"] if row["other_wicket_type"] else None
            match_id = int(row["match_id"])
            deliveries.append((innings, ball, actual_delivery, runs_off_bat, extras, wides, noballs, byes, legbyes, penalty, non_boundary, wicket_type, other_wicket_type, match_id, batting_team_id, bowling_team_id, striker_id, non_striker_id, bowler_id, player_dismissed_id, fielder_1_id, fielder_2_id, fielder_3_id, other_player_dismissed_id))


    cursor.execute(
        "SELECT COUNT(*) FROM ball_by_ball WHERE match_id = %s",
        (match_id,)
    )

    count = cursor.fetchone()[0]

    if count == 0:
        cursor.executemany(
        "INSERT INTO ball_by_ball (innings, ball, actual_delivery, runs_off_bat, extras, wides, noballs, byes, legbyes, penalty, non_boundary, wicket_type, other_wicket_type, match_id, batting_team_id, bowling_team_id, striker_id, non_striker_id, bowler_id, player_dismissed_id, fielder_1_id, fielder_2_id, fielder_3_id, other_player_dismissed_id) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
        deliveries
        )
        conn.commit()
    else:
        print("Data already exists")

files = glob.glob("data/*_info.csv")

counter = 1
for file in files:
    try:
        import_match(file)
        counter += 1
        print(counter)
    except mysql.connector.Error as db_err:
        conn.rollback()  # Replace 'conn' with your connection variable name
        print(f"Database Error on {file}: {db_err}")
        logging.error(f"File: {file} | DB Error: {db_err}")
    except Exception as e:
        print(f"File/Python Error on {file}: {type(e).__name__}: {e}")
        logging.error(f"File: {file} | Error: {type(e).__name__}: {e}")

# 5. Connection band karein
cursor.close()
conn.close()
