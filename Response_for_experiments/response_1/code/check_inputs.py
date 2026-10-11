"""Instruction 1 §4: row counts and sha256 of the pinned inputs against the published values.

pipeline.py writes text with Path.write_text, which emits CRLF line endings on Windows, where the
published hashes were made. So each file is hashed as written (LF, this machine) and with every
LF turned into CRLF; a CRLF match means byte-identical content up to the platform's line ending.
"""

import hashlib
import json
from pathlib import Path

DATA = Path(__file__).resolve().parents[3] / "data"
ROWS = {"inputs/problems.jsonl": 672, "inputs/typos.jsonl": 2688, "requests/smoke.jsonl": 520,
        "requests/base.jsonl": 37632, "requests/panel_originals.jsonl": 8064, "requests/generation.jsonl": 13440}
PUBLISHED = {
    "inputs/exemplars.json": "86efb90ac935bbf9faa377934baf9bc14c7fe2bd2bfbe6d2e16b3a75afa8f3ff",
    "inputs/problems.jsonl": "208792fac265167041a863cdc6779010ab3f300eebcca9f19128d13fc3a4bf96",
    "inputs/typos.jsonl": "9ad3e450cadca4d3ae954ef78ee2b44656c9582e64b6bf791dd9ecbe5217c6a8",
    "requests/base.jsonl": "a16661c5a695a8b40b1560c79b69b3587d80a8928c908e9f256ce16f405f315e",
    "requests/generation.jsonl": "a174f2fb658c3527d8862a75a6f7d3b52eccc6dadcda15c9515078ced380eae8",
    "requests/panel_originals.jsonl": "7d041bcbe014b0367092e0d96d8bc6f1e84ec8140f834426be43b311d9cb3842",
    "requests/smoke.jsonl": "e2612adb479d7173c3b9d131f7733eddd477d04a407db08746539556cfb2ad09",
}

print("| File | Rows | Expected | sha256 as written (LF) | sha256 with CRLF | Published | Match |")
print("| --- | ---: | ---: | --- | --- | --- | --- |")
manifest = json.loads((DATA / "manifest.json").read_text())
for name, published in PUBLISHED.items():
    raw = (DATA / name).read_bytes()
    lf, crlf = hashlib.sha256(raw).hexdigest(), hashlib.sha256(raw.replace(b"\n", b"\r\n")).hexdigest()
    assert manifest[name] == lf
    rows = sum(1 for line in raw.splitlines() if line.strip()) if name.endswith(".jsonl") else "-"
    match = "LF" if lf == published else ("CRLF" if crlf == published else "**no**")
    print(f"| `{name}` | {rows} | {ROWS.get(name, '-')} | `{lf}` | `{crlf}` | `{published}` | {match} |")
