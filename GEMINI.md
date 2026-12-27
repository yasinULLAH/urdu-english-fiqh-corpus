# GEMINI.md — Master Context, Architecture & Lessons (For Future Gemini Agents & Maintainer)

## 1. Project Identity

**Urdu–English–Roman Urdu–Arabic Islamic Knowledge Corpus** — a public,
four-language, sentence-level dataset across **18 classical and contemporary
Urdu Islamic book corpora** (**2,447,872 total lines**, **2,446,729 anchored**,
**2,426,665 translated**, **873,931 unique verified 4-language tuples**).
Every corpus line links back to its source PDF page or reference URL.
- **Maintainer:** Yasin Ullah
- **License:** CC-BY 4.0 (open *sadaqah jariyah* for the benefit of the ummah)
- **Repository:** `https://github.com/yasinULLAH/urdu-english-fiqh-corpus`
- **Kaggle Dataset:** `yasinullah/urdu-english-arabic-roman-urdu-islamic-corpus`
- **Google Drive Mirror:** `gdrive:urdu-english-fiqh-corpus/` (via `rclone`)
- **Source PDFs (620 Round 1 fiqh books):** `https://drive.google.com/drive/folders/1flcauAMdiN9yY2YxU6BcgAA9fqT86zgh`

## 2. Completion Status — ALL 5 ROUNDS 100% DONE (0 Missing)

| Round | Scope | Unique Entries | Missing | Deliverable |
|---|---|---:|---:|---|
| **Round 1** | Fiqh corpus (`data.AM` → `data_bilingual.AM`, 620 books, 221,900 lines) | ~199,000 | **0** | `data_bilingual.AM` (read-only) |
| **Round 2** | All 18 MaktabaJibreel corpora Urdu → English (2,447,872 lines) | **873,931** | **0** | `cache_parts/` + Releases `r2-complete`, `quadlingual-complete` |
| **Round 3** | All 873,931 unique entries + Roman Urdu (`ru`) + Arabic (`ar`) | **873,931** | **0** | `ru_ar_cache_parts/` + Release `quadlingual-complete` |
| **Round 4** | Rijal ul Hadith exact English name transliterations (`profiles`, `edges`, `quotes`, `data.AM` USD) | **68,909** | **0** | `gemini_rijal_tasks/rijal_names_en_*.json` + `RijalUlHadith` `rijal_ar/names_en.json.gz` (commit `16735b4`) + `rijal_names_en_68909.zip` on Release `quadlingual-complete` |
| **Round 5** | Islamic Fatwa Corpus 4-language (`ur`, `en`, `ru`, `ar`) `mufti`, `category`, and `title` metadata (38 web institutions) | **542,711** (`540,053` new + `2,658` reused) | **0** | `gemini_fatwa_tasks/parts/fatwa_meta_*.jsonl` + `Islamic-Fatwa-Corpus` `meta_i18n/*.json.gz` (`54.54 MiB`) + `fatwa_meta_quadlingual_542711.zip` (`121.09 MiB`) on Release `fatwa-meta-r5` |

**Compressed GitHub Release (`quadlingual-complete`, 1.98 GB raw → 482.84 MB total, deflate level 9):**
- `quadlingual_cache.jsonl.zip` (76.75 MB; 216.23 MB raw) — `["ur", "en", "ru", "ar"]`
- `ru_ar_cache.jsonl.zip` (58.32 MB; 164.99 MB raw) — `["ur", "ru", "ar"]`
- `pdf_gtrans_cache.jsonl.zip` (46.25 MB; 125.43 MB raw) — `["ur", "en"]` (924,820 lines / 873,931 unique)
- `bilingual_corpora_18.zip` (107.97 MB; 560.51 MB raw) — 18 Urdu+English `.AM` corpora
- `quadlingual_corpora_18.zip` (193.55 MB; 909.37 MB raw) — 18 4-language `.AM` corpora
- `SHA256SUMS.txt` — checksums for every compressed archive

## 3. Repository File Map

