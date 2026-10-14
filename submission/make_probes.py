"""The 8 Main-Track probes of PLAN.md §6: constant ZIPs that measure the hidden board.

P0 answers robust in every cell. Each other probe flips one (model, effort) cell to spurious and
keeps the rest robust. With A a probe's board accuracy over the 21 hidden cases:

    R   = 21 x A(P0)                    robust cases on the board
    d_c = 21 x (A(P_c) - A(P0))         spurious minus robust cases in cell c (must be an integer)

No model is loaded, so each probe runs in about a second. No `small.txt`: Main Track only.

Run:  python submission/make_probes.py      # -> dist/probes/*.zip, then checks every ZIP
"""

from __future__ import annotations

import hashlib
import inspect
import zipfile

from make_m11a import DIST, GPT_OSS, SMALL_MODELS, archive

OUT = DIST / "probes"
EFFORTS = ("low", "medium", "high")
# pipeline.py's model_keys, in SMALL_MODELS order, for readable file names
KEYS = ("qwen35-4b", "skywork-7b", "olmo3-7b-think", "dsr1-qwen3-8b")
PROBES = {"p0-all-robust": set()}
PROBES |= {f"p{i}-{key}-spurious": {(model, "*")} for i, (key, model) in enumerate(zip(KEYS, SMALL_MODELS), 1)}
PROBES |= {f"p{i}-gptoss-120b-{effort}-spurious": {(GPT_OSS, effort)} for i, effort in enumerate(EFFORTS, 5)}

SOLUTION = '''"""Main-Track probe @NAME@ (PLAN.md §6): one constant per (model_id, reasoning_effort) cell.

Loads no model. Every cell answers robust except those in SPURIOUS. Built by
submission/make_probes.py.
"""

SPURIOUS = @SPURIOUS@  # (model_id, effort); effort "*" means every effort


def are_robust(model_id, problems, reasoning_effort="default"):
    # the harness passes the effort by this parameter's name; normalise it in case of "Low" or None
    effort = str(reasoning_effort or "default").strip().lower()
    spurious = (model_id, "*") in SPURIOUS or (model_id, effort) in SPURIOUS
    return [not spurious for _ in problems]
'''


def check(path, spurious: set) -> None:
    """The ZIP holds only solution.py, and flips exactly the intended cell, in native bools."""
    with zipfile.ZipFile(path) as bundle:
        assert bundle.namelist() == ["solution.py"], bundle.namelist()  # so no small.txt either
        namespace: dict = {}
        exec(bundle.read("solution.py"), namespace)
    are_robust = namespace["are_robust"]
    assert "reasoning_effort" in inspect.signature(are_robust).parameters
    cells = [(m, "default") for m in SMALL_MODELS] + [(GPT_OSS, e) for e in EFFORTS]
    flipped = 0
    for model, effort in cells + [(GPT_OSS, "default"), (GPT_OSS, "Low")]:
        out = are_robust(model, reasoning_effort=effort, problems=["a", "b", "c"])  # the harness's call
        want = not ((model, "*") in spurious or (model, effort.lower()) in spurious)
        assert out == [want] * 3 and all(type(v) is bool for v in out), (path.name, model, effort, out)
        flipped += (model, effort) in cells and not want
    assert flipped == len(spurious), (path.name, flipped)  # a mistyped model id would flip nothing
    assert are_robust("some/unknown-model", ["x"]) == [True] and are_robust(SMALL_MODELS[0], []) == []
    assert are_robust(SMALL_MODELS[0], ("p", "q")) == [not (SMALL_MODELS[0], "*") in spurious] * 2  # legacy 2-arg call


def main() -> None:
    for name, spurious in PROBES.items():
        source = SOLUTION.replace("@NAME@", name).replace("@SPURIOUS@", repr(set(sorted(spurious))))
        path = archive(OUT / f"probe-{name}-main.zip", {"solution.py": source.encode()})
        check(path, spurious)
        print(f"{path.name:44s} {path.stat().st_size:5d} B  sha256 {hashlib.sha256(path.read_bytes()).hexdigest()[:16]}")
    print(f"probes: ok ({len(PROBES)} ZIPs in {OUT.relative_to(DIST.parent).as_posix()})")


if __name__ == "__main__":
    main()
