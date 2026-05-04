# ingest/load_teams.py

from nba_api.stats.static import teams
from sqlalchemy import create_engine, text

engine = create_engine("sqlite:///nba.db", echo=False, future=True)


def load_teams():
    print("\n=== Loading Teams ===")

    all_teams = teams.get_teams()

    with engine.begin() as conn:
        for t in all_teams:
            conn.execute(
                text("""
                    INSERT OR IGNORE INTO teams (team_id, full_name, abbreviation, nickname, city, state, year_founded)
                    VALUES (:team_id, :full_name, :abbreviation, :nickname, :city, :state, :year_founded)
                """),
                {
                    "team_id": t["id"],
                    "full_name": t["full_name"],
                    "abbreviation": t["abbreviation"],
                    "nickname": t["nickname"],
                    "city": t["city"],
                    "state": t["state"],
                    "year_founded": t["year_founded"],
                },
            )

    print("Teams loaded successfully.\n")


if __name__ == "__main__":
    load_teams()
