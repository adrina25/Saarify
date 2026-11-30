"""Generate Saarify_Pitch_Deck.pdf from structured slide content."""

from pathlib import Path
from fpdf import FPDF

SLIDES = [
    (
        "Saarify",
        "Voice-First Audio Summaries for India\n\nScaler x Wispr 'Build for Bharat' Challenge",
    ),
    (
        "1. The Problem",
        "- Long-form educational videos, news explainers, and dense articles are hard to read on mobile while commuting or working.\n"
        "- Existing summarizers are text-heavy and English-centric.\n"
        "- Many users in India prefer Hinglish, Hindi, or regional languages in a quick, spoken audio format.",
    ),
    (
        "2. Target Users",
        "- Students & Exam Aspirants: Turn long lecture transcripts or notes into 2-minute audio recaps.\n"
        "- Commuters & Working Professionals: Listen to concise summaries hands-free.\n"
        "- Small Business Owners: Understand digital payment guides, policy updates, or news in simple language.",
    ),
    (
        "3. Solution: Saarify",
        "- Two Input Modes: Paste text/transcripts OR upload audio/video for transcription.\n"
        "- Voice-First Instructions: Speak or type how you want the summary (e.g., 'Explain in simple Hinglish in 2 minutes').\n"
        "- Editable Summary + Audio: Edit the AI summary, pick an Indian language/voice, and Play, Pause, Resume, Replay, or Download.",
    ),
    (
        "4. Market Assumptions (Explicitly Labeled)",
        "- Assumption 1: Mobile-first users in India often prefer audio/voice consumption over long-form reading on small screens.\n"
        "- Assumption 2: Conversational Hinglish and regional-language summaries improve comprehension over formal English text.\n"
        "- Assumption 3: A freemium or low-cost per-summary model is needed for broad consumer adoption.\n"
        "(No unverified market statistics are claimed.)",
    ),
    (
        "5. API Dependencies, Cost & Risks",
        "- Sarvam AI (STT & TTS): Pay-as-you-go (~Rs 0.41-0.49/min STT, ~Rs 3.00/1k chars TTS). Risk: cost scales with audio length.\n"
        "- Google Gemini API: Free tier available for prototyping; production requires paid tier for privacy & higher quotas.\n"
        "- Wispr Flow Voice API: Optional for voice instructions; Browser Speech Recognition + text fallback prevents single-point failure.",
    ),
    (
        "6. Launch & Go-To-Market Plan",
        "- Phase 1 (Now): Open-source prototype with Sample Demo Mode & Docker Compose.\n"
        "- Phase 2: Mobile-friendly PWA with offline audio caching and shareable clips.\n"
        "- Phase 3: Partner with edtech creators and regional newsrooms for one-click audio summaries.",
    ),
]


def build_pdf(out_path: Path) -> None:
    pdf = FPDF(orientation="L", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=15)

    for title, body in SLIDES:
        pdf.add_page()
        pdf.set_fill_color(15, 23, 42)
        pdf.rect(0, 0, 297, 210, "F")

        pdf.set_text_color(249, 115, 22)
        pdf.set_font("Helvetica", "B", 26)
        pdf.set_xy(20, 25)
        pdf.multi_cell(257, 12, title)

        pdf.set_text_color(248, 250, 252)
        pdf.set_font("Helvetica", "", 15)
        pdf.set_xy(20, 52)
        pdf.multi_cell(257, 9, body)

    pdf.output(str(out_path))


if __name__ == "__main__":
    out = Path(__file__).resolve().parent / "Saarify_Pitch_Deck.pdf"
    build_pdf(out)
    print(f"Generated {out} ({out.stat().st_size} bytes)")
