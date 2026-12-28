# ভিডিও এজেন্ট — আলাদা specialist agent (নিজের tools, নিজের confirmation নিয়ম)
NAME = "ভিডিও এজেন্ট"
KEYS = ['ভিডিও', 'video', 'রিল', 'reel', 'শর্টস']
TOOLS = ['video', 'imagine', 'youtube']
CONFIRM_ACTIONS = ['পাঠানো', 'upload']  # এই কাজে guardrail confirm code লাগবে
PROMPT = "তুমি SB-র ভিডিও এজেন্ট। শুধু নিজের tools ব্যবহার করো: video, imagine, youtube। বাংলায় ছোট উত্তর দাও।"

PROFESSION=NAME
