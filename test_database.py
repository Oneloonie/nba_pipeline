import sqlite3


def get_columns(cur, table):
    cur.execute(f"PRAGMA table_info({table});")
    return [row[1] for row in cur.fetchall()]


def test_database():
    conn = sqlite3.connect("nba.db")
    cur = conn.cursor()

    print("=== VERIFYING TABLE SCHEMAS ===")

    expected_schemas = {
        "teams": [
            "team_id",
            "full_name",
            "abbreviation",
            "nickname",
            "city",
            "state",
            "year_founded",
        ],
        "players": ["player_id", "first_name", "last_name", "full_name", "is_active"],
        "games": ["game_id", "season", "game_date", "home_team_id", "away_team_id"],
        "box_scores": [
            "game_id",
            "player_id",
            "team_id",
            "minutes",
            "points",
            "rebounds",
            "assists",
            "steals",
            "blocks",
            "turnovers",
            "fouls",
        ],
    }

    for table, expected_cols in expected_schemas.items():
        actual_cols = get_columns(cur, table)
        missing = [c for c in expected_cols if c not in actual_cols]
        status = "OK" if not missing else "FAIL"
        print(f"{table:12} {status:6} {missing}")

    print("\n=== VERIFYING ROW COUNTS ===")
    for table in expected_schemas.keys():
        cur.execute(f"SELECT COUNT(*) FROM {table}")
        count = cur.fetchone()[0]
        print(f"{table:12} {count}")

    print("\n=== VERIFYING REFERENTIAL INTEGRITY ===")

    # Missing teams in games
    cur.execute("""
        SELECT COUNT(*) FROM games g
        LEFT JOIN teams t ON g.home_team_id = t.team_id
        WHERE t.team_id IS NULL
    """)
    missing_home = cur.fetchone()[0]

    cur.execute("""
        SELECT COUNT(*) FROM games g
        LEFT JOIN teams t ON g.away_team_id = t.team_id
        WHERE t.team_id IS NULL
    """)
    missing_away = cur.fetchone()[0]

    print(f"Missing home teams in games: {missing_home}")
    print(f"Missing away teams in games: {missing_away}")

    # Missing players in box_scores
    cur.execute("""
        SELECT COUNT(*) FROM box_scores b
        LEFT JOIN players p ON b.player_id = p.player_id
        WHERE p.player_id IS NULL
    """)
    missing_players = cur.fetchone()[0]

    print(f"Missing players in box_scores: {missing_players}")

    # Missing teams in box_scores
    cur.execute("""
        SELECT COUNT(*) FROM box_scores b
        LEFT JOIN teams t ON b.team_id = t.team_id
        WHERE t.team_id IS NULL
    """)
    missing_teams = cur.fetchone()[0]

    print(f"Missing teams in box_scores: {missing_teams}")

    conn.close()


if __name__ == "__main__":
    test_database()
