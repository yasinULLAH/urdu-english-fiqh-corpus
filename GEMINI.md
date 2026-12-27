# GEMINI.md — Context for Gemini CLI / Gemini Agents

## Project identity

**Urdu–English–Roman Urdu–Arabic Islamic Knowledge Corpus** — a public,
four-language, sentence-level dataset across **18 classical and contemporary
Urdu Islamic book corpora** (**2,447,872 entries**, **873,931 unique verified
tuples**). Every entry links back to its source PDF page or reference URL.
Maintainer: **Yasin Ullah**. License: **CC-BY 4.0**. Released openly as
*sadaqah jariyah* for the benefit of the ummah.

**Status: ALL ROUNDS COMPLETE (0 missing across Urdu→English, Roman Urdu, and Arabic).**
- **Round 1:** 221,900 bilingual fiqh entries (`data_bilingual.AM`, 620 books).
- **Round 2:** All 18 MaktabaJibreel corpora expanded to English (**873,931** unique, `0` remaining).
- **Round 3:** All **873,931** unique entries expanded with Roman Urdu (`ru`) + Arabic (`ar`) (`0` remaining).

## File map

| Path | Role |
|---|---|
| `data_bilingual.AM` | Round 1 deliverable — 221,900 bilingual entries (~59 MB, read-only). |
| `data.AM` | Round 1 Urdu source corpus (~45 MB, read-only). |
| `cache_parts/` | Append-only ≤35 MiB parts matching `pdf_gtrans_cache.jsonl` (`["ur", "en"]`, 924,820 lines / 873,931 unique). |
| `ru_ar_cache_parts/` | Append-only ≤35 MiB parts matching `ru_ar_cache.jsonl` (`["ur", "ru", "ar"]`, 873,931 unique). |
| `pdf_gtrans_cache.jsonl`, `ru_ar_cache.jsonl`, `quadlingual_cache.jsonl` | Full local caches (>100 MB, published on **GitHub Releases**, not committed directly to avoid LFS quota). |
| `bilingual_corpora/`, `quadlingual_corpora/` | Generated 18 `.AM` corpora (gitignored locally; zipped on **GitHub Releases**). |
| `finish_translation.py` | Cache loader + BOM/single-quote-safe `.AM` writer. |
| `finish_translation_multi.py` | Multi-engine browser translation pipeline (retained for reuse). |
| `make_gemini_chunks.py` | Multi-corpus task chunker + `--dry-run` coverage checker. |
| `merge_gemini_results.py` | Batch result merger. |
| `kaggle/` | Kaggle dataset metadata & public README. |
| `.github/workflows/sync_releases.yml` | Incremental CI sync to Google Drive (`rclone`) and Kaggle CLI. |
| `LEARN.md` | **Read it first** — full technical invariants & lessons. |

*(Raw Round 1–3 batch archives were removed from `HEAD` after 100% merging; full provenance lives in Git history at commit `98a105c` and earlier.)*

## Hard rules for you (Gemini)

1. **Read `LEARN.md` before any code change.**
2. **Never regenerate or rewrite** `data.AM`, `data_bilingual.AM`, `MaktabaJibreelAllBooksSearch`, or the caches unless explicitly requested.
3. **UTF-8 everywhere.** On Windows PowerShell set `[Console]::OutputEncoding = [System.Text.Encoding]::UTF8` and `$env:PYTHONIOENCODING='utf-8'`.
4. **Git:** commit + push normal changes directly. **Big files (>100 MB or large Git LFS blobs): commit only, never push** (or publish as GitHub Release assets). Never force-push. Never commit `rclone.conf`, `kaggle.json`, or `credentials.json`.
5. **Religious content care:** preserve exact fiqh terminology; never paraphrase rulings; flag uncertain entries rather than guessing.
6. **No browser automation / UI testing** without explicit permission in that turn. Leave no background processes running or temp files behind.
7. **Verify batches by content** (IDs, ranges, duplicates, script integrity, random spot-checks), never by filename.

## Useful commands

```powershell
# verify 0 remaining across all 18 corpora
python make_gemini_chunks.py --dry-run

# rebuild single caches from split repo parts
Get-Content -Encoding Byte -ReadCount 0 cache_parts\pdf_gtrans_cache_part_*.jsonl | Set-Content -Encoding Byte pdf_gtrans_cache.jsonl
Get-Content -Encoding Byte -ReadCount 0 ru_ar_cache_parts\ru_ar_cache_part_*.jsonl | Set-Content -Encoding Byte ru_ar_cache.jsonl

# verify sync state
git rev-parse HEAD origin/main
```
