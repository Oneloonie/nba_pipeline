# ingest/load_games.py

from nba_api.stats.endpoints import leaguegamefinder
from sqlalchemy import create_engine, text
import time

engine = create_engine("sqlite:///nba.db", echo=False, future=True)


def season_string(year: int) -> str:
    return f"{year}-{str(year + 1)[-2:]}"


def parse_matchup(matchup: str):
    """
    MATCHUP examples:
      'LAL vs BOS'  → LAL home, BOS away
      'LAL @ BOS'   → BOS home, LAL away
    """
    parts = matchup.split(" ")
    team1 = parts[0]
    symbol = parts[1]
    team2 = parts[2]

    if symbol == "vs":
        return team1, team2  # home, away
    else:
        return team2, team1  # home, away


def load_games():
    print("\n=== Loading Games (2019–present) ===")

    with engine.begin() as conn:
        for year in range(2019, 2025):
            season = season_string(year)
            print(f"\n--- Loading games for {season} ---")

            try:
                finder = leaguegamefinder.LeagueGameFinder(season_nullable=season)
                df = finder.get_data_frames()[0]
            except Exception as e:
                print(f"Failed to load season {season}: {e}")
                time.sleep(1)
                continue

            for _, row in df.iterrows():
                home_abbr, away_abbr = parse_matchup(row["MATCHUP"])

                # Convert team abbreviations → team_id
                home_team_id = conn.execute(
                    text("SELECT team_id FROM teams WHERE abbreviation = :abbr"),
                    {"abbr": home_abbr},
                ).scalar()

                away_team_id = conn.execute(
                    text("SELECT team_id FROM teams WHERE abbreviation = :abbr"),
                    {"abbr": away_abbr},
                ).scalar()

                conn.execute(
                    text("""
                        INSERT OR IGNORE INTO games (
                            game_id, season, game_date, home_team_id, away_team_id
                        ) VALUES (
                            :game_id, :season, :game_date, :home_team_id, :away_team_id
                        )
                    """),
                    {
                        "game_id": row["GAME_ID"],
                        "season": season,
                        "game_date": row["GAME_DATE"],
                        "home_team_id": home_team_id,
                        "away_team_id": away_team_id,
                    },
                )

            print(f"Completed {season}.")
            time.sleep(0.6)

    print("\nAll games loaded successfully.\n")


if __name__ == "__main__":
    load_games()
