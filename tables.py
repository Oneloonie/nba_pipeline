# tables.py

from sqlalchemy import (
    create_engine,
    MetaData,
    Table,
    Column,
    Integer,
    String,
    Float,
    Date,
    DateTime,
    Boolean,
    PrimaryKeyConstraint,
    UniqueConstraint,
)
from datetime import datetime

# -------------------------------------------------------------------
# Engine & metadata
# -------------------------------------------------------------------

engine = create_engine("sqlite:///nba.db", echo=False, future=True)
metadata = MetaData()

# -------------------------------------------------------------------
# 1. teams  (aligned with nba_api.stats.static.teams)
# -------------------------------------------------------------------

teams = Table(
    "teams",
    metadata,
    Column("team_id", Integer, primary_key=True),
    Column("name", String, nullable=False),
    Column("city", String, nullable=False),
    Column("abbreviation", String, nullable=False),
    Column("conference", String, nullable=True),
    Column("division", String, nullable=True),
    UniqueConstraint("abbreviation", name="uq_teams_abbreviation"),
)

# -------------------------------------------------------------------
# 2. players  (aligned with commonallplayers)
# -------------------------------------------------------------------

players = Table(
    "players",
    metadata,
    Column("player_id", Integer, primary_key=True),
    Column("first_name", String, nullable=False),
    Column("last_name", String, nullable=False),
    Column("position", String, nullable=True),
    Column("height", String, nullable=True),
    Column("weight", String, nullable=True),
    Column("experience", String, nullable=True),
    Column("current_team_id", Integer, nullable=True),
)

# -------------------------------------------------------------------
# 3. rosters  (aligned with commonteamroster)
# -------------------------------------------------------------------

rosters = Table(
    "rosters",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("team_id", Integer, nullable=False),
    Column("player_id", Integer, nullable=False),
    Column("season", String, nullable=False),  # e.g. "2023-24"
    UniqueConstraint(
        "team_id", "player_id", "season", name="uq_rosters_team_player_season"
    ),
)

# -------------------------------------------------------------------
# 4. games  (aligned with leaguegamefinder)
# -------------------------------------------------------------------

games = Table(
    "games",
    metadata,
    Column("game_id", String, primary_key=True),  # NBA game IDs are strings
    Column("season", String, nullable=False),  # e.g. "2023-24"
    Column("game_date", Date, nullable=False),
    Column("home_team_id", Integer, nullable=False),
    Column("away_team_id", Integer, nullable=False),
    Column("home_score", Integer, nullable=True),
    Column("away_score", Integer, nullable=True),
    Column("status", String, nullable=True),  # "Final", "Scheduled", etc.
)

# -------------------------------------------------------------------
# 5. box_scores  (aligned with boxscoretraditionalv2)
# -------------------------------------------------------------------

box_scores = Table(
    "box_scores",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("game_id", String, nullable=False),
    Column("team_id", Integer, nullable=False),
    Column("player_id", Integer, nullable=False),
    Column("minutes", String, nullable=True),  # NBA API uses "MM:SS"
    Column("points", Integer, nullable=True),
    Column("rebounds", Integer, nullable=True),
    Column("assists", Integer, nullable=True),
    Column("steals", Integer, nullable=True),
    Column("blocks", Integer, nullable=True),
    Column("turnovers", Integer, nullable=True),
    Column("fg_pct", Float, nullable=True),
    Column("three_pct", Float, nullable=True),
    Column("ft_pct", Float, nullable=True),
    UniqueConstraint("game_id", "player_id", name="uq_box_scores_game_player"),
)

# -------------------------------------------------------------------
# 6. player_game_logs  (aligned with playergamelog)
# -------------------------------------------------------------------

player_game_logs = Table(
    "player_game_logs",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("player_id", Integer, nullable=False),
    Column("game_id", String, nullable=False),
    Column("season", String, nullable=False),
    Column("points", Integer, nullable=True),
    Column("rebounds", Integer, nullable=True),
    Column("assists", Integer, nullable=True),
    Column("steals", Integer, nullable=True),
    Column("blocks", Integer, nullable=True),
    Column("turnovers", Integer, nullable=True),
    Column("minutes", String, nullable=True),
    Column("fg_pct", Float, nullable=True),
    Column("three_pct", Float, nullable=True),
    Column("ft_pct", Float, nullable=True),
    UniqueConstraint("player_id", "game_id", name="uq_player_game_logs_player_game"),
)

