"""Self-check for scripts/pipeline.py: the pieces that decide a label, then the whole chain on fake records.

Run: python scripts/test_pipeline.py
"""

from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pipeline as P  # noqa: E402


def unit() -> None:
    text = r"Let $x = 12$ and suppose Alice buys three apples whenever $f(2) > 0$. Find the remaining number of oranges."
    out = P.typos(text, "seed|0")
    assert out and out != text and "$x = 12$" in out and "$f(2) > 0$" in out and "three" in out
    assert P.typos(text, "seed|0") == out, "typos must be deterministic"
    assert P.typos(r"$\frac{1}{2}$", "s") is None, "nothing to edit"

    assert P.reply_content("<think>try \\boxed{3}", "think") == "", "unfinished thinking is no answer"
    assert P.extract_answer(P.reply_content("<think>x</think>So \\boxed{17}.", "think")) == 17
    harmony = "<|channel|>analysis<|message|>\\boxed{1}<|end|><|start|>assistant<|channel|>final<|message|>\\boxed{204}<|return|>"
    assert P.extract_answer(P.reply_content(harmony, "harmony")) == 204
    assert P.reply_content("<|channel|>analysis<|message|>\\boxed{1}", "harmony") == ""
    # gpt-oss's equation boxes read as their last side; a non-integer last side is still no answer
    assert P.extract_answer("\\boxed{13+85=98}") == 98 and P.extract_answer("So \\boxed{a+b = 507+3 = 510}.") == 510
    assert P.extract_answer("\\boxed{x = \\frac{3}{2}}") is None and P.extract_answer("\\boxed{\\dfrac{487}{3}}") is None
    assert P.extract_answer("\\boxed{n = 7}") == 7 and P.extract_answer("\\boxed{2^{10} = 1{,}024}") == 1024
    assert P.extract_answer("\\boxed{a = 3, b = 4}") is None, "several answers are not one"

    orig = "Find the sum of all bases $b > 9$ for which $17_b$ divides $97_b$."
    assert P.check_candidate("rephrase", orig, "What is the sum of every base $b>9$ with $17_b \\mid 97_b$?", 70) == ""
    assert P.check_candidate("rephrase", orig, "Find the sum of all bases $b > 8$ for which $17_b$ divides $97_b$.", 70) == "numbers"
    assert P.check_candidate("distract", orig, orig + " Bases were studied by 4 scholars.", 70) == ""
    assert P.check_candidate("distract", orig, orig + " The answer is 70.", 70) == "answer-leak"
    assert P.check_candidate("rename", orig, orig, 70) == "unchanged"

    assert P.modal([5, 5, 3, None]) == 5 and P.modal([5, 5, 3, 3]) == "tie" and P.modal([None, None, 2]) == "none"
    assert P.parse_integer("['$2$']") == 2 and P.parse_integer("5,000") == 5000 and P.parse_integer("1/2") is None


