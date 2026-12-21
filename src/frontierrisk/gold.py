"""Deterministic independent checks of three algorithmic BBH answer families."""

import ast
import re


def boolean_answer(text):
    expression = text.removesuffix(" is")

    def visit(node):
        if isinstance(node, ast.Constant) and type(node.value) is bool:
            return node.value
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
            return not visit(node.operand)
        if isinstance(node, ast.BoolOp) and isinstance(node.op, (ast.And, ast.Or)):
            values = [visit(x) for x in node.values]
            return all(values) if isinstance(node.op, ast.And) else any(values)
        raise ValueError("unrecognized Boolean grammar")

    return str(visit(ast.parse(expression, mode="eval").body))


def navigation_answer(text):
    commands = re.findall(r"(?:Take|Turn)[^.]+\.", text)
    if not commands:
        raise ValueError("missing navigation commands")
    x, y, facing = 0, 0, 0  # north, east, south, west
    vectors = [(0, 1), (1, 0), (0, -1), (-1, 0)]
    for command in commands:
        turn = re.fullmatch(r"Turn (left|right|around)\.", command)
        step = re.fullmatch(r"Take (\d+) steps?(?: (forward|backward|left|right))?\.", command)
        if turn:
            facing = (facing + {"left": -1, "right": 1, "around": 2}[turn[1]]) % 4
        elif step:
            direction = step[2] or "forward"
            offset = {"forward": 0, "backward": 2, "left": -1, "right": 1}[direction]
            dx, dy = vectors[(facing + offset) % 4]
            x += int(step[1]) * dx
            y += int(step[1]) * dy
        else:
            raise ValueError("unrecognized navigation command")
    return "Yes" if (x, y) == (0, 0) else "No"


def lies_answer(text):
    text = text.removeprefix("Question: ")
    facts, query = text.rsplit(" Does ", 1)
    query = re.fullmatch(r"(\w+) tell the truth\?", query)
    if query is None:
        raise ValueError("unrecognized truth query")
    truth = {}
    for sentence in facts.strip().split(". "):
        sentence = sentence.rstrip(".")
        base = re.fullmatch(r"(\w+) (tells the truth|lies)", sentence)
        claim = re.fullmatch(r"(\w+) says (\w+) (tells the truth|lies)", sentence)
        if base:
            truth[base[1]] = base[2] == "tells the truth"
        elif claim and claim[2] in truth:
            truth[claim[1]] = truth[claim[2]] == (claim[3] == "tells the truth")
        else:
            raise ValueError("unrecognized or out-of-order truth claim")
    return "Yes" if truth[query[1]] else "No"


def solve(task):
    solvers = {
        "boolean_expressions": boolean_answer,
        "navigate": navigation_answer,
        "web_of_lies": lies_answer,
    }
    return solvers[task["family"]](task["input"])
