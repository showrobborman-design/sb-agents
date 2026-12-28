# ADK pattern: before-tool callback guardrail (Apache-2.0 adk-recipes থেকে শেখা pattern, নিজের code)
import hashlib, json, os, time
LOG = os.path.join(os.path.dirname(__file__), "audit.log")
_pending = {}
DANGEROUS = ("delete", "shutdown", "restart", "format", "rm ", "del ", "টাকা", "payment", "pay")
def needs_confirm(action: str) -> bool:
    a = action.lower()
    return any(d in a for d in DANGEROUS)
def request_confirm(action: str) -> str:
    code = hashlib.sha256(f"{action}{time.time()}".encode()).hexdigest()[:6]
    _pending[code] = (action, time.time() + 300)
    return f"⚠️ Please confirm: '{action}' — if you agree, say: confirm {code} (within 5 minutes)"
def check_confirm(code: str, action: str) -> bool:
    item = _pending.pop(code.strip(), None)
    ok = bool(item and item[0] == action and time.time() < item[1])
    audit(action, "confirmed" if ok else "rejected")
    return ok
def audit(action, result):
    try:
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps({"t": time.strftime("%Y-%m-%d %H:%M:%S"), "action": action, "result": result}, ensure_ascii=False) + "\n")
    except Exception:
        pass
