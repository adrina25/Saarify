# Saarify — Pitch Deck Content

*(Note: All market statements below are explicitly labeled as **assumptions**; no unverified market statistics are claimed.)*

---

## 1. Problem
- Long-form educational videos, news explainers, and dense documents are often too time-consuming to read or watch on mobile while commuting or working.
- Existing summarizers are text-heavy and primarily English-centric, making them less accessible for users who prefer **Hinglish, Hindi, or regional Indian languages** in audio format.

## 2. Target Users
- **Students & Exam Aspirants:** Turning long lecture transcripts or notes into 2-minute audio recaps.
- **Commuters & Working Professionals:** Listening to concise summaries of articles and meetings hands-free.
- **Small Business Owners:** Quickly understanding policy updates, digital payment guides, or market news in simple language.

## 3. Solution: Saarify
- **Voice-First Workflow:** Speak how you want the summary (language, tone, length).
- **Indian-Language Native:** Powered by **Sarvam AI** (STT + TTS) and **Google Gemini** for natural Hinglish and regional-language summaries.
- **Playable & Downloadable:** Listen immediately or download `.wav` audio for offline playback.

## 4. Market Assumptions *(Explicitly Labeled)*
- **Assumption 1:** Smartphone and mobile-data adoption in India favors audio/voice-first consumption over long-form reading on small screens.
- **Assumption 2:** Users are more likely to engage with summaries delivered in conversational Hinglish or their native language than formal English text.
- **Assumption 3:** A freemium or low-cost per-minute/per-summary model would be required for broad consumer adoption.

## 5. API Dependencies, Cost & Availability Risks
- **Sarvam AI (STT & TTS):** Pay-as-you-go pricing (~₹0.41–₹0.49/min STT, ~₹3.00/1k chars TTS Bulbul v3). *Risk:* Cost scales linearly with audio length; requires monitoring usage caps.
- **Google Gemini API:** Free tier available for prototyping, but rate-limited and subject to Google's data-logging terms. *Risk:* Production requires a paid tier for privacy and higher quotas.
- **Wispr Flow API:** Optional for voice instructions; requires developer account and usage-based billing. *Mitigation:* Built-in Browser Speech Recognition + text fallback ensures zero single-point-of-failure.

## 6. Go-To-Market (GTM) Plan
1. **Phase 1 (Prototype & Community):** Launch open-source/demo version for students and creators; gather feedback on Hinglish & regional voice quality.
2. **Phase 2 (Mobile-Friendly Web / PWA):** Add offline audio caching and WhatsApp/Telegram shareable audio clips.
3. **Phase 3 (Partnerships):** Partner with edtech creators and regional newsrooms to offer one-click audio summaries.
