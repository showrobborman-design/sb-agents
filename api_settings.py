"""API Settings — Groq/Gemini/ChatGPT/Claude + popular API slot।
Key local config-এ (~/.sb/api_config.json + .env sync), masked দেখায়, chat-এ নয়।"""
import base64, hashlib, json, os, secrets, time
BASE_DIR=os.path.dirname(os.path.abspath(__file__))
CFG_DIR=os.path.join(os.path.expanduser("~"),".sb"); CFG=os.path.join(CFG_DIR,"api_config.json")
PROVIDERS={
 "groq":{"label":"Groq","color":"#f97316","env":"GROQ_API_KEY","models":["openai/gpt-oss-120b","llama-3.3-70b-versatile","llama-3.1-8b-instant"],"base":"https://api.groq.com/openai/v1"},
 "gemini":{"label":"Google Gemini","color":"#4285f4","env":"GEMINI_API_KEY","models":["gemini-flash-latest","gemini-3.5-flash-lite","gemini-flash-lite-latest","gemini-3.5-flash","gemini-2.5-flash"],"base":"https://generativelanguage.googleapis.com/v1beta"},
 "openai":{"label":"ChatGPT (OpenAI)","color":"#10a37f","env":"OPENAI_API_KEY","models":["gpt-4o-mini","gpt-4o","gpt-4.1-mini"],"base":"https://api.openai.com/v1"},
 "anthropic":{"label":"Claude (Anthropic)","color":"#d97757","env":"ANTHROPIC_API_KEY","models":["claude-sonnet-4-5","claude-haiku-4-5","claude-opus-4-5"],"base":"https://api.anthropic.com/v1"},
 "deepseek":{"label":"DeepSeek","color":"#4d6bfe","env":"DEEPSEEK_API_KEY","models":["deepseek-chat","deepseek-reasoner"],"base":"https://api.deepseek.com/v1"},
 "xai":{"label":"Grok (xAI)","color":"#e7e7e7","env":"XAI_API_KEY","models":["grok-4","grok-3-mini"],"base":"https://api.x.ai/v1"},
 "mistral":{"label":"Mistral","color":"#ff7000","env":"MISTRAL_API_KEY","models":["mistral-small-latest","mistral-large-latest"],"base":"https://api.mistral.ai/v1"},
 "openrouter":{"label":"OpenRouter","color":"#8b5cf6","env":"OPENROUTER_API_KEY","models":["openai/gpt-4o-mini","google/gemini-2.5-flash","anthropic/claude-sonnet-4.5"],"base":"https://openrouter.ai/api/v1"},
 "ollama":{"label":"Ollama (Local, free)","color":"#94a3b8","env":"","models":["qwen2.5:7b","llama3.1:8b"],"base":"http://localhost:11434"},
}

# --- key encryption (machine-bound local key; plain key file-e thake na) ---
_KEYF=os.path.join(CFG_DIR,".machine_key")
def _mkey():
    os.makedirs(CFG_DIR,exist_ok=True)
    try:
        with open(_KEYF,"rb") as f: return f.read()
    except Exception:
        k=secrets.token_bytes(32)
        with open(_KEYF,"wb") as f: f.write(k)
        try: os.chmod(_KEYF,0o600)
        except Exception: pass
        return k
def _enc(text):
    if not text: return ""
    data=text.encode(); ks=b""
    while len(ks)<len(data): ks+=hashlib.sha256(_mkey()+len(ks).to_bytes(4,"big")).digest()
    return "enc:"+base64.b64encode(bytes(a^b for a,b in zip(data,ks))).decode()
def _dec(text):
    if not text: return ""
    if not text.startswith("enc:"): return text
    data=base64.b64decode(text[4:]); ks=b""
    while len(ks)<len(data): ks+=hashlib.sha256(_mkey()+len(ks).to_bytes(4,"big")).digest()
    return bytes(a^b for a,b in zip(data,ks)).decode()
MAX_KEYS=20
def effective_main(cfg):
    """Main Brain that can actually answer. If the saved main has no key
    but another provider does (e.g. user selected Gemini and pasted its
    key, while an old default 'groq' stayed saved), use the keyed one —
    preferring Gemini — instead of failing with 'Groq API not set'."""
    main=cfg.get("main","groq")
    if main not in PROVIDERS: main="groq"
    if main=="ollama": return main
    if next_key_from(cfg.get("providers",{}).get(main,{})): return main
    for pid in ("gemini","groq","openai","anthropic","deepseek","xai","mistral","openrouter"):
        if next_key_from(cfg.get("providers",{}).get(pid,{})): return pid
    return main
def load():
    cfg={"main":"groq","providers":{},"github":{"repo":"https://github.com/showrobborman-design/sb-agents","token":"","branch":"main"},"trainer":{"enabled":True,"time":"03:00"}}
    _saved=False
    try:
        with open(CFG,encoding="utf-8") as f: cfg.update(json.load(f)); _saved=True
    except Exception: pass
    for pid,p in PROVIDERS.items():
        d=cfg["providers"].setdefault(pid,{})
        d.setdefault("model",p["models"][0])
        if "keys" not in d:
            old=_dec(d.get("key","")) or (os.getenv(p["env"],"").strip() if p["env"] else "")
            d["keys"]=[{"key":old,"cooldown_until":0,"fails":0}] if old else []
        d["keys"]=[{"key":_dec(k.get("key","")),"cooldown_until":k.get("cooldown_until",0),"fails":k.get("fails",0)} for k in d["keys"][:MAX_KEYS]]
        d["key"]=next_key_from(d)
    cfg.setdefault("github",{})
    if not cfg["github"].get("repo"):
        cfg["github"]["repo"]="https://github.com/showrobborman-design/sb-agents"
    cfg["github"].setdefault("branch","main")
    if cfg.get("github",{}).get("token"): cfg["github"]["token"]=_dec(cfg["github"]["token"])
    # Saved Settings choice wins. A stale PROVIDER in an old .env must NOT
    # override the Main Brain the user selected in Settings (that made SB
    # answer 'Groq API not set' while Gemini was selected). Env is only a
    # first-run default when nothing was ever saved.
    if not _saved and os.getenv("PROVIDER"):
        _env=os.getenv("PROVIDER").strip().lower()
        if _env in PROVIDERS: cfg["main"]=_env
    # Self-heal: saved main has no key but another provider does -> switch
    # main to the keyed provider and persist, so chat uses it immediately.
    _eff=effective_main(cfg)
    if _eff!=cfg.get("main"):
        cfg["main"]=_eff
        try: save(cfg)
        except Exception: pass
    return cfg
