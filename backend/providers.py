"""HTTP clients for xAI, Sarvam AI, Google Gemini, and Wispr Flow APIs."""

from typing import Optional
import httpx

from backend.config import settings


class ProviderError(Exception):
    """Raised when an external AI provider returns an error or is unconfigured."""

    def __init__(self, provider: str, message: str, status_code: int = 502):
        self.provider = provider
        self.message = message
        self.status_code = status_code
        super().__init__(f"{provider}: {message}")


async def transcribe_audio_xai(
    file_bytes: bytes,
    filename: str,
    content_type: str,
    language_code: Optional[str] = None,
) -> dict:
    """Transcribe a supported audio file with xAI Speech-to-Text REST API."""
    if not settings.xai_configured:
        raise ProviderError(
            "xAI Speech-to-Text",
            "XAI_API_KEY is not configured in the project .env file.",
            status_code=503,
        )

    # xAI documents BCP-47 base codes; translate common UI locales.
    language = None
    if language_code:
        language = language_code.split("-", 1)[0].lower()
        if language not in {"en", "hi"}:
            raise ProviderError(
                "xAI Speech-to-Text",
                f"The selected language ({language_code}) is not listed in xAI's supported languages. Select Hindi or English, or configure Sarvam for other languages.",
                status_code=422,
            )

    data = {"model": settings.xai_stt_model}
    if language:
        data["language"] = language
    files = {"file": (filename, file_bytes, content_type or "application/octet-stream")}
    headers = {"Authorization": f"Bearer {settings.xai_api_key}"}

    try:
        async with httpx.AsyncClient(timeout=180.0) as client:
            resp = await client.post(
                "https://api.x.ai/v1/stt", headers=headers, data=data, files=files
            )
    except httpx.RequestError as exc:
        raise ProviderError(
            "xAI Speech-to-Text",
            f"Could not reach xAI: {type(exc).__name__}.",
            status_code=502,
        ) from exc

    if resp.status_code >= 400:
        # Do not surface provider response bodies, which can contain request details.
        raise ProviderError(
            "xAI Speech-to-Text",
            f"The transcription request failed (HTTP {resp.status_code}). Check the API key, account access, supported audio format, and billing.",
            status_code=resp.status_code if resp.status_code in {400, 401, 403, 413, 429} else 502,
        )

    try:
        payload = resp.json()
    except ValueError as exc:
        raise ProviderError("xAI Speech-to-Text", "xAI returned an invalid response.") from exc
    transcript = payload.get("text", "").strip()
    if not transcript:
        raise ProviderError("xAI Speech-to-Text", "No transcript was returned.")
    return {
        "transcript": transcript,
        "language_code": payload.get("language"),
        "duration": payload.get("duration"),
        "provider": "xAI",
        "model": settings.xai_stt_model,
    }


async def transcribe_audio_sarvam(
    file_bytes: bytes,
    filename: str,
    content_type: str,
    language_code: Optional[str] = None,
) -> dict:
    """Transcribe audio/video using Sarvam AI Speech-to-Text REST API."""
    if not settings.sarvam_configured:
        raise ProviderError(
            "Sarvam AI STT",
            "SARVAM_API_KEY is not configured in backend environment variables.",
            status_code=503,
        )

    url = "https://api.sarvam.ai/speech-to-text"
    headers = {"api-subscription-key": settings.sarvam_api_key}
    data = {"model": settings.sarvam_stt_model}
    if language_code:
        data["language_code"] = language_code

    files = {"file": (filename, file_bytes, content_type or "application/octet-stream")}

    async with httpx.AsyncClient(timeout=120.0) as client:
        resp = await client.post(url, headers=headers, data=data, files=files)

    if resp.status_code >= 400:
        raise ProviderError(
            "Sarvam AI STT",
            f"HTTP {resp.status_code}: {resp.text[:300]}",
            status_code=resp.status_code,
        )

    payload = resp.json()
    return {
        "transcript": payload.get("transcript", ""),
        "language_code": payload.get("language_code"),
        "provider": "Sarvam AI",
        "model": settings.sarvam_stt_model,
    }