def chain() -> None:
    """problems -> panel keys -> candidate checks -> acceptance -> variant requests -> labels."""
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        P.INPUTS, P.REQUESTS, P.DERIVED, P.DATA = root / "inputs", root / "requests", root / "derived", root
        p1 = dict(problem_id="pool:1", split="pool", source="pool", text="Alice has $3$ apples and buys $4$ more. How many?",
                  answer=7, answer_source="published", priority=2, template_id="t1", template_overlaps_calibration=False)
        p2 = dict(p1, problem_id="tm2:2", split="calibration", text="Bob has $5$ pears and eats $1$. How many?",
                  answer=None, answer_source=None, priority=0, template_id="t2")
        P.write_jsonl(P.INPUTS / "problems.jsonl", [p1, p2])
        P.write_jsonl(P.INPUTS / "typos.jsonl", [dict(variant_id=f"pool:1|typos|t{k}", problem_id="pool:1", family="typos",
                                                      candidate=k, text=P.typos(p1["text"], f"pool:1|{k}")) for k in range(4)])
        records = root / "records"

        def write(name: str, reqs: list[dict], answer) -> str:
            rows = [dict({k: v for k, v in r.items() if k != "messages"}, text=f"<think>.</think>\\boxed{{{answer(r)}}}"
                         if P.MODELS[r["model_key"]]["reply"] == "think" else answer(r),
                         finish_reason="stop", completion_tokens=10, prompt_tokens=5, error=None) for r in reqs]
            P.write_jsonl(records / f"{name}.jsonl", rows)
            return str(records / f"{name}.jsonl")

        panel = [P.request("panel_originals", m, p, p["problem_id"], "original", s, p["text"] + P.SUFFIX)
                 for p in (p1, p2) for m in P.PANEL for s in range(4)]
        panel_path = write("panel", panel, lambda r: (7 if r["sample"] < 3 else 8) if r["problem_id"] == "pool:1" else 4)
        gen = [P.request("generation", "generator", p1, "pool:1|rephrase|c0", "rephrase", 0, "x"),
               P.request("generation", "generator", p1, "pool:1|rephrase|c1", "rephrase", 1, "x"),
               P.request("generation", "generator", p2, "tm2:2|domain|c0", "domain", 0, "x")]
        bodies = {"pool:1|rephrase|c0": "Alice owns $3$ apples, then buys $4$ more. How many now?",
                  "pool:1|rephrase|c1": "Alice owns $3$ apples, then buys $5$ more. How many now?",
                  "tm2:2|domain|c0": "A shop has $5$ crates and ships $1$. How many remain?"}
        gen_path = write("gen", gen, lambda r: f"<problem>\n{bodies[r['item_id']]}\n</problem>")
        P.cmd_panel_requests(type("A", (), dict(generation_records=[gen_path], panel_records=[panel_path])))
        assert json.loads((P.DERIVED / "keys.json").read_text()) == {"tm2:2": 4}
        checks = dict(zip(*[P.pd.read_parquet(P.DERIVED / "candidates.parquet")[c] for c in ("variant_id", "check")]))
        assert checks == {"pool:1|rephrase|c0": "ok", "pool:1|rephrase|c1": "numbers", "tm2:2|domain|c0": "ok"}, checks
        pv = P.read_jsonl(P.REQUESTS / "panel_variants.jsonl")
        assert len(pv) == 2 * 3 * 4
        # the tm2 variant splits one panel model 2-2, so it is not confirmed
        pv_path = write("pv", pv, lambda r: 7 if r["problem_id"] == "pool:1" else
                        (9 if r["model_key"] == "panel-glm" and r["sample"] < 2 else 4))
        P.cmd_accept(type("A", (), dict(panel_records=[pv_path])))
        variants = P.pd.read_parquet(P.DERIVED / "variants.parquet")
        assert set(variants[variants.selected].variant_id) == {"pool:1|rephrase|c0"} | {f"pool:1|typos|t{k}" for k in range(4)}

        base = [P.request("base", "qwen35-4b", p, p["problem_id"], "original", s, "x") for p in (p1, p2) for s in range(8)]
        base_path = write("base", base, lambda r: 7 if r["problem_id"] == "pool:1" and r["sample"] < 6 else 0)
        P.cmd_summary(type("A", (), dict(records=[base_path], out=str(root / "summary.csv"))))
        assert P.pd.read_csv(root / "summary.csv").set_index("model_key").loc["qwen35-4b", "accuracy"] == 6 / 16  # the tm2 problem is keyed (4) by now
        P.cmd_variant_requests(type("A", (), dict(base_records=[base_path])))
        vp = P.read_jsonl(P.REQUESTS / "variant_phase.jsonl")
        assert len(vp) == 5 * 4 and {r["problem_id"] for r in vp} == {"pool:1"}
        vp_path = write("vp", vp, lambda r: 7 if r["family"] == "typos" else 0)
        P.cmd_labels(type("A", (), dict(base_records=[base_path], variant_records=[vp_path])))
        labels = P.pd.read_parquet(P.DERIVED / "labels.parquet").set_index("problem_id")
        row = labels.loc["pool:1"]
        assert row.base_acc == 0.75 and row.rephrase_acc == 0.0 and row.typos_acc == 1.0
        assert row.max_drop == 0.75 and row.max_drop_family == "rephrase"
        assert row.families_present == 2 and row.label_official_cuts is None, "fewer than 3 families: no label"
        assert labels.loc["tm2:2"].families_present == 0 and labels.loc["tm2:2"].answer_source == "consensus"


if __name__ == "__main__":
    unit()
    chain()
    print("pipeline: ok")
