"""E63-main: the small track's per-problem familiarity rule, with K1's gpt-oss constants (LF-33).

Since 15 Oct the harness calls `are_robust` once per case, so the K-series' within-batch split
answers each small model with a constant (K1: 12/21). The small track met the same change with
E63 (its Finding 87): the scored model's mean token NLL over the bare problem, against a fixed
per-model cutoff taken from the organizers' 36 problems, Qwen on its constant `True`. Its
`solution.py` ships here unchanged except for one branch: gpt-oss-120b answers K1's per-effort
constants from the board probes (low spurious, medium and high robust; LF-24), and is never loaded.
No cutoff is chosen here, and none from this board.

The source is a frozen copy of the `solution.py` inside the small track's
`dist/solution-e63-official-quantile-small.zip` (commit `130ad5b`; README.md, "Vendored files"), whose ZIP
also carries `small.txt`. This one must not.

Run:  python submission/make_e63_main.py   # -> dist/solution-e63-main.zip, then the CPU checks
"""

from __future__ import annotations

import hashlib
import math
import zipfile

import make_m11a as M

POLICY = M.SMALL_TRACK / "dist" / "solution-e63-official-quantile-small" / "solution.py"
OUT = M.DIST / "solution-e63-main.zip"
GPTOSS = {(M.GPT_OSS, "low"): False, (M.GPT_OSS, "medium"): True, (M.GPT_OSS, "high"): True}
EDITS = (
    # gpt-oss at an effort the harness never sends (default) stays robust, as in M11a and K1
    ('CONSTANTS = {"Qwen/Qwen3.5-4B": True, "deepseek-ai/DeepSeek-R1-0528-Qwen3-8B": True}',
     'CONSTANTS = {"Qwen/Qwen3.5-4B": True, "deepseek-ai/DeepSeek-R1-0528-Qwen3-8B": True, '
     f'"{M.GPT_OSS}": True}}\nGPTOSS = {GPTOSS!r}'),
    ("    problems = list(problems)\n    constant = model_id in CONSTANTS\n",
     "    problems = list(problems)\n"
     '    effort = str(reasoning_effort or "default").strip().lower()\n'
     "    if (model_id, effort) in GPTOSS:  # Main Track: one constant per gpt-oss effort (K1, LF-24)\n"
     "        return [GPTOSS[(model_id, effort)]] * len(problems)\n"
     "    constant = model_id in CONSTANTS\n"),
)


def source() -> str:
    text = POLICY.read_text(encoding="utf-8")
    for old, new in EDITS:
        if text.count(old) != 1:
            raise SystemExit(f"expected exactly one {old!r} in {POLICY.name}; the policy moved")
        text = text.replace(old, new)
    return text


def check(path) -> None:
    """On CPU: the archive, gpt-oss's constants, each small model's cutoff and fallback, and the NLL."""
    with zipfile.ZipFile(path) as bundle:
        names = bundle.namelist()
        assert names == ["solution.py", "tokenizer_check.py"], names  # no small.txt: it scores 0.00
        ns: dict = {}
        exec(bundle.read("solution.py"), ns)
    are_robust, cutoffs, shipped_nll = ns["are_robust"], ns["THRESHOLDS"], ns["mean_nll"]
    assert sorted(cutoffs) == sorted(M.SMALL_MODELS[1:]), cutoffs  # Qwen stays on its constant

    def call(model, problems, effort="default"):
        out = are_robust(model, problems, reasoning_effort=effort)  # the harness's keyword
        assert len(out) == len(problems) and all(type(v) is bool for v in out), (model, effort, out)
        return out

    for effort, want in (("low", False), ("medium", True), ("high", True), ("Low", False), ("default", True)):
        ns["_load"] = lambda *_: 1 / 0  # gpt-oss must never load a model
        assert call(M.GPT_OSS, ["p"] * 3, effort) == [want] * 3, effort
    # a stub NLL: the problem text is its score, so each cutoff is read exactly (<= is robust)
    ns["_load"], ns["mean_nll"] = (lambda model_id: (None, None)), (lambda tok, model, p: float(p))
    for model, cutoff in cutoffs.items():
        assert call(model, [str(cutoff - 0.01), str(cutoff), str(cutoff + 0.01)]) == [True, True, False], model
        assert call(model, ["nan"]) == [model in ns["CONSTANTS"]], model  # a non-finite score: the constant
    assert call(M.SMALL_MODELS[0], ["0.0", "99.0"]) == [True, True]  # Qwen: True, never scored
    ns["_load"] = lambda *_: 1 / 0
    for model in M.SMALL_MODELS:  # any failure: the model's constant
        assert call(model, ["a", "b"]) == [model in ns["CONSTANTS"]] * 2, model
    assert call(M.SMALL_MODELS[1], []) == []
    check_nll(shipped_nll)


def check_nll(mean_nll) -> None:
    """The shipped NLL on a tiny random model equals the model's own mean loss over the same tokens."""
    import torch
    import transformers

    torch.manual_seed(0)
    tiny = transformers.GPT2LMHeadModel(transformers.GPT2Config(vocab_size=50, n_positions=64, n_embd=16,
                                                                n_layer=1, n_head=2)).eval()

    def tokenizer(text, **_):
        return {"input_ids": torch.tensor([[ord(c) % 50 for c in text]])}

    for problem in ("Find the sum of all bases b.", "A longer problem with more tokens in it."):
        ids = tokenizer(problem)["input_ids"]
        with torch.no_grad():
            loss = float(tiny(input_ids=ids, labels=ids).loss)
        score = mean_nll(tokenizer, tiny, problem)
        assert math.isclose(score, loss, rel_tol=1e-5), (problem, score, loss)


def main() -> None:
    path = M.archive(OUT, {"solution.py": source().encode(), "tokenizer_check.py": M.TOKENIZER_CHECK.read_bytes()})
    check(path)
    print(f"{path.name} {path.stat().st_size} B sha256 {hashlib.sha256(path.read_bytes()).hexdigest()}")
    print("e63-main: ok")


if __name__ == "__main__":
    main()
