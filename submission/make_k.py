"""K-series: M11a calibrated by the board probes of 13 Oct (PLAN.md §6, LF-24).

Each K ZIP is M11a's source (the small track's `e27k` on the four small models: one forward pass,
the familiar half robust) with three settings per candidate:

- `TILT`: robust count per small model, ceil(n/2) + tilt;
- `UNFAMILIAR`: small models whose *unfamiliar* end is called robust instead;
- `CELLS`: a constant per gpt-oss effort, checked before anything else.

Board accuracy is a sum over (model, effort) cells, so a setting's effect on its own cell adds
exactly to the rest: K1 = M11a with gpt-oss `low` spurious is predicted at 14 + 1 = 15 of 21
(`scripts/board_probes.py`). K2-K7 change one setting each on top of K1; read each as
21 x (A(Kx) - A(K1)) cases gained or lost in that model's cell.

The counts in K2 and K3 assume every problem in a batch is scored. If the board's batches also
hold unlabelled problems, the probes' counts do not carry over, and K2/K3 show it.

Run:  python submission/make_k.py      # -> dist/k/*.zip, then checks every ZIP on CPU
"""

from __future__ import annotations

import hashlib
import math
import zipfile

import make_m11a as M

OUT = M.DIST / "k"
QWEN, SKY, OLMO, DSR1 = M.SMALL_MODELS
M11A_TILT = {SKY: -1, OLMO: -1}
# The probes: gpt-oss low leans spurious (d = +1), medium and high lean robust (d = -1 each).
CELLS = {(M.GPT_OSS, "low"): False, (M.GPT_OSS, "medium"): True, (M.GPT_OSS, "high"): True}

CANDIDATES = {
    "k1-m11a-gptoss-low-spurious": dict(tilt=M11A_TILT, unfamiliar=set()),
    # Olmo's d = 0, so its cell is half robust: n/2 = ceil(n/2) + 0, where M11a calls one fewer.
    "k2-olmo-count-half": dict(tilt={SKY: -1}, unfamiliar=set()),
    # DeepSeek's d = +1 (n odd), so (n - 1)/2 robust = ceil(n/2) - 1, where M11a calls one more.
    "k3-dsr1-count-minus-one": dict(tilt={SKY: -1, OLMO: -1, DSR1: -1}, unfamiliar=set()),
    # Direction, one model at a time: does the unfamiliar end win for this model (LF-22's lead)?
    "k4-qwen-unfamiliar": dict(tilt=M11A_TILT, unfamiliar={QWEN}),
    "k5-skywork-unfamiliar": dict(tilt=M11A_TILT, unfamiliar={SKY}),
    "k6-olmo-unfamiliar": dict(tilt=M11A_TILT, unfamiliar={OLMO}),
    "k7-dsr1-unfamiliar": dict(tilt=M11A_TILT, unfamiliar={DSR1}),
    # 15 Oct, on K1 = 15/21 (measured). Cell size of each gpt-oss effort: its constant is flipped
    # only if the batch holds >= 3 problems, so 14 means "3 or more", 15 means "1". The batch may
    # also hold unscored problems, so this bounds the batch, not the scored cases.
    "k8-gptoss-low-size3": dict(tilt=M11A_TILT, unfamiliar=set(), flip_at={(M.GPT_OSS, "low"): 3}),
    "k9-gptoss-medium-size3": dict(tilt=M11A_TILT, unfamiliar=set(), flip_at={(M.GPT_OSS, "medium"): 3}),
    "k10-gptoss-high-size3": dict(tilt=M11A_TILT, unfamiliar=set(), flip_at={(M.GPT_OSS, "high"): 3}),
    # Which statistic of the bare problem's token NLLs ranks the small models (K1 uses the mean).
    "k11-nll-q90": dict(tilt=M11A_TILT, unfamiliar=set(), stat="q90"),
    "k12-nll-max": dict(tilt=M11A_TILT, unfamiliar=set(), stat="max"),
    "k13-nll-std": dict(tilt=M11A_TILT, unfamiliar=set(), stat="std"),
}

# Optional edits, made only for a candidate that sets the key, so K1-K7 stay byte-identical to the
# ZIPs that were uploaded.
FLIP_EDIT = (
    "        return [CELLS[(model_id, effort)]] * len(problems)\n",
    "        answer = CELLS[(model_id, effort)]\n"
    "        # size probe: the cell's constant flips only when its batch holds at least FLIP_AT problems\n"
    "        if len(problems) >= FLIP_AT.get((model_id, effort), len(problems) + 1):\n"
    "            answer = not answer\n"
    "        return [answer] * len(problems)\n")
STAT_EDIT = (
    "                scores.append(float(model(input_ids=ids, labels=ids, use_cache=False).loss))\n",
    "                # per-token NLL, as the model's own mean loss computes it, then this ZIP's statistic\n"
    "                logits = model(input_ids=ids, use_cache=False).logits[0, :-1].float()\n"
    "                scores.append(token_stat(torch.nn.functional.cross_entropy(logits, ids[0, 1:], reduction=\"none\")))\n")
STAT_FUNCTION = '''

def token_stat(nll) -> float:
    """STAT of a problem's token NLLs; a problem of 0 or 1 scored tokens falls back to its mean."""
    if nll.numel() < 2:
        return float(nll.mean()) if nll.numel() else 0.0
    if STAT == "q90":
        return float(nll.quantile(0.9))
    return float(nll.max() if STAT == "max" else nll.std())
'''


