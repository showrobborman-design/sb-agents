"""SB Smart Features — memory layers, briefing, watchdog, long tasks, skill
drafts, tray/hotkey, Aponzon + Facebook agent tools, phone remote, camera
presence, meeting notes, focus, semantic file search, clipboard helper,
PC doctor, backup guard. Screen text English; spoken alerts Bengali.
Secrets live encrypted in ~/.sb/features.json (masked in UI, never in chat).
Face identity recognition is intentionally NOT implemented (no face
templates); camera support is opt-in presence detection only, local only.
"""
import base64, datetime, hashlib, io, json, math, os, re, secrets, shutil
import sqlite3, subprocess, sys, threading, time, urllib.request, urllib.error
import zipfile
from collections import Counter

import api_settings

SB_DIR = os.path.join(os.path.expanduser("~"), ".sb")
CFG_FILE = os.path.join(SB_DIR, "features.json")
_lock = threading.Lock()

DEFAULTS = {
    "toggles": {
        "memory": True, "screen_vision": True, "briefing": True,
        "watchdog": True, "long_task": True, "skill_learn": True,
        "tray": True, "hotkey": True, "autostart": False,
        "aponzon": False, "phone": True, "camera": False,
        "meeting": True, "focus": True, "file_search": True,
        "clipboard": True, "pc_doctor": True, "backup_guard": False,
        "fb_reply": False, "fb_ad_guard": False,
    },
    "hotkey": "ctrl+alt+s", "clipboard_hotkey": "ctrl+alt+c",
    "ram_alert_pct": 90, "cpu_alert_pct": 92,
    "aponzon_url": "https://aponzon.com.bd", "aponzon_token": "",
    "meta_token": "", "fb_page_id": "", "fb_ad_account": "",
    "ad_spend_alert": 0,
    "phone_pin_hash": "", "phone_pin_salt": "",
    "backup_repo": "", "backup_paths": [], "backup_time": "02:30",
    "focus_until": 0, "focus_minutes": 25,
    "last_briefing_day": "", "aponzon_last_orders": -1,
    "shop_off_migrated": False,
}
_SECRET_KEYS = ("aponzon_token", "meta_token")


def cfg_load():
    cfg = json.loads(json.dumps(DEFAULTS))
    try:
        with open(CFG_FILE, encoding="utf-8") as f:
            saved = json.load(f)
        for k, v in saved.items():
            if k == "toggles" and isinstance(v, dict):
                cfg["toggles"].update(v)
            else:
                cfg[k] = v
    except Exception:
        pass
    if not cfg.get("shop_off_migrated"):
        # Owner order 2026-12-28: website/order/boosting OFF by default.
        # Old saved configs (pre-order) are forced OFF once; turning a
        # toggle ON in Settings afterwards is the owner's explicit choice.
        for k in ("aponzon", "fb_reply", "fb_ad_guard"):
            cfg["toggles"][k] = False
    for k in _SECRET_KEYS:
        cfg[k] = api_settings._dec(cfg.get(k, "") or "")
    return cfg


def cfg_save(cfg):
    os.makedirs(SB_DIR, exist_ok=True)
    disk = json.loads(json.dumps(cfg))
    for k in _SECRET_KEYS:
        disk[k] = api_settings._enc(disk.get(k, "") or "")
    with _lock:
        with open(CFG_FILE, "w", encoding="utf-8") as f:
            json.dump(disk, f, ensure_ascii=False, indent=1)
    try:
        os.chmod(CFG_FILE, 0o600)
    except Exception:
        pass
    return cfg


def cfg_public():
    cfg = cfg_load()
    out = {k: v for k, v in cfg.items()
           if k not in _SECRET_KEYS and not k.startswith("phone_pin")}
    out["aponzon_token_masked"] = api_settings.masked(cfg["aponzon_token"])
    out["meta_token_masked"] = api_settings.masked(cfg["meta_token"])
    out["phone_pin_set"] = bool(cfg["phone_pin_hash"])
    out["focus_active"] = cfg["focus_until"] > time.time()
    out["focus_left_min"] = max(0, round((cfg["focus_until"] - time.time()) / 60, 1))
    return out


def cfg_update(data):
    cfg = cfg_load()
    if isinstance(data.get("toggles"), dict):
        for k, v in data["toggles"].items():
            if k in cfg["toggles"]:
                cfg["toggles"][k] = bool(v)
    for k in ("hotkey", "clipboard_hotkey", "aponzon_url", "fb_page_id",
              "fb_ad_account", "backup_repo", "backup_time"):
        if k in data and isinstance(data[k], str):
            cfg[k] = data[k].strip()
    for k in ("ram_alert_pct", "cpu_alert_pct", "ad_spend_alert", "focus_minutes"):
        if k in data:
            try:
                cfg[k] = float(data[k])
            except Exception:
                pass
    if isinstance(data.get("backup_paths"), list):
        cfg["backup_paths"] = [str(p)[:400] for p in data["backup_paths"][:50]]
    for k in _SECRET_KEYS:
        v = (data.get(k) or "").strip()
        if v and "••" not in v:
            cfg[k] = v
    pin = (data.get("phone_pin") or "").strip()
    if pin:
        if len(pin) < 4 or not pin.isdigit():
            raise ValueError("Phone PIN must be at least 4 digits")
        cfg["phone_pin_salt"] = secrets.token_hex(8)
        cfg["phone_pin_hash"] = hashlib.sha256(
            (cfg["phone_pin_salt"] + pin).encode()).hexdigest()
    cfg["shop_off_migrated"] = True
    if data.get("autostart_apply"):
        cfg["autostart_result"] = set_autostart(bool(cfg["toggles"]["autostart"]))
    cfg_save(cfg)
    return cfg_public()


def pin_ok(pin):
    cfg = cfg_load()
    if not cfg["phone_pin_hash"]:
        return False
    return hashlib.sha256((cfg["phone_pin_salt"] + str(pin or "")).encode()
                          ).hexdigest() == cfg["phone_pin_hash"]


