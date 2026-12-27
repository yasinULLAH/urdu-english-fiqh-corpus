# LEARN.md — Operating Manual for Future AI Assistants

> Read this file BEFORE touching anything in this repository.
> It encodes hard-won lessons and the exact current state of the completed corpus.
> Maintainer: Yasin Ullah — repo: `urdu-english-fiqh-corpus`.

---

## 1. Current Status — ALL ROUNDS 100% COMPLETE

| Round | Scope | Unique Entries | Missing | Where |
|---|---|---:|---:|---|
| **Round 1** | Fiqh corpus (`data.AM` → `data_bilingual.AM`, 620 books, 221,900 lines) | ~199,000 | **0** | `data_bilingual.AM` (read-only) |
| **Round 2** | All 18 MaktabaJibreel corpora (**2,447,872** lines) Urdu → English | **873,931** | **0** | `cache_parts/` + Release `r2-complete` / `quadlingual-complete` |
| **Round 3** | All **873,931** unique entries + Roman Urdu (`ru`) + Arabic (`ar`) | **873,931** | **0** | `ru_ar_cache_parts/` + Release `quadlingual-complete` |
| **Round 4** | Rijal ul Hadith exact English name transliterations (`profiles`, `edges`, `quotes`, `data.AM` USD) | **68,909** | **0** | `gemini_rijal_tasks/rijal_names_en_*.json` + `RijalUlHadith` `rijal_ar/names_en.json.gz` + `rijal_names_en_68909.zip` on Release `quadlingual-complete` |
| **Round 5** | Islamic Fatwa Corpus 4-language (`ur`, `en`, `ru`, `ar`) `mufti`, `category`, and `title` metadata (38 web institutions) | **542,711** | **0** | `gemini_fatwa_tasks/parts/fatwa_meta_*.jsonl` + `Islamic-Fatwa-Corpus` `meta_i18n/*.json.gz` + `fatwa_meta_quadlingual_542711.zip` on Release `fatwa-meta-r5` |

- **Source PDFs** for Round 1 fiqh anchors (`../PDF/BOOK.pdf#page=N`) live on Google Drive:
  https://drive.google.com/drive/folders/1flcauAMdiN9yY2YxU6BcgAA9fqT86zgh
- **App repo** (`C:\phpserver\www\MaktabaJibreelAllBooksSearch`) is strictly **read-only** from this repo.
- **Raw batch archives** (`gemini_results/`, `gemini_multilang_results/`) were cleaned from `HEAD` after 100% merging and verification to keep clones small; full provenance remains in Git history (commit `98a105c` and earlier).

---

## 2. Critical Invariants — breaking these = silent corruption

### 2.1 Cache formats are JSON ARRAYS ONLY
- `pdf_gtrans_cache.jsonl`: `["urdu", "english"]` (`k, v = json.loads(line)`). Dict lines silently corrupt loading.
- `ru_ar_cache.jsonl`: `["urdu", "roman_urdu", "arabic"]`.
- `quadlingual_cache.jsonl`: `["urdu", "english", "roman_urdu", "arabic"]`.
- Full local caches (`>100 MB`: `pdf_gtrans_cache.jsonl`, `ru_ar_cache.jsonl`, `quadlingual_cache.jsonl`) are **untracked and gitignored** (avoids Git LFS quota). Their exact byte-for-byte splits live in `cache_parts/` and `ru_ar_cache_parts/` (append-only ≤35 MiB files) and full single-file downloads live on **GitHub Releases**.

### 2.2 Cache keys are PARSED text, not raw lines
Keys are extracted via `anchor_re` (BOM-safe, accepts both `href="..."` and `href='...'`), split on `' | '` and `' : '`, `html.unescape`d, and filtered to ≥2 Urdu characters.

### 2.3 Verify remaining work using the pipeline's own parser
```powershell
python make_gemini_chunks.py --dry-run
```
Expected after Round 2 completion: `+0 new` on all 18 corpora, `Remaining unique sentences (union of 18 corpora): 0`.

### 2.4 Writer default output path
`finish_translation.py` defaults to `--output data_final.AM`. Always pass explicit `--output <dest>`.

