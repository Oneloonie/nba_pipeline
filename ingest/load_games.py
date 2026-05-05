from nba_api.stats.endpoints import leaguegamefinder
import sqlite3

SEASONS = ["2019-20", "2020-21", "2021-22", "2022-23", "2023-24", "2024-25"]


def load_games():
    conn = sqlite3.connect("nba.db")
    cur = conn.cursor()

    for season in SEASONS:
        df = leaguegamefinder.LeagueGameFinder(
            season_nullable=season
        ).get_data_frames()[0]

        grouped = df.groupby("GAME_ID")

        for game_id, group in grouped:
            if len(group) != 2:
                continue

            row1 = group.iloc[0]
            row2 = group.iloc[1]

            # Determine home/away using MATCHUP
            if "@" in row1["MATCHUP"]:
                away = row1
                home = row2
            else:
                home = row1
                away = row2

            cur.execute(
                """
                INSERT OR REPLACE INTO games (
                    game_id, season, game_date, home_team_id, away_team_id
                ) VALUES (?, ?, ?, ?, ?)
            """,
                (game_id, season, home["GAME_DATE"], home["TEAM_ID"], away["TEAM_ID"]),
            )

    conn.commit()
    conn.close()
    print("Games loaded successfully.")


if __name__ == "__main__":
    load_games()
