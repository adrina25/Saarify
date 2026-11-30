# 🎧 Saarify

**Saarify** is a voice-first web app for users in India that turns long videos, audio recordings, and long text into concise, spoken-friendly summaries with playable and downloadable audio.

---

## Features
- **Two Input Modes:** Paste text/transcripts or upload audio/video files for transcription.
- **Voice-First Instructions:** Optional **Wispr Flow Voice Interface API** integration, with automatic fallback to **Browser Speech Recognition** and **text input**.
- **Real AI Providers:**
  - **xAI Speech-to-Text** (`grok-voice-transcribe-2.0`) for supported uploaded audio, including Hindi and English.
  - **Sarvam AI** (`saaras:v4` STT & `bulbul:v3` TTS) for video transcription, other supported Indian languages, and speech generation.
  - **Google Gemini API** (`gemini-2.5-flash`) for instruction-following summarization.
- **Editable Summary & Audio Controls:** Edit the generated summary, choose language & voice, and use **Play, Pause, Resume, Replay, and Download**.
- **Sample Demo Mode:** Try the full UI without API keys using clearly labeled sample data.

---

## Setup & API Keys

1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```
2. Add your API keys to `.env` (never commit `.env`):
   - `XAI_API_KEY`: From the [xAI API Console](https://console.x.ai/) for audio transcription.
   - `SARVAM_API_KEY`: From [Sarvam AI Dashboard](https://dashboard.sarvam.ai/) for video/other-language transcription and TTS.
   - `GEMINI_API_KEY`: From [Google AI Studio](https://aistudio.google.com/) (free tier available; note free-tier prompts may be used by Google for product improvement).
   - `WISPR_API_KEY` *(Optional)*: From Wispr Flow Developer Platform. If omitted, the app uses Browser Speech Recognition + text input.

---

## Run Locally (Python)

```bash
python -m venv .venv
source .venv/bin/activate   # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn backend.main:app --reload --port 8000
```
Open `http://localhost:8000` in your browser.

---

## Deploy a Live Demo on Render

1. Sign in to [Render](https://render.com/) and choose **New → Blueprint**.
2. Connect `https://github.com/adrina25/Saarify`; Render reads the included `render.yaml` and Dockerfile.
3. Deploy the `saarify` web service. Once the deploy is healthy, Render shows its public `onrender.com` URL.
4. To enable live providers, add `XAI_API_KEY`, `GEMINI_API_KEY`, and `SARVAM_API_KEY` in the Render service's Environment settings, then redeploy. Never put real keys in GitHub.

The app starts without API keys in clearly labelled Sample Demo mode. Render's free web service may spin down after 15 minutes without traffic, so the first visit after idle can take about a minute.

## Run with Docker Compose

```bash
docker compose up --build
```
Open `http://localhost:8000` in your browser.

---

## Privacy & Data Handling
- All API keys live strictly on the backend in environment variables (`.env`) and are never exposed to the frontend.
- Uploaded media is processed in memory and not persisted to disk in this prototype.
- When using Google Gemini's **free tier**, prompts/responses may be reviewed by Google for product improvement; switch to a paid tier for data-privacy commitments.

## Known Limitations
- **Video URLs:** Pasting a video URL (e.g., YouTube) is not supported in this prototype unless a reliable, legal transcript source is available.
- **Upload Size:** Default app upload limit is `25 MB` (`MAX_UPLOAD_MB` in `.env`), even though xAI documents a higher maximum.
- **xAI STT:** Accepts audio files, not video files; xAI documents WAV, MP3, WebM, OGG, and M4A among supported formats and Hindi/English among supported languages. Video uploads and other selected languages require Sarvam to be configured. The app never sends an API key to the browser.
- **Browser Speech Recognition:** Fallback voice input relies on `SpeechRecognition` / `webkitSpeechRecognition`, which is supported in Chrome/Edge but not all browsers.
