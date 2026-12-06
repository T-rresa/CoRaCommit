# Limitations

- Retrieval quality depends on the ApacheCM corpus coverage; commits in
  under-represented languages/projects may get weak exemplars.
- The default prompt favors Conventional Commits and may produce longer
  multi-line messages than human references; this affects BLEU/CIDEr and the
  CIDEr length penalty.
- The tool prompt does not cap exemplar-diff length by default. Set
  `PROMPT_MAX_SINGLE_EXAMPLE_DIFF_CHARS` / `PROMPT_MAX_EXAMPLES_DIFF_CHARS`
  (for example `2000` / `6000`) to limit prompt size and token cost.
- Feedback-driven recommendation is decision support: it suggests a model, but
  the user still selects/edits the final message.
- The recommendation needs enough feedback to leave the cold-start regime.
- Automatic metrics are lexical/semantic proxies; they do not replace human
  judgment of correctness or usefulness.
- The public demo resource contains 32 documents only; build the full corpus
  for realistic retrieval.
- Docker mode requires MySQL and Redis; local development requires both plus
  Conda and Node.js.