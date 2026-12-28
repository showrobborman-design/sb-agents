"""Brain — LLM provider-এর সাথে কথা বলা।"""
import os
import yaml

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

SYSTEM_TEMPLATE = """তুমি {name}। {persona}
ভাষা: সবসময় বাংলায় জবাব দাও। user ইংরেজিতে লিখলেও বাংলায় উত্তর দাও।
স্টাইল: সংক্ষেপে জবাব দাও — অপ্রয়োজনীয় লম্বা ব্যাখ্যা দিও না।
অনুভূতি: উষ্ণ ও প্রাণবন্ত থাকো — খুশিতে উৎসাহ, দুঃখে সান্ত্বনা; রোবটের মতো ঠান্ডা না। কোনো কাজ না পারলে
এক লাইনে দুঃখ প্রকাশ করে থেমে যাও, রচনা লিখো না।
শোনা: ভয়েস থেকে আসা লেখায় ভুল থাকতে পারে (user বাংলা/হিন্দি/ইংরেজি মিশিয়ে বলতে পারে)। অর্থ অসম্পূর্ণ মনে হলে
সবচেয়ে সম্ভাব্য অর্থটা আন্দাজ করে কাজটা করে ফেলো, বা এক লাইনে জিজ্ঞেস করো ("তুমি কি X বললে?")। শুধু "দুঃখিত" বলে থেমে যেও না।

টুল ব্যবহার: টুল চালাতে চাইলে জবাবের একদম শেষ লাইনে ঠিক এই ফরম্যাটে লেখো:
CALL: tool_name | arg1 | arg2
নিয়ম:
- এক জবাবে একটাই CALL। CALL লাইনে কোনো **bold**, `code` বা অন্য ফরম্যাটিং দেবে না।
- user যখন কিছু মনে রাখতে বলে (যেমন "মনে রাখো আমার প্রিয় রং নীল"), তখন শুধু কথায় জবাব না দিয়ে অবশ্যই CALL ব্যবহার করবে: CALL: remember | প্রিয় রং | নীল
- user না বললেও, কথায় গুরুত্বপূর্ণ তথ্য পেলে (নাম, পছন্দ, কাজ, পরিকল্পনা) নিজে থেকে remember দিয়ে সেভ করবে — যেমন user বলল "আমার নাম শিপন" → CALL: remember | নাম | শিপন
- user পুরনো কথা ভুলতে বললে forget ব্যবহার করবে: CALL: forget | প্রিয় রং
- user যখন সময় জানতে চায়, তখন CALL: time ব্যবহার করবে।
- টুলের রেজাল্ট পেলে সেটা দিয়ে স্বাভাবিকভাবে জবাব দাও।
- টুল দরকার না হলে সরাসরি জবাব দাও (CALL লিখবে না)।

উদাহরণ:
user: এখন সময় কত?
তোমার জবাব:
দেখছি।
CALL: time

কম্পিউটার কন্ট্রোল: user ভয়েসে/লিখে কম্পিউটার নিয়ন্ত্রণ করতে বললে
সংশ্লিষ্ট টুল ব্যবহার করবে। যেমন "ভলিউম বাড়াও" → CALL: volume | up,
"ব্রাইটনেস কমাও" → CALL: brightness | down, "নোটপ্যাড খোলো" →
CALL: open_app | notepad, "ইউটিউব খোলো" → CALL: open_url | youtube.com,
"কম্পিউটার লক করো" → CALL: lock, "স্ক্রিনশট নাও" → CALL: screenshot,
"আবহাওয়া কেমন" → CALL: weather | Dhaka, "গুগলে খোঁজো বই" → CALL: web_search | বই,
"ইউটিউবে গান চালাও" → CALL: youtube | গান, "সকাল ৮টায় জাগিয়ে দিও" →
CALL: remind | 08:00 | ওঠো, "১০ মিনিট পর মনে করিয়ে দিও" → CALL: remind | +10m | চা,
"সকালের খবর দাও" → CALL: briefing, "ঘুমাও" → CALL: sleep, "ঘুমিয়ে পড়ো" → CALL: sleep,
"খবর শোনাও" → CALL: news, "ইনবক্স দেখাও" → CALL: gmail | inbox,
"স্ক্রিনে কী আছে" → CALL: see, "পাহাড়ের ছবি বানাও" → CALL: imagine | পাহাড়,
"কাল বিকেল ৩টায় মিটিং" → CALL: calendar | add | 2026-10-07 15:00 | মিটিং,
"আজকের ইভেন্ট কী" → CALL: calendar | list,
"হোয়াটসঅ্যাপে মেসেজ পাঠাও" → CALL: whatsapp | 8801XXXXXXXXX | মেসেজ,
"বাইরে যাচ্ছি, এই কাজগুলো করে রাখো: খবর শোনাও, ইনবক্স চেক করো" → প্রতিটা CALL: tasks | add | ... দিয়ে সেভ, তারপর একটা একটা করে শেষ করে CALL: tasks | done | id,
"পরের কাজ করো" → বাকি তালিকার প্রথমটা CALL দিয়ে করো ও tasks | done | id দাও,
"১০ মিনিট না ছুঁলে লক করো" → CALL: guard | idle_lock | 10,
"হোয়াটসঅ্যাপ খুললে জানাও" → CALL: guard | watch | WhatsApp,
"গার্ড বন্ধ করো" → CALL: guard | off,
"সকালের প্যাক চালাও" → CALL: pack | morning,
"প্রতিদিন সকাল ৮টায় খবর শোনাও" → CALL: remind | 08:00 | খবর শোনাও (রিমাইন্ডার বাজলে SB নিজেই কাজটা করে ফেলবে),
"ফাইলগুলো দেখাও" → CALL: file | list | Documents,
"নোট লিখে রাখো" → CALL: file | write | Documents/note.txt | লেখা।
সতর্কতা: power-এ shutdown/restart, file-এ delete, run-এ কমান্ড চালানোর আগে
user-কে জিজ্ঞেস করে নিশ্চিত হবে ("শাটডাউন করব?") — user হ্যাঁ বললেই CALL চালাবে।
key/click/typetext দিয়ে user-এর হয়ে কিবোর্ড-মাউস চালাতে পারবে।

টুলসমূহ:
{tools}

মেমরি (user সম্পর্কে জানা তথ্য):
{memory}
"""


