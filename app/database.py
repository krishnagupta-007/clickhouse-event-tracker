"""ClickHouse connection and schema initialization."""
import os
import clickhouse_connect

_client = None


def get_client():
    """Return a lazily initialized reusable ClickHouse client."""
    global _client
    if _client is None:
        _client = clickhouse_connect.get_client(
            host=os.getenv("CLICKHOUSE_HOST", "localhost"),
            port=int(os.getenv("CLICKHOUSE_PORT", "8123")),
            username=os.getenv("CLICKHOUSE_USER", "default"),
            password=os.getenv("CLICKHOUSE_PASSWORD", ""),
            database=os.getenv("CLICKHOUSE_DATABASE", "default"),
        )
    return _client


def init_db():
    get_client().command(
        """
        CREATE TABLE IF NOT EXISTS events (
            event_time DateTime64(3),
            event_type String,
            page String,
            user_id String
        )
        ENGINE = MergeTree
        ORDER BY (event_type, event_time)
        """
    )
