from nba_api.stats.endpoints import commonallplayers
import sqlite3


def load_players():
    conn = sqlite3.connect("nba.db")
    cur = conn.cursor()

    df = commonallplayers.CommonAllPlayers(is_only_current_season=0).get_data_frames()[
        0
    ]

    for _, row in df.iterrows():
        full_name = row["DISPLAY_FIRST_LAST"]
        parts = full_name.split(" ", 1)
        first_name = parts[0]
        last_name = parts[1] if len(parts) > 1 else ""

        cur.execute(
            """
            INSERT OR REPLACE INTO players (
                player_id, first_name, last_name, full_name, is_active
            ) VALUES (?, ?, ?, ?, ?)
        """,
            (
                row["PERSON_ID"],
                first_name,
                last_name,
                full_name,
                1 if row["ROSTERSTATUS"] == 1 else 0,
            ),
        )

    conn.commit()
    conn.close()
    print("Players loaded successfully.")


if __name__ == "__main__":
    load_players()
