"""Check reachability in one explicit, finite transition graph. Input is data only."""

import argparse
from collections import deque
import json
from pathlib import Path
import sys


def unique_fields(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError(f"duplicate field: {key!r}")
        result[key] = value
    return result


def label(value):
    if not isinstance(value, str) or not value or value.strip() != value:
        raise ValueError("use nonempty string labels without outer whitespace")
    value.encode("utf-8")  # Reject unpaired surrogates in escaped JSON strings.
    return value


def labels(data, field):
    values = data[field]
    if not isinstance(values, list):
        raise ValueError(f"{field} must be an array")
    names = {label(item) for item in values}
    if len(names) != len(values):
        raise ValueError(f"duplicate in {field}")
    return names


def check(data, expected=()):
    fields = {"states", "start", "edges", "require", "forbid"}
    if not isinstance(data, dict) or set(data) != fields:
        raise ValueError("expected exactly: states, start, edges, require, forbid")
    states = labels(data, "states")
    start = label(data["start"])
    required = labels(data, "require")
    forbidden = labels(data, "forbid")
    if not required and not forbidden and not expected:
        raise ValueError("no reachability claim")
    if required & forbidden:
        raise ValueError("the same state is both required and forbidden")
    if not ({start} | required | forbidden) <= states:
        raise ValueError("undeclared start or target")
    if not isinstance(data["edges"], list):
        raise ValueError("edges must be an array")
    graph = {state: [] for state in states}
    for i, edge in enumerate(data["edges"]):
        if not isinstance(edge, list) or len(edge) != 3:
            raise ValueError(f"edge {i}: expected [from, event, to]")
        source, event, target = map(label, edge)
        if source not in states or target not in states:
            raise ValueError(f"edge {i}: undeclared state")
        graph[source].append((event, target))

    # Expectations come from the source, independently of the drawn edges.
    checks = []
    for edge in expected:
        if not isinstance(edge, (tuple, list)) or len(edge) != 3:
            raise ValueError("expected transition needs source, event, destination")
        source, event, target = map(label, edge)
        if source not in states or target not in states:
            raise ValueError("expected transition uses an undeclared state")
        checks.append((source, event, target))

    # Visit once, in input order for ties. Never prune an edge because it is forbidden.
    queue = deque([start])
    parent = {start: None}
    while queue:
        source = queue.popleft()
        for event, target in graph[source]:
            if target not in parent:
                parent[target] = (source, event)
                queue.append(target)

    def witness(target):
        path = []
        while parent[target] is not None:
            source, event = parent[target]
            path.append([source, event, target])
            target = source
        return path[::-1]

    hits = [state for state in parent if state in forbidden]
    missing = sorted(required - parent.keys())
    # Keep one shortest witness. A zero-edge witness differs from no violation.
    example = {"state": hits[0], "path": witness(hits[0])} if hits else None
    result = {"scope": "supplied_graph_only", "start": start, "reachable": list(parent),
              "missing_required": missing, "reached_forbidden": hits,
              "counterexample": example, "holds": not (missing or hits)}
    if checks:
        # A goal reachable via a bypass says nothing about a particular branch.
        transitions = {tuple(edge) for edge in data["edges"]}
        failures = []
        for source, event, target in checks:
            if source not in parent:
                reason = "unreachable_source"
            elif (source, event, target) not in transitions:
                reason = "missing_transition"
            else:
                continue
            failures.append({"edge": [source, event, target], "reason": reason})
        result["failed_transitions"] = failures
        result["holds"] = result["holds"] and not failures
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--expect", nargs=3, action="append", default=[],
                        metavar=("FROM", "EVENT", "TO"),
                        help="require this exact transition from a reachable state (repeatable)")
    parser.add_argument("graph", type=Path, help="UTF-8 JSON graph")
    args = parser.parse_args()
    try:
        data = json.loads(args.graph.read_text(encoding="utf-8"), object_pairs_hook=unique_fields)
        result = check(data, args.expect)
    except (OSError, ValueError, RecursionError) as error:
        print(json.dumps({"error": str(error)}), file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["holds"] else 1


if __name__ == "__main__":
    sys.exit(main())
