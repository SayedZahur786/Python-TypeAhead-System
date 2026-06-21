from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_path: str = "data/typeahead.db"
    csv_path: str = "data/search_queries.csv"
    cache_ttl_seconds: int = 300
    cache_virtual_nodes: int = 150
    cache_node_count: int = 3
    batch_flush_interval_seconds: float = 10.0
    batch_flush_max_updates: int = 100
    trending_decay_factor: float = 0.8
    trending_decay_interval_seconds: float = 60.0
    trending_count_weight: float = 0.7
    trending_recent_weight: float = 0.3


settings = Settings()