async def summarize_gemini(text: str, instructions: str) -> dict:
    """Summarize text according to user instructions using Google Gemini API."""
    if not settings.gemini_configured:
        raise ProviderError(
            "Google Gemini",
            "GEMINI_API_KEY is not configured in backend environment variables.",
            status_code=503,
        )

    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{settings.gemini_model}:generateContent"
    )
    headers = {
        "x-goog-api-key": settings.gemini_api_key,
        "Content-Type": "application/json",
    }

    system_prompt = (
        "You are Saarify, a helpful voice-first assistant for users in India. "
        "Create a clear, concise, spoken-friendly summary of the provided content "
        "strictly following the user's instructions (language, tone, length, focus). "
        "Write naturally so it sounds great when read aloud."
    )

    body = {
        "systemInstruction": {"parts": [{"text": system_prompt}]},
        "contents": [{"parts": [{"text": f"User Instructions: {instructions}\n\nContent to Summarize:\n{text}"}]}],
        "generationConfig": {"temperature": 0.4},
    }

    async with httpx.AsyncClient(timeout=60.0) as client:
        resp = await client.post(url, headers=headers, json=body)

    if resp.status_code >= 400:
        raise ProviderError(
            "Google Gemini",
            f"HTTP {resp.status_code}: {resp.text[:300]}",
            status_code=resp.status_code,
        )

    payload = resp.json()
    candidates = payload.get("candidates", [])
    summary_text = ""
    if candidates:
        parts = candidates[0].get("content", {}).get("parts", [])
        summary_text = "".join(p.get("text", "") for p in parts).strip()

    if not summary_text:
        raise ProviderError("Google Gemini", "Empty summary returned by Gemini API.")

    return {
        "summary": summary_text,
        "provider": "Google Gemini",
        "model": settings.gemini_model,
    }


async def tts_sarvam(
    text: str,
    target_language_code: str = "hi-IN",
    speaker: str = "anushka",
) -> dict:
    """Convert summary text to base64 audio using Sarvam AI Text-to-Speech API."""
    if not settings.sarvam_configured:
        raise ProviderError(
            "Sarvam AI TTS",
            "SARVAM_API_KEY is not configured in backend environment variables.",
            status_code=503,
        )

    url = "https://api.sarvam.ai/text-to-speech"
    headers = {
        "api-subscription-key": settings.sarvam_api_key,
        "Content-Type": "application/json",
    }
    body = {
        "text": text,
        "target_language_code": target_language_code,
        "speaker": speaker,
        "model": settings.sarvam_tts_model,
    }

    async with httpx.AsyncClient(timeout=60.0) as client:
        resp = await client.post(url, headers=headers, json=body)

    if resp.status_code >= 400:
        raise ProviderError(
            "Sarvam AI TTS",
            f"HTTP {resp.status_code}: {resp.text[:300]}",
            status_code=resp.status_code,
        )

    payload = resp.json()
    audios = payload.get("audios", [])
    if not audios:
        raise ProviderError("Sarvam AI TTS", "No audio returned by Sarvam AI TTS.")

    return {
        "audio_base64": audios[0],
        "mime_type": "audio/wav",
        "provider": "Sarvam AI",
        "model": settings.sarvam_tts_model,
    }


async def transcribe_instruction_wispr(audio_base64: str) -> dict:
    """Transcribe spoken instructions via Wispr Flow Voice Interface API."""
    if not settings.wispr_configured:
        raise ProviderError(
            "Wispr Flow",
            "WISPR_API_KEY is not configured. Using browser speech or text fallback.",
            status_code=503,
        )

    url = "https://platform-api.wisprflow.ai/api/v1/dash/api"
    headers = {
        "Authorization": f"Bearer {settings.wispr_api_key}",
        "Content-Type": "application/json",
    }
    body = {"audio": audio_base64}

    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.post(url, headers=headers, json=body)

    if resp.status_code >= 400:
        raise ProviderError(
            "Wispr Flow",
            f"HTTP {resp.status_code}: {resp.text[:300]}",
            status_code=resp.status_code,
        )

    payload = resp.json()
    return {
        "text": payload.get("text", ""),
        "provider": "Wispr Flow",
    }
