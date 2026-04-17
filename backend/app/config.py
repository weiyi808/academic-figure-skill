"""Application settings — personal-use local version."""

from functools import lru_cache
from pathlib import Path

from pydantic import AliasChoices, Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# backend/ and repo root (for .env resolution — independent of process cwd)
_BACKEND_ROOT = Path(__file__).resolve().parent.parent
_REPO_ROOT = _BACKEND_ROOT.parent


class Settings(BaseSettings):
    # App
    APP_NAME: str = "academic-figure-generator"
    DEBUG: bool = True
    SECRET_KEY: str = "local-dev-key"
    API_V1_PREFIX: str = "/api/v1"

    # SQLite
    DATABASE_PATH: str = str(_BACKEND_ROOT / "data" / "app.db")

    @property
    def DATABASE_URL(self) -> str:
        return f"sqlite+aiosqlite:///{self.DATABASE_PATH}"

    # Data directory (uploads, figures)
    DATA_DIR: str = str(_BACKEND_ROOT / "data")

    # Claude Agent SDK (subprocess reads these; CLAUDE_API_KEY is accepted as alias for the key)
    ANTHROPIC_API_KEY: str = Field(
        default="",
        validation_alias=AliasChoices("ANTHROPIC_API_KEY", "CLAUDE_API_KEY"),
    )
    # Optional: Anthropic-compatible API base (e.g. reverse proxy). Empty = default api.anthropic.com.
    ANTHROPIC_BASE_URL: str = ""

    # NanoBanana / Gemini image generation API
    NANOBANANA_API_KEY: str = ""
    NANOBANANA_API_BASE: str = "https://api.keepgo.icu"
    NANOBANANA_MODEL: str = "gemini-3-pro-image-preview"
    # openai_images = POST .../v1/images/generations (OpenAI-compatible body)
    # gemini_generate_content = POST .../v1beta/models/{model}:generateContent (Gemini REST)
    NANOBANANA_API_STYLE: str = "openai_images"
    # If True, append ?key=API_KEY to Gemini generateContent URL (official Google style).
    NANOBANANA_GEMINI_KEY_QUERY: bool = False
    # If True, httpx uses HTTP_PROXY/HTTPS_PROXY/ALL_PROXY from the environment.
    # Default False: avoids crashes when ALL_PROXY is socks://... (httpx needs httpx[socks] + socks5://).
    NANOBANANA_HTTP_TRUST_ENV: bool = False

    # CORS
    CORS_ORIGINS: list[str] = ["http://localhost:3000", "http://localhost:5173"]

    # Upload
    MAX_UPLOAD_SIZE_MB: int = 50

    @field_validator("API_V1_PREFIX")
    @classmethod
    def _normalize_api_prefix(cls, value: str) -> str:
        prefix = (value or "").strip()
        if not prefix:
            return "/api/v1"
        if not prefix.startswith("/"):
            prefix = f"/{prefix}"
        prefix = prefix.rstrip("/")
        return prefix or "/api/v1"

    model_config = SettingsConfigDict(
        # Absolute paths so keys load correctly no matter where uvicorn is started from.
        # Repo-root .env first; backend/.env overrides if both exist (later file wins).
        env_file=(
            str(_REPO_ROOT / ".env"),
            str(_BACKEND_ROOT / ".env"),
        ),
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
