# ingest/load_players.py

from nba_api.stats.endpoints import commonallplayers
from sqlalchemy import create_engine, text

engine = create_engine("sqlite:///nba.db", echo=False, future=True)


def load_players():
    print("\n=== Loading Players (NBA API) ===")

    df = commonallplayers.CommonAllPlayers(is_only_current_season=0).get_data_frames()[
        0
    ]

    print(f"Fetched {len(df)} players from API")

    with engine.begin() as conn:
        for _, row in df.iterrows():
            player_id = str(row["PERSON_ID"])
            full_name = row["DISPLAY_FIRST_LAST"]
            is_active = 1 if row["GAMES_PLAYED_FLAG"] == "Y" else 0

            parts = full_name.split(" ", 1)
            first_name = parts[0]
            last_name = parts[1] if len(parts) > 1 else ""

            conn.execute(
                text("""
                    INSERT OR REPLACE INTO players (
                        player_id,
                        first_name,
                        last_name,
                        full_name,
                        is_active
                    ) VALUES (
                        :player_id,
                        :first_name,
                        :last_name,
                        :full_name,
                        :is_active
                    )
                """),
                {
                    "player_id": player_id,
                    "first_name": first_name,
                    "last_name": last_name,
                    "full_name": full_name,
                    "is_active": is_active,
                },
            )

    print("Done loading players.")


if __name__ == "__main__":
    load_players()
