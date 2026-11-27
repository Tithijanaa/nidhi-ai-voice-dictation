"""
Nidhi Flow — personal voice-to-text dictation
Hold the hotkey, speak, release to type at cursor.
Local API on port 8000 for the web dashboard.
"""
import io
import json
import sys
import threading
import time
import wave
from pathlib import Path

import numpy as np
import sounddevice as sd
from groq import Groq
from openai import OpenAI
from pynput import keyboard
from pynput.keyboard import Controller, Key

import db

# ---------- Config ----------
SCRIPT_DIR = Path(__file__).parent
CONFIG_PATH = SCRIPT_DIR / "config.json"

if not CONFIG_PATH.exists():
    print("ERROR: config.json not found.")
    print("       Copy config.example.json -> config.json and add your API keys.")
    sys.exit(1)

config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
GROQ_API_KEY = config.get("groq_api_key", "").strip()
OPENROUTER_API_KEY = config.get("openrouter_api_key", "").strip()
HOTKEY_NAME = config.get("hotkey", "f9")
CLEANUP_MODEL = config.get("cleanup_model", "meta-llama/llama-3.3-70b-instruct:free")
ENABLE_CLEANUP = config.get("enable_cleanup", False)
MIN_WORDS_FOR_CLEANUP = config.get("min_words_for_cleanup", 5)
CUSTOM_VOCAB = config.get("custom_vocabulary", [])

if not GROQ_API_KEY or "YOUR_KEY" in GROQ_API_KEY:
    print("ERROR: Set groq_api_key in config.json (get a free one at https://console.groq.com)")
    sys.exit(1)

if ENABLE_CLEANUP and (not OPENROUTER_API_KEY or "YOUR_KEY" in OPENROUTER_API_KEY):
    print("ERROR: Set openrouter_api_key in config.json")
    print("       Or set enable_cleanup=false to skip cleanup.")
    sys.exit(1)

# ---------- DB ----------
db.init_db()

# ---------- State ----------
SAMPLE_RATE = 16000
CHANNELS = 1
DTYPE = "int16"

audio_frames = []
recording = False
stream = None
typer = Controller()
state_lock = threading.Lock()
app_status = {"status": "idle", "latest": None}


def set_status(s: str):
    app_status["status"] = s


def start_recording():
    global recording, audio_frames, stream
    with state_lock:
        if recording:
            return
        recording = True
        audio_frames = []

    set_status("listening")
    print("\n🎙  Listening...", flush=True)

    def callback(indata, frames, time_info, status):
        if recording:
            audio_frames.append(indata.copy())

    try:
        stream = sd.InputStream(
            samplerate=SAMPLE_RATE,
            channels=CHANNELS,
            dtype=DTYPE,
            callback=callback,
        )
        stream.start()
    except Exception as e:
        print(f"❌ Could not start microphone: {e}")
        with state_lock:
            recording = False
        set_status("idle")


def stop_recording_and_process():
    global recording, stream
    with state_lock:
        if not recording:
            return
        recording = False

    if stream is not None:
        try:
            stream.stop()
            stream.close()
        except Exception:
            pass
        stream = None

    if not audio_frames:
        print("(no audio captured)")
        set_status("idle")
        return

    audio_data = np.concatenate(audio_frames, axis=0)
    duration = len(audio_data) / SAMPLE_RATE

    if duration < 0.3:
        print("(too short, ignored)")
        set_status("idle")
        return

    print(f"⏱  Captured {duration:.1f}s, transcribing...", flush=True)
    set_status("transcribing")

    wav_buffer = io.BytesIO()
    with wave.open(wav_buffer, "wb") as wf:
        wf.setnchannels(CHANNELS)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(audio_data.tobytes())
    wav_bytes = wav_buffer.getvalue()

    threading.Thread(target=process_audio, args=(wav_bytes, duration), daemon=True).start()


def process_audio(wav_bytes: bytes, duration: float):
    try:
        t0 = time.time()
        transcript = transcribe(wav_bytes)
        t_stt = time.time() - t0

        if not transcript or not transcript.strip():
            print("(empty transcript)")
            set_status("idle")
            return

        transcript = transcript.strip()
        word_count = len(transcript.split())
        print(f"📝 [{t_stt:.2f}s] \"{transcript}\"", flush=True)

        if ENABLE_CLEANUP and word_count >= MIN_WORDS_FOR_CLEANUP:
            t1 = time.time()
            cleaned = cleanup(transcript)
            t_clean = time.time() - t1
            print(f"✨ [{t_clean:.2f}s] \"{cleaned}\"", flush=True)
            text_to_type = cleaned
        else:
            text_to_type = transcript

        # Save to local DB + update latest for dashboard
        saved = db.save(text_to_type, t_stt)
        app_status["latest"] = saved

        time.sleep(0.05)
        typer.type(text_to_type)
        set_status("idle")

    except Exception as e:
        print(f"❌ Error during processing: {e}")
        set_status("idle")