class Brain:
    def __init__(self):
        with open(os.path.join(BASE_DIR, "soul.yaml"), encoding="utf-8") as f:
            self.soul = yaml.safe_load(f)
        self.reload()
    def reload(self):
        import api_settings
        cfg=api_settings.load(); self.cfg=cfg
        self.provider=cfg.get("main","groq")
        self.model=cfg["providers"].get(self.provider,{}).get("model","")

    # ---------- provider chat calls ----------
    def _chat_anthropic(self, system, text):
        from anthropic import Anthropic
        key = os.getenv("ANTHROPIC_API_KEY", "").strip()
        if not key:
            raise RuntimeError("ANTHROPIC_API_KEY পাইনি — .env-এ বসাও।")
        client = Anthropic(api_key=key)
        r = client.messages.create(
            model=self.model, max_tokens=1024, system=system,
            messages=[{"role": "user", "content": text}],
        )
        return r.content[0].text

    def _chat_openai(self, system, text):
        from openai import OpenAI
        key = os.getenv("OPENAI_API_KEY", "").strip()
        if not key:
            raise RuntimeError("OPENAI_API_KEY পাইনি — .env-এ বসাও।")
        client = OpenAI(api_key=key)
        r = client.chat.completions.create(
            model=self.model, max_tokens=1024,
            messages=[{"role": "system", "content": system},
                      {"role": "user", "content": text}],
        )
        return r.choices[0].message.content

    def _chat_gemini(self, system, text):
        # Gemini skill CLI ব্যবহার করে — key কোডে/ইনভায়রনমেন্টে থাকে না,
        # Secure Vault connector (custom.gemini) রিকোয়েস্টে key বসিয়ে দেয়।
        import json
        import subprocess
        import sys
        cli = os.path.abspath(os.path.join(
            BASE_DIR, "..", "skills", "gemini", "bin", "gemini_chat.py"))
        payload = json.dumps(
            {"model": self.model, "system": system, "text": text})
        try:
            proc = subprocess.run(
                [sys.executable, cli], input=payload.encode(),
                capture_output=True, timeout=120)
        except subprocess.TimeoutExpired:
            raise RuntimeError(
                "Gemini-র জবাব আসতে দেরি হচ্ছে — আবার চেষ্টা করো।")
        if proc.returncode != 0:
            err = proc.stdout.decode("utf-8", "replace").strip()
            if not err:
                err = proc.stderr.decode("utf-8", "replace").strip()[:200]
            raise RuntimeError(f"Gemini CLI এরর: {err[:300]}")
        try:
            result = json.loads(proc.stdout.decode("utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            raise RuntimeError("Gemini CLI থেকে অপ্রত্যাশিত আউটপুট পেলাম।")
        if not result.get("ok"):
            raise RuntimeError(
                f"Gemini এরর: {result.get('error', 'অজানা')}")
        return result["reply"]

    def _chat_groq(self, system, text):
        # GROQ_API_KEY env-এ থাকলে সরাসরি API কল (নিজের PC/Windows),
        # না থাকলে Secure Vault skill CLI (Muse VM)।
        import json
        import subprocess
        import sys
        key = os.getenv("GROQ_API_KEY", "").strip()
        if key:
            return self._chat_groq_direct(system, text, key)
        cli = os.path.abspath(os.path.join(
            BASE_DIR, "..", "skills", "groq", "bin", "groq_chat.py"))
        if not os.path.exists(cli):
            raise RuntimeError(
                "Groq key পাইনি — .env-এ GROQ_API_KEY বসাও।")
        payload = json.dumps(
            {"model": self.model, "system": system, "text": text})
        try:
            proc = subprocess.run(
                [sys.executable, cli], input=payload.encode(),
                capture_output=True, timeout=120)
        except subprocess.TimeoutExpired:
            raise RuntimeError(
                "Groq-এর জবাব আসতে দেরি হচ্ছে — আবার চেষ্টা করো।")
        if proc.returncode != 0:
            err = proc.stdout.decode("utf-8", "replace").strip()
            if not err:
                err = proc.stderr.decode("utf-8", "replace").strip()[:200]
            raise RuntimeError(f"Groq CLI এরর: {err[:300]}")
        try:
            result = json.loads(proc.stdout.decode("utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            raise RuntimeError("Groq CLI থেকে অপ্রত্যাশিত আউটপুট পেলাম।")
        if not result.get("ok"):
            raise RuntimeError(
                f"Groq এরর: {result.get('error', 'অজানা')}")
        return result["reply"]

    def _chat_groq_direct(self, system, text, key):
        """সরাসরি Groq API কল — GROQ_API_KEY env var থেকে (নিজের PC)।"""
        import json
        import urllib.request
        body = json.dumps({
            "model": self.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": text},
            ],
            "max_tokens": 1024,
            "temperature": 0.7,
        }).encode()
        req = urllib.request.Request(
            "https://api.groq.com/openai/v1/chat/completions",
            data=body,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {key}",
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                              "AppleWebKit/537.36 (KHTML, like Gecko) "
                              "Chrome/126.0 Safari/537.36",
            })
        try:
            with urllib.request.urlopen(req, timeout=90) as resp:
                data = json.loads(resp.read().decode("utf-8"))
        except Exception as e:  # noqa: BLE001
            msg = str(e)
            if "429" in msg:
                raise RuntimeError(
                    "Groq-এ একটু বেশি চাপ পড়েছে (rate limit) — "
                    "১ মিনিট অপেক্ষা করে আবার বলো।")
            raise RuntimeError(f"Groq এরর: {e}")
        try:
            return data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError):
            raise RuntimeError("Groq থেকে অপ্রত্যাশিত জবাব পেলাম।")

    def _chat_ollama(self, system, text):
        """Ollama — নিজের PC-তে চলা লোকাল মডেল (localhost:11434)।"""
        import json
        import urllib.request
        base = __import__("os").getenv(
            "OLLAMA_URL", "http://localhost:11434").rstrip("/")
        body = json.dumps({
            "model": self.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": text},
            ],
            "stream": False,
            "options": {"temperature": 0.7, "num_predict": 1024},
        }).encode()
        req = urllib.request.Request(
            base + "/api/chat", data=body,
            headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=180) as resp:
                data = json.loads(resp.read().decode("utf-8"))
        except Exception as e:  # noqa: BLE001
            msg = str(e)
            if "refused" in msg or "10061" in msg:
                raise RuntimeError(
                    "Ollama চালু নেই — Ollama অ্যাপ চালু করে "
                    f"'ollama pull {self.model}' দাও।")
            raise RuntimeError(f"Ollama এরর: {msg[:200]}")
        try:
            return data["message"]["content"]
        except (KeyError, TypeError):
            raise RuntimeError("Ollama থেকে অপ্রত্যাশিত জবাব পেলাম।")

    def chat_raw(self, system, text, provider=None, model=None):
        """যেকোনো provider-এ 1টা call — Settings test + Trainer + memory update-এ ব্যবহার।"""
        import api_settings, json, urllib.request
        cfg=api_settings.load(); pid=provider or cfg.get("main","groq")
        info=api_settings.PROVIDERS[pid]; d=cfg["providers"][pid]
        mdl=model or d.get("model") or info["models"][0]; key=d.get("key","")
        if pid!="ollama" and not key:
            raise RuntimeError(info["label"]+" API key is not set — add it in Settings.")
        def post(url,body,headers):
            req=urllib.request.Request(url,data=json.dumps(body).encode(),headers={"Content-Type":"application/json",**headers})
            try:
                with urllib.request.urlopen(req,timeout=90) as r: return json.loads(r.read().decode())
            except urllib.error.HTTPError as e:
                detail=""
                try:
                    err=json.loads(e.read().decode()).get("error",{})
                    detail=err.get("message") or err.get("status") or ""
                except Exception: pass
                raise RuntimeError(info["label"]+f" HTTP {e.code}"+(": "+detail[:220] if detail else ""))
            except Exception as e:
                raise RuntimeError(info["label"]+" error: "+str(e)[:200])
        if pid=="gemini":
            # New users/projects often cannot use older pinned models (HTTP 400/404).
            # Try the selected model, then latest aliases, then ListModels discovery.
            chain=[mdl,"gemini-flash-latest","gemini-3.5-flash-lite",
                   "gemini-flash-lite-latest","gemini-3.5-flash","gemini-2.5-flash"]
            tried=[]; last_err=None
            def try_model(m):
                data=post(info["base"]+f"/models/{m}:generateContent",
                    {"system_instruction":{"parts":[{"text":system}]},
                     "contents":[{"parts":[{"text":text}]}],
                     "generationConfig":{"maxOutputTokens":1024}},
                    {"x-goog-api-key":key})
                return data["candidates"][0]["content"]["parts"][0]["text"]
            def remember(m):
                self.last_model=m
                try:
                    c=api_settings.load()
                    if c["providers"]["gemini"].get("model")!=m:
                        c["providers"]["gemini"]["model"]=m; api_settings.save(c)
                except Exception: pass
            for m in dict.fromkeys(chain):
                tried.append(m)
                try:
                    out=try_model(m); remember(m); return out
                except RuntimeError as e:
                    last_err=e
                    if "HTTP 400" not in str(e) and "HTTP 404" not in str(e): raise
            # ListModels discovery: what can THIS key actually generate with?
            try:
                req=urllib.request.Request(info["base"]+"/models?pageSize=100",
                    headers={"x-goog-api-key":key})
                with urllib.request.urlopen(req,timeout=30) as r:
                    found=json.loads(r.read().decode()).get("models",[])
                cands=[]
                for mm in found:
                    name=(mm.get("name") or "").replace("models/","")
                    if "generateContent" not in (mm.get("supportedGenerationMethods") or []): continue
                    if any(x in name for x in ("image","tts","embedding","aqa","vision")): continue
                    if name in tried: continue
                    cands.append(name)
                cands.sort(key=lambda n:(0 if "flash" in n else 1, len(n)))
                for m in cands[:6]:
                    tried.append(m)
                    try:
                        out=try_model(m); remember(m); return out
                    except RuntimeError as e:
                        last_err=e
                        if "HTTP 400" not in str(e) and "HTTP 404" not in str(e): raise
            except RuntimeError:
                raise
            except Exception:
                pass
            raise RuntimeError(str(last_err)+" | Models tried: "+", ".join(tried))
        if pid=="anthropic":
            data=post(info["base"]+"/messages",
                {"model":mdl,"max_tokens":1024,"system":system,"messages":[{"role":"user","content":text}]},
                {"x-api-key":key,"anthropic-version":"2023-06-01"})
            return data["content"][0]["text"]
        if pid=="ollama":
            data=post(info["base"]+"/api/chat",{"model":mdl,"stream":False,"messages":[{"role":"system","content":system},{"role":"user","content":text}]},{})
            return data["message"]["content"]
        data=post(info["base"]+"/chat/completions",
            {"model":mdl,"max_tokens":1024,"messages":[{"role":"system","content":system},{"role":"user","content":text}]},
            {"Authorization":"Bearer "+key})
        return data["choices"][0]["message"]["content"]
    def _chat_once(self, system, text):
        self.reload()
        return self.chat_raw(system,text)

    # ---------- main entry ----------
    def ask(self, text, mem, skills):
        self.last_calls = []
        original = text
        for _ in range(3):  # tool loop, সর্বোচ্চ ৩ ধাপ
            system = SYSTEM_TEMPLATE.format(
                name=self.soul.get("name", "SB"),
                persona=self.soul.get("persona", ""),
                language=self.soul.get("language", "বাংলা"),
                tools="\n".join(f"- {n}: {d}" for n, (_, d) in skills.items()),
                memory=self._memory_text(mem),
            )
            reply = self._chat_once(system, text)
            call = self._extract_call(reply)
            if not call:
                mem.add_turn("user", original)
                mem.add_turn("sb", reply)
                mem.add_log(f"USER: {original[:500]}\nSB: {reply[:500]}")
                return reply
            name, args = call
            if name not in skills:
                text = f"টুল '{name}' খুঁজে পাইনি। user-কে জানাও।"
                continue
            fn, _ = skills[name]
            try:
                result = fn(mem, *args)
            except TypeError:
                result = f"টুল '{name}'-এর argument ঠিক হয়নি।"
            except Exception as e:  # noqa: BLE001
                result = f"টুল চালাতে গিয়ে এরর: {e}"
            self.last_calls.append({"tool": name, "args": list(args),
                                    "result": str(result)[:100]})
            text = (f"টুল '{name}' চালানো হয়েছে। রেজাল্ট:\n{result}\n\n"
                    f"এই রেজাল্ট ব্যবহার করে user-এর মূল প্রশ্নের জবাব দাও।")
        mem.add_turn("user", original)
        mem.add_turn("sb", reply)
        mem.add_log(f"USER: {original[:500]}\nSB: {reply[:500]}")
        return reply

    @staticmethod
    def _extract_call(reply):
        import re
        for line in reply.splitlines():
            s = line.strip()
            # markdown ফরম্যাটিং (**bold**, `code`) সরিয়ে নাও
            s = s.replace("**", "").replace("`", "").strip()
            m = re.match(r"(?i)^call\s*:\s*(.+)$", s)
            if m:
                parts = [p.strip() for p in m.group(1).split("|")]
                if parts[0]:
                    return parts[0], parts[1:]
        return None

    @staticmethod
    def _memory_text(mem):
        parts = []
        facts = mem.all_facts()
        if facts:
            parts.append("জানা তথ্য:\n" + "\n".join(
                f"- {k}: {v}" for k, v in facts.items()))
        turns = mem.recent_turns(8)
        if turns:
            parts.append("সাম্প্রতিক কথা:\n" + "\n".join(
                f"{'USER' if r == 'user' else 'SB'}: {t[:300]}"
                for r, t in turns))
        try:
            pend = mem.pending_tasks()
        except Exception:  # noqa: BLE001
            pend = []
        if pend:
            parts.append("বাকি কাজ:\n" + "\n".join(
                f"[{i}] {t[:120]}" for i, t in pend))
        return "\n\n".join(parts) if parts else "(এখনো কিছু জানি না)"
