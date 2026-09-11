from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    llm_provider: str = "mock"
    openai_api_key: str | None = None
    openai_base_url: str | None = None
    llm_model: str = "qwen-plus"
    llm_planner_model: str | None = None
    rag_collection: str = "metro_knowledge"
    rag_top_k: int = 4
    rag_relevance_threshold: float = 0.12
    rag_chunk_size: int = 600
    rag_chunk_overlap: int = 80
    max_agent_iterations: int = 4
    debug: bool = False
    model_config = SettingsConfigDict(env_file=".env", env_prefix="", extra="ignore", case_sensitive=False)

@lru_cache
def get_settings() -> Settings:
    return Settings()
