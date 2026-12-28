#!/usr/bin/env python3
"""SB Agents v7.4.12 — isometric construction site UI, always-working robot agents
+ real agent activity, voice, settings. Run: python web.py -> http://127.0.0.1:5000"""
import json, os

import yaml
from dotenv import load_dotenv
from flask import Flask, jsonify, request, send_file, redirect, make_response

load_dotenv()

from memory import Memory  # noqa: E402
from brain import Brain  # noqa: E402
from skills import SKILLS  # noqa: E402
import api_settings, trainer, auth, updater, features  # noqa: E402

app = Flask(__name__)
mem = Memory()
brain = Brain()
trainer.start(brain, mem)
features.set_job_executor(lambda task, agent="": brain.ask(task, mem, SKILLS))
features.start_job_worker(mem)
features.start_watchdog(mem)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
try:
    with open(os.path.join(BASE_DIR, "soul.yaml"), encoding="utf-8") as f:
        SOUL = yaml.safe_load(f) or {}
except Exception:  # noqa: BLE001
    SOUL = {"name": "SB"}

name = mem.get("user_name")
GREETING = f"Welcome back, {name}! I am SB. Give me a task, or click an agent." if name else \
    "Hello! I am SB, your AI assistant. Give me a task, or click an agent to hear who they are."


# ---------- SB Agents v7.4: agent meta + REAL activity (no demo numbers) ----------
import threading as _threading, time as _time, json as _json
import agents as sb_agents
import guardrail as sb_guardrail
SB_VERSION = "7.4.12"
SB_PORT = 5000  # replaced at startup with a free port (old SB may hold 5000)
AGENT_META = [
 {"id":"video_agent","name":"Video Agent","badge":"V","color":"#ef4444","room":"video","pitch":0.9,"rate":0.98,
  "greeting":"Hello! I am your Video Agent. I can plan, script and make videos and reels for you. How can I help you?","greeting_bn":"হ্যালো! আমি আপনার ভিডিও এজেন্ট। আমি আপনার জন্য ভিডিও আর রিলের পরিকল্পনা, স্ক্রিপ্ট আর ভিডিও বানাতে পারি। কী করে সাহায্য করতে পারি?"},
 {"id":"picture_edit_agent","name":"Picture Edit Agent","badge":"P","color":"#ec4899","room":"design","pitch":1.25,"rate":1.02,
  "greeting":"Hi there! I am your Picture Edit Agent. I can resize, crop and brighten your photos. How can I help you?","greeting_bn":"হাই! আমি আপনার ছবি এডিট এজেন্ট। আমি ছবির সাইজ বদলাতে, ক্রপ করতে আর উজ্জ্বল করতে পারি। কী করে সাহায্য করতে পারি?"},
 {"id":"web_search_agent","name":"Web Search Agent","badge":"S","color":"#3b82f6","room":"search","pitch":1.1,"rate":1.08,
  "greeting":"Hello! I am your Web Search Agent. I can search the web and bring you news and answers. How can I help you?","greeting_bn":"হ্যালো! আমি আপনার ওয়েব সার্চ এজেন্ট। আমি ইন্টারনেটে খুঁজে খবর আর উত্তর এনে দিতে পারি। কী করে সাহায্য করতে পারি?"},
 {"id":"apps_agent","name":"Apps Agent","badge":"A","color":"#a855f7","room":"office","pitch":1.0,"rate":1.05,
  "greeting":"Hey! I am your Apps Agent. I can open apps and control your computer for you. How can I help you?","greeting_bn":"হেই! আমি আপনার অ্যাপস এজেন্ট। আমি অ্যাপ খুলতে আর আপনার কম্পিউটার চালাতে সাহায্য করতে পারি। কী করে সাহায্য করতে পারি?"},
 {"id":"file_agent","name":"File Agent","badge":"F","color":"#f97316","room":"office","pitch":0.8,"rate":0.95,
  "greeting":"Hello! I am your File Agent. I can find, open, read and organise your files and folders. How can I help you?","greeting_bn":"হ্যালো! আমি আপনার ফাইল এজেন্ট। আমি আপনার ফাইল আর ফোল্ডার খুঁজতে, খুলতে, পড়তে আর গুছিয়ে রাখতে পারি। কী করে সাহায্য করতে পারি?"},
 {"id":"excel_agent","name":"Excel Agent","badge":"E","color":"#22c55e","room":"office","pitch":1.15,"rate":1.0,
  "greeting":"Hello! I am your Excel Agent. I can create and read spreadsheets and do your calculations. How can I help you?","greeting_bn":"হ্যালো! আমি আপনার এক্সেল এজেন্ট। আমি স্প্রেডশিট বানাতে, পড়তে আর হিসাব করতে পারি। কী করে সাহায্য করতে পারি?"},
 {"id":"website_agent","name":"Website Agent","badge":"W","color":"#06b6d4","room":"website","pitch":0.95,"rate":1.0,
  "greeting":"Hello! I am your Website Agent. I can check websites, open pages and help with your site. How can I help you?","greeting_bn":"হ্যালো! আমি আপনার ওয়েবসাইট এজেন্ট। আমি ওয়েবসাইট চেক করতে, পেজ খুলতে আর আপনার সাইটের কাজে সাহায্য করতে পারি। কী করে সাহায্য করতে পারি?"},
 {"id":"mail_agent","name":"Mail Agent","badge":"M","color":"#eab308","room":"office","pitch":1.3,"rate":0.97,
  "greeting":"Hello! I am your Mail Assistant. I can read your inbox and help you send email. How can I help you?","greeting_bn":"হ্যালো! আমি আপনার মেল অ্যাসিস্ট্যান্ট। আমি আপনার ইনবক্স পড়তে আর ইমেইল পাঠাতে সাহায্য করতে পারি। কী করে সাহায্য করতে পারি?"},
 {"id":"whatsapp_agent","name":"WhatsApp Agent","badge":"Wa","color":"#25d366","room":"social","pitch":1.2,"rate":1.06,
  "greeting":"Hi! I am your WhatsApp Agent. I can open WhatsApp chats with your message ready to send. How can I help you?","greeting_bn":"হাই! আমি আপনার হোয়াটসঅ্যাপ এজেন্ট। আমি আপনার মেসেজ তৈরি করে হোয়াটসঅ্যাপ চ্যাট খুলে দিতে পারি। কী করে সাহায্য করতে পারি?"},
 {"id":"facebook_agent","name":"Facebook Agent","badge":"Fb","color":"#1877f2","room":"social","pitch":0.85,"rate":0.99,
  "greeting":"Hello! I am your Facebook Agent. I can help with your Facebook page and posts. How can I help you?","greeting_bn":"হ্যালো! আমি আপনার ফেসবুক এজেন্ট। আমি আপনার ফেসবুক পেজ আর পোস্টের কাজে সাহায্য করতে পারি। কী করে সাহায্য করতে পারি?"},
 {"id":"twitter_agent","name":"Twitter Agent","badge":"Tw","color":"#38bdf8","room":"social","pitch":1.35,"rate":1.12,
  "greeting":"Hey! I am your Twitter Agent. I can help you write and post tweets. How can I help you?","greeting_bn":"হেই! আমি আপনার টুইটার এজেন্ট। আমি টুইট লিখতে আর পোস্ট করতে সাহায্য করতে পারি। কী করে সাহায্য করতে পারি?"},
 {"id":"tiktok_agent","name":"TikTok Agent","badge":"Ti","color":"#f43f5e","room":"social","pitch":1.45,"rate":1.1,
  "greeting":"Hi hi! I am your TikTok Agent. I can help with TikTok videos and ideas. How can I help you?","greeting_bn":"হাই হাই! আমি আপনার টিকটক এজেন্ট। আমি টিকটক ভিডিও আর আইডিয়ার কাজে সাহায্য করতে পারি। কী করে সাহায্য করতে পারি?"},
 {"id":"ad_campaign_agent","name":"Ad Campaign Expert","badge":"Ad","color":"#fb7185","room":"social","pitch":0.75,"rate":0.94,
  "greeting":"Hello. I am your Ad Campaign Expert. I plan Meta and Google ads, audiences and budgets. How can I help you?","greeting_bn":"হ্যালো। আমি আপনার অ্যাড ক্যাম্পেইন এক্সপার্ট। আমি মেটা আর গুগল বিজ্ঞাপন, অডিয়েন্স আর বাজেটের পরিকল্পনা করি। কী করে সাহায্য করতে পারি?"},
 {"id":"website_expert_agent","name":"Website Expert","badge":"We","color":"#2dd4bf","room":"website","pitch":0.88,"rate":0.96,
  "greeting":"Hello. I am your Website Expert. I improve SEO, landing page speed and conversion. How can I help you?","greeting_bn":"হ্যালো। আমি আপনার ওয়েবসাইট এক্সপার্ট। আমি এসইও, ল্যান্ডিং পেজের গতি আর কনভার্সন উন্নত করি। কী করে সাহায্য করতে পারি?"},
]
AGENT_BY_ID = {a["id"]: a for a in AGENT_META}
_ACT_FILE = os.path.join(os.path.expanduser("~"), ".sb", "activity.json")
_act_lock = _threading.Lock()
_act = {"status": {}, "events": []}
try:
    with open(_ACT_FILE, encoding="utf-8") as _f:
        _saved = _json.load(_f)
    _act["events"] = _saved.get("events", [])[-200:]
    for _aid, _st in (_saved.get("status") or {}).items():
        _act["status"][_aid] = {"state": "waiting", "task": "", "since": 0,
                                "done": _st.get("done", 0), "failed": _st.get("failed", 0)}
except Exception:
    pass
for _a in AGENT_META:
    _act["status"].setdefault(_a["id"], {"state": "waiting", "task": "", "since": 0, "done": 0, "failed": 0})

def _act_save():
    try:
        os.makedirs(os.path.dirname(_ACT_FILE), exist_ok=True)
        with open(_ACT_FILE, "w", encoding="utf-8") as f:
            _json.dump({"events": _act["events"][-200:],
                        "status": {k: {"done": v["done"], "failed": v["failed"]}
                                   for k, v in _act["status"].items()}}, f, ensure_ascii=False)
    except Exception:
        pass

def act_event(agent_id, kind, msg):
    with _act_lock:
        _act["events"].append({"t": _time.time(), "agent": agent_id, "kind": kind, "msg": msg[:220]})
        _act["events"] = _act["events"][-200:]
        _act_save()

def act_start(agent_id, task):
    with _act_lock:
        st = _act["status"][agent_id]
        st.update({"state": "working", "task": task[:160], "since": _time.time()})
    act_event(agent_id, "start", f"{AGENT_BY_ID[agent_id]['name']} started: {task[:90]}")

def act_finish(agent_id, ok, msg):
    with _act_lock:
        st = _act["status"][agent_id]
        st.update({"state": "waiting", "task": "", "since": 0})
        st["done" if ok else "failed"] += 1
    act_event(agent_id, "done" if ok else "error", msg)

def api_status():
    cfg = api_settings.load()
    pid = cfg.get("main", "groq")
    info = api_settings.PROVIDERS.get(pid, {})
    has = pid == "ollama" or bool(api_settings.next_key_from(cfg["providers"].get(pid, {})))
    return {"provider": pid, "label": info.get("label", pid),
            "model": cfg["providers"].get(pid, {}).get("model", ""), "has_key": has}

CORE_INFO = {
    "provider": getattr(brain, "provider", "?") or "?",
    "model": getattr(brain, "model", "?") or "?",
}

