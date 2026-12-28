"""Memory — SQLite-ভিত্তিক মেমরি (thread-safe)।"""
import os
import sqlite3
import threading
import time


def _base_dir():
    import sys
    if getattr(sys, "frozen", False):
        # PyInstaller .exe: মেমরি %USERPROFILE%/.sb-তে (temp-এ মুছে যেত)
        d = os.path.join(os.path.expanduser("~"), ".sb")
        os.makedirs(d, exist_ok=True)
        return d
    return os.path.dirname(os.path.abspath(__file__))


BASE_DIR = _base_dir()


class Memory:
    def __init__(self, path=None):
        self.path = path or os.path.join(BASE_DIR, "jarvis.db")
        self._lock = threading.Lock()
        self.db = sqlite3.connect(self.path, check_same_thread=False)
        with self._lock:
            self.db.execute(
                "CREATE TABLE IF NOT EXISTS facts "
                "(key TEXT PRIMARY KEY, value TEXT, updated REAL)"
            )
            self.db.execute(
                "CREATE TABLE IF NOT EXISTS notes "
                "(id INTEGER PRIMARY KEY AUTOINCREMENT, text TEXT, created REAL)"
            )
            self.db.execute(
                "CREATE TABLE IF NOT EXISTS turns "
                "(id INTEGER PRIMARY KEY AUTOINCREMENT, role TEXT, "
                "text TEXT, created REAL)"
            )
            self.db.commit()
        # ডেইলি লগ ডিরেক্টরি (Muse-এর daily notes-এর মতো)
        self.log_dir = os.path.join(BASE_DIR, "memory")
        os.makedirs(self.log_dir, exist_ok=True)

    def get(self, key, default=None):
        with self._lock:
            row = self.db.execute(
                "SELECT value FROM facts WHERE key=?", (key,)).fetchone()
        return row[0] if row else default

    def set(self, key, value):
        with self._lock:
            self.db.execute(
                "INSERT INTO facts(key, value, updated) VALUES(?,?,?) "
                "ON CONFLICT(key) DO UPDATE SET value=excluded.value, "
                "updated=excluded.updated",
                (key, value, time.time()),
            )
            self.db.commit()

    def delete(self, key):
        with self._lock:
            self.db.execute("DELETE FROM facts WHERE key=?", (key,))
            self.db.commit()

    def all_facts(self):
        with self._lock:
            return dict(self.db.execute(
                "SELECT key, value FROM facts").fetchall())

    def add_note(self, text):
        with self._lock:
            self.db.execute(
                "INSERT INTO notes(text, created) VALUES(?,?)",
                (text, time.time()))
            self.db.commit()

    # ---------- কথোপকথনের ইতিহাস (short-term memory) ----------
    def add_turn(self, role, text):
        """একটা কথা সেভ করা। role: 'user' বা 'sb'।"""
        text = (text or "").strip()
        if not text:
            return
        with self._lock:
            self.db.execute(
                "INSERT INTO turns(role, text, created) VALUES(?,?,?)",
                (role, text[:2000], time.time()))
            # শেষ ৪০টা রেখে পুরনো মুছে ফেলো
            self.db.execute(
                "DELETE FROM turns WHERE id NOT IN "
                "(SELECT id FROM turns ORDER BY id DESC LIMIT 40)")
            self.db.commit()

    def recent_turns(self, n=10):
        """শেষ nটা কথা (পুরনো→নতুন)।"""
        with self._lock:
            rows = self.db.execute(
                "SELECT role, text FROM turns ORDER BY id DESC LIMIT ?",
                (n,)).fetchall()
        return [(r, t) for r, t in reversed(rows)]

    # ---------- ডেইলি লগ ----------
    def add_log(self, text):
        """দিনের ফাইলে লগ লেখা: memory/YYYY-MM-DD.md"""
        day = time.strftime("%Y-%m-%d")
        ts = time.strftime("%H:%M")
        path = os.path.join(self.log_dir, f"{day}.md")
        with self._lock:
            with open(path, "a", encoding="utf-8") as f:
                f.write(f"\n## {ts}\n{text.strip()}\n")

    def close(self):
        with self._lock:
            self.db.close()

    # ---------- ড্যাশবোর্ড প্যানেলের জন্য ----------
    def notes_count(self):
        with self._lock:
            row = self.db.execute("SELECT COUNT(*) FROM notes").fetchone()
        return row[0] if row else 0

    def turns_count(self):
        with self._lock:
            row = self.db.execute("SELECT COUNT(*) FROM turns").fetchone()
        return row[0] if row else 0

    def recent_notes(self, n=20):
        with self._lock:
            rows = self.db.execute(
                "SELECT text, created FROM notes ORDER BY id DESC LIMIT ?",
                (n,)).fetchall()
        return [{"text": t, "created": c} for t, c in rows]

    def today_log_text(self):
        day = time.strftime("%Y-%m-%d")
        path = os.path.join(self.log_dir, f"{day}.md")
        try:
            with open(path, encoding="utf-8") as f:
                return f.read().strip()
        except FileNotFoundError:
            return ""

    # ---------- রিমাইন্ডার ----------
    def _ensure_reminders(self):
        with self._lock:
            self.db.execute(
                "CREATE TABLE IF NOT EXISTS reminders "
                "(id INTEGER PRIMARY KEY AUTOINCREMENT, text TEXT, "
                "due REAL, repeat TEXT, done INTEGER DEFAULT 0, "
                "created REAL)")
            self.db.commit()
            self.db.execute(
                "CREATE TABLE IF NOT EXISTS events "
                "(id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT, "
                "when_text TEXT, created REAL)")
            self.db.commit()
            self.db.execute(
                "CREATE TABLE IF NOT EXISTS tasks "
                "(id INTEGER PRIMARY KEY AUTOINCREMENT, text TEXT, "
                "done INTEGER DEFAULT 0, created REAL)")
            self.db.commit()

    def add_reminder(self, text, due_ts, repeat=None):
        """রিমাইন্ডার যোগ করা। repeat: 'daily' বা None।"""
        self._ensure_reminders()
        with self._lock:
            self.db.execute(
                "INSERT INTO reminders(text, due, repeat, created) "
                "VALUES(?,?,?,?)",
                (text.strip(), due_ts, repeat, time.time()))
            self.db.commit()

    def list_reminders(self):
        self._ensure_reminders()
        with self._lock:
            rows = self.db.execute(
                "SELECT id, text, due, repeat FROM reminders "
                "WHERE done=0 ORDER BY due").fetchall()
        return [{"id": i, "text": t, "due": d, "repeat": r}
                for i, t, d, r in rows]

    def due_reminders(self):
        """এখন বাজে এমন রিমাইন্ডার নিয়ে নাও (daily হলে পরের দিনে ঠেলে দাও)।"""
        self._ensure_reminders()
        now = time.time()
        with self._lock:
            rows = self.db.execute(
                "SELECT id, text, repeat FROM reminders "
                "WHERE done=0 AND due<=?", (now,)).fetchall()
            out = []
            for i, t, r in rows:
                out.append(t)
                if r == "daily":
                    self.db.execute(
                        "UPDATE reminders SET due=due+86400 WHERE id=?", (i,))
                else:
                    self.db.execute(
                        "UPDATE reminders SET done=1 WHERE id=?", (i,))
            self.db.commit()
        return out

    def delete_reminder(self, rid):
        self._ensure_reminders()
        with self._lock:
            self.db.execute("DELETE FROM reminders WHERE id=?", (rid,))
            self.db.commit()

    # ---------- ক্যালেন্ডার ----------
    def add_event(self, when_text, title):
        self._ensure_reminders()
        with self._lock:
            cur = self.db.execute(
                "INSERT INTO events (title, when_text, created) "
                "VALUES (?, ?, ?)", (title, when_text, time.time()))
            self.db.commit()
            return cur.lastrowid

    def list_events(self, day=None):
        self._ensure_reminders()
        with self._lock:
            if day:
                cur = self.db.execute(
                    "SELECT id, when_text, title FROM events "
                    "WHERE when_text LIKE ? ORDER BY when_text LIMIT 30",
                    (day + "%",))
            else:
                cur = self.db.execute(
                    "SELECT id, when_text, title FROM events "
                    "ORDER BY when_text LIMIT 30")
            return cur.fetchall()

    def delete_event(self, eid):
        self._ensure_reminders()
        with self._lock:
            self.db.execute("DELETE FROM events WHERE id=?", (eid,))
            self.db.commit()

    # ---------- কাজের তালিকা (autopilot) ----------
    def add_task(self, text):
        self._ensure_reminders()
        with self._lock:
            cur = self.db.execute(
                "INSERT INTO tasks (text, created) VALUES (?, ?)",
                (text, time.time()))
            self.db.commit()
            return cur.lastrowid

    def pending_tasks(self):
        self._ensure_reminders()
        with self._lock:
            cur = self.db.execute(
                "SELECT id, text FROM tasks WHERE done=0 ORDER BY id")
            return cur.fetchall()

    def done_task(self, tid):
        self._ensure_reminders()
        with self._lock:
            self.db.execute("UPDATE tasks SET done=1 WHERE id=?", (tid,))
            self.db.commit()

    def clear_tasks(self):
        self._ensure_reminders()
        with self._lock:
            self.db.execute("DELETE FROM tasks")
            self.db.commit()
