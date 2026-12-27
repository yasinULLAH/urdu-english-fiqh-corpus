# Round 5 — Islamic Fatwa Corpus Metadata (`ur`, `en`, `ru`, `ar`) — ✅ COMPLETE (100.00%, 0 Missing)

## Scope & Completion
- **Status:** **100.00% complete** — `540,053 / 540,053` generated entries verified (`0` missing, `0` errors, `0` conflicts) + `2,658` reused = **`542,711` unique clean 4-language entries**.
- **Stored in repo:** `gemini_fatwa_tasks/parts/fatwa_meta_01_05.jsonl` – `fatwa_meta_46_50.jsonl` (`10` immutable `17.4–18.5 MiB` parts) + `reused_from_quad_cache.json`.
- **Published:** Release **`fatwa-meta-r5`** (`fatwa_meta_quadlingual_542711.zip`, `121.09 MiB`, SHA-256 `6ee933fe7ff04640aff6cfad41f00385f76e853503671d75c0d29580211fbc29`).
- **Integrated into app:** `C:\phpserver\www\Islamic-Fatwa-Corpus\meta_i18n\{mufti,category,title_ur,title_ar,title_en}.json.gz` (`54.54 MiB` total gz) + `index.html` lazy `DecompressionStream` hydration.
- **Source (read-only):** `C:\phpserver\www\Islamic-Fatwa-Corpus` (38 web institutions in `ur`, `ar`, `en`).
- **Excluded (already derived from Maktaba Jibreel or mirror):** `darulifta_info_multi_darulifta`, `maktaba_jibreel_topic_index`, `maktaba_jibreel_fatawa_fiqh_books`, `maktaba_jibreel_fatawa_qa`.
- **Fields:** unique `mufti`, `category`, and `title` strings (HTML-unescaped, boilerplate/bio blurbs filtered, `seekersguidance_answers` title-as-category duplicates skipped).
- **Pre-reused from Round 3 cache (`reused_from_quad_cache.json`):** `2,658` exact Urdu hits (`507` categories, `2,151` titles).
- **Task payload (`manifest_fatwa.json`):** `540,053` unique entries (`29,726,859` chars).
  - `mufti`: `1,881` (`ur`: `791`, `en`: `1,087`, `ar`: `3`)
  - `category`: `4,289` (`ur`: `1,473`, `en`: `1,356`, `ar`: `1,460`)
  - `title`: `533,883` (`ur`: `199,871`, `en`: `197,480`, `ar`: `136,532`)

## Noise Filtered Automatically
- `28,081` long/prose `mufti` bio blurbs (primarily `islamqa_org_hub`).
- `seekersguidance_answers` `category_path` (article titles duplicated as categories).
- `12` unusable/non-textual titles.

## Chunk Layout (50 Balanced Files)
- Files: `fatwa_01.json` – `fatwa_50.json` (`10,801–10,802` rows / `1.22–1.24 MB` each, `61.74 MB` total).
- Suggested upload waves (10 files per Gemini session, 10 concurrent sub-agents):
  - Wave 1: `fatwa_01.json` – `fatwa_10.json` (`108,020` rows)
  - Wave 2: `fatwa_11.json` – `fatwa_20.json` (`108,020` rows)
  - Wave 3: `fatwa_21.json` – `fatwa_30.json` (`108,010` rows)
  - Wave 4: `fatwa_31.json` – `fatwa_40.json` (`108,003` rows)
  - Wave 5: `fatwa_41.json` – `fatwa_50.json` (`108,000` rows)
- Regenerate deterministically anytime with:
  ```powershell
  python make_fatwa_chunks.py --chunks 50
  ```

## How to Run Each Wave
1. Attach `PROMPT.txt` (paste as the instruction) + one wave of 10 `fatwa_XX.json` files.
2. Output archive returned: `fatwa_meta_quadlingual.zip` containing `output_fatwa_XX.json` files (`[{"id": 1, "ur": "...", "en": "...", "ru": "...", "ar": "..."}]`).
3. Save returned zips to a local folder (e.g. `results/`) for full content verification, anti-shortcut audit, merge with `reused_from_quad_cache.json`, and integration into `Islamic-Fatwa-Corpus`.

## Verification Checklist on Returned Batches
- Exact 1:1 `"id"` coverage (`540,053` IDs total, `0` missing, `0` duplicate, `0` unknown).
- Exact preservation of source `"s"` in the matching language key (`ur`, `ar`, or `en`).
- `0` empty strings across `ur`, `en`, `ru`, `ar`.
- `0` Arabic/Urdu script characters in `en` or `ru`.
- `0` non-ASCII diacritics in `ru`.
- `0` Urdu-only letters (`ٹڈڑںےہھپچژگکی`) in `ar`.
- `0` placeholder strings or script-generated shortcuts.
