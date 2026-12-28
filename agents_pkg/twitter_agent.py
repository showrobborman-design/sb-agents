# Twitter/X এজেন্ট — আলাদা specialist agent (নিজের tools, নিজের confirmation নিয়ম)
NAME = "Twitter/X এজেন্ট"
KEYS = ['twitter', 'টুইটার', 'x.com', 'tweet']
TOOLS = ['open_url', 'typetext', 'click']
CONFIRM_ACTIONS = ['পাঠানো', 'post', 'delete']  # এই কাজে guardrail confirm code লাগবে
PROMPT = "তুমি SB-র Twitter/X এজেন্ট। শুধু নিজের tools ব্যবহার করো: open_url, typetext, click। বাংলায় ছোট উত্তর দাও।"

PROFESSION=NAME
