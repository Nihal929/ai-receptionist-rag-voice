"""
AI Receptionist — Voice + RAG Assistant (custom web template)
Built by Nihal NK

NEW template version: a clean, Muse-style chat page built with plain
HTML + CSS + JavaScript (templates/index.html), served by this small
Flask backend. The AI logic is the same proven pipeline:
  1. LLM integration      — Gemini API chat with conversation memory
  2. RAG                  — document chunking -> embeddings -> vector
                            similarity search -> grounded answers
  3. Voice agent pipeline — speech-to-text (Gemini) -> LLM -> text-to-speech (gTTS)

Run locally:  python server.py   ->  open http://127.0.0.1:5000
(The older Streamlit version still lives in app.py — untouched.)
"""

import base64
import io
import os

import numpy as np
from flask import Flask, jsonify, render_template, request
from dotenv import load_dotenv
import google.generativeai as genai
from pypdf import PdfReader
from gtts import gTTS

load_dotenv()
CHAT_MODEL = os.getenv("CHAT_MODEL", "gemini-3.5-flash-lite")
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

app = Flask(__name__)

# ---------------- RAG state (built once at startup) ----------------
RAG = {"chunks": None, "vectors": None}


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
    result = genai.embed_content(model=EMBED_MODEL, content=texts, task_type=task_type)
    return result["embedding"]


def build_index():
    """Load both clinic files (Roman + Hindi) and build the search index."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    all_chunks = []
    for fname in ("clinic_info.txt", "clinic_info_hindi.txt"):
        fpath = os.path.join(base_dir, fname)
        if os.path.exists(fpath):
            with open(fpath, encoding="utf-8") as f:
                all_chunks.extend(chunk_text(f.read()))
    if not all_chunks:
        print("WARNING: no knowledge-base files found.")
        return
    vectors = embed_texts(all_chunks, task_type="retrieval_document")
    RAG["chunks"] = all_chunks
    RAG["vectors"] = np.array(vectors, dtype=float)
    print(f"RAG ready — {len(all_chunks)} chunks loaded.")


def retrieve_context(question: str, k: int = 3) -> str:
    """Find the most relevant chunks for a question (cosine similarity)."""
    chunks, vectors = RAG["chunks"], RAG["vectors"]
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


def build_chat(question: str, prior_history: list):
    """RAG context + chat memory ke saath Gemini chat taiyaar karo."""
    system_prompt = BASE_SYSTEM_PROMPT
    try:
        context = retrieve_context(question)
    except Exception:
        context = ""
    if context:
        system_prompt += "\n\nDocument context:\n" + context

    gemini_history = []
    for msg in prior_history:
        role = "user" if msg.get("role") == "user" else "model"
        gemini_history.append({"role": role, "parts": [msg.get("content", "")]})

    model = genai.GenerativeModel(CHAT_MODEL, system_instruction=system_prompt)
    return model.start_chat(history=gemini_history)


def answer_question(question: str, history: list) -> str:
    """Shared answer pipeline (history ke aakhir mein current sawal hota hai)."""
    chat = build_chat(question, history[:-1])
    # 60s ki seema + ek dobara koshish — model taraf se atke to
    # request 10 minute nahi latkegi, dusri koshish khud chalegi.
    last_err = None
    for _ in range(2):
        try:
            return chat.send_message(question, request_options={"timeout": 60}).text
        except Exception as e:
            last_err = e
    raise last_err


# ---------------- Routes ----------------
@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/status")
def status():
    return jsonify({"rag_chunks": len(RAG["chunks"]) if RAG["chunks"] else 0})


@app.route("/api/chat", methods=["POST"])
def chat_api():
    data = request.get_json(force=True)
    question = (data.get("message") or "").strip()
    history = data.get("history") or []
    if not question:
        return jsonify({"error": "Khali sawal bheja gaya."}), 400
    try:
        answer = answer_question(question, history + [{"role": "user", "content": question}])
        return jsonify({"answer": answer})
    except Exception as e:
        return jsonify({"error": f"Kuch gadbad ho gayi: {e}"}), 500


@app.route("/api/upload", methods=["POST"])
def upload_api():
    """PDF/TXT file ko padh kar Knowledge Base mein jodo (RAG)."""
    f = request.files.get("file")
    if f is None or not f.filename:
        return jsonify({"error": "File nahi mili."}), 400
    name = f.filename
    try:
        if name.lower().endswith(".pdf"):
            reader = PdfReader(io.BytesIO(f.read()))
            text = "\n".join((page.extract_text() or "") for page in reader.pages)
        else:
            text = f.read().decode("utf-8", errors="ignore")
    except Exception as e:
        return jsonify({"error": f"File padh nahi paya: {e}"}), 400
    new_chunks = chunk_text(text)
    if not new_chunks:
        return jsonify({"error": "Is file mein padhne layak text nahi mila."}), 400
    try:
        vectors = np.array(embed_texts(new_chunks, task_type="retrieval_document"), dtype=float)
    except Exception as e:
        return jsonify({"error": f"Knowledge Base mein jod nahi paya: {e}"}), 500
    if RAG["vectors"] is None:
        RAG["chunks"] = new_chunks
        RAG["vectors"] = vectors
    else:
        RAG["chunks"].extend(new_chunks)
        RAG["vectors"] = np.vstack([RAG["vectors"], vectors])
    return jsonify({"ok": True, "filename": name,
                    "added_chunks": len(new_chunks), "total_chunks": len(RAG["chunks"])})


@app.route("/api/voice", methods=["POST"])
def voice_api():
    audio = request.files.get("audio")
    if audio is None:
        return jsonify({"error": "Audio nahi mila."}), 400
    audio_bytes = audio.read()
    try:
        model = genai.GenerativeModel(CHAT_MODEL)
        result = model.generate_content([
            {"mime_type": "audio/wav", "data": audio_bytes},
            "Transcribe this audio exactly as spoken. Return ONLY the transcription.",
        ])
        heard = (result.text or "").strip()
    except Exception as e:
        return jsonify({"error": f"Awaaz samajh nahi aayi: {e}"}), 500
    if not heard:
        return jsonify({"error": "Kuch suna nahi — phir se bolo."}), 400
    try:
        answer = answer_question(heard, [{"role": "user", "content": heard}])
    except Exception as e:
        return jsonify({"error": f"Kuch gadbad ho gayi: {e}"}), 500
    # Bolkar sunane ke liye awaaz (TTS) — Hindi jawab Hindi awaaz mein
    audio_b64 = ""
    try:
        lang = "hi" if any("\u0900" <= ch <= "\u097F" for ch in answer) else "en"
        tts = gTTS(text=answer[:600], lang=lang)
        buf = io.BytesIO()
        tts.write_to_fp(buf)
        audio_b64 = base64.b64encode(buf.getvalue()).decode()
    except Exception:
        pass
    return jsonify({"heard": heard, "answer": answer, "audio": audio_b64})


# ---------------- Init (seedha run ho ya gunicorn/host se — dono par chalta hai) ----------------
_api_key = os.getenv("GEMINI_API_KEY")
if not _api_key:
    print("WARNING: GEMINI_API_KEY nahi mili — .env file check karo. Page khulega, jawab nahi ayega.")
else:
    genai.configure(api_key=_api_key)
    try:
        build_index()
    except Exception as e:
        print(f"WARNING: Knowledge Base nahi bana: {e}")


if __name__ == "__main__":
    print("AI Receptionist chal raha hai -> http://127.0.0.1:5000")
    app.run(host="127.0.0.1", port=5000, debug=False)







