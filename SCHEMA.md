# Schema

## `data/nodes.csv.gz`

| Column | Type | Description |
| --- | --- | --- |
| `node_id` | string | Snapshot-local ID, formatted as `n` plus nine digits |
| `label` | string | Canonical display label; email-like text is redacted |
| `entity_type` | string | Snake-case ontology type |
| `mention_count` | integer | Number of mentions consolidated into the entity |
| `degree` | integer | Total incident edges in the projected graph |
| `pagerank` | float | PageRank score within this release |
| `betweenness` | float | Betweenness centrality within this release |
| `community` | integer | Detected community assignment |
| `x` | float | Precomputed graph layout x-coordinate |
| `y` | float | Precomputed graph layout y-coordinate |

## `data/edges.csv.gz`

| Column | Type | Description |
| --- | --- | --- |
| `edge_id` | string | Snapshot-local ID, formatted as `e` plus nine digits |
| `source_node_id` | string | Directed edge source; references `nodes.node_id` |
| `target_node_id` | string | Directed edge target; references `nodes.node_id` |
| `relationship_type` | string | Snake-case relationship predicate |
| `source_community` | integer | Community of the source node |
| `target_community` | integer | Community of the target node |
| `intra_community` | boolean | `t` when both endpoints share a community |

## Graph semantics

The files represent a directed typed multigraph. More than one edge may have
the same source, target, and relationship type because the projection preserves
separate assertions. Consumers that require a simple graph should explicitly
aggregate parallel edges and retain their count.

IDs are stable only within this dated release. Use labels and authoritative
source identifiers—not row position—to reconcile entities across releases.

## RDF representation

[`data/rdf/network.nq.gz`](data/rdf/network.nq.gz) contains the same graph as an
RDF 1.1 dataset. Node facts use the `#graph-nodes` named graph. Each relationship
triple uses a named graph derived from its `edge_id`, and its statement metadata
uses `#graph-edge-metadata`.

The RDF vocabulary and datatypes are defined in
[`data/rdf/vocabulary.ttl`](data/rdf/vocabulary.ttl). See [RDF.md](RDF.md) for
the IRI scheme, loading commands, SPARQL examples, and multigraph semantics.

## Resolution summaries

[`data/source_resolution.csv`](data/source_resolution.csv) contains:

| Column | Description |
| --- | --- |
| `source_family` | Public source family |
| `source_tables` | Current ingested tables assigned to that family |
| `input_rows` | Current rows across those tables |
| `mapped_entity_assertions` | Entities emitted by the latest mappings before resolution |
| `mapped_relationship_assertions` | Relationships emitted by the latest mappings |
| `canonical_nodes_in_release` | Released nodes assigned to the surviving source representative |
| `failed_mapping_attempts` | Mapping attempts rejected for missing or invalid required identity values |

Failed mapping attempts are not necessarily discarded source rows because one
row can participate in multiple mappings.

[`data/edge_provenance.csv`](data/edge_provenance.csv) counts final edges from
tabular mappings, curated graph assertions, and adjudicated specialization
resolution.
