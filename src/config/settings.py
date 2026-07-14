"""Application settings loaded from environment variables."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


load_dotenv()


@dataclass(frozen=True)
class AppSettings:
    """Runtime settings for the dashboard."""

    app_name: str = "Volopay Customer Intelligence"
    data_dir: Path = Path("data")
    openai_api_key: str | None = os.getenv("OPENAI_API_KEY") or None
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    enable_openai: bool = bool(os.getenv("OPENAI_API_KEY"))


settings = AppSettings()