# ---------------- storage ----------------
def _db(mem):
    conn = sqlite3.connect(mem.path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    with _lock:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS mem_long(id INTEGER PRIMARY KEY AUTOINCREMENT,
          text TEXT, tags TEXT, created REAL);
        CREATE TABLE IF NOT EXISTS mem_profile(key TEXT PRIMARY KEY,
          value TEXT, updated REAL);
        CREATE TABLE IF NOT EXISTS job_queue(id INTEGER PRIMARY KEY AUTOINCREMENT,
          task TEXT, agent TEXT, status TEXT, progress INTEGER, result TEXT,
          created REAL, updated REAL);
        CREATE TABLE IF NOT EXISTS skill_drafts(id INTEGER PRIMARY KEY AUTOINCREMENT,
          name TEXT, description TEXT, code TEXT, status TEXT, created REAL);
        CREATE TABLE IF NOT EXISTS sb_alerts(id INTEGER PRIMARY KEY AUTOINCREMENT,
          kind TEXT, text_en TEXT, text_bn TEXT, created REAL, seen INTEGER);
        CREATE TABLE IF NOT EXISTS meeting_notes(id INTEGER PRIMARY KEY AUTOINCREMENT,
          title TEXT, transcript TEXT, summary TEXT, actions TEXT, created REAL);
        CREATE TABLE IF NOT EXISTS file_index(path TEXT PRIMARY KEY, name TEXT,
          snippet TEXT, terms TEXT, updated REAL);
        CREATE TABLE IF NOT EXISTS fb_drafts(id INTEGER PRIMARY KEY AUTOINCREMENT,
          customer TEXT, incoming TEXT, draft TEXT, status TEXT, created REAL);
        CREATE TABLE IF NOT EXISTS backup_log(id INTEGER PRIMARY KEY AUTOINCREMENT,
          detail TEXT, created REAL);
        """)
        conn.commit()
    return conn


def _rows(conn, sql, args=()):
    return [dict(r) for r in conn.execute(sql, args).fetchall()]


# ---------------- 1. 4-layer memory ----------------
def memory4(mem):
    conn = _db(mem)
    profile = {r["key"]: r["value"] for r in _rows(conn, "SELECT * FROM mem_profile")}
    persona = {k[8:]: v for k, v in profile.items() if k.startswith("persona_")}
    habits = {k[6:]: v for k, v in profile.items() if k.startswith("habit_")}
    return {
        "session": [{"role": r, "text": t} for r, t in mem.recent_turns(12)],
        "long_term": _rows(conn, "SELECT * FROM mem_long ORDER BY id DESC LIMIT 100"),
        "profile": {k: v for k, v in profile.items()
                    if not k.startswith(("persona_", "habit_"))},
        "habits": habits,
        "persona": persona or {"name": "SB", "style": "Friendly, short answers",
                               "language": "Bengali first, English screen"},
        "facts": mem.all_facts(),
    }


def memory_save(mem, layer, text="", key="", value="", item_id=None):
    conn = _db(mem)
    with _lock:
        if layer == "long_term":
            if item_id:
                conn.execute("UPDATE mem_long SET text=? WHERE id=?", (text, item_id))
            else:
                conn.execute("INSERT INTO mem_long(text,tags,created) VALUES(?,?,?)",
                             (text, "", time.time()))
        elif layer in ("profile", "persona", "habit"):
            prefix = {"profile": "", "persona": "persona_", "habit": "habit_"}[layer]
            conn.execute("INSERT INTO mem_profile(key,value,updated) VALUES(?,?,?) "
                         "ON CONFLICT(key) DO UPDATE SET value=excluded.value,"
                         "updated=excluded.updated",
                         (prefix + key, value or text, time.time()))
        elif layer == "fact":
            mem.set(key, value or text)
        else:
            raise ValueError("Unknown memory layer")
        conn.commit()
    return memory4(mem)


def memory_delete(mem, layer, item_id=None, key=""):
    conn = _db(mem)
    with _lock:
        if layer == "long_term" and item_id:
            conn.execute("DELETE FROM mem_long WHERE id=?", (item_id,))
        elif layer in ("profile", "persona", "habit") and key:
            prefix = {"profile": "", "persona": "persona_", "habit": "habit_"}[layer]
            conn.execute("DELETE FROM mem_profile WHERE key=?", (prefix + key,))
        elif layer == "fact" and key:
            mem.delete(key)
        conn.commit()
    return memory4(mem)


def remember_parse(mem, text):
    """'মনে রাখো X' / 'remember X' -> long-term memory. Returns reply or None."""
    t = (text or "").strip()
    m = re.match(r"(?is)^(?:মনে\s*রাখো|মনে\s*রাখ|remember(?:\s+that)?|note\s+that)\s*[:,-]?\s*(.+)$", t)
    if not m or len(m.group(1).strip()) < 2:
        return None
    item = m.group(1).strip()
    memory_save(mem, "long_term", text=item)
    mem.add_note(item)
    return f"Saved to long-term memory: {item}"


def habit_inc(mem, agent_id):
    try:
        conn = _db(mem)
        row = conn.execute("SELECT value FROM mem_profile WHERE key=?",
                           ("habit_" + agent_id,)).fetchone()
        n = int(row[0]) + 1 if row and str(row[0]).isdigit() else 1
        memory_save(mem, "habit", key=agent_id, value=str(n))
    except Exception:
        pass


def memory_export_json(mem):
    return json.dumps({"exported": datetime.datetime.now().isoformat(),
                       "memory": memory4(mem)}, ensure_ascii=False, indent=1)


def _gh_repo_parts(url):
    m = re.search(r"github\.com[/:]([^/]+)/([^/\s.]+)", url or "")
    return (m.group(1), m.group(2)) if m else (None, None)


def _gh_api(method, path, token, body=None):
    req = urllib.request.Request(
        "https://api.github.com" + path, method=method,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Authorization": "Bearer " + token,
                 "Accept": "application/vnd.github+json",
                 "Content-Type": "application/json", "User-Agent": "SB-Agents"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.loads(r.read().decode() or "{}")
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read().decode() or "{}")
        except Exception:
            return e.code, {}


def github_put_file(repo_url, token, path, content_bytes, message):
    owner, repo = _gh_repo_parts(repo_url)
    if not owner or not token:
        return {"ok": False, "error": "GitHub repo/token is not set in Settings"}
    status, cur = _gh_api("GET", f"/repos/{owner}/{repo}/contents/{path}", token)
    body = {"message": message,
            "content": base64.b64encode(content_bytes).decode()}
    if status == 200 and cur.get("sha"):
        body["sha"] = cur["sha"]
    status, res = _gh_api("PUT", f"/repos/{owner}/{repo}/contents/{path}", token, body)
    if status in (200, 201):
        return {"ok": True, "path": path,
                "commit": (res.get("commit") or {}).get("sha", "")}
    return {"ok": False, "error": f"GitHub backup failed (HTTP {status}): "
            + str(res.get("message", ""))[:160]}


def memory_github_backup(mem):
    cfg = api_settings.load()
    gh = cfg.get("github", {})
    # Memory is personal: never push it to the public SB code repo.
    fcfg = cfg_load()
    repo = fcfg.get("backup_repo") or ""
    if not repo:
        return {"ok": False, "error": "Set a PRIVATE backup repo in Settings first "
                "(memory is personal, it is never pushed to the public SB repo)"}
    return github_put_file(repo, gh.get("token", ""), "sb-memory-backup.json",
                           memory_export_json(mem).encode(),
                           "SB memory backup " + str(datetime.date.today()))


# ---------------- alerts ----------------
def add_alert(mem, kind, text_en, text_bn, cooldown_min=60):
    conn = _db(mem)
    row = conn.execute("SELECT created FROM sb_alerts WHERE kind=? AND text_en=? "
                       "ORDER BY id DESC LIMIT 1", (kind, text_en)).fetchone()
    if row and time.time() - row[0] < cooldown_min * 60:
        return None
    with _lock:
        cur = conn.execute("INSERT INTO sb_alerts(kind,text_en,text_bn,created,seen)"
                           " VALUES(?,?,?,?,0)", (kind, text_en, text_bn, time.time()))
        conn.commit()
    return cur.lastrowid


def list_alerts(mem, unseen_only=False, limit=30):
    conn = _db(mem)
    sql = "SELECT * FROM sb_alerts" + (" WHERE seen=0" if unseen_only else "") \
        + " ORDER BY id DESC LIMIT ?"
    return _rows(conn, sql, (limit,))


def mark_alerts_seen(mem):
    conn = _db(mem)
    with _lock:
        conn.execute("UPDATE sb_alerts SET seen=1")
        conn.commit()
    return {"ok": True}


def focus_active():
    cfg = cfg_load()
    return bool(cfg["toggles"].get("focus")) and cfg["focus_until"] > time.time()


# ---------------- system stats / PC doctor ----------------
def system_stats():
    out = {"cpu_pct": None, "ram_pct": None, "ram_used_gb": None,
           "ram_total_gb": None, "disk_free_gb": None, "top": [],
           "source": "unavailable"}
    try:
        import psutil
        vm = psutil.virtual_memory()
        out.update(cpu_pct=round(psutil.cpu_percent(interval=0.3), 1),
                   ram_pct=vm.percent,
                   ram_used_gb=round(vm.used / 1e9, 2),
                   ram_total_gb=round(vm.total / 1e9, 2),
                   source="psutil")
        procs = []
        for p in psutil.process_iter(["name", "memory_info", "cpu_percent"]):
            try:
                procs.append({"name": p.info["name"] or "?",
                              "ram_mb": round((p.info["memory_info"].rss if p.info["memory_info"] else 0) / 1e6),
                              "cpu_pct": p.info["cpu_percent"] or 0})
            except Exception:
                pass
        out["top"] = sorted(procs, key=lambda x: x["ram_mb"], reverse=True)[:8]
    except Exception:
        try:  # Linux fallback (also used in tests)
            info = {}
            for line in open("/proc/meminfo"):
                k, _, v = line.partition(":")
                info[k] = int(v.split()[0]) * 1024
            total, avail = info["MemTotal"], info.get("MemAvailable", info["MemFree"])
            out.update(ram_pct=round(100 * (1 - avail / total), 1),
                       ram_used_gb=round((total - avail) / 1e9, 2),
                       ram_total_gb=round(total / 1e9, 2), source="/proc")
            load1 = os.getloadavg()[0]
            out["cpu_pct"] = round(min(100, 100 * load1 / (os.cpu_count() or 1)), 1)
            r = subprocess.run(["ps", "-eo", "comm,rss,%cpu", "--sort=-rss"],
                               capture_output=True, text=True, timeout=10)
            for line in r.stdout.splitlines()[1:9]:
                parts = line.split()
                if len(parts) >= 3:
                    out["top"].append({"name": parts[0],
                                       "ram_mb": round(int(parts[1]) / 1024),
                                       "cpu_pct": float(parts[2])})
        except Exception as e:
            out["error"] = str(e)[:160]
    try:
        out["disk_free_gb"] = round(shutil.disk_usage(
            os.path.expanduser("~")).free / 1e9, 1)
    except Exception:
        pass
    return out


def pc_doctor():
    st = system_stats()
    reasons = []
    if (st["ram_pct"] or 0) >= 90:
        reasons.append("RAM is almost full — close heavy apps or browser tabs")
    elif (st["ram_pct"] or 0) >= 75:
        reasons.append("RAM use is high")
    if (st["cpu_pct"] or 0) >= 90:
        reasons.append("CPU is saturated — one app is likely stuck or rendering")
    if st["top"] and st["top"][0]["ram_mb"] > 3000:
        reasons.append(f"{st['top'][0]['name']} is using "
                       f"{st['top'][0]['ram_mb']} MB RAM, the most right now")
    if (st["disk_free_gb"] or 99) < 5:
        reasons.append("Disk space is very low — Windows slows down below 5 GB free")
    if not reasons:
        reasons.append("No obvious bottleneck: RAM, CPU and disk look healthy")
    return {**st, "diagnosis": reasons}


# ---------------- Aponzon (read-only) ----------------
def aponzon_summary():
    cfg = cfg_load()
    if not cfg["toggles"].get("aponzon"):
        return {"connected": False, "status": "Aponzon watch is OFF in Settings"}
    if not cfg["aponzon_token"]:
        return {"connected": False,
                "status": "Not connected — add the Aponzon read-only token in Settings"}
    url = cfg["aponzon_url"].rstrip("/") + "/api/sb/summary"
    req = urllib.request.Request(url, headers={
        "Authorization": "Bearer " + cfg["aponzon_token"],
        "Accept": "application/json", "User-Agent": "SB-Agents"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            data = json.loads(r.read().decode() or "{}")
        return {"connected": True, "status": "Connected (read-only)", **data}
    except urllib.error.HTTPError as e:
        return {"connected": False,
                "status": f"Not connected — Aponzon API returned HTTP {e.code} "
                          "(the /api/sb/summary endpoint or token is not ready)"}
    except Exception as e:
        return {"connected": False, "status": f"Not connected — {str(e)[:140]}"}


# ---------------- Facebook Agent: reply drafts + ad guard ----------------
def fb_draft_create(mem, brain, customer, incoming):
    if not cfg_load()["toggles"].get("fb_reply"):
        return {"ok": False,
                "error": "Facebook reply drafts are OFF in Settings (default OFF)"}
    draft = ""
    if brain:
        try:
            draft = brain.chat_raw(
                "You draft short, polite customer replies for the Aponzon shop "
                "Facebook page, in the customer's language. Draft only.",
                f"Customer {customer} wrote: {incoming}\nWrite one reply draft.")
        except Exception:
            draft = ""
    if not draft:
        draft = (f"Hello {customer}, thank you for your message. "
                 "We will reply with the details shortly. — Aponzon")
    conn = _db(mem)
    with _lock:
        cur = conn.execute("INSERT INTO fb_drafts(customer,incoming,draft,status,created)"
                           " VALUES(?,?,?,'pending_approval',?)",
                           (customer, incoming, draft, time.time()))
        conn.commit()
    return {"id": cur.lastrowid, "draft": draft, "status": "pending_approval",
            "note": "Draft only — nothing is sent without your Approve"}


def fb_drafts(mem):
    return _rows(_db(mem), "SELECT * FROM fb_drafts ORDER BY id DESC LIMIT 50")


def fb_draft_decide(mem, draft_id, approve):
    conn = _db(mem)
    row = conn.execute("SELECT * FROM fb_drafts WHERE id=?", (draft_id,)).fetchone()
    if not row:
        return {"ok": False, "error": "Draft not found"}
    if not approve:
        with _lock:
            conn.execute("UPDATE fb_drafts SET status='rejected' WHERE id=?", (draft_id,))
            conn.commit()
        return {"ok": True, "status": "rejected", "sent": False}
    cfg = cfg_load()
    if not cfg["toggles"].get("fb_reply"):
        return {"ok": False, "sent": False,
                "error": "Facebook reply drafts are OFF in Settings (default OFF)"}
    sent, note = False, ("Approved. Facebook is not connected (no Meta token/page id "
                         "in Settings), so nothing was sent — copy the draft to send it.")
    if cfg["meta_token"] and cfg["fb_page_id"]:
        # Send only now, after explicit approval, via the official Graph API.
        body = json.dumps({"recipient": {"id": row["customer"]},
                           "message": {"text": row["draft"]}}).encode()
        req = urllib.request.Request(
            f"https://graph.facebook.com/v21.0/{cfg['fb_page_id']}/messages",
            data=body, headers={"Authorization": "Bearer " + cfg["meta_token"],
                                "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                json.loads(r.read().decode() or "{}")
            sent, note = True, "Approved and sent via Facebook Graph API"
        except Exception as e:
            note = f"Approved, but sending failed: {str(e)[:160]}"
    with _lock:
        conn.execute("UPDATE fb_drafts SET status=? WHERE id=?",
                     ("sent" if sent else "approved_not_sent", draft_id))
        conn.commit()
    return {"ok": True, "status": "sent" if sent else "approved_not_sent",
            "sent": sent, "note": note}


def fb_ad_guard(mem=None):
    """Read-only ad watch. Never starts/stops/edits any ad."""
    cfg = cfg_load()
    if not cfg["toggles"].get("fb_ad_guard"):
        return {"connected": False, "status": "Ad guard is OFF in Settings"}
    if not cfg["meta_token"] or not cfg["fb_ad_account"]:
        return {"connected": False,
                "status": "Not connected — add Meta token + ad account id in Settings"}
    acct = cfg["fb_ad_account"]
    if not acct.startswith("act_"):
        acct = "act_" + acct
    url = (f"https://graph.facebook.com/v21.0/{acct}/insights"
           "?fields=spend,impressions,clicks,ctr&date_preset=today")
    req = urllib.request.Request(url, headers={
        "Authorization": "Bearer " + cfg["meta_token"]})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            data = json.loads(r.read().decode() or "{}")
        row = (data.get("data") or [{}])[0]
        spend = float(row.get("spend") or 0)
        alerts = []
        limit = float(cfg.get("ad_spend_alert") or 0)
        if limit and spend >= limit:
            alerts.append(f"Today's ad spend {spend} reached your alert limit {limit}")
            if mem:
                add_alert(mem, "fb_ad", alerts[-1],
                          "আজকের বিজ্ঞাপনের খরচ আপনার সতর্ক সীমায় পৌঁছেছে।")
        return {"connected": True, "status": "Connected (read-only, never edits ads)",
                "today": row, "alerts": alerts}
    except Exception as e:
        return {"connected": False, "status": f"Not connected — {str(e)[:160]}"}


# ---------------- 3. morning briefing ----------------
def briefing(mem, include_news=False):
    cfg = cfg_load()
    now = datetime.datetime.now()
    hour = now.hour
    greet_en = "Good morning" if hour < 12 else "Good afternoon" if hour < 18 else "Good evening"
    greet_bn = "শুভ সকাল" if hour < 12 else "শুভ বিকেল" if hour < 18 else "শুভ সন্ধ্যা"
    name = mem.get("user_name") or ""
    yesterday = now.date() - datetime.timedelta(days=1)
    ylog = ""
    try:
        p = os.path.join(mem.log_dir, f"{yesterday}.md")
        if os.path.isfile(p):
            ylog = open(p, encoding="utf-8").read()[-600:]
    except Exception:
        pass
    reminders = []
    try:
        reminders = [r[1] for r in mem.list_reminders()][:5]
    except Exception:
        pass
    pending = []
    try:
        pending = [t for _, t in mem.pending_tasks()][:5]
    except Exception:
        pass
    # Website/order watch is OFF by default: no check, no mention.
    ap = aponzon_summary() if cfg["toggles"].get("aponzon") else None
    ap_en = ""
    if ap is not None:
        ap_en = (f"Aponzon: {ap.get('orders_today', '?')} orders today, "
                 f"low stock: {ap.get('low_stock', '?')}" if ap["connected"]
                 else "Aponzon: not connected")
    news = ""
    if include_news:
        try:
            from skills import skill_news
            news = str(skill_news(mem))[:500]
        except Exception:
            news = ""
    en = [f"{greet_en}{', ' + name if name else ''}. It is "
          f"{now.strftime('%I:%M %p, %A %d %B')}.",
          ("Yesterday: " + ylog.replace("\n", " ")[:300]) if ylog
          else "No work log from yesterday.",
          "Reminders: " + ("; ".join(reminders) if reminders else "none"),
          "Pending tasks: " + ("; ".join(pending) if pending else "none")]
    if ap_en:
        en.append(ap_en)
    if news:
        en.append("News: " + news)
    bn = (f"{greet_bn}। এখন সময় {now.strftime('%I:%M')}। "
          + ("গতকালের কাজের লগ আছে। " if ylog else "")
          + (f"আপনার {len(reminders)}টা রিমাইন্ডার আছে। " if reminders else "")
          + (f"{len(pending)}টা কাজ বাকি আছে। " if pending else "")
          + (("আপনজন সংযুক্ত আছে।" if ap["connected"] else "আপনজন এখনো সংযুক্ত নয়।")
             if ap is not None else ""))
    return {"enabled": bool(cfg["toggles"].get("briefing")),
            "text_en": "\n".join(en), "text_bn": bn,
            "aponzon_connected": bool(ap and ap["connected"])}


# ---------------- 4. proactive watchdog ----------------
def watchdog_check(mem):
    cfg = cfg_load()
    if not cfg["toggles"].get("watchdog"):
        return {"enabled": False, "alerts": []}
    new = []
    st = system_stats()
    if (st["ram_pct"] or 0) >= float(cfg["ram_alert_pct"]):
        top = st["top"][0]["name"] if st["top"] else "an app"
        if add_alert(mem, "ram", f"RAM {st['ram_pct']}% full — {top} uses the most",
                     "র‍্যাম প্রায় ভরে গেছে, সাবধান।"):
            new.append("ram")
    if (st["cpu_pct"] or 0) >= float(cfg["cpu_alert_pct"]):
        if add_alert(mem, "cpu", f"CPU {st['cpu_pct']}% busy",
                     "সিপিইউ খুব ব্যস্ত আছে।"):
            new.append("cpu")
    try:
        for r in mem.due_reminders():
            if add_alert(mem, "deadline", f"Reminder due: {r}",
                         "একটা রিমাইন্ডারের সময় হয়েছে।", cooldown_min=180):
                new.append("deadline")
    except Exception:
        pass
    ap = aponzon_summary() if cfg["toggles"].get("aponzon") else None
    if ap and ap["connected"]:
        orders = ap.get("orders_today")
        if isinstance(orders, (int, float)):
            last = cfg.get("aponzon_last_orders", -1)
            if last >= 0 and orders > last:
                if add_alert(mem, "aponzon_order",
                             f"New Aponzon order! Orders today: {orders}",
                             "আপনজনে নতুন অর্ডার এসেছে!", cooldown_min=5):
                    new.append("aponzon_order")
            cfg["aponzon_last_orders"] = orders
            cfg_save(cfg)
        low = ap.get("low_stock")
        if low:
            if add_alert(mem, "aponzon_stock", f"Aponzon low stock: {low}",
                         "আপনজনে কিছু পণ্যের স্টক কমে গেছে।", cooldown_min=360):
                new.append("aponzon_stock")
    return {"enabled": True, "new_alerts": new, "stats": st,
            "aponzon": ap or {"connected": False, "status": "OFF (default)"},
            "focus_muted": focus_active()}


_watchdog_started = False
def start_watchdog(mem, interval=180):
    global _watchdog_started
    if _watchdog_started:
        return
    _watchdog_started = True
    def loop():
        while True:
            try:
                watchdog_check(mem)
                backup_daily_check(mem)
            except Exception:
                pass
            time.sleep(interval)
    threading.Thread(target=loop, daemon=True).start()


# ---------------- 5. long-task durable queue ----------------
_executor = None
_job_started = False

def set_job_executor(fn):
    global _executor
    _executor = fn


def job_enqueue(mem, task, agent=""):
    conn = _db(mem)
    with _lock:
        cur = conn.execute("INSERT INTO job_queue(task,agent,status,progress,result,"
                           "created,updated) VALUES(?,?,'queued',0,'',?,?)",
                           (task, agent, time.time(), time.time()))
        conn.commit()
    return {"id": cur.lastrowid, "status": "queued"}


def job_list(mem, limit=30):
    return _rows(_db(mem), "SELECT * FROM job_queue ORDER BY id DESC LIMIT ?", (limit,))


def _job_update(mem, jid, **kw):
    conn = _db(mem)
    sets = ", ".join(f"{k}=?" for k in kw) + ", updated=?"
    with _lock:
        conn.execute(f"UPDATE job_queue SET {sets} WHERE id=?",
                     (*kw.values(), time.time(), jid))
        conn.commit()


def start_job_worker(mem):
    """Durable: jobs left 'running' by a restart go back to 'queued'."""
    global _job_started
    conn = _db(mem)
    with _lock:
        conn.execute("UPDATE job_queue SET status='queued',progress=0 "
                     "WHERE status='running'")
        conn.commit()
    if _job_started:
        return
    _job_started = True
    def loop():
        while True:
            try:
                if not cfg_load()["toggles"].get("long_task") or _executor is None:
                    time.sleep(3); continue
                row = _db(mem).execute(
                    "SELECT * FROM job_queue WHERE status='queued' "
                    "ORDER BY id LIMIT 1").fetchone()
                if not row:
                    time.sleep(2); continue
                jid, task, agent = row["id"], row["task"], row["agent"]
                _job_update(mem, jid, status="running", progress=10)
                try:
                    _job_update(mem, jid, progress=50)
                    result = str(_executor(task, agent))[:4000]
                    _job_update(mem, jid, status="done", progress=100, result=result)
                    add_alert(mem, "job_done", f"Long task finished: {task[:80]}",
                              "আপনার বড় কাজটা শেষ হয়েছে।", cooldown_min=1)
                except Exception as e:
                    _job_update(mem, jid, status="failed", progress=100,
                                result=str(e)[:500])
                    add_alert(mem, "job_failed", f"Long task failed: {task[:80]}",
                              "বড় কাজটা শেষ করা যায়নি।", cooldown_min=1)
            except Exception:
                time.sleep(3)
    threading.Thread(target=loop, daemon=True).start()


# ---------------- 6. self-learned skill drafts (approve first) ----------------
_DANGEROUS_CODE = ("os.system", "subprocess", "eval(", "exec(", "shutil.rmtree",
                   "os.remove", "socket", "urllib", "requests.", "open(")

def skill_draft_create(mem, brain, name, description):
    name = re.sub(r"[^a-z0-9_]", "_", (name or "new_skill").lower())[:40]
    code = ""
    if brain:
        try:
            code = brain.chat_raw(
                "Write one small safe Python function for SB. No network, no "
                "file deletion, no subprocess. Return code only.",
                f"Skill name: {name}\nWhat it should do: {description}")
            code = re.sub(r"^```(?:python)?|```$", "", code.strip(),
                          flags=re.M).strip()
        except Exception:
            code = ""
    if not code:
        code = (f'def skill_{name}(mem, arg=""):\n'
                f'    """{description}"""\n'
                f'    return "Draft skill {name}: not implemented yet — "\n'
                f'           "edit me in the skills folder."\n')
    conn = _db(mem)
    with _lock:
        cur = conn.execute("INSERT INTO skill_drafts(name,description,code,status,created)"
                           " VALUES(?,?,?,'pending_approval',?)",
                           (name, description, code, time.time()))
        conn.commit()
    warnings = [d for d in _DANGEROUS_CODE if d in code]
    return {"id": cur.lastrowid, "name": name, "code": code,
            "status": "pending_approval", "warnings": warnings,
            "note": "Draft only — SB will not run it. Approve to install."}


def skill_drafts(mem):
    return _rows(_db(mem), "SELECT * FROM skill_drafts ORDER BY id DESC LIMIT 50")


def skill_draft_decide(mem, draft_id, approve):
    conn = _db(mem)
    row = conn.execute("SELECT * FROM skill_drafts WHERE id=?", (draft_id,)).fetchone()
    if not row:
        return {"ok": False, "error": "Draft not found"}
    if not approve:
        with _lock:
            conn.execute("UPDATE skill_drafts SET status='rejected' WHERE id=?", (draft_id,))
            conn.commit()
        return {"ok": True, "status": "rejected"}
    folder = os.path.join(SB_DIR, "skills")
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, row["name"] + ".py")
    with open(path, "w", encoding="utf-8") as f:
        f.write("# Installed after owner approval. SB does not auto-run this file;\n"
                "# it is loaded only when wired into skills.py by the owner/developer.\n"
                + row["code"] + "\n")
    with _lock:
        conn.execute("UPDATE skill_drafts SET status='installed' WHERE id=?", (draft_id,))
        conn.commit()
    return {"ok": True, "status": "installed", "path": path}


# ---------------- 2. screen vision plan (capture only on demand) ----------------
def screen_plan(brain, task):
    """Screenshot -> vision model -> click/type plan. Nothing is executed here."""
    cfg = cfg_load()
    if not cfg["toggles"].get("screen_vision"):
        return {"ok": False, "error": "Screen vision is OFF in Settings"}
    try:
        from PIL import ImageGrab
        img = ImageGrab.grab()
    except Exception as e:
        return {"ok": False, "error": f"Screen capture is not available here: {str(e)[:140]}"}
    width, height = img.size
    img.thumbnail((1280, 1280))
    buf = io.BytesIO(); img.save(buf, format="PNG")
    b64 = base64.b64encode(buf.getvalue()).decode()
    prompt = (f"Task: {task}\nScreen size {width}x{height}. Reply with ONLY a JSON "
              'list of steps: [{"action":"click","x":0,"y":0,"why":"..."},'
              '{"action":"type","text":"...","why":"..."},'
              '{"action":"key","text":"enter","why":"..."}]. '
              "Coordinates in the original screen size. No dangerous steps.")
    acfg = api_settings.load()
    gem = api_settings.next_key_from(acfg["providers"].get("gemini", {}))
    groq = api_settings.next_key_from(acfg["providers"].get("groq", {}))
    text = ""
    try:
        if gem:
            body = json.dumps({"contents": [{"parts": [
                {"text": prompt},
                {"inline_data": {"mime_type": "image/png", "data": b64}}]}]}).encode()
            req = urllib.request.Request(
                "https://generativelanguage.googleapis.com/v1beta/models/"
                "gemini-2.5-flash:generateContent", data=body,
                headers={"x-goog-api-key": gem, "Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=90) as r:
                data = json.loads(r.read().decode())
            text = data["candidates"][0]["content"]["parts"][0]["text"]
        elif groq:
            body = json.dumps({"model": "meta-llama/llama-4-scout-17b-16e-instruct",
                "messages": [{"role": "user", "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url":
                     {"url": "data:image/png;base64," + b64}}]}],
                "max_tokens": 900}).encode()
            req = urllib.request.Request(
                "https://api.groq.com/openai/v1/chat/completions", data=body,
                headers={"Authorization": "Bearer " + groq,
                         "Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=90) as r:
                data = json.loads(r.read().decode())
            text = data["choices"][0]["message"]["content"]
        else:
            return {"ok": False, "error": "Vision needs a Gemini or Groq key in Settings"}
    except Exception as e:
        return {"ok": False, "error": f"Vision model failed: {str(e)[:180]}"}
    m = re.search(r"\[.*\]", text, re.S)
    try:
        steps = json.loads(m.group(0)) if m else []
    except Exception:
        steps = []
    steps = [s for s in steps if isinstance(s, dict)
             and s.get("action") in ("click", "type", "key")][:12]
    return {"ok": True, "steps": steps, "screen": [width, height],
            "note": "Plan only — review it, then Execute. Dangerous steps need a confirm code."}


def screen_execute(task, steps, confirm_code=""):
    import guardrail
    blob = task + " " + json.dumps(steps)
    if guardrail.needs_confirm(blob):
        if not confirm_code:
            return {"ok": False, "needs_confirm": True,
                    "error": guardrail.request_confirm(task[:80])}
        if not guardrail.check_confirm(confirm_code, task[:80]):
            return {"ok": False, "error": "Confirm code is wrong or expired"}
    try:
        import pyautogui
    except Exception as e:
        return {"ok": False, "error": f"Mouse/keyboard control is not available: {str(e)[:140]}"}
    done = []
    for s in steps[:12]:
        a = s.get("action")
        if a == "click":
            pyautogui.click(int(s.get("x", 0)), int(s.get("y", 0)))
        elif a == "type":
            pyautogui.typewrite(str(s.get("text", ""))[:500], interval=0.01)
        elif a == "key":
            pyautogui.press(str(s.get("text", "enter")).lower()[:20])
        else:
            continue
        done.append(a)
        time.sleep(0.4)
    guardrail.audit(f"screen_execute: {task[:80]}", f"steps={done}")
    return {"ok": True, "executed": done}


# ---------------- 7. tray + hotkey + autostart ----------------
_tray_state = {"running": False, "error": "", "hotkey": False, "hotkey_error": ""}
_hotkey_events = []

def set_autostart(on):
    if sys.platform != "win32":
        return "Auto-start setting saved; it applies on Windows only"
    try:
        import winreg
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                             r"Software\Microsoft\Windows\CurrentVersion\Run",
                             0, winreg.KEY_SET_VALUE)
        if on:
            exe = sys.executable if getattr(sys, "frozen", False) else \
                os.path.abspath(sys.argv[0])
            winreg.SetValueEx(key, "SB Agents", 0, winreg.REG_SZ, f'"{exe}"')
        else:
            try:
                winreg.DeleteValue(key, "SB Agents")
            except FileNotFoundError:
                pass
        winreg.CloseKey(key)
        return "Auto-start ON" if on else "Auto-start OFF"
    except Exception as e:
        return f"Auto-start failed: {str(e)[:140]}"


def start_tray(on_show=None, on_quit=None):
    cfg = cfg_load()
    if not cfg["toggles"].get("tray"):
        _tray_state["error"] = "Tray is OFF in Settings"
        return _tray_state
    if _tray_state["running"]:
        return _tray_state
    try:
        import pystray
        from PIL import Image
        icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sb.png")
        image = Image.open(icon_path) if os.path.isfile(icon_path) else \
            Image.new("RGB", (64, 64), (14, 165, 233))
        menu = pystray.Menu(
            pystray.MenuItem("Open SB", lambda i, it: on_show() if on_show else None),
            pystray.MenuItem("Quit SB", lambda i, it: (i.stop(), on_quit() if on_quit else None)))
        icon = pystray.Icon("SB Agents", image, "SB Agents", menu)
        threading.Thread(target=icon.run, daemon=True).start()
        _tray_state.update(running=True, error="")
    except Exception as e:
        _tray_state.update(running=False,
                           error=f"Tray unavailable here: {str(e)[:140]}")
    return _tray_state


def start_hotkeys(on_voice=None, on_clipboard=None):
    cfg = cfg_load()
    if not cfg["toggles"].get("hotkey"):
        _tray_state["hotkey_error"] = "Hotkey is OFF in Settings"
        return _tray_state
    if _tray_state["hotkey"]:
        return _tray_state
    def conv(hk):
        return "+".join(f"<{p}>" if p in ("ctrl", "alt", "shift", "cmd") else p
                        for p in hk.lower().split("+"))
    try:
        from pynput import keyboard
        def voice():
            _hotkey_events.append({"kind": "voice", "t": time.time()})
            if on_voice:
                on_voice()
        def clip():
            _hotkey_events.append({"kind": "clipboard", "t": time.time()})
            if on_clipboard:
                on_clipboard()
        listener = keyboard.GlobalHotKeys(
            {conv(cfg["hotkey"]): voice,
             conv(cfg["clipboard_hotkey"]): clip})
        listener.daemon = True
        listener.start()
        _tray_state.update(hotkey=True, hotkey_error="")
    except Exception as e:
        _tray_state.update(hotkey=False,
                           hotkey_error=f"Hotkey unavailable here: {str(e)[:140]}")
    return _tray_state


def tray_status():
    cfg = cfg_load()
    return {**_tray_state, "hotkey_combo": cfg["hotkey"],
            "clipboard_combo": cfg["clipboard_hotkey"],
            "events": _hotkey_events[-5:]}


# ---------------- meeting notes ----------------
def meeting_save(mem, brain, title, transcript):
    transcript = (transcript or "").strip()
    if len(transcript) < 20:
        return {"ok": False, "error": "Transcript is too short"}
    summary, actions = "", []
    if brain:
        try:
            out = brain.chat_raw(
                "Summarise this meeting in English. Format exactly:\n"
                "SUMMARY: <3-5 lines>\nACTIONS:\n- <action> (owner if said)",
                transcript[:12000])
            m = re.search(r"SUMMARY:\s*(.*?)\nACTIONS:\s*(.*)", out, re.S)
            if m:
                summary = m.group(1).strip()
                actions = [a.strip("- ").strip() for a in m.group(2).splitlines()
                           if a.strip().startswith("-")]
            else:
                summary = out[:800]
        except Exception:
            summary = ""
    if not summary:  # extractive fallback, no invented content
        sentences = re.split(r"(?<=[.!?।])\s+", transcript)
        summary = " ".join(sentences[:4])[:700]
        actions = [s.strip() for s in sentences
                   if re.search(r"(?i)\b(will|todo|action|deadline|must)\b|করতে হবে|দায়িত্ব", s)][:10]
    conn = _db(mem)
    with _lock:
        cur = conn.execute("INSERT INTO meeting_notes(title,transcript,summary,actions,created)"
                           " VALUES(?,?,?,?,?)",
                           (title or "Meeting", transcript[:30000], summary,
                            json.dumps(actions, ensure_ascii=False), time.time()))
        conn.commit()
    mem.add_note(f"Meeting {title}: {summary[:200]}")
    return {"ok": True, "id": cur.lastrowid, "summary": summary, "actions": actions}


def meeting_list(mem):
    rows = _rows(_db(mem), "SELECT id,title,summary,actions,created FROM meeting_notes "
                           "ORDER BY id DESC LIMIT 30")
    for r in rows:
        try:
            r["actions"] = json.loads(r["actions"] or "[]")
        except Exception:
            r["actions"] = []
    return rows


def transcribe_audio(file_bytes, filename="audio.webm"):
    key = api_settings.next_key_from(
        api_settings.load()["providers"].get("groq", {}))
    if not key:
        return {"ok": False, "error": "Meeting transcription needs a Groq key in Settings"}
    try:
        import requests
        r = requests.post(
            "https://api.groq.com/openai/v1/audio/transcriptions",
            headers={"Authorization": "Bearer " + key},
            files={"file": (filename, file_bytes)},
            data={"model": "whisper-large-v3-turbo", "response_format": "json"},
            timeout=120)
        j = r.json()
        if r.status_code != 200:
            return {"ok": False, "error": str(j)[:200]}
        return {"ok": True, "text": (j.get("text") or "").strip()}
    except Exception as e:
        return {"ok": False, "error": str(e)[:200]}


# ---------------- focus mode ----------------
def focus_start(mem, minutes):
    cfg = cfg_load()
    minutes = max(1, min(240, int(minutes or cfg["focus_minutes"])))
    cfg["focus_until"] = time.time() + minutes * 60
    cfg["focus_minutes"] = minutes
    cfg_save(cfg)
    def remind():
        time.sleep(minutes * 60)
        if cfg_load()["focus_until"] <= time.time() + 5:
            add_alert(mem, "focus_break",
                      f"Focus session done ({minutes} min) — take a break",
                      "ফোকাস শেষ, একটু বিরতি নিন।", cooldown_min=1)
    threading.Thread(target=remind, daemon=True).start()
    return {"ok": True, "minutes": minutes,
            "note": "Alerts are muted during focus (they still appear in the list)"}


def focus_stop():
    cfg = cfg_load(); cfg["focus_until"] = 0; cfg_save(cfg)
    return {"ok": True}


# ---------------- semantic file search (local TF-IDF) ----------------
_TEXT_EXT = {".txt", ".md", ".py", ".js", ".json", ".csv", ".log", ".html",
             ".css", ".yaml", ".yml", ".ini", ".bat", ".php"}

def _terms(text):
    return Counter(re.findall(r"[a-z0-9\u0980-\u09ff]{2,}", (text or "").lower()))


def file_index_build(mem, folders=None, max_files=3000):
    home = os.path.expanduser("~")
    folders = folders or [os.path.join(home, d) for d in
                          ("Documents", "Desktop", "Downloads")]
    conn = _db(mem)
    count = 0
    with _lock:
        for folder in folders:
            if not os.path.isdir(folder):
                continue
            for root, dirs, files in os.walk(folder):
                dirs[:] = [d for d in dirs if not d.startswith(".")
                           and d not in ("node_modules", "__pycache__")]
                for fn in files:
                    if count >= max_files:
                        break
                    path = os.path.join(root, fn)
                    if os.path.splitext(fn)[1].lower() not in _TEXT_EXT:
                        continue
                    try:
                        if os.path.getsize(path) > 2_000_000:
                            continue
                        text = open(path, encoding="utf-8", errors="ignore").read(6000)
                    except Exception:
                        continue
                    conn.execute(
                        "INSERT INTO file_index(path,name,snippet,terms,updated) "
                        "VALUES(?,?,?,?,?) ON CONFLICT(path) DO UPDATE SET "
                        "name=excluded.name,snippet=excluded.snippet,"
                        "terms=excluded.terms,updated=excluded.updated",
                        (path, fn, text[:400],
                         json.dumps(dict(_terms(fn + " " + text))), time.time()))
                    count += 1
        conn.commit()
    return {"ok": True, "indexed": count, "folders": folders}


def file_search(mem, query, limit=10):
    rows = _rows(_db(mem), "SELECT * FROM file_index")
    if not rows:
        return {"ok": False, "error": "File index is empty — press Build index first",
                "results": []}
    q = _terms(query)
    if not q:
        return {"ok": False, "error": "Empty search", "results": []}
    df = Counter()
    docs = []
    for r in rows:
        terms = Counter(json.loads(r["terms"] or "{}"))
        docs.append((r, terms))
        for t in terms:
            df[t] += 1
    n = len(docs)
    def vec(terms):
        return {t: (1 + math.log(c)) * (math.log((n + 1) / (df[t] + 1)) + 1)
                for t, c in terms.items() if t in df}
    qv = vec(q)
    qn = math.sqrt(sum(v * v for v in qv.values())) or 1
    scored = []
    for r, terms in docs:
        dv = vec(terms)
        dn = math.sqrt(sum(v * v for v in dv.values())) or 1
        score = sum(qv[t] * dv.get(t, 0) for t in qv) / (qn * dn)
        if score > 0:
            scored.append({"path": r["path"], "name": r["name"],
                           "score": round(score, 3), "snippet": r["snippet"][:220]})
    scored.sort(key=lambda x: x["score"], reverse=True)
    return {"ok": True, "results": scored[:limit], "indexed": n}


# ---------------- clipboard helper ----------------
def clipboard_get():
    try:
        import pyperclip
        return {"ok": True, "text": pyperclip.paste() or ""}
    except Exception as e:
        return {"ok": False, "error": f"Clipboard read unavailable: {str(e)[:120]}",
                "text": ""}


def clipboard_set(text):
    try:
        import pyperclip
        pyperclip.copy(text)
        return {"ok": True}
    except Exception as e:
        return {"ok": False, "error": str(e)[:140]}


def clipboard_help(brain, action, text):
    text = (text or "").strip()
    if not text:
        got = clipboard_get()
        text = got.get("text", "").strip()
        if not text:
            return {"ok": False, "error": got.get("error") or "Clipboard is empty"}
    prompts = {
        "translate": "Translate this to Bengali if it is English, otherwise to "
                     "English. Return only the translation.",
        "summary": "Summarise this in 3 short lines, same language. Return only the summary.",
        "fix": "Fix spelling and grammar, keep the meaning and language. "
               "Return only the corrected text.",
    }
    if action not in prompts:
        return {"ok": False, "error": "Unknown clipboard action"}
    if brain:
        try:
            out = brain.chat_raw(prompts[action], text[:8000])
            return {"ok": True, "action": action, "input": text[:500], "result": out}
        except Exception as e:
            if action != "fix":
                return {"ok": False, "error": f"Needs a working API key: {str(e)[:160]}"}
    if action == "fix":  # local basic fix, honestly labelled
        out = re.sub(r"\s+", " ", text).strip()
        out = re.sub(r"\s+([,.!?])", r"\1", out)
        out = out[:1].upper() + out[1:]
        if out and out[-1] not in ".!?।":
            out += "."
        return {"ok": True, "action": action, "input": text[:500], "result": out,
                "note": "Basic local fix (no API key used)"}
    return {"ok": False, "error": "This needs an API key in Settings"}


# ---------------- camera presence (opt-in, local, no face identity) ----------------
def camera_presence(image_b64):
    """Detect that a person/face is present. No identity, no face template,
    image is processed in memory and never uploaded or stored."""
    cfg = cfg_load()
    if not cfg["toggles"].get("camera"):
        return {"ok": False, "error": "Camera is OFF in Settings (opt-in)"}
    try:
        import cv2
        import numpy as np
    except Exception:
        return {"ok": False, "present": None,
                "error": "Camera detection library (OpenCV) is not available in this build"}
    try:
        raw = base64.b64decode(re.sub(r"^data:image/\w+;base64,", "", image_b64 or ""))
        arr = np.frombuffer(raw, dtype=np.uint8)
        img = cv2.imdecode(arr, cv2.IMREAD_GRAYSCALE)
        if img is None:
            return {"ok": False, "error": "Could not read camera image"}
        cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
        faces = cascade.detectMultiScale(img, 1.1, 5, minSize=(60, 60))
        return {"ok": True, "present": len(faces) > 0, "faces": int(len(faces)),
                "note": "Presence only — SB does not identify who it is, "
                        "and the image was not stored or uploaded"}
    except Exception as e:
        return {"ok": False, "error": str(e)[:180]}


# ---------------- backup guard ----------------
def backup_now(mem):
    cfg = cfg_load()
    paths = [p for p in cfg.get("backup_paths", []) if os.path.exists(p)]
    if not paths:
        return {"ok": False, "error": "No backup files/folders set in Settings"}
    repo = cfg.get("backup_repo") or ""
    token = api_settings.load().get("github", {}).get("token", "")
    if not repo or not token:
        return {"ok": False, "error": "Set a PRIVATE backup repo + GitHub token in Settings"}
    owner, name = _gh_repo_parts(repo)
    status, info = _gh_api("GET", f"/repos/{owner}/{name}", token)
    if status != 200:
        return {"ok": False, "error": f"Backup repo not reachable (HTTP {status})"}
    if not info.get("private"):
        return {"ok": False, "error": "Refused: that repo is PUBLIC. Important files "
                "must go to a private repo only."}
    buf = io.BytesIO()
    added = 0
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for p in paths:
            if os.path.isfile(p) and os.path.getsize(p) < 20_000_000:
                z.write(p, os.path.basename(p)); added += 1
            elif os.path.isdir(p):
                for root, dirs, files in os.walk(p):
                    dirs[:] = [d for d in dirs if not d.startswith(".")]
                    for fn in files:
                        fp = os.path.join(root, fn)
                        if os.path.getsize(fp) < 20_000_000 and added < 500:
                            z.write(fp, os.path.relpath(fp, os.path.dirname(p)))
                            added += 1
    if not added:
        return {"ok": False, "error": "Nothing small enough to back up was found"}
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M")
    res = github_put_file(repo, token, f"sb-backup-{stamp}.zip", buf.getvalue(),
                          "SB backup guard " + stamp)
    conn = _db(mem)
    with _lock:
        conn.execute("INSERT INTO backup_log(detail,created) VALUES(?,?)",
                     (json.dumps({**res, "files": added}), time.time()))
        conn.commit()
    return {**res, "files": added}


def backup_list(mem):
    cfg = cfg_load()
    repo, token = cfg.get("backup_repo") or "", \
        api_settings.load().get("github", {}).get("token", "")
    owner, name = _gh_repo_parts(repo)
    if not owner or not token:
        return {"ok": False, "error": "Backup repo/token is not set", "backups": []}
    status, items = _gh_api("GET", f"/repos/{owner}/{name}/contents/", token)
    if status != 200 or not isinstance(items, list):
        return {"ok": False, "error": f"Could not list backups (HTTP {status})",
                "backups": []}
    return {"ok": True, "backups": [i["name"] for i in items
                                    if i.get("name", "").startswith("sb-backup-")]}


def backup_restore(mem, filename):
    if not re.match(r"^sb-backup-[\w-]+\.zip$", filename or ""):
        return {"ok": False, "error": "Bad backup name"}
    cfg = cfg_load()
    repo, token = cfg.get("backup_repo") or "", \
        api_settings.load().get("github", {}).get("token", "")
    owner, name = _gh_repo_parts(repo)
    status, info = _gh_api("GET", f"/repos/{owner}/{name}/contents/{filename}", token)
    if status != 200 or not info.get("content"):
        return {"ok": False, "error": f"Backup not found (HTTP {status})"}
    dest = os.path.join(SB_DIR, "restored", filename[:-4])
    os.makedirs(dest, exist_ok=True)
    data = base64.b64decode(info["content"])
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        for member in z.namelist():  # zip-slip guard
            target = os.path.realpath(os.path.join(dest, member))
            if not target.startswith(os.path.realpath(dest)):
                return {"ok": False, "error": "Unsafe path inside backup zip"}
        z.extractall(dest)
    return {"ok": True, "restored_to": dest,
            "note": "Restored into a safe folder — nothing was overwritten"}


_last_backup_day = ""
def backup_daily_check(mem):
    global _last_backup_day
    cfg = cfg_load()
    if not cfg["toggles"].get("backup_guard"):
        return
    now = datetime.datetime.now()
    if now.strftime("%H:%M") >= cfg.get("backup_time", "02:30") \
            and _last_backup_day != str(now.date()):
        _last_backup_day = str(now.date())
        backup_now(mem)
