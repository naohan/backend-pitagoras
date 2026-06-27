from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    database_url: str = "mysql+pymysql://pitagoras:pitagoras@localhost:3306/pitagoras"
    api_title: str = "Pitágoras API"
    api_version: str = "0.1.0"

    # Auth / JWT
    jwt_secret_key: str = "change-me-in-production"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 60 * 24

    # RAG / ChromaDB
    chroma_persist_directory: str = "./data/chroma"
    chroma_collection_name: str = "pitagoras_knowledge"
    embedding_model: str = "all-MiniLM-L6-v2"
    rag_chunk_size: int = 800
    rag_chunk_overlap: int = 120

    # LLM / Tutor
    llm_provider: str = "openai"
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.0-flash"
    tutor_rag_top_k: int = 5

    # CORS (Flutter web, etc.). Orígenes extra separados por coma.
    cors_origins: str = ""


settings = Settings()


def cors_origin_list() -> list[str]:
    if not settings.cors_origins.strip():
        return []
    return [o.strip() for o in settings.cors_origins.split(",") if o.strip()]
