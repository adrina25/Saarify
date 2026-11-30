const el = (id) => document.getElementById(id);

const state = {
  wisprConfigured: false,
  sarvamConfigured: false,
  xaiConfigured: false,
  audioUrl: null,
  usingBrowserTTS: false,
};

async function fetchStatus() {
  try {
    const res = await fetch("/api/status");
    const data = await res.json();
    const p = data.providers;

    el("xaiStatus").textContent = p.xai_stt.configured ? "✅ Connected" : "⚪ Not configured";
    el("sarvamStatus").textContent = p.sarvam_stt.configured ? "✅ Connected" : "⚠️ Missing Key";
    el("geminiStatus").textContent = p.gemini.configured ? "✅ Connected" : "⚠️ Missing Key";
    el("wisprStatus").textContent = p.wispr.configured
      ? "✅ Connected"
      : "⚪ Not configured (using Browser Speech / Text)";

    state.wisprConfigured = p.wispr.configured;
    state.sarvamConfigured = p.sarvam_tts.configured;
    state.xaiConfigured = p.xai_stt.configured;
    el("voiceModeNote").textContent = p.wispr.configured
      ? "Voice instructions will use Wispr Flow API."
      : "Wispr Flow is not configured. Using Browser Speech Recognition + text fallback.";

    if ((!p.sarvam_stt.configured && !p.xai_stt.configured) || !p.gemini.configured) {
      showAlert(
        "Some live API keys are missing in .env (xAI/Sarvam transcription and/or Gemini). " +
          "You can still click 'Try Sample Demo' to test the full interface without API keys."
      );
    }
  } catch (err) {
    showAlert("Could not reach backend /api/status.");
  }
}

function showAlert(msg) {
  const box = el("setupAlert");
  box.textContent = msg;
  box.classList.remove("hidden");
}

// Tabs
el("tabPaste").addEventListener("click", () => {
  el("tabPaste").classList.add("active");
  el("tabUpload").classList.remove("active");
  el("panelPaste").classList.remove("hidden");
  el("panelUpload").classList.add("hidden");
});

el("tabUpload").addEventListener("click", () => {
  el("tabUpload").classList.add("active");
  el("tabPaste").classList.remove("active");
  el("panelUpload").classList.remove("hidden");
  el("panelPaste").classList.add("hidden");
});

// Sample Demo Mode
el("loadSampleBtn").addEventListener("click", async () => {
  const res = await fetch("/api/sample");
  const data = await res.json();
  el("transcriptInput").value = data.transcript;
  el("instructionInput").value = data.instructions;
  el("summaryOutput").value = data.summary;
  el("sampleBadge").classList.remove("hidden");
  el("tabPaste").click();
});

// Transcribe supported uploaded media via xAI or Sarvam AI
el("transcribeBtn").addEventListener("click", async () => {
  const file = el("mediaFileInput").files[0];
  if (!file) {
    el("transcribeStatus").textContent = "Please select an audio or video file first.";
    return;
  }
  const form = new FormData();
  form.append("file", file);
  const lang = el("mediaLanguage").value;
  if (lang) form.append("language_code", lang);

  const isVideo = file.type.startsWith("video/") || /\.(mp4|mov|mkv|avi|mpeg|mpg|m4v)$/i.test(file.name);
  const useXai = state.xaiConfigured && !isVideo && (!lang || /^(en|hi)(-|$)/i.test(lang));
  el("transcribeStatus").textContent = `Transcribing with ${useXai ? "xAI" : "Sarvam AI"}...`;
  try {
    const res = await fetch("/api/transcribe", { method: "POST", body: form });
    const data = await res.json();
    if (!res.ok) {
      el("transcribeStatus").textContent = `Error: ${data.error || data.detail}`;
      showAlert(`${data.provider || "Sarvam AI"}: ${data.error || data.detail}`);
      return;
    }
    el("transcriptInput").value = data.transcript;
    el("transcribeStatus").textContent = `Transcription complete with ${data.provider}${data.language_code ? ` (${data.language_code})` : ""}. Switched to text view.`;
    el("tabPaste").click();
  } catch (err) {
    el("transcribeStatus").textContent = "Network error during transcription.";
  }
});

// Voice instructions (Browser Speech Recognition fallback)
el("voiceInstructBtn").addEventListener("click", () => {
  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SpeechRecognition) {
    showAlert("Browser Speech Recognition is not supported in this browser. Please type your instructions.");
    return;
  }
  const recognition = new SpeechRecognition();
  recognition.lang = "en-IN";
  recognition.interimResults = false;
  el("voiceInstructBtn").textContent = "🎙 Listening...";

  recognition.onresult = (event) => {
    const transcript = event.results[0][0].transcript;
    el("instructionInput").value = transcript;
    el("voiceInstructBtn").textContent = "🎤 Speak";
  };
  recognition.onerror = () => {
    el("voiceInstructBtn").textContent = "🎤 Speak";
  };
  recognition.onend = () => {
    el("voiceInstructBtn").textContent = "🎤 Speak";
  };
  recognition.start();
});

