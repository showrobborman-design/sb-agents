# Facebook এজেন্ট — আলাদা specialist agent (নিজের tools, নিজের confirmation নিয়ম)
NAME = "Facebook এজেন্ট"
KEYS = ['facebook', 'ফেসবুক', 'পেজ', 'page']
TOOLS = ['open_url', 'typetext', 'click']
CONFIRM_ACTIONS = ['পাঠানো', 'post', 'delete']  # এই কাজে guardrail confirm code লাগবে
PROMPT = "তুমি SB-র Facebook এজেন্ট। শুধু নিজের tools ব্যবহার করো: open_url, typetext, click। বাংলায় ছোট উত্তর দাও।"

PROFESSION=NAME
