"""Skills — JARVIS-এর হাত-পা। প্রতিটা স্কিল: fn(mem, *args) -> str"""
import datetime
import os
import platform
import subprocess


def skill_time(mem):
    return datetime.datetime.now().strftime("এখন বাজে %I:%M %p, %d %B %Y")


def skill_search_files(mem, query):
    home = os.path.expanduser("~")
    q = query.lower()
    hits = []
    for root, dirs, files in os.walk(home):
        depth = root.replace(home, "").count(os.sep)
        if depth > 3:
            dirs[:] = []
            continue
        dirs[:] = [d for d in dirs
                   if not d.startswith(".")
                   and d not in ("__pycache__", "node_modules", ".venv", "venv")]
        for f in files:
            if q in f.lower():
                hits.append(os.path.join(root, f))
                if len(hits) >= 20:
                    return "\n".join(hits)
    if not hits:
        return f"'{query}' নামে কিছু পাইনি।"
    return "\n".join(hits)


def skill_open(mem, target):
    system = platform.system()
    try:
        if system == "Windows":
            os.startfile(target)  # noqa: S606
        elif system == "Darwin":
            subprocess.run(["open", target], check=True)
        else:
            subprocess.run(["xdg-open", target], check=True)
        return f"'{target}' খুলে দিলাম।"
    except Exception as e:  # noqa: BLE001
        return f"খুলতে পারিনি: {e}"


def skill_remember(mem, key, value):
    mem.set(key.strip(), value.strip())
    return f"মনে রাখলাম — {key.strip()}: {value.strip()}"


def skill_forget(mem, key):
    mem.delete(key.strip())
    return f"'{key.strip()}' ভুলে গেলাম।"


def skill_note(mem, text):
    mem.add_note(text.strip())
    return "নোট লিখে রাখলাম।"


# ---------- কম্পিউটার কন্ট্রোল (Phase 1) ----------
def _is_windows():
    return platform.system() == "Windows"


