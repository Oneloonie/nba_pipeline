import sqlite3
import time
import random

from nba_api.stats.endpoints import boxscoretraditionalv2, boxscoretraditionalv3

MAX_RETRIES = 5


def load_boxscores():
    conn = sqlite3.connect("nba.db")
    cur = conn.cursor()

    # Only load regular season (002) and playoffs (004)
    game_rows = cur.execute("""
        SELECT game_id, season
        FROM games
        WHERE season != '2019-20'
          AND (game_id LIKE '002%' OR game_id LIKE '004%')
        """).fetchall()

    print(f"Found {len(game_rows)} real games. Loading box scores...\n")

    for idx, (game_id, season) in enumerate(game_rows, start=1):
        print(f"[{idx}/{len(game_rows)}] Loading game {game_id} ({season})...")

        records = fetch_boxscore_hybrid(game_id, season)

        if records is None:
            print(f"  ❌ Skipping game {game_id} after repeated failures.")
            continue

        for record in records:
            insert_record(cur, record)

        time.sleep(random.uniform(1.0, 2.5))

    conn.commit()
    conn.close()
    print("\nBox scores loaded successfully.")


def fetch_boxscore_hybrid(game_id, season):
    """Use V2 for older seasons, V3 for newer seasons."""
    # V2 for 2020–21 and 2021–22
    if season in ("2020-21", "2021-22"):
        return fetch_boxscore_v2(game_id)

    # V3 for 2022–23 and newer
    return fetch_boxscore_v3(game_id)


def fetch_boxscore_v2(game_id):
    """Fetch box score using V2 endpoint."""
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            data = boxscoretraditionalv2.BoxScoreTraditionalV2(
                game_id=game_id
            ).get_dict()

            result = data["resultSets"][0]
            headers = result["headers"]
            rows = result["rowSet"]

            return [dict(zip(headers, row)) for row in rows]

        except Exception as e:
            print(f"  ⚠️ V2 attempt {attempt}/{MAX_RETRIES} failed for {game_id}: {e}")
            time.sleep((2**attempt) + random.uniform(0.5, 1.5))

    return None


def fetch_boxscore_v3(game_id):
    """Fetch box score using V3 endpoint."""
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            data = boxscoretraditionalv3.BoxScoreTraditionalV3(
                game_id=game_id
            ).get_dict()

            raw = data.get("boxScoreTraditional", None)
            if raw is None:
                return None

            # CASE A — list of dicts
            if isinstance(raw, list) and len(raw) > 0 and isinstance(raw[0], dict):
                return raw

            # CASE B — dict with headers + rowSet
            if isinstance(raw, dict) and "headers" in raw and "rowSet" in raw:
                headers = raw["headers"]
                return [dict(zip(headers, row)) for row in raw["rowSet"]]

            # CASE C — dict with tables
            if isinstance(raw, dict) and "tables" in raw:
                table = raw["tables"][0]
                headers = table["headers"]
                return [dict(zip(headers, row)) for row in table["rowSet"]]

            print(f"  ❌ Unexpected V3 format for game {game_id}: {type(raw)}")
            return None

        except Exception as e:
            print(f"  ⚠️ V3 attempt {attempt}/{MAX_RETRIES} failed for {game_id}: {e}")
            time.sleep((2**attempt) + random.uniform(0.5, 1.5))

    return None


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
                str(record.get("GAME_ID") or record.get("gameId") or ""),
                str(record.get("PLAYER_ID") or record.get("playerId") or ""),
                str(record.get("TEAM_ID") or record.get("teamId") or ""),
                record.get("MIN", record.get("min", "0")),
                record.get("PTS", record.get("pts", 0)),
                record.get("REB", record.get("reb", 0)),
                record.get("AST", record.get("ast", 0)),
                record.get("STL", record.get("stl", 0)),
                record.get("BLK", record.get("blk", 0)),
                record.get("TOV", record.get("turnovers", 0)),
                record.get("PF", record.get("pf", 0)),
            ),
        )
    except Exception as e:
        print(f"    ⚠️ Insert error: {e}")


if __name__ == "__main__":
    load_boxscores()
