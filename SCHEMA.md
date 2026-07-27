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
