#!/usr/bin/env python3
"""Build the release's RDF 1.1 N-Quads and vocabulary from the CSV snapshot."""

from __future__ import annotations

import argparse
import csv
import gzip
import io
import json
import re
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
RDF_DIR = DATA_DIR / "rdf"
BASE = "https://github.com/lodge-data/upper-midwest-food-supply-network"
VOCAB = f"{BASE}#"
NODES_GRAPH = f"{BASE}#graph-nodes"
EDGE_METADATA_GRAPH = f"{BASE}#graph-edge-metadata"
TYPE_PATTERN = re.compile(r"^[a-z][a-z0-9_]*$")
NODE_ID_PATTERN = re.compile(r"^n[0-9]{9}$")
EDGE_ID_PATTERN = re.compile(r"^e[0-9]{9}$")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--nodes", type=Path, default=DATA_DIR / "nodes.csv.gz")
    parser.add_argument("--edges", type=Path, default=DATA_DIR / "edges.csv.gz")
    parser.add_argument("--output-dir", type=Path, default=RDF_DIR)
    return parser.parse_args()


def iri(value: str) -> str:
    return f"<{value}>"


def resource(kind: str, identifier: str) -> str:
    return iri(f"{BASE}#{kind}-{quote(identifier, safe='')}")


def vocab(term: str) -> str:
    return iri(f"{VOCAB}{quote(term, safe='')}")


