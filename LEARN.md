# LEARN.md — Operating Manual for Future AI Assistants

> Read this file BEFORE touching anything in this repository.
> It encodes hard-won lessons from building the complete translation pipeline.
> Maintainer: Yasin Ullah — repo: `urdu-english-fiqh-corpus` (formerly `randomWork`).

---

## 1. What this repository is

A **completed, published dataset**: 221,900 sentence-level Urdu→English
bilingual entries from 620 Islamic fiqh books, each line anchored to its
source PDF page. The deliverable is `data_bilingual.AM` (~59 MB).

**Status: COMPLETE. 0 untranslated sentences. Do not regenerate anything
unless explicitly asked.** The pipeline scripts are kept for future reuse
(e.g., a new batch of books), not because anything is pending.

**Source PDFs are NOT in this repo.** The 620 source book PDFs behind the
`../PDF/BOOK.pdf#page=N` anchors are hosted in a public Google Drive folder:
https://drive.google.com/drive/folders/1flcauAMdiN9yY2YxU6BcgAA9fqT86zgh
(downloading it as a sibling `PDF/` directory makes the relative anchors work).

## 2. Critical invariants — breaking these = silent corruption

### 2.1 Cache format is LIST-only
`pdf_gtrans_cache.jsonl` lines must be JSON **arrays**: `["urdu text", "english text"]`.
The loader does `k, v = json.loads(line)` — a dict-format line
(`{"urdu": ..., "en": ...}`) unpacks as `k="urdu", v="en"` — **silent junk**,
no error raised. Always append list-format lines.

### 2.2 Cache keys are PARSED text, not raw lines
Keys are the cleaned topic/book segments extracted from `data.AM` lines via
`anchor_re`, split on `' | '` and `' : '`, `html.unescape`d, and filtered to
segments containing ≥2 Urdu characters. Never compare raw file lines against
cache keys — you will get 0 overlap and false panic.

### 2.3 To compute remaining work, reuse the script's own logic
```python
from finish_translation_multi import scan_todo
args = argparse.Namespace(input='data.AM', cache='pdf_gtrans_cache.jsonl', limit=0)
total, todo = scan_todo(args, cache)   # todo = list of untranslated unique strings
```
This is the single source of truth for "what's left". As of completion: `len(todo) == 0`.

### 2.4 Writer default output path is WRONG for this project
`finish_translation.py` defaults to `--output data_final.AM`. The real
deliverable requires explicit `--output data_bilingual.AM`.

### 2.5 Duplicate cache lines are normal and harmless
The cache accumulates duplicates across channels (multiple engines translated
the same sentence). Dedup happens in memory at load time. Never "clean" the
cache by deduplicating the file unless asked — nothing depends on uniqueness
of lines, only of keys.

## 3. Environment facts

- **Windows + PowerShell.** Every shell that touches Urdu data needs:
  ```powershell
  [Console]::OutputEncoding = [System.Text.Encoding]::UTF8
  $env:PYTHONIOENCODING='utf-8'
  ```
  Without both, Urdu output mangles and JSON parsing can confuse.
- Python 3.13, `requests`, `nodriver` 0.50.8. Chrome at
  `C:\Program Files\Google\Chrome\Application\chrome.exe`.
- The public `gtx` translate endpoint returns HTTP 429 on the maintainer's
  IP — browser-UI automation is the workaround, not the API.
- `git push` from PowerShell prints red "NativeCommandError" lines — cosmetic
  noise. Verify pushes with `git rev-parse HEAD origin/main` (must match).

## 4. Git workflow rules (maintainer's standing rules)

1. After every substantive merge/change: **stage → commit (professional
   message) → push.**
2. **Big files** (the 59 MB `data_bilingual.AM`, DB dumps, archives, media):
   **commit only, NEVER push.** The maintainer pushes big files manually via
   GitHub Desktop to watch upload progress. Tell them it's ready.
3. Never force-push. Never rewrite history on `main`.
4. The maintainer also commits snapshots themselves via GitHub Desktop —
   interleaved commits are normal; don't be confused by foreign commits.

## 5. If the corpus ever needs extending

The full playbook (detailed, with every bug and fix) lives in the maintainer's
private notes outside this repo. The condensed workflow:

1. Add new books → regenerate `data.AM` style anchors.
2. `python make_gemini_chunks.py` → fresh frozen manifest + 800-sentence
   task chunks (only when NOTHING is in flight — ids are frozen per manifest).
