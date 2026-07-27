# Upper Midwest Food Supply Network

A public, analysis-ready network of facilities, operators, products, inspections,
enforcement actions, recalls, contracts, weather events, and the relationships
between them.

**343,318 nodes · 332,318 edges · 38 node types · 20 relationship types**

[Explore the live graph in Lodge](https://lodgeplatform.com/embed/exemb_6ea24564bc317d3b45c31b8803fce86229be8ad30246ac21)
· [Build your own network](https://joinlodge.com/)

![A projection of the released Upper Midwest Food Supply Network](assets/network-preview.png)

![Release](https://img.shields.io/badge/release-2026.07.26-111827)
![Data license](https://img.shields.io/badge/data%20license-ODC--By%201.0-2563eb)
![Files](https://img.shields.io/badge/files-CSV.gz-0f766e)

## What is here

This snapshot connects public records that are usually searched one system at a
time. Its value is in the paths between records:

- weather event → geographic area → facility → operator;
- workplace incident → inspection → facility → operator → sister facilities;
- recall → product → organization → other facilities;
- contract → award recipient → organization → operating footprint;
- import or enforcement action → affected organization or product → related
  facilities.

The graph can help generate and investigate questions such as:

- Which operators and downstream records sit two or three steps away from a
  weather event in Brown County?
- If a facility is disrupted, which organizations, products, contracts, or
  regulatory records share its surrounding network?
- Which sister facilities are connected to an operator involved in a specific
  OSHA inspection?
- Where do enforcement, recall, weather, and facility records converge on the
  same organization?
- Which nodes act as bridges between otherwise separate regional clusters?

These are investigative leads, not forecasts. Confirm consequential findings
against the underlying authoritative records.

## Download

| File | Contents | Rows |
| --- | --- | ---: |
| [`data/nodes.csv.gz`](data/nodes.csv.gz) | Nodes, types, graph metrics, layout coordinates | 343,318 |
| [`data/edges.csv.gz`](data/edges.csv.gz) | Directed typed relationships | 332,318 |
| [`data/rdf/network.nq.gz`](data/rdf/network.nq.gz) | Full RDF 1.1 dataset with edge identity preserved | 5,748,406 quads |
| [`data/rdf/vocabulary.ttl`](data/rdf/vocabulary.ttl) | Classes, predicates, and metric properties | 68 terms |
| [`data/entity_types.csv`](data/entity_types.csv) | Counts by node type | 38 |
| [`data/relationship_types.csv`](data/relationship_types.csv) | Counts by relationship type | 20 |
| [`data/source_resolution.csv`](data/source_resolution.csv) | Resolution counts by source family | 11 |
| [`data/edge_provenance.csv`](data/edge_provenance.csv) | Released edges by construction path | 3 |

SHA-256 hashes are recorded in [`CHECKSUMS.sha256`](CHECKSUMS.sha256).

The CSV files are about 12 MB compressed; the complete RDF dataset is about
37 MB compressed. Both use dataset-local IDs. They contain no Lodge tenant IDs,
project IDs, source locators, internal UUIDs, credentials, or application code.

## Quick start

No package is required to inspect the files:

```bash
gzip -dc data/nodes.csv.gz | head
gzip -dc data/edges.csv.gz | head
```

Find a short path using only Python's standard library:

```bash
python3 examples/find_path.py \
  --start n000270244 \
  --end n000001661 \
  --max-depth 4
```

That verified example follows a 2017 amputation incident to OSHA inspection
`1200968.015`, the inspected BelGioioso facility, and its licensed operator.

For NetworkX:

```python
import csv
import gzip
import networkx as nx

graph = nx.MultiDiGraph()
with gzip.open("data/edges.csv.gz", "rt", newline="") as handle:
    for edge in csv.DictReader(handle):
        graph.add_edge(
            edge["source_node_id"],
            edge["target_node_id"],
            key=edge["edge_id"],
            relationship_type=edge["relationship_type"],
        )
```

For serious analysis, load both files with a CSV-aware reader such as pandas,
Polars, DuckDB, or the included standard-library example. The labels contain
valid commas and occasional line breaks, so line-oriented parsing is not safe.

RDF users can load the N-Quads release with Apache Jena, Oxigraph, RDFLib, or
another RDF 1.1 dataset implementation. Named graphs preserve parallel edge
assertions that a flat triple graph would collapse. See the
[RDF guide](RDF.md).

## How the records resolved

The release began with **298,190 rows from 51 source tables**. Their latest
materializations produced **438,074 entity assertions** and **178,112
relationship assertions**. Resolution produced **314,210 source-backed
canonical nodes**, which combine with **29,108 curated graph nodes** to form the
343,318-node release.

That is deliberately not presented as a single “resolution rate”: one source
row can produce several entities and relationships, while many rows and sources
can converge on one canonical entity.

| Source family | Input rows | Entity assertions | Canonical nodes |
| --- | ---: | ---: | ---: |
| FDA | 133,994 | 258,994 | 157,346 |
| GLEIF | 45,475 | 45,475 | 41,050 |
| Food facility registry | 32,744 | 32,744 | 32,560 |
| OSHA | 26,817 | 33,545 | 30,088 |
| NOAA / NWS | 19,544 | 19,544 | 19,541 |
| EPA | 16,028 | 18,292 | 9,974 |
| USDA | 9,979 | 13,969 | 10,869 |
| FEMA | 6,634 | 6,634 | 6,492 |
| Wisconsin DATCP | 3,503 | 3,503 | 2,808 |
| USAspending | 1,902 | 3,804 | 2,024 |
| State WARN notices | 1,570 | 1,570 | 1,458 |

The [resolution report](RESOLUTION.md) defines every column, explains the FDA
mapping failures without mislabeling them as discarded rows, breaks down edge
provenance, and describes why cross-source resolution is difficult.

## Read this before using it

This is a **research preview**, not a certified operational dependency map.
The graph is structurally validated, but source records and resolution decisions
can be incomplete or wrong.

- A node is a resolved record, not a guarantee that every same-name record has
  been merged.
- Parallel edges are preserved because multiple source assertions can produce
  the same typed connection.
- Geographic coverage is strongest in the Upper Midwest, while several federal
  datasets introduce national and international records.
- Graph metrics and coordinates describe this release only and may change in a
  later snapshot.
- Absence of a relationship is not evidence that the relationship does not
  exist.

See the [dataset card](DATASET_CARD.md), [schema](SCHEMA.md),
[source notes](SOURCES.md), and [resolution report](RESOLUTION.md) for details.

## Report a correction

Open a [data correction issue](https://github.com/lodge-data/upper-midwest-food-supply-network/issues/new?template=data-correction.yml)
with the affected `node_id` or `edge_id`, the proposed correction, and a public
source. Please do not post private or personal information.

## License and attribution

The database compilation is made available under the
[Open Data Commons Attribution License 1.0](LICENSE). Attribute it as:

> Upper Midwest Food Supply Network, Lodge Data, release 2026.07.26.

Individual source records remain subject to the terms of their originating
publishers. Names and marks belong to their respective owners.