def string_literal(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def typed_literal(value: str, datatype: str) -> str:
    return f"{string_literal(value)}^^{iri(datatype)}"


def validate_type(value: str, field: str) -> None:
    if not TYPE_PATTERN.fullmatch(value):
        raise ValueError(f"invalid {field}: {value!r}")


def validate_id(value: str, pattern: re.Pattern[str], field: str) -> None:
    if not pattern.fullmatch(value):
        raise ValueError(f"invalid {field}: {value!r}")


def write_quad(
    output: io.TextIOBase,
    subject: str,
    predicate: str,
    obj: str,
    graph: str,
) -> None:
    output.write(f"{subject} {predicate} {obj} {iri(graph)} .\n")


@contextmanager
def open_deterministic_gzip(path: Path) -> Iterator[io.TextIOWrapper]:
    with (
        path.open("wb") as raw,
        gzip.GzipFile(
            filename="",
            mode="wb",
            fileobj=raw,
            compresslevel=9,
            mtime=0,
        ) as compressed,
        io.TextIOWrapper(compressed, encoding="utf-8", newline="\n") as output,
    ):
        yield output


def build_nquads(nodes_path: Path, edges_path: Path, output_path: Path) -> int:
    rdf_type = iri("http://www.w3.org/1999/02/22-rdf-syntax-ns#type")
    rdf_statement = iri("http://www.w3.org/1999/02/22-rdf-syntax-ns#Statement")
    rdf_subject = iri("http://www.w3.org/1999/02/22-rdf-syntax-ns#subject")
    rdf_predicate = iri("http://www.w3.org/1999/02/22-rdf-syntax-ns#predicate")
    rdf_object = iri("http://www.w3.org/1999/02/22-rdf-syntax-ns#object")
    rdfs_label = iri("http://www.w3.org/2000/01/rdf-schema#label")
    xsd_integer = "http://www.w3.org/2001/XMLSchema#integer"
    xsd_double = "http://www.w3.org/2001/XMLSchema#double"
    xsd_boolean = "http://www.w3.org/2001/XMLSchema#boolean"
    quad_count = 0
    node_ids: set[str] = set()
    edge_ids: set[str] = set()

    with open_deterministic_gzip(output_path) as output:
        with gzip.open(nodes_path, "rt", encoding="utf-8", newline="") as nodes:
            for row in csv.DictReader(nodes):
                node_id = row["node_id"]
                validate_id(node_id, NODE_ID_PATTERN, "node_id")
                if node_id in node_ids:
                    raise ValueError(f"duplicate node_id: {node_id}")
                node_ids.add(node_id)
                validate_type(row["entity_type"], "entity_type")
                if not row["label"].strip():
                    raise ValueError(f"blank label for node_id: {node_id}")
                node = resource("node", node_id)
                node_type = vocab(f"class-{row['entity_type']}")
                values = (
                    (rdf_type, node_type),
                    (rdfs_label, string_literal(row["label"])),
                    (
                        vocab("property-mention_count"),
                        typed_literal(row["mention_count"], xsd_integer),
                    ),
                    (
                        vocab("property-degree"),
                        typed_literal(row["degree"], xsd_integer),
                    ),
                    (
                        vocab("property-pagerank"),
                        typed_literal(row["pagerank"], xsd_double),
                    ),
                    (
                        vocab("property-betweenness"),
                        typed_literal(row["betweenness"], xsd_double),
                    ),
                    (
                        vocab("property-community"),
                        typed_literal(row["community"], xsd_integer),
                    ),
                    (vocab("property-x"), typed_literal(row["x"], xsd_double)),
                    (vocab("property-y"), typed_literal(row["y"], xsd_double)),
                )
                for predicate, obj in values:
                    write_quad(output, node, predicate, obj, NODES_GRAPH)
                    quad_count += 1

        with gzip.open(edges_path, "rt", encoding="utf-8", newline="") as edges:
            for row in csv.DictReader(edges):
                edge_id = row["edge_id"]
                validate_id(edge_id, EDGE_ID_PATTERN, "edge_id")
                if edge_id in edge_ids:
                    raise ValueError(f"duplicate edge_id: {edge_id}")
                edge_ids.add(edge_id)
                for field in ("source_node_id", "target_node_id"):
                    validate_id(row[field], NODE_ID_PATTERN, field)
                    if row[field] not in node_ids:
                        raise ValueError(
                            f"{field} {row[field]!r} is absent from the node release"
                        )
                if row["intra_community"] not in {"t", "f"}:
                    raise ValueError(
                        "intra_community must use the CSV boolean values 't' or 'f'"
                    )
                validate_type(row["relationship_type"], "relationship_type")
                source = resource("node", row["source_node_id"])
                target = resource("node", row["target_node_id"])
                edge = resource("edge", edge_id)
                relationship = vocab(f"relationship-{row['relationship_type']}")
                edge_graph = f"{BASE}#edge-{edge_id}"

                write_quad(output, source, relationship, target, edge_graph)
                quad_count += 1
                values = (
                    (rdf_type, rdf_statement),
                    (rdf_subject, source),
                    (rdf_predicate, relationship),
                    (rdf_object, target),
                    (
                        vocab("property-source_community"),
                        typed_literal(row["source_community"], xsd_integer),
                    ),
                    (
                        vocab("property-target_community"),
                        typed_literal(row["target_community"], xsd_integer),
                    ),
                    (
                        vocab("property-intra_community"),
                        typed_literal(
                            "true" if row["intra_community"] == "t" else "false",
                            xsd_boolean,
                        ),
                    ),
                )
                for predicate, obj in values:
                    write_quad(output, edge, predicate, obj, EDGE_METADATA_GRAPH)
                    quad_count += 1

    return quad_count


def title(value: str) -> str:
    return value.replace("_", " ").title()


def build_vocabulary(output_path: Path) -> None:
    with (DATA_DIR / "entity_types.csv").open(encoding="utf-8", newline="") as handle:
        entity_types = [row["entity_type"] for row in csv.DictReader(handle)]
    with (DATA_DIR / "relationship_types.csv").open(
        encoding="utf-8", newline=""
    ) as handle:
        relationship_types = [
            row["relationship_type"] for row in csv.DictReader(handle)
        ]

    lines = [
        f"@base <{BASE}> .",
        f"@prefix lodge: <{VOCAB}> .",
        "@prefix dcterms: <http://purl.org/dc/terms/> .",
        "@prefix owl: <http://www.w3.org/2002/07/owl#> .",
        "@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .",
        "@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .",
        "@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .",
        "",
        "lodge:ontology a owl:Ontology ;",
        '    dcterms:title "Upper Midwest Food Supply Network vocabulary" ;',
        '    dcterms:issued "2026-07-26"^^xsd:date ;',
        f"    rdfs:isDefinedBy <{BASE}> .",
        "",
    ]
    for entity_type in entity_types:
        validate_type(entity_type, "entity_type")
        lines.extend(
            [
                f"lodge:class-{entity_type} a rdfs:Class ;",
                f"    rdfs:label {string_literal(title(entity_type))} .",
                "",
            ]
        )
    for relationship_type in relationship_types:
        validate_type(relationship_type, "relationship_type")
        lines.extend(
            [
                f"lodge:relationship-{relationship_type} a rdf:Property ;",
                f"    rdfs:label {string_literal(title(relationship_type))} .",
                "",
            ]
        )

    properties = {
        "mention_count": ("Mention count", "xsd:integer"),
        "degree": ("Degree", "xsd:integer"),
        "pagerank": ("PageRank", "xsd:double"),
        "betweenness": ("Betweenness centrality", "xsd:double"),
        "community": ("Community", "xsd:integer"),
        "x": ("Layout x-coordinate", "xsd:double"),
        "y": ("Layout y-coordinate", "xsd:double"),
        "source_community": ("Source community", "xsd:integer"),
        "target_community": ("Target community", "xsd:integer"),
        "intra_community": ("Intra-community relationship", "xsd:boolean"),
    }
    for name, (label, datatype) in properties.items():
        lines.extend(
            [
                f"lodge:property-{name} a rdf:Property ;",
                f"    rdfs:label {string_literal(label)} ;",
                f"    rdfs:range {datatype} .",
                "",
            ]
        )

    output_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    args = parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    output_path = args.output_dir / "network.nq.gz"
    quad_count = build_nquads(args.nodes, args.edges, output_path)
    build_vocabulary(args.output_dir / "vocabulary.ttl")
    print(f"wrote {quad_count:,} quads to {output_path}")


if __name__ == "__main__":
    main()
