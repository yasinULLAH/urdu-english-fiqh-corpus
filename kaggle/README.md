# Urdu–English–Roman Urdu–Arabic Islamic Knowledge Corpus

A public, four-language (**Urdu · English · Roman Urdu · Arabic**) sentence-level dataset built from **18 classical and contemporary Urdu Islamic book corpora** — **2,447,872** total lines and **873,931** unique verified entries.

## What Is Included

All data files are maximally compressed (`.zip`, deflate level 9) for fast downloading and low bandwidth:

- `quadlingual_cache.jsonl.zip` — Master JSONL cache: `["urdu", "english", "roman_urdu", "arabic"]` (873,931 unique entries, sorted deterministically)
- `ru_ar_cache.jsonl.zip` — JSONL cache: `["urdu", "roman_urdu", "arabic"]` (873,931 unique entries)
- `pdf_gtrans_cache.jsonl.zip` — JSONL cache: `["urdu", "english"]` (924,820 lines; 873,931 unique keys)
- `bilingual_corpora_18.zip` — All 18 `.AM` anchor corpora with Urdu + English
- `quadlingual_corpora_18.zip` — All 18 `.AM` anchor corpora with Urdu + English + Roman Urdu + Arabic
- `SHA256SUMS.txt` — SHA-256 checksums for every asset

## Corpora Covered (18 Files, 2,447,872 Lines)

`data.AM`, `dataRef.AM`, `All.AM`, `deoband.AM`, `jtr.AM`, `aqaid.AM`, `arabi.AM`, `Aslah.AM`, `dNizami.AM`, `dua.AM`, `funoon.AM`, `khatmeNabuwat.AM`, `lughat.AM`, `quran.AM`, `rasail.AM`, `seerat.AM`, `tareekh.AM`, `zuban.AM`.

## Line Formats

### Bilingual `.AM`
```html
<a href="../PDF/QATL_E_NA_HAQ.pdf#page=7">تعارف : قتل ناحق صفحہ: 7 | Introduction : Unjustified killing</a>
```

### Quadlingual `.AM`
```html
<a href="../PDF/QATL_E_NA_HAQ.pdf#page=7">تعارف : قتل ناحق صفحہ: 7 | Introduction : Unjustified killing | Taaruf : Qatl-e-Nahaq | مقدمة : القتل بغير حق</a>
```

### JSONL Caches
```json
["وضو کا طریقہ", "Method of ablution", "Wuzu ka tariqa", "كيفية الوضوء"]
```

## Why, When & Where

- **Why:** Open *sadaqah jariyah* making centuries of Urdu Islamic scholarship accessible, searchable, and citation-linked for non-Urdu readers, students, scholars, and AI/NLP builders.
- **When:** Round 1 (620 fiqh books, 221,900 entries) completed earlier; Round 2 English expansion (all 18 corpora, 873,931 unique) and Round 3 Roman Urdu + Arabic expansion completed **December 2026**.
- **Where:**
  - GitHub repo: https://github.com/yasinULLAH/urdu-english-fiqh-corpus
  - GitHub Releases: https://github.com/yasinULLAH/urdu-english-fiqh-corpus/releases
  - Source PDFs (620 fiqh book scans): https://drive.google.com/drive/folders/1flcauAMdiN9yY2YxU6BcgAA9fqT86zgh

## Verification & Quality

- Exact 1:1 ID audits across every Round 2 & Round 3 batch (`0` gaps, `0` duplicates, `0` bad JSON, `0` empty strings)
- Multi-stage checks for leftover Urdu script inside Roman Urdu, ASCII readability (no diacritics breaking search), authentic Arabic script (`الفصحى`), and preservation of Quranic verses, Hadith headings, and classical fiqh terminology
- SHA-256 verification across every split cache part and release archive

## Disclaimer

Automated and LLM-assisted translations are not infallible. Never rely solely on machine translations to issue or act upon **fatwa** — always verify rulings against the linked original Urdu source PDF and consult qualified scholars.

## License

**CC-BY 4.0** — Free for research, educational, community, and commercial use with attribution to **Yasin Ullah**. Please remember him and his family in your duas.