# -------------------------------------------------------------------
# 7. team_advanced_stats  (aligned with leaguedashteamstats)
# -------------------------------------------------------------------

team_advanced_stats = Table(
    "team_advanced_stats",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("team_id", Integer, nullable=False),
    Column("season", String, nullable=False),
    Column("offensive_rating", Float, nullable=True),
    Column("defensive_rating", Float, nullable=True),
    Column("net_rating", Float, nullable=True),
    Column("pace", Float, nullable=True),
    Column("ts_pct", Float, nullable=True),
    Column("efg_pct", Float, nullable=True),
    UniqueConstraint("team_id", "season", name="uq_team_advanced_stats_team_season"),
)

# -------------------------------------------------------------------
# 8. player_advanced_stats  (aligned with leaguedashplayerstats)
# -------------------------------------------------------------------

player_advanced_stats = Table(
    "player_advanced_stats",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("player_id", Integer, nullable=False),
    Column("season", String, nullable=False),
    Column("usage_pct", Float, nullable=True),
    Column("ts_pct", Float, nullable=True),
    Column("efg_pct", Float, nullable=True),
    Column("pace", Float, nullable=True),
    Column("offensive_rating", Float, nullable=True),
    Column("defensive_rating", Float, nullable=True),
    UniqueConstraint(
        "player_id", "season", name="uq_player_advanced_stats_player_season"
    ),
)

# -------------------------------------------------------------------
# 9. season_team_stats  (season totals)
# -------------------------------------------------------------------

season_team_stats = Table(
    "season_team_stats",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("team_id", Integer, nullable=False),
    Column("season", String, nullable=False),
    Column("wins", Integer, nullable=True),
    Column("losses", Integer, nullable=True),
    Column("win_pct", Float, nullable=True),
    Column("conference_rank", Integer, nullable=True),
    UniqueConstraint("team_id", "season", name="uq_season_team_stats_team_season"),
)

# -------------------------------------------------------------------
# 10. season_player_stats  (season totals)
# -------------------------------------------------------------------

season_player_stats = Table(
    "season_player_stats",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("player_id", Integer, nullable=False),
    Column("season", String, nullable=False),
    Column("points", Float, nullable=True),
    Column("rebounds", Float, nullable=True),
    Column("assists", Float, nullable=True),
    Column("steals", Float, nullable=True),
    Column("blocks", Float, nullable=True),
    Column("turnovers", Float, nullable=True),
    Column("fg_pct", Float, nullable=True),
    Column("three_pct", Float, nullable=True),
    Column("ft_pct", Float, nullable=True),
    UniqueConstraint(
        "player_id", "season", name="uq_season_player_stats_player_season"
    ),
)

# -------------------------------------------------------------------
# 11. update_log  (for incremental loads)
# -------------------------------------------------------------------

update_log = Table(
    "update_log",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("update_date", Date, nullable=False),
    Column("games_processed", Integer, nullable=False, default=0),
    Column("status", String, nullable=False),  # "success", "error"
    Column("created_at", DateTime, nullable=False, default=datetime.utcnow),
)

# -------------------------------------------------------------------
# 12. metadata  (key-value store for global settings)
# -------------------------------------------------------------------

metadata_table = Table(
    "metadata",
    metadata,
    Column("key", String, primary_key=True),
    Column("value", String, nullable=False),
)

# -------------------------------------------------------------------
# Create all tables and insert small sample rows
# -------------------------------------------------------------------


def create_tables():
    metadata.create_all(engine)


