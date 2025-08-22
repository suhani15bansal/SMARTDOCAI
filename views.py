from django.shortcuts import render, redirect, get_object_or_404
from django.conf import settings
from django.http import JsonResponse
from .models import Document, DocChunk, QAQuery
from .forms import DocumentUploadForm, QuestionForm
from .utils_pdf import extract_text_from_pdf
from .utils_embed import embed_texts, cosine_sim
from sklearn.feature_extraction.text import TfidfVectorizer
import numpy as np
import os

def split_into_chunks(text, max_words=180):
    words = text.split()
    chunks = []
    for i in range(0, len(words), max_words):
        chunk = " ".join(words[i:i+max_words])
        if chunk.strip():
            chunks.append(chunk)
    return chunks

def index(request):
    if request.method == "POST":
        form = DocumentUploadForm(request.POST, request.FILES)
        if form.is_valid():
            doc = form.save()
            # Extract text
            if doc.file.name.lower().endswith(".pdf"):
                full_text = extract_text_from_pdf(doc.file.path)
            else:
                full_text = doc.file.read().decode("utf-8", errors="ignore")
            # Chunk & embed
            chunks = split_into_chunks(full_text)
            embeddings = embed_texts(chunks) if chunks else []
            for idx, (ch, emb) in enumerate(zip(chunks, embeddings)):
                DocChunk.objects.create(document=doc, index=idx, text=ch, embedding=emb)
            return redirect("document_detail", doc_id=doc.id)
    else:
        form = DocumentUploadForm()
    docs = Document.objects.order_by("-created_at")
    return render(request, "index.html", {"form": form, "docs": docs})

def summarize_text(text, n_sentences=5):
    # Simple extractive summary using TF-IDF sentence ranking
    sentences = [s.strip() for s in text.split('.') if s.strip()]
    if len(sentences) <= n_sentences:
        return '. '.join(sentences)
    vect = TfidfVectorizer(stop_words="english")
    X = vect.fit_transform(sentences)
    scores = np.asarray(X.sum(axis=1)).ravel()
    top_idx = scores.argsort()[-n_sentences:][::-1]
    top = [sentences[i] for i in top_idx]
    return '. '.join(top)

def document_detail(request, doc_id):
    doc = get_object_or_404(Document, id=doc_id)
    chunks = doc.chunks.order_by("index")
    full_text = "\n".join(ch.text for ch in chunks)
    summary = summarize_text(full_text, n_sentences=5) if full_text else ""
    qform = QuestionForm()
    return render(request, "document.html", {"doc": doc, "summary": summary, "qform": qform, "chunks": chunks[:5]})

def ask_question(request, doc_id):
    doc = get_object_or_404(Document, id=doc_id)
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)
    question = request.POST.get("question", "").strip()
    if not question:
        return JsonResponse({"error": "Empty question"}, status=400)
    # Embed question
    qvec = embed_texts([question])[0]
    # Retrieve top-k chunks
    scored = []
    for ch in doc.chunks.all():
        sim = cosine_sim(qvec, ch.embedding)
        scored.append((sim, ch.text))
    scored.sort(reverse=True, key=lambda x: x[0])
    top_context = "\n\n".join(t for _, t in scored[:5])

    answer = None
    # Try OpenAI if available
    api_key = settings.OPENAI_API_KEY
    if api_key:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=api_key)
            prompt = f"Answer the question using ONLY the context. If not present, say 'I could not find this in the document.'\n\nQuestion: {question}\n\nContext:\n{top_context}"
            resp = client.chat.completions.create(model="gpt-4o-mini", messages=[{"role":"user","content":prompt}], temperature=0.2)
            answer = resp.choices[0].message.content.strip()
        except Exception as e:
            answer = None

    if not answer:
        # Fallback: return top relevant snippets
        answer = "Top relevant excerpts:\n\n" + top_context

    qa = QAQuery.objects.create(document=doc, question=question, answer=answer)
    return JsonResponse({"answer": answer})
