"""GitHub update: Settings -> Check for Update -> downloads the new ZIP and applies it.
The repo must contain version.json {"version":"7.4.10","zip":"https://.../sb.zip"}.
If "zip" is empty, the repo archive ZIP of the branch is used.
A private repo also works when a GitHub token is saved in Settings.
Account, memory and API keys live in ~/.sb and are never overwritten."""
import io, json, os, shutil, urllib.request, urllib.error, zipfile
VERSION="7.4.10"
BASE_DIR=os.path.dirname(os.path.abspath(__file__))
KEEP={".env","jarvis.db","api_config.json","auth.json","smtp.json","activity.json"}
def _repo(cfg):
    r=(cfg.get("github") or {}).get("repo","").strip().rstrip("/")
    if r.endswith(".git"): r=r[:-4]
    return r
def _parts(cfg):
    repo=_repo(cfg)
    parts=repo.replace("https://github.com/","").split("/")
    return parts if len(parts)>=2 and all(parts[:2]) else None
def _get(url,cfg,timeout=20):
    headers={"User-Agent":"SB-Updater"}
    token=(cfg.get("github") or {}).get("token","")
    if token: headers["Authorization"]="Bearer "+token
    req=urllib.request.Request(url,headers=headers)
    with urllib.request.urlopen(req,timeout=timeout) as resp: return resp.read()
def check(cfg):
    parts=_parts(cfg)
    if not parts: return {"ok":False,"error":"Add a GitHub repo URL in Settings first","version":VERSION}
    branch=(cfg.get("github") or {}).get("branch","main")
    url=f"https://raw.githubusercontent.com/{parts[0]}/{parts[1]}/{branch}/version.json"
    try:
        data=json.loads(_get(url,cfg,15).decode())
    except urllib.error.HTTPError as e:
        if e.code==404:
            return {"ok":False,"version":VERSION,
                    "error":"Update repository not found yet. The SB update repo still has to be created on GitHub (public or private is your choice). Until then, update with the ZIP file."}
        return {"ok":False,"error":f"Update check failed: HTTP {e.code}","version":VERSION}
    except Exception as e: return {"ok":False,"error":f"Update check failed: {e}"[:200],"version":VERSION}
    latest=str(data.get("version",""))
    zip_url=data.get("zip","") or f"https://github.com/{parts[0]}/{parts[1]}/archive/refs/heads/{branch}.zip"
    def vt(v):
        try: return tuple(int(x) for x in v.split("."))
        except Exception: return (0,)
    return {"ok":True,"version":VERSION,"latest":latest,"update_available":vt(latest)>vt(VERSION),"zip":zip_url}
def apply(cfg):
    info=check(cfg)
    if not info.get("ok"): return info
    if not info["update_available"]: return {**info,"msg":"Already the latest version"}
    try:
        blob=_get(info["zip"],cfg,120)
        zf=zipfile.ZipFile(io.BytesIO(blob))
        names=zf.namelist(); root=names[0].split("/")[0]+"/" if names and "/" in names[0] else ""
        count=0
        for n in names:
            rel=n[len(root):] if root and n.startswith(root) else n
            if not rel or rel.endswith("/") or os.path.basename(rel) in KEEP: continue
            dest=os.path.join(BASE_DIR,rel)
            if not os.path.abspath(dest).startswith(os.path.abspath(BASE_DIR)): continue
            os.makedirs(os.path.dirname(dest),exist_ok=True)
            with zf.open(n) as src, open(dest,"wb") as out: shutil.copyfileobj(src,out)
            count+=1
        return {"ok":True,"msg":f"Updated to {info['latest']} ({count} files) — restart SB","version":info["latest"]}
    except Exception as e: return {"ok":False,"error":f"Update failed: {e}"[:200]}
