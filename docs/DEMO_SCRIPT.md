# Saarify — 3-Minute Demo Script

**Target Duration:** ~2 minutes 30 seconds

---

### [0:00 – 0:30] The Problem & Hook
- **Visual:** Show a long 30-minute YouTube/lecture transcript or dense article on screen.
- **Narration:** *"In India, millions of students, professionals, and small business owners consume long videos and articles in English, Hindi, and regional languages—often while commuting or multitasking. Reading a 20-page PDF or watching a 45-minute video isn't always practical. That's why we built **Saarify**: a voice-first app that turns long content into concise, spoken audio summaries."*

### [0:30 – 1:15] Input & Voice Instructions
- **Visual:** Open `http://localhost:8000`. Show the provider status bar at the top, then click **Try Sample Demo** (or paste a transcript / upload an audio file).
- **Narration:** *"On the home screen, you can paste any text or transcript, or upload an audio or video file for transcription via Sarvam AI. Next, you simply speak or type how you want the summary—for example: 'Explain this in simple Hinglish in two minutes, focusing on the main points.' If Wispr Flow is configured, it powers voice instructions; otherwise, Saarify seamlessly falls back to browser speech recognition and text."*

### [1:15 – 2:00] Summarization, Editing & Audio Playback
- **Visual:** Click **Generate Summary** (or show the editable summary), edit a line, select `Hindi / Hinglish (hi-IN)` and speaker `Anushka`, and click **Generate Audio**.
- **Narration:** *"Google Gemini generates a spoken-friendly summary tailored to your instructions. You can edit any part of the text before generating audio. Then Sarvam AI's Bulbul TTS converts it into natural Indian-accented audio with full Play, Pause, Resume, Replay, and Download controls."*

### [2:00 – 2:30] Closing
- **Visual:** Show the `.env.example`, `docker-compose.yml`, and clean architecture.
- **Narration:** *"Saarify runs locally or via Docker Compose, keeps all API keys securely on the backend, and includes a clear sample demo mode when keys aren't configured. Thank you!"*
