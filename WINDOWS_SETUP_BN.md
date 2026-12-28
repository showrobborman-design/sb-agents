# SB Agents v7.4 — Windows-এ চালানোর গাইড

## ধাপ 1: ZIP Extract করো
1. `sb-windows-v7.4.zip` ডাউনলোড করো
2. Right click → **Extract All**
3. ভিতরের `sb-v7` folder খোলো

## ধাপ 2: EXE বানাও (1 বার)
1. PC-তে Python না থাকলে https://www.python.org/downloads/ থেকে install করো, **"Add python.exe to PATH"** tick দাও
2. `sb-v7` folder-এ **`build-exe.bat`** double-click করো
3. 2-5 minute অপেক্ষা করো — package install হয়ে EXE তৈরি হবে
4. Python শুধু EXE বানানোর সময় লাগে, পরে চালাতে লাগে না

## ধাপ 3: চালাও
1. Build শেষ হলে **Desktop-এ SB shortcut** তৈরি হবে — ওটাতে double-click করো
2. **Windows Search-এ SB লিখলেও** পাবে (Start Menu shortcut তৈরি হয়), app list-এও SB নামে থাকবে
3. আসল file থাকে `sb-v7\dist\SB.exe` — নিজের window-তে খুলবে, browser-এ নয়, SB icon সহ
2. প্রথমবার হলে email + নিজের পছন্দের password দিয়ে account তৈরি করো
3. আগে account থাকলে আগের email/password দিয়েই login করো

## পুরনো account / memory / API key থাকবে?
হ্যাঁ — একই PC, একই Windows user হলে থাকবে। Account, memory, API key, SMTP settings
সব থাকে `C:\Users\<তোমার নাম>\.sb` folder-এ, software folder-এর বাইরে।
নতুন ZIP extract করে নতুন EXE বানালেও ওই folder মুছে না, তাই login আর key আবার বসাতে হবে না।
অন্য PC-তে নিলে account/memory/key যাবে না — সেখানে নতুন করে account আর key বসাতে হবে।

## API key বসাও (কাজ করার জন্য দরকার)
1. SB খুলে উপরে **Settings** চাপো
2. **Google Gemini** বা **Groq** নামে click করলে 10টা key slot খুলবে, ＋ দিয়ে 20টা পর্যন্ত
3. নিজের key বসাও, **Main Brain** radio-তে ওই provider বেছে নাও, **Save** চাপো
4. Key chat-এ কাউকে পাঠিও না — শুধু Settings-এ বসাও
5. API key না থাকলে SB সৎভাবে বলবে "API key is not set", কাজ শুরু হবে না

## Agent-দের সাথে কাজ
- বামে 14টা agent-এর তালিকা, মাঝে তাদের site: 6টা glass room, সামনে রাস্তা, নিচে lounge
- কোনো agent-এর গায়ে বা নামে click করলে সে নিজের voice-এ বাংলায় পরিচয় দেবে
- তারপর নিচের box-এ লিখে বা mic চেপে কাজ দিলে ওই agent রাস্তা দিয়ে হেঁটে নিজের room-এ গিয়ে কাজ করবে
- ডানে Activity Graph আর Activity Feed-এ আসল কাজের status live দেখাবে
- Software-এর সব লেখা English, agent-এর মুখের কথা বাংলা

## Direct EXE (folder ছাড়া, শুধু 1টা SB.exe)
সৎ কথা: এই ZIP-এর সাথে তৈরি SB.exe এখনো নেই, কারণ Windows EXE বানাতে Windows machine লাগে।
এর ব্যবস্থা তৈরি আছে: ZIP-এর ভিতরে `.github/workflows/build-windows-exe.yml` আছে।
GitHub-এ SB repo তৈরি করে এই code push করলেই GitHub-এর Windows machine (Actions)
নিজে SB.exe বানিয়ে দেবে — তখন শুধু 1টা **SB.exe** download করে double-click, Python/folder কিছু লাগবে না।
Repo এখনো তৈরি হয়নি। Public করলে source code সবাই দেখতে পাবে, download সবার জন্য খোলা।
Private করলে source গোপন থাকবে, কিন্তু EXE download করতে GitHub login লাগবে। সিদ্ধান্ত তোমার।
ততদিন এই ZIP + `build-exe.bat` দিয়েই EXE বানিয়ে চালাতে হবে (backup পথ হিসেবে ZIP থাকল)।

## Update
- Settings-এ **Check for Update** আছে, default repo বসানো আছে
- সৎ কথা: GitHub-এ SB update repo এখনো তৈরি হয়নি, তাই এখন Check for Update
  "repository not found yet" বলবে। Repo তৈরি হলে সেখান থেকে auto update আসবে।
  ততদিন নতুন ZIP extract করে `build-exe.bat` চালালেই update হবে,
  account/memory/key আগের মতোই থাকবে

