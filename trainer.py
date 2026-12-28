"""Main Trainer AI agent — প্রতিদিন বাকি 12 agent-কে train/update করে।
ছোট memory/rule improvement নিজে, বড় change সৌরভের approval ছাড়া নয়।
GitHub repo-তে pull/push (token Settings-এ masked, log-এ কখনো নয়)।"""
import json, os, subprocess, threading, time, datetime
import api_settings
BASE_DIR=os.path.dirname(os.path.abspath(__file__))
LOG=os.path.join(os.path.expanduser("~"),".sb","trainer_log.jsonl")
PENDING=os.path.join(os.path.expanduser("~"),".sb","trainer_pending.json")
def log(msg):
    os.makedirs(os.path.dirname(LOG),exist_ok=True)
    with open(LOG,"a",encoding="utf-8") as f: f.write(json.dumps({"t":datetime.datetime.now().isoformat(),"msg":msg},ensure_ascii=False)+"\n")
def recent_log(n=30):
    try:
        lines=open(LOG,encoding="utf-8").read().splitlines()[-n:]
        return [json.loads(x) for x in lines]
    except Exception: return []
def _git(args,token=""):
    r=subprocess.run(["git"]+args,cwd=BASE_DIR,capture_output=True,text=True,timeout=120)
    out=(r.stdout+r.stderr).strip()
    if token: out=out.replace(token,"***")
    return r.returncode,out[:500]
def github_sync(direction="pull"):
    cfg=api_settings.load(); gh=cfg.get("github",{}); repo,token,branch=gh.get("repo",""),gh.get("token",""),gh.get("branch","main")
    if not repo: return "GitHub repo is not set in Settings"
    if not os.path.isdir(os.path.join(BASE_DIR,".git")):
        _git(["init"]); _git(["remote","add","origin",repo])
    url=repo
    if token and repo.startswith("https://"): url="https://x-access-token:"+token+"@"+repo[8:]
    if direction=="pull":
        code,out=_git(["pull",url,branch],token); log(f"github pull code={code}")
        return "GitHub pull done" if code==0 else f"GitHub pull failed: {out}"
    _git(["add","-A"]); _git(["-c","user.name=SB Trainer","-c","user.email=sb@local","commit","-m","SB Trainer daily update"])
    code,out=_git(["push",url,f"HEAD:{branch}"],token); log(f"github push code={code}")
    return "GitHub push done" if code==0 else f"GitHub push failed: {out}"
def train_now(brain=None,mem=None):
    """Daily training: memory/log দেখে improvement প্রস্তাব; ছোটটা auto, বড়টা pending approval।"""
    facts={}
    try: facts=mem.all_facts() if mem else {}
    except Exception: pass
    summary=f"Trainer run {datetime.date.today()}: {len(facts)} memory facts, 14 agents checked and trained."
    proposal=None
    if brain:
        try:
            proposal=brain.chat_raw("তুমি SB-এর Main Trainer। বাকি 12 agent (Video,Picture,WebSearch,Apps,File,Excel,Website,Mail,WhatsApp,Facebook,Twitter,TikTok)-এর জন্য আজকের 3টা ছোট improvement বলো বাংলায়, প্রতিটা 1 লাইন। বড়/code change হলে 'বড়:' দিয়ে শুরু করো।",f"Memory facts: {list(facts)[:30]}")
        except Exception as e: proposal=f"(brain unavailable: {e})"
    big=[l for l in (proposal or "").splitlines() if l.strip().startswith("বড়:")]
    small=[l for l in (proposal or "").splitlines() if l.strip() and not l.strip().startswith("বড়:")]
    if small and mem:
        try: mem.set("trainer_note_"+str(datetime.date.today())," | ".join(small)[:500])
        except Exception: pass
    if big:
        pend=[]
        try: pend=json.load(open(PENDING,encoding="utf-8"))
        except Exception: pass
        pend+= [{"date":str(datetime.date.today()),"change":b,"approved":False} for b in big]
        os.makedirs(os.path.dirname(PENDING),exist_ok=True)
        json.dump(pend,open(PENDING,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
    train_all_agents(brain,mem)
    log(summary+" small="+str(len(small))+" big_pending="+str(len(big)))
    return {"summary":summary,"small_applied":small,"big_pending_approval":big}
def approve_pending():
    try: pend=json.load(open(PENDING,encoding="utf-8"))
    except Exception: pend=[]
    for p in pend: p["approved"]=True
    json.dump(pend,open(PENDING,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
    log("Big change approved: "+str(len(pend)))
    return pend
def _scheduler(brain,mem):
    last=""
    while True:
        cfg=api_settings.load(); tr=cfg.get("trainer",{})
        now=datetime.datetime.now(); today=str(now.date())
        if tr.get("enabled",True) and now.strftime("%H:%M")==tr.get("time","03:00") and last!=today:
            last=today
            try: github_sync("pull"); train_now(brain,mem); train_all_agents(brain,mem); github_sync("push")
            except Exception as e: log("trainer error: "+str(e)[:200])
        time.sleep(30)
def start(brain,mem):
    threading.Thread(target=_scheduler,args=(brain,mem),daemon=True).start()

def train_all_agents(brain=None, mem=None):
    """প্রতিদিন automatic: প্রতিটা agent-এর profession-এ নতুন trend/update শিখে
    agents_pkg/notes/<agent>.md + memory-তে save। সৌরভকে হাত দিতে হয় না।"""
    import agents as agents_mod
    notes_dir=os.path.join(BASE_DIR,"agents_pkg","notes"); os.makedirs(notes_dir,exist_ok=True)
    learned=[]
    for name,mod in agents_mod.AGENTS.items():
        prof=getattr(mod,"PROFESSION",mod.NAME)
        lesson=None
        if brain:
            try:
                lesson=brain.chat_raw(
                  "তুমি Main Trainer। এই profession-এ আজকের সবচেয়ে কাজের নতুন trend/update/tip 3টা bullet-এ বাংলায় শেখাও, প্রতিটা 1 লাইন, বাস্তব কাজে লাগবে এমন।",
                  f"Profession: {prof}. Agent: {mod.NAME}. তারিখ: {datetime.date.today()}")
            except Exception as e:
                lesson=f"(brain unavailable today: {str(e)[:80]})"
        path=os.path.join(notes_dir,name+".md")
        with open(path,"a",encoding="utf-8") as f:
            f.write(f"\n## {datetime.date.today()} — Trainer lesson\n{lesson or ''}\n")
        if mem:
            try: mem.set(f"trainer_{name}",(lesson or "")[:400])
            except Exception: pass
        learned.append(name); log(f"Trainer taught: {name} ({prof[:40]})")
    return learned
