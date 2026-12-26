# Roman Urdu + Arabic Expansion — 30 Balanced Tasks (709,041 Unique Entries)

Source snapshot: unique `[ur, en]` keys in `pdf_gtrans_cache.jsonl` after Round 2 Batch 6 (`709,041` entries, `125.03 MB` as `{"id", "ur", "en"}` JSONL).

All 30 files are created using deterministic round-robin striding over length-sorted entries (`rows[k::30]`), so **every single file** has:
- ~`23,635` rows (~`4.17 MB`)
- Identical mix of short terms, headings, book titles, and long fatwa paragraphs

## Split across 3 Gemini web instances (10 files each — matches Gemini's 10-file prompt limit)

| Instance | Assigned files | Approx rows | Approx size |
|---|---|---:|---:|
| **Gemini 1** | `task_01.jsonl` – `task_10.jsonl` | ~236,350 | ~41.7 MB |
| **Gemini 2** | `task_11.jsonl` – `task_20.jsonl` | ~236,350 | ~41.7 MB |
| **Gemini 3** | `task_21.jsonl` – `task_30.jsonl` | ~236,341 | ~41.7 MB |

## Usage

1. Upload your 10 assigned `task_XX.jsonl` files to the Gemini web Task session.
2. Paste the full contents of `PROMPT.txt`.
3. If the platform pauses due to a hard timeout or quota reset, re-attach the partial output zip (or keep in workspace) with: *"Continue per the resume protocol in the prompt until all missing IDs are 0."*
4. Save returned zip/jsonl files into `gemini_multilang_results/` (or share them when ready for verification and merging against `manifest_ru_ar.jsonl`).

## Notes

- Keep `gemini_multilang_tasks/task_*.jsonl` and `manifest_ru_ar.jsonl` local (gitignored) — only `PROMPT.txt` and `ASSIGNMENT.md` are tracked in Git.
- Never alter `task_*.jsonl` or `manifest_ru_ar.jsonl` while batches are in flight (`id`s are frozen per snapshot).
- Note that Round 2 `task_001` (`164,890` entries) is now **complete and packed** into the delta pack below (`task_31.jsonl`–`task_40.jsonl`).

## Delta Pack — Final Round 2 `task_001` Entries (`task_31` – `task_40`)

Frozen delta manifest: `manifest_ru_ar_delta_31_40.jsonl` (`164,890` entries, `13.95 MB`, ids `709,042`–`873,931`), keeping `task_01`–`task_30` and `manifest_ru_ar.jsonl` untouched while in flight.

- **10 balanced files** (`16,489` rows / `1.39–1.40 MB` each) — fits a single Gemini web Task session with `PROMPT.txt` using the same `"continue"` checkpoint loop.
- Combined coverage: `709,041` + `164,890` = **`873,931`** unique entries (`0` overlap, `0` gaps).
