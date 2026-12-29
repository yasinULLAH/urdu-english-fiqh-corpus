# 📖 Urdu–English–Roman Urdu–Arabic Islamic Knowledge Corpus

![Total Entries](https://img.shields.io/badge/corpus%20entries-2%2C447%2C872-blue)
![Unique Translations](https://img.shields.io/badge/unique%204--lang%20entries-873%2C931-green)
![Languages](https://img.shields.io/badge/languages-UR%20%C2%B7%20EN%20%C2%B7%20Roman%20UR%20%C2%B7%20AR-orange)
![Corpora](https://img.shields.io/badge/corpora-18-teal)
![License](https://img.shields.io/badge/license-CC%20BY%204.0-lightgrey)
![Status](https://img.shields.io/badge/status-complete-success)

A **public, four-language (Urdu · English · Roman Urdu · Arabic)** sentence-level dataset of classical and contemporary Islamic scholarship — **2,447,872 entries** across **18 corpora** and **873,931 unique verified entries** — with every corpus line linked back to its source PDF page or reference URL for verification.

Released openly as *sadaqah jariyah* for the benefit of the ummah by **Yasin Ullah**, under **CC-BY 4.0**.

---

## 🌟 Why This Dataset Exists

For centuries, immense treasures of Urdu Islamic scholarship — *fiqh* (jurisprudence), *fatawa*, *aqaid* (creed), *sirah*, *tareekh* (history), Quranic studies, *duas*, and classical dictionaries — have remained inaccessible to hundreds of millions of readers who do not read Urdu script.

This project bridges that barrier by pairing every original Urdu entry with:
- **English** — clear, accurate translation preserving classical *fiqh* terminology
- **Roman Urdu** — natural, ASCII-only transliteration so non-script readers can read and search Urdu directly
- **Arabic (`الفصحى`)** — accurate classical/Modern Standard Arabic preserving authentic Quranic verses, Hadith headings, and jurisprudential terms

Every single entry stays linked to its authoritative original Urdu source.

---

## 📅 When It Was Built

| Milestone | Scope | Status |
|---|---|---|
| **Round 1 — Fiqh Corpus** | 221,900 bilingual Urdu–English entries across 620 classical & contemporary fiqh books (`data.AM` / `data_bilingual.AM`) | ✅ Complete (0 missing) |
| **Round 2 — All-Books English Expansion** | Expanded across all 18 MaktabaJibreel corpora (**2,447,872** lines, **674,993** new unique Urdu→English entries) | ✅ Complete — Dec 2026 (0 missing) |
| **Round 3 — Roman Urdu + Arabic Expansion** | Added faithful Roman Urdu transliteration + classical Arabic translation to all **873,931** unique entries | ✅ Complete — Dec 2026 (0 missing) |
| **Round 4 — Rijal ul Hadith English Names** | Exact scholarly English transliteration (plain ASCII, names only) for **68,909** unique Arabic narrator, lineage, kunyah, laqab, nasab, place, edge, scholar & `data.AM` USD entries; integrated into `RijalUlHadith` | ✅ Complete — Dec 2026 (0 missing; published as `rijal_names_en_68909.zip` on `quadlingual-complete`) |
| **Round 5 — Islamic Fatwa Corpus Metadata** | Quadlingual (`ur`, `en`, `ru`, `ar`) metadata across **38** Sunni web fatwa institutions (**542,711** unique clean entries: `1,881` muftis, `4,796` categories, `536,034` titles — `540,053` new + `2,658` reused); integrated as sharded `meta_i18n/*.json.gz` into `Islamic-Fatwa-Corpus` | ✅ Complete — Dec 2026 (0 missing; published as `fatwa_meta_quadlingual_542711.zip` on `fatwa-meta-r5`) |

---

## 📊 Dataset at a Glance

| Statistic | Value |
|---|---|
| Total corpus lines (18 `.AM` files) | **2,447,872** |
| Anchored entries | **2,446,729** |
| Translated entries | **2,426,665** *(remainder are non-Urdu/English/numeric lines)* |
| Unique 4-language tuples (`ur, en, ru, ar`) | **873,931** (`0` missing) |
| Languages | Urdu · English · Roman Urdu · Arabic |
| Round 1 fiqh books | **620** (Qamoos-ul-Fiqah, Fatawa Darul Uloom Deoband, Aap Kay Masail, Kitabul Masail, Tuhfa-tul-Muslimeen & 614+ more) |
| Round 2–3 all-books corpora | **18** (`data`, `dataRef`, `All`, `deoband`, `jtr`, `aqaid`, `arabi`, `Aslah`, `dNizami`, `dua`, `funoon`, `khatmeNabuwat`, `lughat`, `quran`, `rasail`, `seerat`, `tareekh`, `zuban`) |
| Format | UTF-8 JSONL caches + hyperlinkable `.AM` anchor files |
| License | **CC-BY 4.0** |

---

## 📍 Where Everything Lives

| Resource | Location |
|---|---|
| **GitHub Repository** (scripts, docs, split ≤35 MiB cache parts) | https://github.com/yasinULLAH/urdu-english-fiqh-corpus |
| **GitHub Releases** (full master caches & zipped 18-corpus bundles) | https://github.com/yasinULLAH/urdu-english-fiqh-corpus/releases |
| **Kaggle Dataset** (auto-synced incrementally via GitHub Actions) | https://www.kaggle.com/datasets/yasinullah/urdu-english-arabic-roman-urdu-islamic-corpus |
| **Source PDFs** (620 fiqh book scans on Google Drive) | https://drive.google.com/drive/folders/1flcauAMdiN9yY2YxU6BcgAA9fqT86zgh |
| **Google Drive Mirror** (auto-synced incrementally via `rclone` GitHub Action) | `gdrive:urdu-english-fiqh-corpus/` |

Downloading the source PDFs Drive folder as a sibling `PDF/` directory makes every relative `../PDF/BOOK.pdf#page=N` anchor jump directly to the exact scanned page.

---

## 🧾 Data Formats

### 1. Bilingual `.AM` Entry
```html
<a href="../PDF/QATL_E_NA_HAQ.pdf#page=7">تعارف : قتل ناحق صفحہ: 7 | Introduction : Unjustified killing</a>
```

### 2. Quadlingual `.AM` Entry (`ur | en | ru | ar`)
```html
<a href="../PDF/QATL_E_NA_HAQ.pdf#page=7">تعارف : قتل ناحق صفحہ: 7 | Introduction : Unjustified killing | Taaruf : Qatl-e-Nahaq | مقدمة : القتل بغير حق</a>
```

### 3. JSONL Translation Caches
- **`quadlingual_cache.jsonl`** (master, 873,931 unique rows — Release asset):
  ```json
  ["وضو کا طریقہ", "Method of ablution", "Wuzu ka tariqa", "كيفية الوضوء"]
  ```
- **`ru_ar_cache.jsonl`** (873,931 unique rows — Release asset & `ru_ar_cache_parts/`):
  ```json
  ["وضو کا طریقہ", "Wuzu ka tariqa", "كيفية الوضوء"]
  ```
- **`pdf_gtrans_cache.jsonl`** (924,820 lines, 873,931 unique keys — Release asset & `cache_parts/`):
  ```json
  ["وضو کا طریقہ", "Method of ablution"]
  ```

### Rebuilding Full Caches from Split Parts (GitHub Repo)
To stay under GitHub's 100 MB file limit without burning Git LFS quota, the repo stores append-only ≤35 MiB parts:
```powershell
Get-Content -Encoding Byte -ReadCount 0 cache_parts\pdf_gtrans_cache_part_*.jsonl | Set-Content -Encoding Byte pdf_gtrans_cache.jsonl
Get-Content -Encoding Byte -ReadCount 0 ru_ar_cache_parts\ru_ar_cache_part_*.jsonl | Set-Content -Encoding Byte ru_ar_cache.jsonl
```
On Linux/macOS:
```bash
cat cache_parts/pdf_gtrans_cache_part_*.jsonl > pdf_gtrans_cache.jsonl
cat ru_ar_cache_parts/ru_ar_cache_part_*.jsonl > ru_ar_cache.jsonl
```

---

## 📁 Repository Structure

| Path | Description |
|---|---|
| `data_bilingual.AM` | Original Round 1 deliverable — 221,900 bilingual fiqh entries (~59 MB, read-only) |
| `data.AM` | Original Round 1 Urdu source corpus (~45 MB, read-only) |
| `cache_parts/` | Append-only ≤35 MiB parts matching `pdf_gtrans_cache.jsonl` byte-for-byte (`873,931` unique) |
| `ru_ar_cache_parts/` | Append-only ≤35 MiB parts matching `ru_ar_cache.jsonl` byte-for-byte (`873,931` unique) |
| `finish_translation.py` | Cache loader + BOM/single-quote-safe `.AM` writer |
| `finish_translation_multi.py` | Multi-engine browser translation pipeline (retained for reuse) |
| `make_gemini_chunks.py` | Multi-corpus task chunker + `--dry-run` coverage checker |
| `make_fatwa_chunks.py` | Round 5 `Islamic-Fatwa-Corpus` metadata 50-file JSON chunker (reads `Islamic-Fatwa-Corpus` read-only) |
| `merge_fatwa_results.py` | Round 5 validator/merger writing immutable `≤18.5 MiB` parts under `gemini_fatwa_tasks/parts/` |
| `merge_gemini_results.py` | Batch result merger |
| `gemini_tasks/` | Round 2 frozen manifest (`674,993` rows) & concise non-stop prompt |
| `gemini_multilang_tasks/` | Round 3 concise prompt (`PROMPT.txt` incl. max 10 sub-agents & anti-shortcut rules) & assignment notes |
| `make_rijal_chunks.py` | Round 4 read-only Rijal ul Hadith extractor & 30-file JSON chunker (`C:\phpserver\www\RijalUlHadith`) |
| `gemini_rijal_tasks/` | Round 4 frozen manifest (`68,909` rows), verified merged outputs (`rijal_names_en_all.json`, `rijal_names_en_map.json`), concise prompt & assignment notes (`rijal_01.json`–`rijal_30.json` gitignored) |
| `kaggle/` | Kaggle dataset metadata & dataset card |
| `.github/workflows/sync_releases.yml` | Incremental CI sync to Google Drive (`rclone`) and Kaggle CLI |

*(Raw batch archives from Rounds 1–3 were removed from `HEAD` after 100% merging and verification to keep clones lightweight; full provenance remains in Git history.)*

---

## 🎯 Who Benefits & How It Is Used

- 🔍 **Multilingual Islamic search engines** — query in Urdu, English, Roman Urdu, or Arabic and jump straight to the exact source page
- 🤖 **RAG systems & AI assistants** — grounded, citation-linked Islamic Q&A datasets across four languages
- 📚 **Students of knowledge & scholars** — rapidly locate rulings, fatawa, historical events, and references across hundreds of Urdu books
- 🔬 **NLP & low-resource AI research** — parallel corpora for Urdu↔English, Urdu↔Arabic, and Urdu↔Roman Urdu transliteration/translation benchmarks
- 🌍 **Global Muslim communities** — accessible scholarship for South Asian diaspora, Arab scholars, and English-speaking Muslims worldwide

---

## 🔁 Automated Incremental Sync (Google Drive & Kaggle)

The workflow [`.github/workflows/sync_releases.yml`](.github/workflows/sync_releases.yml) automatically syncs updates whenever a GitHub Release is published/edited or key files change on `main`:
- **Google Drive (`rclone copy`):** compares remote file sizes per release tag and uploads **only new or changed files**.
- **Kaggle (`kaggle datasets`):** computes a SHA-256 sync signature from the release tag, `SHA256SUMS.txt`, metadata, and docs — uploads a new Kaggle version **only when content changes**.

Required repository secrets:
- `RCLONE_CONFIG_B64` — base64-encoded `rclone.conf` (containing `gdrive:` remote)
- `KAGGLE_CREDENTIALS_B64` — base64-encoded `~/.kaggle/credentials.json`

---

## ⚠️ Disclaimer

This corpus was produced using multi-engine translation and carefully prompted LLM-assisted translation/transliteration pipelines, with strict terminology preservation and 100% ID, duplicate, script, and checksum verification. **Automated translations are never infallible.** For issuing or acting upon **fatwa**, always refer to the original Urdu source (via the linked PDF page) and consult qualified Islamic scholars. This dataset is a study, research, and search aid — not a substitute for scholarship.

---

## 🤲 A Request

If this corpus benefits you, your research, your app, or your community, please remember **Yasin Ullah** and his family in your duas. May Allah accept this effort as *sadaqah jariyah*, make it beneficial for the ummah, and grant the best of both worlds to everyone who contributed — ameen.

## 📄 License

Released under **[Creative Commons Attribution 4.0 International (CC-BY 4.0)](LICENSE)**. You are free to use, share, and adapt it for any purpose — including commercially — provided you give appropriate credit.


---

## 🤲 Dua for Acceptance | دعائے قبولیت و التجا

> **وَإِذْ يَرْفَعُ إِبْرَاهِيمُ الْقَوَاعِدَ مِنَ الْبَيْتِ وَإِسْمَاعِيلُ رَبَّنَا تَقَبَّلْ مِنَّا ۖ إِنَّكَ أَنتَ السَّمِيعُ الْعَلِيمُ**
>
> *"Wa idh yarfa'u Ibrāhīmu al-qawā'ida mina al-bayti wa Ismā'īl, Rabbanā taqabbal minnā innaka anta as-Samī'u al-'Alīm."*
>
> **English Translation:** "And [mention] when Ibrāhīm was raising the foundations of the House and Ismā'īl, [saying], 'Our Lord, accept [this] from us. Indeed, You are the Hearing, the Knowing.'" — **Surah Al-Baqarah 2:127**
>
> **اردو ترجمہ:** "اور (وہ وقت بھی یاد کرو) جب ابراہیم (علیہ السلام) اور اسماعیل (علیہ السلام) بیت اللہ کی بنیادیں اٹھا رہے تھے (اور دعا مانگ رہے تھے کہ) **اے ہمارے رب! ہم سے (یہ خدمت) قبول فرما لے، بے شک تو ہی خوب سننے والا، خوب جاننے والا ہے۔**" — **سورۃ البقرۃ ۲:۱۲۷**

**عاجزانہ التجا و دعا (Urdu):**

یا اللہ! یا ارحم الراحمین! یا اکرم الاکرمین! اے ہمارے خالق و مالک، اے بے سہاروں کے سہارے اور اے ٹوٹے دلوں کے ملجا و ماویٰ!

ہم نہایت عاجزی، انکساری، شرمندگی اور شکستہ دلی کے ساتھ تیرے درِ اقدس پر ہاتھ پھیلائے کھڑے ہیں۔ ہماری کوئی اوقات نہیں، ہماری کوئی حیثیت نہیں، نہ ہمارا علم تیرے لائق ہے اور نہ ہماری یہ ٹوٹی پھوٹی محنت تیری عظمت کے شایانِ شان ہے — اگر تیرا فضل و کرم شاملِ حال نہ ہو تو ہم کچھ بھی نہیں۔ یا اللہ! جیسے تو نے سیدنا ابراہیم اور سیدنا اسماعیل علیہما السلام کی اس دعا کو شرفِ قبولیت بخشا تھا، آج اسی سنتِ ابراہیمی کے صدقے، اپنے پیارے حبیب حضرت محمد مصطفیٰ ﷺ کے طفیل، اپنی بے پایاں رحمت سے ہماری اس ناچیز سی کوشش، اس پروجیکٹ اور اس ادنیٰ سی خدمت کو اپنی بارگاہِ عالیہ میں شرفِ قبولیت عطا فرما۔

یا اللہ! اس کام کو ہم سے **قبولِ عامہ، قبولِ تامہ اور قبولِ دائمہ** عطا فرما۔ اسے ہر قسم کے ریا، دکھاوے، عُجب، تکبر، فخر اور نفسانی آمیزش سے پاک رکھ، اور اسے صرف اور صرف اپنی خالص رضا کے لیے خالص بنا دے۔ یا اللہ! ہم سے اس کام کے دوران جو بھی کوتاہیاں، غلطیاں، لغزشیں اور کمی رہ گئی ہوں، تو اپنے عفو و درگزر سے انہیں معاف فرما اور اپنی قدرتِ کاملہ سے انہیں خیر اور نفع سے بدل دے۔

یا اللہ! اس کاوش کو قیامت تک آنے والی پوری امتِ مسلمہ کے لیے علمِ نافع، ہدایت، خیر اور برکت کا ذریعہ بنا دے۔ اسے ہمارے لیے، ہمارے والدین کے لیے، ہمارے اساتذہ، مشائخ، اہلِ خانہ، احباب اور ہر اس شخص کے لیے جس نے اس کام میں ذرہ برابر بھی حصہ لیا یا اس سے فائدہ اٹھایا، **صدقۂ جاریہ، ذخیرۂ آخرت، نجات کا سبب اور تیری رضا و جنت الفردوس میں بلندیِ درجات کا ذریعہ** بنا دے۔ یا اللہ! اس کی وجہ سے ہمیں کبھی مایوسی، تکلیف یا رسوائی نہ دکھا، بلکہ اس کے نور کو دنیا کے کونے کونے تک پہنچا دے اور مرنے کے بعد بھی ہماری قبروں میں اس کی ٹھنڈک اور روشنی پہنچاتا رہ۔

یا اللہ! ہمارے دلوں کو توڑ دے مگر اپنی یاد اور محبت سے جوڑ دے، ہمارے ہاتھوں سے صرف وہی کام لے جو تجھے پسند ہو، اور ہمارا خاتمہ ایمان، عافیت اور تیری مکمل رضا پر فرما۔ یا اللہ! تو ہی سننے والا ہے، تو ہی جاننے والا ہے، تیرے سوا ہمارا کوئی نہیں — پس تو اسے قبول فرما لے، قبول فرما لے، قبول فرما لے!

**آمِین، ثم آمِین، یا رب العالمین، برحمتک یا ارحم الراحمین۔**

**Heartfelt Arabic Supplication:**

*اللَّهُمَّ إِنَّا نَسْأَلُكَ بِذِلَّتِنَا وَعَجْزِنَا وَافْتِقَارِنَا إِلَيْكَ، وَبِاسْمِكَ الْأَعْظَمِ وَرَحْمَتِكَ الَّتِي وَسِعَتْ كُلَّ شَيْءٍ، أَنْ تَتَقَبَّلَ مِنَّا هَذَا الْعَمَلَ الْيَسِيرَ قَبُولًا عَامًّا تَامًّا دَائِمًا خَالِصًا لِوَجْهِكَ الْكَرِيمِ. اللَّهُمَّ اجْعَلْهُ عِلْمًا نَافِعًا، وَصَدَقَةً جَارِيَةً، وَذُخْرًا لَنَا وَلِوَالِدَيْنَا وَلِمَشَايِخِنَا وَلِلْمُسْلِمِينَ أَجْمَعِينَ يَوْمَ لَا يَنْفَعُ مَالٌ وَلَا بَنُونَ إِلَّا مَنْ أَتَى اللَّهَ بِقَلْبٍ سَلِيمٍ. اللَّهُمَّ طَهِّرْ نِيَّاتِنَا مِنَ الرِّيَاءِ وَالْعُجْبِ وَالسُّمْعَةِ، وَاغْفِرْ تَقْصِيرَنَا وَزَلَّاتِنَا، وَانْفَعْ بِهِ عِبَادَكَ إِلَى يَوْمِ الدِّينِ، إِنَّكَ أَنْتَ السَّمِيعُ الْعَلِيمُ. آمِينَ يَا رَبَّ الْعَالَمِينَ.*

**Humble English Dua:**

*O Allah, Most Merciful of all who show mercy, we stand before You in utter humility, helplessness, and need — fully aware that our knowledge is small, our effort is imperfect, and we have nothing worthy of Your Majesty except Your boundless grace. Just as You accepted the supplication of Prophet Ibrahim and Prophet Ismail (peace be upon them), we beg You, for the sake of Your beloved Messenger ﷺ and Your infinite mercy, to accept this humble work from us with **complete, universal, and everlasting acceptance (Qabool-e-Aama, Taama, and Daima)**.*

*Purify our intentions from every trace of showing off, pride, or self-admiration, and make it purely for Your noble Countenance. Forgive every shortcoming, mistake, and oversight in it. Make it beneficial knowledge, a source of guidance for the Ummah until the Day of Judgment, and an enduring charity (Sadaqah Jariyah), a treasure for the Hereafter, and a means of forgiveness and elevation for us, our parents, our teachers, our elders, our families, and everyone who contributed to or benefited from it. Indeed, You alone are the All-Hearing, the All-Knowing. **Ameen, thumma Ameen, Ya Rabbal Alameen.***
