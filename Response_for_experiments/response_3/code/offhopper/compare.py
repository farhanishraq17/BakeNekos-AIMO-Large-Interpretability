"""Compare two nll_probe.py runs: REF (e.g. Hopper, or the bf16 cache) against TEST.

Per item (request_id, repeat 0 of each): diff = nll_test - nll_ref, passing when
|diff| <= kv_check.TOL_ABS + kv_check.TOL_REL * nll_ref (0.02 + 5%, the fp8-vs-bf16 rule grn030's
GLM passed on 13 Oct). Per set (short, long) and overall: max and mean |diff|, mean signed diff,
items passed. Greedy (short set): per prompt the length of the common prefix of the two 64-token
greedy sequences; agreement rate = sum(prefix) / sum(len(ref)), plus the share of prompts whose 64
tokens are identical and the share of positions that agree. PASS needs every item of both runs
present, error-free and within tolerance; greedy agreement is reported, not gated (two correct
kernels in bf16 can diverge at a near-tie).

  python compare.py REF.jsonl TEST.jsonl [--out cmp.json]      exit 0 PASS, 1 FAIL
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

sys.dont_write_bytecode = True
CODE = Path(__file__).resolve().parents[4] / "Response_for_experiments" / "response_1" / "code"
try:
    os.environ.setdefault("AIMO_FLEET_DIR", str(Path(__file__).resolve().parent / "fleet_unused"))
    sys.path.insert(0, str(CODE))
    import kv_check  # noqa: E402
    TOL_ABS, TOL_REL = kv_check.TOL_ABS, kv_check.TOL_REL
except Exception:  # noqa: BLE001  (kv_check's values, 13 Oct, if its imports fail on this host)
    TOL_ABS, TOL_REL = 0.02, 0.05


def load(path: str) -> dict:
    rows = {}
    for line in open(path, encoding="utf-8"):
        if line.strip():
            r = json.loads(line)
            if r.get("repeat", 0) == 0:
                rows[r["request_id"]] = r
    return rows


def prefix(a: list, b: list) -> int:
    n = 0
    for x, y in zip(a, b):
        if x != y:
            break
        n += 1
    return n


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ref")
    ap.add_argument("test")
    ap.add_argument("--out")
    args = ap.parse_args()
    ref, test = load(args.ref), load(args.test)
    items, problems = [], []
    for rid in sorted(set(ref) | set(test)):
        r, t = ref.get(rid), test.get(rid)
        if r is None or t is None:
            problems.append(f"{rid}: missing in {'ref' if r is None else 'test'}")
            continue
        if r["ids_sha256"] != t["ids_sha256"]:
            problems.append(f"{rid}: different prompt ids")
            continue
        if r.get("error") or t.get("error"):
            problems.append(f"{rid}: error ref={r.get('error')!r:.200} test={t.get('error')!r:.200}")
            continue
        d = t["nll"] - r["nll"]
        it = dict(set=r["set"], request_id=rid, nll_ref=r["nll"], nll_test=t["nll"], diff=d,
                  tol=TOL_ABS + TOL_REL * r["nll"], ok=abs(d) <= TOL_ABS + TOL_REL * r["nll"])
        if r["set"] == "short" and r.get("greedy_ids") and t.get("greedy_ids") is not None:
            g_r, g_t = r["greedy_ids"], t["greedy_ids"]
            it |= dict(greedy_prefix=prefix(g_r, g_t), greedy_len_ref=len(g_r), greedy_len_test=len(g_t),
                       greedy_identical=g_r == g_t, greedy_pos_agree=sum(x == y for x, y in zip(g_r, g_t)))
        items.append(it)

    def summary(sel: list[dict]) -> dict:
        if not sel:
            return dict(n=0)
        out = dict(n=len(sel), passed=sum(i["ok"] for i in sel),
                   max_abs_diff=max(abs(i["diff"]) for i in sel),
                   mean_abs_diff=sum(abs(i["diff"]) for i in sel) / len(sel),
                   mean_diff=sum(i["diff"] for i in sel) / len(sel),
                   mean_nll_ref=sum(i["nll_ref"] for i in sel) / len(sel),
                   mean_nll_test=sum(i["nll_test"] for i in sel) / len(sel))
        g = [i for i in sel if "greedy_prefix" in i]
        if g:
            out |= dict(greedy_prompts=len(g),
                        greedy_agreement_rate=sum(i["greedy_prefix"] for i in g) / max(1, sum(i["greedy_len_ref"] for i in g)),
                        greedy_identical_share=sum(i["greedy_identical"] for i in g) / len(g),
                        greedy_position_agreement=sum(i["greedy_pos_agree"] for i in g) / max(1, sum(i["greedy_len_ref"] for i in g)))
        return out

    res = dict(ref=str(Path(args.ref).resolve()), test=str(Path(args.test).resolve()), tol_abs=TOL_ABS,
               tol_rel=TOL_REL, overall=summary(items),
               by_set={s: summary([i for i in items if i["set"] == s]) for s in ("short", "long")},
               problems=problems, items=items)
    res["pass"] = not problems and bool(items) and all(i["ok"] for i in items)
    text = json.dumps(res, indent=1)
    if args.out:
        out = Path(args.out)
        tmp = out.with_name(f".{out.name}.{os.getpid()}.tmp")
        tmp.write_text(text + "\n")
        os.replace(tmp, out)
    brief = {k: res[k] for k in ("pass", "overall", "by_set", "problems")}
    print(json.dumps(brief, indent=1))
    for i in items:
        if not i["ok"]:
            print(f"FAIL {i['set']} {i['request_id']}: ref {i['nll_ref']:.5f} test {i['nll_test']:.5f} "
                  f"diff {i['diff']:+.5f} > tol {i['tol']:.5f}")
    sys.exit(0 if res["pass"] else 1)


if __name__ == "__main__":
    main()
