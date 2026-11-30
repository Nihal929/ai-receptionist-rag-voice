# STEP-BY-STEP — Project chalana, GitHub par daalna, Live karna
_Sab kaam tumhare PC par hoga. Atako to us step ka screenshot Bat ko bhejo._

⚠️ **30 Nov 2026 ko sudhara:** Is file ka purana version (repo mein live) Step 4 mein
**Streamlit Cloud** batata tha — wo sirf purane `app.py` prototype ko deploy karta hai,
naye Flask template (`server.py` + `templates/index.html`) ko NAHI. Sahi live rasta
**Render** hai (neeche Step 4). Purani file se deploy mat karna.

## STEP 1 — Gemini API Key (free, 5 minute)
1. Browser mein kholo: **aistudio.google.com** → apne Google account se login
2. Left side **"Get API key"** → **"Create API key"** → key copy kar lo
3. Key ko Notepad mein save karke rakho — aage lagegi. **Key kisi ko bhejna mat** (Bat ko bhi nahi).

**STEP 1B — Demo ke liye ALAG key (2 minute, Render se pehle zaroori):**
Tumhari roz-wali key ka khaata sirf 20 jawab/din hai. Wahi key live demo mein lagi to
tumhari testing aur demo dekhne walon ke sawal **ek hi khaata** khayenge. Isliye:
1. aistudio.google.com → **Get API key** → **Create API key in new project** → project ka naam: `AI Receptionist Demo`
2. Nayi key ko apne paas safe rakho — **chat mein mat bhejna.** Ye sirf Render mein lagegi.
3. Hisaab: **20 jawab tumhare** (local key) **+ 20 jawab demo walon ke** (demo key). Khaata roz ka
   hota hai — aaj ke bache hue jawab kal nahi judte; roz dopahar ~1:30 baje phir se 20 ho jata hai.

## STEP 2 — Project PC par chalana (30–45 minute)
1. Zip ko extract karo → folder ko **VS Code** mein kholo
2. VS Code terminal (Ctrl + `) mein ek-ek karke:
```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```
3. Folder mein `.env.example` file ko copy karke naam **`.env`** kar do, aur usme `apni_key_yahan_daalo` ki jagah Step 1 wali asli key daal do
4. Naya clean template chalao (Flask — Muse-jaisi UI):
```
pip install flask
python server.py
```
Terminal mein **"RAG ready — 6 chunks loaded"** aur **"AI Receptionist chal raha hai -> http://127.0.0.1:5000"** aana chahiye. Browser mein **http://127.0.0.1:5000** kholo. (Purana Streamlit prototype abhi bhi `streamlit run app.py` se chalta hai — par naya template hi main version hai.)
5. Browser mein app khulega. Ab **teen test** karo — naye template mein RAG index server start hote hi khud ban jata hai, sidebar button dabane ki zaroorat nahi:
   - **Test 1 (RAG):** Chat mein puchho: *"Clinic kab khulta hai?"* aur *"Daant wale doctor ki fees kitni hai?"* — jawab clinic files se aana chahiye.
   - **Test 2 (apni file):** (Streamlit wale `app.py` mein) Sidebar se apni koi PDF/TXT file jodo → phir se Knowledge Base button dabao → us file se sawal puchho.
   - **Test 3 (Voice):** Neeche 🎤 wale hisse mein mic dabakar bolo — pehli baar browser permission mangega, **Allow** karna. AI tumhari baat likh kar dikhayega, jawab dega, aur **bolkar sunayega** bhi.

## STEP 3 — GitHub par daalna (20 minute — RestoManager wala hi tareeka)
1. **GitHub Desktop** kholo → File → Add local repository → ye project folder chuno → "create a repository" aaye to create karo. Repo ka naam: `ai-receptionist-rag-voice`
2. Neeche commit message: `AI Receptionist - RAG + Voice Assistant` → **Commit to main**
3. **Publish repository** → Public rakho → Publish
4. Dhyaan: `.env` file GitHub par NAHI jani chahiye — `.gitignore` mein pehle se band hai, phir bhi file list mein `.env` dikhe to ruk jana, Bat ko puchhna.

## STEP 4 — Live Demo (Render, free, 15–20 minute) ✅ SAHI RASTA
⚠️ **Streamlit Cloud par deploy MAT karna** — wo sirf purane `app.py` prototype ko chalata hai.
Flask template (`server.py` + `templates/index.html`) ka live link **Render** se banega.
(PythonAnywhere bhi nahi — wahan RestoManager chal raha hai; is project ke liye Render hi tay hai.
Procfile mein `gunicorn --timeout 180` pehle se hai — wahi Render par chalega.)

1. **render.com** → **Get Started** → **GitHub se sign up/login**
2. **New → Web Service** → repo **`ai-receptionist-rag-voice`** chuno (GitHub access puche to is repo ko allow karna)
3. Settings mein ye pakka karna:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn --timeout 180 --bind 0.0.0.0:$PORT server:app`
   - **Instance Type: Free**
4. **Environment Variables** mein jodo: naam `GEMINI_API_KEY`, value = **Step 1B wali nayi DEMO key** (apni local wali key yahan MAT daalna)
5. **Create Web Service** → deploy chalega (5–10 minute lag sakte hain)

**Deploy ke baad:**
- Free plan par site so jati hai — pehli baar khulne mein ~1 minute lag sakta hai, ye normal hai.
- Live link khul jaye to **sirf EK test sawal** puchhna ("Clinic kab khulta hai?") — taaki pakka ho jaye
  ki live site jawab de raha hai. Usse zyada test mat karna — demo ke 20 mein se 19 bachane hain.
- Live link milte hi README.md mein "Live Demo" wali jagah link daal do (Step 5).

## STEP 5 — Apply ke liye taiyaari (15 minute)
1. README.md mein "Live Demo" wali jagah apna live link daal do (GitHub par file edit karke)
2. GitHub profile par is repo ko **Pin** kar do (RestoManager ke saath-saath dikhega)
3. QuantumLoopAI apply karte time:
   - GitHub profile link: https://github.com/Nihal929
   - Project/live demo link: Step 4 wala link
   - Cover note mein ek line: "I have built and deployed an AI receptionist with RAG (document embeddings + vector search) and a voice pipeline (speech-to-text → LLM → text-to-speech) using the Gemini API — live demo and code linked above."

## Ab kya baki hai (30 Nov 2026, shaam)
- [x] Step 1 + 2 — local run + tests (RAG 6 chunks, voice — ho gaya)
- [x] Step 3 — GitHub publish (Public, .env surakshit, README Flask wali — ho gaya)
- [ ] Step 4 — Render deploy (Step 1B demo key + upar wale settings)
- [ ] Step 5 — README mein Live Demo link + LinkedIn (draft taiyaar hai) + QuantumLoopAI apply



