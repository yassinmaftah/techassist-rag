from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str
    pdf_path: str
    chunk_size: int
    chunk_overlap: int
    top_k: int
    embedding_model: str
    parent_min_size: int
    parent_max_size: int
    semantic_threshold: float
    chroma_path: str
    chroma_collection: str
    parent_store_path: str
    groq_api_key: str
    groq_model: str
    postgres_db: str
    postgres_user: str
    postgres_password: str
    database_url: str
    jwt_secret: str
    jwt_algorithm: str
    jwt_expire_minutes: int
    chroma_host: str | None = None
    chroma_port: int = 8000

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8"
    )


settings = Settings()