from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    port: int = 8000
    host: str = "0.0.0.0"
    max_upload_mb: int = 25

    sarvam_api_key: str = ""
    sarvam_stt_model: str = "saaras:v4"
    sarvam_tts_model: str = "bulbul:v3"

    xai_api_key: str = ""
    xai_stt_model: str = "grok-voice-transcribe-2.0"

    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash"

    wispr_api_key: str = ""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def sarvam_configured(self) -> bool:
        return bool(self.sarvam_api_key.strip())

    @property
    def xai_configured(self) -> bool:
        return bool(self.xai_api_key.strip())

    @property
    def gemini_configured(self) -> bool:
        return bool(self.gemini_api_key.strip())

    @property
    def wispr_configured(self) -> bool:
        return bool(self.wispr_api_key.strip())

settings = Settings()

