import argparse
import html
import json
import re
from collections import Counter
from pathlib import Path

SOURCE_ROOT = Path(r"C:\phpserver\www\Islamic-Fatwa-Corpus")
OUT_DIR = Path("gemini_fatwa_tasks")
QUAD_CACHE = Path("quadlingual_cache.jsonl")

SKIP_FOLDERS = {
    "darulifta_info_multi_darulifta",
    "maktaba_jibreel_topic_index",
    "maktaba_jibreel_fatawa_fiqh_books",
    "maktaba_jibreel_fatawa_qa",
}

ALLOWED_LANGS = {"ur", "ar", "en"}
WS_RE = re.compile(r"\s+")
TAG_RE = re.compile(r"<[^>]+>")
URL_ONLY_RE = re.compile(r"^https?://\S+$", re.IGNORECASE)
HAS_LETTER_RE = re.compile(r"[^\W\d_]", re.UNICODE)
PROSE_MUFTI_RE = re.compile(
    r"(?:https?://|www\.|no longer in existence|transformed into|learning portal|"
    r"currently a senior|is a scholar who|graduated from|passed away|"
    r"answer is provided|this fatwa|website is|please visit|for more info)",
    re.IGNORECASE,
)


def clean_text(raw):
    if raw is None:
        return ""
    s = str(raw)
    if "&" in s:
        s = html.unescape(s)
    if "<" in s and ">" in s:
        s = TAG_RE.sub(" ", s)
    s = s.replace("\ufeff", "").replace("\u200b", "").replace("\u200e", "").replace("\u200f", "")
    s = WS_RE.sub(" ", s).strip()
    return s


def is_usable_text(s):
    if not s or len(s) < 2:
        return False
    if URL_ONLY_RE.match(s):
        return False
    if not HAS_LETTER_RE.search(s):
        return False
    return True


def is_clean_mufti(s):
    if not is_usable_text(s):
        return False
    if len(s) > 85:
        return False
    if ". " in s:
        if not re.match(r"^(?:[A-Z][a-z]{0,4}\.|Dr\.|Prof\.|Ml\.|Mufti\.|Sh\.|M\.)(\s|$)", s):
            return False
        if len(re.findall(r"\.\s", s)) > 3:
            return False
    if s.count(",") >= 3 or s.count(";") >= 2:
        return False
    if PROSE_MUFTI_RE.search(s):
        return False
    return True


def load_quad_cache(path):
    cache = {}
    if not path.exists():
        return cache
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            arr = json.loads(line)
            if isinstance(arr, list) and len(arr) >= 4:
                k = clean_text(arr[0])
                if k and k not in cache:
                    cache[k] = [clean_text(x) for x in arr[:4]]
    return cache


def collect_entries(source_root, include_mj_qa=False):
    skip = set(SKIP_FOLDERS)
    if include_mj_qa:
        skip.discard("maktaba_jibreel_fatawa_qa")

    seen = {}
    dropped = Counter()
    folder_counts = Counter()

    for jsonl_path in sorted(source_root.glob("*/*_qa.jsonl")):
        folder = jsonl_path.parent.name
        if folder in skip:
            continue
        with jsonl_path.open("r", encoding="utf-8", errors="replace") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    rec = json.loads(line)
                except Exception:
                    dropped["bad_json"] += 1
                    continue
                lang = str(rec.get("language") or "").strip().lower()
                if not lang:
                    if folder == "jamia_uloom_islamia_banuri_town_karachi":
                        lang = "ur"
                    else:
                        continue
                if lang not in ALLOWED_LANGS:
                    continue

                t = clean_text(rec.get("title"))
                if t:
                    if is_usable_text(t):
                        key = ("title", t)
                        if key not in seen:
                            seen[key] = lang
                            folder_counts[folder] += 1
                    else:
                        dropped["title_unusable"] += 1

                cat_vals = []
                c = rec.get("category")
                if isinstance(c, str):
                    cat_vals.append(c)
                if folder != "seekersguidance_answers":
                    cp = rec.get("category_path")
                    if isinstance(cp, list):
                        cat_vals.extend(x for x in cp if isinstance(x, str))
                cats = rec.get("categories")
                if isinstance(cats, list):
                    cat_vals.extend(x for x in cats if isinstance(x, str))
                for raw_c in cat_vals:
                    cn = clean_text(raw_c)
                    if not cn:
                        continue
                    if is_usable_text(cn) and len(cn) <= 200:
                        key = ("category", cn)
                        if key not in seen:
                            seen[key] = lang
                            folder_counts[folder] += 1
                    else:
                        dropped["category_filtered"] += 1

                m = clean_text(rec.get("mufti"))
                if m:
                    if is_clean_mufti(m):
                        key = ("mufti", m)
                        if key not in seen:
                            seen[key] = lang
                            folder_counts[folder] += 1
                    else:
                        dropped["mufti_filtered"] += 1

    return seen, dropped, folder_counts


