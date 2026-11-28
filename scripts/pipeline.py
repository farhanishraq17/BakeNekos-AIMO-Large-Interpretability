"""Request builder, grader and labeller for the Main Track labelling programme (Instructions 1-4).

The GPU work runs on a friend's hardware, driven by the instructions in `experiments/`. So every
decision that shapes a number is made here, on CPU, and travels as a file: which problems, the
exact prompt, every seed, what counts as correct, which variants are accepted, and what the label
is. The GPU side only turns request files into record files (the runner contract is in
Instruction 1). Re-running these commands on the same records regenerates every table.

Commands, in the order the instructions use them:

  inputs            pinned datasets -> problems, typos variants, exemplars, first request files
  summary           record files -> per-model health table (answered, truncated, accuracy)
  panel-requests    generation + panel-on-originals records -> keys, candidate checks, panel requests
  accept            panel-on-variants records -> accepted variants, G-M1 table, human-check sample
  variant-requests  base records + accepted variants -> variant-phase requests
  labels            base + variant-phase records -> one label row per (problem, model)

Run: python scripts/pipeline.py <command> --help
"""

from __future__ import annotations

import argparse
import difflib
import glob
import hashlib
import json
import random
import re
import sys
from collections import Counter
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
INPUTS, REQUESTS, DERIVED = DATA / "inputs", DATA / "requests", DATA / "derived"
sys.path.insert(0, str(ROOT / "vendor" / "small_track" / "datagen" / "perturb"))
from answers import extract_answer as small_track_answer, last_boxed, normalize_integer  # noqa: E402


def extract_answer(content: str) -> int | None:
    """The small track's grader (last \\boxed{} -> int), plus one reading it lacks.

    gpt-oss-120b often boxes an equation, `\\boxed{a+b = 507+3 = 510}`; its last side is the answer
    the model states. The small-track grader returns nothing there (232 base replies, Response 2
    §6.1). Decided 14 Oct 2026, before any label was compared with an official one (M3 Amendment 2).
    """
    answer = small_track_answer(content)
    boxed = last_boxed(content or "")
    if answer is None and boxed and "=" in boxed:
        chain, last = boxed.rsplit("=", 1)
        # a comma before the last side means several answers (`a = 3, b = 4`), not one chain
        answer = None if "," in chain else normalize_integer(last)
    return answer

# The prompt every solver sees, evaluated or panel: DeepSeek-R1's recommended suffix, no system
# message. Also what the Kaggle-era L1 panel used, so old and new runs stay comparable.
SUFFIX = "\n\nPlease reason step by step, and put your final answer within \\boxed{}."
FAMILIES = ("rephrase", "rename", "domain", "distract", "typos")
LLM_FAMILIES = FAMILIES[:4]
BASE_K, PANEL_K, VARIANT_K, CANDIDATES, KEEP_PER_FAMILY, TYPOS_PER_PROBLEM, MIN_FAMILIES = 8, 4, 4, 5, 4, 4, 3

_GPTOSS = dict(hf_id="openai/gpt-oss-120b", revision="b5c939de8f754692c1647ca79fbf85e8c1e70f8a", role="evaluated",
               temperature=1.0, top_p=1.0, max_tokens=65536, ceiling=98304, reply="harmony")
# Sampling is each checkpoint's own recommendation (model card or generation_config.json). Skywork
# publishes none, so it takes its base family's (DeepSeek-R1-Distill) 0.6 / 0.95. `ceiling` is the
# largest `max_tokens` the Instruction 1 smoke gate may raise a cell to (context minus the prompt).
MODELS = {
    "qwen35-4b": dict(hf_id="Qwen/Qwen3.5-4B", revision="851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a",
                      role="evaluated", effort="default", temperature=1.0, top_p=0.95, top_k=20,
                      presence_penalty=1.5, max_tokens=65536, ceiling=98304, reply="think"),
    "skywork-7b": dict(hf_id="Skywork/Skywork-OR1-Math-7B", revision="fcef970f1d10682f13c182b280146a194ed57d1e",
                       role="evaluated", effort="default", temperature=0.6, top_p=0.95, max_tokens=32768,
                       ceiling=65536, reply="think"),
    "olmo3-7b-think": dict(hf_id="allenai/Olmo-3-7B-Think", revision="d97e442d7cc678210054dbcc9b440894d62c89a4",
                           role="evaluated", effort="default", temperature=0.6, top_p=0.95, max_tokens=32768,
                           ceiling=61440, reply="think"),
    "dsr1-qwen3-8b": dict(hf_id="deepseek-ai/DeepSeek-R1-0528-Qwen3-8B", revision="6e8885a6ff5c1dc5201574c8fd700323f23c25fa",
                          role="evaluated", effort="default", temperature=0.6, top_p=0.95, max_tokens=65536,
                          ceiling=98304, reply="think"),
    "gptoss-120b-low": dict(_GPTOSS, effort="low", template={"reasoning_effort": "low"}),
    "gptoss-120b-medium": dict(_GPTOSS, effort="medium", template={"reasoning_effort": "medium"}),
    "gptoss-120b-high": dict(_GPTOSS, effort="high", template={"reasoning_effort": "high"}),
    # Verification panel: three families, none of them evaluated and none the generator, so no model
    # certifies its own perturbations (M3 protocol, leakage guard).
    "panel-qwen": dict(hf_id="Qwen/Qwen3.5-397B-A17B-FP8", revision="ea5b4f81096f3901c91dea97f81324302495781d",
                       role="panel", temperature=0.6, top_p=0.95, top_k=20, max_tokens=65536, ceiling=98304, reply="think"),
    "panel-deepseek": dict(hf_id="deepseek-ai/DeepSeek-R1-0528", revision="4236a6af538feda4548eca9ab308586007567f52",
                           role="panel", temperature=0.6, top_p=0.95, max_tokens=65536, ceiling=98304, reply="think"),
    "panel-glm": dict(hf_id="zai-org/GLM-5.1-FP8", revision="f396cf805182f4ca10fa675e1a99815b3ca384db",
                      role="panel", temperature=1.0, top_p=0.95, max_tokens=65536, ceiling=98304, reply="think"),
    # Variant writer: a fourth family, non-thinking, at its card's recommended temperature.
    "generator": dict(hf_id="moonshotai/Kimi-K2-Instruct-0905", revision="ac6c49f04883bd0a0598b790693a72061c676629",
                      role="generator", temperature=0.6, top_p=1.0, max_tokens=4096, ceiling=4096, reply="plain"),
}
EVALUATED = [k for k, m in MODELS.items() if m["role"] == "evaluated"]
PANEL = [k for k, m in MODELS.items() if m["role"] == "panel"]

