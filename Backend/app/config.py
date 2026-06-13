from pathlib import Path
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    openai_api_key: str | None = Field(default=None, alias="OPENAI_API_KEY")
    openai_model: str = Field(default="gemini-2.5-flash", alias="OPENAI_MODEL")
    min_confidence: float = Field(default=0.23, alias="MIN_CONFIDENCE")
    max_context_items: int = Field(default=3, alias="MAX_CONTEXT_ITEMS")
    app_name: str = Field(default="Delta AI Assistant Backend", alias="APP_NAME")
    data_path: str = Field(default=str(BASE_DIR / "data" / "delta_ai_rag_ready.jsonl"), alias="DATA_PATH")
    enable_openai_generation: bool = Field(default=True, alias="ENABLE_OPENAI_GENERATION")

    model_config = SettingsConfigDict(env_file=BASE_DIR / ".env", env_file_encoding="utf-8", extra="ignore")


settings = Settings()