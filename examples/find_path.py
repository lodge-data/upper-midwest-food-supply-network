#!/usr/bin/env python3
"""Find a short path in the released graph using only Python's standard library."""

from __future__ import annotations

import argparse
import csv
import gzip
from collections import defaultdict, deque
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NODES_PATH = ROOT / "data" / "nodes.csv.gz"
EDGES_PATH = ROOT / "data" / "edges.csv.gz"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start", required=True, help="Exact node ID or label text")
    parser.add_argument("--end", required=True, help="Exact node ID or label text")
    parser.add_argument("--max-depth", type=int, default=4, choices=range(1, 9))
    parser.add_argument(
        "--directed",
        action="store_true",
        help="Follow only the recorded edge direction (default: either direction)",
    )
    return parser.parse_args()


def load_nodes() -> dict[str, str]:
    with gzip.open(NODES_PATH, "rt", encoding="utf-8", newline="") as handle:
        return {row["node_id"]: row["label"] for row in csv.DictReader(handle)}


def resolve_node(query: str, labels: dict[str, str]) -> str:
    if query in labels:
        return query

    exact = [
        node_id
        for node_id, label in labels.items()
        if label.casefold() == query.casefold()
    ]
    if len(exact) == 1:
        return exact[0]
    if len(exact) > 1:
        choices = ", ".join(f"{node_id} ({labels[node_id]})" for node_id in exact[:10])
        raise SystemExit(f"Label is not unique. Use one of these node IDs: {choices}")

    partial = [
        node_id
        for node_id, label in labels.items()
        if query.casefold() in label.casefold()
    ]
    if len(partial) == 1:
        return partial[0]
    if not partial:
        raise SystemExit(f"No node label contains {query!r}")

    choices = ", ".join(f"{node_id} ({labels[node_id]})" for node_id in partial[:10])
    raise SystemExit(f"Query matched {len(partial)} nodes. Be more specific: {choices}")


def load_adjacency(
    directed: bool,
) -> dict[str, list[tuple[str, str, str, bool]]]:
    adjacency: dict[str, list[tuple[str, str, str, bool]]] = defaultdict(list)
    with gzip.open(EDGES_PATH, "rt", encoding="utf-8", newline="") as handle:
        for edge in csv.DictReader(handle):
            source = edge["source_node_id"]
            target = edge["target_node_id"]
            relationship = edge["relationship_type"]
            edge_id = edge["edge_id"]
            adjacency[source].append((target, relationship, edge_id, True))
            if not directed:
                adjacency[target].append((source, relationship, edge_id, False))
    return adjacency


def find_path(
    start: str,
    end: str,
    max_depth: int,
    adjacency: dict[str, list[tuple[str, str, str, bool]]],
) -> list[tuple[str, str, str, bool, str]] | None:
    queue = deque([(start, 0)])
    previous: dict[str, tuple[str, str, str, bool] | None] = {start: None}

    while queue:
        node_id, depth = queue.popleft()
        if node_id == end:
            break
        if depth >= max_depth:
            continue
        for neighbor, relationship, edge_id, forward in adjacency.get(node_id, []):
            if neighbor in previous:
                continue
            previous[neighbor] = (node_id, relationship, edge_id, forward)
            queue.append((neighbor, depth + 1))

    if end not in previous:
        return None

    path: list[tuple[str, str, str, bool, str]] = []
    current = end
    while previous[current] is not None:
        parent, relationship, edge_id, forward = previous[current]
        path.append((parent, relationship, edge_id, forward, current))
        current = parent
    path.reverse()
    return path


def main() -> None:
    args = parse_args()
    labels = load_nodes()
    start = resolve_node(args.start, labels)
    end = resolve_node(args.end, labels)
    adjacency = load_adjacency(args.directed)
    path = find_path(start, end, args.max_depth, adjacency)

    if path is None:
        raise SystemExit(f"No path found within {args.max_depth} steps")

    print(f"{start}: {labels[start]}")
    for source, relationship, edge_id, forward, target in path:
        arrow = (
            f"-[{relationship} / {edge_id}]->"
            if forward
            else f"<-[{relationship} / {edge_id}]-"
        )
        print(f"  {arrow} {target}: {labels[target]}")


if __name__ == "__main__":
    main()
