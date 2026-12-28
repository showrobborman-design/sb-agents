# WhatsApp এজেন্ট — আলাদা specialist agent (নিজের tools, নিজের confirmation নিয়ম)
NAME = "WhatsApp এজেন্ট"
KEYS = ['whatsapp', 'হোয়াটসঅ্যাপ']
TOOLS = ['whatsapp']
CONFIRM_ACTIONS = ['পাঠানো', 'send']  # এই কাজে guardrail confirm code লাগবে
PROMPT = "তুমি SB-র WhatsApp এজেন্ট। শুধু নিজের tools ব্যবহার করো: whatsapp। বাংলায় ছোট উত্তর দাও।"

PROFESSION=NAME
