"""RAG pipeline: ingest -> chunk -> embed -> store -> retrieve -> generate (OpenAI)."""
import json
import os
import re
from pathlib import Path

import chromadb
from dotenv import load_dotenv
from openai import OpenAI
from sentence_transformers import SentenceTransformer

from tools import TOOL_SCHEMAS, run_tool

load_dotenv()

DOCS_DIR = Path(__file__).parent / "docs"
DB_DIR = str(Path(__file__).parent / "chroma_db")
EMBED_MODEL = "all-MiniLM-L6-v2"
MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

CHUNK_WORDS = 150      # ~200 tokens: small enough to be precise, big enough for context
CHUNK_OVERLAP = 30     # overlap so facts at a boundary are not cut in half
TOP_K = 4
MIN_SCORE = 0.25       # cosine similarity below this = "not relevant"

SYSTEM_PROMPT = """You are the University Handbook Assistant for students.
Rules:
1. Answer ONLY using the numbered context passages provided. Never use outside knowledge for policy facts.
2. Cite the passages you used like [1] or [2][3].
3. If the context does not contain the answer, say you could not find it in the handbook and suggest contacting the Registrar's Office. Do not guess.
4. If the question contains a false assumption, politely correct it using the context.
5. For any arithmetic or GPA calculation, call the provided tools instead of computing in your head.
6. Be concise and friendly."""

_embedder = None
_client = None


def embedder():
    global _embedder
    if _embedder is None:
        _embedder = SentenceTransformer(EMBED_MODEL)
    return _embedder


def collection():
    global _client
    if _client is None:
        _client = chromadb.PersistentClient(path=DB_DIR)
    return _client.get_or_create_collection("handbook", metadata={"hnsw:space": "cosine"})


# ---------- Ingest ----------
def load_file(path: Path) -> str:
    if path.suffix.lower() == ".pdf":
        from pypdf import PdfReader
        return "\n".join(p.extract_text() or "" for p in PdfReader(str(path)).pages)
    return path.read_text(encoding="utf-8")


def chunk_text(text: str, size=CHUNK_WORDS, overlap=CHUNK_OVERLAP):
    words = re.sub(r"\s+", " ", text).split(" ")
    step = size - overlap
    return [" ".join(words[i:i + size]) for i in range(0, max(len(words) - overlap, 1), step)]


def build_index(docs_dir: Path = DOCS_DIR) -> int:
    """(Re)build the vector index from every .txt/.md/.pdf in docs/."""
    col = collection()
    existing = col.get()["ids"]
    if existing:
        col.delete(ids=existing)  # clear contents, keep the collection itself
    ids, texts, metas = [], [], []
    for f in sorted(docs_dir.iterdir()):
        if f.suffix.lower() not in {".txt", ".md", ".pdf"}:
            continue
        for i, ch in enumerate(chunk_text(load_file(f))):
            ids.append(f"{f.name}-{i}")
            texts.append(ch)
            metas.append({"source": f.name, "chunk": i})
    if texts:
        col.add(ids=ids, documents=texts, metadatas=metas,
                embeddings=embedder().encode(texts, normalize_embeddings=True).tolist())
    return len(texts)


# ---------- Retrieve ----------
def retrieve(query: str, k: int = TOP_K, min_score: float = MIN_SCORE):
    if collection().count() == 0:
        build_index()
    col = collection()
    q = embedder().encode([query], normalize_embeddings=True).tolist()
    res = col.query(query_embeddings=q, n_results=k)
    hits = []
    for text, meta, dist in zip(res["documents"][0], res["metadatas"][0], res["distances"][0]):
        score = 1 - dist
        if score >= min_score:
            hits.append({"text": text, "source": meta["source"], "score": round(score, 3)})
    return hits


# ---------- Generate ----------
def answer(question: str, history=None):
    """Returns (answer_text, retrieved_chunks, tools_used)."""
    history = history or []
    hits = retrieve(question)
    if hits:
        context = "\n\n".join(f"[{i+1}] (source: {h['source']})\n{h['text']}" for i, h in enumerate(hits))
    else:
        context = "No relevant passages were found in the handbook."

    client = OpenAI()  # reads OPENAI_API_KEY from the environment
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages += [{"role": m["role"], "content": m["content"]} for m in history]
    messages.append({"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"})

    tools_used = []
    for _ in range(5):  # cap the tool loop
        resp = client.chat.completions.create(model=MODEL, messages=messages,
                                              tools=TOOL_SCHEMAS, temperature=0.2)
        msg = resp.choices[0].message
        if not msg.tool_calls:
            return msg.content or "", hits, tools_used
        messages.append(msg.model_dump(exclude_none=True))
        for call in msg.tool_calls:
            args = json.loads(call.function.arguments or "{}")
            out = run_tool(call.function.name, args)
            tools_used.append({"tool": call.function.name, "input": args, "output": out})
            messages.append({"role": "tool", "tool_call_id": call.id, "content": json.dumps(out)})
    return "Sorry, I could not complete that request.", hits, tools_used