PAGE = r"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>SB Agents v7.4.12</title><link rel="icon" href="/favicon.ico">
<style>
*{box-sizing:border-box;margin:0;padding:0}
html,body{height:100%}
body{background:radial-gradient(ellipse at 50% 20%,#0a1524 0%,#060b13 60%,#030507 100%);
color:#e6e6e6;font-family:'Segoe UI',sans-serif;height:100vh;display:flex;flex-direction:column;overflow:hidden;font-size:14px}
body::before{content:'';position:fixed;inset:0;z-index:0;pointer-events:none;background-image:linear-gradient(rgba(77,184,255,.045) 1px,transparent 1px),linear-gradient(90deg,rgba(77,184,255,.045) 1px,transparent 1px);background-size:46px 46px;mask-image:radial-gradient(ellipse at 50% 40%,black 30%,transparent 78%);-webkit-mask-image:radial-gradient(ellipse at 50% 40%,black 30%,transparent 78%)}
header{padding:9px 16px;display:flex;align-items:center;gap:10px;z-index:2;border-bottom:1px solid #16283e}
h1{font-size:20px;letter-spacing:6px;color:#4db8ff;text-shadow:0 0 18px #4db8ff;font-weight:700}
.ver{font-family:Consolas,monospace;font-size:11px;color:#5c7a99;border:1px solid #24405e;border-radius:10px;padding:2px 8px}
.net{font-family:Consolas,monospace;font-size:11px;color:#4ade80}
.spacer{flex:1}
#vsel{background:#101d2a;color:#a8ccf0;border:1px solid #24405e;border-radius:12px;padding:6px;font-size:12px;max-width:150px}
#spk{background:rgba(77,184,255,.08);border:1px solid #24405e;border-radius:20px;padding:6px 12px;font-size:14px;cursor:pointer;color:#e6e6e6}
main{flex:1;display:flex;justify-content:center;padding:10px 12px 12px;min-height:0;z-index:1}
#center{width:100%;max-width:720px;display:flex;flex-direction:column;min-width:0;min-height:0}
#noderow{display:flex;justify-content:center;gap:18px;margin:14px 0 4px}
.node{--c:#4db8ff;width:76px;height:76px;border-radius:50%;background:rgba(13,25,43,.85);
border:1px solid var(--c);color:#cfe9ff;cursor:pointer;display:flex;flex-direction:column;
align-items:center;justify-content:center;gap:1px;box-shadow:0 0 14px color-mix(in srgb,var(--c) 35%,transparent);transition:.2s}
.node:hover{transform:scale(1.08);box-shadow:0 0 22px var(--c)}
.node.on{box-shadow:0 0 26px var(--c);background:rgba(30,50,80,.9)}
.nico{font-size:22px}.nlab{font-size:8px;letter-spacing:1.5px;color:#80ccff;font-family:Consolas,monospace}
.ncount{font-size:9px;color:#9fb6cc;font-family:Consolas,monospace}
.n-mem{--c:#22d3ee}.n-skl{--c:#4ade80}.n-sol{--c:#fb7185}.n-set{--c:#94a3b8}
.phead2{font-size:10px;letter-spacing:2px;color:#80ccff;font-family:Consolas,monospace;margin:12px 0 6px}
.todaymem{font-size:11px;color:#9fb6cc;line-height:1.7;max-height:130px;overflow-y:auto;white-space:pre-wrap}
.syslog{font-size:10px;color:#7fd0ff;font-family:Consolas,monospace;line-height:1.8;max-height:220px;overflow-y:auto}
#todaymem{padding:10px 12px;font-size:12px;line-height:1.75;color:#c9e6ff;overflow-y:auto;white-space:pre-wrap}
.grow{flex:1}
/* ---------- core zone: circuits + avatar ---------- */
#corezone{position:relative;display:flex;justify-content:center;padding:8px 4px 2px;flex-shrink:0}


.ncount{margin-left:auto;background:rgba(255,255,255,.09);border-radius:10px;padding:1px 8px;font-size:11px;color:#cfe8ff}
#wires{position:absolute;inset:0;z-index:1;pointer-events:none;width:100%;height:100%}
#wires path{fill:none;stroke-width:2;stroke-dasharray:7 7;animation:flow 1.1s linear infinite;opacity:.85}
@keyframes flow{to{stroke-dashoffset:-28}}
#core{position:relative;flex:1;display:flex;flex-direction:column;align-items:center;z-index:2;min-width:0}
#core::before,#core::after{content:'';position:absolute;width:30px;height:30px;border:2px solid rgba(77,184,255,.5)}
#core::before{top:0;left:4px;border-right:none;border-bottom:none;border-radius:8px 0 0 0}
#core::after{bottom:0;right:4px;border-left:none;border-top:none;border-radius:0 0 8px 0}
.corelabel{font-family:Consolas,monospace;font-size:11px;letter-spacing:3px;color:#80ccff;margin-bottom:2px}
#viz{width:min(300px,52vw);height:auto}
#corebtn{margin:6px 0 2px;background:rgba(120,20,20,.22);border:1px solid #b02020;color:#ffb3b3;border-radius:8px;padding:8px 30px;font-family:Consolas,monospace;letter-spacing:2px;font-size:12px;cursor:pointer;transition:all .2s}
#corebtn:hover{box-shadow:0 0 14px #b0202066}
#corebtn.go{background:rgba(20,90,40,.22);border-color:#22c55e;color:#bbf7d0}
#status{margin-top:4px;font-size:13px;color:#a0c8ef;letter-spacing:2px;min-height:20px;text-shadow:0 0 10px #4db8ff66;text-align:center;flex-shrink:0}
/* ---------- drawer ---------- */
#drawer{margin:6px 2px 0;background:rgba(10,20,36,.94);border:1px solid #24405e;border-radius:10px;max-height:238px;display:flex;flex-direction:column;overflow:hidden;flex-shrink:0}
#drawer[hidden]{display:none}
#dhead{display:flex;align-items:center;padding:8px 12px;border-bottom:1px solid #24405e;font-family:Consolas,monospace;letter-spacing:2px;font-size:12px;color:#80ccff;flex-shrink:0}
#dx{margin-left:auto;background:none;border:none;color:#80ccff;cursor:pointer;font-size:14px}
#dbody{padding:10px 12px;overflow-y:auto;font-size:13px;line-height:1.7}
.kv{display:flex;gap:8px;padding:4px 0;border-bottom:1px dashed #1c3350}
.kv b{color:#7fd0ff;min-width:96px;font-weight:600;flex-shrink:0}
.statrow{display:flex;gap:12px;margin-bottom:10px;flex-wrap:wrap}
.stat{background:rgba(77,184,255,.06);border:1px solid #24405e;border-radius:8px;padding:8px 16px;text-align:center;min-width:76px}
.stat b{display:block;font-size:20px;color:#7fd0ff}
.stat span{font-size:10px;letter-spacing:1px;color:#8aa8c8}
.testnote{font-size:11px;color:#7fd0ff;margin-bottom:8px}
.tbtn{margin-top:6px;background:rgba(77,184,255,.12);border:1px solid #4db8ff;color:#a3d4ff;border-radius:8px;padding:5px 12px;font-size:11px;cursor:pointer}
.tbtn:hover{background:rgba(77,184,255,.3);box-shadow:0 0 10px #4db8ff}
.skillgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:8px}
.skill{background:rgba(77,184,255,.05);border:1px solid #24405e;border-radius:8px;padding:8px 10px}
.skill b{color:#7fd0ff;font-family:Consolas,monospace;font-size:12px}
.skill span{display:block;color:#9db8d4;font-size:11px;margin-top:3px;line-height:1.5}
.setrow{display:flex;align-items:center;gap:10px;padding:7px 0;border-bottom:1px dashed #1c3350}
.setrow .lbl{flex:1}
.tgl{min-width:64px;background:rgba(22,29,39,.9);border:1px solid #24405e;border-radius:16px;padding:5px 12px;font-size:12px;cursor:pointer;color:#8aa8c8}
.tgl.on{background:#0e4a7a;border-color:#00a2ff;color:#fff;box-shadow:0 0 10px #00a2ff44}
/* ---------- chat ---------- */
#chat{flex:1;overflow-y:auto;padding:12px 8px;display:flex;flex-direction:column;gap:10px;min-height:90px}
#chat::-webkit-scrollbar{width:6px}#chat::-webkit-scrollbar-thumb{background:#24405e;border-radius:3px}
.msg{max-width:85%;padding:10px 15px;border-radius:16px;line-height:1.55;white-space:pre-wrap;font-size:14px;animation:fadein .3s}
@keyframes fadein{from{opacity:0;transform:translateY(6px)}to{opacity:1}}
.user{align-self:flex-end;background:linear-gradient(135deg,#1e4a7a,#122a4d);border:1px solid #225075;border-bottom-right-radius:5px;box-shadow:0 2px 12px #4db8ff22}
.jarvis{align-self:flex-start;background:rgba(22,29,39,.85);border:1px solid #24405e;border-bottom-left-radius:5px;backdrop-filter:blur(4px)}
.typing{opacity:.6;font-style:italic}
#bar{display:flex;gap:8px;padding:10px 4px 2px;align-items:center;flex-shrink:0}
.cbtn{background:rgba(22,29,39,.9);border:1px solid #24405e;border-radius:50%;width:46px;height:46px;font-size:19px;cursor:pointer;flex-shrink:0;color:#e6e6e6;transition:all .2s}
.cbtn:hover{border-color:#4db8ff;box-shadow:0 0 12px #4db8ff44}
#mic.on{background:#4db8ff;box-shadow:0 0 18px #4db8ff}
#stopb.hot{background:#4db8ff;box-shadow:0 0 18px #4db8ff;animation:blink .8s infinite}
@keyframes blink{50%{opacity:.55}}
#wake.on{background:#0e4a7a;border-color:#00a2ff;box-shadow:0 0 18px #00a2ff}
#clap.on{background:#4db8ff;box-shadow:0 0 18px #4db8ff}
#inp{flex:1;background:rgba(22,29,39,.9);border:1px solid #24405e;color:#e6e6e6;border-radius:24px;padding:12px 18px;font-size:14px;outline:none;min-width:0}
#inp:focus{border-color:#4db8ff;box-shadow:0 0 12px #4db8ff33}
#send{background:linear-gradient(135deg,#4db8ff,#1e6fb8);border:none;border-radius:24px;padding:12px 24px;font-size:14px;font-weight:bold;cursor:pointer;color:#06121f;flex-shrink:0}
#send:disabled{opacity:.5}

/* ---------- right tabs ---------- */
.tabs{display:flex;border-bottom:1px solid #24405e;flex-shrink:0}
.tab{flex:1;background:none;border:none;color:#8aa8c8;font-family:Consolas,monospace;font-size:11px;letter-spacing:2px;padding:11px 4px;cursor:pointer;border-bottom:2px solid transparent}
.tab.on{color:#80ccff;background:rgba(77,184,255,.08);border-bottom-color:#4db8ff}
.tabbody{flex:1;overflow:hidden;min-height:0;display:flex;flex-direction:column}
#noteslist{flex:1;overflow-y:auto;padding:10px 12px;display:flex;flex-direction:column;gap:8px}
.note{background:rgba(77,184,255,.05);border:1px solid #24405e;border-left:3px solid #facc15;border-radius:6px;padding:8px 10px;font-size:12px;line-height:1.6;white-space:pre-wrap}
.note small{display:block;color:#6b8aa8;margin-top:4px;font-size:10px}
#noteadd{display:flex;gap:6px;padding:10px;border-top:1px solid #24405e;flex-shrink:0}
#noteinp{flex:1;background:rgba(22,29,39,.9);border:1px solid #24405e;color:#e6e6e6;border-radius:16px;padding:8px 12px;font-size:12px;outline:none;min-width:0}
#notebtn{background:#0e4a7a;border:1px solid #00a2ff;color:#fff;border-radius:50%;width:34px;height:34px;font-size:16px;cursor:pointer;flex-shrink:0}
#tstats{padding:10px 12px;font-size:11px;line-height:2.1;color:#a3d4ff;font-family:Consolas,monospace;flex-shrink:0}
#syslog{flex:1;overflow-y:auto;padding:8px 12px;font-size:11px;line-height:1.8;color:#a3d4ff;font-family:Consolas,monospace;border-top:1px solid #24405e;min-height:0}
#syslog div{white-space:pre-wrap;word-break:break-word}
#bg{position:fixed;inset:0;z-index:0;pointer-events:none}
@media(max-width:760px){#noderow{gap:10px}.node{width:64px;height:64px}}
#agentstrip{display:flex;gap:6px;flex-wrap:wrap;justify-content:center;margin:6px 0}
.ag{--c:#4db8ff;border:1px solid var(--c);color:#e6f4ff;border-radius:12px;padding:4px 8px;font-size:10px;box-shadow:0 0 10px color-mix(in srgb,var(--c) 40%,transparent);background:rgba(10,20,36,.85)}
.ag b{color:var(--c)}
.apicard{border:1px solid var(--c);border-radius:10px;padding:8px;margin:8px 0;background:rgba(10,20,36,.7)}
.apicard input[type=radio]{width:auto;margin-right:6px}.apicard input,.apicard select{width:100%;margin:4px 0;background:#0b1626;color:#e6f4ff;border:1px solid #24405e;border-radius:6px;padding:6px}

/* ===== SB Agents v7.4 site UI ===== */
header{padding:8px 16px;gap:12px;background:linear-gradient(180deg,rgba(10,24,44,.95),rgba(6,13,26,.9))}
.logo{font-size:26px;font-weight:800;letter-spacing:1px;color:#fff}.logo b{color:#22d3ee}
.sub{font-size:10px;letter-spacing:3px;color:#7fa8cc}
.ver{color:#7dd3fc;border-color:#155e75}
#net{border:1px solid #14532d;border-radius:14px;padding:4px 12px;background:rgba(20,83,45,.25)}
#net.warn{color:#fbbf24;border-color:#92400e;background:rgba(146,64,14,.22)}
.navbtn{width:auto;height:auto;border-radius:10px;background:rgba(13,28,48,.9);border:1px solid #1e3a5f;color:#cfe9ff;border-radius:10px;padding:7px 12px;cursor:pointer;font-size:12px}
.navbtn:hover,.navbtn.on{border-color:#22d3ee;box-shadow:0 0 12px rgba(34,211,238,.35)}
.navbtn .ncount{margin-left:6px}
main{padding:10px 12px;gap:10px;justify-content:stretch}
#left{width:238px;flex-shrink:0;display:flex;flex-direction:column;min-height:0}
#right{width:308px;flex-shrink:0;display:flex;flex-direction:column;gap:10px;min-height:0}
#center{flex:1;max-width:none;min-width:0}
.panel{background:linear-gradient(165deg,rgba(13,28,50,.92),rgba(7,15,30,.94));border:1px solid #1c3a5e;border-radius:14px;box-shadow:0 0 22px rgba(14,116,233,.12),inset 0 1px 0 rgba(255,255,255,.06)}
.ptitle{padding:10px 12px;font-size:11px;letter-spacing:2px;color:#9fd8ff;display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid #173354}
#agentlist{overflow-y:auto;padding:6px;flex:1;min-height:0}
.agrow{display:flex;align-items:center;gap:9px;padding:6px 8px;border-radius:10px;cursor:pointer;border:1px solid transparent}
.agrow:hover{background:rgba(34,211,238,.07)}
.agrow.sel{border-color:var(--c);background:color-mix(in srgb,var(--c) 13%,transparent);box-shadow:0 0 12px color-mix(in srgb,var(--c) 35%,transparent)}
.badge{width:30px;height:30px;border-radius:50%;flex-shrink:0;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:12px;color:#06121f;background:radial-gradient(circle at 32% 28%,#fff8,var(--c) 55%);box-shadow:0 0 10px color-mix(in srgb,var(--c) 65%,transparent)}
.agrow .nm{flex:1;min-width:0}.agrow .nm b{display:block;font-size:12.5px;color:#eaf6ff;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.agrow .nm span{font-size:10px;color:#7fa8cc}
.st{font-size:10px;font-weight:700;letter-spacing:.4px}
.st.waiting{color:#4ade80}.st.going{color:#facc15}.st.working{color:#38bdf8}
#sitewrap{flex:1;min-height:330px;position:relative;overflow:hidden;border-radius:14px;border:1px solid #1c4a6e;
background:#040b18 url('/assets/scene.jpg') center 42%/cover no-repeat;
box-shadow:inset 0 0 70px rgba(0,0,0,.45),0 0 28px rgba(14,165,233,.28)}
#sitewrap::after{content:'';position:absolute;inset:0;pointer-events:none;z-index:6;
background:linear-gradient(180deg,rgba(3,10,24,.55),transparent 16%,transparent 82%,rgba(3,10,24,.5))}
#sitehead{position:absolute;top:0;left:0;right:0;padding:10px 14px;display:flex;align-items:center;gap:10px;z-index:40;
background:linear-gradient(180deg,rgba(3,10,24,.92),rgba(3,10,24,.55) 70%,transparent)}
#sitehead .t{font-size:15px;font-weight:800;letter-spacing:2px}#sitehead .t span{color:#f87171}
#sitehead .sub2{font-size:11px;color:#7dd3fc;letter-spacing:.4px}
#status{margin:0;font-size:11px;letter-spacing:2px;color:#7dd3fc}
.floatcard{position:absolute;z-index:35;width:300px;max-width:42%;min-height:84px;padding:12px 16px;border-radius:12px;
background:linear-gradient(160deg,#0a1e38,#050e1e);border:1px solid rgba(56,189,248,.55);
box-shadow:0 8px 24px rgba(0,0,0,.55),0 0 18px rgba(34,211,238,.22);color:#eaf6ff}
.floatcard b{font-size:12.5px;display:block}
.floatcard span{font-size:11px;color:#9fd8ff;display:block;margin-top:2px}
.floatcard .bar{height:5px;border-radius:3px;background:rgba(255,255,255,.14);margin-top:7px;overflow:hidden}
.floatcard .bar i{display:block;height:100%;width:45%;border-radius:3px;background:var(--fc,#22d3ee);
box-shadow:0 0 10px var(--fc,#22d3ee);animation:progmove 1.2s ease-in-out infinite alternate}
#fc-tl{top:54px;left:10px}#fc-tr{top:54px;right:10px}#fc-bl{bottom:10px;left:10px}#fc-br{bottom:10px;right:10px}
#statcards{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-top:10px}
.statcard{padding:10px 14px;border-radius:12px;background:linear-gradient(165deg,rgba(13,28,50,.94),rgba(7,15,30,.95));
border:1px solid #1c3a5e;box-shadow:0 0 18px rgba(14,116,233,.14)}
.statcard span{font-size:10.5px;letter-spacing:1.2px;color:#7fa8cc;display:block}
.statcard b{font-size:21px;color:#fff}
.statcard small{font-size:10.5px;color:#4ade80;display:block}
.worker{position:absolute;width:62px;height:92px;transform:translate(-50%,-100%);z-index:20;cursor:pointer;transition:filter .2s}
.worker:hover{filter:brightness(1.3)}
.worker.sel{filter:drop-shadow(0 0 11px var(--c)) brightness(1.2)}
.worker .wbadge{position:absolute;top:-8px;left:50%;transform:translateX(-50%);min-width:21px;height:21px;padding:0 4px;border-radius:11px;background:var(--c);color:#06121f;font-size:10.5px;font-weight:900;display:flex;align-items:center;justify-content:center;box-shadow:0 0 12px var(--c);z-index:5;border:2px solid rgba(255,255,255,.8)}
.worker .wshadow{position:absolute;bottom:-3px;left:50%;transform:translateX(-50%);width:44px;height:10px;border-radius:50%;background:radial-gradient(ellipse,rgba(0,0,0,.68),transparent 70%)}
.worker .figwrap{position:absolute;inset:8px 0 0 0}
.worker.flip .figwrap{transform:scaleX(-1)}
.worker svg{width:100%;height:100%;overflow:visible;filter:drop-shadow(0 3px 5px rgba(0,0,0,.55))}
.worker .leg,.worker .arm,.worker .tool,.worker .box,.worker .spark{transform-box:fill-box}
.worker .legL{transform-origin:50% 4%}.worker .legR{transform-origin:50% 4%}
.worker .armL{transform-origin:50% 6%}.worker .armR{transform-origin:50% 6%}
.worker .tool{transform-origin:12% 88%}
@keyframes legA{from{transform:rotate(36deg)}to{transform:rotate(-36deg)}}
@keyframes legB{from{transform:rotate(-36deg)}to{transform:rotate(36deg)}}
@keyframes armA{from{transform:rotate(-34deg)}to{transform:rotate(34deg)}}
@keyframes armB{from{transform:rotate(34deg)}to{transform:rotate(-34deg)}}
@keyframes bob{from{transform:translateY(0)}to{transform:translateY(-3.5px)}}
.worker.walking .legL{animation:legA .36s ease-in-out infinite alternate}
.worker.walking .legR{animation:legB .36s ease-in-out infinite alternate}
.worker.walking .armL{animation:armA .36s ease-in-out infinite alternate}
.worker.walking .armR{animation:armB .36s ease-in-out infinite alternate}
.worker.walking .fig{animation:bob .16s ease-in-out infinite alternate}
/* always-on job loops (idle = still working on the build) */
@keyframes hammerArm{0%{transform:rotate(-88deg)}55%{transform:rotate(-8deg)}70%{transform:rotate(-20deg)}100%{transform:rotate(-88deg)}}
@keyframes hammerTool{0%{transform:rotate(-30deg)}55%{transform:rotate(38deg)}70%{transform:rotate(20deg)}100%{transform:rotate(-30deg)}}
.worker.job-hammer .armR{animation:hammerArm .72s ease-in-out infinite}
.worker.job-hammer .tool{animation:hammerTool .72s ease-in-out infinite}
.worker.job-hammer .fig{animation:bob .36s ease-in-out infinite alternate}
@keyframes weldArm{from{transform:rotate(-52deg)}to{transform:rotate(-40deg)}}
@keyframes sparkF{0%,100%{opacity:0;transform:scale(.4)}18%{opacity:1;transform:scale(1.25)}36%{opacity:.25;transform:scale(.7)}54%{opacity:1;transform:scale(1.1)}72%{opacity:.4;transform:scale(.8)}}
.worker.job-weld .armR{animation:weldArm .22s ease-in-out infinite alternate}
.worker.job-weld .spark{transform-origin:center;animation:sparkF .46s linear infinite}
.worker.job-weld .fig{animation:bob .5s ease-in-out infinite alternate}
@keyframes carryBob{from{transform:translateY(0) rotate(-1.6deg)}to{transform:translateY(-4px) rotate(1.6deg)}}
.worker.job-carry .fig{animation:carryBob .34s ease-in-out infinite alternate}
.worker.job-carry .legL{animation:legA .34s ease-in-out infinite alternate}
.worker.job-carry .legR{animation:legB .34s ease-in-out infinite alternate}
.worker.job-carry .armL,.worker.job-carry .armR{transform:rotate(-72deg)}
@keyframes cartPush{from{transform:translateY(0)}to{transform:translateY(-3px)}}
.worker.job-cart .fig{animation:cartPush .3s ease-in-out infinite alternate}
.worker.job-cart .legL{animation:legA .3s ease-in-out infinite alternate}
.worker.job-cart .legR{animation:legB .3s ease-in-out infinite alternate}
.worker.job-cart .armL,.worker.job-cart .armR{transform:rotate(-58deg)}
@keyframes typeA{from{transform:rotate(-64deg)}to{transform:rotate(-50deg)}}
@keyframes typeB{from{transform:rotate(-50deg)}to{transform:rotate(-64deg)}}
.worker.job-type .armL{animation:typeA .24s ease-in-out infinite alternate}
.worker.job-type .armR{animation:typeB .24s ease-in-out infinite alternate}
.worker.job-type .fig{animation:bob .48s ease-in-out infinite alternate}
@keyframes scanArm{from{transform:rotate(-96deg)}to{transform:rotate(-58deg)}}
.worker.job-scan .armR{animation:scanArm 1.1s ease-in-out infinite alternate}
.worker.job-scan .fig{animation:bob .55s ease-in-out infinite alternate}
.worker .prog{position:absolute;bottom:-11px;left:50%;transform:translateX(-50%);width:44px;height:5px;border-radius:3px;background:rgba(255,255,255,.16);overflow:hidden;display:none}
.worker.atwork .prog,.worker.walking .prog{display:block}
.worker .prog i{display:block;height:100%;width:40%;background:var(--c);border-radius:3px;animation:progmove 1.1s ease-in-out infinite alternate}
@keyframes progmove{from{margin-left:0}to{margin-left:60%}}

/* ===== Theme system ===== */
#themesel{background:rgba(13,28,48,.95);color:#cfe9ff;border:1px solid #1e3a5f;border-radius:10px;padding:7px 8px;font-size:12px;max-width:170px}
#hudrings{display:none;position:absolute;left:50%;top:46%;width:430px;height:430px;transform:translate(-50%,-50%);z-index:7;pointer-events:none}
#hudrings i{position:absolute;inset:0;border-radius:50%;border:2px dashed rgba(56,189,248,.55);animation:spin 26s linear infinite}
#hudrings i:nth-child(2){inset:52px;border-style:solid;border-color:rgba(34,211,238,.35);animation:spinr 18s linear infinite}
#hudrings i:nth-child(3){inset:112px;border-color:rgba(125,211,252,.7);animation:spin 12s linear infinite}
#hudrings b{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);font-size:44px;letter-spacing:6px;color:#a5f3fc;text-shadow:0 0 26px #22d3ee}
@keyframes spin{to{transform:rotate(360deg)}}@keyframes spinr{to{transform:rotate(-360deg)}}
body[data-theme="2"] #sitewrap{background:radial-gradient(circle at 50% 46%,rgba(14,80,140,.55),rgba(3,10,24,.96) 62%),linear-gradient(180deg,#04101f,#02060f)}
body[data-theme="2"] #hudrings{display:block}
body[data-theme="3"] #sitewrap{background:linear-gradient(180deg,#0a1c36 0%,#0d2a4d 44%,#12263f 58%,#0a1424 59%,#0d1b2e 72%,#071222 100%)}
body[data-theme="3"] #sitewrap::before{content:'';position:absolute;left:0;right:0;top:58%;height:13%;z-index:5;
background:linear-gradient(180deg,#1b2a3f,#0a1424);border-top:2px solid rgba(250,204,21,.55)}
body[data-theme="4"] #sitewrap{background:linear-gradient(180deg,#120826 0%,#1b0f3d 42%,#0b1030 70%,#05081c 100%)}
body[data-theme="4"] #sitewrap::before{content:'';position:absolute;left:0;right:0;bottom:0;height:52%;z-index:5;opacity:.85;
background:repeating-linear-gradient(90deg,rgba(20,10,50,.95) 0 54px,transparent 54px 74px),
repeating-linear-gradient(0deg,rgba(250,204,21,.5) 0 3px,transparent 3px 17px),
linear-gradient(180deg,transparent,#0a0620)}
body[data-theme="4"] .panel{border-color:#3b2a6e;box-shadow:0 0 22px rgba(168,85,247,.18)}
body[data-theme="4"] .logo b{color:#c084fc}
body[data-theme="3"] .panel{border-color:#155e75}
/* Theme 5: ChatGPT Tron dashboard (assets/chatgpt-dashboard.html) on real data */
body[data-theme="5"]{background:radial-gradient(ellipse at 50% 45%,#092746 0%,#03101f 48%,#01050c 100%)}
body[data-theme="5"] header{background:linear-gradient(145deg,rgba(5,19,36,.97),rgba(1,9,19,.98));border-bottom:1px solid #17415f;box-shadow:0 0 28px #008dff35}
body[data-theme="5"] .logo b{color:#22d7ff;text-shadow:0 0 12px #22d7ff}
body[data-theme="5"] .panel{background:linear-gradient(155deg,rgba(7,24,43,.96),rgba(3,13,26,.96));border:1px solid #123c5c;border-radius:16px;box-shadow:0 0 22px rgba(0,141,255,.16)}
body[data-theme="5"] .ptitle{color:#eaf8ff;border-bottom-color:#123c5c}
body[data-theme="5"] .agrow{border:1px solid #123c5c;border-radius:12px;margin:5px 2px;background:linear-gradient(155deg,rgba(8,27,48,.9),rgba(3,13,26,.9))}
body[data-theme="5"] .badge{border-radius:10px;border:1px solid var(--c);background:radial-gradient(circle,#1a5474,#061321 75%);color:#eaf8ff}
body[data-theme="5"] #sitewrap{border:1px solid #1c83b7;border-radius:16px;box-shadow:0 0 28px #008dff35,inset 0 0 25px #007bff10}
body[data-theme="5"] .floatcard{background:linear-gradient(160deg,#081b30,#030d1a);border-color:#22d7ff88;border-radius:12px}
body[data-theme="5"] .statcard{background:linear-gradient(155deg,rgba(7,24,43,.96),rgba(3,13,26,.96));border:1px solid #123c5c;border-radius:14px}
body[data-theme="5"] .statcard b{color:#22d7ff}
body[data-theme="5"] .navbtn,body[data-theme="5"] #themesel{background:#071a2d;border-color:#245475;border-radius:10px}
body[data-theme="5"] #inp{background:#071a2d;border-color:#245475}
body[data-theme="2"] #sitewrap{background:#040b18 url('/assets/scene2.jpg') center 42%/cover no-repeat}
body[data-theme="2"] #hudrings{display:none}
body[data-theme="3"] #sitewrap{background:#040b18 url('/assets/scene3.jpg') center 42%/cover no-repeat}
body[data-theme="3"] #sitewrap::before{display:none}
body[data-theme="4"] #sitewrap{background:#0a0618 url('/assets/scene4.jpg') center 42%/cover no-repeat}
body[data-theme="4"] #sitewrap::before{display:none}
body[data-theme="4"] .panel{border-color:#6d5a1e;box-shadow:0 0 22px rgba(250,204,21,.16)}
body[data-theme="4"] .logo b{color:#facc15}
body[data-theme="5"] #sitewrap{background:#040b18 url('/assets/scene5.jpg') center 42%/cover no-repeat}

#city3d{position:absolute;inset:0;z-index:14;pointer-events:none;display:none}
body[data-theme="3"] #city3d{display:block}
/* Live traffic in every theme */
.car{display:block;position:absolute;z-index:15;width:52px;height:20px;pointer-events:none;filter:drop-shadow(0 0 9px var(--cc))}
.car i{position:absolute;left:4px;right:4px;bottom:3px;height:11px;border-radius:9px 13px 5px 5px;background:linear-gradient(180deg,#dbeafe,var(--cc) 55%,#0b1220)}
.car b{position:absolute;left:15px;bottom:11px;width:22px;height:9px;border-radius:8px 10px 2px 2px;background:linear-gradient(180deg,#e0f2fe,#155e75)}
.car::after{content:'';position:absolute;right:-16px;bottom:5px;width:18px;height:5px;border-radius:50%;background:radial-gradient(ellipse,#fef9c3,transparent 70%)}
.car::before{content:'';position:absolute;left:-30px;bottom:6px;width:32px;height:3px;border-radius:3px;background:linear-gradient(90deg,transparent,var(--cc))}
.car1{--cc:#22d3ee;bottom:9%;animation:driveR 7s linear infinite}
.car2{--cc:#e879f9;bottom:16%;animation:driveL 9s linear infinite;transform:scaleX(-1)}
.car3{--cc:#facc15;bottom:4.5%;animation:driveR 11s linear infinite;animation-delay:-4s}
@keyframes driveR{0%{left:-8%;transform:translateY(0) rotate(4deg)}55%{transform:translateY(14px) rotate(2deg)}100%{left:104%;transform:translateY(-6px) rotate(-3deg)}}
@keyframes driveL{0%{left:104%}100%{left:-10%}}



#chat{flex:none;height:62px;padding:8px 4px 2px}
.msg{font-size:13px;padding:8px 13px}
#bar{padding:6px 2px 0}
#inp{border-radius:14px}
#send{border-radius:14px;padding:12px 20px}
#graph{width:100%;height:118px;display:block}
#feed{overflow-y:auto;padding:8px 10px;flex:1;min-height:70px}
.fev{display:flex;gap:8px;padding:6px 2px;border-bottom:1px dashed #173354;font-size:11.5px;line-height:1.45;color:#c9e6ff}
.fev .dot{width:9px;height:9px;border-radius:50%;margin-top:4px;flex-shrink:0;background:var(--c,#38bdf8);box-shadow:0 0 8px var(--c,#38bdf8)}
.fev small{display:block;color:#6b8aa8;font-size:10px}
.sysrow{display:flex;justify-content:space-between;padding:6px 12px;font-size:12px;color:#a8ccf0}
.sysrow b{color:#eaf6ff}
#drawer{position:fixed;top:54px;right:12px;bottom:12px;width:min(560px,94vw);max-height:none;z-index:60;box-shadow:0 18px 50px rgba(0,0,0,.65)}
#toast{position:fixed;left:50%;bottom:26px;transform:translateX(-50%) translateY(20px);background:rgba(8,25,47,.96);border:1px solid #22d3ee;color:#e0f2fe;border-radius:12px;padding:10px 18px;font-size:13px;opacity:0;pointer-events:none;transition:.25s;z-index:80;box-shadow:0 0 24px rgba(34,211,238,.4);max-width:90vw;text-align:center}
#toast.show{opacity:1;transform:translateX(-50%) translateY(0)}
/* premium Tron core drawer */
#drawer{background:linear-gradient(165deg,rgba(8,28,52,.97),rgba(3,10,22,.98));border:1px solid #22d3ee;border-radius:18px;backdrop-filter:blur(14px);box-shadow:0 0 0 1px rgba(34,211,238,.15),0 24px 70px rgba(0,0,0,.75),0 0 42px rgba(34,211,238,.22)}
#dhead{padding:14px 18px;border-bottom:1px solid rgba(34,211,238,.35);color:#a5f3fc;letter-spacing:3px;background:linear-gradient(90deg,rgba(34,211,238,.14),transparent)}
#dbody{padding:14px 16px}
.coregrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px;margin-bottom:6px}
.corecard{border:1px solid rgba(34,211,238,.45);border-radius:14px;padding:14px;background:linear-gradient(160deg,rgba(14,42,72,.85),rgba(4,14,28,.9));box-shadow:inset 0 0 24px rgba(34,211,238,.08),0 0 18px rgba(34,211,238,.12)}
.corecard h3{font-size:11px;letter-spacing:3px;color:#67e8f9;margin-bottom:10px;font-family:Consolas,monospace}
.corecard .stat{background:rgba(34,211,238,.07);border-color:rgba(34,211,238,.4);border-radius:12px}
.corecard .skill{background:rgba(34,211,238,.05);border-color:rgba(34,211,238,.35);border-radius:12px}
.corebtn-nav{border-color:#22d3ee!important;color:#a5f3fc!important;box-shadow:0 0 14px rgba(34,211,238,.35)}
@media(max-width:1050px){#left{display:none}#right{width:250px}.worker{width:46px;height:80px}}
@media(max-width:760px){#right{display:none}.worker{width:40px;height:70px}}

</style></head><body>
"""

PAGE += """<header>
<div><div class="logo">SB <b>Agents</b></div><div class="sub">AI WORKSPACE</div></div>
<span class="ver">v7.4.12</span><span class="net" id="net">● Checking…</span>
<span class="spacer"></span>
<select id="themesel" title="Theme" onchange="setTheme(this.value)"></select><button class="navbtn" onclick="renameTheme()" title="Rename theme">✎ Theme</button>
<button class="node navbtn corebtn-nav" data-p="setting">◈ Settings</button>
<select id="vsel" title="Voice"></select>
<button id="spk" onclick="toggleSpeak()" title="Voice on/off">🔊</button>
<button class="navbtn" onclick="logoutSB()" title="Logout">Logout</button>
</header>
<main>
<aside id="left" class="panel">
<div class="ptitle"><span>AI AGENTS</span><span id="agcount">14</span></div>
<div id="agentlist"></div>
<div style="padding:9px 12px;font-size:11px;color:#7fa8cc;border-top:1px solid #173354">Click an agent to hear who they are, then give them work below.</div>
</aside>
<section id="center">
<div id="sitewrap">
<div id="sitehead"><div><div class="t">LIVE ACTIVITY <span>● Live</span></div><div class="sub2">Agents are building your next project</div></div><span id="status">IDLE</span>
<span class="spacer"></span><button id="corebtn" onclick="coreBtn()" style="margin:0;padding:6px 16px">▶ START AI</button></div>
<div class="floatcard" id="fc-tl" style="--fc:#ef4444"><b id="fc-tl-t">Video Agent</b><span id="fc-tl-s">Ready</span><div class="bar"><i></i></div></div>
<div class="floatcard" id="fc-tr" style="--fc:#06b6d4"><b id="fc-tr-t">Website Agent</b><span id="fc-tr-s">Ready</span><div class="bar"><i></i></div></div>
<div class="floatcard" id="fc-bl" style="--fc:#22c55e"><b id="fc-bl-t">Excel Agent</b><span id="fc-bl-s">Ready</span><div class="bar"><i></i></div></div>
<div class="floatcard" id="fc-br" style="--fc:#4ade80"><b>✔ Tasks Completed</b><span id="fc-br-s">0 done</span></div>
<div id="hudrings"><i></i><i></i><i></i><b>SB</b></div><canvas id="city3d"></canvas><div class="car car1"><b></b><i></i></div><div class="car car2"><b></b><i></i></div><div class="car car3"><b></b><i></i></div><div id="workers"></div>
</div>
<div id="statcards">
<div class="statcard"><span>ACTIVE WORKERS</span><b id="st-workers">14</b><small>all building</small></div>
<div class="statcard"><span>TASKS IN PROGRESS</span><b id="st-working">0</b><small>live now</small></div>
<div class="statcard"><span>TASKS COMPLETED</span><b id="st-done">0</b><small>real count</small></div>
<div class="statcard"><span>VERSION</span><b>7.4.12</b><small>SB Agents</small></div>
</div>
<div id="chat"></div>
<div id="bar">
<button id="wake" class="cbtn" onclick="toggleWake()" title="Hey SB wake word">🎧</button>
<button id="clap" class="cbtn" onclick="toggleClap()" title="Clap to wake">👏</button>
<button id="mic" class="cbtn" onclick="toggleMic()" title="Speak">🎤</button>
<button id="stopb" class="cbtn" onclick="stopAll()" title="Stop">⏹️</button>
<input id="inp" placeholder="Give SB a task… (or click an agent first)" autocomplete="off">
<button id="send" onclick="send()">Send ➤</button></div>
</section>
<aside id="right">
<div class="panel"><div class="ptitle"><span>ACTIVITY GRAPH</span><span>real tasks</span></div>
<canvas id="graph" width="560" height="236"></canvas>
<div class="sysrow"><span>Tasks done</span><b id="totdone">0</b></div>
<div class="sysrow"><span>Working now</span><b id="totwork">0</b></div></div>
<div class="panel" style="flex:1;display:flex;flex-direction:column;min-height:0">
<div class="ptitle"><span>ACTIVITY FEED</span><span>live</span></div><div id="feed"></div></div>
<div class="panel"><div class="ptitle"><span>SYSTEM STATUS</span><span id="sysok">●</span></div>
<div class="sysrow"><span>Main Brain</span><b id="sysbrain">–</b></div>
<div class="sysrow"><span>API key</span><b id="sysapi">checking…</b></div>
<div class="sysrow"><span>Version</span><b>7.4.12</b></div></div>
</aside>
</main>
<div id="drawer" hidden><div id="dhead"><span id="dtitle"></span><button id="dx" onclick="closeDrawer()">✕</button></div><div id="dbody"></div></div>
<canvas id="viz" width="340" height="340" style="display:none"></canvas>
<canvas id="bg"></canvas><div id="toast"></div>
<script>
"""
PAGE += r"""
const chat=document.getElementById('chat'),inp=document.getElementById('inp'),
btn=document.getElementById('send'),micBtn=document.getElementById('mic'),
wakeBtn=document.getElementById('wake'),spkBtn=document.getElementById('spk'),
statusEl=document.getElementById('status'),coreBtnEl=document.getElementById('corebtn');
let msgCount=0;
function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));}
function add(t,c){const d=document.createElement('div');d.className='msg '+c;d.textContent=t;chat.appendChild(d);chat.scrollTop=chat.scrollHeight;msgCount++;return d;}
const logBuf=[];
function log(m){const ts=new Date().toTimeString().slice(0,8);
logBuf.push('['+ts+'] '+m);while(logBuf.length>60)logBuf.shift();
const el=document.getElementById('syslog');
if(el){const d=document.createElement('div');d.textContent='['+ts+'] '+m;el.appendChild(d);while(el.children.length>60)el.firstChild.remove();el.scrollTop=el.scrollHeight;}}
log('⚡ SB core online');
add(__GREETING__,'jarvis');
// ---------- ক্যারেক্টার কোর (নীল, মানুষের মতো সত্তা) ----------
let vizMode='idle'; // idle | listen | think | speak
const STATUS_TXT={idle:'IDLE',listen:'LISTENING',think:'THINKING',speak:'SPEAKING',sleep:'SLEEPING'};
function setViz(m){if(sleepMode&&m!=='sleep')m='sleep';vizMode=m;statusEl.textContent=STATUS_TXT[m]||m;
document.getElementById('stopb').classList.toggle('hot',(m==='speak'||m==='think'));
const hot=(m==='speak'||m==='think');coreBtnEl.textContent=hot?'⏹ TERMINATE':'▶ START AI';coreBtnEl.classList.toggle('go',!hot);}
function coreBtn(){if(vizMode==='speak'||vizMode==='think')stopAll();else toggleMic();}
const cv=document.getElementById('viz'),ctx=cv.getContext('2d'),CX=170,CY=168;
let actx=null,analyser=null,micStream=null,freqData=null;
async function initVizAudio(){try{
if(!actx)actx=new (window.AudioContext||window.webkitAudioContext)();
if(actx.state==='suspended')await actx.resume();
micStream=await navigator.mediaDevices.getUserMedia({audio:true});
const src=actx.createMediaStreamSource(micStream);
analyser=actx.createAnalyser();analyser.fftSize=256;analyser.smoothingTimeConstant=.78;
src.connect(analyser);freqData=new Uint8Array(analyser.frequencyBinCount);
}catch(e){analyser=null;}}
function stopVizAudio(){if(micStream){micStream.getTracks().forEach(t=>t.stop());micStream=null;}analyser=null;}
let blinkT=0,nextBlink=2500;
function drawAvatar(t){requestAnimationFrame(drawAvatar);
document.getElementById('viz').addEventListener('click',()=>{if(sleepMode)wakeUp();});
ctx.clearRect(0,0,340,340);
const tt=t/1000;let energy=0;
if(analyser&&vizMode==='listen'){analyser.getByteFrequencyData(freqData);
for(let i=0;i<freqData.length;i++)energy+=freqData[i];energy/=(freqData.length*255);}
ctx.save();
for(const [rr,spd,seg,gap] of [[148,14,42,26],[160,-9,22,34]]){
ctx.beginPath();ctx.setLineDash([seg,gap]);ctx.lineDashOffset=tt*spd;
ctx.arc(CX,CY,rr,0,7);ctx.strokeStyle='rgba(77,184,255,.38)';ctx.lineWidth=2;ctx.stroke();}
ctx.restore();
for(let k=0;k<12;k++){const a=k*Math.PI/6+tt*.2;
ctx.beginPath();ctx.arc(CX+Math.cos(a)*148,CY+Math.sin(a)*148,2.5,0,7);
ctx.fillStyle='rgba(120,200,255,.7)';ctx.fill();}
if(t>nextBlink){blinkT=t;nextBlink=t+2200+Math.random()*2600;}
const bdt=(t-blinkT)/160,eyeOpen=bdt<1?(bdt<.5?1-bdt*2:(bdt-.5)*2):1;
const breathe=Math.sin(tt*1.6)*4,R=92,hy=CY+breathe*.4;
const aa=vizMode==='listen'?.45+energy*.55:.3+.08*Math.sin(tt*1.6);
const aura=ctx.createRadialGradient(CX,hy,40,CX,hy,168);
aura.addColorStop(0,'rgba(60,150,255,'+aa.toFixed(3)+')');aura.addColorStop(1,'rgba(60,150,255,0)');
ctx.beginPath();ctx.arc(CX,hy,168,0,7);ctx.fillStyle=aura;ctx.fill();
for(const sd of [-1,1]){const er=20+(vizMode==='listen'?energy*18:3*Math.sin(tt*2+sd));
const ex=CX+sd*(R+18),ey=hy+8;
ctx.beginPath();ctx.arc(ex,ey,Math.max(8,er),0,7);
ctx.fillStyle='rgba(12,32,60,.95)';ctx.fill();
ctx.lineWidth=3;ctx.strokeStyle='#4db8ff';ctx.shadowColor='#4db8ff';ctx.shadowBlur=14;ctx.stroke();ctx.shadowBlur=0;
ctx.beginPath();ctx.arc(ex,ey,Math.max(4,er*.42),0,7);
ctx.fillStyle='rgba(110,190,255,'+(0.45+energy*0.5).toFixed(2)+')';ctx.fill();}
const hg=ctx.createRadialGradient(CX-26,hy-32,20,CX,hy,R+34);
hg.addColorStop(0,'#18304f');hg.addColorStop(1,'#091627');
ctx.beginPath();ctx.arc(CX,hy,R,0,7);ctx.fillStyle=hg;ctx.fill();
ctx.lineWidth=3.5;ctx.strokeStyle='#4db8ff';ctx.shadowColor='#2a9dff';ctx.shadowBlur=22;ctx.stroke();ctx.shadowBlur=0;
const coreP=vizMode==='think'?(0.6+0.4*Math.sin(tt*8)):(0.5+0.12*Math.sin(tt*2));
ctx.beginPath();ctx.arc(CX,hy-R+24,7,0,7);ctx.fillStyle='rgba(130,205,255,'+coreP.toFixed(2)+')';
ctx.shadowColor='#4db8ff';ctx.shadowBlur=12;ctx.fill();ctx.shadowBlur=0;
const browY=vizMode==='listen'?-9:(vizMode==='think'?3:0);
ctx.strokeStyle='rgba(130,205,255,.9)';ctx.lineWidth=5;ctx.lineCap='round';
for(const sd of [-1,1]){ctx.beginPath();ctx.moveTo(CX+sd*54,hy-54+browY);ctx.lineTo(CX+sd*25,hy-60+browY);ctx.stroke();}
const lookX=vizMode==='think'?Math.sin(tt*3.5)*10:Math.sin(tt*.9)*4;
const lookY=vizMode==='listen'?-3:Math.sin(tt*1.3)*2.5;
const eo=vizMode==='sleep'?.06:Math.max(.06,eyeOpen);
for(const sd of [-1,1]){const ex=CX+sd*39,ey=hy-28,ew=27,eh=34*eo;
ctx.beginPath();ctx.ellipse(ex,ey,ew,eh,0,0,7);
const bright=vizMode==='listen'?.98:.82;
const eg=ctx.createRadialGradient(ex,ey,4,ex,ey,36);
eg.addColorStop(0,'rgba(238,247,255,'+bright+')');eg.addColorStop(1,'rgba(150,215,255,.92)');
ctx.fillStyle=eg;ctx.fill();
ctx.shadowColor='#4db8ff';ctx.shadowBlur=vizMode==='listen'?20:10;
ctx.strokeStyle='#70bfff';ctx.lineWidth=2;ctx.stroke();ctx.shadowBlur=0;
if(eo>.4){ctx.beginPath();ctx.arc(ex+lookX,ey+lookY,10.5,0,7);ctx.fillStyle='#0d2a4d';ctx.fill();
ctx.beginPath();ctx.arc(ex+lookX-3,ey+lookY-3,3.4,0,7);ctx.fillStyle='#fff';ctx.fill();}}
const mx=CX,my=hy+54;
ctx.strokeStyle='#8fd0ff';ctx.fillStyle='rgba(20,70,130,.92)';ctx.lineWidth=3;
if(vizMode==='speak'){const mo=4+15*Math.abs(Math.sin(tt*11))*(0.55+0.45*Math.sin(tt*3.7+1));
ctx.beginPath();ctx.ellipse(mx,my,24,mo,0,0,7);ctx.fill();
ctx.shadowColor='#4db8ff';ctx.shadowBlur=8;ctx.stroke();ctx.shadowBlur=0;}
else if(vizMode==='think'){ctx.beginPath();ctx.moveTo(mx-18,my+6);ctx.lineTo(mx+18,my+6);ctx.stroke();}
else{ctx.beginPath();ctx.arc(mx,my-10,22,.35*Math.PI,.65*Math.PI);ctx.stroke();}
if(vizMode==='think'){for(let i=0;i<3;i++){const a=tt*3+i*2.094;
const ox=CX+Math.cos(a)*(R+28),oy=hy+Math.sin(a)*(R+28);
ctx.beginPath();ctx.arc(ox,oy,5,0,7);ctx.fillStyle='#b3ddff';
ctx.shadowColor='#4db8ff';ctx.shadowBlur=10;ctx.fill();ctx.shadowBlur=0;}}
if(vizMode==='listen'&&energy>.1){const wr=(t/14)%62;
ctx.beginPath();ctx.arc(CX,hy,R+36+wr,0,7);
ctx.strokeStyle='rgba(100,180,255,'+Math.max(0,.5-wr/124).toFixed(3)+')';ctx.lineWidth=2;ctx.stroke();}
if(vizMode==='listen'){const mw=190,mx0=CX-95,my0=322;
ctx.fillStyle='rgba(77,184,255,.14)';ctx.fillRect(mx0,my0,mw,5);
const lv=Math.min(1,energy*1.5);
ctx.fillStyle=lv>.7?'#2288ff':'#6bc4ff';ctx.shadowColor='#4db8ff';ctx.shadowBlur=8;
ctx.fillRect(mx0,my0,mw*lv,5);ctx.shadowBlur=0;
ctx.fillStyle='rgba(150,215,255,.8)';ctx.font='10px Consolas,monospace';ctx.textAlign='center';
ctx.fillText('MIC '+(lv*100).toFixed(0)+'%',CX,318);}}
requestAnimationFrame(drawAvatar);
// ---------- ব্যাকগ্রাউন্ড ইকুইপমেন্ট ----------
const bg=document.getElementById('bg'),bctx=bg.getContext('2d');
function sizeBg(){bg.width=innerWidth;bg.height=innerHeight;}
addEventListener('resize',sizeBg);sizeBg();
const parts=[];for(let i=0;i<44;i++)parts.push({x:Math.random()*bg.width,y:Math.random()*bg.height,s:Math.random()*1.8+.6,v:Math.random()*.3+.07,o:Math.random()*.45+.12});
let clapMode=false,lastClap=0;const clapData=new Uint8Array(2048);
function checkClap(){if(!clapMode||!analyser)return;
if(listening||convoMode||vizMode==='speak')return;
analyser.getByteTimeDomainData(clapData);let peak=0;
for(let i=0;i<clapData.length;i+=4){const v=Math.abs(clapData[i]-128);if(v>peak)peak=v;}
if(peak>70&&Date.now()-lastClap>2500){lastClap=Date.now();onClap();}}
function onClap(){log('👏 clap detected!');add('👏 Yes, I am listening!','jarvis');speak('বলুন');
setTimeout(()=>{if(!listening&&!convoMode){initVizAudio();startListen(false);}},700);}
function toggleClap(){clapMode=!clapMode;
document.getElementById('clap').classList.toggle('on',clapMode);
if(clapMode){initVizAudio();add('👏 Clap and I will wake up!','jarvis');log('👏 clap-wake ON');}
else{add('Clap wake is off.','jarvis');log('👏 clap-wake OFF');}
refreshSettingToggles();}
function drawBg(t){requestAnimationFrame(drawBg);checkClap();const bt=t/1000;
bctx.clearRect(0,0,bg.width,bg.height);
for(const p of parts){p.y-=p.v;if(p.y<-4){p.y=bg.height+4;p.x=Math.random()*bg.width;}
bctx.beginPath();bctx.arc(p.x,p.y,p.s,0,7);bctx.fillStyle='rgba(77,184,255,'+p.o.toFixed(2)+')';bctx.fill();}
bctx.lineWidth=1.5;
for(let w=0;w<3;w++){bctx.beginPath();
for(let x=0;x<=bg.width;x+=16){const y=bg.height-30+Math.sin(x*.016+bt*(1+w*.5)+w*2.1)*(9+w*7)*(vizMode==='speak'?1.7:1);
x===0?bctx.moveTo(x,y):bctx.lineTo(x,y);}
bctx.strokeStyle='rgba(77,184,255,'+(0.3-w*.09).toFixed(2)+')';bctx.stroke();}}
requestAnimationFrame(drawBg);

// ---------- চ্যাট ----------
async function send(){const t=inp.value.trim();if(!t)return;inp.value='';btn.disabled=true;if(window.sbOptimistic)window.sbOptimistic(t);
if(voiceOnly)log('🎤 '+t.slice(0,50));else add(t,'user');setViz('think');log('📝 "'+t.slice(0,42)+'"');log('🧠 thinking…');const tp=voiceOnly?null:add('...','jarvis typing');
try{const r=await fetchT('/api/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text:t,agent:window.selectedAgent||''})},110000);
const j=await r.json();if(tp)tp.remove();const rep=j.reply||('Error: '+(j.error||'unknown'));if(j.agent_name)log('🤖 '+j.agent_name);if(window.sbPoll)window.sbPoll();
if(voiceOnly)log('🔊 '+rep.slice(0,60));else add(rep,'jarvis');if(j.image)showImage(j.image);if(j.calls)for(const c of j.calls)log('⚙️ '+c.tool+'('+(c.args||[]).join(', ')+') → '+String(c.result).slice(0,50));log('🔊 speaking…');if(j.sleep){speak(rep);setTimeout(enterSleep,1200);}else{setViz('speak');speak(rep);}}
catch(e){if(tp)tp.remove();add(e&&e.name==='AbortError'?'Time out — please try again.':'Connection problem.','jarvis');
if(convoMode){setTimeout(()=>{if(!convoMode)return;if(useWhisper)whisperListen(true);else startListen(true);},900);}else setViz('idle');}
btn.disabled=false;inp.focus();}
inp.addEventListener('keydown',e=>{if(e.key==='Enter')send()});inp.focus();
// ---------- ভয়েস ----------
let speakOn=true,rec=null,listening=false,voiceOnly=false;
function toggleVoiceOnly(){voiceOnly=!voiceOnly;
if(voiceOnly&&!speakOn)toggleSpeak();
add(voiceOnly?'🎙️ Voice-to-voice is on — we will talk by voice.':'🎙️ Voice-to-voice is off.','jarvis');
log('🎙️ voice-only: '+voiceOnly);refreshSettingToggles();}
function toggleSpeak(){speakOn=!speakOn;spkBtn.textContent=speakOn?'🔊':'🔇';
if(!speakOn&&'speechSynthesis' in window)speechSynthesis.cancel();refreshSettingToggles();}
function stopAll(){stopGtts();whisperAbortNow();if('speechSynthesis' in window)try{speechSynthesis.cancel();}catch(e){}
stopInterruptListen();pendingListen=false;
if(convoMode)stopConvo();
setViz('idle');add('⏹️ Stopped.','jarvis');log('⏹️ stopped');}
let intRec=null;
function stopInterruptListen(){if(intRec){try{intRec.abort();}catch(e){}intRec=null;}}
function interruptSpeak(){stopInterruptListen();stopGtts();
if('speechSynthesis' in window)try{speechSynthesis.cancel();}catch(e){}
pendingListen=false;add('⏹️ Stopped.','jarvis');log('⏹️ interrupted by voice');
if(convoMode)setTimeout(()=>{if(convoMode)startListen(true);},500);else setViz('idle');}
function startInterruptListen(){stopInterruptListen();
const SR=window.SpeechRecognition||window.webkitSpeechRecognition;if(!SR)return;
intRec=new SR();intRec.lang='bn-BD';intRec.interimResults=true;intRec.continuous=true;
intRec.onresult=e=>{const t=e.results[e.results.length-1][0].transcript.toLowerCase();
if(/(থামো|থাম|চুপ|বন্ধ করো|\bstop\b)/.test(t))interruptSpeak();};
intRec.onerror=()=>{};intRec.onend=()=>{};
try{intRec.start();}catch(e){}}
let sleepMode=false;
let wakeAutoOn=false;
function enterSleep(){if(sleepMode)return;sleepMode=true;
stopConvo();if(clapMode)toggleClap();
if(!wakeMode){toggleWake();wakeAutoOn=true;}
setViz('sleep');add('😴 Sleeping… say "Hey SB" and I will wake up.','jarvis');log('😴 sleep mode');}
function wakeUp(){if(!sleepMode)return;sleepMode=false;
if(wakeAutoOn){toggleWake();wakeAutoOn=false;}
setViz('idle');add('👋 I am awake!','jarvis');log('👋 awake');}
function afterSpeak(){stopInterruptListen();
if(convoMode&&(pendingListen||useWhisper)){pendingListen=false;setTimeout(()=>{if(!convoMode)return;if(useWhisper)whisperListen(true);else startListen(true);},600);}
else setViz(listening||wakeMode?'listen':'idle');}
let voiceEngine='browser',gttsAudio=null;
function stopGtts(){if(gttsAudio){try{gttsAudio.pause();}catch(e){}gttsAudio=null;}}
async function speakServer(t){setViz('speak');startInterruptListen();
try{const r=await fetchT('/api/tts',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text:t,engine:voiceEngine})},60000);
const _j=await r.json().catch(()=>null);
if(!r.ok)throw new Error((_j&&_j.error)||('http '+r.status));const blob=await r.blob();stopGtts();
gttsAudio=new Audio(URL.createObjectURL(blob));
gttsAudio.onended=()=>afterSpeak();gttsAudio.onerror=()=>afterSpeak();
await gttsAudio.play();}catch(e){add('Voice error: '+e.message+' — back to browser voice.','jarvis');voiceEngine='browser';refreshSettingToggles();afterSpeak();}}
async function testHear(){add('🎯 Hearing test — say something for 4 seconds…','user');log('🎯 hear test');
try{
if(!micStream)await initVizAudio();
if(!micStream){add('Microphone did not start — please allow it.','jarvis');return;}
const chunks=[];const mrec=new MediaRecorder(micStream);
mrec.ondataavailable=e=>{if(e.data&&e.data.size)chunks.push(e.data);};
mrec.onstop=async()=>{const blob=new Blob(chunks,{type:'audio/webm'});
try{const fd=new FormData();fd.append('audio',blob,'t.webm');fd.append('lang',sttLang);
const r=await fetchT('/api/stt',{method:'POST',body:fd},50000);const j=await r.json();
const t=(j.text||'').trim();
add(t?'🎯 I heard: "'+t+'"':'🎯 I could not hear anything.'+(j.error?' Error: '+j.error:''),'jarvis');
}catch(e){add('🎯 Hearing error: '+e.message,'jarvis');}};
mrec.start();setViz('listen');setTimeout(()=>{try{mrec.stop();}catch(e){}setViz('idle');},4000);
}catch(e){add('Mic test failed: '+e.message,'jarvis');}}
async function fetchT(url,opt,ms){const c=new AbortController();const t=setTimeout(()=>c.abort(),ms||60000);
try{const r=await fetch(url,Object.assign({},opt,{signal:c.signal}));clearTimeout(t);return r;}
catch(e){clearTimeout(t);throw e;}}
async function testConn(){add('🔗 Checking connection…','user');setViz('think');
try{const r=await fetch('/api/ping');const j=await r.json();setViz('idle');
if(j.ok){add('🔗 Connection is fine!','jarvis');log('🔗 ping ok');}
else{add('🔗 Problem: '+j.error,'jarvis');log('🔗 ping FAIL');}}catch(e){setViz('idle');add('🔗 Connection failed.','jarvis');}}
function testVoice(){add('🔊 Voice test...','user');speak('হ্যালো! আমি এসবি। আমাকে শুনতে পাচ্ছো?');}
function toggleWhisper(){useWhisper=!useWhisper;
add(useWhisper?'🎯 Whisper hearing is on — more accurate now.':'🎯 Back to browser hearing.','jarvis');
log('🎯 whisper: '+useWhisper);refreshSettingToggles();}
function toggleGtts(){voiceEngine=voiceEngine==='browser'?'gtts':voiceEngine==='gtts'?'eleven':'browser';
const _vn={browser:'Browser voice',gtts:'gTTS Bengali voice',eleven:'ElevenLabs voice'};
add('🎙️ Voice engine: '+_vn[voiceEngine]+'.','jarvis');
log('🎙️ engine: '+voiceEngine);refreshSettingToggles();}
function speak(t){if(!speakOn){afterSpeak();return;}
if(voiceEngine!=='browser'){speakServer(t);return;}
if(!('speechSynthesis' in window)){afterSpeak();return;}
try{speechSynthesis.cancel();
const u=new SpeechSynthesisUtterance(t.replace(/[*_`#]/g,''));u.lang=/[\u0980-\u09FF]/.test(t)?'bn-BD':'en-US';u.rate=1;
if(chosenVoice)u.voice=chosenVoice;else{const vs=speechSynthesis.getVoices()||[];
const bv=vs.find(v=>v.lang&&v.lang.toLowerCase().indexOf('bn')===0);if(bv)u.voice=bv;}
u.onend=()=>afterSpeak();
u.onerror=()=>afterSpeak();
speechSynthesis.speak(u);startInterruptListen();}catch(e){afterSpeak();}}
let chosenVoice=null;
function loadVoices(){if(!('speechSynthesis' in window))return;
const sel=document.getElementById('vsel');const vs=speechSynthesis.getVoices();
if(!vs.length)return;const cur=sel.value;sel.innerHTML='';
vs.forEach((v,i)=>{const o=document.createElement('option');o.value=i;
o.textContent=v.name+' ('+v.lang+')';sel.appendChild(o);
if(!chosenVoice&&v.lang&&v.lang.toLowerCase().indexOf('bn')===0)chosenVoice=v;});
if(chosenVoice)sel.value=String(vs.indexOf(chosenVoice));else if(cur)sel.value=cur;
sel.onchange=()=>{chosenVoice=vs[parseInt(sel.value,10)]||null;};}
if('speechSynthesis' in window){loadVoices();speechSynthesis.onvoiceschanged=loadVoices;}
// ---------- সবসময়-শোনা মোড ----------
let convoMode=false,pendingListen=false;
function toggleMic(){const SR=window.SpeechRecognition||window.webkitSpeechRecognition;
if(!SR&&!useWhisper){alert('Voice input is not supported in this window. Please use the mic button in Chrome or Edge.');return;}
if(convoMode){stopConvo();return;}
if(wakeMode)toggleWake();
convoMode=true;pendingListen=false;initVizAudio();startListen(true);
add('🎤 Always-listening is on — speak now, press again to stop.','jarvis');log('🎤 always-listen ON');refreshSettingToggles();}
let useWhisper=true,sttLang='bn',mr=null,mrChunks=[],silTimer=null,whisperLive=false,whisperAbort=false;
const STT_LANGN={bn:'Bengali',hi:'Hindi',auto:'Auto'};
function toggleSttLang(){sttLang=sttLang==='bn'?'hi':sttLang==='hi'?'auto':'bn';
add('🎯 Listening language: '+STT_LANGN[sttLang]+'.','jarvis');log('🎯 stt lang: '+sttLang);refreshSettingToggles();}
function whisperAbortNow(){whisperAbort=true;if(silTimer){clearInterval(silTimer);silTimer=null;}
if(mr&&whisperLive){try{mr.stop();}catch(e){}whisperLive=false;}}
async function whisperListen(loop){
if(!micStream){try{await initVizAudio();}catch(e){}}
if(!micStream){add('Microphone did not start — please allow it.','jarvis');return;}
mrChunks=[];whisperAbort=false;
try{mr=new MediaRecorder(micStream,{mimeType:'audio/webm'});}
catch(e){try{mr=new MediaRecorder(micStream);}catch(e2){useWhisper=false;refreshSettingToggles();startListen(loop);return;}}
mr.ondataavailable=e=>{if(e.data&&e.data.size)mrChunks.push(e.data);};
mr.onstop=async()=>{whisperLive=false;if(silTimer){clearInterval(silTimer);silTimer=null;}
if(whisperAbort){whisperAbort=false;return;}
const blob=new Blob(mrChunks,{type:'audio/webm'});
if(blob.size<2500){if(convoMode&&loop)whisperListen(true);else setViz('idle');return;}
setViz('think');
try{const fd=new FormData();fd.append('audio',blob,'a.webm');fd.append('lang',sttLang);
const r=await fetchT('/api/stt',{method:'POST',body:fd},50000);
const j=await r.json();
if(j.error){add('Hearing error: '+j.error,'jarvis');if(convoMode&&loop)whisperListen(true);return;}
const t=(j.text||'').trim();
if(t){log('🎯 heard: "'+t.slice(0,42)+'"');inp.value=t;send();}
else if(convoMode&&loop)whisperListen(true);else setViz('idle');
}catch(e){const em=(e&&e.message)||'stt failed';log('⚠ '+em);let diag=em;
if(/failed to fetch/i.test(em)){try{const p=await(await fetch('/api/ping')).json();
diag=(p&&p.ok)?'Server busy / timeout — trying again':'Server is off! Start SB again.';}
catch(pe){diag='Server is off! Start SB again.';}}
add('Hearing problem: '+diag,'jarvis');if(convoMode&&loop)setTimeout(()=>{if(convoMode)whisperListen(true);},1500);else setViz('idle');}};
try{mr.start(250);whisperLive=true;}catch(e){add('Mic recording did not start: '+e.message,'jarvis');setViz('idle');return;}
setViz('listen');micBtn.classList.add('on');micBtn.textContent='⏹️';
let silent=0,heard=false;
silTimer=setInterval(()=>{if(!whisperLive||!analyser)return;
analyser.getByteTimeDomainData(freqData);
let sum=0;for(let i=0;i<freqData.length;i++){const v=(freqData[i]-128)/128;sum+=v*v;}
const rms=Math.sqrt(sum/freqData.length);
if(rms>0.025)heard=true;
if(heard&&rms<0.018){silent+=200;if(silent>1600){try{mr.stop();}catch(e){}}}
},200);
setTimeout(()=>{if(whisperLive){try{mr.stop();}catch(e){}}},15000);}
function startListen(loop){if(listening)return;
if(useWhisper){whisperListen(loop);return;}
const SR=window.SpeechRecognition||window.webkitSpeechRecognition;
rec=new SR();rec.lang='bn-BD';rec.interimResults=false;rec.maxAlternatives=1;
rec.onresult=e=>{const t=e.results[0][0].transcript;log('👂 heard: "'+t.slice(0,42)+'"');inp.value=t;send();};
rec.onend=()=>{listening=false;
if(convoMode&&loop){pendingListen=true;setViz('think');}
else{micBtn.classList.remove('on');micBtn.textContent='🎤';stopVizAudio();
if(wakeMode)setTimeout(startWakeListen,800);else if(vizMode==='listen')setViz('idle');}};
rec.onerror=()=>{listening=false;
if(convoMode&&loop){setTimeout(()=>{if(convoMode)startListen(true);},1200);}
else{micBtn.classList.remove('on');micBtn.textContent='🎤';stopVizAudio();
if(wakeMode)setTimeout(startWakeListen,800);else if(vizMode==='listen')setViz('idle');}};
try{rec.start();listening=true;micBtn.classList.add('on');micBtn.textContent='⏹️';setViz('listen');}
catch(e){listening=false;if(convoMode&&loop)setTimeout(()=>{if(convoMode)startListen(true);},1200);}}
function stopConvo(){convoMode=false;pendingListen=false;whisperAbortNow();
try{if(rec)rec.stop();}catch(e){}rec=null;listening=false;
micBtn.classList.remove('on');micBtn.textContent='🎤';stopVizAudio();setViz('idle');log('🎤 mic OFF');refreshSettingToggles();}
// ---------- Hey SB ওয়েক মোড ----------
let wakeMode=false,wakeRec=null;
function toggleWake(){wakeMode=!wakeMode;wakeBtn.classList.toggle('on',wakeMode);
if(wakeMode){if(convoMode)stopConvo();add('🎧 Wake mode is on — say "Hey SB" and I will listen.','jarvis');log('🎧 wake mode ON');startWakeListen();}
else{if(wakeRec){try{wakeRec.stop();}catch(e){}wakeRec=null;}add('Wake mode is off.','jarvis');log('🎧 wake mode OFF');}
refreshSettingToggles();}
function startWakeListen(){if(!wakeMode)return;
const SR=window.SpeechRecognition||window.webkitSpeechRecognition;
if(!SR){add('Wake mode is not supported in this window.','jarvis');wakeMode=false;wakeBtn.classList.remove('on');return;}
wakeRec=new SR();wakeRec.lang='bn-BD';wakeRec.interimResults=true;wakeRec.continuous=true;
let heard=false;
wakeRec.onresult=e=>{if(heard)return;
const t=e.results[e.results.length-1][0].transcript.toLowerCase();
const wt=t.replace(/\s+/g,'');
statusEl.textContent='🎧 '+t.slice(-28);
if(wt.indexOf('এসবি')>=0||/(^|\s)sb(\s|$)/.test(' '+wt+' ')){heard=true;
try{wakeRec.stop();}catch(err){}wakeRec=null;log('🎧 WAKE WORD detected!');if(sleepMode)wakeUp();speak('বলুন');
setTimeout(()=>{if(!listening&&!convoMode){initVizAudio();startListen(false);}},700);}};
wakeRec.onend=()=>{if(wakeMode&&!heard)setTimeout(startWakeListen,500);};
wakeRec.onerror=e=>{if(e&&e.error==='not-allowed'){add('🎤 Please allow the microphone.','jarvis');toggleWake();return;}
if(wakeMode&&!heard)setTimeout(startWakeListen,1500);};
try{wakeRec.start();}catch(e){add('Wake mode problem: '+e.message,'jarvis');}}
// ---------- সার্কিট প্যানেল (MEMORY/SKILLS/SOUL/SETTING) ----------
let panelData=null,openPanel=null;
function closeDrawer(){document.getElementById('drawer').hidden=true;openPanel=null;
document.querySelectorAll('.node').forEach(n=>n.classList.remove('on'));}
function memHTML(){if(!panelData)return 'Loading…';const m=panelData.memory;
let h='<div class="statrow"><div class="stat"><b>'+m.facts_count+'</b><span>FACTS</span></div>'
+'<div class="stat"><b>'+m.turns_count+'</b><span>TURNS</span></div>'
+'<div class="stat"><b>'+m.notes_count+'</b><span>NOTES</span></div></div>';
const facts=Object.entries(m.facts);
if(facts.length){h+='<div style="margin-bottom:6px;color:#80ccff;letter-spacing:1px;font-size:11px">SAVED FACTS</div>';
for(const [k,v] of facts)h+='<div class="kv"><b>'+esc(k)+'</b><span>'+esc(v)+'</span></div>';}
else h+='<div style="color:#5c7a99">Nothing saved yet — tell SB to remember something.</div>';
h+='<div class="phead2">TODAY</div><div id="todaymem" class="todaymem">'+esc(m.today_log||'—')+'</div>'
+'<div class="phead2">TASKS</div><div id="tasklist" class="todaymem">—</div>'
+'<div class="phead2">NOTES</div><div id="noteslist"></div>'
+'<div id="noteadd"><input id="noteinp" placeholder="note..." autocomplete="off" onkeydown="if(event.key===\'Enter\')addNote()"><button id="notebtn" onclick="addNote()">＋</button></div>';
return h;}
const SAFE_TEST={screenshot:1,volume:1,brightness:1,time:1,weather:1,web_search:1,briefing:1,clipboard:1,file:1,news:1};
function skillsHTML(){if(!panelData)return 'Loading…';
let h='<div class="testnote">SAFE SKILL TESTS</div><div class="skillgrid">';
for(const s of panelData.skills)h+='<div class="skill"><b>'+esc(s.name)+'</b><span>'+esc(s.desc)+'</span>'
+(SAFE_TEST[s.name]?'<button class="tbtn" onclick="testSkill(\''+s.name+'\')">Test</button>':'')+'</div>';
return h+'</div>';}
function showImage(url){const d=document.createElement('div');d.className='msg jarvis';
const im=document.createElement('img');im.src=url;im.alt='image';
im.style.cssText='max-width:100%;border-radius:10px;margin-top:8px;border:1px solid #24405e';
d.appendChild(im);chat.appendChild(d);chat.scrollTop=chat.scrollHeight;}
async function testSkill(tool){add('Test: '+tool,'user');log('testing '+tool);setViz('think');
try{const r=await fetch('/api/skill_test',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({tool})});
const j=await r.json();setViz('idle');
if(j.error){add('Error: '+j.error,'jarvis');return;}
add(j.result,'jarvis');log('✅ '+tool+' ok');
if(j.image)showImage(j.image);}
catch(e){setViz('idle');add('Test failed.','jarvis');}}
function soulHTML(){if(!panelData)return 'Loading…';const s=panelData.soul;
const rows=[['Name',s.name],['Personality',s.persona],['Language',s.language],['Owner',s.owner]];
let h='';for(const [k,v] of rows)if(v)h+='<div class="kv"><b>'+esc(k)+'</b><span>'+esc(v)+'</span></div>';
return h||'soul.yaml is empty.';}
function coreHTML(){if(!panelData)return '';
return '<div class="coregrid"><div class="corecard"><h3>MEMORY CORE</h3>'+memHTML()+'</div>'
+'<div class="corecard"><h3>SKILL MODULES</h3>'+skillsHTML()+'</div>'
+'<div class="corecard"><h3>PERSONA</h3>'+soulHTML()+'</div></div>';}
function settingHTML(){const c=panelData?panelData.core:{};
return coreHTML()+'<div id="apibox">Loading API settings…</div><div id="smartbox">Loading smart features…</div>'
+'<div class="setrow"><span class="lbl">🔊 Voice (TTS)</span><button class="tgl" id="tg-speak" onclick="toggleSpeak()">Toggle</button></div>'
+'<div class="setrow"><span class="lbl">🎤 Always listening</span><button class="tgl" id="tg-mic" onclick="toggleMic()">Toggle</button></div>'
+'<div class="setrow"><span class="lbl">🎧 Hey SB wake word</span><button class="tgl" id="tg-wake" onclick="toggleWake()">Toggle</button></div>'
+'<div class="setrow"><span class="lbl">👏 Clap to wake</span><button class="tgl" id="tg-clap" onclick="toggleClap()">Toggle</button></div>'
+'<div class="setrow"><span class="lbl">🎙️ Voice engine</span><button class="tgl" id="tg-gtts" onclick="toggleGtts()">Toggle</button></div>'
+'<div class="setrow"><span class="lbl">🎙️ Voice-to-voice</span><button class="tgl" id="tg-vonly" onclick="toggleVoiceOnly()">Toggle</button></div>'
+'<div class="setrow"><span class="lbl">🚀 Autopilot</span><button class="tgl" id="tg-auto" onclick="toggleAutopilot()">Toggle</button></div>'
+'<div class="setrow"><span class="lbl">🎯 Whisper STT (accurate hearing)</span><button class="tgl" id="tg-whisper" onclick="toggleWhisper()">Toggle</button></div>'
+'<div class="setrow"><span class="lbl">🎯 Listening language</span><button class="tgl" id="tg-sttlang" onclick="toggleSttLang()">Bengali</button></div>'
+'<div class="setrow"><span class="lbl">🎯 Hearing test</span><button class="tgl" onclick="testHear()">Test</button></div>'
+'<div class="setrow"><span class="lbl">🔊 Voice test</span><button class="tgl" onclick="testVoice()">Test</button></div>'
+'<div class="setrow"><span class="lbl">🔗 Connection test</span><button class="tgl" onclick="testConn()">Test</button></div>'
+'<div class="setrow" style="flex-direction:column;align-items:flex-start;gap:6px"><span class="lbl">📱 Mobile remote</span><img id="remoteqr" style="width:140px;border-radius:8px;display:none"><small id="remoteurl" style="color:#7fd0ff;font-size:10px;word-break:break-all"></small><small style="color:#5c7a99;font-size:10px">Scan the QR code with your phone on the same WiFi</small></div>'
+'<div class="setrow"><span class="lbl">🧠 Engine</span><span style="font-family:Consolas,monospace;font-size:11px;color:#7fd0ff">'+esc(c.provider||'')+' / '+esc(c.model||'')+'</span></div>'
+'<div class="setrow"><span class="lbl">🗑️ Clear chat</span><button class="tgl" onclick="chat.innerHTML=\'\'">Clear</button></div>'
+'<div class="phead2">SYSTEM LOG</div><div id="syslog" class="syslog"></div>'
+'<div class="setrow"><span class="lbl">💾 Export memory</span><button class="tgl" onclick="window.open(\'/api/memory_export\',\'_blank\')">Download</button></div>';}
async function loadRemoteInfo(){try{const j=await(await fetch('/api/remote_info')).json();
const q=document.getElementById('remoteqr');if(q&&j.qr){q.src=j.qr;q.style.display='block';}
const u=document.getElementById('remoteurl');if(u)u.textContent=j.url||'';}catch(e){}}
function refreshSettingToggles(){const _sl=document.getElementById('tg-sttlang');if(_sl)_sl.textContent=STT_LANGN[sttLang];const map={speak:typeof speakOn!=='undefined'&&speakOn,mic:typeof convoMode!=='undefined'&&convoMode,wake:typeof wakeMode!=='undefined'&&wakeMode,clap:typeof clapMode!=='undefined'&&clapMode,gtts:typeof voiceEngine!=='undefined'&&voiceEngine==='gtts',whisper:typeof useWhisper!=='undefined'&&useWhisper,vonly:typeof voiceOnly!=='undefined'&&voiceOnly,auto:typeof autopilot!=='undefined'&&autopilot};
loadRemoteInfo();
for(const k in map){const el=document.getElementById('tg-'+k);if(el)el.classList.toggle('on',!!map[k]);}}
function toggleDrawer(p){
if(openPanel===p){closeDrawer();return;}
openPanel=p;
document.querySelectorAll('.node').forEach(n=>n.classList.toggle('on',n.dataset.p===p));
const titles={setting:'SB CORE · SETTINGS'};
document.getElementById('dtitle').textContent=titles[p]||p;
const b=document.getElementById('dbody');
if(p==='setting'){b.innerHTML=settingHTML();refreshSettingToggles();loadApiSettings();loadSmart();renderNotes(panelData?panelData.notes:[]);
fetch('/api/tasks').then(r=>r.json()).then(j=>{const el=document.getElementById('tasklist');
if(el){const q=j.pending||[];el.textContent=q.length?q.map(x=>'• ['+x.id+'] '+x.text).join('\n'):'No pending tasks.';}}).catch(()=>{});
const sl=document.getElementById('syslog');if(sl)sl.innerHTML=logBuf.map(x=>'<div>'+esc(x)+'</div>').join('');}
document.getElementById('drawer').hidden=false;}
document.querySelectorAll('.node').forEach(n=>{n.onclick=()=>toggleDrawer(n.dataset.p);});
function drawWires(){const svg=document.getElementById('wires'),zone=document.getElementById('corezone'),core=document.getElementById('core');
if(!svg||!zone||!core)return;
const zr=zone.getBoundingClientRect(),cr=core.getBoundingClientRect();
const colors={'n-mem':'#22d3ee','n-skl':'#4ade80','n-sol':'#fb7185','n-set':'#94a3b8'};
let h='';
document.querySelectorAll('.node').forEach(n=>{
const r=n.getBoundingClientRect();
const x1=r.right-zr.left,y1=r.top+r.height/2-zr.top;
const x2=Math.max(0,cr.left-zr.left-6),y2=Math.max(cr.top-zr.top+34,Math.min(cr.bottom-zr.top-34,y1));
const mx=(x1+x2)/2;
const cls=n.classList.contains('n-mem')?'n-mem':n.classList.contains('n-skl')?'n-skl':n.classList.contains('n-sol')?'n-sol':'n-set';
h+='<path d="M'+x1.toFixed(1)+','+y1.toFixed(1)+' C'+mx.toFixed(1)+','+y1.toFixed(1)+' '+mx.toFixed(1)+','+y2.toFixed(1)+' '+x2.toFixed(1)+','+y2.toFixed(1)+'" stroke="'+colors[cls]+'"/>';});
svg.setAttribute('viewBox','0 0 '+zr.width.toFixed(0)+' '+zr.height.toFixed(0));
svg.innerHTML=h;}
addEventListener('resize',drawWires);
// ---------- ট্যাব ----------
// ---------- নোট ----------
function renderNotes(list){const el=document.getElementById('noteslist');if(!el)return;
if(!list||!list.length){el.innerHTML='<div style="color:#5c7a99;font-size:12px">No notes yet — write below and press ＋.</div>';return;}
el.innerHTML='';
for(const n of list){const d=document.createElement('div');d.className='note';
const dt=new Date(n.created*1000);
d.textContent=n.text;
const sm=document.createElement('small');sm.textContent=dt.toLocaleString('bn-BD');d.appendChild(sm);
el.appendChild(d);}}
async function addNote(){const i=document.getElementById('noteinp'),t=i.value.trim();if(!t)return;i.value='';
try{const r=await fetch('/api/note',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text:t})});
const j=await r.json();if(j.notes)renderNotes(j.notes);log('📝 note saved');}
catch(e){add('Note was not saved.','jarvis');}}

// ---------- প্যানেল ডেটা ----------
async function loadPanels(){
try{const r=await fetch('/api/panels');const j=await r.json();panelData=j;
/* net pill is set by the agents poll (real API status) */
const tm=document.getElementById('todaymem');if(tm)tm.textContent=j.memory.today_log||'—';
renderNotes(j.notes);log('📊 panels loaded');
if(openPanel){const p=openPanel;closeDrawer();toggleDrawer(p);}
drawWires();
}catch(e){log('⚠ panels load failed');}}
// ---------- টেলিমেট্রি ----------
const bootT=Date.now();
setInterval(()=>{const el=document.getElementById('tstats');if(!el)return;
const s=Math.floor((Date.now()-bootT)/1000);
const hh=String(Math.floor(s/3600)).padStart(2,'0'),mm=String(Math.floor(s/60)%60).padStart(2,'0'),ss=String(s%60).padStart(2,'0');
el.innerHTML='⏱ Session '+hh+':'+mm+':'+ss+'<br>💬 Messages '+msgCount+'<br>📡 Mode '+vizMode.toUpperCase()+'<br>🔊 '+(speakOn?'VOICE ON':'MUTED');},1000);


// ===== SB Agents v7.4: construction site, always-working robots =====
const ROOMS=[['video','VIDEO STUDIO'],['design','DESIGN ROOM'],['website','WEBSITE LAB'],['search','SEARCH ROOM'],['office','OFFICE'],['social','SOCIAL ROOM']];
let AGMETA=[],AGSTATE={},selectedAgent='',toastT=null;
window.selectedAgent='';
function toast(m){const el=document.getElementById('toast');el.textContent=m;el.classList.add('show');clearTimeout(toastT);toastT=setTimeout(()=>el.classList.remove('show'),3400);}
async function logoutSB(){await fetch('/api/auth/logout',{method:'POST'});location.href='/login';}
const JOBS=['hammer','carry','weld','cart','type','scan'];
function workerSVG(c,job){
 let prop='';
 if(job==='hammer')prop='<g class="tool"><rect x="44" y="38" width="4" height="20" rx="2" fill="#b45309" transform="rotate(24 46 48)"/><rect x="40" y="30" width="15" height="8" rx="2" fill="#94a3b8"/></g>';
 if(job==='weld')prop='<g class="tool"><rect x="44" y="44" width="16" height="4" rx="2" fill="#64748b" transform="rotate(28 52 46)"/></g><g class="spark"><path d="M62 58 l3-7 M62 58 l8-3 M62 58 l7 4 M62 58 l2 8 M62 58 l-5 6" stroke="#fde68a" stroke-width="2.2" stroke-linecap="round"/><circle cx="62" cy="58" r="3.4" fill="#fff7cc"/></g>';
 if(job==='carry')prop='<g class="box"><rect x="14" y="34" width="32" height="26" rx="3" fill="#b07a3f"/><rect x="14" y="34" width="32" height="7" fill="#8a5a2b"/><path d="M30 34 v26 M14 47 h32" stroke="#7c4a21" stroke-width="2.4"/></g>';
 if(job==='cart')prop='<g><rect x="38" y="58" width="30" height="16" rx="3" fill="#334155" stroke="#7dd3fc" stroke-width="1.6"/><rect x="43" y="48" width="20" height="12" rx="2" fill="#b07a3f"/><circle cx="46" cy="78" r="5" fill="#0f172a" stroke="#7dd3fc"/><circle cx="62" cy="78" r="5" fill="#0f172a" stroke="#7dd3fc"/></g>';
 if(job==='type')prop='<g><rect x="34" y="46" width="26" height="18" rx="2" fill="#0b2538" stroke="#38bdf8" stroke-width="1.8"/><path d="M38 52 h18 M38 57 h13" stroke="#7dd3fc" stroke-width="2.2" stroke-linecap="round"/></g>';
 if(job==='scan')prop='<g class="tool"><rect x="46" y="26" width="5" height="18" rx="2" fill="#475569" transform="rotate(-18 48 35)"/><circle cx="53" cy="24" r="5" fill="#a5f3fc"/><circle cx="53" cy="24" r="9" fill="none" stroke="#22d3ee" stroke-width="1.6" opacity=".75"/></g>';
 return '<svg viewBox="0 0 72 96">'
 +'<g class="leg legL"><rect x="24" y="60" width="9" height="26" rx="4.5" fill="#26364f"/><ellipse cx="27" cy="89" rx="8.5" ry="4" fill="#0a1424"/></g>'
 +'<g class="leg legR"><rect x="39" y="60" width="9" height="26" rx="4.5" fill="#1b2940"/><ellipse cx="45" cy="89" rx="8.5" ry="4" fill="#0a1424"/></g>'
 +'<g class="arm armL"><rect x="13" y="40" width="9" height="27" rx="4.5" fill="'+c+'"/><circle cx="17.5" cy="69" r="5" fill="#334155"/></g>'
 +'<rect x="20" y="36" width="32" height="29" rx="9" fill="'+c+'" stroke="rgba(2,10,22,.55)" stroke-width="1.6"/>'
 +'<rect x="40" y="36" width="12" height="29" rx="6" fill="rgba(2,10,22,.28)"/>'
 +'<rect x="20" y="50" width="32" height="5" fill="rgba(255,255,255,.85)"/>'
 +'<circle cx="36" cy="45" r="4.6" fill="#e0f2fe"/><circle cx="36" cy="45" r="2.2" fill="#0284c7"/>'
 +'<g class="arm armR"><rect x="50" y="40" width="9" height="27" rx="4.5" fill="'+c+'" opacity=".88"/><circle cx="54.5" cy="69" r="5" fill="#334155"/></g>'
 +prop
 +'<rect x="19" y="8" width="34" height="30" rx="13" fill="'+c+'" stroke="rgba(2,10,22,.55)" stroke-width="1.6"/>'
 +'<rect x="41" y="8" width="12" height="30" rx="6" fill="rgba(2,10,22,.26)"/>'
 +'<rect x="23" y="15" width="26" height="17" rx="8" fill="#0a1626"/>'
 +'<circle cx="31" cy="23.5" r="3.1" fill="#a5f3fc"/><circle cx="41" cy="23.5" r="3.1" fill="#a5f3fc"/>'
 +'<path d="M31 29.5 q5 3 10 0" stroke="#7dd3fc" stroke-width="1.8" fill="none" stroke-linecap="round"/>'
 +'<path d="M20 13 a17 13 0 0 1 32 0 z" fill="rgba(255,255,255,.28)"/>'
 +'<rect x="16" y="11" width="40" height="5" rx="2.5" fill="'+c+'"/>'
 +'<circle cx="36" cy="5" r="3" fill="#fde68a"/></svg>';}
const W={}; // id -> worker runtime
const SPOTS=[[20,63],[30,72],[40,66],[50,76],[60,68],[70,75],[80,64],[26,84],[38,88],[52,90],[64,86],[76,88],[45,58],[67,57]];
const WORKSPOTS=[[38,60],[46,64],[54,60],[62,64],[42,70],[58,70],[50,56],[34,66],[66,66],[46,74],[56,74],[50,66],[40,56],[60,56]];
function loungeSpot(i){const q=SPOTS[i%SPOTS.length];return {x:q[0],y:q[1]};}
function roomSpot(a){const i=AGMETA.findIndex(x=>x.id===a.id);const q=WORKSPOTS[i%WORKSPOTS.length];return {x:q[0],y:q[1]};}
function buildSite(){
 const box=document.getElementById('workers');box.innerHTML='';
 AGMETA.forEach((a,i)=>{const d=document.createElement('div');const job=JOBS[i%JOBS.length];
  d.className='worker job-'+job;d.id='w-'+a.id;
  d.style.setProperty('--c',a.color);d.title=a.name+' — click to hear who I am';
  const sc=0.78+(SPOTS[i%SPOTS.length][1]-55)/90;d.style.width=(62*sc)+'px';d.style.height=(92*sc)+'px';
  d.innerHTML='<div class="wbadge">'+a.badge+'</div><div class="figwrap"><div class="fig">'+workerSVG(a.color,job)+'</div></div><div class="wshadow"></div><div class="prog"><i></i></div>';
  d.onclick=()=>selectAgent(a.id,true);box.appendChild(d);
  const sp=loungeSpot(i);W[a.id]={el:d,x:sp.x,y:sp.y,home:sp,queue:[],moving:false,place:'lounge',want:'lounge',arrivedAt:0,meta:a,job:job,patrolDir:1,nextPatrol:Date.now()+1500+i*700};
  place(W[a.id]);});
 renderList();}
function place(w){w.el.style.left=w.x+'%';w.el.style.top=w.y+'%';w.el.style.zIndex=10+Math.round(w.y);}
function walkTo(w,pts,done){w.queue=pts.slice();w.onArrive=done||null;if(!w.moving)stepWorker(w);}
function stepWorker(w){const target=w.queue[0];
 if(!target){w.moving=false;w.el.classList.remove('walking');w.arrivedAt=Date.now();
   if(w.place==='room')w.el.classList.add('atwork');else w.el.classList.remove('atwork');
   if(w.onArrive){const f=w.onArrive;w.onArrive=null;f();}renderList();return;}
 w.moving=true;w.el.classList.add('walking');w.el.classList.remove('atwork');
 const dx=target.x-w.x,dy=target.y-w.y,dist=Math.hypot(dx,dy*1.6);
 if(Math.abs(dx)>0.4)w.el.classList.toggle('flip',dx<0);
 const dur=Math.max(260,dist/26*1000),t0=performance.now(),x0=w.x,y0=w.y;
 (function frame(now){const p=Math.min(1,(now-t0)/dur);w.x=x0+dx*p;w.y=y0+dy*p;place(w);
   if(p<1)requestAnimationFrame(frame);else{w.queue.shift();stepWorker(w);}})(t0);}
function goRoom(w){if(w.place==='room'||w.want==='room'&&w.moving)return;w.want='room';
 const spot=roomSpot(w.meta);
 walkTo(w,[{x:(w.x+spot.x)/2,y:Math.max(w.y,spot.y)+4},{x:spot.x,y:spot.y}],()=>{w.place='room';renderList();});renderList();}
function goLounge(w){if(w.place==='lounge'&&!w.moving)return;w.want='lounge';
 walkTo(w,[{x:(w.x+w.home.x)/2,y:Math.max(w.y,w.home.y)+3},{x:w.home.x,y:w.home.y}],()=>{w.place='lounge';renderList();});renderList();}
/* idle patrol: carry/cart workers stroll a few steps, then keep working */
setInterval(()=>{const now=Date.now();
 for(const id in W){const w=W[id];
  if(w.moving||w.place!=='lounge'||now<w.nextPatrol||now<(w.holdUntil||0))continue;
  if(w.job!=='carry'&&w.job!=='cart')continue;
  w.patrolDir*=-1;const tx=w.home.x+w.patrolDir*5.5;
  w.nextPatrol=now+5200+Math.random()*2600;
  walkTo(w,[{x:tx,y:w.home.y+1.2},{x:w.home.x,y:w.home.y}],()=>{w.place='lounge';});}},900);
function workerStatus(a){const w=W[a.id],st=AGSTATE[a.id]||{};
 if(w&&(w.moving&&w.want==='room'))return 'going';
 if(st.state==='working'||(w&&w.place==='room'))return 'working';
 return 'waiting';}
function renderList(){const el=document.getElementById('agentlist');if(!el||!AGMETA.length)return;
 el.innerHTML=AGMETA.map(a=>{const s=workerStatus(a),st=AGSTATE[a.id]||{};
  const lab=s==='working'?'● Working':s==='going'?'● Going':'● Ready';
  return '<div class="agrow'+(selectedAgent===a.id?' sel':'')+'" style="--c:'+a.color+'" onclick="selectAgent(\''+a.id+'\',true)">'
  +'<div class="badge">'+a.badge+'</div><div class="nm"><b>'+a.name+'</b><span>'+(st.done||0)+' done'+(st.failed?' · '+st.failed+' failed':'')+'</span></div>'
  +'<span class="st '+s+'">'+lab+'</span></div>';}).join('');
 document.getElementById('agcount').textContent=AGMETA.length+' Active';}
function speakAgent(a){try{const synth=window.speechSynthesis;if(!synth)return;synth.cancel();
 const u=new SpeechSynthesisUtterance(a.greeting_bn||a.greeting);u.lang='bn-BD';u.pitch=a.pitch;u.rate=a.rate;
 let vs=synth.getVoices().filter(v=>/^bn/i.test(v.lang));if(!vs.length)vs=synth.getVoices().filter(v=>/^en/i.test(v.lang));
 if(vs.length)u.voice=vs[AGMETA.findIndex(x=>x.id===a.id)%vs.length];
 synth.speak(u);}catch(e){}}
function selectAgent(id,speakIt){selectedAgent=id;window.selectedAgent=id;
 const a=AGMETA.find(x=>x.id===id);if(!a)return;
 document.querySelectorAll('.worker').forEach(e=>e.classList.toggle('sel',e.id==='w-'+id));
 inp.placeholder='Give work to '+a.name+'…';inp.focus();renderList();
 const w=W[id];if(w){w.holdUntil=Date.now()+12000;goRoom(w);}
 if(speakIt){speakAgent(a);add('🤖 '+a.greeting,'jarvis');toast(a.name+' is listening — type or speak your task.');}}
window.sbOptimistic=function(t){if(selectedAgent&&W[selectedAgent])goRoom(W[selectedAgent]);};
function drawGraph(events){const c=document.getElementById('graph');if(!c)return;const x=c.getContext('2d');
 const Wd=c.width,H=c.height;x.clearRect(0,0,Wd,H);
 const now=Date.now()/1000,buckets=Array(12).fill(0);
 for(const e of events){const age=now-e.t;if(age<3600)buckets[11-Math.min(11,Math.floor(age/300))]++;}
 const mx=Math.max(2,...buckets);
 x.strokeStyle='rgba(56,189,248,.18)';x.lineWidth=1;
 for(let i=1;i<4;i++){x.beginPath();x.moveTo(34,H*i/4-14);x.lineTo(Wd-12,H*i/4-14);x.stroke();}
 const pts=buckets.map((v,i)=>[34+i*(Wd-52)/11,H-26-(v/mx)*(H-58)]);
 x.beginPath();pts.forEach((p,i)=>i?x.lineTo(p[0],p[1]):x.moveTo(p[0],p[1]));
 x.strokeStyle='#22d3ee';x.lineWidth=3;x.shadowColor='#22d3ee';x.shadowBlur=9;x.stroke();x.shadowBlur=0;
 x.lineTo(pts[11][0],H-26);x.lineTo(pts[0][0],H-26);x.closePath();
 x.fillStyle='rgba(34,211,238,.16)';x.fill();
 x.fillStyle='#7dd3fc';pts.forEach(p=>{x.beginPath();x.arc(p[0],p[1],3.4,0,7);x.fill();});
 x.fillStyle='#6b8aa8';x.font='19px Consolas';x.fillText('60 min ago',34,H-4);x.fillText('now',Wd-52,H-4);
 if(!events.length){x.fillStyle='#7fa8cc';x.font='21px Segoe UI';x.fillText('No activity yet — give SB a task.',120,H/2);}}
function renderFeed(events){const el=document.getElementById('feed');if(!el)return;
 if(!events.length){el.innerHTML='<div style="color:#5c7a99;font-size:12px;padding:6px">Nothing yet. Real agent activity will appear here.</div>';return;}
 el.innerHTML=events.slice(-30).reverse().map(e=>{const a=AGMETA.find(x=>x.id===e.agent);
  const time=new Date(e.t*1000).toLocaleTimeString([],{hour:'2-digit',minute:'2-digit'});
  return '<div class="fev" style="--c:'+(a?a.color:'#38bdf8')+'"><span class="dot"></span><div>'+esc(e.msg)+'<small>'+time+'</small></div></div>';}).join('');}
let agentsBuilt=false;
async function pollAgents(){try{const j=await(await fetch('/api/agents')).json();
 if(!agentsBuilt){AGMETA=j.agents;buildSite();agentsBuilt=true;}
 AGSTATE=j.status;
 for(const a of AGMETA){const w=W[a.id],st=j.status[a.id]||{};
   if(st.state==='working')goRoom(w);
   else if(w.place==='room'&&!w.moving&&Date.now()-w.arrivedAt>2200&&Date.now()>(w.holdUntil||0))goLounge(w);}
 renderList();renderFeed(j.events);drawGraph(j.events);
 document.getElementById('totdone').textContent=j.totals.done;
 document.getElementById('st-done').textContent=j.totals.done;
 document.getElementById('st-working').textContent=j.totals.working;
 document.getElementById('fc-br-s').textContent=j.totals.done+' done';
 for(const [cid,aid] of [['fc-tl','video_agent'],['fc-tr','website_agent'],['fc-bl','excel_agent']]){
  const st=j.status[aid]||{};const el=document.getElementById(cid+'-s');
  if(el)el.textContent=st.state==='working'?('Working: '+(st.task||'').slice(0,42)):'Ready — building';}
 document.getElementById('totwork').textContent=j.totals.working;
 document.getElementById('sysbrain').textContent=j.api.label+' · '+j.api.model;
 const apiEl=document.getElementById('sysapi'),net=document.getElementById('net');
 if(j.api.has_key){apiEl.textContent='✅ Set';apiEl.style.color='#4ade80';
   net.textContent='● All Systems Online';net.classList.remove('warn');}
 else{apiEl.textContent='⚠️ Not set — open Settings';apiEl.style.color='#fbbf24';
   net.textContent='● API key not set';net.classList.add('warn');}
 document.getElementById('sysok').textContent=j.api.has_key?'● Online':'● Needs API key';
 document.getElementById('sysok').style.color=j.api.has_key?'#4ade80':'#fbbf24';
 }catch(e){}}
window.sbPoll=pollAgents;
pollAgents();setInterval(pollAgents,1500);

/* ===== Theme system: 1 Construction, 2 Jarvis HUD, 3 Glass Office, 4 Neon City.
   A theme 5 = ChatGPT Tron HTML in THEMES. ===== */
let THEMES={active:'5',names:{'1':'Theme 1 · Construction','2':'Theme 2 · Space Station','3':'Theme 3 · Cyber City','4':'Theme 4 · Golden Palace','5':'Theme 5 · Enterprise'}};
function renderThemes(){const sel=document.getElementById('themesel');if(!sel)return;
 sel.innerHTML=Object.keys(THEMES.names).map(k=>'<option value="'+k+'"'+(k===THEMES.active?' selected':'')+'>'+esc(THEMES.names[k])+'</option>').join('');
 document.body.dataset.theme=THEMES.active;}
async function saveThemes(){try{await fetch('/api/theme',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(THEMES)});}catch(e){}}
function setTheme(v){THEMES.active=String(v);renderThemes();saveThemes();toast(THEMES.names[THEMES.active]+' applied');}
function renameTheme(){const cur=THEMES.names[THEMES.active];
 const n=prompt('Rename this theme:',cur);if(!n||!n.trim())return;
 THEMES.names[THEMES.active]=n.trim().slice(0,48);renderThemes();saveThemes();toast('Theme renamed: '+THEMES.names[THEMES.active]);}
(async()=>{try{const j=await(await fetch('/api/theme')).json();
 if(j&&j.names){THEMES={active:String(j.active||'1'),names:Object.assign({},THEMES.names,j.names)};
 const OLD={'Theme 2 · Jarvis HUD':'Theme 2 · Space Station','Theme 3 · Glass Office':'Theme 3 · Cyber City','Theme 4 · Neon City':'Theme 4 · Golden Palace','Theme 5 · ChatGPT Tron':'Theme 5 · Enterprise'};
 for(const k in THEMES.names)if(OLD[THEMES.names[k]])THEMES.names[k]=OLD[THEMES.names[k]];}}catch(e){}
 if(!localStorage.getItem('sbThemeMainV2')){THEMES.active='5';localStorage.setItem('sbThemeMainV2','1');saveThemes();}
 renderThemes();})();



/* Cyber City live 3D overlay (Three.js, lazy; image scene is fallback) */
let city3dOn=false;
function initCity3D(){
 if(city3dOn||document.body.dataset.theme!=='3')return;city3dOn=true;
 const load=()=>{try{
  const cv=document.getElementById('city3d'),wrap=document.getElementById('sitewrap');
  const renderer=new THREE.WebGLRenderer({canvas:cv,alpha:true,antialias:true});
  renderer.setPixelRatio(Math.min(devicePixelRatio,1.5));
  const scene=new THREE.Scene();
  const cam=new THREE.PerspectiveCamera(48,2,.1,100);cam.position.set(0,4.2,11);cam.lookAt(0,1,0);
  scene.add(new THREE.AmbientLight(0x88ccff,.9));
  const dl=new THREE.DirectionalLight(0xffffff,.8);dl.position.set(4,8,6);scene.add(dl);
  const mat=c=>new THREE.MeshStandardMaterial({color:c,emissive:c,emissiveIntensity:.16,roughness:.35,metalness:.5});
  function car(color,z,speed,dir){
   const g=new THREE.Group();
   const body=new THREE.Mesh(new THREE.BoxGeometry(1.5,.32,.62),mat(color));body.position.y=.28;g.add(body);
   const cab=new THREE.Mesh(new THREE.BoxGeometry(.72,.3,.55),mat(0x9be7ff));cab.position.set(-.05,.56,0);g.add(cab);
   [[-.5,-.32],[.5,-.32],[-.5,.32],[.5,.32]].forEach(p=>{const w=new THREE.Mesh(new THREE.CylinderGeometry(.15,.15,.1,14),mat(0x111827));w.rotation.x=Math.PI/2;w.position.set(p[0],.15,p[1]);g.add(w);});
   const beam=new THREE.Mesh(new THREE.ConeGeometry(.28,1.6,14,1,true),new THREE.MeshBasicMaterial({color:0xfef9c3,transparent:true,opacity:.28}));
   beam.rotation.z=Math.PI/2*dir;beam.position.set(dir*1.4,.3,0);g.add(beam);
   g.scale.setScalar(.55);g.position.set(dir>0?-9:9,-.9,z);if(dir<0)g.rotation.y=Math.PI;scene.add(g);
   return{g,speed:speed*dir};}
  const cars=[car(0x22d3ee,2.6,2.6,1),car(0xe879f9,1.4,2.0,-1),car(0xfacc15,3.6,3.4,1)];
  function robot(color,x,z){
   const g=new THREE.Group();
   const body=new THREE.Mesh((THREE.CapsuleGeometry?new THREE.CapsuleGeometry(.26,.4,4,10):new THREE.SphereGeometry(.34,14,12)),mat(color));body.position.y=.85;g.add(body);
   const head=new THREE.Mesh(new THREE.SphereGeometry(.3,16,12),mat(color));head.position.y=1.5;g.add(head);
   const visor=new THREE.Mesh(new THREE.BoxGeometry(.38,.16,.06),mat(0x06121f));visor.position.set(0,1.52,.27);g.add(visor);
   const legs=[];[-.14,.14].forEach(off=>{const l=new THREE.Mesh(new THREE.CylinderGeometry(.08,.09,.55,8),mat(color));l.geometry.translate(0,-.27,0);l.position.set(off,.55,0);g.add(l);legs.push(l);});
   const arms=[];[-.38,.38].forEach(off=>{const a=new THREE.Mesh(new THREE.CylinderGeometry(.07,.07,.5,8),mat(color));a.geometry.translate(0,-.24,0);a.position.set(off,1.08,0);g.add(a);arms.push(a);});
   g.scale.setScalar(.62);g.position.set(x,-.7,z);scene.add(g);return{g,legs,arms,ph:Math.random()*6};}
  const bots=[robot(0x38bdf8,-3.4,.4),robot(0xf472b6,3.2,.2),robot(0x4ade80,.6,-.4),robot(0xfacc15,-1.2,.9)];
  const pts=new THREE.BufferGeometry();const N=260,pos=new Float32Array(N*3);
  for(let i=0;i<N;i++){pos[i*3]=(Math.random()-.5)*18;pos[i*3+1]=Math.random()*6;pos[i*3+2]=(Math.random()-.5)*6;}
  pts.setAttribute('position',new THREE.BufferAttribute(pos,3));
  scene.add(new THREE.Points(pts,new THREE.PointsMaterial({color:0x67e8f9,size:.05,transparent:true,opacity:.85})));
  let last=performance.now();
  (function tick(now){
   requestAnimationFrame(tick);
   if(document.body.dataset.theme!=='3')return;
   const dt=Math.min(.05,(now-last)/1000);last=now;const t=now/1000;
   const w=wrap.clientWidth,h=wrap.clientHeight;
   if(cv.width!==w||cv.height!==h){renderer.setSize(w,h,false);cam.aspect=w/h;cam.updateProjectionMatrix();}
   cars.forEach(c=>{c.g.position.x+=c.speed*dt;if(c.g.position.x>10)c.g.position.x=-10;if(c.g.position.x<-10)c.g.position.x=10;c.g.position.y=-.9+Math.abs(Math.sin(t*9+c.speed))*0.02;});
   bots.forEach((b,i)=>{const s=Math.sin(t*5+b.ph);b.legs[0].rotation.x=s*.8;b.legs[1].rotation.x=-s*.8;b.arms[0].rotation.x=-s*.7;b.arms[1].rotation.x=s*.7;b.g.position.y=-.7+Math.abs(Math.cos(t*5+b.ph))*.05;b.g.position.x+=Math.sin(t*.35+b.ph)*dt*.35;});
   renderer.render(scene,cam);
  })(last);
 }catch(e){console.log('3D fallback',e);}};
 if(window.THREE)load();
 else{const sc=document.createElement('script');sc.src='/assets/three.min.js';sc.onload=load;sc.onerror=()=>console.log('Three.js offline, image scene fallback');document.head.appendChild(sc);}
}
const _setTheme=setTheme;setTheme=function(v){_setTheme(v);initCity3D();};
setTimeout(initCity3D,800);

let apiCfg=null;
async function loadApiSettings(){try{apiCfg=await(await fetch('/api/settings')).json();const el=document.getElementById('apibox');if(!el)return;
let h='<div class="phead2">🔑 API SETTINGS — choose your Main Brain</div>';
for(const pid in apiCfg.providers){const p=apiCfg.providers[pid];
const slots=Math.max(10,(p.keys||[]).length);
let kh='<div id="slots-'+pid+'" style="display:none">';
for(let i=0;i<slots;i++){const k=(p.keys||[])[i];kh+='<input type="password" class="keyslot" data-pid="'+pid+'" onchange="saveApiSettingsSilent()" placeholder="Key '+(i+1)+(k?' '+k.masked+(k.cooldown?' ⏳'+k.cooldown+'s cooldown':' ✅'):'')+'" autocomplete="off">';}
kh+='<button class="tbtn" onclick="addSlot(\''+pid+'\')">＋ Add another key</button></div>';
h+='<div class="apicard" style="--c:'+p.color+'"><label><input type="radio" name="mainbrain" value="'+pid+'" '+(apiCfg.main===pid?'checked':'')+' onchange="mainBrainChanged(\''+pid+'\')"> <b style="color:'+p.color+';cursor:pointer" onclick="toggleSlots(\''+pid+'\')">'+p.label+' ▾</b> <span style="font-size:11px;color:#9fb6cc">'+(p.keys?p.keys.length:0)+' keys — click the name to open the slots</span></label>'
+kh
+'<select id="model-'+pid+'">'+p.models.map(m=>'<option '+(m===p.model?'selected':'')+'>'+m+'</option>').join('')+'</select>'
+'<button class="tbtn" onclick="testApi(\''+pid+'\')">Test</button> <span id="tres-'+pid+'" style="font-size:11px"></span></div>';}
h+='<div class="apicard" style="--c:#facc15"><b>🧑‍🏫 Main Trainer + GitHub</b>'
+'<input id="gh-repo" placeholder="GitHub repo URL" value="'+esc(apiCfg.github.repo)+'">'
+'<input type="password" id="gh-token" placeholder="GitHub token '+(apiCfg.github.token_masked||'')+'" autocomplete="off">'
+'<label>Trainer time <input id="tr-time" type="time" value="'+esc(apiCfg.trainer.time||'03:00')+'" style="width:auto"></label> '
+'<button class="tbtn" onclick="trainerNow()">▶ Train now</button> <button class="tbtn" onclick="trainerApprove()">✅ Approve big change</button>'
+'<div id="trlog" style="font-size:11px;color:#9fb6cc;white-space:pre-wrap"></div></div>'
+'<div class="apicard" style="--c:#38bdf8"><b>📧 Mail (SMTP) — sends the forgot-password code</b>'
+'<input id="smtp-host" placeholder="SMTP host (for example smtp.gmail.com)">'
+'<input id="smtp-port" placeholder="Port (587)" value="587">'
+'<input id="smtp-user" placeholder="Mail user / email">'
+'<input id="smtp-pass" type="password" placeholder="Mail password / app password (masked)" autocomplete="off">'
+'<input id="smtp-from" placeholder="From email (leave empty to use the user)">'
+'<button class="tbtn" onclick="saveSmtp()">💾 SMTP Save</button> <span id="smtpres" style="font-size:11px"></span></div>'
+'<div class="apicard" style="--c:#4ade80"><b>⬆️ GitHub Update</b> <button class="tbtn" onclick="checkUpdate()">Check for Update</button> <span id="updres" style="font-size:11px"></span></div>'
+'<button class="tbtn" onclick="saveApiSettings()">💾 Save API Settings</button> <span id="apisaved"></span>';
el.innerHTML=h;loadTrainerLog();}catch(e){}}

function toggleSlots(pid){const el=document.getElementById('slots-'+pid);el.style.display=el.style.display==='none'?'block':'none';}
function addSlot(pid){const box=document.getElementById('slots-'+pid);const n=box.querySelectorAll('.keyslot').length;
if(n>=20){alert('Maximum 20 keys');return}
const inp=document.createElement('input');inp.type='password';inp.className='keyslot';inp.dataset.pid=pid;inp.placeholder='Key '+(n+1);inp.autocomplete='off';
box.insertBefore(inp,box.lastElementChild);}
function collectKeys(pid){const p=apiCfg.providers[pid];const out=[];
document.querySelectorAll('.keyslot[data-pid="'+pid+'"]').forEach((inp,i)=>{
if(inp.value.trim())out.push(inp.value.trim());
else if(p.keys&&p.keys[i])out.push(p.keys[i].masked);});
return out;}
async function checkUpdate(){const el=document.getElementById('updres');el.textContent='⏳ Checking…';
const j=await(await fetch('/api/update/check')).json();
el.textContent=j.ok?(j.update_available?'🆕 New version '+j.latest+' is available (you have '+j.version+')':'✅ Latest version '+j.version):'❌ '+j.error;
if(j.ok&&j.update_available&&confirm('Update to version '+j.latest+' now?')){
const r=await(await fetch('/api/update/apply',{method:'POST'})).json();el.textContent=r.ok?'✅ '+r.msg:'❌ '+r.error;}}
async function saveSmtp(){const body={host:document.getElementById('smtp-host').value,port:document.getElementById('smtp-port').value,user:document.getElementById('smtp-user').value,password:document.getElementById('smtp-pass').value,from:document.getElementById('smtp-from').value};
const j=await(await fetch('/api/smtp',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)})).json();
document.getElementById('smtpres').textContent=j.ok?'✅ SMTP saved':'❌ Failed';}
async function loadTrainerLog(){try{const j=await(await fetch('/api/trainer/log')).json();const el=document.getElementById('trlog');
if(el)el.textContent=(j.log||[]).slice(-5).map(x=>x.t.slice(0,16)+' '+x.msg).join('\n');}catch(e){}}
async function saveApiSettings(){const providers={};for(const pid in apiCfg.providers){providers[pid]={keys:collectKeys(pid),model:document.getElementById('model-'+pid).value};}
const main=document.querySelector('input[name=mainbrain]:checked').value;
const body={main,providers,github:{repo:document.getElementById('gh-repo').value,token:document.getElementById('gh-token').value},trainer:{enabled:true,time:document.getElementById('tr-time').value}};
const j=await(await fetch('/api/settings',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)})).json();
document.getElementById('apisaved').textContent=j.ok?'✅ Saved':'❌ Failed';loadApiSettings();loadPanels();}
async function testApi(pid){const el=document.getElementById('tres-'+pid);el.textContent='⏳ Testing…';
await saveApiSettingsSilent();const j=await(await fetch('/api/settings/test',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({provider:pid})})).json();
el.textContent=j.ok?('✅ Working'+(j.model?' · '+j.model:'')):'❌ '+j.error;if(j.ok)loadApiSettings();}
async function mainBrainChanged(pid){apiCfg.main=pid;await saveApiSettingsSilent();const el=document.getElementById('apisaved');if(el)el.textContent='✅ Main Brain saved';if(window.sbPoll)sbPoll();}
async function saveApiSettingsSilent(){const providers={};for(const pid in apiCfg.providers){providers[pid]={keys:collectKeys(pid),model:document.getElementById('model-'+pid).value};}
await fetch('/api/settings',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({main:document.querySelector('input[name=mainbrain]:checked').value,providers})});}
async function trainerNow(){const j=await(await fetch('/api/trainer/run',{method:'POST'})).json();add('🧑‍🏫 Trainer: '+j.summary,'jarvis');loadTrainerLog();}
async function trainerApprove(){await fetch('/api/trainer/approve',{method:'POST'});add('✅ Trainer big change approved','jarvis');loadTrainerLog();}


// ===== Smart Features settings =====
let smartCfg=null;
const SMART_TOGGLES=[['memory','4-layer memory'],['screen_vision','Screen vision plan'],
['briefing','Morning briefing'],['watchdog','Proactive watchdog'],['long_task','Long-task queue'],
['skill_learn','Learn new skills (approve first)'],['tray','System tray'],['hotkey','Global hotkey'],
['autostart','Auto-start with Windows'],['aponzon','Aponzon watch (read-only, default OFF)'],
['phone','Phone control (PIN)'],['camera','Camera presence (opt-in)'],['meeting','Meeting notes'],
['focus','Focus mode'],['file_search','Semantic file search'],['clipboard','Clipboard helper'],
['pc_doctor','PC doctor'],['backup_guard','Backup guard (daily)'],
['fb_reply','Facebook reply drafts (approve to send, default OFF)'],['fb_ad_guard','Facebook ad guard / boosting (read-only, default OFF)']];
function smartOut(x){const el=document.getElementById('smartout');if(el)el.textContent=typeof x==='string'?x:JSON.stringify(x,null,1).slice(0,3000);}
async function smartPost(u,b){const r=await fetch(u,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b||{})});return r.json();}
async function loadSmart(){try{smartCfg=await(await fetch('/api/features/config')).json();
const el=document.getElementById('smartbox');if(!el)return;
let h='<div class="phead2">✨ SMART FEATURES — ON / OFF</div><div class="apicard" style="--c:#22d3ee">';
for(const [k,lab] of SMART_TOGGLES)h+='<label style="display:block;margin:4px 0"><input type="checkbox" class="smarttgl" data-k="'+k+'" '+(smartCfg.toggles[k]?'checked':'')+' style="width:auto"> '+lab+'</label>';
h+='<button class="tbtn" onclick="saveSmart()">💾 Save smart settings</button> <span id="smartsaved"></span></div>';
h+='<div class="apicard" style="--c:#a78bfa"><b>🧠 Memory (4 layers)</b><div id="mem4list" style="font-size:11px;color:#9fb6cc">Loading…</div>'
+'<input id="mem4inp" placeholder="New long-term memory…"><button class="tbtn" onclick="mem4Add()">＋ Save memory</button> '
+'<button class="tbtn" onclick="mem4Backup()">⬆️ GitHub memory backup</button></div>';
h+='<div class="apicard" style="--c:#fbbf24"><b>🛒 Aponzon + 📘 Facebook Agent — OFF by default, no auto-check</b>'
+'<input id="ap-url" placeholder="Aponzon URL" value="'+esc(smartCfg.aponzon_url||'')+'">'
+'<input id="ap-token" type="password" placeholder="Aponzon read-only token '+(smartCfg.aponzon_token_masked||'')+'" autocomplete="off">'
+'<input id="meta-token" type="password" placeholder="Meta token '+(smartCfg.meta_token_masked||'')+'" autocomplete="off">'
+'<input id="fb-page" placeholder="Facebook Page ID" value="'+esc(smartCfg.fb_page_id||'')+'">'
+'<input id="fb-ad" placeholder="Ad account ID" value="'+esc(smartCfg.fb_ad_account||'')+'">'
+'<button class="tbtn" onclick="saveSmart()">💾 Save connections</button> '
+'<button class="tbtn" onclick="smartCheck(\'/api/features/aponzon\')">Aponzon status</button> '
+'<button class="tbtn" onclick="smartCheck(\'/api/features/fb/ad-guard\')">Ad guard status</button>'
+'<input id="fb-cust" placeholder="Customer name"><input id="fb-msg" placeholder="Customer message…">'
+'<button class="tbtn" onclick="fbDraft()">✍️ Make reply draft</button><div id="fbdrafts" style="font-size:11px"></div></div>';
h+='<div class="apicard" style="--c:#4ade80"><b>📱 Phone control</b>'
+'<input id="phone-pin" type="password" inputmode="numeric" placeholder="Phone PIN (4+ digits) '+(smartCfg.phone_pin_set?'— already set':'')+'">'
+'<button class="tbtn" onclick="saveSmart()">💾 Save PIN</button>'
+'<div style="font-size:11px;color:#9fb6cc">Same WiFi: open the Mobile remote QR above, enter this PIN.</div></div>';
h+='<div class="apicard" style="--c:#38bdf8"><b>🧰 Tools</b>'
+'<input id="job-inp" placeholder="Long task for the queue…"><button class="tbtn" onclick="jobAdd()">➕ Queue long task</button> '
+'<button class="tbtn" onclick="smartCheck(\'/api/features/jobs\')">Jobs</button><br>'
+'<input id="skill-name" placeholder="New skill name"><input id="skill-desc" placeholder="What should it do?">'
+'<button class="tbtn" onclick="skillDraft()">🎓 Draft skill</button> '
+'<button class="tbtn" onclick="smartCheck(\'/api/features/skill-drafts\')">Skill drafts</button><br>'
+'<input id="screen-task" placeholder="Screen task, e.g. open Notepad and type hello">'
+'<button class="tbtn" onclick="screenPlan()">👁️ Screen plan</button><br>'
+'<input id="focus-min" type="number" value="25" style="width:80px"> min '
+'<button class="tbtn" onclick="focusGo()">🎯 Start focus</button> <button class="tbtn" onclick="smartPost(\'/api/features/focus\',{stop:true}).then(smartOut)">Stop focus</button><br>'
+'<button class="tbtn" onclick="smartCheck(\'/api/features/doctor\')">🩺 PC doctor</button> '
+'<button class="tbtn" onclick="smartCheck(\'/api/features/briefing\')">🌅 Briefing</button> '
+'<button class="tbtn" onclick="smartCheck(\'/api/features/tray\')">Tray/hotkey status</button><br>'
+'<input id="file-q" placeholder="Find file by meaning, e.g. electricity bill">'
+'<button class="tbtn" onclick="fileIndex()">🗂️ Build file index</button> <button class="tbtn" onclick="fileSearch()">🔎 Search files</button><br>'
+'<button class="tbtn" onclick="clipHelp(\'translate\')">🌐 Clipboard translate</button> '
+'<button class="tbtn" onclick="clipHelp(\'summary\')">📝 Clipboard summary</button> '
+'<button class="tbtn" onclick="clipHelp(\'fix\')">✏️ Clipboard fix</button><br>'
+'<input id="meet-title" placeholder="Meeting title"><textarea id="meet-text" placeholder="Paste meeting transcript…" style="width:100%;min-height:60px;background:#0a1626;color:#e6e6e6;border:1px solid #24405e;border-radius:8px"></textarea>'
+'<button class="tbtn" onclick="meetingGo()">🎙️ Meeting summary</button> '
+'<button class="tbtn" onclick="cameraGo()">📷 Camera presence check</button></div>';
h+='<div class="apicard" style="--c:#fb7185"><b>🛡️ Backup guard</b>'
+'<input id="bk-repo" placeholder="PRIVATE GitHub backup repo URL" value="'+esc(smartCfg.backup_repo||'')+'">'
+'<input id="bk-paths" placeholder="Files/folders, comma separated" value="'+esc((smartCfg.backup_paths||[]).join(', '))+'">'
+'<button class="tbtn" onclick="saveSmart()">💾 Save backup settings</button> '
+'<button class="tbtn" onclick="smartPost(\'/api/features/backup\',{}).then(smartOut)">⬆️ Backup now</button> '
+'<button class="tbtn" onclick="smartCheck(\'/api/features/backups\')">List backups</button></div>';
h+='<pre id="smartout" style="white-space:pre-wrap;font-size:11px;color:#9fd8ff;background:rgba(6,12,22,.7);border:1px solid #1c3a5e;border-radius:8px;padding:8px;max-height:220px;overflow:auto"></pre>';
el.innerHTML=h;mem4Load();fbDraftsLoad();}catch(e){}}
async function saveSmart(){const toggles={};document.querySelectorAll('.smarttgl').forEach(c=>toggles[c.dataset.k]=c.checked);
const body={toggles,autostart_apply:true,
 aponzon_url:document.getElementById('ap-url').value,aponzon_token:document.getElementById('ap-token').value,
 meta_token:document.getElementById('meta-token').value,fb_page_id:document.getElementById('fb-page').value,
 fb_ad_account:document.getElementById('fb-ad').value,phone_pin:document.getElementById('phone-pin').value,
 backup_repo:document.getElementById('bk-repo').value,
 backup_paths:document.getElementById('bk-paths').value.split(',').map(x=>x.trim()).filter(Boolean)};
const j=await smartPost('/api/features/config',body);
document.getElementById('smartsaved').textContent=j.ok?'✅ Saved':'❌ '+(j.error||'Failed');smartOut(j);}
async function smartCheck(u){smartOut(await(await fetch(u)).json());}
async function mem4Load(){try{const j=await(await fetch('/api/features/memory')).json();
const el=document.getElementById('mem4list');if(!el)return;
let h='Session turns: '+j.session.length+' · Long-term: '+j.long_term.length+
' · Profile: '+Object.keys(j.profile).length+' · Persona: '+esc(j.persona.name||'SB')+'<br>';
for(const m of j.long_term.slice(0,10))h+='<div>• '+esc(m.text)+' <button class="tbtn" onclick="mem4Del('+m.id+')">Delete</button></div>';
el.innerHTML=h;}catch(e){}}
async function mem4Add(){const v=document.getElementById('mem4inp').value.trim();if(!v)return;
await smartPost('/api/features/memory',{layer:'long_term',text:v});document.getElementById('mem4inp').value='';mem4Load();}
async function mem4Del(id){await smartPost('/api/features/memory/delete',{layer:'long_term',id});mem4Load();}
async function mem4Backup(){smartOut(await smartPost('/api/features/memory/backup',{}));}
async function jobAdd(){smartOut(await smartPost('/api/features/jobs',{task:document.getElementById('job-inp').value}));}
async function skillDraft(){smartOut(await smartPost('/api/features/skill-drafts',
{name:document.getElementById('skill-name').value,description:document.getElementById('skill-desc').value}));}
async function screenPlan(){const t=document.getElementById('screen-task').value;
const j=await smartPost('/api/features/screen/plan',{task:t});smartOut(j);
if(j.ok&&j.steps&&j.steps.length&&confirm('Execute this screen plan?\n'+JSON.stringify(j.steps,null,1)))
 smartOut(await smartPost('/api/features/screen/execute',{task:t,steps:j.steps}));}
async function focusGo(){smartOut(await smartPost('/api/features/focus',
{minutes:parseInt(document.getElementById('focus-min').value||'25')}));}
async function fileIndex(){smartOut('Indexing…');smartOut(await smartPost('/api/features/files/index',{}));}
async function fileSearch(){smartOut(await smartPost('/api/features/files/search',
{query:document.getElementById('file-q').value}));}
async function clipHelp(a){let text='';try{text=await navigator.clipboard.readText();}catch(e){}
const j=await smartPost('/api/features/clipboard',{action:a,text});smartOut(j);
if(j.ok&&j.result&&confirm('Copy result to clipboard?')){try{await navigator.clipboard.writeText(j.result);}catch(e){}}}
async function meetingGo(){smartOut(await smartPost('/api/features/meeting',
{title:document.getElementById('meet-title').value,transcript:document.getElementById('meet-text').value}));}
async function fbDraft(){smartOut(await smartPost('/api/features/fb/drafts',
{customer:document.getElementById('fb-cust').value||'Customer',incoming:document.getElementById('fb-msg').value}));fbDraftsLoad();}
async function fbDraftsLoad(){try{const j=await(await fetch('/api/features/fb/drafts')).json();
const el=document.getElementById('fbdrafts');if(!el)return;
el.innerHTML=j.drafts.slice(0,5).map(d=>'<div style="margin:6px 0">['+d.status+'] '+esc(d.draft)+
(d.status==='pending_approval'?' <button class="tbtn" onclick="fbDecide('+d.id+',true)">✅ Approve</button>'+
' <button class="tbtn" onclick="fbDecide('+d.id+',false)">Reject</button>':'')+'</div>').join('');}catch(e){}}
async function fbDecide(id,ok){smartOut(await smartPost('/api/features/fb/drafts/decide',{id,approve:ok}));fbDraftsLoad();}
async function cameraGo(){try{const st=await navigator.mediaDevices.getUserMedia({video:true});
const v=document.createElement('video');v.srcObject=st;await v.play();
await new Promise(r=>setTimeout(r,600));
const c=document.createElement('canvas');c.width=v.videoWidth;c.height=v.videoHeight;
c.getContext('2d').drawImage(v,0,0);st.getTracks().forEach(t=>t.stop());
smartOut(await smartPost('/api/features/camera',{image:c.toDataURL('image/jpeg',0.7)}));
}catch(e){smartOut('Camera permission denied or no camera: '+e.message);}}
// briefing once a day + watchdog alerts (Bengali voice, English screen)
function speakBn(t){try{const u=new SpeechSynthesisUtterance(t);u.lang='bn-BD';speechSynthesis.speak(u);}catch(e){}}
(async function(){try{const today=new Date().toDateString();
if(localStorage.getItem('sb_briefing_day')!==today){
const j=await(await fetch('/api/features/briefing')).json();
if(j.enabled){add('🌅 '+j.text_en,'jarvis');speakBn(j.text_bn);
localStorage.setItem('sb_briefing_day',today);}}}catch(e){}})();
setInterval(async function(){try{const j=await(await fetch('/api/features/alerts')).json();
if(j.alerts&&j.alerts.length){for(const a of j.alerts.slice().reverse()){
add('🔔 '+a.text_en,'jarvis');if(!j.focus_muted)speakBn(a.text_bn);}
await smartPost('/api/features/alerts/seen',{});}}catch(e){}},60000);

// ---------- init ----------
loadPanels();setInterval(loadPanels,30000);
async function checkDue(){if(sleepMode)return;try{const j=await(await fetch('/api/due')).json();
for(const r of (j.reminders||[])){if(!voiceOnly)add('⏰ Reminder: '+r,'jarvis');log('⏰ reminder: '+r.slice(0,40));inp.value=r;send();}}catch(e){}}
setInterval(checkDue,20000);setTimeout(checkDue,8000);
let autopilot=false;
function toggleAutopilot(){autopilot=!autopilot;
add(autopilot?'🚀 Autopilot on — I will finish pending tasks one by one.':'🚀 Autopilot off.','jarvis');
log('🚀 autopilot: '+autopilot);refreshSettingToggles();}
async function autopilotTick(){if(!autopilot||sleepMode)return;
if(vizMode==='speak'||vizMode==='think'||whisperLive)return;
try{const j=await(await fetch('/api/tasks')).json();
const p=j.pending||[];if(!p.length)return;
add('🚀 Working on: '+String(p[0].text).slice(0,60),'jarvis');
inp.value='Do this task: '+p[0].text;send();}catch(e){}}
setInterval(autopilotTick,12000);
setTimeout(drawWires,300);setTimeout(drawWires,1500);
</script></body></html>"""
PAGE = PAGE.replace("__GREETING__", repr(GREETING))




@app.get("/api/agents")
def agents_api():
    with _act_lock:
        status = {k: dict(v) for k, v in _act["status"].items()}
        events = list(_act["events"])
    return jsonify({"version": SB_VERSION, "agents": AGENT_META, "status": status,
                    "events": events, "api": api_status(),
                    "totals": {"done": sum(s["done"] for s in status.values()),
                               "failed": sum(s["failed"] for s in status.values()),
                               "working": sum(1 for s in status.values() if s["state"] == "working")}})

@app.post("/api/agents/task")
def agents_task():
    return chat()

@app.get("/api/settings")
def settings_get(): return jsonify(api_settings.public(api_settings.load()))
@app.post("/api/settings")
def settings_post():
    data=request.get_json(force=True,silent=True) or {}
    cfg=api_settings.apply_update(api_settings.load(),data); brain.reload()
    return jsonify({"ok":True,**api_settings.public(cfg)})
@app.post("/api/settings/test")
def settings_test():
    data=request.get_json(force=True,silent=True) or {}; pid=data.get("provider","groq")
    try:
        out=brain.chat_raw("Reply with one word: OK","test",provider=pid)
        if not str(out).strip(): raise RuntimeError("Empty reply from provider")
        return jsonify({"ok":True,"reply":"Working","model":getattr(brain,"last_model","")})
    except Exception as e: return jsonify({"ok":False,"error":str(e)[:250]})
@app.post("/api/trainer/run")
def trainer_run(): return jsonify(trainer.train_now(brain,mem))
@app.post("/api/trainer/approve")
def trainer_approve(): return jsonify({"ok":True,"approved":trainer.approve_pending()})
@app.get("/api/trainer/log")
def trainer_log(): return jsonify({"log":trainer.recent_log()})
@app.post("/api/trainer/github")
def trainer_github():
    data=request.get_json(force=True,silent=True) or {}
    return jsonify({"result":trainer.github_sync(data.get("direction","pull"))})


# ---------- Smart Features API ----------
def _body(): return request.get_json(force=True, silent=True) or {}
@app.get("/api/features/config")
def feat_cfg(): return jsonify(features.cfg_public())
@app.post("/api/features/config")
def feat_cfg_post():
    try: return jsonify({"ok": True, **features.cfg_update(_body())})
    except Exception as e: return jsonify({"ok": False, "error": str(e)[:200]})
@app.get("/api/features/memory")
def feat_mem(): return jsonify(features.memory4(mem))
@app.post("/api/features/memory")
def feat_mem_post():
    d = _body()
    try: return jsonify({"ok": True, "memory": features.memory_save(
        mem, d.get("layer","long_term"), d.get("text",""), d.get("key",""),
        d.get("value",""), d.get("id"))})
    except Exception as e: return jsonify({"ok": False, "error": str(e)[:200]})
@app.post("/api/features/memory/delete")
def feat_mem_del():
    d = _body()
    return jsonify({"ok": True, "memory": features.memory_delete(
        mem, d.get("layer","long_term"), d.get("id"), d.get("key",""))})
@app.post("/api/features/memory/backup")
def feat_mem_backup(): return jsonify(features.memory_github_backup(mem))
@app.get("/api/features/briefing")
def feat_briefing(): return jsonify(features.briefing(mem))
@app.get("/api/features/watchdog")
def feat_watchdog(): return jsonify(features.watchdog_check(mem))
@app.get("/api/features/alerts")
def feat_alerts(): return jsonify({"alerts": features.list_alerts(mem, unseen_only=True),
                                   "focus_muted": features.focus_active()})
@app.post("/api/features/alerts/seen")
def feat_alerts_seen(): return jsonify(features.mark_alerts_seen(mem))
@app.get("/api/features/jobs")
def feat_jobs(): return jsonify({"jobs": features.job_list(mem)})
@app.post("/api/features/jobs")
def feat_job_add():
    d = _body()
    if not (d.get("task") or "").strip():
        return jsonify({"ok": False, "error": "Empty task"})
    return jsonify({"ok": True, **features.job_enqueue(mem, d["task"].strip(), d.get("agent",""))})
@app.get("/api/features/skill-drafts")
def feat_drafts(): return jsonify({"drafts": features.skill_drafts(mem)})
@app.post("/api/features/skill-drafts")
def feat_draft_add():
    d = _body()
    return jsonify({"ok": True, **features.skill_draft_create(
        mem, brain, d.get("name",""), d.get("description",""))})
@app.post("/api/features/skill-drafts/decide")
def feat_draft_decide():
    d = _body()
    return jsonify(features.skill_draft_decide(mem, d.get("id"), bool(d.get("approve"))))
@app.post("/api/features/screen/plan")
def feat_screen_plan(): return jsonify(features.screen_plan(brain, _body().get("task","")))
@app.post("/api/features/screen/execute")
def feat_screen_exec():
    d = _body()
    return jsonify(features.screen_execute(d.get("task",""), d.get("steps") or [],
                                           d.get("confirm_code","")))
@app.get("/api/features/tray")
def feat_tray(): return jsonify(features.tray_status())
@app.get("/api/features/aponzon")
def feat_aponzon(): return jsonify(features.aponzon_summary())
@app.get("/api/features/fb/drafts")
def feat_fb_drafts(): return jsonify({"drafts": features.fb_drafts(mem)})
@app.post("/api/features/fb/drafts")
def feat_fb_draft_add():
    d = _body()
    return jsonify({"ok": True, **features.fb_draft_create(
        mem, brain, d.get("customer","Customer"), d.get("incoming",""))})
@app.post("/api/features/fb/drafts/decide")
def feat_fb_decide():
    d = _body()
    return jsonify(features.fb_draft_decide(mem, d.get("id"), bool(d.get("approve"))))
@app.get("/api/features/fb/ad-guard")
def feat_fb_ad(): return jsonify(features.fb_ad_guard(mem))
@app.post("/api/features/meeting")
def feat_meeting():
    if request.files.get("audio"):
        f = request.files["audio"]
        tr = features.transcribe_audio(f.read(), f.filename or "audio.webm")
        if not tr.get("ok"): return jsonify(tr)
        return jsonify(features.meeting_save(
            mem, brain, request.form.get("title","Meeting"), tr["text"]))
    d = _body()
    return jsonify(features.meeting_save(mem, brain, d.get("title","Meeting"),
                                         d.get("transcript","")))
@app.get("/api/features/meetings")
def feat_meetings(): return jsonify({"meetings": features.meeting_list(mem)})
@app.post("/api/features/focus")
def feat_focus():
    d = _body()
    if d.get("stop"): return jsonify(features.focus_stop())
    return jsonify(features.focus_start(mem, d.get("minutes", 25)))
@app.post("/api/features/files/index")
def feat_files_index():
    d = _body()
    return jsonify(features.file_index_build(mem, d.get("folders") or None))
@app.post("/api/features/files/search")
def feat_files_search(): return jsonify(features.file_search(mem, _body().get("query","")))
@app.post("/api/features/clipboard")
def feat_clip():
    d = _body()
    if d.get("action") == "copy":
        return jsonify(features.clipboard_set(d.get("text","")))
    return jsonify(features.clipboard_help(brain, d.get("action","summary"),
                                           d.get("text","")))
@app.get("/api/features/doctor")
def feat_doctor(): return jsonify(features.pc_doctor())
@app.post("/api/features/camera")
def feat_camera():
    res = features.camera_presence(_body().get("image",""))
    if res.get("present"):
        features.add_alert(mem, "camera", "Camera: someone is in front of the PC",
                           "ক্যামেরায় দেখা যাচ্ছে কেউ কম্পিউটারের সামনে বসেছে।",
                           cooldown_min=30)
    return jsonify(res)
@app.post("/api/features/backup")
def feat_backup(): return jsonify(features.backup_now(mem))
@app.get("/api/features/backups")
def feat_backups(): return jsonify(features.backup_list(mem))
@app.post("/api/features/backup/restore")
def feat_restore(): return jsonify(features.backup_restore(mem, _body().get("name","")))
@app.post("/api/remote/login")
def remote_login():
    d = _body()
    if not features.cfg_public()["phone_pin_set"]:
        return jsonify({"ok": False, "error": "Phone PIN is not set yet — set it in SB Settings first"})
    if not features.pin_ok(d.get("pin","")):
        return jsonify({"ok": False, "error": "Wrong PIN"})
    r = make_response(jsonify({"ok": True}))
    r.set_cookie("sb_remote", "1", httponly=True, samesite="Lax", max_age=86400)
    return r
@app.get("/api/remote/status")
def remote_status():
    return jsonify({"agents": len(AGENT_META), "api": api_status(),
                    "jobs": features.job_list(mem, 5),
                    "alerts": features.list_alerts(mem, unseen_only=True, limit=5),
                    "aponzon": features.aponzon_summary()})


LOGIN_PAGE = """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>SB Agents — Login</title><link rel="icon" href="/favicon.ico">
<style>*{box-sizing:border-box}body{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;background:radial-gradient(ellipse at 50% 20%,#12263f,#060b13 65%);font-family:'Segoe UI',sans-serif;color:#e6e6e6;padding:16px}
.card{width:100%;max-width:400px;background:linear-gradient(160deg,rgba(30,50,80,.85),rgba(10,18,32,.92));border:1px solid #4db8ff;border-radius:20px;padding:30px 26px;box-shadow:0 0 35px rgba(77,184,255,.35),inset 0 1px 0 rgba(255,255,255,.15);backdrop-filter:blur(8px)}
h1{text-align:center;letter-spacing:8px;color:#4db8ff;text-shadow:0 0 18px #4db8ff;margin:0 0 4px;font-size:34px}
.sub{text-align:center;color:#9fb6cc;font-size:13px;margin-bottom:20px}
input{width:100%;padding:12px 14px;margin:6px 0;border-radius:12px;border:1px solid #24405e;background:rgba(6,12,22,.8);color:#fff;font-size:15px;outline:none}
input:focus{border-color:#4db8ff;box-shadow:0 0 12px rgba(77,184,255,.5)}
button{width:100%;padding:13px;margin-top:12px;border:0;border-radius:12px;background:linear-gradient(90deg,#0ea5e9,#2563eb,#7c3aed);color:#fff;font-size:16px;font-weight:700;cursor:pointer;box-shadow:0 4px 20px rgba(37,99,235,.5)}
button:hover{filter:brightness(1.15)} .link{color:#7fd0ff;cursor:pointer;font-size:13px;text-align:center;display:block;margin-top:14px}
#msg{text-align:center;font-size:13px;min-height:18px;margin-top:10px;color:#fbbf24}</style></head><body>
<div class="card"><h1>SB</h1><div class="sub" id="sub">Log in</div>
<input id="email" type="email" placeholder="Email">
<input id="pw" type="password" placeholder="Password">
<input id="code" placeholder="Code from your email" style="display:none">
<input id="newpw" type="password" placeholder="New password" style="display:none">
<button id="btn" onclick="go()">Login</button>
<span class="link" id="alt" onclick="toggle()"></span>
<span class="link" onclick="forgot()">Forgot password?</span>
<div id="msg"></div></div>
<script>
let mode='login',has=false;
fetch('/api/auth/state').then(r=>r.json()).then(j=>{has=j.has_account;mode=has?'login':'create';render()});
function render(){document.getElementById('sub').textContent=mode==='create'?'Create your account (first time)':mode==='reset'?'Enter the code and a new password':'Log in to SB Agents';
document.getElementById('btn').textContent=mode==='create'?'Create account':mode==='reset'?'Set new password':'Login';
document.getElementById('code').style.display=mode==='reset'?'block':'none';
document.getElementById('newpw').style.display=mode==='reset'?'block':'none';
document.getElementById('pw').style.display=mode==='reset'?'none':'block';
document.getElementById('alt').textContent=has?(mode==='login'?'':'← Back to login'):'';}
function toggle(){mode='login';render()}
async function post(u,b){const r=await fetch(u,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)});return r.json()}
async function go(){const e=email.value,p=pw.value;let j;
if(mode==='create')j=await post('/api/auth/create',{email:e,password:p});
else if(mode==='reset')j=await post('/api/auth/reset',{email:e,code:code.value,password:newpw.value});
else j=await post('/api/auth/login',{email:e,password:p});
msg.textContent=j.msg||'';if(j.ok&&(mode!=='reset'))location.href='/';if(j.ok&&mode==='reset'){mode='login';render()}}
async function forgot(){if(!email.value){msg.textContent='Enter your email first';return}
const j=await post('/api/auth/forgot',{email:email.value});msg.textContent=j.msg||'';if(j.ok){mode='reset';render()}}
</script></body></html>"""

@app.before_request
def _login_gate():
    if request.path.startswith("/api/auth/") or request.path in ("/login", "/favicon.ico", "/api/version"): return None
    if request.path in ("/remote", "/api/remote/login"): return None
    if request.path.startswith("/api/remote/") and request.cookies.get("sb_remote") == "1": return None
    if request.cookies.get("sb_remote") == "1" and request.path in ("/api/chat", "/api/features/jobs"): return None
    if auth.valid(request.cookies.get("sb_session","")): return None
    if request.path.startswith("/api/"): return jsonify({"ok":False,"error":"Login required"}),401
    return redirect("/login")
@app.get("/favicon.ico")
def favicon():
    for fn in ("sb.ico", "sb.png"):
        p = os.path.join(BASE_DIR, fn)
        if os.path.isfile(p):
            return send_file(p, mimetype="image/x-icon" if fn.endswith(".ico") else "image/png")
    return "", 404
@app.get("/api/theme")
def theme_get():
    p = os.path.join(os.path.expanduser("~"), ".sb", "theme.json")
    try:
        with open(p, encoding="utf-8") as f: return jsonify(json.load(f))
    except Exception:
        return jsonify({"active": "1", "names": {}})
@app.post("/api/theme")
def theme_save():
    d = request.get_json(force=True, silent=True) or {}
    names = {str(k): str(v)[:48] for k, v in (d.get("names") or {}).items() if str(k) in ("1","2","3","4","5")}
    out = {"active": str(d.get("active") or "1"), "names": names}
    p = os.path.join(os.path.expanduser("~"), ".sb", "theme.json")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f: json.dump(out, f, ensure_ascii=False)
    return jsonify({"ok": True})
@app.get("/assets/<name>")
def scene_asset(name):
    if name not in ("scene.jpg","scene2.jpg","scene3.jpg","scene4.jpg","scene5.jpg","three.min.js"):
        return "", 404
    for base in (BASE_DIR, getattr(__import__("sys"), "_MEIPASS", BASE_DIR)):
        p = os.path.join(base, "assets", name)
        if os.path.isfile(p):
            r = send_file(p, mimetype="text/javascript" if name.endswith(".js") else "image/jpeg")
            r.headers["Cache-Control"] = "public, max-age=86400"
            return r
    return "", 404
@app.get("/login")
def login_page(): return LOGIN_PAGE
@app.get("/api/auth/state")
def auth_state(): return jsonify({"has_account":auth.has_account()})
@app.post("/api/auth/create")
def auth_create():
    d=request.get_json(force=True,silent=True) or {}
    ok,msg=auth.create(d.get("email",""),d.get("password",""))
    if not ok: return jsonify({"ok":False,"msg":msg})
    tok,_=auth.login(d["email"],d["password"])
    r=make_response(jsonify({"ok":True,"msg":msg})); r.set_cookie("sb_session",tok,httponly=True,samesite="Lax"); return r
@app.post("/api/auth/login")
def auth_login():
    d=request.get_json(force=True,silent=True) or {}
    tok,msg=auth.login(d.get("email",""),d.get("password",""))
    if not tok: return jsonify({"ok":False,"msg":msg})
    r=make_response(jsonify({"ok":True,"msg":msg})); r.set_cookie("sb_session",tok,httponly=True,samesite="Lax"); return r
@app.post("/api/auth/logout")
def auth_logout():
    auth.logout(request.cookies.get("sb_session","")); return jsonify({"ok":True})
@app.post("/api/auth/forgot")
def auth_forgot():
    d=request.get_json(force=True,silent=True) or {}
    ok,msg=auth.forgot(d.get("email","")); return jsonify({"ok":ok,"msg":msg})
@app.post("/api/auth/reset")
def auth_reset():
    d=request.get_json(force=True,silent=True) or {}
    ok,msg=auth.reset(d.get("email",""),d.get("code",""),d.get("password","")); return jsonify({"ok":ok,"msg":msg})
@app.get("/api/smtp")
def smtp_get(): return jsonify(auth.smtp_public())
@app.post("/api/smtp")
def smtp_post():
    d=request.get_json(force=True,silent=True) or {}; return jsonify({"ok":True,**auth.smtp_save(d)})
@app.get("/api/update/check")
def update_check(): return jsonify(updater.check(api_settings.load()))
@app.post("/api/update/apply")
def update_apply(): return jsonify(updater.apply(api_settings.load()))

@app.get("/api/version")
def api_version():
    return jsonify({"version": SB_VERSION, "port": SB_PORT})


@app.get("/")
def index():
    resp = make_response(PAGE)
    resp.headers["Cache-Control"] = "no-store, no-cache, must-revalidate"
    resp.headers["Pragma"] = "no-cache"
    return resp


@app.get("/api/panels")
def panels():
    facts = mem.all_facts()
    return jsonify({
        "core": {**CORE_INFO, "name": SOUL.get("name", "SB"), "version": SB_VERSION},
        "memory": {
            "facts": facts,
            "facts_count": len(facts),
            "notes_count": mem.notes_count(),
            "turns_count": mem.turns_count(),
            "today_log": mem.today_log_text(),
        },
        "notes": mem.recent_notes(20),
        "skills": [{"name": k, "desc": v[1]} for k, v in SKILLS.items()],
        "soul": SOUL,
    })


@app.post("/api/note")
def add_note():
    data = request.get_json(force=True, silent=True) or {}
    text = (data.get("text") or "").strip()
    if not text:
        return jsonify({"error": "Empty note"}), 400
    mem.add_note(text)
    return jsonify({"ok": True, "notes": mem.recent_notes(20)})


@app.get("/api/tasks")
def tasks_api():
    try:
        pend = [{"id": i, "text": t} for i, t in mem.pending_tasks()]
    except Exception:  # noqa: BLE001
        pend = []
    return jsonify({"pending": pend})


@app.get("/api/memory_export")
def memory_export():
    import io
    import json as _json
    data = {
        "facts": mem.all_facts(),
        "notes": mem.recent_notes(100),
        "tasks": [{"id": i, "text": t} for i, t in mem.pending_tasks()],
    }
    buf = io.BytesIO(_json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8"))
    return send_file(buf, mimetype="application/json",
                     download_name="sb-memory.json", as_attachment=True)


@app.get("/api/due")
def due():
    return jsonify({"reminders": mem.due_reminders()})


SAFE_TESTS = {
    "screenshot": [], "volume": ["up"], "brightness": [],
    "time": [], "weather": ["Dhaka"], "web_search": ["Bangladesh"],
    "briefing": [], "clipboard": ["get"], "file": ["list", "."],
    "news": [],
}


@app.post("/api/skill_test")
def skill_test():
    data = request.get_json(force=True, silent=True) or {}
    tool = (data.get("tool") or "").strip()
    if tool not in SAFE_TESTS or tool not in SKILLS:
        return jsonify({"error": "This skill cannot be tested here"}), 400
    fn, _ = SKILLS[tool]
    try:
        result = fn(mem, *SAFE_TESTS[tool])
    except Exception as e:  # noqa: BLE001
        result = f"Error: {e}"
    out = {"result": str(result)[:600]}
    if tool == "screenshot":
        import glob
        folder = os.path.join(os.path.expanduser("~"), "Pictures", "sb_shots")
        shots = sorted(glob.glob(os.path.join(folder, "*.png")))
        if shots:
            import urllib.parse
            out["image"] = "/api/shot?f=" + urllib.parse.quote(
                os.path.basename(shots[-1]))
    return jsonify(out)


@app.get("/api/shot")
def shot():
    f = (request.args.get("f") or "").strip()
    if not f or "/" in f or "\\" in f or not (f.endswith(".png") or f.endswith(".jpg")):
        return jsonify({"error": "bad file"}), 400
    folder = os.path.join(os.path.expanduser("~"), "Pictures", "sb_shots")
    path = os.path.join(folder, f)
    if not os.path.isfile(path):
        return jsonify({"error": "Not found"}), 404
    return send_file(path, mimetype="image/jpeg" if path.endswith(".jpg") else "image/png")


def _lan_ip():
    import socket
    try:
        so = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        so.connect(("8.8.8.8", 80))
        ip = so.getsockname()[0]
        so.close()
        return ip
    except Exception:  # noqa: BLE001
        return "127.0.0.1"


@app.post("/api/tts")
def tts():
    import io
    import json as _json
    import urllib.request as _url
    data = request.get_json(force=True, silent=True) or {}
    text = (data.get("text") or "").strip()[:600]
    engine = (data.get("engine") or "gtts").strip()
    if not text:
        return jsonify({"error": "empty"}), 400
    try:
        if engine == "eleven":
            key = os.getenv("ELEVENLABS_API_KEY", "").strip()
            if not key:
                return jsonify({"error": "ELEVENLABS_API_KEY is not set"}), 500
            voice = os.getenv("ELEVEN_VOICE_ID",
                              "21m00Tcm4TlvDq8ikWAM").strip()
            body = _json.dumps(
                {"text": text,
                 "model_id": "eleven_multilingual_v2"}).encode()
            req = _url.Request(
                f"https://api.elevenlabs.io/v1/text-to-speech/{voice}",
                data=body,
                headers={"xi-api-key": key,
                         "Content-Type": "application/json",
                         "Accept": "audio/mpeg"})
            with _url.urlopen(req, timeout=60) as resp:
                audio = resp.read()
            return send_file(io.BytesIO(audio), mimetype="audio/mpeg",
                             download_name="tts.mp3")
        from gtts import gTTS
        buf = io.BytesIO()
        gTTS(text=text, lang="en").write_to_fp(buf)
        buf.seek(0)
        return send_file(buf, mimetype="audio/mpeg",
                         download_name="tts.mp3")
    except Exception as e:  # noqa: BLE001
        return jsonify({"error": str(e)[:200]}), 500


@app.get("/api/remote_info")
def remote_info():
    url = f"http://{_lan_ip()}:{SB_PORT}/remote"
    qr = ""
    try:
        import base64
        import io
        import qrcode
        buf = io.BytesIO()
        qrcode.make(url).save(buf, format="PNG")
        qr = ("data:image/png;base64," +
              base64.b64encode(buf.getvalue()).decode())
    except Exception:  # noqa: BLE001
        pass
    return jsonify({"url": url, "qr": qr})


@app.get("/remote")
def remote():
    return """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>SB Remote</title><style>
body{background:#060b13;color:#e6e6e6;font-family:sans-serif;margin:0;padding:14px;
display:flex;flex-direction:column;height:100vh;box-sizing:border-box}
h2{color:#4db8ff;letter-spacing:3px;font-size:18px}
#rchat{flex:1;overflow-y:auto;display:flex;flex-direction:column;gap:8px;margin:10px 0}
.m{max-width:85%;padding:10px 14px;border-radius:14px;font-size:15px;line-height:1.5;white-space:pre-wrap}
.u{align-self:flex-end;background:#1e4a7a}.s{align-self:flex-start;background:#16202c;border:1px solid #24405e}
#rbar{display:flex;gap:8px}
#rmic{width:56px;height:56px;border-radius:50%;font-size:24px;background:#123;color:#fff;border:2px solid #4db8ff}
#rmic.on{background:#4db8ff}
#rinp{flex:1;border-radius:24px;border:1px solid #24405e;background:#16202c;color:#fff;padding:12px;font-size:16px}
#rsend{width:56px;height:56px;border-radius:50%;font-size:20px;background:#4db8ff;border:none}
#pinbox{display:flex;gap:8px;margin:8px 0}
#pin{flex:1;border-radius:12px;border:1px solid #24405e;background:#16202c;color:#fff;padding:12px;font-size:18px}
button.act{border-radius:12px;border:1px solid #24405e;background:#123;color:#fff;padding:10px 14px}
</style></head><body>
<h2>📱 SB REMOTE</h2>
<div id="pinbox"><input id="pin" type="password" inputmode="numeric" placeholder="Phone PIN">
<button class="act" onclick="pinLogin()">Unlock</button></div>
<div style="display:flex;gap:8px"><button class="act" onclick="rstatus()">Status</button>
<button class="act" onclick="rjob()">Queue long task</button></div>
<div id="rchat"></div>
<div id="rbar"><button id="rmic">🎤</button>
<input id="rinp" placeholder="Type or speak…" autocomplete="off">
<button id="rsend">➤</button></div>
<script>
const rc=document.getElementById('rchat'),ri=document.getElementById('rinp');
function radd(t,c){const d=document.createElement('div');d.className='m '+c;d.textContent=t;rc.appendChild(d);rc.scrollTop=rc.scrollHeight;}
async function pinLogin(){const r=await fetch('/api/remote/login',{method:'POST',
headers:{'Content-Type':'application/json'},body:JSON.stringify({pin:document.getElementById('pin').value})});
const j=await r.json();radd(j.ok?'Unlocked. You can give SB work from here.':(j.error||'Wrong PIN'),'s');
if(j.ok)document.getElementById('pinbox').style.display='none';}
async function rstatus(){const r=await fetch('/api/remote/status');const j=await r.json();
radd(r.ok?JSON.stringify(j,null,1):'Unlock with PIN first','s');}
async function rjob(){const t=ri.value.trim();if(!t){radd('Type the long task first','s');return;}
const r=await fetch('/api/features/jobs',{method:'POST',headers:{'Content-Type':'application/json'},
body:JSON.stringify({task:t})});const j=await r.json();
radd(j.ok?'Queued as long task #'+j.id:'Unlock with PIN / log in first','s');ri.value='';}
async function rsend(t){t=(t||ri.value).trim();if(!t)return;ri.value='';radd(t,'u');
try{const r=await fetch('/api/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text:t})});
const j=await r.json();radd(j.reply||j.error||'Unlock with PIN / log in first','s');}catch(e){radd('Error','s');}}
document.getElementById('rsend').onclick=()=>rsend();
ri.addEventListener('keydown',e=>{if(e.key==='Enter')rsend();});
document.getElementById('rmic').onclick=function(){const SR=window.SpeechRecognition||window.webkitSpeechRecognition;
if(!SR){alert('no mic');return;}const r=new SR();r.lang='bn-BD';
r.onresult=e=>rsend(e.results[0][0].transcript);
r.onend=()=>this.classList.remove('on');
this.classList.add('on');try{r.start();}catch(e){}};
radd('📱 SB Remote — enter your Phone PIN to unlock.','s');
</script></body></html>"""


@app.get("/api/ping")
def ping():
    """Groq সংযোগ পরীক্ষা — হালকা একটা কল।"""
    try:
        r = brain._chat_once("এক শব্দে জবাব দাও", "ping")
        return jsonify({"ok": True, "reply": str(r)[:60]})
    except Exception as e:  # noqa: BLE001
        return jsonify({"ok": False, "error": str(e)[:300]})


@app.post("/api/stt")
def stt():
    """Groq Whisper — বাংলা ভয়েস → টেক্সট (ব্রাউজার STT-এর চেয়ে নির্ভুল)।"""
    f = request.files.get("audio")
    if not f:
        return jsonify({"error": "no audio"}), 400
    lang = (request.form.get("lang") or "").strip()
    key = os.getenv("GROQ_API_KEY", "").strip()
    if not key:
        return jsonify({"error": "GROQ_API_KEY is not set — add it in Settings"}), 500
    try:
        import requests
        r = requests.post(
            "https://api.groq.com/openai/v1/audio/transcriptions",
            headers={"Authorization": f"Bearer {key}"},
            files={"file": ("audio.webm", f.read(), "audio/webm")},
            data={"model": "whisper-large-v3-turbo",
                  "response_format": "json",
                  **({"language": lang} if lang in ("bn", "hi", "en") else {})},
            timeout=40)
        j = r.json()
        if r.status_code != 200:
            return jsonify({"error": str(j)[:200]}), 500
        return jsonify({"text": (j.get("text") or "").strip()})
    except Exception as e:  # noqa: BLE001
        return jsonify({"error": str(e)[:200]}), 500


@app.post("/api/chat")
def chat():
    data = request.get_json(force=True, silent=True) or {}
    text = (data.get("text") or "").strip()
    if not text:
        return jsonify({"error": "Empty message"}), 400
    saved = features.remember_parse(mem, text)
    if saved:
        return jsonify({"reply": saved, "calls": [], "sleep": False,
                        "image": None, "agent": None, "agent_name": "Main SB"})
    chosen = (data.get("agent") or "").strip()
    agent_id = chosen if chosen in AGENT_BY_ID else sb_agents.route(text)
    if agent_id not in AGENT_BY_ID:
        agent_id = None
    agent_name = AGENT_BY_ID[agent_id]["name"] if agent_id else "Main SB"
    # Guardrail: dangerous action needs an explicit confirm code first.
    if sb_guardrail.needs_confirm(text) and "confirm" not in text.lower():
        msg = sb_guardrail.request_confirm(text[:80])
        if agent_id:
            act_event(agent_id, "blocked", f"{agent_name} is waiting for your confirmation.")
        return jsonify({"reply": msg, "calls": [], "sleep": False, "image": None,
                        "agent": agent_id, "agent_name": agent_name})
    if agent_id:
        act_start(agent_id, text)
        features.habit_inc(mem, agent_id)
    st = api_status()
    if not st["has_key"]:
        reply = (f"I am your {agent_name}. My API key is not set yet, so I cannot do this task. "
                 "Open Settings, choose a provider like Google Gemini or Groq, paste your key, "
                 "then give me the task again.")
        if agent_id:
            act_finish(agent_id, False, f"{agent_name} could not start: API key not set.")
        return jsonify({"reply": reply, "calls": [], "sleep": False, "image": None,
                        "agent": agent_id, "agent_name": agent_name, "api_missing": True})
    ask_text = text
    if agent_id:
        ask_text = (f"[You are SB's {agent_name}. Do this task as that specialist.]\n" + text)
    try:
        reply = brain.ask(ask_text, mem, SKILLS)
    except Exception as e:  # noqa: BLE001
        err = str(e)[:300] or "Unknown error"
        if agent_id:
            act_finish(agent_id, False, f"{agent_name} failed: {err[:90]}")
        return jsonify({"error": err, "agent": agent_id, "agent_name": agent_name}), 500
    calls = getattr(brain, "last_calls", [])
    slept = any(c.get("tool") == "sleep" for c in calls)
    img = None
    for c in calls:
        r = str(c.get("result") or "")
        if "IMAGE:" in r:
            fn = r.split("IMAGE:")[1].split()[0].strip()
            if fn and "/" not in fn and "\\" not in fn:
                import urllib.parse as _up
                img = "/api/shot?f=" + _up.quote(fn)
            break
    if agent_id:
        act_finish(agent_id, True, f"{agent_name} finished: {text[:80]}")
    return jsonify({"reply": reply, "calls": calls, "sleep": slept, "image": img,
                    "agent": agent_id, "agent_name": agent_name})


def _notify_start():
    try:
        if os.getenv("NOTIFY_ON_START", "").strip() != "1":
            return
        from skills import skill_gmail
        u = os.getenv("GMAIL_USER", "").strip()
        to = os.getenv("NOTIFY_EMAIL", "").strip() or u
        if not u or not to:
            return
        skill_gmail(mem, "send", to, "SB chalu hoyeche",
                    "Tomar computer chalu hoyeche - SB paharay ache.")
    except Exception:  # noqa: BLE001
        pass


def _ensure_shortcuts():
    """First run of the Windows EXE: create Desktop + Start Menu shortcuts."""
    try:
        import sys
        if sys.platform != "win32" or not getattr(sys, "frozen", False):
            return
        marker = os.path.join(os.path.expanduser("~"), ".sb", "shortcut_done")
        if os.path.exists(marker):
            return
        exe = sys.executable
        ps = ("$ws=New-Object -ComObject WScript.Shell;"
              "foreach($dir in @([Environment]::GetFolderPath('Desktop'),"
              "(Join-Path $env:APPDATA 'Microsoft\\Windows\\Start Menu\\Programs'))){"
              "$lnk=$ws.CreateShortcut((Join-Path $dir 'SB.lnk'));"
              f"$lnk.TargetPath='{exe}';$lnk.WorkingDirectory='{os.path.dirname(exe)}';"
              f"$lnk.IconLocation='{exe}';$lnk.Description='SB Agents - AI assistant';$lnk.Save()}}")
        import subprocess
        subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps],
                       timeout=30, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        os.makedirs(os.path.dirname(marker), exist_ok=True)
        open(marker, "w").write(exe)
    except Exception:  # noqa: BLE001
        pass

def _kill_old_sb():
    """Single instance: a new SB replaces any older SB.exe still running
    (e.g. hidden in the tray). Without this the old process keeps serving
    its old UI on port 5000 and the new window shows the old version."""
    try:
        import sys
        if sys.platform != "win32" or not getattr(sys, "frozen", False):
            return
        import psutil
        me = psutil.Process()
        keep = {me.pid} | {a.pid for a in me.parents()}
        for proc in psutil.process_iter(["name"]):
            try:
                if (proc.info.get("name") or "").lower() == "sb.exe" and proc.pid not in keep:
                    proc.kill()
            except Exception:
                pass
    except Exception:  # noqa: BLE001
        pass


def _free_port(preferred=5000):
    import socket
    for port in (preferred, 0):
        s = socket.socket()
        try:
            s.bind(("0.0.0.0", port))
            chosen = s.getsockname()[1]
            s.close()
            return chosen
        except OSError:
            s.close()
    return preferred


def _serve():
    """Start backend on a free port and wait until OUR version answers,
    so the window can never load an old SB process's UI."""
    global SB_PORT
    from werkzeug.serving import make_server
    SB_PORT = _free_port(5000)
    server = make_server("0.0.0.0", SB_PORT, app, threaded=True)
    import threading, time, urllib.request, json as _j
    threading.Thread(target=server.serve_forever, daemon=True).start()
    for _ in range(50):
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{SB_PORT}/api/version", timeout=1) as r:
                if _j.loads(r.read()).get("version") == SB_VERSION:
                    break
        except Exception:
            time.sleep(0.1)
    return SB_PORT


if __name__ == "__main__":
    _kill_old_sb()
    _ensure_shortcuts()
    _notify_start()
    import sys, threading
    port = _serve()
    # Phone control needs LAN access; login + phone PIN still protect it.
    if "--browser" in sys.argv:
        features.start_hotkeys()
        print(f"SB Agents v{SB_VERSION} -> http://127.0.0.1:{port}")
        threading.Event().wait()
    else:
        try:
            import webview
            window = webview.create_window(
                f"SB Agents v{SB_VERSION}",
                f"http://127.0.0.1:{port}/?v={SB_VERSION}",
                width=1440, height=900)
            def _show():
                try:
                    window.show()
                except Exception:
                    pass
            features.start_tray(on_show=_show, on_quit=lambda: window.destroy())
            features.start_hotkeys(on_voice=_show, on_clipboard=_show)
            def _closing():
                # Close button hides to tray when tray is on; Quit from tray exits.
                if features.cfg_load()["toggles"].get("tray") and features.tray_status()["running"]:
                    window.hide()
                    return False
                return True
            try:
                window.events.closing += _closing
            except Exception:
                pass
            webview.start()
        except ImportError:
            print(f"SB Agents v{SB_VERSION} -> http://127.0.0.1:{port}")
            threading.Event().wait()
