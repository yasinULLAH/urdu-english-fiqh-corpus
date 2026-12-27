# Rijal ul Hadith — English Name Transliteration (30 Balanced JSON Files)

Source (read-only): `C:\phpserver\www\RijalUlHadith`
- `rijal_ar/profiles.json.gz` (34,109 profiles: `name_short`, `name_full`, `kunyah`, atomic `laqab`, atomic `nasab`, atomic `residence`/`country`/`travel`)
- `rijal_ar/edges_*.json.gz` (`related_name` additions)
- `rijal_ar/quotes_*.json.gz` (`scholar_name` additions)
- `data.AM` (Arabic-only USD narrator names with no existing English)

All 30 files (`rijal_01.json` – `rijal_30.json`) are balanced via deterministic round-robin striding over length-sorted unique entries (`rows[k::30]`).

## Split Across 3 Instances (10 Files Each)

| Instance | Assigned Files |
|---|---|
| **Instance 1** | `rijal_01.json` – `rijal_10.json` |
| **Instance 2** | `rijal_11.json` – `rijal_20.json` |
| **Instance 3** | `rijal_21.json` – `rijal_30.json` |

## Workflow

1. Upload the 10 assigned `rijal_XX.json` files to the session.
2. Paste the full contents of `PROMPT.txt`.
3. On any timeout/restart, re-attach partial checkpoints/outputs and instruct to resume from missing IDs until errors = 0.
4. Collect verified `rijal_names_en.zip` archives containing `output_rijal_01.json` – `output_rijal_30.json`.

## Rebuild / Check

```powershell
python make_rijal_chunks.py --dry-run
```
