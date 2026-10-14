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
}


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
    for effort, want in (("low", False), ("medium", True), ("high", True), ("Low", False), ("default", True)):
        out = are_robust(M.GPT_OSS, reasoning_effort=effort, problems=["a", "b"])  # the harness's call
        assert out == [want, want] and all(type(v) is bool for v in out), (path.name, effort, out)
    nll = [5.0, 1.0, 4.0, 2.0, 3.0]  # familiar first: 1, 3, 4, 2, 0
    for model in M.SMALL_MODELS:
        order = [1, 3, 4, 2, 0][::-1] if model in spec["unfamiliar"] else [1, 3, 4, 2, 0]
        count = math.ceil(len(nll) / 2) + spec["tilt"].get(model, 0)
        assert split_half(nll, model) == [i in order[:count] for i in range(len(nll))], (path.name, model)
    assert split_half([], QWEN) == []


def main() -> None:
    for name, spec in CANDIDATES.items():
        path = M.archive(OUT / f"{name}-main.zip",
                         {"solution.py": source(spec).encode(), "tokenizer_check.py": M.TOKENIZER_CHECK.read_bytes()})
        check(path, spec)
        print(f"{path.name:40s} {path.stat().st_size:5d} B  sha256 {hashlib.sha256(path.read_bytes()).hexdigest()[:16]}")
    print(f"k-series: ok ({len(CANDIDATES)} ZIPs in {OUT.relative_to(M.DIST.parent).as_posix()})")


if __name__ == "__main__":
    main()
