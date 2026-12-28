"""DuckDB analytical warehouse setup and synthetic AdTech data seeding."""

from __future__ import annotations

from pathlib import Path

import duckdb


DEFAULT_DB_PATH = Path(__file__).resolve().parent.parent / "data" / "analytics.duckdb"


def get_connection(db_path: str | Path = ":memory:") -> duckdb.DuckDBPyConnection:
    """Create a DuckDB connection and ensure tables are seeded."""
    if db_path != ":memory:":
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    conn = duckdb.connect(str(db_path))
    seed_database(conn)
    return conn


def seed_database(conn: duckdb.DuckDBPyConnection) -> None:
    """Create and populate agencies, campaigns, and daily_metrics tables if empty."""
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS agencies (
            agency_id INTEGER PRIMARY KEY,
            agency_name VARCHAR NOT NULL,
            region VARCHAR NOT NULL,
            tier VARCHAR NOT NULL
        );

        CREATE TABLE IF NOT EXISTS campaigns (
            campaign_id INTEGER PRIMARY KEY,
            agency_id INTEGER NOT NULL,
            campaign_name VARCHAR NOT NULL,
            channel VARCHAR NOT NULL,
            status VARCHAR NOT NULL
        );

        CREATE TABLE IF NOT EXISTS daily_metrics (
            metric_date DATE NOT NULL,
            campaign_id INTEGER NOT NULL,
            impressions INTEGER NOT NULL,
            clicks INTEGER NOT NULL,
            conversions INTEGER NOT NULL,
            spend_usd DOUBLE NOT NULL,
            revenue_usd DOUBLE NOT NULL
        );
        """
    )

    existing = conn.execute("SELECT COUNT(*) FROM agencies").fetchone()[0]
    if existing > 0:
        return

    conn.execute(
        """
        INSERT INTO agencies VALUES
            (1, 'Apex Media Group', 'North America', 'Enterprise'),
            (2, 'Horizon Digital', 'EMEA', 'Enterprise'),
            (3, 'Pulse Performance', 'APAC', 'Growth'),
            (4, 'Vanguard Ads', 'North America', 'Growth');

        INSERT INTO campaigns VALUES
            (101, 1, 'YouTube Brand Lift Q4', 'YouTube', 'Active'),
            (102, 1, 'Search High Intent', 'Search', 'Active'),
            (103, 2, 'EMEA Video Reach', 'YouTube', 'Active'),
            (104, 3, 'APAC App Installs', 'Display', 'Paused'),
            (105, 4, 'Shopping Peak Season', 'Shopping', 'Active');

        INSERT INTO daily_metrics VALUES
            ('2026-12-01', 101, 120000, 4800, 320, 4500.00, 18900.00),
            ('2026-12-02', 101, 135000, 5400, 360, 4900.00, 21200.00),
            ('2026-12-01', 102, 85000, 6800, 510, 3800.00, 19500.00),
            ('2026-12-02', 102, 92000, 7360, 590, 4100.00, 22800.00),
            ('2026-12-01', 103, 210000, 6300, 290, 6200.00, 16800.00),
            ('2026-12-02', 103, 198000, 5940, 275, 5900.00, 15900.00),
            ('2026-12-01', 104, 64000, 1280, 75, 1900.00, 3400.00),
            ('2026-12-01', 105, 110000, 5500, 490, 5100.00, 25500.00),
            ('2026-12-02', 105, 125000, 6500, 580, 5600.00, 29800.00);
        """
    )
