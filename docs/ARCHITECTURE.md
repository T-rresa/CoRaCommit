# Architecture

## Layers

```text
VS Code extension (TypeScript)
  - staged diff extraction
  - client-side preprocessing/masking
  - sidebar configuration + candidate UI
  - SecretStorage API keys
        |
        v
Node API / worker (Express + BullMQ)
  - request orchestration
  - retrieval call
  - prompt construction
  - parallel LLM calls
  - response aggregation
  - feedback queue + score updates
        |
        +--> Python retrieval backend (FastAPI)
        |      - CodeBERT / Jina encoder
        |      - FAISS index
        |      - BM25 rerank
        |      - SQLite document lookup
        |
        +--> Python evaluation backend (FastAPI)
               - semantic/lexical similarity
               - metric scoring
        |
        v
Data/state
  - resource/ (docs.db, FAISS, embeddings)
  - MySQL (feedback, model scores, stats)
  - Redis (queue, busy flags)
```

## Generation flow

1. Extension runs `git diff --cached`.
2. Diff is normalized, masked, and truncated.
3. Node API calls the retrieval backend.
4. Retrieval returns similar diff-message exemplars.
5. Prompt builder combines system/format/style rules, exemplars, and the query diff.
6. Node invokes the selected LLMs in parallel.
7. Candidates are returned to the sidebar.
8. User selects/edits and commits.
9. Feedback is queued in Redis; the worker calls the evaluation backend.
10. Global and exemplar-level scores are updated in MySQL.
11. The leaderboard uses the updated scores.

## Components

- `vscode_extension/`: extension source, webview, commands.
- `node_service/`: API, orchestrator, prompt/LLM strategies, feedback worker.
- `backend/`: FastAPI retrieval/evaluation, embeddings, FAISS/BM25.
- `fusion_search/`: corpus indexing/export scripts.
- `resource/`, `resource_demo/`: retrieval resources.
- `experiment/`: comparison, leakage, recommendation, and diagnostic scripts.

## Design choices

- Client-side preprocessing reduces sensitive content before it leaves the IDE.
- Retrieval and evaluation are separate Python processes in production.
- The worker is asynchronous so feedback scoring does not block generation.
- The extension remains lightweight; all heavy work is server-side.