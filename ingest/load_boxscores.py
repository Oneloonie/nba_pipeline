import sqlite3
import time
import random
from nba_api.stats.endpoints import boxscoretraditionalv3

MAX_RETRIES = 5


def load_boxscores():
    conn = sqlite3.connect("nba.db")
    cur = conn.cursor()

    # Only load seasons where V3 box scores are complete
    game_ids = [
        row[0]
        for row in cur.execute(
            "SELECT game_id FROM games WHERE season != '2019-20'"
        ).fetchall()
    ]

    print(
        f"Found {len(game_ids)} valid games (2020–21 and newer). Loading box scores...\n"
    )

    for idx, game_id in enumerate(game_ids, start=1):
        print(f"[{idx}/{len(game_ids)}] Loading game {game_id}...")

        records = fetch_boxscore_with_retry(game_id)

        if records is None:
            print(f"  ❌ Skipping game {game_id} after repeated failures.")
            continue

        for record in records:
            insert_record(cur, record)

        # Delay between games to avoid rate limiting
        time.sleep(random.uniform(1.0, 2.5))

    conn.commit()
    conn.close()
    print("\nBox scores loaded successfully.")


def fetch_boxscore_with_retry(game_id):
    """Fetch box score with retry, backoff, and jitter."""
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            # IMPORTANT: No session, no timeout — your version does not support them
            data = boxscoretraditionalv3.BoxScoreTraditionalV3(
                game_id=game_id
            ).get_dict()

            raw = data.get("boxScoreTraditional", None)
            if raw is None:
                return None

            # CASE A — list of dicts
            if isinstance(raw, list) and len(raw) > 0 and isinstance(raw[0], dict):
                return raw

            # CASE B — list containing dict
            if isinstance(raw, list) and len(raw) > 0 and isinstance(raw[0], dict):
                raw = raw[0]

            # CASE C — dict with headers + rowSet
            if isinstance(raw, dict) and "headers" in raw and "rowSet" in raw:
                headers = raw["headers"]
                return [dict(zip(headers, row)) for row in raw["rowSet"]]

            # CASE D — dict with tables
            if isinstance(raw, dict) and "tables" in raw:
                table = raw["tables"][0]
                headers = table["headers"]
                return [dict(zip(headers, row)) for row in table["rowSet"]]

            print(f"  ❌ Unexpected format for game {game_id}: {type(raw)}")
            return None

        except Exception as e:
            print(f"  ⚠️ Attempt {attempt}/{MAX_RETRIES} failed for {game_id}: {e}")

            # Exponential backoff + jitter
            sleep_time = (2**attempt) + random.uniform(0.5, 1.5)
            time.sleep(sleep_time)

    return None  # All retries failed


def insert_record(cur, record):
    """Insert a single box score record into the database."""
    try:
        cur.execute(
            """
            INSERT INTO box_scores (
                game_id, player_id, team_id, minutes,
                points, rebounds, assists, steals, blocks,
                turnovers, fouls
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
            (
                str(record.get("gameId", "")),
                str(record.get("playerId", "")),
                str(record.get("teamId", "")),
                record.get("min", "0"),
                record.get("pts", 0),
                record.get("reb", 0),
                record.get("ast", 0),
                record.get("stl", 0),
                record.get("blk", 0),
                record.get("turnovers", 0),
                record.get("pf", 0),
            ),
        )
    except Exception as e:
        print(f"    ⚠️ Insert error: {e}")


if __name__ == "__main__":
    load_boxscores()
