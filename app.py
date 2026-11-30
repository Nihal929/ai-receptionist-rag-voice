"""
AI Receptionist — Voice + RAG Assistant
Built by Nihal NK

What this project demonstrates (end-to-end AI engineering):
  1. LLM integration      — Gemini API chat with conversation memory
  2. RAG                  — document chunking -> embeddings -> vector
                            similarity search -> grounded answers
  3. Voice agent pipeline — speech-to-text (Gemini) -> LLM -> text-to-speech (gTTS)

Run locally:  streamlit run app.py
"""

import io
import os

import numpy as np
import streamlit as st
from dotenv import load_dotenv
import google.generativeai as genai
from pypdf import PdfReader
from gtts import gTTS

# ---------------- Page setup ----------------
st.set_page_config(page_title="AI Receptionist — Voice + RAG Assistant", page_icon="🏥", layout="wide")

# Light "Sorin-style" theme (NK's chosen Dribbble design): pale grey panels,
# white cards, mint accent #5EE7AF. Every colour is fixed in CSS, so the page
# looks the same in light and dark browser themes.
st.markdown(
    """
    <style>
    .stApp { background-color: #E8EBEB; color: #212321; }
    .block-container {
        background-color: #EAECEC; border-radius: 28px; max-width: 1020px;
        padding: 1.6rem 2rem 2.2rem 2rem; margin-top: 1rem;
        box-shadow: 0 10px 40px rgba(33,35,33,0.08);
    }
    .stApp p, .stApp span, .stApp label, .stApp h1, .stApp h2, .stApp h3 { color: #212321; }
    section[data-testid="stSidebar"] { background-color: #EAECEC; }
    section[data-testid="stSidebar"] * { color: #212321 !important; }
    div.stButton > button {
        background: #5EE7AF; color: #212321; border: none; border-radius: 999px;
        font-weight: 700; box-shadow: 0 3px 10px rgba(94,231,175,0.45);
    }
    [data-testid="stChatMessage"] {
        background-color: #ffffff; border-radius: 20px;
        box-shadow: 0 2px 10px rgba(33,35,33,0.05);
    }
    [data-testid="stBottom"], [data-testid="stBottom"] > div { background-color: transparent; }
    [data-testid="stChatInput"] {
        background-color: #ffffff; border: 1.5px solid #B0E5D2; border-radius: 22px;
        box-shadow: 0 6px 20px rgba(94,231,175,0.25);
    }
    [data-testid="stChatInput"] textarea { color: #212321; background-color: transparent; }
    [data-testid="stFileUploader"] section { background-color: #ffffff; border-radius: 16px; }
    [data-testid="stAudioInput"] { background-color: #ffffff; border-radius: 16px; }
    [data-testid="stAlert"] { background-color: #ffffff; border-radius: 14px; }
    footer { visibility: hidden; }
    </style>
    """,
    unsafe_allow_html=True,
)

