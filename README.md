# 🎙️ Nidhi Flow — Personal AI Voice Dictation Engine

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Groq Whisper](https://img.shields.io/badge/Groq-Whisper_Large_v3-F05A28?style=for-the-badge&logo=groq&logoColor=white)](https://groq.com/)
[![OpenRouter](https://img.shields.io/badge/OpenRouter-LLM_Polish-6366F1?style=for-the-badge)](https://openrouter.ai/)
[![Next.js](https://img.shields.io/badge/Next.js-Web_Portal-black?style=for-the-badge&logo=next.js&logoColor=white)](https://nextjs.org/)
[![Inno Setup](https://img.shields.io/badge/Inno_Setup-Windows_Installer-blue?style=for-the-badge)](https://jrsoftware.org/isinfo.php)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](https://opensource.org/licenses/MIT)
Hold a key, speak, release. Cleaned-up text appears wherever your cursor is.
Works in any app â€” browser, Slack, VS Code, WhatsApp Web, anywhere.

## How it works

1. You hold the hotkey (Right Alt / Right Option by default)
2. You speak
3. You release the key
4. Groq's Whisper transcribes (~1 sec)
5. OpenRouter's LLM cleans up the text (~1 sec)
6. The text is typed at your cursor

Total round-trip: about 2 seconds.

---

## 1. Get the free API keys

Both have generous free tiers â€” you won't pay anything for personal use.

**Groq** (transcription)
1. Go to https://console.groq.com
2. Sign up (Google login works)
3. Create an API Key â€” copy it (starts with `gsk_...`)

**OpenRouter** (cleanup LLM)
1. Go to https://openrouter.ai/keys
2. Sign up (Google login works)
3. Create a key â€” copy it (starts with `sk-or-v1-...`)

---

## 2. Install Python deps

You need Python 3.10+ installed. Then:

```bash
cd nidhi-flow
python -m venv venv
```

**Activate the venv:**
- macOS / Linux: `source venv/bin/activate`
- Windows (PowerShell): `venv\Scripts\Activate.ps1`
- Windows (cmd): `venv\Scripts\activate.bat`

Then install:

```bash
pip install -r requirements.txt
```

### Platform notes

**macOS:** `sounddevice` needs PortAudio. If `pip install sounddevice` complains:
```bash
brew install portaudio
pip install sounddevice
```

**Windows:** Should "just work". If `pynput` complains, make sure you're not running PowerShell as Admin (it can break global key listening for non-admin apps).

---

## 3. Configure

Copy the template:

```bash
cp config.example.json config.json
```

(On Windows: `copy config.example.json config.json`)

Open `config.json` and paste your Groq and OpenRouter keys. Keep `hotkey` as `alt_r` unless you want to change it.

---

## 4. Run

```bash
python main.py
```

You'll see:
```
Nidhi Flow â€” personal voice dictation
Hotkey       : hold alt_r
...
```

Now click into ANY text input anywhere on your computer (browser address bar, WhatsApp Web, a Word doc, your terminal) and:

1. Hold **Right Alt** (Windows) or **Right Option** (Mac)
2. Say something â€” *"hey nidhi just send hi message in whatsapp to papa"*
3. Release the key
4. Watch the cleaned text type itself: *"Hey Nidhi, just send a 'Hi' message in WhatsApp to Papa."*

---

## âš ï¸ macOS first-run permissions

The first time you run on a Mac, two permission popups will appear (or the app will silently fail). You need to grant both:

1. **Microphone** â€” System Settings â†’ Privacy & Security â†’ Microphone â†’ enable Terminal (or whatever app launched Python)
2. **Accessibility** â€” System Settings â†’ Privacy & Security â†’ Accessibility â†’ enable Terminal

Without Accessibility, `pynput` can't listen to global keys or type into other apps. This is the #1 reason it "doesn't work" on Mac.

After granting, **fully quit and restart the Terminal** for the permissions to take effect.

---

## Tips to make it feel like Wispr Flow

**1. Add your jargon to `custom_vocabulary`.**
Whisper sometimes hears "Sylonow" as "silanol" or "Sangamesh" as "sangha mash". Listing your terms in the vocab fixes this â€” Groq's prompt parameter biases recognition.

**2. Pause briefly after pressing the key.**
There's a tiny delay before the mic starts capturing. Press â†’ wait half a beat â†’ speak. After a day you stop noticing.

**3. Try different cleanup models.**
Open `config.json` and swap `cleanup_model`. Free options on OpenRouter:
- `google/gemini-2.0-flash-exp:free` â€” very fast, good default
- `deepseek/deepseek-chat-v3.1:free` â€” slightly better cleanup, slower
- `meta-llama/llama-3.3-70b-instruct:free` â€” also good

**4. Disable cleanup if you want raw speed.**
Set `enable_cleanup: false` in config. You skip the polish step and shave ~1 sec off the round trip. The transcript still has Whisper's basic punctuation.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| "config.json not found" | Copy `config.example.json` â†’ `config.json` |
| No text appears after speaking | Mac: grant Accessibility permission. Then restart Terminal. |
| "Could not start microphone" | Mac: grant Microphone permission. Or check no other app is using the mic. |
| First syllable gets cut off | Pause briefly after pressing the key before speaking. |
| Names/jargon transcribed wrong | Add them to `custom_vocabulary` in config. |
| Cleanup makes text weird | Lower `min_words_for_cleanup` to a higher number (e.g. 10), or set `enable_cleanup: false`. |
| Text typed too slow into apps | Some apps can't keep up with `pynput.type()`. We can switch to clipboard-paste mode â€” ask if you want this. |

---

## What's next

This v1 covers the core Wispr Flow experience. Ideas for v2:

- **System tray icon** â€” runs in background, no terminal window
- **Floating overlay** â€” small "ðŸŽ™ listening" indicator near your cursor
- **Context awareness** â€” read the focused window's title, pass to the cleanup LLM so tone adapts (Slack vs Gmail vs code editor)
- **Continuous mic buffer** â€” captures the half-second before you press the key, fixes the first-syllable cutoff
- **Push-to-talk via mouse button** â€” some people prefer side mouse buttons over keyboard
- **Local Whisper option** â€” run `faster-whisper` on your own machine, no API at all

