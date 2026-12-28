# Excel এজেন্ট — আলাদা specialist agent (নিজের tools, নিজের confirmation নিয়ম)
NAME = "Excel এজেন্ট"
KEYS = ['excel', 'এক্সেল', 'sheet', 'শিট', 'হিসাব']
TOOLS = ['excel', 'file']
CONFIRM_ACTIONS = ['delete', 'পাঠানো']  # এই কাজে guardrail confirm code লাগবে
PROMPT = "তুমি SB-র Excel এজেন্ট। শুধু নিজের tools ব্যবহার করো: excel, file। বাংলায় ছোট উত্তর দাও।"

PROFESSION=NAME
