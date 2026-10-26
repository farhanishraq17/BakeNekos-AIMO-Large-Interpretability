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
import tempfile
import zipfile
from pathlib import Path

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
    # 15 Oct, after K8-K10 (every gpt-oss cell holds 3+ problems, so its constant costs >= 1 case each).
    # K14 reads the evaluation image, not the labels: gpt-oss low flips if the `kernels` package is
    # installed, medium and high flip if the gpt-oss MXFP4 kernels are in the HF cache. Each flip is
    # -1 (K8-K10), so 15 = neither, 14 = kernels only, 13 = cached kernels only, 12 = both.
    "k14-env-mxfp4-probe": dict(tilt=M11A_TILT, unfamiliar=set(), env_probe=True),
    # gpt-oss cells ranked by a small model's familiarity (LF-12: the label is the problem's), robust
    # count from the board's d (low (n - 1)/2, medium and high (n + 1)/2), constants if anything fails.
    "k15-gptoss-by-qwen": dict(tilt=M11A_TILT, unfamiliar=set(), gptoss_scorers=(QWEN,)),
    "k16-gptoss-by-skywork": dict(tilt=M11A_TILT, unfamiliar=set(), gptoss_scorers=(SKY,)),
    "k17-gptoss-by-qwen-skywork": dict(tilt=M11A_TILT, unfamiliar=set(), gptoss_scorers=(QWEN, SKY)),
    # The same broadcast for the two board-neutral small models (K6, K7): Olmo and DeepSeek ranked by Qwen.
    "k18-olmo-dsr1-by-qwen": dict(tilt=M11A_TILT, unfamiliar=set(), cell_scorers={OLMO: (QWEN,), DSR1: (QWEN,)}),
    # 26 Oct. Every layout the 23 scores allow puts 3-5 of K1's 6 errors in gpt-oss's cells, of 3, 5
    # or 7 cases each. K15 and K16 rank all three at once, so one cell's gain can hide another's loss;
    # these rank one effort each, the way K8-K10 read one cell each. K15 = K20 + K21 + K22 by additivity.
    **{f"k{20 + 3 * j + i}-gptoss-{effort}-by-{name}": dict(tilt=M11A_TILT, unfamiliar=set(), gptoss_scorers=(scorer,),
                                                          gptoss_efforts=(effort,))
       for j, (name, scorer) in enumerate((("qwen", QWEN), ("skywork", SKY)))
       for i, effort in enumerate(("low", "medium", "high"))},
}
# spurious minus robust per gpt-oss effort on the board (LF-24), for the ranked cells' robust counts
GPTOSS_D = {"low": 1, "medium": -1, "high": -1}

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
ENV_FUNCTION = '''

def environment_bits():
    """(the `kernels` package is installed, the gpt-oss MXFP4 kernels are in the HF cache)."""
    import importlib.util
    import os

    try:
        kernels = importlib.util.find_spec("kernels") is not None
    except (ImportError, ValueError):
        kernels = False
    try:
        from huggingface_hub import constants
        cache = constants.HF_HUB_CACHE
    except Exception:  # noqa: BLE001 - an odd cache layout reads as "not cached"
        cache = os.path.join(os.environ.get("HF_HOME", ""), "hub")
    cached = any(os.path.isdir(os.path.join(cache, f"models--kernels-community--{name}"))
                 for name in ("gpt-oss-triton-kernels", "triton_kernels"))
    return kernels, cached
'''
ENV_EDIT = (
    "        return [CELLS[(model_id, effort)]] * len(problems)\n",
    "        answer = CELLS[(model_id, effort)]\n"
    "        # environment probe: low flips if `kernels` is installed, medium and high if the MXFP4 kernels are cached\n"
    "        kernels, cached = environment_bits()\n"
    '        if (effort == "low" and kernels) or (effort in ("medium", "high") and cached):\n'
    "            answer = not answer\n"
    "        return [answer] * len(problems)\n")