# Top header bar (white) — mint logo circle + name + pill
st.markdown(
    """
    <div style="background:#ffffff; border-radius:20px; padding:12px 20px;
                display:flex; align-items:center; justify-content:space-between;
                box-shadow:0 2px 12px rgba(33,35,33,0.05);">
      <div style="display:flex; align-items:center; gap:12px;">
        <div style="width:44px; height:44px; border-radius:50%; background:#5EE7AF;
                    display:flex; align-items:center; justify-content:center; font-size:22px;">🏥</div>
        <div>
          <div style="font-size:19px; font-weight:800; color:#212321; line-height:1.1;">AI Receptionist</div>
          <div style="font-size:12.5px; color:#A6A6A6;">City Care Clinic • Voice + RAG Assistant</div>
        </div>
      </div>
      <div style="background:#EAECEC; color:#212321; border-radius:999px; padding:7px 14px; font-size:13px; font-weight:600;">⚡ Powered by Gemini</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Welcome state — glowing mint orb + greeting + suggestion chips
st.markdown(
    """
    <div style="text-align:center; padding:34px 10px 6px 10px;">
      <div style="width:92px; height:92px; margin:0 auto; border-radius:50%;
                  background: radial-gradient(circle at 35% 35%, #B0E5D2, #5EE7AF 60%, #34A270);
                  display:flex; align-items:center; justify-content:center; font-size:40px;
                  box-shadow: 0 0 0 16px rgba(176,229,210,0.35), 0 0 70px 28px rgba(94,231,175,0.35);">🏥</div>
      <div style="font-size:33px; font-weight:800; color:#212321; margin-top:22px; line-height:1.25;">
        Hey, I'm <span style="color:#34A270;">Receptionist</span>.<br/>How can I help you today?
      </div>
      <div style="font-size:15px; color:#6E726E; margin-top:10px;">
        City Care Clinic ka AI front-desk — timings, fees, doctors ya appointment, kuch bhi puchho… ya neeche mic se bolo 🎤
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

_chip = ("display:inline-block; background:#ffffff; color:#212321; border-radius:999px; "
         "padding:8px 15px; margin:4px; font-size:13.5px; font-weight:600; "
         "box-shadow:0 2px 8px rgba(33,35,33,0.06);")
st.markdown(
    f"""
    <div style="text-align:center; margin:10px 0 4px 0;">
      <span style="{_chip}">🏥 Clinic kab khulta hai?</span>
      <span style="{_chip}">💰 Doctor ki fees kitni hai?</span>
      <span style="{_chip}">🧪 Lab test ki price kya hai?</span>
      <span style="{_chip}">📅 Sunday ko clinic khulta hai?</span>
    </div>
    """,
    unsafe_allow_html=True,
)

load_dotenv()
CHAT_MODEL = "gemini-3.8-flash"
EMBED_MODEL = "models/gemini-embedding-001"

BASE_SYSTEM_PROMPT = (
    "You are the AI receptionist of a clinic, and also a helpful general assistant. "
    "Be polite, clear and brief. Reply in the user's language (Hindi, Hinglish or English). "
    "RULES: (1) If the question is ABOUT THE CLINIC (timings, doctors, fees, services, "
    "appointments), answer ONLY from the document context provided; if that clinic "
    "information is not in the context, honestly say you do not have it — never invent "
    "clinic facts. (2) If the question is NOT about the clinic (general knowledge, "
    "places, distances, everyday topics), answer normally from your own knowledge."
)


def find_api_key(sidebar_key: str) -> str:
    """API key order: Streamlit secrets -> .env file -> sidebar input."""
    try:
        secret = st.secrets["GEMINI_API_KEY"]
        if secret:
            return secret
    except Exception:
        pass
    env_key = os.getenv("GEMINI_API_KEY")
    if env_key:
        return env_key
    return sidebar_key


def extract_text(uploaded_file) -> str:
    """Read text out of an uploaded PDF or TXT file."""
    if uploaded_file.type == "application/pdf":
        reader = PdfReader(uploaded_file)
        return "\n".join((page.extract_text() or "") for page in reader.pages)
    return uploaded_file.read().decode("utf-8", errors="ignore")


# ---------------- RAG helpers ----------------
def chunk_text(text: str, size: int = 800, overlap: int = 150):
    """Split long text into overlapping chunks for embedding."""
    text = " ".join(text.split())
    chunks, start = [], 0
    while start < len(text):
        end = start + size
        chunks.append(text[start:end])
        if end >= len(text):
            break
        start = end - overlap
    return [c for c in chunks if c.strip()]


def embed_texts(texts, task_type: str):
    """Get embedding vectors from Gemini for a list of texts."""
    result = genai.embed_content(model=EMBED_MODEL, content=texts, task_type=task_type)
    return result["embedding"]


def build_index(sources: dict) -> bool:
    """Chunk + embed all knowledge-base sources into a searchable index."""
    all_chunks = []
    for name, text in sources.items():
        for piece in chunk_text(text):
            all_chunks.append(piece)
    if not all_chunks:
        return False
    vectors = embed_texts(all_chunks, task_type="retrieval_document")
    st.session_state["rag_chunks"] = all_chunks
    st.session_state["rag_vectors"] = np.array(vectors, dtype=float)
    return True


def retrieve_context(question: str, k: int = 3) -> str:
    """Find the most relevant chunks for a question (cosine similarity)."""
    chunks = st.session_state.get("rag_chunks")
    vectors = st.session_state.get("rag_vectors")
    if not chunks or vectors is None:
        return ""
    q_vec = np.array(embed_texts(question, task_type="retrieval_query"), dtype=float)
    q_norm = q_vec / (np.linalg.norm(q_vec) + 1e-9)
    m_norm = vectors / (np.linalg.norm(vectors, axis=1, keepdims=True) + 1e-9)
    sims = m_norm @ q_norm
    top_idx = np.argsort(sims)[::-1][:k]
    if sims[top_idx[0]] < 0.25:  # question is not really about the documents
        return ""
    return "\n\n".join(chunks[i] for i in top_idx)


# ---------------- Sidebar: setup + knowledge base ----------------
with st.sidebar:
    st.header("⚙️ Setup")
    sidebar_key = st.text_input(
        "Gemini API Key",
        type="password",
        help="Free key: aistudio.google.com → Get API key",
    )
    api_key = find_api_key(sidebar_key)
    if api_key:
        genai.configure(api_key=api_key)

    st.divider()
    st.subheader("📚 Knowledge Base (RAG)")
    st.caption("Demo clinic ki jaankari pehle se loaded hai. Apni file bhi jod sakte ho.")

    if "kb_sources" not in st.session_state:
        st.session_state["kb_sources"] = {}
        base_dir = os.path.dirname(__file__)
        for fname, label in [("clinic_info.txt", "City Care Clinic (Roman)"),
                             ("clinic_info_hindi.txt", "City Care Clinic (Hindi)")]:
            fpath = os.path.join(base_dir, fname)
            if os.path.exists(fpath):
                with open(fpath, encoding="utf-8") as f:
                    st.session_state["kb_sources"][label] = f.read()

    uploaded = st.file_uploader("PDF ya TXT file jodo", type=["pdf", "txt"])
    if uploaded is not None:
        st.session_state["kb_sources"][uploaded.name] = extract_text(uploaded)
        st.success(f"{uploaded.name} jud gayi.")

    st.write("Sources:", ", ".join(st.session_state["kb_sources"].keys()) or "koi nahi")

    if st.button("🔎 Knowledge Base taiyaar karo"):
        if not api_key:
            st.error("Pehle API key daalo.")
        elif build_index(st.session_state["kb_sources"]):
            st.success(f"Taiyaar! {len(st.session_state['rag_chunks'])} chunks search ke liye ready hain.")
        else:
            st.error("Koi text nahi mila.")

    # Auto-build the index once per session (the button above rebuilds manually)
    if api_key and st.session_state["kb_sources"] and not st.session_state.get("rag_chunks"):
        try:
            with st.spinner("Knowledge Base apne aap taiyaar ho raha hai..."):
                build_index(st.session_state["kb_sources"])
        except Exception:
            pass

    if st.session_state.get("rag_chunks"):
        st.info(f"RAG active — {len(st.session_state['rag_chunks'])} chunks loaded")

    st.divider()
    if st.button("🧹 Chat saaf karo"):
        st.session_state.messages = []
        st.rerun()


# ---------------- Answer pipeline (shared by text + voice) ----------------
def _make_chat(question: str):
    """Build a Gemini chat with system prompt + RAG context + history."""
    system_prompt = BASE_SYSTEM_PROMPT
    try:
        context = retrieve_context(question)
    except Exception:
        context = ""
    if context:
        system_prompt += "\n\nDocument context:\n" + context

    history = []
    for msg in st.session_state.messages[:-1]:  # last msg = current question
        role = "user" if msg["role"] == "user" else "model"
        history.append({"role": role, "parts": [msg["content"]]})

    model = genai.GenerativeModel(CHAT_MODEL, system_instruction=system_prompt)
    return model.start_chat(history=history)


def answer_question(question: str) -> str:
    try:
        chat = _make_chat(question)
        return chat.send_message(question).text
    except Exception as e:
        return f"⚠️ Kuch gadbad ho gayi: {e}"


def stream_answer(question: str):
    """Yield the answer piece by piece so it appears instantly (streaming)."""
    try:
        chat = _make_chat(question)
        for chunk in chat.send_message(question, stream=True):
            if chunk.text:
                yield chunk.text
    except Exception as e:
        yield f"⚠️ Kuch gadbad ho gayi: {e}"


def speak(text: str):
    """Text-to-speech: jawab ko awaaz mein badlo (Hindi/English auto)."""
    lang = "hi" if any("\u0900" <= ch <= "\u097F" for ch in text) else "en"
    tts = gTTS(text=text[:600], lang=lang)
    buf = io.BytesIO()
    tts.write_to_fp(buf)
    buf.seek(0)
    st.audio(buf, format="audio/mp3", autoplay=True)


# ---------------- Chat ----------------
st.subheader("💬 Chat")
if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

prompt = st.chat_input("Sawal likho — jaise: Clinic kab khulta hai? Doctor ki fees kitni hai?")

if prompt:
    if not api_key:
        st.error("Pehle left sidebar mein apni Gemini API key daalo (free milti hai).")
        st.stop()
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    with st.chat_message("assistant"):
        answer = st.write_stream(stream_answer(prompt))
    st.session_state.messages.append({"role": "assistant", "content": answer})

# ---------------- Voice agent ----------------
st.divider()
st.subheader("🎤 Voice se sawal puchho")
st.caption("Mic dabakar bolo — AI sunega, jawab dega, aur bolkar sunayega bhi. (Pehli baar browser mic ki permission mangega — Allow karna.)")

audio = st.audio_input("Bolkar sawal puchho")

if audio is not None and api_key:
    audio_bytes = audio.getvalue()
    audio_id = hash(audio_bytes)
    if st.session_state.get("last_audio_id") != audio_id:
        st.session_state["last_audio_id"] = audio_id
        try:
            model = genai.GenerativeModel(CHAT_MODEL)
            result = model.generate_content([
                {"mime_type": "audio/wav", "data": audio_bytes},
                "Transcribe this audio exactly as spoken. Return ONLY the transcription.",
            ])
            heard = result.text.strip()
        except Exception as e:
            heard = ""
            st.error(f"Awaaz samajh nahi aayi: {e}")
        if heard:
            st.write(f"🗣️ Tumne kaha: **{heard}**")
            st.session_state.messages.append({"role": "user", "content": heard})
            answer = answer_question(heard)
            st.session_state.messages.append({"role": "assistant", "content": answer})
            with st.chat_message("assistant"):
                st.markdown(answer)
            speak(answer)
elif audio is not None and not api_key:
    st.error("Voice ke liye bhi pehle sidebar mein API key daalo.")

# ---------------- Footer ----------------
st.divider()
_tile = ("display:inline-block; background:#ffffff; color:#212321; border-radius:12px; "
         "padding:8px 16px; margin:3px; font-size:13px; font-weight:700; "
         "box-shadow:0 2px 8px rgba(33,35,33,0.06);")
st.markdown(
    f"""
    <div style="text-align:center;">
      <div style="font-size:12px; font-weight:700; letter-spacing:2px; color:#A6A6A6;">BUILT WITH</div>
      <div style="margin-top:8px;">
        <span style="{_tile}">🐍 Python</span>
        <span style="{_tile}">🎈 Streamlit</span>
        <span style="{_tile}">✨ Google Gemini</span>
        <span style="{_tile}">📚 RAG Search</span>
        <span style="{_tile}">🎤 Voice Agent</span>
      </div>
      <div style="margin-top:12px; font-size:13px; color:#A6A6A6;">Built by <b style="color:#212321;">Nihal NK</b></div>
    </div>
    """,
    unsafe_allow_html=True,
)
