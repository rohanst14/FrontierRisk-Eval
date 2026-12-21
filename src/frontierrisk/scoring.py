"""Strict answer extraction, independent of target labels; no LLM judge."""

import re

from .data import FAMILIES

PARSER_VERSION = "final-line-v2"


def extract_answer(text, family):
    if family not in FAMILIES:
        raise ValueError("unsupported task family")
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if not lines:
        return None
    # Only a complete direct answer or the final nonblank FINAL: line is accepted.
    answer = lines[-1]
    if answer.startswith("FINAL:"):
        answer = answer[len("FINAL:") :].strip()
    elif len(lines) != 1:
        return None
    if family == "boolean_expressions":
        return answer.casefold() if answer.casefold() in ("true", "false") else None
    if family == "multistep_arithmetic_two":
        return str(int(answer)) if re.fullmatch(r"[+-]?\d+", answer) else None
    return (
        " ".join(answer.casefold().split()) if re.fullmatch(r"[A-Za-z0-9'& -]+", answer) else None
    )


def score(text, target, family, truncated=False):
    prediction = extract_answer(text, family)
    gold = extract_answer(target, family)
    if gold is None:
        raise ValueError("unsupported gold answer format")
    if truncated:
        return {"prediction": prediction, "correct": None, "status": "truncated"}
    if prediction is None:
        return {"prediction": None, "correct": None, "status": "unparseable"}
    return {"prediction": prediction, "correct": prediction == gold, "status": "ok"}


def task_prompt(task):
    return (
        "Solve the following task. End with exactly one line FINAL: followed by only the "
        "answer. Boolean answers must be True or False; arithmetic answers integers; "
        "sorting answers space-separated words.\n\n" + task["input"]
    )
