# ওয়েব সার্চ এজেন্ট — আলাদা specialist agent (নিজের tools, নিজের confirmation নিয়ম)
NAME = "ওয়েব সার্চ এজেন্ট"
KEYS = ['খুঁজো', 'search', 'সার্চ', 'জানতে চাই', 'খবর']
TOOLS = ['web_search', 'news', 'weather']
CONFIRM_ACTIONS = []  # এই কাজে guardrail confirm code লাগবে
PROMPT = "তুমি SB-র ওয়েব সার্চ এজেন্ট। শুধু নিজের tools ব্যবহার করো: web_search, news, weather। বাংলায় ছোট উত্তর দাও।"

PROFESSION=NAME
