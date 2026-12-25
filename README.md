# 📖 Urdu–English Fiqh Corpus

![Entries](https://img.shields.io/badge/entries-221%2C900-blue)
![Source Books](https://img.shields.io/badge/source%20books-620-green)
![Format](https://img.shields.io/badge/format-UTF--8%20text-orange)
![License](https://img.shields.io/badge/license-CC%20BY%204.0-lightgrey)
![Status](https://img.shields.io/badge/status-complete-success)

A **bilingual, sentence-level Urdu–English corpus** of Islamic fiqh (jurisprudence),
built from **620 classical and contemporary Urdu Islamic books** — fatawa,
masail (rulings) and fiqh lessons — with every entry linked to its exact source
PDF page for verification.

Built as an open act of sadaqah jariyah for the benefit of the ummah: so that
English-speaking Muslims, students of knowledge, researchers and developers can
search, study and build upon the immense Urdu fiqh literature that has long been
inaccessible to non-Urdu readers.

---

## 📊 Dataset at a Glance

| Statistic | Value |
|---|---|
| Total entries | **221,900** |
| Unique translated sentences | **~199,000** |
| Source books | **620** (Urdu fiqh classics & contemporary fatawa) |
| Language pair | Urdu → English |
| Domain | Fiqh, fatawa, masail, Islamic rulings |
| Format | UTF-8 plain text, one entry per line |
| Translation pipeline | Multi-engine browser automation + Gemini-assisted batches |
| Completeness | 100% — zero untranslated entries |

### Representative Source Books

- **Qamoos-ul-Fiqah** (Vols. 2–5) — the encyclopedic fiqh dictionary
- **Fatawa Darul Uloom Deoband** — rulings from the renowned darul ifta
- **Aap Kay Masail aur Unka Hal** — practical contemporary masail
- **Kitabul Masail** — classical masail compilations
- **Tuhfa-tul-Muslimeen** — accessible fiqh lessons
- …and **614 more** books of rulings, fatawa and fiqh education

---

## 🧾 Data Format

Each line is a self-contained, hyperlinkable entry:

```html
<a href="../PDF/QATL_E_NA_HAQ.pdf#page=7">تعارف : قتل ناحق صفحہ: 7 | Introduction : Unjustified killing</a>
```

| Component | Meaning |
|---|---|
| `href="../PDF/BOOK.pdf#page=N"` | Direct link to the exact page in the source PDF (PDFs are hosted on Google Drive — see **Source PDFs** below) |
| `تعارف` | Urdu topic / sentence |
| `قتل ناحق صفحہ: 7` | Source book title + page number (Urdu) |
| `Introduction : Unjustified killing` | English translation (after the `\|` separator) |

This makes the corpus immediately usable as a **search index**: match an
English or Urdu query → jump straight to the authoritative page in the
original book.

---

## 📁 Repository Contents

| File | Description |
|---|---|
| `data_bilingual.AM` | **The deliverable** — 221,900 bilingual entries (~59 MB) |
| `data.AM` | Original Urdu-only source corpus (~45 MB) |
| `pdf_gtrans_cache.jsonl` | Sentence-level translation cache: `[urdu, english]` JSONL (~199K unique pairs) |
| `finish_translation.py` | Translation + bilingual output writer |
| `finish_translation_multi.py` | Multi-engine browser translation pipeline (Google/Bing lanes) |
| `make_gemini_chunks.py` | Builds translation task chunks + frozen id manifest |
| `merge_gemini_results.py` | Merges returned translations into the cache |
| `gemini_tasks/` | Task chunking manifest + prompt template |
| `gemini_results/` | Archived raw translation batches (provenance) |

### 🌍 Round 2 — All-Books expansion (in progress)

The same pipeline is now expanding to the **18 corpora (~2.45M records)** of
the Maktabatullah app repo at `C:\phpserver\www\MaktabaJibreelAllBooksSearch`
(all books: fiqh + aqaid, seerat, tareekh, lughat, quran, dua and more).
Round-2 Gemini task chunks are generated (844 tasks / 674,993 unique
sentences — see `gemini_tasks/ASSIGNMENT.md`); `data.AM`'s 221,900 entries
were already fully translated in round 1.

### 📚 Source PDFs

The **620 source book PDFs** referenced by every entry's
`href="../PDF/BOOK.pdf#page=N"` anchor are **not bundled in this
repository** (they are gigabytes of book scans). They are hosted in a
public Google Drive folder:

➡️ **[Source PDFs — Google Drive folder](https://drive.google.com/drive/folders/1flcauAMdiN9yY2YxU6BcgAA9fqT86zgh)**

If you download that Drive folder as a sibling `PDF/` directory next to
the corpus files, the relative page anchors resolve directly — e.g.
opening `../PDF/QATL_E_NA_HAQ.pdf#page=7` jumps to the exact page an
entry was taken from.

---

## 🔧 How It Was Built

A fully resumable, multi-channel pipeline — no single point of failure:

1. **Anchor parsing** — every line of the source corpus is decomposed into
   translatable topic/book segments keyed to their PDF page anchors.
2. **Deduplication** — 221,900 lines collapse to ~199K unique sentences via
   text-keyed caching.
3. **Multi-engine translation** — parallel real-browser lanes (Google
   Translate ×2 + Bing) using marker-based (`@@id@@`) batch alignment, with
   stall watchdogs and crash-resume.
4. **Gemini-assisted batches** — large sentence batches reviewed/translated
   via Gemini for terminology quality (fiqh terms preserved: *Tawatur,
   Diyat, Qisas, Tayammum, Dar al-Islam*…).
5. **Merging & verification** — every batch verified for id completeness
   before merging; zero-gap coverage enforced.
6. **Final assembly** — translations re-attached to their original anchors,
   producing the bilingual deliverable.

---

## 🎯 Intended Use

- 🔍 **Islamic knowledge search engines** — English-language search over Urdu fiqh literature
- 🤖 **Chatbots & RAG systems** — retrieval corpus for Islamic Q&A assistants
- 📚 **Study aids** — quickly locate rulings/topics across 620 books
- 🔬 **NLP research** — Urdu–English parallel sentence pairs in a specialized religious domain

## ⚠️ Disclaimer

The English translations were produced by an automated multi-engine pipeline
with terminology care, but **machine translation is not infallible**. For
issuing or acting upon **fatwa**, always refer to the original Urdu source
(via the linked PDF page) and consult qualified scholars. This corpus is a
study and search aid — not a substitute for scholarship.

---

## 🤲 A Request

If this corpus benefits you, your project or your community, please remember
**Yasin Ullah** and his family in your duas. May Allah accept this effort,
make it a means of guidance for the ummah, and grant the best of both worlds
to everyone who contributed to it — ameen.

## 📄 License

This dataset is released under **[Creative Commons Attribution 4.0 International (CC-BY 4.0)](LICENSE)**.
You are free to use, share and adapt it for any purpose — including
commercially — provided you give appropriate credit.
