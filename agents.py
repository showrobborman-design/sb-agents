# Main Jarvis/SB router — কাজ বুঝে সঠিক specialist agent-কে দেয় (ADK multi-agent pattern)
import importlib, pkgutil, re
import agents_pkg

AGENTS = {}
for m in pkgutil.iter_modules(agents_pkg.__path__):
    mod = importlib.import_module(f"agents_pkg.{m.name}")
    AGENTS[m.name] = mod

SOCIAL = ["facebook_agent", "twitter_agent", "tiktok_agent"]  # Social Media-র ভিতরে

def route(text: str) -> str:
    t = (text or "").lower()
    best, score = "general", 0
    for name, mod in AGENTS.items():
        s = sum(1 for k in mod.KEYS if (re.search(r"\b"+re.escape(k)+r"\b", t) if k.isascii() else k in t))
        if s > score:
            best, score = name, s
    return best

def describe(text: str) -> str:
    r = route(text)
    if r == "general":
        return "Main SB নিজে কাজটা করবে।"
    mod = AGENTS[r]
    extra = " (Social Media)" if r in SOCIAL else ""
    return f"{mod.NAME}{extra} কাজটা করবে। Tools: {', '.join(mod.TOOLS)}"

def needs_confirm(agent_name: str, action: str) -> bool:
    mod = AGENTS.get(agent_name)
    return bool(mod and any(c in action.lower() for c in mod.CONFIRM_ACTIONS))

def list_agents() -> str:
    lines = ["🤖 Main SB (router)"]
    for name, mod in AGENTS.items():
        indent = "    └ " if name in SOCIAL else "  ├ "
        lines.append(f"{indent}{mod.NAME} — {', '.join(mod.TOOLS)}")
    return "\n".join(lines)