3. Translate via (a) `finish_translation_multi.py --engines google,google2,bing`
   (real headful Chrome lanes, marker-aligned batches) and/or (b) Gemini web
   batches (human pastes JSONL + prompt into gemini.google.com, returns files).
4. Verify every returned batch by CONTENT (id ranges/uniqueness), never filenames.
5. `python merge_gemini_results.py <files>` → deletes done tasks → commit+push.
6. Re-run `scan_todo` — only proceed to output writing at 0 remaining.
7. `python finish_translation.py --input data.AM --output data_bilingual.AM`.

## 6. Behavioral rules for AI assistants

- **Never run browser automation, headless browsers, or UI/E2E tests without
  the maintainer's explicit permission in that turn.** Lightweight checks only
  (syntax, lint, reading code).
- **Never leave background processes running** when a task ends or pauses:
  kill translation runs, Chrome lanes, watchers; delete temp profiles/files.
  Leave the machine as found.
- Never run diagnostics or second automation instances against a Chrome
  profile owned by a live production run (`chrome_prof_*` are per-lane).
- This is **Islamic religious content**. Translation must preserve fiqh
  terminology exactly (Tawatur, Diyat, Qisas, Tayammum, Waqf, Iddat…).
  Do not paraphrase rulings; when unsure, leave the sentence untranslated
  and flag it — a wrong translation in religious matter is worse than none.
- Verify everything by content (ids, ranges, counts). Never trust filenames
  or assume batch shapes — real-world returns varied wildly.

## 7. Known quirks quick-reference

| Symptom | Cause / Fix |
|---|---|
| `KeyError: 'google2'` in multi script | Engine limit dict must include every `--engines` label, incl. duplicates |
| `tab.evaluate` returns RemoteObject, not value | Wrap JS in async IIFE; call `evaluate(js, await_promise=True, return_by_value=True)` |
| Engines ignore typed text | Fallback: `cdp_input.insert_text` (real keyboard events) |
| Yandex mangles `@@N@@` markers | Engine excluded from rotation — don't re-enable for batch mode |
| GitHub Desktop shows no changes | Stale view — re-add the repo in Desktop; verify truth via `git rev-parse` |
| Folder rename "used by another process" | opencode host / VS Code / Explorer hold handles — close them first (see `handle64 -a`) |
| `scan_todo` shows 0 but you expected work | Correct behavior when cache is complete — check §2.3 method before writing new translation code |

---

## 8. Round 2 — Maktaba All-Books expansion (ACTIVE)

The pipeline now also covers the **18 anchor-format corpora** of the app repo
`C:\phpserver\www\MaktabaJibreelAllBooksSearch` (~2,447,872 anchor lines):
`dataRef.AM` (833,889 lines — the app's default source), `All.AM` (893,039 —
union incl. Deoband-site Q&A + YouTube entries), `deoband.AM`, `jtr.AM`,
and 13 category files (`aqaid, arabi, Aslah, dNizami, dua, funoon,
khatmeNabuwat, lughat, quran, rasail, seerat, tareekh, zuban`).

Key facts for this round:

1. **Data stays in the app repo; pipeline + cache + tasks stay HERE.**
   `make_gemini_chunks.py` resolves plain `.AM` names against
   `DATA_BASE = C:\phpserver\www\MaktabaJibreelAllBooksSearch`.
2. **Anchor variants found in that folder** (local `anchor_re` handles all):
   - standard `href="…"` lines (data/dataRef/All/deoband/jtr)
   - **single-quoted** `href='file://D:/soft/MaktabaJibreel/PDF/…'` (13 category files)
   - **BOM-prefixed lines** (`\ufeff` at line start — data.AM line 1, ~3,700 lines in All/deoband)
3. `data.AM` there is already 100% covered by the shared cache (2 stragglers in chunks).
4. **Round-2 manifest is FROZEN**: `gemini_tasks/manifest.jsonl`, ids 1–674,993,
   844 task files × 800 sentences (union remaining after dedup across all 18).
   The old round-1 fiqh manifest is archived at
   `gemini_results/manifest_fiqh_round1.jsonl`.
5. The 4 workflows split: see `gemini_tasks/ASSIGNMENT.md`.
6. Progress check without touching anything: `python make_gemini_chunks.py --dry-run`.
7. Bilingual outputs per corpus (after 0 remaining):
   `python finish_translation.py --input <abs path to corpus> --output <dest>_bilingual.AM`
   — the local writer preserves BOM and each file's original quote style.
8. **Do not modify anything in the app repo** (index.html etc.) — this repo
   only reads its corpora.
