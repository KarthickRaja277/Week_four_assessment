import os
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types
from langchain_text_splitters import RecursiveCharacterTextSplitter
from sentence_transformers import SentenceTransformer
import chromadb
import fitz
from .prompts import RAG_SYSTEM_PROMPT

ROOT = Path(__file__).resolve().parents[2]
PDF = ROOT / "documents" / "product_manual.pdf"
DB_DIR = ROOT / "data" / "chroma_db"
load_dotenv(Path(__file__).resolve().parents[3] / ".env")
_embedder = None
_client = None
_collection = None

def get_collection():
    global _embedder, _client, _collection
    if _collection is None:
        DB_DIR.mkdir(parents=True, exist_ok=True)
        _client = chromadb.PersistentClient(path=str(DB_DIR))
        _collection = _client.get_or_create_collection("product_manual")
    if _embedder is None:
        _embedder = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
    return _collection, _embedder

def ingest_pdf():
    if not PDF.exists():
        raise FileNotFoundError(f"Product manual PDF not found: {PDF}. Add the assessment PDF to documents.")
    doc = fitz.open(PDF)
    splitter = RecursiveCharacterTextSplitter(chunk_size=512, chunk_overlap=50)
    texts, metas, ids = [], [], []
    for page_index, page in enumerate(doc):
        page_text = page.get_text("text").strip()
        if not page_text:
            continue
        chunks = splitter.split_text(page_text)
        for chunk_index, chunk in enumerate(chunks):
            texts.append(chunk)
            metas.append({"page": page_index + 1})
            ids.append(f"p{page_index+1}-c{chunk_index}")
    if not texts:
        raise ValueError("No extractable text found in the PDF.")
    collection, embedder = get_collection()
    collection.upsert(ids=ids, documents=texts, metadatas=metas,
                      embeddings=embedder.encode(texts).tolist())
    return {"indexed_chunks": len(texts), "pages": len(doc)}

def ask_manual(question: str):
    collection, embedder = get_collection()
    if collection.count() == 0:
        return {"answer": "I don't know.", "sources": [], "warning": "No manual has been indexed. Call POST /ingest first."}
    query_embedding = embedder.encode([question]).tolist()
    result = collection.query(query_embeddings=query_embedding, n_results=min(3, collection.count()),
                              include=["documents", "metadatas", "distances"])
    docs = result.get("documents", [[]])[0]
    metas = result.get("metadatas", [[]])[0]
    distances = result.get("distances", [[]])[0]
    # Conservative relevance gate; adjust using the provided manual and measured test results.
    if not docs or (distances and min(distances) > 1.25):
        return {"answer": "I don't know.", "sources": []}
    context = "\n\n".join(f"[Page {m['page']}] {d}" for d, m in zip(docs, metas))
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return {"answer": "I don't know.", "sources": [], "error": "GEMINI_API_KEY is missing"}
    model = genai.Client(api_key=api_key)
    response = model.models.generate_content(
        model=os.getenv("GEMINI_MODEL","gemini-2.5-flash"),
        contents=f"{RAG_SYSTEM_PROMPT}\n\nCONTEXT:\n{context}\n\nQUESTION: {question}",
        config=types.GenerateContentConfig(temperature=0)
    )
    answer = (response.text or "").strip()
    if not answer:
        answer = "I don't know."
    sources = [{"page": m["page"]} for m in metas] if answer != "I don't know." else []
    # unique page numbers, preserving order
    sources = list({x["page"]: x for x in sources}.values())
    return {"answer": answer, "sources": sources}
