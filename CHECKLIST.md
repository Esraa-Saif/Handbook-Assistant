# Bridge Checklist

Tick each box only after you can explain it and point to the code. Adapt the concept names to your lab's official checklist.

| Concept | Done | Where in project | One-line explanation (be ready to say it) |
|---|---|---|---|
| What an LLM is / how it generates text | [ ] | `rag.py: answer()` | Predicts next tokens given the prompt; has no access to our documents by itself |
| Prompt engineering / system prompts | [ ] | `rag.py: SYSTEM_PROMPT` | Explicit rules: ground in context, cite, refuse, correct false premises |
| Hallucination and mitigation | [ ] | prompt rules 1, 3, 4; `MIN_SCORE` | Restrict to context, refuse when empty, show sources so users can verify |
| Tokens and context window | [ ] | `CHUNK_WORDS`, `TOP_K`, `max_tokens` | Only top 4 small chunks are sent, keeping the prompt within limits and cheap |
| Embeddings | [ ] | `rag.py: embedder()` | Text becomes vectors; similar meaning = nearby vectors |
| Chunking | [ ] | `rag.py: chunk_text()` | 150 words with 30 overlap, to balance precision and context |
| Vector database / similarity search | [ ] | `rag.py: collection(), retrieve()` | ChromaDB with cosine similarity, returns top-k |
| RAG pipeline | [ ] | `rag.py` end to end | Retrieve relevant chunks, inject into prompt, generate grounded answer |
| Function / tool calling | [ ] | `tools.py`, tool loop in `answer()` | Model requests a tool, our code runs it, result goes back to the model |
| Safe tool design | [ ] | `tools.py: calculate()` | AST-based evaluator, no `eval`, limited operators |
| API key security | [ ] | `.env.example`, `.gitignore` | Keys stay in `.env`, never committed |
| Evaluation / testing | [ ] | `run_tests.py`, `TESTING.md` | Mixed query types incl. out-of-scope and false premise |
| Limitations and responsible use | [ ] | `TESTING.md` | Listed honestly with mitigations |
| UI / user interaction | [ ] | `app.py` | Chat UI with source and tool-call transparency |