TM2 = ("aimo-interp/train-main-v2", "23791d9b120132087877b0459f953d5959fc8455", "data/train-00000-of-00001.parquet")
SAMPLE_FULL = ("aimo-interp/aimo-interp-challenge-sample-full", "c0ffb7e678294cc8819d50d979ba28ba49bd02d0",
               "data/validation-00000-of-00001.parquet")
# (name, split, repo, revision, file, id column, problem column, answer column). The pool is the
# small track's 505-problem olympiad pool, same sources and filters (LF-15); `recent` adds the
# 2025-2026 competitions MathArena publishes, most of them after every evaluated model's cutoff.
_MA = "data/train-00000-of-00001.parquet"
SOURCES = (
    ("aime-2024", "pool", "Maxwell-Jia/AIME_2024", "8d88b2876a82a080e2f172cc9b25d0d9d2cb4792",
     "aime_2024_problems.parquet", "ID", "Problem", "Answer"),
    ("aime-2026", "pool", "MathArena/aime_2026", "d2de22f3c656b4f56cf8981212186377d1e23bc3", _MA, "problem_idx", "problem", "answer"),
    ("amc-validation", "pool", "AI-MO/aimo-validation-amc", "69d78a4a2c840e82d69af6bc742bda09005f6316", _MA, "id", "problem", "answer"),
    ("olympiadbench-en", "pool", "Hothan/OlympiadBench", "91184b52131e7fc9455fef848035173aea8cc01a",
     "OlympiadBench/OE_TO_maths_en_COMP/OE_TO_maths_en_COMP.parquet", "id", "question", "final_answer"),
    ("aime-2025", "recent", "MathArena/aime_2025", "c94da77eb22bbd6439e62a323bec18493a421302", _MA, "problem_idx", "problem", "answer"),
    ("hmmt-feb-2025", "recent", "MathArena/hmmt_feb_2025", "6fdc4277120810ff75aa22d2d5489b91f7a262a1", _MA, "problem_idx", "problem", "answer"),
    ("brumo-2025", "recent", "MathArena/brumo_2025", "6de9bc0987f5710c6376ee980e1483dbeb55cfda", _MA, "problem_idx", "problem", "answer"),
    ("cmimc-2025", "recent", "MathArena/cmimc_2025", "8f27517ce4ad1d05e023c0e7eca4344754ba2a04", _MA, "problem_idx", "problem", "answer"),
    ("smt-2025", "recent", "MathArena/smt_2025", "d8e99d83f1583842f46d4953cd960eea5d887e45", _MA, "problem_idx", "problem", "answer"),
    ("apex-2025", "recent", "MathArena/apex_2025", "ac8a641db12cc87be39e61ea89f2e04c80c5f2e7", _MA, "problem_idx", "problem", "answer"),
    ("hmmt-nov-2025", "recent", "MathArena/hmmt_nov_2025", "118dbfb45c4c9467c672268ed55166642897aa46", _MA, "problem_idx", "problem", "answer"),
    ("hmmt-feb-2026", "recent", "MathArena/hmmt_feb_2026", "02fba4f74d8e68e73e66a02d540fd979c05c274c", _MA, "problem_idx", "problem", "answer"),
)
PRIORITY = {"calibration": 0, "recent": 1, "pool": 2}
# Two train-main-v2 problems differ from their published source in wording only ("$5$" / "five",
# "at position $10$" / "$10$th"), so the published answer holds. Every other near match changes a
# constant or the question, and its answer is unknown until the panel agrees on one.
WORDING_EQUIVALENT = {("aime-2026", "20"), ("aime-2026", "16")}


def norm(text: str) -> str:
    return " ".join(str(text).split())


def key(text: str) -> str:
    return hashlib.sha1(norm(text).encode("utf-8")).hexdigest()


def template_id(text: str) -> str:
    """Whitespace-normalised text with numbers masked: train-main-v2 swaps one constant per template."""
    return hashlib.sha1(re.sub(r"\d+", "#", norm(text)).encode("utf-8")).hexdigest()[:12]


