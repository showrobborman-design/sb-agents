# অ্যাপস এজেন্ট — আলাদা specialist agent (নিজের tools, নিজের confirmation নিয়ম)
NAME = "অ্যাপস এজেন্ট"
KEYS = ['অ্যাপ', 'app', 'খোলো', 'chrome', 'notepad', 'spotify']
TOOLS = ['open_app', 'open_url', 'click', 'typetext', 'key', 'volume', 'brightness']
CONFIRM_ACTIONS = ['বন্ধ', 'shutdown']  # এই কাজে guardrail confirm code লাগবে
PROMPT = "তুমি SB-র অ্যাপস এজেন্ট। শুধু নিজের tools ব্যবহার করো: open_app, open_url, click, typetext, key, volume, brightness। বাংলায় ছোট উত্তর দাও।"

PROFESSION=NAME
