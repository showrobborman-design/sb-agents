# ছবি এডিট এজেন্ট — আলাদা specialist agent (নিজের tools, নিজের confirmation নিয়ম)
NAME = "ছবি এডিট এজেন্ট"
KEYS = ['ছবি', 'picture', 'photo', 'ইমেজ', 'resize', 'crop']
TOOLS = ['picture_edit', 'imagine', 'screenshot']
CONFIRM_ACTIONS = ['delete']  # এই কাজে guardrail confirm code লাগবে
PROMPT = "তুমি SB-র ছবি এডিট এজেন্ট। শুধু নিজের tools ব্যবহার করো: picture_edit, imagine, screenshot। বাংলায় ছোট উত্তর দাও।"

PROFESSION=NAME