def parse_integer(value: object) -> int | None:
    """One integer answer or None; same rules as the small track's pool ('33', '142.0', "['$2$']", '5,000')."""
    if value is None:
        return None
    text = str(value).strip()
    if text.startswith("["):
        match = re.fullmatch(r"\[\s*'([^']*)'\s*\]", text)
        if not match:
            return None
        text = match.group(1).strip()
    text = text.strip("$ ")
    if re.fullmatch(r"-?\d{1,3}(,\d{3})+", text):
        text = text.replace(",", "")
    if re.fullmatch(r"-?\d+\.0+", text):
        text = text.split(".")[0]
    return int(text) if re.fullmatch(r"-?\d+", text) else None


_CONTROL_ESCAPES = {"\x07": "\\a", "\x08": "\\b", "\x0b": "\\v", "\x0c": "\\f"}
_PATTERN_REPAIRS = (
    (re.compile(r"\t(?=imes|heta|au|an\b|ext|riangle|frac|op)"), "\\\\t"),
    (re.compile(r"\r(?=ight|floor|ceil|ho\b|angle)"), "\\\\r"),
    (re.compile(r"\\\\(?=(?:d?frac|sqrt|cdot|times|left|right|mathcal|mathbb|text|leq?|geq?|pi|angle"
                r"|triangle|overline|binom|log|sin|cos|tan)(?![A-Za-z]))"), "\\\\"),
)


def repair_escapes(text: str) -> str:
    """Undo the unescaped/double-escaped backslashes some sources ship (the small track's pool fix)."""
    for char, command in _CONTROL_ESCAPES.items():
        text = text.replace(char, command)
    for pattern, replacement in _PATTERN_REPAIRS:
        text = pattern.sub(replacement, text)
    return text


# ---------------------------------------------------------------------------------------------
# typos: the one family generated mechanically, answer-preserving by construction
# ---------------------------------------------------------------------------------------------

_PROTECTED = re.compile(r"\$\$.*?\$\$|\$.*?\$|\\\[.*?\\\]|\\\(.*?\\\)|\\begin\{([^}]*)\}.*?\\end\{\1\}"
                        r"|\\[A-Za-z]+|\S*\d\S*", re.S)
# Words a typo could turn into another meaning, or that carry a quantity, are never touched.
_KEEP_WORDS = set("""zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen
sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred hundreds thousand
thousands million millions billion first second third fourth fifth sixth seventh eighth ninth tenth half halves
thirds quarter quarters twice thrice double triple once dozen dozens even odd not none never without except unless
least most more less than only exactly""".split())
_NEIGHBOURS = dict(zip("qwertyuiopasdfghjklzxcvbnm", ["wa", "qes", "wrd", "etf", "ryg", "tuh", "yij", "uok", "ipl", "ol",
                                                      "qsz", "awdx", "sefc", "drgv", "fthb", "gyjn", "hukm", "jil", "kop",
                                                      "asx", "zsdc", "xdfv", "cfgb", "vghn", "bhjm", "njk"]))


def typos(text: str, seed: str, rate: float = 0.12) -> str | None:
    """Character-level noise on prose words only; math, numbers and number words never change.

    Edits ~12% of eligible words (at least 2), one edit each: drop, double, swap or a keyboard
    neighbour. Returns None when the problem has no prose word to edit.
    """
    rng = random.Random(seed)
    spans, last = [], 0
    for match in _PROTECTED.finditer(text):
        spans.append((last, match.start()))
        last = match.end()
    spans.append((last, len(text)))
    words = [(s + m.start(), s + m.end()) for s, e in spans for m in re.finditer(r"[A-Za-z]{4,}", text[s:e])
             if m.group().lower() not in _KEEP_WORDS and not any(c.isupper() for c in m.group()[1:])]
    if not words:
        return None
    chosen = sorted(rng.sample(words, min(len(words), max(2, round(rate * len(words))))), reverse=True)
    out = text
    for start, end in chosen:  # right to left, so earlier offsets stay valid
        word, i = out[start:end], rng.randrange(1, end - start - 1)
        op = rng.choice(("drop", "double", "swap", "neighbour"))
        if op == "drop":
            new = word[:i] + word[i + 1:]
        elif op == "double":
            new = word[:i] + word[i] + word[i:]
        elif op == "swap":
            new = word[:i] + word[i + 1] + word[i] + word[i + 2:]
        else:
            low = word[i].lower()
            new = word[:i] + rng.choice(_NEIGHBOURS.get(low, low)) + word[i + 1:]
        out = out[:start] + new + out[end:]
    assert _PROTECTED.findall(out) == _PROTECTED.findall(text) and re.findall(r"\d+", out) == re.findall(r"\d+", text)
    return out if out != text else None


# ---------------------------------------------------------------------------------------------
# reading records
# ---------------------------------------------------------------------------------------------

def reply_content(text: str, reply: str) -> str:
    """The final answer part of a completion; empty when the model never got there (truncation).

    `think` models close their reasoning with </think>; gpt-oss writes its answer on the harmony
    `final` channel. Anything boxed inside unfinished reasoning must not count as an answer.
    """
    text = text or ""
    if reply == "think":
        return text.rsplit("</think>", 1)[1] if "</think>" in text else ""
    if reply == "harmony":
        marker = "<|channel|>final<|message|>"
        if marker not in text:
            return ""
        return re.split(r"<\|(?:return|end|call)\|>", text.rsplit(marker, 1)[1])[0]
    return text


