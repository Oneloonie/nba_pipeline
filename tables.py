import sqlite3


def create_tables():
    conn = sqlite3.connect("nba.db")
    cur = conn.cursor()

    # ============================
    # TEAMS TABLE (IDs as TEXT)
    # ============================
    cur.execute("""
        CREATE TABLE IF NOT EXISTS teams (
            team_id TEXT PRIMARY KEY,
            full_name TEXT,
            abbreviation TEXT,
            nickname TEXT,
            city TEXT,
            state TEXT,
            year_founded INTEGER
        );
    """)

    # ============================
    # PLAYERS TABLE (IDs as TEXT)
    # ============================
    cur.execute("""
        CREATE TABLE IF NOT EXISTS players (
            player_id TEXT PRIMARY KEY,
            first_name TEXT,
            last_name TEXT,
            full_name TEXT,
            is_active INTEGER
        );
    """)

    # ============================
    # GAMES TABLE (IDs as TEXT)
    # ============================
    cur.execute("""
        CREATE TABLE IF NOT EXISTS games (
            game_id TEXT PRIMARY KEY,
            season TEXT,
            game_date TEXT,
            home_team_id TEXT,
            away_team_id TEXT
        );
    """)

    # ============================
    # BOX SCORES TABLE (IDs as TEXT)
    # ============================
    cur.execute("""
        CREATE TABLE IF NOT EXISTS box_scores (
            game_id TEXT,
            player_id TEXT,
            team_id TEXT,
            minutes TEXT,
            points INTEGER,
            rebounds INTEGER,
            assists INTEGER,
            steals INTEGER,
            blocks INTEGER,
            turnovers INTEGER,
            fouls INTEGER
        );
    """)

    conn.commit()
    conn.close()


if __name__ == "__main__":
    create_tables()
    print("Tables created successfully.")
