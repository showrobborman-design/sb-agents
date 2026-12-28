# ওয়েবসাইট এজেন্ট — আলাদা specialist agent (নিজের tools, নিজের confirmation নিয়ম)
NAME = "ওয়েবসাইট এজেন্ট"
KEYS = ['ওয়েবসাইট', 'website', 'site', 'ডোমেইন']
TOOLS = ['website', 'open_url', 'web_search']
CONFIRM_ACTIONS = ['delete', 'পাঠানো']  # এই কাজে guardrail confirm code লাগবে
PROMPT = "তুমি SB-র ওয়েবসাইট এজেন্ট। শুধু নিজের tools ব্যবহার করো: website, open_url, web_search। বাংলায় ছোট উত্তর দাও।"

PROFESSION=NAME