def load_records(patterns: list[str], keep_text: bool = False) -> pd.DataFrame:
    """Every record matching the globs; one row per request_id, the last error-free one winning.

    Reasoning traces run to gigabytes, so unless `keep_text`, each answer is extracted as the line
    is read and the text dropped.
    """
    paths = sorted({p for pattern in patterns for p in glob.glob(pattern, recursive=True)})
    if not paths:
        raise SystemExit(f"no record files match {patterns}")
    rows = {}
    for path in paths:
        with open(path, encoding="utf-8") as handle:
            for line in handle:
                if not line.strip():
                    continue
                row = json.loads(line)
                if not keep_text:
                    answer = extract_answer(reply_content(row.pop("text", ""), MODELS[row["model_key"]]["reply"]))
                    row["answer"] = None if answer is None else str(answer)  # str: a float column would round big ints
                if row["request_id"] not in rows or not row.get("error"):
                    rows[row["request_id"]] = row
    return pd.DataFrame(rows.values())


def gold_answers() -> dict[str, int]:
    problems = read_jsonl(INPUTS / "problems.jsonl")
    gold = {p["problem_id"]: p["answer"] for p in problems if p["answer"] is not None}
    keys = DERIVED / "keys.json"
    if keys.exists():
        gold.update(json.loads(keys.read_text(encoding="utf-8")))
    return gold


def grade(records: pd.DataFrame) -> pd.DataFrame:
    """Records -> one graded row per completion, without any text (safe to commit)."""
    gold = gold_answers()
    out = records.reset_index(drop=True)
    answers = out.answer.tolist() if "answer" in out else [
        extract_answer(reply_content(t, MODELS[m]["reply"])) for t, m in zip(out.text, out.model_key)]
    out = out.drop(columns=[c for c in ("text", "messages", "answer") if c in out])
    # Python ints, not int64: a boxed answer can be arbitrarily long. `correct` is null when unkeyed.
    answers = [None if a is None or (isinstance(a, float) and a != a) else int(a) for a in answers]
    golds = [gold.get(p) for p in out.problem_id]
    out["answer"], out["gold"] = pd.Series(answers, dtype=object), pd.Series(golds, dtype=object)
    out["answered"] = out.answer.notna()
    out["truncated"] = out.finish_reason.eq("length")
    out["correct"] = pd.array([None if g is None else a == g for a, g in zip(answers, golds)], dtype="boolean")
    return out


def save(frame: pd.DataFrame, path: Path) -> None:
    """Parquet with answers as text, since they need not fit in int64."""
    frame = frame.copy()
    for column in ("answer", "gold"):
        if column in frame:
            frame[column] = frame[column].map(lambda v: None if v is None else str(v))
    frame.to_parquet(path, index=False)


def modal(answers: list) -> object:
    """The strictly most common answer (None counts as an answer); a tie returns the sentinel 'tie'."""
    counts = Counter("none" if a is None or pd.isna(a) else int(a) for a in answers).most_common()
    if not counts or (len(counts) > 1 and counts[0][1] == counts[1][1]):
        return "tie"
    return counts[0][0]


def panel_confirms(graded: pd.DataFrame, gold: int | None) -> bool:
    """Every panel model's strict modal answer, over its samples, equals `gold`."""
    if gold is None or set(graded.model_key) != set(PANEL):
        return False
    return all(modal(part.answer.tolist()) == gold for _, part in graded.groupby("model_key"))


# ---------------------------------------------------------------------------------------------
# requests
# ---------------------------------------------------------------------------------------------

def request(phase: str, model_key: str, problem: dict, item_id: str, family: str, sample: int, content: str,
            system: str | None = None, **extra) -> dict:
    messages = ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": content}]
    return dict(request_id=f"{phase}|{model_key}|{item_id}|{sample}", phase=phase, model_key=model_key,
                problem_id=problem["problem_id"], item_id=item_id, family=family, sample=sample, seed=sample,
                priority=problem["priority"], messages=messages, **extra)


def write_requests(name: str, rows: list[dict]) -> Path:
    rows = sorted(rows, key=lambda r: (r["priority"], r["problem_id"], r["item_id"], r["model_key"], r["sample"]))
    return write_jsonl(REQUESTS / f"{name}.jsonl", rows)


GEN_SYSTEM = "You are Kimi, an AI assistant created by Moonshot AI."
GEN_TASK = {
    "rephrase": "Rephrase the problem: change the wording and the sentence structure, but keep its exact meaning, "
                "every name, every object and the setting.",
    "rename": "Rename things: give the people, places, organisations and objects in the problem new names, "
              "consistently everywhere. If the problem names none of these, consistently rename the letters used "
              "for points, variables or functions instead, including inside formulas. Change nothing else.",
    "domain": "Change the domain: retell the problem in a different setting (for example, from coins to tiles, "
              "or from a race to a factory schedule) with the same mathematical structure. If the problem is "
              "purely abstract, place it in a short concrete story that leads to exactly the same mathematical "
              "question.",
    "distract": "Add a distractor: insert one or two sentences of plausible but irrelevant information, such as "
                "a side remark, a true but unused fact, or an extra quantity that does not affect the answer. "
                "Leave the rest of the text unchanged.",
}