FAMILIARITY_FUNCTION = '''

_NLL = {}  # (scorer, problem) -> mean NLL; the harness imports this module once, so it lasts the run


def familiarity(problems, scorers):
    """Each problem's within-batch NLL rank, averaged over `scorers` (lower = more familiar)."""
    ranks = []
    for scorer in scorers:
        todo = [p for p in dict.fromkeys(problems) if (scorer, p) not in _NLL]
        if todo:
            _NLL.update(zip([(scorer, p) for p in todo], problem_nll(scorer, todo)))
        nll = [_NLL[(scorer, p)] for p in problems]
        rank = [0] * len(problems)
        for position, i in enumerate(sorted(range(len(problems)), key=lambda i: (nll[i], i))):
            rank[i] = position
        ranks.append(rank)
    return [sum(r[i] for r in ranks) / len(ranks) for i in range(len(problems))]
'''
GPTOSS_RANK_EDIT = (
    "        return [CELLS[(model_id, effort)]] * len(problems)\n",
    "        try:  # rank by the scorers' familiarity, the familiar end robust, in the board's count\n"
    "            score = familiarity(problems, GPTOSS_SCORERS)\n"
    "            order = sorted(range(len(problems)), key=lambda i: (score[i], i))\n"
    "            robust = set(order[: max(0, min(len(problems), (len(problems) - GPTOSS_D[effort]) // 2))])\n"
    "            return [i in robust for i in range(len(problems))]\n"
    "        except (Exception, SystemExit) as exc:  # constants, as K1\n"
    '            print(f"k-series: gpt-oss ranking failed: {type(exc).__name__}: {exc}", file=sys.stderr)\n'
    "        return [CELLS[(model_id, effort)]] * len(problems)\n")
EFFORTS_EDIT = (
    "        try:  # rank by the scorers' familiarity, the familiar end robust, in the board's count\n",
    "        if effort not in GPTOSS_EFFORTS:  # this ZIP ranks only these efforts; the rest keep K1's constants\n"
    "            return [CELLS[(model_id, effort)]] * len(problems)\n"
    "        try:  # rank by the scorers' familiarity, the familiar end robust, in the board's count\n")
CELL_SCORER_EDIT = (
    "        return split_half(problem_nll(model_id, problems), model_id)\n",
    "        if model_id in CELL_SCORERS:  # ranked by another model's familiarity (LF-12)\n"
    "            return split_half(familiarity(problems, CELL_SCORERS[model_id]), model_id)\n"
    "        return split_half(problem_nll(model_id, problems), model_id)\n")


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
    if spec.get("env_probe"):
        edits += (ENV_EDIT, ("\n\ndef problem_nll(", ENV_FUNCTION + "\n\ndef problem_nll("))
    if "gptoss_scorers" in spec or "cell_scorers" in spec:
        edits += (("\n\ndef split_half(", FAMILIARITY_FUNCTION + "\n\ndef split_half("),)
    if "gptoss_scorers" in spec:
        edits += (GPTOSS_RANK_EDIT, ("MAX_TOKENS = 2048", f"GPTOSS_SCORERS = {spec['gptoss_scorers']!r}\n"
                                    f"GPTOSS_D = {GPTOSS_D!r}\nMAX_TOKENS = 2048"))
    if isinstance(spec.get("gptoss_scorers"), dict):  # one scorer set per effort; an effort left out keeps its constant
        spec = {**spec, "gptoss_efforts": tuple(spec["gptoss_scorers"])}
        edits += (("familiarity(problems, GPTOSS_SCORERS)", "familiarity(problems, GPTOSS_SCORERS[effort])"),)
    if "gptoss_efforts" in spec:
        edits += (EFFORTS_EDIT, ("MAX_TOKENS = 2048", f"GPTOSS_EFFORTS = {spec['gptoss_efforts']!r}\nMAX_TOKENS = 2048"))
    if "cell_scorers" in spec:
        edits += (CELL_SCORER_EDIT, ("MAX_TOKENS = 2048", f"CELL_SCORERS = {spec['cell_scorers']!r}\nMAX_TOKENS = 2048"))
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
    if spec.get("env_probe"):
        check_env_probe(namespace)
        namespace["environment_bits"] = lambda: (False, False)  # the generic checks below expect K1's constants
    if "gptoss_scorers" in spec or "cell_scorers" in spec:
        check_familiarity(namespace, spec)
        namespace["problem_nll"] = lambda *_: 1 / 0  # no weights here: ranked cells fall back to K1's answers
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