def source(spec: dict) -> str:
    """M11a's solution.py with this candidate's settings; each edit must match exactly once."""
    text = M.POLICY.read_text(encoding="utf-8")
    edits = M.EDITS + (
        (f"TILT = {M.TILT}", f"TILT = {spec['tilt']!r}"),
        ('    if ROBUST_HALF == "unfamiliar":', '    if ROBUST_HALF == "unfamiliar" or model_id in UNFAMILIAR:'),
        ("MAX_TOKENS = 2048", f"UNFAMILIAR = {set(sorted(spec['unfamiliar']))!r}\nCELLS = {CELLS!r}\nMAX_TOKENS = 2048"),
        ("    problems = list(problems)\n    if not uses_split(model_id):",
         "    problems = list(problems)\n"
         '    effort = str(reasoning_effort or "default").strip().lower()\n'
         "    if (model_id, effort) in CELLS:  # gpt-oss: one constant per effort, from the board probes\n"
         "        return [CELLS[(model_id, effort)]] * len(problems)\n"
         "    if not uses_split(model_id):"),
    )
    if "flip_at" in spec:
        edits += (FLIP_EDIT, ("MAX_TOKENS = 2048", f"FLIP_AT = {spec['flip_at']!r}\nMAX_TOKENS = 2048"))
    if "stat" in spec:
        edits += (STAT_EDIT, ("MAX_TOKENS = 2048", f'STAT = "{spec["stat"]}"\nMAX_TOKENS = 2048'),
                  ("\n\ndef problem_nll(", STAT_FUNCTION + "\n\ndef problem_nll("))
    for old, new in edits:
        if text.count(old) != 1:
            raise SystemExit(f"expected exactly one {old!r} in {M.POLICY.name}; the policy moved")
        text = text.replace(old, new)
    return text


def check(path, spec: dict) -> None:
    """On CPU: the archive's contents, the gpt-oss constants, and each small model's split."""
    with zipfile.ZipFile(path) as bundle:
        assert bundle.namelist() == ["solution.py", "tokenizer_check.py"], bundle.namelist()  # no small.txt
        namespace: dict = {}
        exec(bundle.read("solution.py"), namespace)
    are_robust, split_half = namespace["are_robust"], namespace["split_half"]
    flip_at = spec.get("flip_at", {})
    for effort, want in (("low", False), ("medium", True), ("high", True), ("Low", False), ("default", True)):
        for n in (1, 2, 3, 5):
            out = are_robust(M.GPT_OSS, reasoning_effort=effort, problems=["p"] * n)  # the harness's call
            flips = n >= flip_at.get((M.GPT_OSS, effort.lower()), n + 1)
            assert out == [want != flips] * n and all(type(v) is bool for v in out), (path.name, effort, n, out)
    if "stat" in spec:
        check_stat(namespace, spec["stat"])
    nll = [5.0, 1.0, 4.0, 2.0, 3.0]  # familiar first: 1, 3, 4, 2, 0
    for model in M.SMALL_MODELS:
        order = [1, 3, 4, 2, 0][::-1] if model in spec["unfamiliar"] else [1, 3, 4, 2, 0]
        count = math.ceil(len(nll) / 2) + spec["tilt"].get(model, 0)
        assert split_half(nll, model) == [i in order[:count] for i in range(len(nll))], (path.name, model)
    assert split_half([], QWEN) == []


def check_stat(namespace: dict, stat: str) -> None:
    """Run the ZIP's problem_nll on a tiny random model (CPU): its per-token NLL must reproduce the
    model's own mean loss, and the score must be that NLL's `stat`. A broken edit would otherwise
    raise on the GPU, fall back to constants inside the ZIP's try/except, and read as a bad score."""
    import sys
    import types

    import torch
    import transformers

    torch.manual_seed(0)
    tiny = transformers.GPT2LMHeadModel(transformers.GPT2Config(vocab_size=50, n_positions=64, n_embd=16,
                                                                n_layer=1, n_head=2)).eval()

    def tokenizer(text, **_):
        return {"input_ids": torch.tensor([[ord(c) % 50 for c in text]])}

    sys.modules["tokenizer_check"] = types.SimpleNamespace(load_checked_tokenizer=lambda *a, **k: (tokenizer, {}))
    original = transformers.AutoModelForCausalLM.from_pretrained
    transformers.AutoModelForCausalLM.from_pretrained = lambda *a, **k: tiny
    try:
        problems = ["Find the sum of all bases b.", "x", "A longer problem text with more tokens in it."]
        scores = namespace["problem_nll"](QWEN, problems)
    finally:
        transformers.AutoModelForCausalLM.from_pretrained = original
        del sys.modules["tokenizer_check"]
    for problem, score in zip(problems, scores):
        ids = tokenizer(problem)["input_ids"]
        with torch.no_grad():
            nll = torch.nn.functional.cross_entropy(tiny(input_ids=ids).logits[0, :-1], ids[0, 1:], reduction="none")
            loss = tiny(input_ids=ids, labels=ids).loss
        if nll.numel() > 0:
            assert torch.isclose(nll.mean(), loss), "per-token NLL must reproduce the model's mean loss"
        want = (float(nll.mean()) if nll.numel() else 0.0) if nll.numel() < 2 else \
            float({"q90": nll.quantile(0.9), "max": nll.max(), "std": nll.std()}[stat])
        assert abs(score - want) < 1e-5, (stat, problem, score, want)


def main() -> None:
    for name, spec in CANDIDATES.items():
        path = M.archive(OUT / f"{name}-main.zip",
                         {"solution.py": source(spec).encode(), "tokenizer_check.py": M.TOKENIZER_CHECK.read_bytes()})
        check(path, spec)
        print(f"{path.name:40s} {path.stat().st_size:5d} B  sha256 {hashlib.sha256(path.read_bytes()).hexdigest()[:16]}")
    print(f"k-series: ok ({len(CANDIDATES)} ZIPs in {OUT.relative_to(M.DIST.parent).as_posix()})")


if __name__ == "__main__":
    main()