def save(cfg):
    os.makedirs(CFG_DIR,exist_ok=True)
    import copy; disk=copy.deepcopy(cfg)
    for pid in disk["providers"]:
        disk["providers"][pid]["keys"]=[{**k,"key":_enc(k["key"])} for k in disk["providers"][pid].get("keys",[]) if k.get("key")]
        disk["providers"][pid].pop("key",None)
    if disk.get("github",{}).get("token"): disk["github"]["token"]=_enc(disk["github"]["token"])
    with open(CFG,"w",encoding="utf-8") as f: json.dump(disk,f,ensure_ascii=False,indent=1)
    try: os.chmod(CFG,0o600)
    except Exception: pass
    # .env sync (key masked থাকে UI-তে, file local)
    lines=[f"PROVIDER={cfg['main']}"]
    main=cfg["providers"].get(cfg["main"],{}); lines.append(f"MODEL={main.get('model','')}")
    for pid,p in PROVIDERS.items():
        k=next_key_from(cfg["providers"].get(pid,{}))
        if p["env"] and k: lines.append(f"{p['env']}={k}")
        lines.append(f"{pid.upper()}_MODEL={cfg['providers'].get(pid,{}).get('model','')}")
    with open(os.path.join(BASE_DIR,".env"),"w",encoding="utf-8") as f: f.write("\n".join(lines)+"\n")
    for pid,p in PROVIDERS.items():
        if p["env"]: os.environ[p["env"]]=next_key_from(cfg["providers"].get(pid,{}))
    os.environ["PROVIDER"]=cfg["main"]; os.environ["MODEL"]=main.get("model","")
    return cfg
def next_key_from(d):
    now=time.time()
    for k in d.get("keys",[]):
        if k.get("key") and k.get("cooldown_until",0)<=now: return k["key"]
    ks=[k["key"] for k in d.get("keys",[]) if k.get("key")]
    return ks[0] if ks else ""
def next_key(pid):
    cfg=load(); return next_key_from(cfg["providers"].get(pid,{}))
def mark_cooldown(pid,key,seconds=60):
    cfg=load()
    for k in cfg["providers"].get(pid,{}).get("keys",[]):
        if k["key"]==key: k["cooldown_until"]=time.time()+seconds; k["fails"]=k.get("fails",0)+1
    save(cfg)
def masked(k): return ("••••••••"+k[-4:]) if k and len(k)>4 else ("••••" if k else "")
def public(cfg):
    return {"main":cfg["main"],"trainer":cfg.get("trainer",{}),
      "github":{"repo":cfg.get("github",{}).get("repo",""),"branch":cfg.get("github",{}).get("branch","main"),"token_masked":masked(cfg.get("github",{}).get("token",""))},
      "providers":{pid:{"label":p["label"],"color":p["color"],"models":p["models"],"model":cfg["providers"][pid]["model"],"key_masked":masked(next_key_from(cfg["providers"][pid])),"has_key":bool(next_key_from(cfg["providers"][pid])),
      "keys":[{"masked":masked(k["key"]),"cooldown":max(0,int(k.get("cooldown_until",0)-time.time()))} for k in cfg["providers"][pid].get("keys",[]) if k.get("key")],
      "max_keys":MAX_KEYS} for pid,p in PROVIDERS.items()}}
def apply_update(cfg,data):
    if data.get("main") in PROVIDERS: cfg["main"]=data["main"]
    for pid,v in (data.get("providers") or {}).items():
        if pid not in PROVIDERS: continue
        if v.get("model"): cfg["providers"][pid]["model"]=v["model"].strip()
        if isinstance(v.get("keys"),list):
            old=[k for k in cfg["providers"][pid].get("keys",[]) if k.get("key")]
            new=[]
            for i,raw in enumerate(v["keys"][:MAX_KEYS]):
                raw=(raw or "").strip()
                if not raw: continue
                if "••" in raw:
                    if i<len(old): new.append(old[i])
                else: new.append({"key":raw,"cooldown_until":0,"fails":0})
            cfg["providers"][pid]["keys"]=new
        elif v.get("key") and "••" not in v["key"]:
            cfg["providers"][pid]["keys"]=[{"key":v["key"].strip(),"cooldown_until":0,"fails":0}]
    gh=data.get("github") or {}
    if "repo" in gh: cfg["github"]["repo"]=gh["repo"].strip()
    if gh.get("branch"): cfg["github"]["branch"]=gh["branch"].strip()
    if gh.get("token") and "••" not in gh["token"]: cfg["github"]["token"]=gh["token"].strip()
    tr=data.get("trainer") or {}
    if "enabled" in tr: cfg["trainer"]["enabled"]=bool(tr["enabled"])
    if tr.get("time"): cfg["trainer"]["time"]=tr["time"].strip()
    return save(cfg)
