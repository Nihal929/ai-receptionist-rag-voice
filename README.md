# 🏥 AI Receptionist — Voice + RAG Assistant

An end-to-end AI assistant that works like a clinic receptionist: it **answers questions from clinic documents** (RAG), **remembers the conversation**, and **talks** — you can ask by voice and it replies by voice.

**Live Demo:** *(deploy ke baad apna Streamlit link yahan daalo)*

## What It Does
- 💬 **Chat** — type a question ("What are the clinic timings?", "डॉक्टर की फ़ीस कितनी है?") and get an answer grounded in the clinic's own documents
- 📚 **RAG (Retrieval-Augmented Generation)** — documents are split into chunks, converted into embeddings, and searched by meaning (cosine similarity) so answers come from real data, not guesswork
- 🎤 **Voice Agent** — speak your question: speech-to-text → LLM reasoning → text-to-speech answer
- 🌐 Replies in the user's language — Hindi, Hinglish or English

## Architecture
```
Documents ──► Chunking ──► Gemini Embeddings ──► Vector Index (NumPy)
                                                      │
User question ──► Query embedding ──► Top-3 chunks ──► Gemini LLM ──► Answer
User voice ──► Gemini STT ──► (same pipeline) ──► gTTS ──► Spoken answer
```

## Tech Stack
**Python** • **Streamlit** • **Google Gemini API** (chat + embeddings + speech-to-text) • **NumPy** (vector search) • **PyPDF** • **gTTS** (text-to-speech)

## Skills Demonstrated
- LLM API integration and prompt design (system instructions, grounding)
- Building a RAG pipeline from scratch — chunking, embeddings, retrieval
- Voice-agent design — STT → LLM → TTS pipeline
- Conversation state management, error handling, deployment (Streamlit Cloud)

## Run Locally
```bash
pip install -r requirements.txt
streamlit run app.py
```
Add your free Gemini API key (from [Google AI Studio](https://aistudio.google.com)) in the sidebar, or create a `.env` file:
```
GEMINI_API_KEY=your_key_here
```
Then click **"Knowledge Base taiyaar karo"** in the sidebar to build the RAG index.

---
Built by **Nihal NK** — [GitHub](https://github.com/Nihal929)