def build_chunks(num_chunks=50, dry_run=False, include_mj_qa=False):
    seen, dropped, folder_counts = collect_entries(SOURCE_ROOT, include_mj_qa=include_mj_qa)
    quad_cache = load_quad_cache(QUAD_CACHE)

    reused = []
    todo = []
    kind_order = {"mufti": 0, "category": 1, "title": 2}
    lang_order = {"ur": 0, "ar": 1, "en": 2}

    sorted_keys = sorted(seen.items(), key=lambda kv: (kind_order[kv[0][0]], lang_order[kv[1]], kv[0][1]))
    for (kind, text), lang in sorted_keys:
        if lang == "ur" and text in quad_cache:
            arr = quad_cache[text]
            reused.append({"k": kind, "l": lang, "s": text, "ur": arr[0], "en": arr[1], "ru": arr[2], "ar": arr[3]})
        else:
            todo.append({"k": kind, "l": lang, "s": text})

    by_kind_lang = Counter((r["k"], r["l"]) for r in todo)
    reused_by_kind = Counter(r["k"] for r in reused)
    total_chars = sum(len(r["s"]) for r in todo)

    print(f"quad_cache_loaded={len(quad_cache):,}")
    print(f"total_unique_clean={len(seen):,}")
    print(f"reused_from_quad_cache={len(reused):,} by_kind={dict(reused_by_kind)}")
    print(f"todo_count={len(todo):,} todo_chars={total_chars:,}")
    print(f"dropped={dict(dropped)}")
    for (k, l), cnt in sorted(by_kind_lang.items()):
        print(f"  todo {k:10s} {l:3s}: {cnt:8,d}")

    if dry_run:
        return

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for old in OUT_DIR.glob("fatwa_[0-9][0-9].json"):
        old.unlink()

    manifest = []
    for idx, row in enumerate(todo, start=1):
        manifest.append({"id": idx, "k": row["k"], "l": row["l"], "s": row["s"]})

    buckets = [[] for _ in range(num_chunks)]
    for i, row in enumerate(manifest):
        buckets[i % num_chunks].append(row)
    for b in buckets:
        b.sort(key=lambda r: r["id"])

    manifest_path = OUT_DIR / "manifest_fatwa.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    reused_path = OUT_DIR / "reused_from_quad_cache.json"
    reused_path.write_text(json.dumps(reused, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    sizes = []
    for ci, bucket in enumerate(buckets, start=1):
        out_path = OUT_DIR / f"fatwa_{ci:02d}.json"
        payload = json.dumps(bucket, ensure_ascii=False, separators=(",", ":"))
        out_path.write_text(payload, encoding="utf-8")
        sizes.append((out_path.name, len(bucket), len(payload.encode("utf-8"))))

    ids_union = set()
    dupes = 0
    for ci in range(1, num_chunks + 1):
        arr = json.loads((OUT_DIR / f"fatwa_{ci:02d}.json").read_text(encoding="utf-8"))
        for r in arr:
            rid = r["id"]
            if rid in ids_union:
                dupes += 1
            ids_union.add(rid)

    expected = set(range(1, len(manifest) + 1))
    print(f"chunks_written={num_chunks} manifest={len(manifest):,} union={len(ids_union):,} diff={len(expected ^ ids_union)} dupes={dupes}")
    print(f"manifest_mb={manifest_path.stat().st_size / 1024 / 1024:.2f} reused_mb={reused_path.stat().st_size / 1024 / 1024:.2f}")
    min_rows = min(s[1] for s in sizes)
    max_rows = max(s[1] for s in sizes)
    min_kb = min(s[2] for s in sizes) / 1024
    max_kb = max(s[2] for s in sizes) / 1024
    tot_mb = sum(s[2] for s in sizes) / 1024 / 1024
    print(f"chunk_rows={min_rows:,}-{max_rows:,} chunk_kb={min_kb:.1f}-{max_kb:.1f} chunks_total_mb={tot_mb:.2f}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--chunks", type=int, default=50)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--include-mj-qa", action="store_true")
    args = parser.parse_args()
    build_chunks(num_chunks=args.chunks, dry_run=args.dry_run, include_mj_qa=args.include_mj_qa)


if __name__ == "__main__":
    main()