// Summarize via Gemini
el("summarizeBtn").addEventListener("click", async () => {
  const text = el("transcriptInput").value.trim();
  const instructions = el("instructionInput").value.trim();
  if (!text || !instructions) {
    showAlert("Please provide both content to summarize and your instructions.");
    return;
  }

  el("sampleBadge").classList.add("hidden");
  el("summarizeBtn").disabled = true;
  el("summarizeBtn").textContent = "Summarizing...";

  try {
    const res = await fetch("/api/summarize", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text, instructions }),
    });
    const data = await res.json();
    if (!res.ok) {
      showAlert(`${data.provider || "Gemini"}: ${data.error || data.detail}`);
      return;
    }
    el("summaryOutput").value = data.summary;
  } catch (err) {
    showAlert("Network error while calling /api/summarize.");
  } finally {
    el("summarizeBtn").disabled = false;
    el("summarizeBtn").textContent = "Generate Summary";
  }
});

// Generate Audio via Sarvam TTS (or Browser Speech Synthesis fallback in Sample Demo)
el("generateAudioBtn").addEventListener("click", async () => {
  const text = el("summaryOutput").value.trim();
  if (!text) {
    showAlert("Please generate or enter a summary first.");
    return;
  }

  if (!state.sarvamConfigured) {
    if ("speechSynthesis" in window) {
      window.speechSynthesis.cancel();
      state.usingBrowserTTS = true;
      el("playBtn").disabled = false;
      el("pauseBtn").disabled = false;
      el("resumeBtn").disabled = false;
      el("replayBtn").disabled = false;
      el("downloadLink").classList.add("disabled");
      el("audioStatus").textContent =
        "Sample Demo Audio ready (Browser Speech Synthesis). Configure SARVAM_API_KEY in .env for Sarvam Bulbul TTS & WAV download.";
      return;
    }
    showAlert("SARVAM_API_KEY is missing and Browser Speech Synthesis is unavailable.");
    return;
  }

  state.usingBrowserTTS = false;
  el("audioStatus").textContent = "Generating audio with Sarvam AI...";
  try {
    const res = await fetch("/api/tts", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        text,
        target_language_code: el("ttsLanguage").value,
        speaker: el("ttsSpeaker").value,
      }),
    });
    const data = await res.json();
    if (!res.ok) {
      el("audioStatus").textContent = "";
      showAlert(`${data.provider || "Sarvam TTS"}: ${data.error || data.detail}`);
      return;
    }

    const byteChars = atob(data.audio_base64);
    const byteNums = new Uint8Array(byteChars.length);
    for (let i = 0; i < byteChars.length; i++) {
      byteNums[i] = byteChars.charCodeAt(i);
    }
    const blob = new Blob([byteNums], { type: data.mime_type || "audio/wav" });
    if (state.audioUrl) URL.revokeObjectURL(state.audioUrl);
    state.audioUrl = URL.createObjectURL(blob);

    const player = el("audioPlayer");
    player.src = state.audioUrl;

    el("playBtn").disabled = false;
    el("pauseBtn").disabled = false;
    el("resumeBtn").disabled = false;
    el("replayBtn").disabled = false;
    const dl = el("downloadLink");
    dl.href = state.audioUrl;
    dl.classList.remove("disabled");

    el("audioStatus").textContent = "Audio ready! Use Play, Pause, Resume, Replay, or Download.";
  } catch (err) {
    el("audioStatus").textContent = "Network error while generating audio.";
  }
});

// Audio Player Controls
function speakBrowserTTS() {
  const text = el("summaryOutput").value.trim();
  if (!text || !("speechSynthesis" in window)) return;
  window.speechSynthesis.cancel();
  const utter = new SpeechSynthesisUtterance(text);
  utter.lang = el("ttsLanguage").value || "en-IN";
  window.speechSynthesis.speak(utter);
}

el("playBtn").addEventListener("click", () => {
  if (state.usingBrowserTTS) {
    speakBrowserTTS();
  } else {
    el("audioPlayer").play();
  }
});
el("pauseBtn").addEventListener("click", () => {
  if (state.usingBrowserTTS) {
    window.speechSynthesis.pause();
  } else {
    el("audioPlayer").pause();
  }
});
el("resumeBtn").addEventListener("click", () => {
  if (state.usingBrowserTTS) {
    window.speechSynthesis.resume();
  } else {
    el("audioPlayer").play();
  }
});
el("replayBtn").addEventListener("click", () => {
  if (state.usingBrowserTTS) {
    speakBrowserTTS();
  } else {
    const p = el("audioPlayer");
    p.currentTime = 0;
    p.play();
  }
});

fetchStatus();
