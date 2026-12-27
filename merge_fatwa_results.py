import argparse
import json
import re
import zipfile
from collections import Counter
from pathlib import Path

MANIFEST_PATH = Path("gemini_fatwa_tasks/manifest_fatwa.json")
MERGED_PATH = Path("gemini_fatwa_tasks/fatwa_meta_merged.jsonl")
PARTS_DIR = Path("gemini_fatwa_tasks/parts")
RESULTS_DIRS = (Path("results"), Path("result"))
CHUNKS_DIR = Path("gemini_fatwa_tasks")
NUM_CHUNKS = 50
GROUP_SIZE = 5

AR_UR_RE = re.compile(r"[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]")
URDU_ONLY_RE = re.compile(r"[ٹڈڑںےہھپچژگکی]")
PLACEHOLDER_RE = re.compile(r"^(?:TODO|TBD|N/A|NA|NONE|NULL|UNKNOWN|PLACEHOLDER|\.\.\.|-|\?)$", re.I)
REQUIRED_KEYS = {"id", "ur", "en", "ru", "ar"}


def parse_member(raw_bytes):
    text = raw_bytes.decode("utf-8", errors="replace").strip()
    if not text:
        return [], 0
    if text[0] == "[":
        try:
            arr = json.loads(text)
            if isinstance(arr, list):
                return arr, 0
        except Exception:
            return [], 1
    rows = []
    bad = 0
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            rows.append(json.loads(line))
        except Exception:
            bad += 1
    return rows, bad


def validate_record(r, manifest):
    if not isinstance(r, dict) or set(r.keys()) != REQUIRED_KEYS:
        return None, "bad_keys"
    rid = r["id"]
    if not isinstance(rid, int) or isinstance(rid, bool) or rid not in manifest:
        return None, "unknown_id"
    vals = (
        str(r["ur"] or "").strip(),
        str(r["en"] or "").strip(),
        str(r["ru"] or "").strip(),
        str(r["ar"] or "").strip(),
    )
    if any(not v for v in vals):
        return None, "empty_field"
    if any(PLACEHOLDER_RE.match(v) for v in vals):
        return None, "placeholder"
    m = manifest[rid]
    src_val = {"ur": vals[0], "en": vals[1], "ar": vals[3]}[m["l"]]
    if src_val != m["s"]:
        return None, "src_mismatch"
    if AR_UR_RE.search(vals[2]):
        return None, "ar_ur_in_ru"
    if any(ord(ch) > 127 for ch in vals[2]):
        return None, "non_ascii_ru"
    if m["l"] != "ar" and URDU_ONLY_RE.search(vals[3]):
        return None, "urdu_in_ar"
    return (rid, vals), None


