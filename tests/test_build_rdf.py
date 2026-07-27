from __future__ import annotations

import csv
import gzip
import tempfile
import unittest
from pathlib import Path

from scripts.build_rdf import build_nquads

NODE_FIELDS = [
    "node_id",
    "label",
    "entity_type",
    "mention_count",
    "degree",
    "pagerank",
    "betweenness",
    "community",
    "x",
    "y",
]
EDGE_FIELDS = [
    "edge_id",
    "source_node_id",
    "target_node_id",
    "relationship_type",
    "source_community",
    "target_community",
    "intra_community",
]


def write_gzip_csv(
    path: Path, fieldnames: list[str], rows: list[dict[str, str]]
) -> None:
    with gzip.open(path, "wt", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


class BuildRdfTest(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary_directory.name)
        self.nodes = self.root / "nodes.csv.gz"
        self.edges = self.root / "edges.csv.gz"
        write_gzip_csv(
            self.nodes,
            NODE_FIELDS,
            [
                {
                    "node_id": "n000000001",
                    "label": 'Facility "A"\nNorth',
                    "entity_type": "food_facility",
                    "mention_count": "2",
                    "degree": "1",
                    "pagerank": "0.5",
                    "betweenness": "0",
                    "community": "7",
                    "x": "1.25",
                    "y": "-3.5",
                },
                {
                    "node_id": "n000000002",
                    "label": "Operator B",
                    "entity_type": "organization",
                    "mention_count": "1",
                    "degree": "1",
                    "pagerank": "0.4",
                    "betweenness": "0",
                    "community": "8",
                    "x": "2",
                    "y": "4",
                },
            ],
        )
        write_gzip_csv(
            self.edges,
            EDGE_FIELDS,
            [
                {
                    "edge_id": "e000000001",
                    "source_node_id": "n000000002",
                    "target_node_id": "n000000001",
                    "relationship_type": "operates",
                    "source_community": "8",
                    "target_community": "7",
                    "intra_community": "f",
                }
            ],
        )

    def tearDown(self) -> None:
        self.temporary_directory.cleanup()

    def test_builds_deterministic_multigraph_nquads(self) -> None:
        first = self.root / "first.nq.gz"
        second = self.root / "second.nq.gz"

        first_count = build_nquads(self.nodes, self.edges, first)
        second_count = build_nquads(self.nodes, self.edges, second)

        self.assertEqual(first_count, 26)
        self.assertEqual(second_count, 26)
        self.assertEqual(first.read_bytes(), second.read_bytes())

        with gzip.open(first, "rt", encoding="utf-8") as handle:
            lines = handle.readlines()
        self.assertEqual(len(lines), 26)
        self.assertTrue(any(r"Facility \"A\"\nNorth" in line for line in lines))
        self.assertTrue(any("#edge-e000000001>" in line for line in lines))
        self.assertTrue(any("#relationship-operates>" in line for line in lines))
        self.assertTrue(any("#graph-edge-metadata>" in line for line in lines))

    def test_rejects_invalid_ontology_terms(self) -> None:
        write_gzip_csv(
            self.edges,
            EDGE_FIELDS,
            [
                {
                    "edge_id": "e000000001",
                    "source_node_id": "n000000002",
                    "target_node_id": "n000000001",
                    "relationship_type": "Invalid Relationship",
                    "source_community": "8",
                    "target_community": "7",
                    "intra_community": "f",
                }
            ],
        )

        with self.assertRaisesRegex(ValueError, "invalid relationship_type"):
            build_nquads(self.nodes, self.edges, self.root / "invalid.nq.gz")

    def test_rejects_missing_edge_endpoints(self) -> None:
        write_gzip_csv(
            self.edges,
            EDGE_FIELDS,
            [
                {
                    "edge_id": "e000000001",
                    "source_node_id": "n999999999",
                    "target_node_id": "n000000001",
                    "relationship_type": "operates",
                    "source_community": "8",
                    "target_community": "7",
                    "intra_community": "f",
                }
            ],
        )

        with self.assertRaisesRegex(ValueError, "absent from the node release"):
            build_nquads(self.nodes, self.edges, self.root / "invalid.nq.gz")


if __name__ == "__main__":
    unittest.main()
