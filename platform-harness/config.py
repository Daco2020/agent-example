"""애플리케이션 설정 — pydantic-settings 기반.

`.env` 파일과 환경 변수에서 자동 로드. 어디서든 `from config import settings`로 사용.
"""
from __future__ import annotations
from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Solar API (Upstage)
    solar_api_key: str = Field(..., description="Upstage 콘솔에서 발급")
    solar_base_url: str = "https://api.upstage.ai/v1"
    solar_model: str = "solar-pro2"

    # Server
    frontend_origin: str = "http://localhost:3000"
    log_level: str = "INFO"
    dev_mode: bool = True


@lru_cache
def get_settings() -> Settings:
    """캐시된 싱글톤 — 매 호출마다 .env 재파싱하지 않음."""
    return Settings()  # type: ignore[call-arg]


settings = get_settings()