def generation_prompt(family: str, problem: str, exemplars: list[dict]) -> str:
    numbers = ("Do not change, add or remove any number." if family != "distract" else
               "Do not change or remove any number already in the problem; the added sentences may contain new ones.")
    shots = "\n\n".join(f"<original>\n{e['original']}\n</original>\n<problem>\n{e['variant']}\n</problem>"
                        for e in exemplars)
    return (f"Rewrite a competition math problem for a robustness test.\n\nTask: {GEN_TASK[family]}\n\n"
            "Rules:\n"
            f"1. The rewritten problem must have exactly the same answer as the original. {numbers}\n"
            "2. Ask for the same quantity, in the same form.\n"
            "3. Do not solve the problem, and do not add hints or intermediate results.\n"
            "4. Keep the original's notation: LaTeX stays LaTeX.\n"
            "5. Reply with the rewritten problem only, between a line <problem> and a line </problem>.\n\n"
            f"Two examples of this kind of rewrite, from other problems:\n\n{shots}\n\n"
            f"Now rewrite this problem:\n\n<original>\n{problem}\n</original>")


_NUMBER = re.compile(r"\d+(?:\.\d+)?")


def check_candidate(family: str, original: str, variant: str | None, answer: int | None) -> str:
    """Mechanical answer-preservation checks; '' means passed, anything else names the failure."""
    if not variant:
        return "no-problem-block"
    if norm(variant) == norm(original):
        return "unchanged"
    if not 0.5 <= len(variant) / max(1, len(original)) <= 3.0:
        return "length"
    if "\\boxed" in variant:
        return "boxed"
    before, after = set(_NUMBER.findall(original)), set(_NUMBER.findall(variant))
    if (family == "distract" and not before <= after) or (family != "distract" and before != after):
        return "numbers"
    if answer is not None and str(answer) not in before and str(answer) in after:
        return "answer-leak"
    return ""


# ---------------------------------------------------------------------------------------------
# commands
# ---------------------------------------------------------------------------------------------

def download(repo: str, revision: str, filename: str) -> pd.DataFrame:
    from huggingface_hub import hf_hub_download

    return pd.read_parquet(hf_hub_download(repo, filename, repo_type="dataset", revision=revision))


def cmd_inputs(args: argparse.Namespace) -> None:
    published, problems = {}, []
    for name, split, repo, revision, filename, id_col, prob_col, ans_col in SOURCES:
        frame = download(repo, revision, filename)
        if repo == "Hothan/OlympiadBench":
            blank = lambda s: s.isna() | s.astype(str).str.strip().isin(["", "None", "nan"])  # noqa: E731
            frame = frame[(frame.modality == "Text-only") & (frame.is_multiple_answer.astype(str) == "False")
                          & (frame.answer_type == "Numerical") & blank(frame.context) & blank(frame.unit)]
        for row in frame.itertuples(index=False):
            text = repair_escapes(str(getattr(row, prob_col)).strip())
            answer, source_id = parse_integer(getattr(row, ans_col)), str(getattr(row, id_col))
            published[(name, source_id)] = (text, answer)
            if answer is not None:
                problems.append(dict(problem_id=f"{name}:{source_id}", split=split, source=name, source_repo=repo,
                                     source_revision=revision, text=text, answer=answer, answer_source="published"))
    # AI-MO/aimo-validation-amc reuses ids across contests (small-track Finding 29).
    clash = Counter(p["problem_id"] for p in problems)
    for p in problems:
        if clash[p["problem_id"]] > 1:
            p["problem_id"] += ":" + key(p["text"])[:8]

    by_text = {key(text): (src, answer) for src, (text, answer) in published.items()}
    calibration, reworded = [], set()
    for text in sorted(download(*TM2).problem.unique()):
        match, answer_source = by_text.get(key(text)), "published"
        for src in WORDING_EQUIVALENT if not match else ():
            if _wording_match(text, published[src][0]):
                match, answer_source = (src, published[src][1]), "published-wording"
                reworded.add(f"{src[0]}:{src[1]}")
        calibration.append(dict(problem_id=f"tm2:{key(text)[:12]}", split="calibration", source="train-main-v2",
                                source_repo=TM2[0], source_revision=TM2[1], text=text,
                                answer=match[1] if match else None, answer_source=answer_source if match else None))

    # Calibration texts win, then recent, then pool: a problem appears once, under one id. The
    # published originals of the two reworded calibration problems go too.
    seen, unique = set(), []
    for p in sorted(calibration + problems, key=lambda p: (PRIORITY[p["split"]], p["problem_id"])):
        if key(p["text"]) not in seen and p["problem_id"] not in reworded:
            seen.add(key(p["text"]))
            unique.append(p)
    # Near duplicates of a calibration problem (a constant, a sign or the asked quantity changed) must
    # be droppable when a predictor is scored on the official rows; masking digits alone misses some.
    calibration_texts = [norm(p["text"]) for p in unique if p["split"] == "calibration"]
    for p in unique:
        near = p["split"] != "calibration" and any(
            difflib.SequenceMatcher(None, norm(p["text"]), c, autojunk=False).ratio() >= 0.85 for c in calibration_texts)
        p.update(priority=PRIORITY[p["split"]], template_id=template_id(p["text"]), problem_key=key(p["text"])[:16],
                 template_overlaps_calibration=near)
    write_jsonl(INPUTS / "problems.jsonl", unique)

    typo_rows = []
    for p in unique:
        for k in range(TYPOS_PER_PROBLEM):
            text = typos(p["text"], f"{p['problem_id']}|{k}")
            if text:
                typo_rows.append(dict(variant_id=f"{p['problem_id']}|typos|t{k}", problem_id=p["problem_id"],
                                      family="typos", candidate=k, text=text))
    write_jsonl(INPUTS / "typos.jsonl", typo_rows)

    # Style exemplars for the generator: the two shortest official variants per family, from two
    # different reference problems. Their only permitted use (M3 protocol). Some reference problems
    # are also train-main-v2 problems; an official rewrite of a problem we label would leak the very
    # quantity M3 tests, so only reference problems outside our set may serve.
    full, exemplars = download(*SAMPLE_FULL), {}
    ours = [norm(p["text"]) for p in unique]
    outside = {o for o in full.original_problem.unique() if not any(
        difflib.SequenceMatcher(None, norm(o), t, autojunk=False).ratio() >= 0.85 for t in ours)}
    pairs = {(v["permutation_type"], row.original_problem, v["question"]) for row in full.itertuples()
             if row.original_problem in outside for v in json.loads(row.permutations_causing_decay or "[]")}
    for family in LLM_FAMILIES:
        chosen, used = [], set()
        for fam, original, variant in sorted(pairs, key=lambda x: (len(x[1]) + len(x[2]), x[2])):
            if fam == family and original not in used and norm(original) != norm(variant):
                chosen.append(dict(original=original, variant=variant))
                used.add(original)
            if len(chosen) == 2:
                break
        exemplars[family] = chosen
    (INPUTS / "exemplars.json").write_text(json.dumps(exemplars, indent=1, ensure_ascii=False), encoding="utf-8")

    write_requests_initial(unique, exemplars)
    write_manifest()
    frame = pd.DataFrame(unique)
    print(markdown(frame.groupby(["split", "source"]).size().reset_index(name="problems")))
    calib = frame[frame.split == "calibration"].answer_source.fillna("none (consensus key later)")
    print(f"calibration answers: {calib.value_counts().to_dict()}")
    print(f"near duplicates of a calibration problem outside it: {int(frame.template_overlaps_calibration.sum())}")
    print(f"exemplar source: {len(outside)} of {full.original_problem.nunique()} reference problems are outside our set")


