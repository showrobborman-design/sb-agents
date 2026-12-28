# 🤖 JARVIS v0.1 — প্রাথমিক সংস্করণ

Stonic AI-এর মতো ডেস্কটপ অ্যাসিস্ট্যান্ট বানানোর প্রথম ধাপ: টার্মিনালে চলা AI সহকারী।

## যা যা আছে
- **Brain** (`brain.py`) — LLM-এর সাথে কথা (Anthropic / OpenAI / Gemini)
- **Memory** (`memory.py`) — SQLite-এ তোমার তথ্য মনে রাখে
- **Skills** (`skills.py`) — সময়, ফাইল খোঁজা, খোলা, নোট, মনে রাখা/ভোলা
- **Soul** (`soul.yaml`) — পার্সোনালিটি

## সেটআপ (৫ মিনিট)
1. `pip install -r requirements.txt`
2. API key বানাও (যেকোনো একটা):
   - Anthropic: https://console.anthropic.com
   - OpenAI: https://platform.openai.com
   - Gemini (ফ্রি টায়ার আছে): https://aistudio.google.com
3. `.env.example` কপি করে `.env` বানাও, key বসাও। **key কাউকে পাঠিও না।**
4. `python main.py`

## ওয়েব UI (ব্রাউজারে চ্যাট)
`./.venv/bin/python web.py` চালাও, তারপর ব্রাউজারে খোলো: http://127.0.0.1:5000
- টার্মিনালের বদলে সুন্দর চ্যাট ইন্টারফেসে JARVIS-এর সাথে কথা বলো
- একই brain/memory/skills ব্যবহার করে, তাই মেমরি শেয়ার্ড থাকে

## পরের ধাপ (রোডম্যাপ)
- ভয়েস (শোনা + বলা)
- আরও স্কিল (ওয়েব সার্চ, রিমাইন্ডার)
- ডেস্কটপ UI (Electron)
- মাল্টি-এজেন্ট
- মোবাইল রিমোট

## v7.2 (2026-12-28) — ADK pattern improvement
- 🤖 Multi-agent: ভিডিও / PC / ফাইল / দৈনন্দিন sub-agent routing (`agents.py`)
- 🛡️ Guardrail: delete/shutdown/restart/বিপজ্জনক command-এ confirm code ছাড়া চলবে না, audit log (`guardrail.py`)
- 🎬 Video pipeline: script → বাংলা voice (edge-tts) → ছবি slide → MP4 render, ~/SB-Videos (`video_pipeline.py`)
  বলো: "video | শিরোনাম | script"
- PC access আগের মতোই: mouse click, keyboard, screenshot, screen দেখা, app/file খোলা
- 🤖 12টা আলাদা specialist agent (`agents_pkg/`): Video, Picture Edit, Web Search, Apps, File, Excel, Website, Mail, WhatsApp, Facebook, Twitter/X, TikTok — উপরে Main SB router

## v7.4 (2026-12-28) — Isometric construction site UI, always-working robots

- Centre scene matches the premium mockup: glass SB building, crane, scaffolding,
  coloured toy robot workers who are ALWAYS animated (hammer / carry / weld /
  cart / typing / scan loops, idle patrol) — nobody stands still.
- Click an agent: it walks to the building and greets by voice; left list
  Ready/Working, right Activity Graph + Feed + System Status, bottom stat cards,
  all numbers real. Screen text all English.

## v7.3 (2026-12-28) — Realistic agent site UI, all-English screen
- New home UI inside the software (not a preview): 14 agents on the left with
  Working / Going / Waiting status, 6 glass rooms in the centre
  (Video Studio, Design Room, Website Lab, Search Room, Office, Social Room),
  a road in front of the rooms and a lounge where waiting agents stand.
- Workers are large human figures with a natural walking gait (alternating
  legs, opposite arm swing). A letter badge sits above each head
  (V, P, S, A, F, E, W, M, Wa, Fb, Tw, Ti, Ad, We).
- Click an agent (list or figure): it introduces itself out loud in Bengali
  with its own distinct voice, the screen transcript stays in English, and
  the next task you type or speak goes to that agent. It walks along the
  road into its room and works there.
- Real data only: Activity Graph, Activity Feed and System Status come from
  the backend activity store (`~/.sb/activity.json`). No demo numbers.
  With no API key the UI honestly shows "API key not set" and the agent
  reports it cannot start.
- Every written word in the software UI is English (login, home, Settings,
  rooms, status, errors). Spoken greetings are Bengali. The Bengali guide
  file stays Bengali.
- Version is 7.4 everywhere (window, UI, version.json, updater).
- Update: default repo URL is set in Settings, but the GitHub SB update
  repo does not exist yet, so Check for Update honestly reports that.
  ZIP update works now and keeps account/memory/API keys (stored in ~/.sb).
- Kept from v7.2: premium login + forgot-password mail code, Settings with
  9 providers, 10 key slots each (+ up to 20), rotation, masked/encrypted
  keys, Main Brain select, daily Trainer, guardrail confirm, build-exe.bat.

## Smart Features (v7.3)
4-layer memory (session/long-term/habit-profile/persona, "remember ..." saves),
screen-vision click/type plan with confirm guardrail (capture only on demand),
morning briefing, proactive watchdog (RAM/CPU/reminders only by default),
durable long-task queue with restart resume, skill drafts installed only after
owner approval, system tray + global hotkeys + Windows auto-start option,
Aponzon read-only watch, Facebook Agent reply drafts (approve before send) and
read-only ad guard — website/order/boosting features are OFF by default
(owner order): no auto-connect or auto-check, and briefing/watchdog carry
no order or ad news unless the owner turns a toggle ON in Settings, PIN-protected phone remote (same WiFi), opt-in camera
presence detection (no face identity, nothing stored/uploaded), meeting notes,
focus mode, semantic local file search, clipboard helper, PC doctor, and a
backup guard that only writes to a private GitHub repo. Every feature has an
ON/OFF toggle in Settings. Screen text is English; spoken alerts are Bengali.
Direct EXE: GitHub Release `SB.exe` (built on windows-latest by Actions).