| Path | Role |
|---|---|
| `data_bilingual.AM`, `data.AM` | Original Round 1 fiqh deliverables (read-only). |
| `cache_parts/` | Append-only ≤35 MiB parts matching `pdf_gtrans_cache.jsonl` byte-for-byte. |
| `ru_ar_cache_parts/` | Append-only ≤35 MiB parts matching `ru_ar_cache.jsonl` byte-for-byte. |
| `pdf_gtrans_cache.jsonl`, `ru_ar_cache.jsonl`, `quadlingual_cache.jsonl` | Full local caches (>100 MB; untracked & gitignored locally, reconstructed from split parts or published compressed on **GitHub Releases** to avoid LFS quota). |
| `bilingual_corpora/`, `quadlingual_corpora/`, `release_assets/` | Generated 18 `.AM` corpora & compressed release zips (gitignored locally). |
| `finish_translation.py` | Cache loader + BOM/single-quote-safe `.AM` writer (`--output` defaults to `data_final.AM`, always pass explicitly). |
| `finish_translation_multi.py` | Multi-engine browser pipeline (retained for reuse; exclude `yandex` in batch mode; note duplicate `ui_call` shadows keyboard fallback). |
| `make_gemini_chunks.py` | Multi-corpus task chunker + `--dry-run` coverage checker (reads `C:\phpserver\www\MaktabaJibreelAllBooksSearch` read-only). |
| `make_rijal_chunks.py` | Rijal ul Hadith 30-file JSON chunker (reads `C:\phpserver\www\RijalUlHadith` read-only). |
| `make_fatwa_chunks.py` | Islamic Fatwa Corpus 50-file metadata chunker (reads `C:\phpserver\www\Islamic-Fatwa-Corpus` read-only; skips `seekersguidance` `category_path` title dupes and `islamqa.org` bio blurbs). |
| `merge_fatwa_results.py` | Round 5 validator/merger writing immutable `≤18.5 MiB` 5-chunk parts under `gemini_fatwa_tasks/parts/` and local gitignored `fatwa_meta_merged.jsonl`. |
| `merge_gemini_results.py` | Batch result merger. |
| `gemini_tasks/` | Round 2 frozen manifest (`674,993` rows) & concise non-stop prompt. |
| `gemini_multilang_tasks/` | Round 3 concise prompt (`PROMPT.txt` incl. parallel sub-agents & anti-shortcut rules) & assignment notes. |
| `gemini_rijal_tasks/` | Round 4 frozen manifest (`68,909` rows), verified merged outputs (`rijal_names_en_all.json`, `rijal_names_en_map.json`), concise prompt & assignment notes (`rijal_01.json`–`rijal_30.json` gitignored). |
| `gemini_fatwa_tasks/` | Round 5 4-language fatwa metadata: `PROMPT.txt`, `ASSIGNMENT.md`, `reused_from_quad_cache.json` (`2,658`), immutable `parts/fatwa_meta_01_05.jsonl`–`46_50.jsonl` (`540,053` rows; `fatwa_01–50.json`, `manifest_fatwa.json`, `fatwa_meta_merged.jsonl` gitignored). |
| `kaggle/` | `dataset-metadata.json` & public `README.md`. |
| `.github/workflows/sync_releases.yml` | Incremental CI sync to Google Drive (`rclone`) and Kaggle CLI. |
| `LEARN.md` | Detailed technical invariants & troubleshooting log. |

*(Raw Round 1–3 batch archives were removed from `HEAD` after 100% merging; full provenance lives in Git history at commit `98a105c` and earlier.)*

## 4. Key Technical Invariants & Lessons Learned (`/learn`)

