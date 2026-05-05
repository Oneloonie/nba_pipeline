from nba_api.stats.static import teams
import sqlite3


def load_teams():
    conn = sqlite3.connect("nba.db")
    cur = conn.cursor()

    nba_teams = teams.get_teams()

    for t in nba_teams:
        cur.execute(
            """
            INSERT OR REPLACE INTO teams (
                team_id, full_name, abbreviation, nickname, city, state, year_founded
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
            (
                t["id"],
                t["full_name"],
                t["abbreviation"],
                t["nickname"],
                t["city"],
                t["state"],
                t["year_founded"],
            ),
        )

    conn.commit()
    conn.close()
    print("Teams loaded successfully.")


if __name__ == "__main__":
    load_teams()