def transcribe(wav_bytes: bytes) -> str:
    client = Groq(api_key=GROQ_API_KEY)
    # Voice learning: build prompt from custom vocab + recent transcriptions
    prompt = db.build_voice_prompt(CUSTOM_VOCAB) or None
    result = client.audio.transcriptions.create(
        file=("audio.wav", wav_bytes, "audio/wav"),
        model="whisper-large-v3-turbo",
        prompt=prompt,
        response_format="text",
    )
    return result if isinstance(result, str) else getattr(result, "text", str(result))


def cleanup(raw_text: str) -> str:
    client = OpenAI(
        api_key=OPENROUTER_API_KEY,
        base_url="https://openrouter.ai/api/v1",
    )
    system = (
        "You clean up voice dictation transcripts. "
        "Add punctuation. Capitalize properly. "
        "Remove filler words (um, uh, like, you know, sort of). "
        "RULES: Never add new ideas. Never change meaning. "
        "Output ONLY the cleaned text. No preface. No explanation."
    )
    if CUSTOM_VOCAB:
        system += f" The user often mentions: {', '.join(CUSTOM_VOCAB)}."
    response = client.chat.completions.create(
        model=CLEANUP_MODEL,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": raw_text},
        ],
        max_tokens=500,
        temperature=0.2,
        extra_headers={"HTTP-Referer": "https://localhost", "X-Title": "Nidhi Flow"},
    )
    return response.choices[0].message.content.strip().strip('"').strip("'")


# ---------- Local API (for web dashboard) ----------
def run_api():
    try:
        from http.server import BaseHTTPRequestHandler, HTTPServer
        import json as _json

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass  # silence request logs

            def do_GET(self):
                if self.path == "/status":
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Access-Control-Allow-Origin", "*")
                    self.end_headers()
                    self.wfile.write(_json.dumps(app_status).encode())
                elif self.path == "/history":
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Access-Control-Allow-Origin", "*")
                    self.end_headers()
                    self.wfile.write(_json.dumps(db.get_recent(50)).encode())
                else:
                    self.send_response(404)
                    self.end_headers()

            def do_OPTIONS(self):
                self.send_response(200)
                self.send_header("Access-Control-Allow-Origin", "*")
                self.send_header("Access-Control-Allow-Methods", "GET")
                self.end_headers()

        server = HTTPServer(("localhost", 8000), Handler)
        server.serve_forever()
    except Exception as e:
        print(f"⚠  Local API failed to start: {e}")


# ---------- Hotkey ----------
HOTKEY_MAP = {
    "alt_r": Key.alt_r,
    "alt_l": Key.alt_l,
    "ctrl_r": Key.ctrl_r,
    "ctrl_l": Key.ctrl_l,
    "shift_r": Key.shift_r,
    "shift_l": Key.shift_l,
    "cmd_r": Key.cmd_r,
    "cmd_l": Key.cmd_l,
    "f9": Key.f9,
    "f10": Key.f10,
    "f12": Key.f12,
}

target_key = HOTKEY_MAP.get(HOTKEY_NAME)
if target_key is None:
    print(f"❌ Unknown hotkey '{HOTKEY_NAME}'. Choose from: {', '.join(HOTKEY_MAP)}")
    sys.exit(1)


def on_press(key):
    if key == target_key:
        start_recording()


def on_release(key):
    if key == target_key:
        stop_recording_and_process()


def main():
    print("=" * 54)
    print(" Nidhi Flow — personal voice dictation")
    print("=" * 54)
    print(f"  Hotkey       : hold {HOTKEY_NAME}")
    print(f"  Cleanup      : {'on' if ENABLE_CLEANUP else 'off'}")
    print(f"  Dashboard    : http://localhost:3000/dashboard")
    print(f"  Local API    : http://localhost:8000/status")
    print("  Quit         : Ctrl+C")
    print("=" * 54)

    # Start local API in background thread
    threading.Thread(target=run_api, daemon=True).start()

    with keyboard.Listener(on_press=on_press, on_release=on_release) as listener:
        try:
            listener.join()
        except KeyboardInterrupt:
            print("\n👋 Bye!")


if __name__ == "__main__":
    main()
