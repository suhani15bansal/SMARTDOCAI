# SmartDoc AI — Document Summarizer & Q&A (Django)

An AI-powered web app to upload PDFs or text files, index them into semantic chunks, and **ask questions** against the content.
- **Summarization:** simple extractive summary
- **Q&A:** Retrieval-Augmented Generation (RAG) with sentence-transformer embeddings
- **Optional LLM:** If `OPENAI_API_KEY` is set, uses OpenAI to generate answers from retrieved context. Otherwise, returns top relevant excerpts.

## Features
- Upload PDF/TXT → extract text → split → embed → store in SQLite
- Ask natural-language questions about a document
- Auto summary and chunk preview
- Clean Bootstrap UI

## Tech Stack
- Django, SQLite
- `sentence-transformers` (all-MiniLM-L6-v2)
- `PyPDF2`, `scikit-learn` (TF-IDF), `numpy`

## Setup

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
export DJANGO_SECRET_KEY=your-dev-secret
# optional:
export OPENAI_API_KEY=sk-xxxx
```

### Run Locally
```bash
python manage.py migrate
python manage.py runserver
```
Open http://127.0.0.1:8000/

## How it works
1. Upload a document (PDF/TXT).
2. Backend extracts text, splits into ~180-word chunks.
3. Creates vector embeddings and stores them in DB.
4. On question, embeds query, retrieves top-k chunks via cosine similarity.
5. If OpenAI key is available → generates concise answer using only retrieved context. Otherwise returns top excerpts.

## Notes
- First embed will download the model (~90MB) on your machine.
- For production, consider a vector DB (FAISS/Qdrant), background jobs, and auth.