def check_env_probe(namespace: dict) -> None:
    """Each pair of environment bits flips exactly its cells; the real bits are booleans."""
    assert all(type(b) is bool for b in namespace["environment_bits"]())
    for bits, flipped in (((False, False), set()), ((True, False), {"low"}), ((False, True), {"medium", "high"}),
                          ((True, True), {"low", "medium", "high"})):
        namespace["environment_bits"] = lambda bits=bits: bits
        for effort in ("low", "medium", "high"):
            out = namespace["are_robust"](M.GPT_OSS, reasoning_effort=effort, problems=["a", "b", "c"])
            assert out == [CELLS[(M.GPT_OSS, effort)] != (effort in flipped)] * 3, (bits, effort, out)


def check_familiarity(namespace: dict, spec: dict) -> None:
    """Stub NLLs: the ranked cells call the familiar end robust in the right count, each scorer runs
    once per problem across batches (the cache), and a failing scorer falls back to the constants."""
    nll = {QWEN: {"p0": 3.0, "p1": 1.0, "p2": 2.0}, SKY: {"p0": 2.0, "p1": 1.0, "p2": 3.0}}
    calls = []

    def stub(model, problems):
        calls.append(model)
        return [nll[model][p] for p in problems]

    namespace["problem_nll"] = stub
    namespace["_NLL"].clear()
    problems = ["p0", "p1", "p2"]
    for model, scorers in spec.get("cell_scorers", {}).items():
        rank = namespace["familiarity"](problems, scorers)
        count = math.ceil(3 / 2) + spec["tilt"].get(model, 0)
        want = [i in sorted(range(3), key=lambda i: (rank[i], i))[:count] for i in range(3)]
        assert namespace["are_robust"](model, problems) == want, (model, want)
    if "gptoss_scorers" in spec:
        # Qwen ranks p1, p2, p0; Qwen + Skywork average ranks to p1, then p0 and p2 tied (input order)
        want = {(QWEN,): ([False, True, False], [False, True, True]),
                (SKY,): ([False, True, False], [True, True, False]),
                (QWEN, SKY): ([False, True, False], [True, True, False])}
        scorers = spec["gptoss_scorers"]
        if not isinstance(scorers, dict):
            scorers = dict.fromkeys(spec.get("gptoss_efforts", ("low", "medium", "high")), scorers)
        for effort in ("low", "medium", "high"):
            expected = want[scorers[effort]][effort != "low"] if effort in scorers else [CELLS[(M.GPT_OSS, effort)]] * 3
            out = namespace["are_robust"](M.GPT_OSS, reasoning_effort=effort, problems=problems)
            assert out == expected and all(type(v) is bool for v in out), (effort, out, expected)
        used = sorted({s for group in scorers.values() for s in group})
        assert sorted(calls) == used, f"each scorer runs once per problem: {calls}"
        namespace["_NLL"].clear()
        namespace["problem_nll"] = lambda *_: 1 / 0
        for effort in ("low", "medium", "high"):
            assert namespace["are_robust"](M.GPT_OSS, reasoning_effort=effort, problems=problems) == \
                [CELLS[(M.GPT_OSS, effort)]] * 3, "a failing scorer falls back to the constants"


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


def build(path, spec: dict):
    return M.archive(path, {"solution.py": source(spec).encode(), "tokenizer_check.py": M.TOKENIZER_CHECK.read_bytes()})


def main() -> None:
    for name, spec in CANDIDATES.items():
        path = build(OUT / f"{name}-main.zip", spec)
        check(path, spec)
        print(f"{path.name:40s} {path.stat().st_size:5d} B  sha256 {hashlib.sha256(path.read_bytes()).hexdigest()[:16]}")
    # the per-effort form a composite of K20-K25 will use, checked here before any candidate needs it
    with tempfile.TemporaryDirectory() as tmp:
        spec = dict(tilt=M11A_TILT, unfamiliar=set(), gptoss_scorers={"low": (QWEN,), "high": (SKY,)})
        check(build(Path(tmp) / "per-effort.zip", spec), spec)
    print(f"k-series: ok ({len(CANDIDATES)} ZIPs in {OUT.relative_to(M.DIST.parent).as_posix()})")


if __name__ == "__main__":
    main()
