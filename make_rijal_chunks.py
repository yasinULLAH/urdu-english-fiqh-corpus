import argparse
import gzip
import json
import os
import re
from collections import Counter

DEFAULT_RIJAL_ROOT = r"C:\phpserver\www\RijalUlHadith"
DEFAULT_OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gemini_rijal_tasks")

AR_RE = re.compile(r"[\u0600-\u06FF]")
FIELD_SPLIT_RE = re.compile(
    r"(والد۔|والد-|والدہ-|بھائی بہن-|بیویاں-|بچے-|ولادت-|وفات-|بجگہ-|جگہ-|کیسے-|قیام-|کنیت-|-طبعی وفات-|-طبعی وفات)"
)
USD_RE = re.compile(r"^([^\s]+(?:\s+[^\s]+){0,5}?)\s+((?:[بدعس]\s+){1,4})(.*)$")
MULTI_SPLIT_RE = re.compile(r"[،,;/]+")


def has_ar(text):
    return bool(text and AR_RE.search(text))


def clean_text(text):
    return re.sub(r"\s+", " ", (text or "").replace("\ufeff", "")).strip()


def add_item(store, text, category):
    val = clean_text(text)
    if not has_ar(val):
        return
    if val not in store:
        store[val] = category


def collect_entries(rijal_root):
    entries = {}
    profiles_path = os.path.join(rijal_root, "rijal_ar", "profiles.json.gz")
    with gzip.open(profiles_path, "rt", encoding="utf-8") as f:
        profiles = json.load(f)["p"]

    for row in profiles:
        add_item(entries, row[1], "name")
    for row in profiles:
        add_item(entries, row[14], "full")

    for shard in range(16):
        edge_path = os.path.join(rijal_root, "rijal_ar", f"edges_{shard:02d}.json.gz")
        with gzip.open(edge_path, "rt", encoding="utf-8") as f:
            edges = json.load(f)
        for obj in edges.values():
            for role in ("t", "s"):
                for pair in obj.get(role, ()):
                    if len(pair) > 1:
                        add_item(entries, pair[1], "edge")

    for shard in range(16):
        quote_path = os.path.join(rijal_root, "rijal_ar", f"quotes_{shard:02d}.json.gz")
        with gzip.open(quote_path, "rt", encoding="utf-8") as f:
            quotes = json.load(f)
        for rows in quotes.values():
            for row in rows:
                if len(row) > 1:
                    add_item(entries, row[1], "scholar")

    for row in profiles:
        add_item(entries, row[2], "kunyah")

    for row in profiles:
        for part in MULTI_SPLIT_RE.split(row[15] or ""):
            add_item(entries, part, "laqab")

    for row in profiles:
        for part in MULTI_SPLIT_RE.split(row[3] or ""):
            add_item(entries, part, "nasab")

    for row in profiles:
        for idx in (5, 7, 9):
            for part in MULTI_SPLIT_RE.split(row[idx] or ""):
                add_item(entries, part, "place")

    data_am_path = os.path.join(rijal_root, "data.AM")
    with open(data_am_path, "r", encoding="utf-8", errors="replace") as f:
        lines = [line.strip() for line in f.read().replace("\ufeff", "").splitlines() if line.strip()]

    for raw in lines:
        structured = (".." in raw) or ("وفات-" in raw) or ("قیام-" in raw) or ("والد۔" in raw)
        if structured:
            continue
        match = USD_RE.match(raw)
        if match:
            add_item(entries, match.group(1), "am")

    sm_path = os.path.join(rijal_root, "sahih_muslim.json")
    if os.path.exists(sm_path):
        with open(sm_path, "r", encoding="utf-8") as f:
            sm = json.load(f)
        narrators = sm.get("narrators", {})
        iterable = narrators.values() if isinstance(narrators, dict) else narrators
        for item in iterable:
            if isinstance(item, list) and item:
                ar_name = item[0]
                en_name = item[1] if len(item) > 1 else ""
                if not clean_text(en_name):
                    add_item(entries, ar_name, "sm")

    ordered = sorted(entries.items(), key=lambda kv: (len(kv[0]), kv[0]))
    rows = [{"id": idx, "t": cat, "ar": text} for idx, (text, cat) in enumerate(ordered, start=1)]
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--rijal-root", default=DEFAULT_RIJAL_ROOT)
    parser.add_argument("--out-dir", default=DEFAULT_OUT_DIR)
    parser.add_argument("--chunks", type=int, default=30)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    rows = collect_entries(args.rijal_root)
    counts = Counter(r["t"] for r in rows)
    print(f"Total unique Arabic entries: {len(rows)}")
    for cat, cnt in counts.most_common():
        print(f"  {cat}: {cnt}")

    if args.dry_run:
        return

    os.makedirs(args.out_dir, exist_ok=True)

    manifest_path = os.path.join(args.out_dir, "manifest_rijal.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, separators=(",", ":"))

    total_bytes = 0
    for idx in range(args.chunks):
        chunk = rows[idx::args.chunks]
        out_path = os.path.join(args.out_dir, f"rijal_{idx + 1:02d}.json")
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(chunk, f, ensure_ascii=False, separators=(",", ":"))
        size = os.path.getsize(out_path)
        total_bytes += size
        if idx in (0, 14, args.chunks - 1):
            print(f"  rijal_{idx + 1:02d}.json: {len(chunk)} rows, {size / 1024:.1f} KB")

    print(f"Wrote {args.chunks} JSON files ({total_bytes / 1048576:.2f} MB total) to {args.out_dir}")


if __name__ == "__main__":
    main()
