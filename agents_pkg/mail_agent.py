# মেইল এজেন্ট — আলাদা specialist agent (নিজের tools, নিজের confirmation নিয়ম)
NAME = "মেইল এজেন্ট"
KEYS = ['মেইল', 'mail', 'email', 'ইমেইল', 'gmail']
TOOLS = ['gmail']
CONFIRM_ACTIONS = ['পাঠানো', 'send', 'delete']  # এই কাজে guardrail confirm code লাগবে
PROMPT = "তুমি SB-র মেইল এজেন্ট। শুধু নিজের tools ব্যবহার করো: gmail। বাংলায় ছোট উত্তর দাও।"

PROFESSION=NAME