def load_existing(path, manifest):
    records = {}
    if path.exists():
        with path.open("r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                r = json.loads(line)
                parsed, err = validate_record(r, manifest)
                if err:
                    raise RuntimeError(f"existing merged row invalid: {err} {r.get('id')}")
                rid, vals = parsed
                records[rid] = vals
    elif PARTS_DIR.exists():
        for pf in sorted(PARTS_DIR.glob("fatwa_meta_*.jsonl")):
            with pf.open("r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    r = json.loads(line)
                    parsed, err = validate_record(r, manifest)
                    if err:
                        raise RuntimeError(f"existing part row invalid: {pf.name} {err} {r.get('id')}")
                    rid, vals = parsed
                    records[rid] = vals
    return records


def save_merged(path, records):
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w", encoding="utf-8", newline="\n") as f:
        for rid in sorted(records.keys()):
            ur, en, ru, ar = records[rid]
            obj = {"id": rid, "ur": ur, "en": en, "ru": ru, "ar": ar}
            f.write(json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + "\n")
    tmp.replace(path)


def save_parts(parts_dir, records):
    parts_dir.mkdir(parents=True, exist_ok=True)
    grouped = {}
    for rid in sorted(records.keys()):
        chunk_idx = ((rid - 1) % NUM_CHUNKS) + 1
        g_start = ((chunk_idx - 1) // GROUP_SIZE) * GROUP_SIZE + 1
        g_end = min(g_start + GROUP_SIZE - 1, NUM_CHUNKS)
        grouped.setdefault((g_start, g_end), []).append(rid)

    written = []
    for (g_start, g_end), ids in sorted(grouped.items()):
        pf = parts_dir / f"fatwa_meta_{g_start:02d}_{g_end:02d}.jsonl"
        lines = []
        for rid in ids:
            ur, en, ru, ar = records[rid]
            obj = {"id": rid, "ur": ur, "en": en, "ru": ru, "ar": ar}
            lines.append(json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + "\n")
        payload = "".join(lines).encode("utf-8")
        if pf.exists() and pf.read_bytes() == payload:
            continue
        tmp = pf.with_suffix(pf.suffix + ".tmp")
        tmp.write_bytes(payload)
        tmp.replace(pf)
        written.append((pf.name, len(ids), len(payload)))
    return written


def merge(clean_results=False):
    manifest_list = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    manifest = {r["id"]: r for r in manifest_list}
    records = load_existing(MERGED_PATH, manifest)
    initial_count = len(records)

    zips = []
    for d in RESULTS_DIRS:
        if d.exists():
            zips.extend(sorted(d.glob("*.zip")))
    errors = Counter()
    dupes = 0
    conflicts = 0
    added = 0
    ar_ur_en_src_ok = 0
    urdu_ar_src_ok = 0
    zip_stats = []
    clean_zips = []

    for zp in zips:
        z_valid = set()
        z_err = 0
        z_conf = 0
        with zipfile.ZipFile(zp) as zf:
            for info in zf.infolist():
                if info.is_dir() or not info.filename.lower().endswith((".json", ".jsonl")):
                    continue
                rows, bj = parse_member(zf.read(info))
                if bj:
                    errors["bad_json"] += bj
                    z_err += bj
                for r in rows:
                    parsed, err = validate_record(r, manifest)
                    if err:
                        errors[err] += 1
                        z_err += 1
                        continue
                    rid, vals = parsed
                    z_valid.add(rid)
                    if rid in records:
                        if records[rid] == vals:
                            dupes += 1
                        else:
                            conflicts += 1
                            z_conf += 1
                        continue
                    if AR_UR_RE.search(vals[1]):
                        ar_ur_en_src_ok += 1
                    if manifest[rid]["l"] == "ar" and URDU_ONLY_RE.search(vals[3]):
                        urdu_ar_src_ok += 1
                    records[rid] = vals
                    added += 1
        zip_stats.append((str(zp), len(z_valid), z_err, z_conf))
        if z_err == 0 and z_conf == 0 and len(z_valid) > 0:
            clean_zips.append(zp)

    save_merged(MERGED_PATH, records)
    parts_written = save_parts(PARTS_DIR, records)
    verified = load_existing(MERGED_PATH, manifest)
    if len(verified) != len(records):
        raise RuntimeError(f"verification count mismatch: {len(verified)} != {len(records)}")

    print(f"manifest={len(manifest):,} existing={initial_count:,} added={added:,} total_merged={len(records):,} ({len(records)*100/len(manifest):.2f}%)")
    print(f"dupes={dupes:,} conflicts={conflicts} errors={dict(errors)} ar_ur_en_verbatim={ar_ur_en_src_ok} urdu_ar_src_verbatim={urdu_ar_src_ok}")
    print(f"merged_bytes={MERGED_PATH.stat().st_size:,}")
    if parts_written:
        print("parts_updated:")
        for pname, pcnt, pbytes in parts_written:
            print(f"  {pname}: {pcnt:,} rows ({pbytes/1024/1024:.2f} MiB)")
    for name, zv, ze, zc in zip_stats:
        print(f"  zip {name}: unique_valid={zv:,} errors={ze} conflicts={zc}")

    tot_kl = Counter((r["k"], r["l"]) for r in manifest_list)
    done_kl = Counter((manifest[rid]["k"], manifest[rid]["l"]) for rid in records)
    print("\nby_kind_lang:")
    for k in sorted(tot_kl):
        d = done_kl[k]
        t = tot_kl[k]
        print(f"  {k[0]:10s} {k[1]:3s}: {d:7,d} / {t:7,d} ({d*100/t:5.1f}%) remaining={t-d:7,d}")

    chunk_files = sorted(CHUNKS_DIR.glob("fatwa_[0-9][0-9].json"))
    if chunk_files:
        print("\nby_wave:")
        for w in range(0, len(chunk_files), 10):
            group = chunk_files[w:w + 10]
            w_tot = 0
            w_done = 0
            for cp in group:
                arr = json.loads(cp.read_text(encoding="utf-8"))
                w_tot += len(arr)
                w_done += sum(1 for r in arr if r["id"] in records)
            print(f"  {group[0].stem}-{group[-1].stem}: {w_done:7,d} / {w_tot:7,d} ({w_done*100/w_tot:5.1f}%)")

    if clean_results and clean_zips:
        removed = []
        for zp in clean_zips:
            zp.unlink()
            removed.append(str(zp))
        print(f"\ncleaned_zips={len(removed)}: {removed}")
        for d in RESULTS_DIRS:
            if d.exists() and not list(d.iterdir()):
                d.rmdir()
                print(f"removed_empty_dir={d}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--clean-results", action="store_true")
    args = parser.parse_args()
    merge(clean_results=args.clean_results)


if __name__ == "__main__":
    main()
