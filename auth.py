"""SB Login — email+password, hash (PBKDF2), forgot password mail code, SMTP settings masked।"""
import hashlib, hmac, json, os, secrets, smtplib, time
from email.message import EmailMessage
CFG_DIR=os.path.join(os.path.expanduser("~"),".sb")
AUTH=os.path.join(CFG_DIR,"auth.json"); SMTPF=os.path.join(CFG_DIR,"smtp.json")
_sessions=set()
def _load(p,d):
    try:
        with open(p,encoding="utf-8") as f: return json.load(f)
    except Exception: return d
def _save(p,v):
    os.makedirs(CFG_DIR,exist_ok=True)
    with open(p,"w",encoding="utf-8") as f: json.dump(v,f,ensure_ascii=False)
    try: os.chmod(p,0o600)
    except Exception: pass
def _hash(pw,salt): return hashlib.pbkdf2_hmac("sha256",pw.encode(),bytes.fromhex(salt),200000).hex()
def has_account(): return bool(_load(AUTH,{}).get("email"))
def create(email,password):
    email=email.strip().lower()
    if "@" not in email or len(password)<6: return False,"Enter a valid email and a password of at least 6 characters"
    if has_account(): return False,"Account already exists — please log in"
    salt=secrets.token_hex(16)
    _save(AUTH,{"email":email,"salt":salt,"pw":_hash(password,salt)})
    return True,"Account created"
def login(email,password):
    a=_load(AUTH,{})
    if not a or email.strip().lower()!=a.get("email") or not hmac.compare_digest(_hash(password,a["salt"]),a["pw"]):
        return None,"Wrong email or password"
    tok=secrets.token_urlsafe(32); _sessions.add(tok); return tok,"Logged in"
def valid(tok): return tok in _sessions
def logout(tok): _sessions.discard(tok)
def smtp_public():
    s=_load(SMTPF,{})
    return {"host":s.get("host",""),"port":s.get("port",587),"user":s.get("user",""),"from":s.get("from",""),
            "pass_masked":("••••••••"+s["password"][-4:]) if s.get("password") and len(s["password"])>4 else ""}
def smtp_save(d):
    s=_load(SMTPF,{})
    for k in ("host","user","from"):
        if d.get(k) is not None: s[k]=str(d[k]).strip()
    if d.get("port"): s["port"]=int(d["port"])
    if d.get("password") and "••" not in d["password"]: s["password"]=d["password"]
    _save(SMTPF,s); return smtp_public()
def _send_mail(to,subject,body):
    s=_load(SMTPF,{})
    if not s.get("host") or not s.get("user") or not s.get("password"):
        return False,"SMTP is not set up — add your mail server in Settings"
    msg=EmailMessage(); msg["From"]=s.get("from") or s["user"]; msg["To"]=to; msg["Subject"]=subject; msg.set_content(body)
    try:
        with smtplib.SMTP(s["host"],int(s.get("port",587)),timeout=20) as srv:
            srv.starttls(); srv.login(s["user"],s["password"]); srv.send_message(msg)
        return True,"Email sent"
    except Exception as e: return False,f"Email failed: {e}"[:200]
def forgot(email):
    a=_load(AUTH,{})
    if not a or email.strip().lower()!=a.get("email"): return False,"No account with this email"
    code=f"{secrets.randbelow(900000)+100000}"
    salt=secrets.token_hex(8)
    a["reset"]={"salt":salt,"code":_hash(code,salt),"exp":time.time()+900}
    _save(AUTH,a)
    return _send_mail(a["email"],"SB password reset code",f"Your SB reset code: {code}\nUse it within 15 minutes.")
def reset(email,code,new_password):
    a=_load(AUTH,{}); r=a.get("reset") or {}
    if email.strip().lower()!=a.get("email") or not r: return False,"Request a code with Forgot password first"
    if time.time()>r.get("exp",0): return False,"Code expired — request a new one"
    if not hmac.compare_digest(_hash(code.strip(),r["salt"]),r["code"]): return False,"Wrong code"
    if len(new_password)<6: return False,"Password must be at least 6 characters"
    salt=secrets.token_hex(16); a["salt"]=salt; a["pw"]=_hash(new_password,salt); a.pop("reset",None)
    _save(AUTH,a); _sessions.clear(); return True,"New password set — please log in"
