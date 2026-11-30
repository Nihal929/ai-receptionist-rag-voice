# STEP-BY-STEP — Project chalana, GitHub par daalna, Live karna
_Sab kaam tumhare PC par hoga. Atako to us step ka screenshot Bat ko bhejo._

## STEP 1 — Gemini API Key (free, 5 minute)
1. Browser mein kholo: **aistudio.google.com** → apne Google account se login
2. Left side **"Get API key"** → **"Create API key"** → key copy kar lo
3. Key ko Notepad mein save karke rakho — aage lagegi. **Key kisi ko bhejna mat** (Bat ko bhi nahi).

## STEP 2 — Project PC par chalana (30–45 minute)
1. Zip ko extract karo → folder ko **VS Code** mein kholo
2. VS Code terminal (Ctrl + `) mein ek-ek karke:
```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```
3. Folder mein `.env.example` file ko copy karke naam **`.env`** kar do, aur usme `apni_key_yahan_daalo` ki jagah Step 1 wali asli key daal do
4. Chalao:
```
streamlit run app.py
```
5. Browser mein app khulega. Ab **teen test** karo:
   - **Test 1 (RAG):** Left sidebar mein **"🔎 Knowledge Base taiyaar karo"** button dabao → "Taiyaar! ... chunks ready" aana chahiye. Phir chat mein puchho: *"Clinic kab khulta hai?"* aur *"Daant wale doctor ki fees kitni hai?"* — jawab clinic_info.txt se aana chahiye.
   - **Test 2 (apni file):** Sidebar se apni koi PDF/TXT file jodo → phir se Knowledge Base button dabao → us file se sawal puchho.
   - **Test 3 (Voice):** Neeche 🎤 wale hisse mein mic dabakar bolo — pehli baar browser permission mangega, **Allow** karna. AI tumhari baat likh kar dikhayega, jawab dega, aur **bolkar sunayega** bhi.

## STEP 3 — GitHub par daalna (20 minute — RestoManager wala hi tareeka)
1. **GitHub Desktop** kholo → File → Add local repository → ye project folder chuno → "create a repository" aaye to create karo. Repo ka naam: `ai-receptionist-rag-voice`
2. Neeche commit message: `AI Receptionist - RAG + Voice Assistant` → **Commit to main**
3. **Publish repository** → Public rakho → Publish
4. Dhyaan: `.env` file GitHub par NAHI jani chahiye — `.gitignore` mein pehle se band hai, phir bhi file list mein `.env` dikhe to ruk jana, Bat ko puchhna.

## STEP 4 — Live Demo (Streamlit Cloud, free, 20 minute)
1. Browser: **share.streamlit.io** → GitHub account se sign in
2. **"Create app"** → apna `ai-receptionist-rag-voice` repo chuno → main file: `app.py` → Deploy
3. App ki Settings → **Secrets** mein ye line daalo (apni asli key ke saath):
```
GEMINI_API_KEY = "tumhari_key"
```
4. Thodi der mein live link milega — wahi link sabse keemti hai, wahi apply mein lagega.

## STEP 5 — Apply ke liye taiyaari (15 minute)
1. README.md mein "Live Demo" wali jagah apna live link daal do (GitHub par file edit karke)
2. GitHub profile par is repo ko **Pin** kar do (RestoManager ke saath-saath dikhega)
3. QuantumLoopAI apply karte time:
   - GitHub profile link: https://github.com/Nihal929
   - Project/live demo link: Step 4 wala link
   - Cover note mein ek line: "I have built and deployed an AI receptionist with RAG (document embeddings + vector search) and a voice pipeline (speech-to-text → LLM → text-to-speech) using the Gemini API — live demo and code linked above."

## Aaj ka samay-hisaab
- 1:00–2:00 → Step 1 + 2 (setup + local test)
- 2:00–4:00 → Teenon test (RAG, file, voice) + chhoti galtiyan theek
- 4:00–5:00 → Step 3 (GitHub)
- 5:00–6:30 → Step 4 (live deploy) + Step 5
- Shaam tak: **live project + apply taiyaar**
