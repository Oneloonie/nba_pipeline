# ingest/load_boxscores.py

from nba_api.stats.endpoints import boxscoretraditionalv3
from sqlalchemy import create_engine, text
from requests.exceptions import ReadTimeout, ConnectionError
import pandas as pd
import time

engine = create_engine("sqlite:///nba.db", echo=False, future=True)


def season_string(year: int) -> str:
    return f"{year}-{str(year + 1)[-2:]}"


def pick(row: dict, *cols, default=0):
    """
    Try multiple possible column names (NBA API is inconsistent).
    Return the first non-null, non-empty value, else default.
    """
    for col in cols:
        if col in row and row[col] not in (None, ""):
            return row[col]
    return default


def fetch_boxscore(game_id: str, retries: int = 3, delay: float = 2.0):
    """
    Fetch box score for a single game_id with simple retry logic.
    """
    for attempt in range(1, retries + 1):
        try:
            bs = boxscoretraditionalv3.BoxScoreTraditionalV3(game_id=game_id)
            dfs = bs.get_data_frames()
            # dfs[0] = home_team_player_traditional
            # dfs[1] = away_team_player_traditional
            players_df = pd.concat(dfs[0:2], ignore_index=True)
            return players_df.to_dict(orient="records")
        except (ReadTimeout, ConnectionError) as e:
            print(
                f"  [WARN] Error fetching {game_id} (attempt {attempt}/{retries}): {e}"
            )
            if attempt < retries:
                time.sleep(delay * attempt)
            else:
                print(f"  [ERROR] Giving up on game {game_id}")
                return []
        except Exception as e:
            print(f"  [ERROR] Unexpected error for game {game_id}: {e}")
            return []


def load_boxscores():
    print("\n=== Loading Box Scores (2019–present) ===")

    with engine.begin() as conn:
        for year in range(2019, 2025):
            season = season_string(year)
            print(f"\n--- Loading box scores for {season} ---")

            game_ids = (
                conn.execute(
                    text("SELECT game_id FROM games WHERE season = :season"),
                    {"season": season},
                )
                .scalars()
                .all()
            )

            for game_id in game_ids:
                # Skip if this game already has box scores
                existing = conn.execute(
                    text("SELECT 1 FROM box_scores WHERE game_id = :game_id LIMIT 1"),
                    {"game_id": game_id},
                ).fetchone()

                if existing:
                    print(f"  [SKIP] Box scores already loaded for game {game_id}")
                    continue

                print(f"  [GAME] Loading box score for {game_id}")
                rows = fetch_boxscore(game_id)
                if not rows:
                    continue

                for row in rows:
                    # ✅ Normalize IDs to match players.player_id and teams.team_id
                    player_id = str(pick(row, "person_id", "personId", "PLAYER_ID"))
                    team_id = str(pick(row, "team_id", "teamId", "TEAM_ID"))

                    # If we somehow don't have IDs, skip the row
                    if not player_id or not team_id:
                        continue

                    minutes = pick(row, "minutes", "MIN", default="0")
                    points = pick(row, "points", "PTS")
                    rebounds = pick(row, "rebounds_total", "REB")
                    assists = pick(row, "assists", "AST")
                    steals = pick(row, "steals", "STL")
                    blocks = pick(row, "blocks", "BLK")
                    turnovers = pick(row, "turnovers", "TOV")
                    fouls = pick(row, "fouls_personal", "PF")

                    conn.execute(
                        text("""
                            INSERT INTO box_scores (
                                game_id,
                                player_id,
                                team_id,
                                minutes,
                                points,
                                rebounds,
                                assists,
                                steals,
                                blocks,
                                turnovers,
                                fouls
                            ) VALUES (
                                :game_id,
                                :player_id,
                                :team_id,
                                :minutes,
                                :points,
                                :rebounds,
                                :assists,
                                :steals,
                                :blocks,
                                :turnovers,
                                :fouls
                            )
                            """),
                        {
                            "game_id": game_id,
                            "player_id": player_id,
                            "team_id": team_id,
                            "minutes": minutes,
                            "points": points,
                            "rebounds": rebounds,
                            "assists": assists,
                            "steals": steals,
                            "blocks": blocks,
                            "turnovers": turnovers,
                            "fouls": fouls,
                        },
                    )

                # Be gentle with the API
                time.sleep(0.6)


if __name__ == "__main__":
    load_boxscores()
    print("\nDone loading box scores.")
