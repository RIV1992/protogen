"""Recount annotated cards after blind review, without a model or network access."""

import argparse
import json
from pathlib import Path
import sys


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate key")
    return obj


def require(test, message):
    if not test:
        raise ValueError(message)


def label(s):
    return isinstance(s, str) and bool(s.strip())


def measure(card, checks):
    """Count all visible text, including row labels and a nonempty closing line."""
    fields = {"title", "rows", "foot", "scores"}
    require(isinstance(card, dict) and set(card) == fields, "invalid card")
    require(label(card["title"]) and isinstance(card["foot"], str), "invalid text")
    rows, scores = card["rows"], card["scores"]
    require(isinstance(rows, list) and rows, "empty rows")
    require(isinstance(scores, list) and len(scores) == checks and
            all(type(v) is int and v in (0, 1) for v in scores), "missing or invalid score")
    words = len(card["title"].split()) + len(card["foot"].split())
    for row in rows:
        require(isinstance(row, list) and len(row) == 2 and all(map(label, row)), "invalid row")
        words += sum(len(s.split()) for s in row)
    return words, len(rows), [i for i, v in enumerate(scores, 1) if not v]


def compare(data):
    require(isinstance(data, dict) and set(data) == {"arms", "repeats", "tasks"},
            "expected arms, repeats and tasks")
    arms, repeats, tasks = data["arms"], data["repeats"], data["tasks"]
    require(isinstance(arms, list) and len(arms) >= 2 and all(map(label, arms))
            and len(arms) == len(set(arms)), "expected distinct arms")
    require(type(repeats) is int and repeats > 0, "invalid repeat count")
    require(isinstance(tasks, dict) and tasks and all(map(label, tasks)), "empty tasks")
    metrics = ["words", "rows", "complete", "attempts", "met", "checks", "critical_misses"]
    totals = {a: dict.fromkeys(metrics, 0) for a in arms}
    by_task, failures = {}, []
    for key, spec in tasks.items():
        require(isinstance(spec, dict) and set(spec) == {"checks", "critical", "cards"},
                "invalid task")
        checks, critical, cards = spec["checks"], spec["critical"], spec["cards"]
        require(type(checks) is int and checks > 0, "invalid check count")
        require(isinstance(critical, list) and
                all(type(i) is int and 1 <= i <= checks for i in critical) and
                len(critical) == len(set(critical)), "invalid critical indices")
        require(isinstance(cards, dict) and set(cards) == set(arms), "incomplete comparison")
        by_task[key] = {}
        for arm in arms:
            batch = cards[arm]
            require(isinstance(batch, list) and len(batch) == repeats, "unequal repeats")
            result = by_task[key][arm] = dict.fromkeys(metrics, 0)
            for i, card in enumerate(batch, 1):
                words, rows, lost = measure(card, checks)
                blocked = sorted(set(lost).intersection(critical))
                if lost:
                    failures.append(dict(task=key, arm=arm, attempt=i, missed=lost, critical=blocked))
                values = (words, rows, int(not lost), 1, checks - len(lost), checks, len(blocked))
                for metric, value in zip(metrics, values, strict=True):
                    result[metric] += value
                    totals[arm][metric] += value
    return dict(by_task=by_task, totals=totals, failures=failures, scope="supplied_annotations_only")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    try:
        data = json.loads(parser.parse_args().input.read_text(encoding="utf-8"),
                          object_pairs_hook=unique)
        report = compare(data)
    except (ValueError, OSError, RecursionError) as error:
        print(json.dumps({"error": str(error)}), file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