def seed_sample_data():
    """Insert minimal sample rows so you can inspect structure in SQLite.
    Real data will come from ingestion scripts later.
    """
    from sqlalchemy import insert
    from datetime import date

    with engine.begin() as conn:
        # teams
        conn.execute(
            insert(teams),
            [
                {
                    "team_id": 1610612737,
                    "name": "Atlanta Hawks",
                    "city": "Atlanta",
                    "abbreviation": "ATL",
                    "conference": "East",
                    "division": "Southeast",
                },
                {
                    "team_id": 1610612747,
                    "name": "Los Angeles Lakers",
                    "city": "Los Angeles",
                    "abbreviation": "LAL",
                    "conference": "West",
                    "division": "Pacific",
                },
            ],
        )

        # players
        conn.execute(
            insert(players),
            [
                {
                    "player_id": 2544,
                    "first_name": "LeBron",
                    "last_name": "James",
                    "position": "F",
                    "height": "6-9",
                    "weight": "250",
                    "experience": "21",
                    "current_team_id": 1610612747,
                },
                {
                    "player_id": 203507,
                    "first_name": "Giannis",
                    "last_name": "Antetokounmpo",
                    "position": "F",
                    "height": "6-11",
                    "weight": "242",
                    "experience": "11",
                    "current_team_id": None,
                },
            ],
        )

        # rosters
        conn.execute(
            insert(rosters),
            [
                {
                    "team_id": 1610612747,
                    "player_id": 2544,
                    "season": "2023-24",
                }
            ],
        )

        # games
        conn.execute(
            insert(games),
            [
                {
                    "game_id": "0022300001",
                    "season": "2023-24",
                    "game_date": date(2023, 10, 24),
                    "home_team_id": 1610612747,
                    "away_team_id": 1610612737,
                    "home_score": 110,
                    "away_score": 102,
                    "status": "Final",
                }
            ],
        )

        # box_scores
        conn.execute(
            insert(box_scores),
            [
                {
                    "game_id": "0022300001",
                    "team_id": 1610612747,
                    "player_id": 2544,
                    "minutes": "35:12",
                    "points": 28,
                    "rebounds": 8,
                    "assists": 9,
                    "steals": 1,
                    "blocks": 1,
                    "turnovers": 3,
                    "fg_pct": 0.52,
                    "three_pct": 0.38,
                    "ft_pct": 0.80,
                }
            ],
        )

        # player_game_logs
        conn.execute(
            insert(player_game_logs),
            [
                {
                    "player_id": 2544,
                    "game_id": "0022300001",
                    "season": "2023-24",
                    "points": 28,
                    "rebounds": 8,
                    "assists": 9,
                    "steals": 1,
                    "blocks": 1,
                    "turnovers": 3,
                    "minutes": "35:12",
                    "fg_pct": 0.52,
                    "three_pct": 0.38,
                    "ft_pct": 0.80,
                }
            ],
        )

        # team_advanced_stats
        conn.execute(
            insert(team_advanced_stats),
            [
                {
                    "team_id": 1610612747,
                    "season": "2023-24",
                    "offensive_rating": 115.2,
                    "defensive_rating": 111.8,
                    "net_rating": 3.4,
                    "pace": 99.5,
                    "ts_pct": 0.585,
                    "efg_pct": 0.545,
                }
            ],
        )

        # player_advanced_stats
        conn.execute(
            insert(player_advanced_stats),
            [
                {
                    "player_id": 2544,
                    "season": "2023-24",
                    "usage_pct": 30.5,
                    "ts_pct": 0.610,
                    "efg_pct": 0.570,
                    "pace": 99.5,
                    "offensive_rating": 118.0,
                    "defensive_rating": 110.0,
                }
            ],
        )

        # season_team_stats
        conn.execute(
            insert(season_team_stats),
            [
                {
                    "team_id": 1610612747,
                    "season": "2023-24",
                    "wins": 48,
                    "losses": 34,
                    "win_pct": 48 / 82,
                    "conference_rank": 4,
                }
            ],
        )

        # season_player_stats
        conn.execute(
            insert(season_player_stats),
            [
                {
                    "player_id": 2544,
                    "season": "2023-24",
                    "points": 27.5,
                    "rebounds": 8.2,
                    "assists": 8.0,
                    "steals": 1.1,
                    "blocks": 0.8,
                    "turnovers": 3.5,
                    "fg_pct": 0.52,
                    "three_pct": 0.38,
                    "ft_pct": 0.78,
                }
            ],
        )

        # update_log
        conn.execute(
            insert(update_log),
            [
                {
                    "update_date": date(2024, 4, 14),
                    "games_processed": 1,
                    "status": "success",
                    "created_at": datetime.utcnow(),
                }
            ],
        )

        # metadata
        conn.execute(
            insert(metadata_table),
            [
                {
                    "key": "last_full_season_loaded",
                    "value": "2023-24",
                }
            ],
        )


if __name__ == "__main__":
    create_tables()
    seed_sample_data()
    print("✅ nba.db created and sample data inserted.")