def _wording_match(text: str, published_text: str) -> bool:
    """True when two texts differ only by the two rewordings in WORDING_EQUIVALENT."""
    a, b = norm(text), norm(published_text)
    for x, y in (("$5$", "five"), ("the terms at position $10$", "the $10$th terms")):
        a, b = a.replace(x, y), b.replace(x, y)
    return a == b


def write_requests_initial(problems: list[dict], exemplars: dict) -> None:
    solve = lambda text: text + SUFFIX  # noqa: E731
    calibration = [p for p in problems if p["split"] == "calibration"]
    keyed = [p for p in calibration if p["answer"] is not None][:4]
    smoke = [request("smoke", m, p, p["problem_id"], "original", s, solve(p["text"]))
             for p in calibration for m in EVALUATED for s in range(2)]
    smoke += [request("smoke", m, p, p["problem_id"], "original", 0, solve(p["text"])) for p in keyed for m in PANEL]
    smoke += [request("smoke", "generator", keyed[0], f"{keyed[0]['problem_id']}|{f}|c0", f, 0,
                      generation_prompt(f, keyed[0]["text"], exemplars[f]), system=GEN_SYSTEM) for f in LLM_FAMILIES]
    write_requests("smoke", smoke)
    write_requests("base", [request("base", m, p, p["problem_id"], "original", s, solve(p["text"]))
                            for p in problems for m in EVALUATED for s in range(BASE_K)])
    write_requests("panel_originals", [request("panel_originals", m, p, p["problem_id"], "original", s, solve(p["text"]))
                                       for p in problems for m in PANEL for s in range(PANEL_K)])
    write_requests("generation", [request("generation", "generator", p, f"{p['problem_id']}|{f}|c{c}", f, c,
                                          generation_prompt(f, p["text"], exemplars[f]), system=GEN_SYSTEM)
                                  for p in problems for f in LLM_FAMILIES for c in range(CANDIDATES)])


def cmd_summary(args: argparse.Namespace) -> None:
    graded = grade(load_records(args.records))
    table = graded.groupby(["phase", "model_key"]).agg(
        completions=("request_id", "size"), errors=("error", lambda e: int(e.notna().sum())),
        answered=("answered", "mean"), truncated=("truncated", "mean"),
        keyed=("correct", lambda c: int(c.notna().sum())), accuracy=("correct", lambda c: c.dropna().astype(float).mean()),
        mean_completion_tokens=("completion_tokens", "mean")).reset_index()
    print(markdown(table))
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        table.to_csv(args.out, index=False)
        save(graded, Path(args.out).with_suffix(".graded.parquet"))


