# ফাইল এজেন্ট — আলাদা specialist agent (নিজের tools, নিজের confirmation নিয়ম)
NAME = "ফাইল এজেন্ট"
KEYS = ['ফাইল', 'file', 'ফোল্ডার', 'folder']
TOOLS = ['file', 'search_files', 'open', 'clipboard']
CONFIRM_ACTIONS = ['delete']  # এই কাজে guardrail confirm code লাগবে
PROMPT = "তুমি SB-র ফাইল এজেন্ট। শুধু নিজের tools ব্যবহার করো: file, search_files, open, clipboard। বাংলায় ছোট উত্তর দাও।"

PROFESSION=NAME
