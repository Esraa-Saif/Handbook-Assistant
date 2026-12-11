# University Handbook Assistant (RAG + Tools)

A Generative-AI assistant that answers student questions from university handbook documents, with
cited sources, and calls tools for GPA/arithmetic. It implements **both** required approaches:
a RAG document assistant and a tool-enabled assistant.

## Purpose
Students waste time searching long policy documents. This assistant retrieves the relevant passages
and answers in plain language, refusing to guess when the handbook has no answer.

## Demo
- Video: _add link here_
- Screenshots: see `screenshots/` _(add after recording)_

## Architecture
```mermaid
flowchart LR
  D["docs/ (.md .txt .pdf)"] --> C["Chunk: 150 words, 30 overlap"]
  C --> E["Embed: all-MiniLM-L6-v2"]
  E --> V[("ChromaDB, cosine")]
  Q["User question"] --> QE["Embed query"] --> V
  V -->|"top 4, score >= 0.25"| P["Prompt: rules + numbered context"]
  P --> L["OpenAI LLM (gpt-4o-mini)"]
  L -->|"tool_calls"| T["calculate_gpa / calculate"]
  T --> L
  L --> A["Answer with citations + sources panel"]
```

| Component | Choice | Why |
|---|---|---|
| LLM | OpenAI `gpt-4o-mini` (configurable via `OPENAI_MODEL`) | Low cost, fast, good instruction following and native function calling |
| Embeddings | `all-MiniLM-L6-v2` (sentence-transformers) | Free, local, fast, good for short English passages |
| Vector store | ChromaDB (persistent, cosine) | Zero-setup, runs in-process |
| UI | Streamlit | Chat UI with expanders for sources and tool calls in few lines |
| Tools | `calculate_gpa`, `calculate` (safe AST arithmetic, no `eval`) | LLMs are unreliable at arithmetic |

## Project structure
```
app.py            Streamlit chat UI
rag.py            Ingest, chunk, embed, retrieve, generate (+ tool loop)
tools.py          GPA calculator and safe arithmetic tools
run_tests.py      Runs the test queries and writes test_results.md
docs/             Sample handbook documents (fictional)
TESTING.md        Test queries, responses, observations, limitations
CHECKLIST.md      Bridge checklist
```

## Implementation approach
1. **Ingest** (`rag.py`): load `.md/.txt/.pdf`, split into 150-word chunks with 30-word overlap.
2. **Index**: embed chunks, store with source metadata. The index is built on first query or via the sidebar button.
3. **Retrieve**: embed the query, take the top 4 chunks, drop those with similarity < 0.25 (out-of-scope guard).
4. **Generate**: the system prompt forces answers from the context only, citations like `[1]`, refusal when unsupported, and correction of false premises. Tools are exposed via OpenAI function calling; the loop is capped at 5 rounds.

## Run it

**Windows (PowerShell):**
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env      # then edit .env and add your OPENAI_API_KEY
python -m streamlit run app.py
```

**Mac/Linux:**
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # then edit .env and add your OPENAI_API_KEY
python -m streamlit run app.py
```

Run the tests: `python run_tests.py` (or `python run_tests.py --retrieval-only` without an API key).
Add your own documents by dropping files into `docs/` and clicking **Rebuild document index**.

## Example questions
- What is the late submission penalty?
- If I submit CS101 coursework 3 days late and scored 80, what mark do I get? _(uses the calculator tool)_
- My grades: A in a 3-credit course and B+ in a 4-credit course. What's my GPA? _(uses the GPA tool)_
- Who won the 2022 World Cup? _(out of scope: the assistant should decline)_

## Known limitations
- Answers spanning two chunks may be partly missed.
- Text-only PDFs (no tables or scanned documents).
- The 0.25 similarity cutoff was tuned by hand on a small document set.
- Follow-up questions are not rewritten before retrieval.
- Sample data is fictional.

Full test results and observations: see [`TESTING.md`](TESTING.md).