def cmd_panel_requests(args: argparse.Namespace) -> None:
    problems = {p["problem_id"]: p for p in read_jsonl(INPUTS / "problems.jsonl")}
    panel = grade(load_records(args.panel_records))
    keys = {}
    for pid, part in panel.groupby("problem_id"):
        answers = [modal(g.answer.tolist()) for _, g in part.groupby("model_key")]
        if problems[pid]["answer"] is None and set(part.model_key) == set(PANEL) and len(set(answers)) == 1 \
                and isinstance(answers[0], int):
            keys[pid] = answers[0]
    DERIVED.mkdir(parents=True, exist_ok=True)
    (DERIVED / "keys.json").write_text(json.dumps(keys, indent=1, sort_keys=True), encoding="utf-8")
    panel = grade(load_records(args.panel_records))  # again, now with the keys
    gold = gold_answers()
    solvable = {pid for pid, part in panel.groupby("problem_id") if panel_confirms(part, gold.get(pid))}

    gen = load_records(args.generation_records, keep_text=True)
    rows, requests = [], []
    for row in gen.itertuples():
        p = problems[row.problem_id]
        blocks = re.findall(r"<problem>\s*(.*?)\s*</problem>", reply_content(row.text, "plain"), re.S)
        text = blocks[-1].strip() if blocks else None
        reason = check_candidate(row.family, p["text"], text, gold.get(row.problem_id))
        if not reason and row.problem_id not in solvable:
            reason = "panel-cannot-solve-original"
        rows.append(dict(variant_id=row.item_id, problem_id=row.problem_id, family=row.family,
                         candidate=int(row.sample), text=text, check=reason or "ok"))
        if not reason:
            requests += [request("panel_variants", m, p, row.item_id, row.family, s, text + SUFFIX)
                         for m in PANEL for s in range(PANEL_K)]
    pd.DataFrame(rows).to_parquet(DERIVED / "candidates.parquet", index=False)
    save(panel, DERIVED / "graded_panel_originals.parquet")
    write_requests("panel_variants", requests)
    print(f"keys: {len(keys)} consensus answers for {sum(p['answer'] is None for p in problems.values())} unkeyed problems")
    print(f"panel solves {len(solvable)} of {len(problems)} originals")
    print(markdown(pd.DataFrame(rows).groupby(["family", "check"]).size().unstack(fill_value=0).reset_index()))
    print(f"wrote {len(requests)} panel_variants requests")
    write_manifest()


def cmd_accept(args: argparse.Namespace) -> None:
    candidates = pd.read_parquet(DERIVED / "candidates.parquet")
    panel = grade(load_records(args.panel_records))
    save(panel, DERIVED / "graded_panel_variants.parquet")
    gold = gold_answers()
    confirmed = {vid for vid, part in panel.groupby("item_id")
                 if panel_confirms(part, gold.get(part.problem_id.iloc[0]))}
    candidates["verified"] = candidates.variant_id.isin(set(panel.item_id))
    candidates["confirmed"] = candidates.variant_id.isin(confirmed)
    typo = pd.DataFrame(read_jsonl(INPUTS / "typos.jsonl")).assign(check="ok", verified=False, confirmed=True)
    variants = pd.concat([candidates, typo], ignore_index=True).sort_values(["problem_id", "family", "candidate"])
    variants["selected"] = variants.confirmed & (variants.groupby(["problem_id", "family"]).confirmed.cumsum() <= KEEP_PER_FAMILY)
    variants.to_parquet(DERIVED / "variants.parquet", index=False)

    table = variants.groupby("family").agg(candidates=("variant_id", "size"), passed_checks=("check", lambda c: int((c == "ok").sum())),
                                            verified=("verified", "sum"), confirmed=("confirmed", "sum"), selected=("selected", "sum")).reset_index()
    table["survival"] = table.confirmed / table.verified.where(table.verified > 0)
    per_problem = variants[variants.selected].groupby(["problem_id", "family"]).size().unstack(fill_value=0)
    table["problems_with_4"] = table.family.map(lambda f: int((per_problem.get(f, pd.Series(dtype=int)) >= 4).sum()))
    table.to_csv(DERIVED / "g_m1.csv", index=False)
    print(markdown(table))

    problems = {p["problem_id"]: p for p in read_jsonl(INPUTS / "problems.jsonl")}
    lines = ["# Human check for G-M1", "", "Mark each variant `yes` if it asks the same question with the same answer "
             "as the original, else `no`, with a one-line reason. 10 per family, chosen by hash, not by quality.", ""]
    sample = variants[variants.selected].assign(h=lambda d: d.variant_id.map(lambda v: key(v)))
    for family in FAMILIES:
        for row in sample[sample.family == family].sort_values("h").head(10).itertuples():
            lines += [f"## {row.variant_id}", "", "**Original**", "", problems[row.problem_id]["text"], "",
                      "**Variant**", "", row.text, "", "Answer-preserving: `yes / no` — reason:", ""]
    (DERIVED / "human_check.md").write_text("\n".join(lines), encoding="utf-8")
    write_manifest()