## সমস্যা হলে
- **"python চিনতে পারছি না"** → Python install-এর সময় PATH tick দাওনি, আবার install করো
- **Login হচ্ছে না** → আগের email/password দাও; ভুলে গেলে **Forgot password** —
  তবে mail code পেতে Settings-এ SMTP আগে বসানো থাকতে হবে
- অন্য error → screenshot পাঠাও, ঠিক করে দেওয়া হবে

## Direct SB.exe (সবচেয়ে সহজ)
GitHub Release থেকে 1টা ফাইল download করুন: https://github.com/showrobborman-design/sb-agents/releases/download/v7.4.10/SB.exe
Double-click করলেই চলবে — Python লাগবে না, folder লাগবে না।
প্রথমবার account তৈরি করে Settings-এ API key বসান (key কখনো chat-এ পাঠাবেন না)।
Desktop/Start Menu shortcut চাইলে SB.exe-তে right-click → Send to → Desktop (shortcut)।
Windows Search-এ "SB" লিখলেও পাবেন shortcut থাকলে। এটা MSI installer নয়, তাই
Windows-এর uninstall list-এ নাম উঠবে না — ফাইল মুছলেই সরানো যায়।
পুরনো account/memory/API key একই PC-তে থাকবে (`C:\Users\<নাম>\.sb` ফোল্ডারে),
নতুন EXE বসালে মুছবে না। অন্য PC-তে নিজে থেকে যাবে না।
Settings → Check for Update GitHub থেকে নতুন version দেখবে।

## Smart Features (Settings → Smart Features, প্রতিটা ON/OFF)
- 4-layer memory: session + long-term + habit/profile + persona। "মনে রাখো ..." বললে save হয়।
  Settings-এ দেখা/edit/delete করা যায়। GitHub memory backup-এর জন্য আলাদা PRIVATE repo লাগবে
  (public SB repo-তে personal memory কখনো যাবে না)।
- Screen vision: Settings → Tools → Screen plan। Screenshot শুধু তখনই নেয়, সারাক্ষণ নয়।
  Plan দেখে confirm করলে click/type করে; বিপজ্জনক কাজে confirm code লাগে।
- Morning briefing: দিনে প্রথমবার খুললে greeting + সময় + গতকালের কাজ + reminder voice-এ (বাংলা)।
- Watchdog: RAM/CPU আর reminder নজর রাখে; সীমা পার হলে voice alert (বাংলা)। Website/order/boosting default OFF — নিজে থেকে check করে না, briefing/watchdog-এ order/ad খবর আসে না।
- Long task queue: বড় কাজ queue-তে থাকে, SB restart হলেও আবার শুরু হয়, শেষ হলে alert।
- Skill শেখা: নতুন skill-এর draft বানায়; আপনার Approve ছাড়া install/run হয় না।
- Tray + hotkey: window বন্ধ করলে tray-তে থাকে (tray থেকে Quit)। Ctrl+Alt+S voice, Ctrl+Alt+C clipboard।
  Auto-start Settings থেকে ON করা যায়।
- Aponzon (default OFF): Settings-এ নিজে ON করে read-only token বসালেই কেবল নতুন order/stock alert। Token না থাকলে "Not connected" দেখাবে,
  ভুয়া data দেখাবে না। Aponzon site-এ `/api/sb/summary` endpoint + token ready থাকতে হবে।
- Facebook Agent (default OFF): নিজে ON করলে customer reply draft বানায়, Approve ছাড়া send হয় না। Ad guard/boosting-ও default OFF, ON করলে read-only alert,
  নিজে ad বন্ধ/চালু করে না। Meta token/Page ID/Ad account Settings-এ masked থাকে।
- Phone control: Settings-এ Phone PIN বসান, একই WiFi-তে Mobile remote QR scan করে PIN দিয়ে কাজ দিন।
- Camera: opt-in, শুধু "কেউ সামনে বসেছে কিনা" বোঝে — কে সেটা চেনে না, ছবি save/upload হয় না।
- Meeting note: transcript paste বা audio দিলে summary + action list save হয়।
- Focus mode: timer, ওই সময় voice alert mute, শেষে break reminder।
- File search: নাম ছাড়াও অর্থ দিয়ে local file খোঁজে (আগে Build file index)।
- Clipboard helper: translate/summary/fix (Ctrl+Alt+C)।
- PC doctor: RAM/CPU কোন app খাচ্ছে, slow-এর কারণ।
- Backup guard: গুরুত্বপূর্ণ file daily PRIVATE GitHub repo-তে backup, restore option আছে।
  Public repo-তে backup দিতে SB নিজে refuse করবে।
সব screen লেখা English; voice greeting/alert বাংলা। বয়স কোথাও বলা/দেখানো হয় না।