### 2.5 Duplicate lines in `pdf_gtrans_cache.jsonl` are harmless
`pdf_gtrans_cache.jsonl` has 924,820 lines / 873,931 unique keys (dedup happens at load time). Do not rewrite it unless requested.

---

## 3. Environment & Git Rules

- **Windows + PowerShell:** always set:
  ```powershell
  [Console]::OutputEncoding = [System.Text.Encoding]::UTF8
  $env:PYTHONIOENCODING='utf-8'
  ```
- **Git push rule:**
  - Normal commits (≤100 MB per file, no large LFS blobs): **commit and push directly.**
  - **Big files (>100 MB or large Git LFS blobs):** **commit locally only** — let the maintainer push via GitHub Desktop, OR publish as **GitHub Release assets** (2 GB limit per asset, zero LFS quota).
  - Never force-push or rewrite history on `main`.
- **Git LFS quota:** exhausted on free tier, so large caches are split into ≤35 MiB append-only parts (`cache_parts/`, `ru_ar_cache_parts/`) and hosted as single files on **GitHub Releases**.
- **Automated Sync (`.github/workflows/sync_releases.yml`):**
  - Incrementally mirrors repo & new/changed release assets to Google Drive (`rclone copy` using `RCLONE_CONFIG_B64`).
  - Incrementally updates Kaggle dataset `yasinullah/urdu-english-arabic-roman-urdu-islamic-corpus` only when `SYNC_STATE.txt` signature changes (using `KAGGLE_CREDENTIALS_B64`).
  - Never commit `rclone.conf`, `kaggle.json`, or `credentials.json`.

---

## 4. Behavioral Rules for AI Assistants

- **Never run browser automation / UI tests** without explicit permission in that turn.
- **Never leave background processes running** (kill servers, browsers, watchers; delete temp files).
- **Islamic content care:** preserve exact fiqh terminology (*Wudu, Ghusl, Qisas, Diyat, Nikah, Talaq, Iddah, Zakat, Hajj, Tayammum, Waqf*); never paraphrase rulings; flag uncertain entries rather than guessing.
- **Verify returned translation batches by CONTENT** (IDs, ranges, duplicates, script checks, random paired spot-checks), never by filename.
- **Anti-shortcut audit on LLM outputs:** watch for regex/scripted transliterators, leftover Urdu in Roman Urdu, missing Arabic, or copy-pasted Urdu inside Arabic.

---

## 5. Extending the Corpus in the Future

1. Add new `.AM` corpus lines (keeping `data.AM` / `data_bilingual.AM` read-only).
2. `python make_gemini_chunks.py --dry-run` → check if any new untranslated Urdu strings appeared.
3. Generate tasks, translate with content verification, append to `pdf_gtrans_cache.jsonl` + `cache_parts/` (and `ru_ar_cache.jsonl` + `ru_ar_cache_parts/` for `ru`/`ar`).
4. Rebuild `quadlingual_cache.jsonl`, `bilingual_corpora/`, `quadlingual_corpora/`, zips, and `SHA256SUMS.txt`.
5. Publish a new **GitHub Release** containing **only the new compressed `.zip` asset(s)** (no need to re-upload old corpora from your PC) — `.github/workflows/sync_releases.yml` automatically copies only new/changed assets to Google Drive and aggregates all `.zip` assets across non-prerelease releases (with merged `SHA256SUMS.txt`) into Kaggle in the cloud!

---

## 6. Known Quirks Quick-Reference

| Symptom | Cause / Fix |
|---|---|
| `EngineWorker.ui_call` shadows fallback in `finish_translation_multi.py` | Defined twice — remove the duplicate before running browser lanes |
| Yandex mangles `@@N@@` markers | Exclude `yandex` in batch mode (`--engines google,google,bing`) |
| `git push` prints red `NativeCommandError` in PowerShell | Cosmetic noise — verify with `git rev-parse HEAD origin/main` |
| `gh release create --target <short-sha>` returns HTTP 422 | Pass `--target main` or full 40-char SHA |
| GitHub warns `GH001` (>50 MB) or rejects (>100 MB) | Use `cache_parts/` / `ru_ar_cache_parts/` (≤35 MiB) + GitHub Releases |
