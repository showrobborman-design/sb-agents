"""GitHub update: Settings -> Check for Update.

Frozen EXE: downloads SB.exe from the latest GitHub Release, then a small
batch script waits for this process to exit, replaces the old EXE and
restarts it. (The old source-ZIP apply extracted into PyInstaller's temp
folder, which is deleted on exit, so the EXE never actually updated.)
Dev/source mode: falls back to applying the repo ZIP in place.
Account, memory and API keys live in ~/.sb and are never overwritten."""
import io, json, os, shutil, subprocess, sys, urllib.request, urllib.error, zipfile
VERSION = "7.4.11"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
KEEP = {".env", "jarvis.db", "api_config.json", "auth.json", "smtp.json", "activity.json"}


def _repo(cfg):
    r = (cfg.get("github") or {}).get("repo", "").strip().rstrip("/")
    if r.endswith(".git"):
        r = r[:-4]
    return r


def _parts(cfg):
    parts = _repo(cfg).replace("https://github.com/", "").split("/")
    return parts if len(parts) >= 2 and all(parts[:2]) else None


def _get(url, cfg, timeout=20):
    headers = {"User-Agent": "SB-Updater", "Accept": "application/vnd.github+json"}
    token = (cfg.get("github") or {}).get("token", "")
    if token:
        headers["Authorization"] = "Bearer " + token
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def _vt(v):
    try:
        return tuple(int(x) for x in str(v).lstrip("v").split("."))
    except Exception:
        return (0,)


def check(cfg):
    parts = _parts(cfg)
    if not parts:
        return {"ok": False, "error": "Add a GitHub repo URL in Settings first", "version": VERSION}
    owner, repo = parts[0], parts[1]
    branch = (cfg.get("github") or {}).get("branch", "main")
    latest, exe_url, zip_url = "", "", ""
    # 1) Latest GitHub Release: real SB.exe asset.
    try:
        rel = json.loads(_get(f"https://api.github.com/repos/{owner}/{repo}/releases/latest", cfg, 15).decode())
        latest = str(rel.get("tag_name", "")).lstrip("v")
        for asset in rel.get("assets", []):
            if asset.get("name") == "SB.exe":
                exe_url = asset.get("browser_download_url", "")
    except Exception:
        pass
    # 2) version.json fallback / zip path for dev mode.
    try:
        data = json.loads(_get(f"https://raw.githubusercontent.com/{owner}/{repo}/{branch}/version.json", cfg, 15).decode())
        if _vt(data.get("version", "")) > _vt(latest):
            latest = str(data.get("version", ""))
            exe_url = data.get("exe", "") or exe_url
        zip_url = data.get("zip", "")
    except urllib.error.HTTPError as e:
        if not latest:
            return {"ok": False, "version": VERSION,
                    "error": "Update repository not found yet." if e.code == 404
                             else f"Update check failed: HTTP {e.code}"}
    except Exception as e:
        if not latest:
            return {"ok": False, "error": f"Update check failed: {e}"[:200], "version": VERSION}
    if not zip_url:
        zip_url = f"https://github.com/{owner}/{repo}/archive/refs/heads/{branch}.zip"
    if latest and not exe_url:
        exe_url = f"https://github.com/{owner}/{repo}/releases/download/v{latest}/SB.exe"
    return {"ok": True, "version": VERSION, "latest": latest,
            "update_available": _vt(latest) > _vt(VERSION),
            "exe": exe_url, "zip": zip_url}


def _apply_exe(info, cfg):
    exe = os.path.abspath(sys.executable)
    folder = os.path.dirname(exe)
    new_exe = os.path.join(folder, "SB-new.exe")
    blob = _get(info["exe"], cfg, 300)
    if len(blob) < 1_000_000 or blob[:2] != b"MZ":
        return {"ok": False, "error": "Downloaded update is not a valid SB.exe"}
    with open(new_exe, "wb") as f:
        f.write(blob)
    bat = os.path.join(folder, "sb-update.bat")
    script = (
        "@echo off\r\n"
        f":wait\r\ntasklist /FI \"PID eq {os.getpid()}\" 2>nul | find \"{os.getpid()}\" >nul\r\n"
        "if not errorlevel 1 (timeout /t 1 /nobreak >nul & goto wait)\r\n"
        f"move /Y \"{new_exe}\" \"{exe}\" >nul\r\n"
        f"start \"\" \"{exe}\"\r\n"
        "del \"%~f0\"\r\n"
    )
    with open(bat, "w", encoding="ascii") as f:
        f.write(script)
    subprocess.Popen(["cmd", "/c", bat], cwd=folder,
                     creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    return {"ok": True, "restart": True,
            "msg": f"Updated to {info['latest']} — SB will restart now",
            "version": info["latest"]}


def _apply_zip(info, cfg):
    blob = _get(info["zip"], cfg, 120)
    zf = zipfile.ZipFile(io.BytesIO(blob))
    names = zf.namelist()
    root = names[0].split("/")[0] + "/" if names and "/" in names[0] else ""
    count = 0
    for n in names:
        rel = n[len(root):] if root and n.startswith(root) else n
        if not rel or rel.endswith("/") or os.path.basename(rel) in KEEP:
            continue
        dest = os.path.join(BASE_DIR, rel)
        if not os.path.abspath(dest).startswith(os.path.abspath(BASE_DIR)):
            continue
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with zf.open(n) as src, open(dest, "wb") as out:
            shutil.copyfileobj(src, out)
        count += 1
    return {"ok": True, "msg": f"Updated to {info['latest']} ({count} files) — restart SB",
            "version": info["latest"]}


def apply(cfg):
    info = check(cfg)
    if not info.get("ok"):
        return info
    if not info["update_available"]:
        return {**info, "msg": "Already the latest version"}
    try:
        if getattr(sys, "frozen", False):
            return _apply_exe(info, cfg)
        return _apply_zip(info, cfg)
    except Exception as e:
        return {"ok": False, "error": f"Update failed: {e}"[:200]}