1. **JSON array format ONLY:** caches store JSON arrays (`[ur, en]`, `[ur, ru, ar]`, `[ur, en, ru, ar]`), never dicts. Dict lines silently unpack keys instead of values.
2. **Anchor parsing variants:** `anchor_re` must be BOM-safe (`\ufeff*`) and accept both `href="..."` and `href='...'` (the 13 category corpora use single quotes; ~3,700 lines across `All`/`deoband`/`data` have leading BOM).
3. **Avoid Git LFS quota burn:** GitHub free LFS quota is 1 GB/month and every update to a large file stores a full new blob. Use **append-only ≤35 MiB parts** in Git + **maximally compressed (`.zip`, deflate level 9) GitHub Release assets** (2 GB per asset limit, zero LFS quota).
4. **Always compress before uploading:** deflate level 9 cut the full release payload from **1.98 GB → 482.84 MB** (~4.1× faster upload & download).
5. **Parallel agentic prompting (Gemini Tasks / web):** instruct Gemini to spin up **up to 10 concurrent sub-agents** (disjoint files/ranges, each writing to its own part file before merging), use large chunks (`1,500–2,000` short/medium rows, `400–600` long rows), stay silent between batches, checkpoint compact JSONL to disk, and auto-resume from missing IDs.
6. **Anti-shortcut audit on LLM outputs:** always explicitly forbid Python regex/dictionary transliterators or script hacks — and verify every returned batch by **content** (1:1 ID coverage, gaps, duplicates, text conflicts, leftover Urdu in `ru`, non-ASCII diacritics in `ru`, Arabic script in `ar`, Urdu-only letters inside `ar`, placeholder strings, and random paired spot-checks). Never trust filenames!
7. **Old MT quality caveat:** `ur` is always the primary source of truth. Round 1 MT had occasional errors (e.g. `رمی` → *"Rummy"* instead of *Rami*); Round 3 LLM translations fixed many of these in `ru` and `ar`.
8. **Incremental CI sync:** `.github/workflows/sync_releases.yml` uses `RCLONE_CONFIG_B64` (`rclone copy` checks remote size per release tag) and `KAGGLE_CREDENTIALS_B64` (Kaggle CLI 2.x OAuth `credentials.json`, compares `SYNC_STATE.txt` SHA-256 signature) so only new/changed data is ever uploaded.
9. **Local Kaggle/rclone auth paths (Windows):** `C:\Users\Yasin\.kaggle\credentials.json` (OAuth, user `yasinullah`) and `C:\Users\Yasin\AppData\Roaming\rclone\rclone.conf` (remote `gdrive:`). Rotate GitHub Secrets via `gh secret set` if tokens ever expire.
10. **Religious content care:** preserve exact *fiqh* terminology (*Wudu, Ghusl, Qisas, Diyat, Nikah, Talaq, Iddah, Zakat, Hajj, Tayammum, Waqf*); never paraphrase rulings; flag uncertain entries rather than guessing.

## 5. Hard Rules for Future Agents

1. **Read `LEARN.md` before any code change.**
2. **Never rewrite/regenerate** `data.AM`, `data_bilingual.AM`, `MaktabaJibreelAllBooksSearch`, or caches unless explicitly requested.
3. **UTF-8 everywhere** on Windows PowerShell: `[Console]::OutputEncoding = [System.Text.Encoding]::UTF8; $env:PYTHONIOENCODING='utf-8'`.
4. **Git:** normal changes (≤100 MB per file, no large LFS blobs) → commit and push directly. **Big files (>100 MB or large LFS blobs):** commit locally only (let maintainer push via GitHub Desktop) or publish as compressed **GitHub Release** assets. Never force-push. Never commit `rclone.conf`, `kaggle.json`, or `credentials.json`.
5. **No browser automation / UI testing** without explicit permission in that turn. Leave no background processes running or temp files behind.
6. **Verify pushes** with `git rev-parse HEAD origin/main` (must match; red PowerShell `NativeCommandError` lines on `git push` are harmless).
7. **Always pass `--target main` (or full 40-char SHA)** to `gh release create` (short SHAs fail with HTTP 422).

## 6. Useful Commands

```powershell
# verify 0 remaining across all 18 corpora
python make_gemini_chunks.py --dry-run

# rebuild single caches from split repo parts
Get-Content -Encoding Byte -ReadCount 0 cache_parts\pdf_gtrans_cache_part_*.jsonl | Set-Content -Encoding Byte pdf_gtrans_cache.jsonl
Get-Content -Encoding Byte -ReadCount 0 ru_ar_cache_parts\ru_ar_cache_part_*.jsonl | Set-Content -Encoding Byte ru_ar_cache.jsonl

# verify git sync
git rev-parse HEAD origin/main

# rotate CI secrets if ever expired (never commit these files)
[Convert]::ToBase64String([IO.File]::ReadAllBytes("C:\Users\Yasin\AppData\Roaming\rclone\rclone.conf")) | gh secret set RCLONE_CONFIG_B64
[Convert]::ToBase64String([IO.File]::ReadAllBytes("$env:USERPROFILE\.kaggle\credentials.json")) | gh secret set KAGGLE_CREDENTIALS_B64
```
