import sqlite3
from tabulate import tabulate

DB_PATH = "nba.db"

EXPECTED_SCHEMAS = {
    "teams": [
        "team_id",
        "full_name",
        "abbreviation",
        "nickname",
        "city",
        "state",
        "year_founded",
    ],
    "players": [
        "player_id",
        "full_name",
        "first_name",
        "last_name",
        "is_active",
        "position",
        "height",
        "weight",
        "experience",
        "current_team_id",
    ],
    "games": ["game_id", "season", "game_date", "home_team_id", "away_team_id"],
    "box_scores": [
        "id",
        "game_id",
        "team_id",
        "player_id",
        "minutes",
        "points",
        "rebounds",
        "assists",
        "steals",
        "blocks",
        "turnovers",
        "fouls",
        "fgm",
        "fga",
        "fg_pct",
        "fg3m",
        "fg3a",
        "fg3_pct",
        "ftm",
        "fta",
        "ft_pct",
    ],
}


def get_columns(cursor, table):
    cursor.execute(f"PRAGMA table_info({table});")
    return [row[1] for row in cursor.fetchall()]


def get_count(cursor, table):
    cursor.execute(f"SELECT COUNT(*) FROM {table};")
    return cursor.fetchone()[0]


def main():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    print("\n=== VERIFYING TABLE SCHEMAS ===")
    schema_results = []
    for table, expected_cols in EXPECTED_SCHEMAS.items():
        actual_cols = get_columns(cursor, table)
        missing = [c for c in expected_cols if c not in actual_cols]
        extra = [c for c in actual_cols if c not in expected_cols]
        schema_results.append([table, "OK" if not missing else "FAIL", missing, extra])

    print(
        tabulate(
            schema_results,
            headers=["Table", "Status", "Missing Columns", "Extra Columns"],
        )
    )

    print("\n=== VERIFYING ROW COUNTS ===")
    count_results = []
    for table in EXPECTED_SCHEMAS.keys():
        count_results.append([table, get_count(cursor, table)])
    print(tabulate(count_results, headers=["Table", "Row Count"]))

    print("\n=== VERIFYING SEASON COVERAGE (games table) ===")
    cursor.execute("SELECT DISTINCT season FROM games ORDER BY season;")
    seasons = [row[0] for row in cursor.fetchall()]
    print("Seasons found:", seasons)

    print("\n=== VERIFYING REFERENTIAL INTEGRITY ===")

    cursor.execute("""
        SELECT COUNT(*) FROM box_scores b
        LEFT JOIN players p ON b.player_id = p.player_id
        WHERE p.player_id IS NULL;
    """)
    missing_players = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*) FROM box_scores b
        LEFT JOIN teams t ON b.team_id = t.team_id
        WHERE t.team_id IS NULL;
    """)
    missing_teams = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*) FROM games g
        LEFT JOIN teams t1 ON g.home_team_id = t1.team_id
        LEFT JOIN teams t2 ON g.away_team_id = t2.team_id
        WHERE t1.team_id IS NULL OR t2.team_id IS NULL;
    """)
    missing_game_teams = cursor.fetchone()[0]

    integrity_results = [
        ["Missing players in box_scores", missing_players],
        ["Missing teams in box_scores", missing_teams],
        ["Missing teams in games", missing_game_teams],
    ]
    print(tabulate(integrity_results, headers=["Check", "Count"]))

    print("\n=== SUMMARY ===")
    if (
        all(r[1] == "OK" for r in schema_results)
        and missing_players == 0
        and missing_teams == 0
        and missing_game_teams == 0
    ):
        print("✔ ALL CHECKS PASSED — Your NBA pipeline is healthy.")
    else:
        print("⚠ Some checks failed — review the tables above.")

    conn.close()


if __name__ == "__main__":
    main()