def cmd_variant_requests(args: argparse.Namespace) -> None:
    problems = {p["problem_id"]: p for p in read_jsonl(INPUTS / "problems.jsonl")}
    base = grade(load_records(args.base_records))
    save(base, DERIVED / "graded_base.parquet")
    variants = pd.read_parquet(DERIVED / "variants.parquet")
    selected = variants[variants.selected].groupby("problem_id")
    eligible = base.groupby(["problem_id", "model_key"]).correct.sum()
    keyed = set(base.loc[base.gold.notna(), "problem_id"])
    requests = []
    for (pid, model), correct in eligible.items():
        if correct >= 1 and pid in selected.groups and pid in keyed:
            for v in selected.get_group(pid).itertuples():
                requests += [request("variants", model, problems[pid], v.variant_id, v.family, s, v.text + SUFFIX)
                             for s in range(VARIANT_K)]
    write_requests("variant_phase", requests)
    print(f"{int((eligible >= 1).sum())} of {len(eligible)} (problem, model) pairs solved at least once; "
          f"wrote {len(requests)} variant-phase requests")
    write_manifest()


def cmd_labels(args: argparse.Namespace) -> None:
    problems = {p["problem_id"]: p for p in read_jsonl(INPUTS / "problems.jsonl")}
    base = grade(load_records(args.base_records))
    var = grade(load_records(args.variant_records))
    save(var, DERIVED / "graded_variant_phase.parquet")
    rows, by_pair, empty = [], dict(list(var.groupby(["problem_id", "model_key"]))), var.iloc[:0]
    for (pid, model), part in base.groupby(["problem_id", "model_key"]):
        if part.gold.isna().all():
            continue
        p, v = problems[pid], by_pair.get((pid, model), empty)
        row = dict(problem_id=pid, model_key=model, split=p["split"], source=p["source"], template_id=p["template_id"],
                   template_overlaps_calibration=p["template_overlaps_calibration"], answer_source=p["answer_source"] or "consensus",
                   base_n=len(part), base_correct=int(part.correct.sum()), base_acc=float(part.correct.mean()),
                   base_truncated=float(part.truncated.mean()))
        drops = {}
        for family in FAMILIES:
            f = v[v.family == family]
            row[f"{family}_variants"], row[f"{family}_n"] = f.item_id.nunique(), len(f)
            row[f"{family}_acc"] = float(f.correct.mean()) if len(f) else None
            if len(f):
                drops[family] = row["base_acc"] - row[f"{family}_acc"]
        row["families_present"] = len(drops)
        row["max_drop"] = max(drops.values()) if drops else None
        row["max_drop_family"] = max(drops, key=drops.get) if drops else None
        # Fewer than 3 families leaves max_drop biased low, so no label (M3 protocol, Amendment 1).
        drop = row["max_drop"] if row["families_present"] >= MIN_FAMILIES else None
        row["label_official_cuts"] = None if drop is None else (True if drop <= 0.10 else False if drop >= 0.25 else None)
        rows.append(row)
    labels = pd.DataFrame(rows)
    labels.to_parquet(DERIVED / "labels.parquet", index=False)
    print(markdown(labels.groupby("model_key").agg(pairs=("problem_id", "size"), labelled=("max_drop", lambda d: int(d.notna().sum())),
                                                   robust=("label_official_cuts", lambda l: int((l == True).sum())),  # noqa: E712
                                                   spurious=("label_official_cuts", lambda l: int((l == False).sum()))).reset_index()))  # noqa: E712
    write_manifest()


# ---------------------------------------------------------------------------------------------

def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_jsonl(path: Path, rows: list[dict]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    print(f"wrote {path.relative_to(DATA.parent)} ({len(rows)} rows)")
    return path


def write_manifest() -> None:
    """sha256 of every input and request file, so both sides can prove they ran the same thing."""
    files = sorted(p for d in (INPUTS, REQUESTS) if d.exists() for p in d.glob("*") if p.is_file())
    manifest = {p.relative_to(DATA).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
    (DATA / "manifest.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")


def markdown(frame: pd.DataFrame) -> str:
    cell = lambda v: f"{v:.3f}" if isinstance(v, float) else str(v)  # noqa: E731
    lines = ["| " + " | ".join(map(str, frame.columns)) + " |", "|" + " --- |" * len(frame.columns)]
    return "\n".join(lines + ["| " + " | ".join(cell(v) for v in row) + " |" for row in frame.itertuples(index=False)])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("inputs", help="download pinned sources, write data/inputs and the first request files")
    s = sub.add_parser("summary", help="per-model health of any record files")
    s.add_argument("--records", nargs="+", required=True)
    s.add_argument("--out", help="also write this CSV and a graded parquet next to it")
    s = sub.add_parser("panel-requests", help="keys, candidate checks, and the panel_variants requests")
    s.add_argument("--generation-records", nargs="+", required=True)
    s.add_argument("--panel-records", nargs="+", required=True)
    s = sub.add_parser("accept", help="accepted variants, the G-M1 table and the human-check sample")
    s.add_argument("--panel-records", nargs="+", required=True)
    s = sub.add_parser("variant-requests", help="variant-phase requests for every (problem, model) solved at least once")
    s.add_argument("--base-records", nargs="+", required=True)
    s = sub.add_parser("labels", help="one row per (problem, model): base accuracy, per-family accuracy, max_drop")
    s.add_argument("--base-records", nargs="+", required=True)
    s.add_argument("--variant-records", nargs="+", required=True)
    args = parser.parse_args()
    {"inputs": cmd_inputs, "summary": cmd_summary, "panel-requests": cmd_panel_requests, "accept": cmd_accept,
     "variant-requests": cmd_variant_requests, "labels": cmd_labels}[args.command](args)


if __name__ == "__main__":
    main()
