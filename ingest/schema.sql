------------------------------------------------------------
-- NBA Pipeline Schema (2019–Present)
-- Final Version: Clean, Deterministic, Rebuild‑Ready
------------------------------------------------------------

------------------------------------------------------------
-- TEAMS
------------------------------------------------------------
DROP TABLE IF EXISTS teams;

CREATE TABLE teams (
    team_id        INTEGER PRIMARY KEY,
    full_name      TEXT,
    abbreviation   TEXT NOT NULL,
    nickname       TEXT,
    city           TEXT,
    state          TEXT,
    year_founded   INTEGER,
    CONSTRAINT uq_teams_abbreviation UNIQUE (abbreviation)
);

------------------------------------------------------------
-- PLAYERS
------------------------------------------------------------
DROP TABLE IF EXISTS players;

CREATE TABLE players (
    player_id    INTEGER PRIMARY KEY,
    full_name    TEXT,
    first_name   TEXT,
    last_name    TEXT,
    is_active    INTEGER DEFAULT 0,
    -- legacy columns allowed to remain NULL
    position     TEXT,
    height       TEXT,
    weight       TEXT,
    experience   TEXT,
    current_team_id INTEGER
);

------------------------------------------------------------
-- GAMES
------------------------------------------------------------
DROP TABLE IF EXISTS games;

CREATE TABLE games (
    game_id        VARCHAR PRIMARY KEY,
    season         TEXT NOT NULL,
    game_date      TEXT NOT NULL,
    home_team_id   INTEGER NOT NULL,
    away_team_id   INTEGER NOT NULL,
    FOREIGN KEY (home_team_id) REFERENCES teams(team_id),
    FOREIGN KEY (away_team_id) REFERENCES teams(team_id)
);

------------------------------------------------------------
-- BOX SCORES
------------------------------------------------------------
DROP TABLE IF EXISTS box_scores;

CREATE TABLE box_scores (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    game_id     VARCHAR NOT NULL,
    team_id     INTEGER NOT NULL,
    player_id   INTEGER NOT NULL,

    minutes     VARCHAR,
    points      INTEGER,
    rebounds    INTEGER,
    assists     INTEGER,
    steals      INTEGER,
    blocks      INTEGER,
    turnovers   INTEGER,
    fouls       INTEGER DEFAULT 0,

    fgm         INTEGER DEFAULT 0,
    fga         INTEGER DEFAULT 0,
    fg_pct      FLOAT   DEFAULT 0,

    fg3m        INTEGER DEFAULT 0,
    fg3a        INTEGER DEFAULT 0,
    fg3_pct     FLOAT   DEFAULT 0,

    ftm         INTEGER DEFAULT 0,
    fta         INTEGER DEFAULT 0,
    ft_pct      FLOAT   DEFAULT 0,

    FOREIGN KEY (game_id)   REFERENCES games(game_id),
    FOREIGN KEY (team_id)   REFERENCES teams(team_id),
    FOREIGN KEY (player_id) REFERENCES players(player_id)
);
