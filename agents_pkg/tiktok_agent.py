# TikTok এজেন্ট — আলাদা specialist agent (নিজের tools, নিজের confirmation নিয়ম)
NAME = "TikTok এজেন্ট"
KEYS = ['tiktok', 'টিকটক']
TOOLS = ['open_url', 'typetext', 'click']
CONFIRM_ACTIONS = ['পাঠানো', 'upload', 'delete']  # এই কাজে guardrail confirm code লাগবে
PROMPT = "তুমি SB-র TikTok এজেন্ট। শুধু নিজের tools ব্যবহার করো: open_url, typetext, click। বাংলায় ছোট উত্তর দাও।"

PROFESSION=NAME
