"""Solar API (Upstage) 래퍼. OpenAI SDK를 base_url만 바꿔 재사용.

환경 변수는 `config.settings` 통해 로드 (`.env` 자동 인식).
"""
from __future__ import annotations
from openai import OpenAI

from config import settings


def get_client() -> OpenAI:
    return OpenAI(api_key=settings.solar_api_key, base_url=settings.solar_base_url)


def chat(system_prompt: str, user_input: str, *, temperature: float = 0.3) -> str:
    """단일 턴 호출. 기획 문서는 일관성이 중요해 temperature 낮게."""
    client = get_client()
    response = client.chat.completions.create(
        model=settings.solar_model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_input},
        ],
        temperature=temperature,
    )
    return response.choices[0].message.content or ""
