# University Handbook Assistant (RAG + Tools)

A Generative-AI assistant that answers student questions from university handbook documents, with
cited sources, and calls tools for GPA/arithmetic. It implements **both** required approaches:
a RAG document assistant and a tool-enabled assistant.

## Purpose
Students waste time searching long policy documents. This assistant retrieves the relevant passages
and answers in plain language, refusing to guess when the handbook has no answer.

## Architecture
```mermaid
flowchart LR
  D[docs/ .md .txt .pdf] --> C[Chunk 150 words, 30 overlap]
  C --> E[Embed: all-MiniLM-L6-v2]
  E --> V[(ChromaDB, cosine)]
  Q[User question] --> QE[Embed query] --> V
  V -->|top 4, score >= 0.25| P[Prompt: rules + numbered context]
  P --> L[OpenAI LLM (gpt-4o-mini)]
  L -->|tool_use| T[calculate_gpa / calculate]
  T --> L
  L --> A[Answer with citations + sources panel]
```

| Component | Choice | Why |
|---|---|---|
| LLM | OpenAI `gpt-4o-mini` (configurable via `OPENAI_MODEL`) | Low cost, fast, good instruction following and native function calling |
| Embeddings | `all-MiniLM-L6-v2` (sentence-transformers) | Free, local, fast, good for English short passages |
| Vector store | ChromaDB (persistent, cosine) | Zero-setup, runs in-process |
| UI | Streamlit | Chat UI with expanders for sources and tool calls in few lines |
| Tools | `calculate_gpa`, `calculate` (safe AST arithmetic, no `eval`) | LLMs are unreliable at arithmetic |

## Implementation approach
1. **Ingest** (`rag.py`): load `.md/.txt/.pdf`, split into 150-word chunks with 30-word overlap.
2. **Index**: embed chunks, store with source metadata. Index is built on first query or via the sidebar button.
3. **Retrieve**: embed query, take top 4 chunks, drop those with similarity < 0.25 (out-of-scope guard).
4. **Generate**: system prompt forces answers from context only, citations like `[1]`, refusal when unsupported, and correction of false premises. Tools are exposed via OpenAI function calling; the loop is capped at 5 rounds.

## Run it
```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env        # then add your OPENAI_API_KEY
streamlit run app.py
```
Run the tests: `python run_tests.py` (or `--retrieval-only` without an API key).
Add your own documents by dropping files into `docs/` and clicking **Rebuild document index**.

## Known limitations
See `TESTING.md`.
