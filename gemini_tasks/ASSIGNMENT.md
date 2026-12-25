# Gemini Round 2 — All-Books Expansion (844 tasks / 674,993 sentences)

Source of truth: `manifest.jsonl` (id → Urdu). Each `task_NNN.jsonl` is an
800-sentence slice of it. Prompt: `PROMPT.txt` — paste it first, then the
task file content, into each Gemini session.

## Split across the 4 Gemini workflows

| Workflow | Task files | ids covered |
|---|---|---|
| 1 | `task_001` – `task_211` | 1 – 168,800 |
| 2 | `task_212` – `task_422` | 168,801 – 337,600 |
| 3 | `task_423` – `task_633` | 337,601 – 506,400 |
| 4 | `task_634` – `task_844` | 506,401 – 674,993 |

## Per-task loop

1. Paste `PROMPT.txt` + the full content of one `task_NNN.jsonl` into the Gemini session.
2. Save the raw reply anywhere as e.g. `gemini_results/batch_042.txt`.
3. Merge it: `python merge_gemini_results.py gemini_results/batch_042.txt`
4. Retire the finished task file: move it to `gemini_results\done_NNN\`.
5. Commit and push (files >100 MB: commit only, push via GitHub Desktop).

## Rules

- **Never** re-run `make_gemini_chunks.py` (without `--dry-run`) while any
  batch is still in flight — ids are frozen per this manifest.
- Progress check (safe anytime): `python make_gemini_chunks.py --dry-run`
- Verify returned batches by id coverage, not by filename.