def skill_volume(mem, action=""):
    """ভলিউম: up | down | mute | unmute | 0-100"""
    a = (action or "").strip().lower()
    if a in ("shutdown", "restart", "শাটডাউন", "রিস্টার্ট"):
        import guardrail
        return guardrail.request_confirm(a) + " তারপর বলো: power " + a + "-confirm-<code>"
    if "-confirm-" in a:
        import guardrail
        base, code = a.split("-confirm-", 1)
        if not guardrail.check_confirm(code, base):
            return "code মিলল না, আবার চেষ্টা করো।"
        a = base
    if not _is_windows():
        return "ভলিউম কন্ট্রোল শুধু Windows-এ কাজ করে।"
    try:
        from ctypes import cast, POINTER
        from comtypes import CLSCTX_ALL
        from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
    except ImportError:
        return "ভলিউমের জন্য pycaw লাগবে — pip install pycaw comtypes চালাও।"
    try:
        devices = AudioUtilities.GetSpeakers()
        interface = devices.Activate(
            IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
        vol = cast(interface, POINTER(IAudioEndpointVolume))
        if a in ("mute", "মিউট"):
            vol.SetMute(1, None)
            return "ভলিউম মিউট করলাম।"
        if a in ("unmute", "আনমিউট"):
            vol.SetMute(0, None)
            return "ভলিউম আনমিউট করলাম।"
        cur = vol.GetMasterVolumeLevelScalar()
        if a in ("up", "বাড়াও", "বেশি"):
            v = min(1.0, cur + 0.1)
        elif a in ("down", "কমাও", "কম"):
            v = max(0.0, cur - 0.1)
        elif a.isdigit():
            v = max(0, min(100, int(a))) / 100.0
        else:
            return "বলো: up, down, mute, unmute, বা ০-১০০ সংখ্যা।"
        vol.SetMasterVolumeLevelScalar(v, None)
        vol.SetMute(0, None)
        return f"ভলিউম {int(round(v * 100))}% করলাম।"
    except Exception as e:  # noqa: BLE001
        return f"ভলিউম বদলাতে পারিনি: {e}"


def skill_brightness(mem, action=""):
    """ব্রাইটনেস: up | down | 0-100"""
    a = (action or "").strip().lower()
    if a in ("shutdown", "restart", "শাটডাউন", "রিস্টার্ট"):
        import guardrail
        return guardrail.request_confirm(a) + " তারপর বলো: power " + a + "-confirm-<code>"
    if "-confirm-" in a:
        import guardrail
        base, code = a.split("-confirm-", 1)
        if not guardrail.check_confirm(code, base):
            return "code মিলল না, আবার চেষ্টা করো।"
        a = base
    if not _is_windows():
        return "ব্রাইটনেস কন্ট্রোল শুধু Windows-এ কাজ করে।"
    try:
        import screen_brightness_control as sbc
    except ImportError:
        return "ব্রাইটনেসের জন্য screen_brightness_control লাগবে।"
    try:
        if a in ("up", "বাড়াও", "বেশি"):
            cur = sbc.get_brightness(display=0)[0]
            sbc.set_brightness(min(100, cur + 10))
            return "ব্রাইটনেস বাড়ালাম।"
        if a in ("down", "কমাও", "কম"):
            cur = sbc.get_brightness(display=0)[0]
            sbc.set_brightness(max(0, cur - 10))
            return "ব্রাইটনেস কমালাম।"
        if a.isdigit():
            v = max(0, min(100, int(a)))
            sbc.set_brightness(v)
            return f"ব্রাইটনেস {v}% করলাম।"
        return "বলো: up, down, বা ০-১০০ সংখ্যা।"
    except Exception as e:  # noqa: BLE001
        return f"ব্রাইটনেস বদলাতে পারিনি: {e}"


def skill_lock(mem):
    """কম্পিউটার লক করা।"""
    if not _is_windows():
        return "লক শুধু Windows-এ কাজ করে।"
    try:
        import ctypes
        ctypes.windll.user32.LockWorkStation()
        return "কম্পিউটার লক করলাম।"
    except Exception as e:  # noqa: BLE001
        return f"লক করতে পারিনি: {e}"


def skill_power(mem, action=""):
    """পাওয়ার: shutdown | restart | sleep | cancel"""
    a = (action or "").strip().lower()
    if a in ("shutdown", "restart", "শাটডাউন", "রিস্টার্ট"):
        import guardrail
        return guardrail.request_confirm(a) + " তারপর বলো: power " + a + "-confirm-<code>"
    if "-confirm-" in a:
        import guardrail
        base, code = a.split("-confirm-", 1)
        if not guardrail.check_confirm(code, base):
            return "code মিলল না, আবার চেষ্টা করো।"
        a = base
    if not _is_windows():
        return "পাওয়ার কন্ট্রোল শুধু Windows-এ কাজ করে।"
    try:
        if a in ("shutdown", "শাটডাউন", "বন্ধ"):
            subprocess.Popen(["shutdown", "/s", "/t", "15"])
            return "১৫ সেকেন্ড পর কম্পিউটার বন্ধ হবে। বাতিল করতে 'cancel' বলো।"
        if a in ("restart", "রিস্টার্ট"):
            subprocess.Popen(["shutdown", "/r", "/t", "15"])
            return "১৫ সেকেন্ড পর রিস্টার্ট হবে। বাতিল করতে 'cancel' বলো।"
        if a in ("sleep", "ঘুম", "স্লিপ"):
            subprocess.Popen(["rundll32.exe", "powrprof.dll,SetSuspendState",
                              "0,1,0"])
            return "কম্পিউটার ঘুমাতে যাচ্ছে।"
        if a in ("cancel", "বাতিল"):
            subprocess.Popen(["shutdown", "/a"])
            return "শাটডাউন বাতিল করলাম।"
        return "বলো: shutdown, restart, sleep, বা cancel।"
    except Exception as e:  # noqa: BLE001
        return f"পাওয়ার কমান্ড চালাতে পারিনি: {e}"


KNOWN_APPS = {
    "notepad": "notepad.exe",
    "নোটপ্যাড": "notepad.exe",
    "calculator": "calc.exe",
    "ক্যালকুলেটর": "calc.exe",
    "chrome": "chrome.exe",
    "edge": "msedge.exe",
    "firefox": "firefox.exe",
    "explorer": "explorer.exe",
    "ফাইল": "explorer.exe",
    "cmd": "cmd.exe",
    "terminal": "cmd.exe",
    "paint": "mspaint.exe",
    "পেইন্ট": "mspaint.exe",
    "word": "winword.exe",
    "excel": "excel.exe",
    "spotify": "spotify.exe",
}


def skill_open_app(mem, name=""):
    """অ্যাপ খোলা: notepad | calculator | chrome | ..."""
    key = (name or "").strip().lower()
    if not key:
        return "কোন অ্যাপ খুলব? নাম বলো।"
    target = KNOWN_APPS.get(key, key)
    try:
        if _is_windows():
            os.startfile(target)  # noqa: S606
        else:
            subprocess.Popen([target])
        return f"'{name.strip()}' খুলে দিলাম।"
    except Exception:  # noqa: BLE001
        try:
            subprocess.Popen(target, shell=True)  # noqa: S602
            return f"'{name.strip()}' খুলে দিলাম।"
        except Exception as e:  # noqa: BLE001
            return f"'{name.strip()}' খুলতে পারিনি: {e}"


def skill_open_url(mem, url=""):
    """ওয়েবসাইট খোলা: url"""
    u = (url or "").strip()
    if not u:
        return "কোন ওয়েবসাইট খুলব? ঠিকানা বলো।"
    if not u.startswith(("http://", "https://")):
        u = "https://" + u
    try:
        import webbrowser
        webbrowser.open(u)
        return f"{u} খুলে দিলাম।"
    except Exception as e:  # noqa: BLE001
        return f"খুলতে পারিনি: {e}"


# ---------- ফুল কম্পিউটার অ্যাক্সেস (Phase 3) ----------
def _pyautogui():
    try:
        import pyautogui
        pyautogui.FAILSAFE = False
        return pyautogui
    except Exception:  # noqa: BLE001 — headless/display ছাড়াও চলতে হবে
        return None


def skill_screenshot(mem):
    """স্ক্রিনশট নেওয়া — Pictures/sb_shots-এ সেভ হয়।"""
    pg = _pyautogui()
    if not pg:
        return "স্ক্রিনশটের জন্য pyautogui লাগবে — pip install pyautogui pillow চালাও।"
    try:
        folder = os.path.join(os.path.expanduser("~"), "Pictures",
                              "sb_shots")
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(
            folder, datetime.datetime.now().strftime("shot_%Y%m%d_%H%M%S.png"))
        pg.screenshot(path)
        return f"স্ক্রিনশট নিলাম: {path}"
    except Exception as e:  # noqa: BLE001
        return f"স্ক্রিনশট নিতে পারিনি: {e}"


def skill_key(mem, combo=""):
    """কিবোর্ড চাপা: ctrl+s | alt+tab | enter | esc ..."""
    pg = _pyautogui()
    if not pg:
        return "কিবোর্ডের জন্য pyautogui লাগবে।"
    c = (combo or "").strip().lower()
    if not c:
        return "কোন key চাপব? যেমন: ctrl+s"
    try:
        keys = [k.strip() for k in c.split("+")]
        if len(keys) > 1:
            pg.hotkey(*keys)
        else:
            pg.press(keys[0])
        return f"'{combo.strip()}' চাপলাম।"
    except Exception as e:  # noqa: BLE001
        return f"key চাপতে পারিনি: {e}"


def skill_typetext(mem, text=""):
    """কিবোর্ড দিয়ে টেক্সট টাইপ করা। arg: text"""
    pg = _pyautogui()
    if not pg:
        return "টাইপের জন্য pyautogui লাগবে।"
    t = text or ""
    if not t:
        return "কী লিখব? টেক্সট বলো।"
    try:
        pg.write(t, interval=0.02)
        return f"টাইপ করলাম: {t[:80]}"
    except Exception as e:  # noqa: BLE001
        return f"টাইপ করতে পারিনি: {e}"


def skill_click(mem, x="", y=""):
    """মাউস ক্লিক: args: x | y (স্ক্রিন coordinate)"""
    pg = _pyautogui()
    if not pg:
        return "ক্লিকের জন্য pyautogui লাগবে।"
    try:
        pg.click(int(float(x)), int(float(y)))
        return f"({x}, {y})-তে ক্লিক করলাম।"
    except Exception as e:  # noqa: BLE001
        return f"ক্লিক করতে পারিনি: {e} (x y সংখ্যা দাও)"


def skill_run(mem, cmd=""):
    """কমান্ড/প্রোগ্রাম চালানো। arg: command"""
    c = (cmd or "").strip()
    if not c:
        return "কোন কমান্ড চালাব?"
    import guardrail
    if guardrail.needs_confirm(c):
        return guardrail.request_confirm(c)
    try:
        subprocess.Popen(c, shell=True)  # noqa: S602
        return f"'{c}' চালিয়ে দিলাম।"
    except Exception as e:  # noqa: BLE001
        return f"চালাতে পারিনি: {e}"


def skill_file(mem, op="", path="", extra=""):
    """ফাইল: args: list|read|write|delete | path | text(শুধু write-এ)"""
    o = (op or "").strip().lower()
    p = (path or "").strip()
    if not o or not p:
        return "বলো: file | list/read/write/delete | path"
    # ~ এবং আপেক্ষিক path ঠিক করা
    p = os.path.abspath(os.path.expanduser(p))
    try:
        if o == "list":
            items = sorted(os.listdir(p))
            return "\n".join(items[:40]) or "(খালি ফোল্ডার)"
        if o == "read":
            with open(p, encoding="utf-8", errors="replace") as f:
                return f.read(3000) or "(খালি ফাইল)"
        if o == "write":
            os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
            with open(p, "w", encoding="utf-8") as f:
                f.write(extra or "")
            return f"{p}-তে লিখে দিলাম।"
        if o == "delete":
            import guardrail
            code = (extra or "").strip()
            if not guardrail.check_confirm(code, f"delete {p}"):
                return guardrail.request_confirm(f"delete {p}")
            if os.path.isdir(p):
                import shutil
                shutil.rmtree(p)
            else:
                os.remove(p)
            return f"{p} মুছে দিলাম।"
        return "op হবে: list, read, write, বা delete।"
    except Exception as e:  # noqa: BLE001
        return f"ফাইল অপারেশনে এরর: {e}"


def skill_clipboard(mem, op="", text=""):
    """ক্লিপবোর্ড: args: get | set | text"""
    o = (op or "").strip().lower()
    try:
        import pyperclip
    except ImportError:
        return "ক্লিপবোর্ডের জন্য pyperclip লাগবে — pip install pyperclip চালাও।"
    try:
        if o == "set":
            pyperclip.copy(text or "")
            return "ক্লিপবোর্ডে রাখলাম।"
        return f"ক্লিপবোর্ডে আছে: {pyperclip.paste()[:500]}"
    except Exception as e:  # noqa: BLE001
        return f"ক্লিপবোর্ডে এরর: {e}"


# ---------- তথ্য ও দৈনন্দিন সহকারী ----------
def _wiki_search(query, lang):
    """Wikipedia-তে আর্টিকেল খোঁজা → (title, extract) বা None।"""
    import json as _json
    import urllib.parse
    import urllib.request
    ua = {"User-Agent": "SB-assistant/1.0"}
    # opensearch দিয়ে সেরা টাইটেল
    u = (f"https://{lang}.wikipedia.org/w/api.php?action=opensearch"
         f"&search={urllib.parse.quote(query)}&limit=1&format=json")
    d = _json.loads(urllib.request.urlopen(
        urllib.request.Request(u, headers=ua), timeout=10).read().decode())
    if not d[1]:
        return None
    title = d[1][0]
    u2 = (f"https://{lang}.wikipedia.org/api/rest_v1/page/summary/" +
          urllib.parse.quote(title))
    d2 = _json.loads(urllib.request.urlopen(
        urllib.request.Request(u2, headers=ua), timeout=10).read().decode())
    ext = d2.get("extract", "").strip()
    return (title, ext) if ext else None


def skill_web_search(mem, query=""):
    """ওয়েব সার্চ (Wikipedia)। arg: query"""
    q = (query or "").strip()
    if not q:
        return "কী সার্চ করব?"
    for lang in ("bn", "en"):
        try:
            hit = _wiki_search(q, lang)
            if hit:
                title, ext = hit
                return f"📖 {title}:\n{ext[:700]}"
        except Exception:  # noqa: BLE001
            continue
    return f"'{q}' সম্পর্কে কিছু খুঁজে পাইনি।"


def skill_weather(mem, city=""):
    """আবহাওয়া (Open-Meteo, ফ্রি)। arg: শহরের নাম (ডিফল্ট: Dhaka)"""
    c = (city or "").strip() or "Dhaka"
    try:
        import json as _json
        import urllib.parse
        import urllib.request
        geo = _json.loads(urllib.request.urlopen(
            "https://geocoding-api.open-meteo.com/v1/search?name=" +
            urllib.parse.quote_plus(c) + "&count=1&language=en",
            timeout=10).read().decode())
        if not geo.get("results"):
            return f"'{c}' শহর খুঁজে পাইনি।"
        g = geo["results"][0]
        lat, lon, name = g["latitude"], g["longitude"], g["name"]
        w = _json.loads(urllib.request.urlopen(
            f"https://api.open-meteo.com/v1/forecast?latitude={lat}"
            f"&longitude={lon}&current=temperature_2m,relative_humidity_2m,"
            f"weather_code,wind_speed_10m&timezone=auto",
            timeout=10).read().decode())["current"]
        codes = {0: "পরিষ্কার আকাশ", 1: "প্রায় পরিষ্কার", 2: "আংশিক মেঘলা",
                 3: "মেঘলা", 45: "কুয়াশা", 48: "ঘন কুয়াশা", 51: "হালকা গুঁড়ি",
                 61: "হালকা বৃষ্টি", 63: "বৃষ্টি", 65: "ভারী বৃষ্টি",
                 71: "হালকা তুষার", 80: "বৃষ্টির ঝাপটা", 95: "বজ্রঝড়"}
        desc = codes.get(w.get("weather_code"), "—")
        return (f"{name}: {w['temperature_2m']}°C, {desc}, "
                f"আর্দ্রতা {w['relative_humidity_2m']}%, "
                f"বাতাস {w['wind_speed_10m']} km/h।")
    except Exception as e:  # noqa: BLE001
        return f"আবহাওয়া আনতে পারিনি: {e}"


def skill_youtube(mem, query=""):
    """ইউটিউবে সার্চ করে খোলা। arg: query"""
    q = (query or "").strip()
    if not q:
        return "ইউটিউবে কী খুঁজব?"
    try:
        import urllib.parse
        import webbrowser
        u = ("https://www.youtube.com/results?search_query=" +
             urllib.parse.quote_plus(q))
        webbrowser.open(u)
        return f"ইউটিউবে '{q}' খুঁজে দিলাম।"
    except Exception as e:  # noqa: BLE001
        return f"খুলতে পারিনি: {e}"


def skill_remind(mem, when="", text=""):
    """রিমাইন্ডার: args: HH:MM (প্রতিদিন) | +30m (একবার) | list | text"""
    w = (when or "").strip().lower()
    import re as _re
    import time as _time
    if w == "list":
        rems = mem.list_reminders()
        if not rems:
            return "কোনো রিমাইন্ডার নেই।"
        out = []
        for r in rems:
            ts = _time.strftime("%m-%d %H:%M", _time.localtime(r["due"]))
            rep = " (প্রতিদিন)" if r["repeat"] == "daily" else ""
            out.append(f"• {r['id']}: {r['text']} — {ts}{rep}")
        return "\n".join(out)
    if w.startswith("delete"):
        try:
            mem.delete_reminder(int(w.split()[1]))
            return "রিমাইন্ডার মুছে দিলাম।"
        except Exception:  # noqa: BLE001
            return "বলো: remind | delete <id>"
    if not text.strip():
        return "কী মনে করিয়ে দেব? টেক্সট বলো।"
    now = _time.time()
    m = _re.match(r"^\+(\d+)\s*m", w)
    if m:  # +30m — একবার
        due = now + int(m.group(1)) * 60
        mem.add_reminder(text, due)
        return f"{m.group(1)} মিনিট পর মনে করিয়ে দেব: {text.strip()}"
    m = _re.match(r"^(\d{1,2}):(\d{2})$", w)
    if m:  # HH:MM — প্রতিদিন
        h, mi = int(m.group(1)), int(m.group(2))
        lt = _time.localtime()
        due = _time.mktime((lt.tm_year, lt.tm_mon, lt.tm_mday,
                            h, mi, 0, 0, 0, -1))
        if due <= now:
            due += 86400
        mem.add_reminder(text, due, repeat="daily")
        return f"প্রতিদিন {h:02d}:{mi:02d}-তে মনে করিয়ে দেব: {text.strip()}"
    return "ফরম্যাট: remind | 08:00 | text  অথবা  remind | +30m | text"


def skill_briefing(mem):
    """সকালের ব্রিফিং: সময় + আবহাওয়া + আজকের রিমাইন্ডার/নোট।"""
    parts = [skill_time(mem) + "।"]
    parts.append(skill_weather(mem, "Dhaka"))
    rems = mem.list_reminders()
    if rems:
        import time as _time
        rs = []
        for r in rems[:5]:
            ts = _time.strftime("%H:%M", _time.localtime(r["due"]))
            rs.append(f"{r['text']} ({ts})")
        parts.append("আজকের রিমাইন্ডার: " + "; ".join(rs) + "।")
    n = mem.notes_count()
    if n:
        parts.append(f"তোমার {n}টা নোট আছে।")
    return " ".join(parts)


def skill_sleep(mem):
    """স্লিপ মোড — SB ঘুমিয়ে যাবে।"""
    return "SLEEP_MODE"


# ---------- Gmail (App Password দিয়ে) ----------
def _gmail_creds():
    import os
    return (os.getenv("GMAIL_USER", "").strip(),
            os.getenv("GMAIL_APP_PASS", "").strip())


def skill_gmail(mem, op="", a="", b="", c=""):
    """Gmail: args: inbox | read <n> | send | to | subject | body"""
    o = (op or "").strip().lower()
    u, pw = _gmail_creds()
    if not u or not pw:
        return ("Gmail সেটআপ হয়নি — .env-এ GMAIL_USER (তোমার জিমেইল) আর "
                "GMAIL_APP_PASS বসাও। App Password বানাও: Google Account → "
                "Security → 2-Step Verification চালু → App passwords → "
                "নতুন পাসওয়ার্ড নিয়ে .env-এ বসাও।")
    try:
        if o == "send":
            if not a or "@" not in a:
                return "কাকে পাঠাব? ইমেইল ঠিকানা বলো।"
            import smtplib
            from email.mime.text import MIMEText
            msg = MIMEText(c or "", _charset="utf-8")
            msg["Subject"] = b or "(no subject)"
            msg["From"] = u
            msg["To"] = a.strip()
            with smtplib.SMTP_SSL("smtp.gmail.com", 465) as sv:
                sv.login(u, pw)
                sv.send_message(msg)
            return f"{a.strip()}-তে মেইল পাঠিয়ে দিলাম।"
        import email
        import imaplib
        im = imaplib.IMAP4_SSL("imap.gmail.com")
        im.login(u, pw)
        im.select("INBOX")
        _, data = im.search(None, "ALL")
        ids = data[0].split()
        if not ids:
            im.logout()
            return "ইনবক্স খালি।"
        out = []
        if o == "read":
            try:
                idx = max(1, int(a or "1"))
            except ValueError:
                idx = 1
            mids = [ids[-min(idx, len(ids))]]
            for mid in mids:
                _, md = im.fetch(mid, "(RFC822)")
                m = email.message_from_bytes(md[0][1])
                subj = str(email.header.make_header(
                    email.header.decode_header(m["Subject"] or "")))
                frm = str(email.header.make_header(
                    email.header.decode_header(m["From"] or "")))
                body = ""
                if m.is_multipart():
                    for part in m.walk():
                        if (part.get_content_type() == "text/plain"
                                and not part.get_filename()):
                            pl = part.get_payload(decode=True)
                            body = pl.decode(errors="replace") if pl else ""
                            break
                else:
                    pl = m.get_payload(decode=True)
                    body = pl.decode(errors="replace") if pl else ""
                out.append(f"From: {frm}\nবিষয়: {subj}\n\n{body[:1500]}")
        else:  # inbox
            for mid in reversed(ids[-6:]):
                _, md = im.fetch(mid, "(BODY.PEEK[HEADER.FIELDS (FROM SUBJECT)])")
                m = email.message_from_bytes(md[0][1])
                subj = str(email.header.make_header(
                    email.header.decode_header(m["Subject"] or "")))
                frm = str(email.header.make_header(
                    email.header.decode_header(m["From"] or "")))
                out.append(f"• {frm[:45]} — {subj[:65]}")
        im.logout()
        return "\n".join(out)
    except Exception as e:  # noqa: BLE001
        return f"Gmail এরর: {e}"


def skill_news(mem):
    """বাংলা খবরের শিরোনাম (Google News RSS)।"""
    try:
        import re as _re
        import urllib.request
        u = "https://news.google.com/rss?hl=bn&gl=BD&ceid=BD:bn"
        h = urllib.request.urlopen(urllib.request.Request(
            u, headers={"User-Agent": "Mozilla/5.0"}),
            timeout=12).read().decode("utf-8", errors="replace")
        titles = _re.findall(r"<title>(.*?)</title>", h, _re.S)[1:8]
        out = []
        for t in titles:
            t = _re.sub(r"<.*?>", "", t).strip()
            t = t.split(" - ")[0]
            if t:
                out.append("• " + t[:90])
        return "\n".join(out) if out else "খবর আনতে পারিনি।"
    except Exception as e:  # noqa: BLE001
        return f"খবরে এরর: {e}"


def skill_see(mem, question=""):
    """👁️ স্ক্রিন দেখে বলো। arg: প্রশ্ন (optional)।"""
    import base64
    import io
    import json
    import os
    import urllib.request
    try:
        from PIL import ImageGrab
        img = ImageGrab.grab()
    except Exception as e:  # noqa: BLE001
        return f"স্ক্রিনশট নিতে পারিনি: {e}"
    img.thumbnail((1024, 1024))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    b64 = base64.b64encode(buf.getvalue()).decode()
    key = os.getenv("GROQ_API_KEY", "").strip()
    if not key:
        return "GROQ_API_KEY নেই — .env-এ বসাও।"
    q = (question or "").strip() or "এই স্ক্রিনে কী দেখা যাচ্ছে? সংক্ষেপে বাংলায় বলো।"
    body = json.dumps({
        "model": "meta-llama/llama-4-scout-17b-16e-instruct",
        "messages": [{"role": "user", "content": [
            {"type": "text", "text": q},
            {"type": "image_url",
             "image_url": {"url": "data:image/png;base64," + b64}},
        ]}],
        "max_tokens": 600,
    }).encode()
    req = urllib.request.Request(
        "https://api.groq.com/openai/v1/chat/completions", data=body,
        headers={"Content-Type": "application/json",
                 "Authorization": f"Bearer {key}"})
    try:
        with urllib.request.urlopen(req, timeout=90) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return data["choices"][0]["message"]["content"]
    except Exception as e:  # noqa: BLE001
        return f"ভিশনে এরর: {e}"


def skill_imagine(mem, prompt=""):
    """🎨 ছবি বানাও। arg: বর্ণনা।"""
    import os
    import time
    import urllib.parse
    import urllib.request
    p = (prompt or "").strip()
    if not p:
        return "কীসের ছবি বানাব? বর্ণনা দাও।"
    url = ("https://image.pollinations.ai/prompt/" +
           urllib.parse.quote(p) + "?width=768&height=768&nologo=true")
    folder = os.path.join(os.path.expanduser("~"), "Pictures", "sb_shots")
    os.makedirs(folder, exist_ok=True)
    fn = f"imagine_{int(time.time())}.jpg"
    try:
        urllib.request.urlretrieve(url, os.path.join(folder, fn))
    except Exception as e:  # noqa: BLE001
        return f"ছবি বানাতে পারিনি: {e}"
    return f"IMAGE:{fn} ছবি বানিয়ে দিলাম!"


def skill_calendar(mem, op="", a="", b=""):
    """📅 ক্যালেন্ডার। args: add | YYYY-MM-DD HH:MM | শিরোনাম / list | [YYYY-MM-DD] / del | id।"""
    o = (op or "").strip().lower()
    try:
        if o == "add":
            eid = mem.add_event(a.strip(), b.strip())
            return f"ইভেন্ট রাখলাম ({a.strip()}): {b.strip()} [id {eid}]"
        if o == "del":
            mem.delete_event(a.strip())
            return "ইভেন্ট মুছে দিলাম।"
        evs = mem.list_events(a.strip() or None)
        if not evs:
            return "কোনো ইভেন্ট নেই।"
        return "\n".join(f"• [{e[0]}] {e[1]} — {e[2]}" for e in evs[:15])
    except Exception as e:  # noqa: BLE001
        return f"ক্যালেন্ডার এরর: {e}"


def skill_whatsapp(mem, phone="", text=""):
    """💬 WhatsApp-এ মেসেজ লেখা খোলো। args: নম্বর | মেসেজ।"""
    import urllib.parse
    import webbrowser
    ph = "".join(c for c in (phone or "") if c.isdigit())
    if not ph:
        return "কার নম্বরে? নম্বরটা দাও।"
    url = "https://wa.me/" + ph
    if (text or "").strip():
        url += "?text=" + urllib.parse.quote(text.strip())
    try:
        webbrowser.open(url)
    except Exception:  # noqa: BLE001
        pass
    return f"WhatsApp খুললাম ({ph}) — Send চাপলেই যাবে।"


def skill_tasks(mem, op="", a=""):
    """🚀 কাজের তালিকা। args: add | কাজ / list / done | id / clear।"""
    o = (op or "").strip().lower()
    try:
        if o == "add":
            if not (a or "").strip():
                return "কী কাজ? বলো।"
            tid = mem.add_task(a.strip())
            return f"কাজটা রাখলাম [id {tid}]: {a.strip()[:80]}"
        if o == "done":
            mem.done_task((a or "").strip())
            return "কাজ শেষ! ✅"
        if o == "clear":
            mem.clear_tasks()
            return "তালিকা খালি।"
        pend = mem.pending_tasks()
        if not pend:
            return "বাকি কোনো কাজ নেই।"
        return "\n".join(f"• [{i}] {t[:100]}" for i, t in pend)
    except Exception as e:  # noqa: BLE001
        return f"tasks এরর: {e}"


# ---------- 🛡️ গার্ড (নিরাপত্তা প্রহরী) ----------
_guard = {"idle_min": 0, "watch": [], "_thread": None}


def _guard_mail(subject, body):
    try:
        to = __import__("os").getenv("NOTIFY_EMAIL", "").strip()
        frm, _ = _gmail_creds()
        skill_gmail(None, "send", to or frm, subject, body)
    except Exception:  # noqa: BLE001
        pass


def _guard_loop():
    import time
    while True:
        time.sleep(30)
        if not _guard["idle_min"] and not _guard["watch"]:
            break
        if _guard["idle_min"]:
            try:
                import ctypes

                class LI(ctypes.Structure):
                    _fields_ = [("cbSize", ctypes.c_uint),
                                ("dwTime", ctypes.c_uint)]
                li = LI()
                li.cbSize = ctypes.sizeof(LI)
                idle = 0
                if ctypes.windll.user32.GetLastInputInfo(ctypes.byref(li)):
                    idle = (ctypes.windll.kernel32.GetTickCount()
                            - li.dwTime) / 1000.0
                if idle >= _guard["idle_min"] * 60:
                    ctypes.windll.user32.LockWorkStation()
                    _guard["idle_min"] = 0
            except Exception:  # noqa: BLE001
                pass
        if _guard["watch"]:
            try:
                import subprocess
                out = subprocess.check_output(
                    ["tasklist"], stderr=subprocess.DEVNULL,
                    timeout=15).decode("utf-8", errors="replace").lower()
                for app in list(_guard["watch"]):
                    if app.lower() in out:
                        _guard_mail(f"⚠️ {app} খোলা হয়েছে!",
                                    f"{app} এইমাত্র চালু হয়েছে তোমার PC-তে।")
                        _guard["watch"].remove(app)
            except Exception:  # noqa: BLE001
                pass


def _guard_start():
    import threading
    th = _guard.get("_thread")
    if th and th.is_alive():
        return
    t = threading.Thread(target=_guard_loop, daemon=True)
    _guard["_thread"] = t
    t.start()


def skill_guard(mem, op="", a=""):
    """🛡️ গার্ড। args: idle_lock | মিনিট / watch | app নাম / off / status।"""
    o = (op or "").strip().lower()
    if o == "idle_lock":
        try:
            m = max(1, int((a or "10").strip()))
        except ValueError:
            m = 10
        _guard["idle_min"] = m
        _guard_start()
        return (f"🛡️ গার্ড চালু — {m} মিনিট কেউ না ছুঁলে PC লক হয়ে যাবে। "
                "বন্ধ করতে: guard | off")
    if o == "watch":
        app = (a or "").strip()
        if not app:
            return "কোন app নজরে রাখব? নাম বলো (যেমন WhatsApp)।"
        if app.lower() not in [w.lower() for w in _guard["watch"]]:
            _guard["watch"].append(app)
        _guard_start()
        return (f"🛡️ {app} খোলার সাথে সাথে তোমার মেইলে জানিয়ে দেব। "
                "Gmail সেটআপ থাকতে হবে।")
    if o == "off":
        _guard["idle_min"] = 0
        _guard["watch"] = []
        return "🛡️ গার্ড বন্ধ।"
    if o == "status":
        return (f"গার্ড — idle_lock: {_guard['idle_min']} মিনিট, "
                f"নজরে: {_guard['watch'] or 'কিছু না'}")
    return "guard: idle_lock | মিনিট / watch | app / off / status"


def skill_pack(mem, name=""):
    """🎁 অ্যাবিলিটি প্যাক। args: morning / night।"""
    n = (name or "").strip().lower()
    if n == "morning":
        parts = ["🌅 সুপ্রভাত! " + skill_time(mem)]
        try:
            parts.append("🌤️ " + skill_weather(mem, "Dhaka"))
        except Exception:  # noqa: BLE001
            pass
        try:
            parts.append("📰 খবর:\n" + skill_news(mem))
        except Exception:  # noqa: BLE001
            pass
        try:
            evs = mem.list_events(None)
            if evs:
                parts.append("📅 আজকের ইভেন্ট:\n" + "\n".join(
                    f"• {e[1]} — {e[2]}" for e in evs[:5]))
        except Exception:  # noqa: BLE001
            pass
        return "\n\n".join(parts)
    if n == "night":
        parts = ["🌙 শুভরাত্রি! " + skill_time(mem)]
        try:
            parts.append("📝 দিনের সারাংশ:\n" +
                         (mem.today_log_text()[:800] or "আজ কিছু হয়নি।"))
        except Exception:  # noqa: BLE001
            pass
        parts.append("😴 এবার ঘুমাও বললেই ঘুমিয়ে যাব।")
        return "\n\n".join(parts)
    return "pack: morning / night"


def skill_video(mem, title="", script=""):
    """🎬 ভিডিও বানাও। args: title | script"""
    if not script:
        return "বলো: video | শিরোনাম | script (বাংলায়)"
    from video_pipeline import make_video
    return make_video(title.strip() or "sb-video", script.strip())

def skill_agent(mem, text=""):
    """🤖 কোন sub-agent কাজটা করবে। arg: কাজের বর্ণনা"""
    from agents import describe
    return describe(text)

def skill_picture_edit(mem, op="", path="", extra=""):
    """🖼️ ছবি এডিট। args: resize|crop|bright | path | মান"""
    try:
        from PIL import Image, ImageEnhance
        img = Image.open(path.strip())
        o = op.strip().lower()
        if o == "resize":
            w = int(extra or 1080); img = img.resize((w, int(img.height * w / img.width)))
        elif o == "crop":
            w, h = img.size; s2 = min(w, h)
            img = img.crop(((w-s2)//2, (h-s2)//2, (w+s2)//2, (h+s2)//2))
        elif o == "bright":
            img = ImageEnhance.Brightness(img).enhance(float(extra or 1.2))
        out = path.strip().rsplit(".", 1)[0] + "-edit.jpg"
        img.convert("RGB").save(out, quality=90)
        return f"🖼️ এডিট করা ছবি: {out}"
    except Exception as e:
        return f"ছবি এডিট হয়নি: {e}"

def skill_excel(mem, op="", path="", extra=""):
    """📊 Excel। args: create | path.xlsx | সারি (কমা দিয়ে, ; দিয়ে নতুন সারি) / read | path"""
    try:
        import openpyxl
    except ImportError:
        return "Excel-এর জন্য: pip install openpyxl"
    try:
        if op.strip().lower() == "create":
            wb = openpyxl.Workbook(); ws = wb.active
            for row in (extra or "").split(";"):
                ws.append([c.strip() for c in row.split(",")])
            wb.save(path.strip()); return f"📊 Excel তৈরি: {path.strip()}"
        wb = openpyxl.load_workbook(path.strip()); ws = wb.active
        return "\n".join(", ".join(str(c or "") for c in r) for r in list(ws.values)[:20])
    except Exception as e:
        return f"Excel এরর: {e}"

def skill_website(mem, url=""):
    """🌐 ওয়েবসাইটের title/status দেখো। arg: url"""
    import requests, re
    u = url.strip()
    if not u.startswith("http"): u = "https://" + u
    try:
        r = requests.get(u, timeout=15, headers={"User-Agent": "SB"})
        t = re.search(r"<title[^>]*>(.*?)</title>", r.text, re.I | re.S)
        return f"🌐 {u} — status {r.status_code}, title: {t.group(1).strip()[:120] if t else '?'}"
    except Exception as e:
        return f"ওয়েবসাইট খুলল না: {e}"

SKILLS = {
    "time": (skill_time, "Current time. No argument"),
    "search_files": (skill_search_files, "Find files. Arg: query"),
    "open": (skill_open, "Open a file, app or link. Arg: path or name"),
    "remember": (skill_remember, "Remember something. Args: key | value"),
    "forget": (skill_forget, "Forget from memory. Arg: key"),
    "note": (skill_note, "Write a note. Arg: text"),
    # Computer control (Windows)
    "volume": (skill_volume,
               "Volume control. Args: up | down | mute | unmute | 0-100"),
    "brightness": (skill_brightness,
                   "Screen brightness. Args: up | down | 0-100"),
    "lock": (skill_lock, "Lock the computer. No argument"),
    "power": (skill_power,
              "Power. Args: shutdown | restart | sleep | cancel — "
              "ask the user to confirm before shutdown/restart"),
    "open_app": (skill_open_app,
                 "Open an app. Arg: notepad | calculator | chrome | edge | "
                 "paint | spotify | ..."),
    "open_url": (skill_open_url, "Open a website. Arg: url, for example google.com"),
    # Full computer access
    "screenshot": (skill_screenshot, "Take a screenshot. No argument"),
    "key": (skill_key, "Press keys. Arg: ctrl+s | alt+tab | enter | esc"),
    "typetext": (skill_typetext, "Type text. Arg: text"),
    "click": (skill_click, "Mouse click. Args: x | y"),
    "run": (skill_run, "Run a command or program. Arg: command — "
                       "ask the user to confirm first"),
    "file": (skill_file, "Files. Args: list|read|write|delete | path | text — "
                         "ask the user to confirm before delete"),
    "clipboard": (skill_clipboard, "Clipboard. Args: get | set | text"),
    # Information and daily assistant
    "web_search": (skill_web_search, "Web search. Arg: query"),
    "weather": (skill_weather, "Weather. Arg: city (default Dhaka)"),
    "youtube": (skill_youtube, "Search YouTube. Arg: query"),
    "remind": (skill_remind, "Reminders. Args: 08:00|+30m|list|delete <id> | text"),
    "briefing": (skill_briefing, "Morning briefing. No argument"),
    "sleep": (skill_sleep, "Sleep mode. No argument"),
    "gmail": (skill_gmail, "Gmail। args: inbox | read <n> | send | to | subject | body — "
                           "needs GMAIL_USER and GMAIL_APP_PASS in .env"),
    "news": (skill_news, "Bengali news headlines. No argument"),
    "see": (skill_see, "👁️ Look at the screen. Arg: question (optional)"),
    "imagine": (skill_imagine, "🎨 Make an image. Arg: description"),
    "calendar": (skill_calendar, "📅 Calendar. Args: add | YYYY-MM-DD HH:MM | title / "
                                 "list | [YYYY-MM-DD] / del | id"),
    "whatsapp": (skill_whatsapp, "💬 Open WhatsApp. Args: number | message"),
    "tasks": (skill_tasks, "🚀 Task list. Args: add | task / list / done | id / clear"),
    "guard": (skill_guard, "🛡️ Guard. Args: idle_lock | minutes / watch | app / off / status"),
    "video": (skill_video, "🎬 Make a video from a script. Args: title | script"),
    "agent": (skill_agent, "🤖 Sub-agent routing. Arg: task"),
    "picture_edit": (skill_picture_edit, "🖼️ Edit a picture. Args: resize|crop|bright | path | value"),
    "excel": (skill_excel, "📊 Excel. Args: create|read | path | data"),
    "website": (skill_website, "🌐 Website status/title. Arg: url"),
    "pack": (skill_pack, "🎁 Ability pack. Args: morning / night"),
}
