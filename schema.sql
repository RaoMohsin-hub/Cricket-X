CREATE DATABASE  IF NOT EXISTS psl;

USE psl;

CREATE TABLE cities(
	id INT  AUTO_INCREMENT PRIMARY KEY ,
    name VARCHAR(50)
);


CREATE TABLE players(
	id VARCHAR(20) PRIMARY KEY,
    name VARCHAR(50)
);

CREATE TABLE teams(
	id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50)
);


CREATE TABLE venues(
	id VARCHAR(20) PRIMARY KEY,
    city_id INT,
    name VARCHAR(50),
    FOREIGN KEY (city_id) REFERENCES cities(id)
);


CREATE TABLE matches(
	match_id INT PRIMARY KEY,
    team_1_id INT,
    team_2_id INT,
    toss_winner_id INT,
    toss_decision VARCHAR(20),
    match_winner_id INT,
    player_of_the_match_id VARCHAR(20),
    venue_id VARCHAR(20),
	date date,
    season VARCHAR(50),
    FOREIGN KEY (team_1_id) REFERENCES teams(id),
    FOREIGN KEY (team_2_id) REFERENCES teams(id),
    FOREIGN KEY (toss_winner_id) REFERENCES teams(id),
    FOREIGN KEY (match_winner_id) REFERENCES teams(id),
    FOREIGN KEY (player_of_the_match_id) REFERENCES players(id),
    FOREIGN KEY (venue_id) REFERENCES venues(id)
);


CREATE TABLE ball_by_ball(
	id INT AUTO_INCREMENT PRIMARY KEY,
    innings INT,
    ball VARCHAR (20),
    actual_delivery VARCHAR(20),
    runs_off_bat INT,
    extras INT DEFAULT 0,
    wides INT DEFAULT 0,
    noballs INT DEFAULT 0,
    byes INT DEFAULT 0,
    legbyes INT DEFAULT 0,
    penalty INT DEFAULT 0,
    non_boundary INT DEFAULT 0,
    wicket_type VARCHAR(50) DEFAULT NULL,
    other_wicket_type VARCHAR(50) DEFAULT NULL,
	match_id INT,
    batting_team_id INT,
    bowling_team_id INT,
    striker_id VARCHAR(20),
    non_striker_id VARCHAR(20),
    bowler_id VARCHAR(20),
    player_dismissed_id VARCHAR(20) DEFAULT NULL,
    fielder_1_id VARCHAR(20) DEFAULT NULL,
    fielder_2_id VARCHAR(20) DEFAULT NULL,
    fielder_3_id VARCHAR(20) DEFAULT NULL,
    other_player_dismissed_id VARCHAR(20),
    FOREIGN KEY (match_id) REFERENCES matches(match_id),
    FOREIGN KEY (batting_team_id) REFERENCES teams(id),
    FOREIGN KEY (bowling_team_id) REFERENCES teams(id),
    FOREIGN KEY (striker_id) REFERENCES players(id),
    FOREIGN KEY (non_striker_id) REFERENCES players(id),
    FOREIGN KEY (bowler_id) REFERENCES players(id),
    FOREIGN KEY (player_dismissed_id) REFERENCES players(id),
    FOREIGN KEY (fielder_1_id) REFERENCES players(id),
    FOREIGN KEY (fielder_2_id) REFERENCES players(id),
    FOREIGN KEY (fielder_3_id) REFERENCES players(id),
    FOREIGN KEY (other_player_dismissed_id) REFERENCES players(id)
);
