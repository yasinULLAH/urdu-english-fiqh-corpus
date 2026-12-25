# GEMINI.md — Context for Gemini CLI / Gemini Agents

> This file teaches you (Gemini) what this repository is, what is already
> done, and the rules you must follow when working here.

## Project identity

**Urdu–English Fiqh Corpus** — a public, bilingual, sentence-level dataset of
Islamic fiqh (jurisprudence): **221,900 entries** drawn from **620 classical
and contemporary Urdu Islamic books** (Qamoos-ul-Fiqah, Fatawa Darul Uloom
Deoband, Aap Kay Masail, Kitabul Masail, Tuhfa-tul-Muslimeen, and more).
Every entry links to its source PDF page for verification.
Maintainer: **Yasin Ullah**. License: **CC-BY 4.0**. Released as open sadaqah
for the benefit of the ummah.

**Status: the dataset is COMPLETE (0 untranslated sentences) and published.
The pipeline scripts are retained for future corpus extensions.**

**Round 2 ACTIVE:** expanding the shared cache to the 18 all-books corpora in
`C:\phpserver\www\MaktabaJibreelAllBooksSearch` (674,993 new unique sentences,
844 frozen Gemini tasks). Read `LEARN.md` §8 before touching anything.

## File map

| Path | Role |
|---|---|
| `data_bilingual.AM` | **Final deliverable** — 221,900 bilingual entries (~59 MB). Treat as read-only. |
| `data.AM` | Original Urdu source corpus (~45 MB). Treat as read-only. |
| `pdf_gtrans_cache.jsonl` | Translation cache, one `["urdu", "english"]` JSON array per line (~199K unique keys, duplicates allowed). |
| `finish_translation.py` | Cache loader + bilingual output writer. |
| `finish_translation_multi.py` | Multi-engine browser translation pipeline (nodriver + Chrome; Google/Bing lanes). |
| `make_gemini_chunks.py` | Builds translation task chunks + frozen id manifest. |
| `merge_gemini_results.py` | Merges returned translation batches into the cache. |
| `gemini_tasks/` | Chunking manifest (`manifest.jsonl`) + reusable prompt template (`PROMPT.txt`). |
| `gemini_results/done_*` | Archived raw translation batches (provenance — do not modify). |
| `LEARN.md` | **Read it** — full technical lessons for any AI working here. |

## Data format

Each `data_bilingual.AM` line:
```html
<a href="../PDF/BOOK.pdf#page=N">urdu_topic : book_title صفحہ: N | English translation</a>
```
The `../PDF/…` anchors reference the **source book PDFs**, which are NOT in
this repository — they live in a public Google Drive folder:
https://drive.google.com/drive/folders/1flcauAMdiN9yY2YxU6BcgAA9fqT86zgh
(downloading it as a sibling `PDF/` directory makes the relative anchors work).
The cache (`pdf_gtrans_cache.jsonl`) is keyed on the **parsed, normalized
Urdu segment** (anchor regex → `' | '` / `' : '` split → HTML-unescape →
≥2 Urdu chars), NOT the raw line. Cache lines are JSON **arrays only** —
dict-format lines silently corrupt loading (`k,v = json.loads(line)`).

## Hard rules for you (Gemini)

1. **Read `LEARN.md` before any code change.** It contains the failure modes
   that already cost debugging time once; do not rediscover them.
2. **Never regenerate or rewrite** `data.AM`, `data_bilingual.AM`, or the
   cache unless the maintainer explicitly requests a new pipeline run.
3. **UTF-8 everywhere.** On Windows PowerShell set
   `[Console]::OutputEncoding = [System.Text.Encoding]::UTF8` and
   `$env:PYTHONIOENCODING='utf-8'` before touching Urdu data.
4. **Git:** commit + push after every substantive change with a professional
   message. **Big files (>100 MB): commit only, never push** — the maintainer
   pushes those via GitHub Desktop. Never force-push.
5. **Religious content care:** preserve fiqh terminology exactly; do not
   paraphrase or modernize rulings; if a translation is uncertain, leave it
   untranslated and flag it. A wrong rendering in religious matter is worse
   than a missing one.
6. **No browser automation / UI testing** without explicit permission in the
   current turn. No background processes left running when a task ends —
   kill Chrome lanes, translation runs, watchers; delete temp files.
7. **Verify by content, not filenames** (ids, ranges, uniqueness) when
   handling translation batches.
8. If asked to extend the corpus: follow the 7-step workflow in `LEARN.md`
   §5 — frozen manifest ids, marker-aligned batches, content-verified merges,
   `scan_todo` to zero, then explicit `--output data_bilingual.AM`.

## Useful commands

```powershell
# how much work remains (the ONLY correct way to measure)
python -c "import argparse; from finish_translation_multi import scan_todo; \
print(len(scan_todo(argparse.Namespace(input='data.AM', cache='pdf_gtrans_cache.jsonl', limit=0))[1]))"

# write the bilingual deliverable (note the explicit output path!)
python finish_translation.py --input data.AM --output data_bilingual.AM

# truth check on sync state
git rev-parse HEAD origin/main
```
