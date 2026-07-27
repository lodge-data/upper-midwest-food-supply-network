# RDF release

The full network is available as RDF 1.1 N-Quads in
[`data/rdf/network.nq.gz`](data/rdf/network.nq.gz). The vocabulary is published
in Turtle as [`data/rdf/vocabulary.ttl`](data/rdf/vocabulary.ttl).

## Why N-Quads

The source graph is a directed multigraph. Multiple assertions can connect the
same nodes with the same relationship type. A flat RDF graph would collapse
those parallel assertions into one triple.

The N-Quads release preserves them:

- Node facts live in the named graph `#graph-nodes`.
- Each relationship triple lives in a named graph derived from its `edge_id`.
- Edge metadata lives in `#graph-edge-metadata`.
- Every edge resource is also represented as an `rdf:Statement`, with
  `rdf:subject`, `rdf:predicate`, and `rdf:object`.

This makes ordinary RDF traversal possible while retaining the identity and
metadata of all 332,318 released edge assertions.

## Scale

| Measure | Count |
| --- | ---: |
| Nodes | 343,318 |
| Relationship assertions | 332,318 |
| Node classes | 38 |
| Relationship predicates | 20 |
| N-Quads statements | 5,748,406 |

## IRI scheme

The repository URL is the release namespace:

```text
https://github.com/lodge-data/upper-midwest-food-supply-network
```

Examples:

```text
#node-n000270244
#edge-e000018643
#class-quality_incident
#relationship-documented_by_inspection
#property-pagerank
```

The identifiers are stable within release `2026.07.26`. They are not asserted
as external authoritative identifiers.

## Load it

Apache Jena:

```bash
gzip -dc data/rdf/network.nq.gz > /tmp/umfsn.nq
tdb2.tdbloader --loc /tmp/umfsn-tdb /tmp/umfsn.nq
```

Oxigraph:

```bash
uv run --with pyoxigraph python - <<'PY'
import gzip
from pyoxigraph import RdfFormat, Store

store = Store("/tmp/umfsn-oxigraph")
with gzip.open("data/rdf/network.nq.gz", "rb") as source:
    store.bulk_load(source, format=RdfFormat.N_QUADS)
store.flush()
PY
```

RDFLib can parse the release as an RDF dataset:

```python
import gzip
from rdflib import Dataset

dataset = Dataset()
with gzip.open("data/rdf/network.nq.gz", "rb") as source:
    dataset.parse(source=source, format="nquads")
```

For large repeated queries, use a disk-backed RDF store rather than holding the
entire dataset in memory.

## Example SPARQL

Ready-to-run query files live under [`examples/sparql`](examples/sparql),
including the verified 2017 BelGioioso incident-to-operator path.

Count nodes by type:

```sparql
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>

SELECT ?type (COUNT(?node) AS ?count)
WHERE {
  GRAPH <https://github.com/lodge-data/upper-midwest-food-supply-network#graph-nodes> {
    ?node rdf:type ?type .
  }
}
GROUP BY ?type
ORDER BY DESC(?count)
```

Find relationship assertions around a named organization:

```sparql
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT ?edge ?predicate ?other
WHERE {
  GRAPH <https://github.com/lodge-data/upper-midwest-food-supply-network#graph-nodes> {
    ?organization rdfs:label "BELGIOIOSO CHEESE INC" .
  }
  GRAPH ?edge {
    { ?organization ?predicate ?other }
    UNION
    { ?other ?predicate ?organization }
  }
  FILTER(STRSTARTS(
    STR(?edge),
    "https://github.com/lodge-data/upper-midwest-food-supply-network#edge-"
  ))
}
```

Find four-step paths without assuming relationship direction:

```sparql
SELECT ?start ?middle1 ?middle2 ?end
WHERE {
  GRAPH ?edge1 { ?start ?p1 ?middle1 }
  GRAPH ?edge2 { ?middle1 ?p2 ?middle2 }
  GRAPH ?edge3 { ?middle2 ?p3 ?end }
}
LIMIT 100
```

## Rebuild

The RDF release is deterministically generated from the CSV snapshot:

```bash
python3 scripts/build_rdf.py
```

The gzip timestamp is fixed, so identical CSV inputs produce identical
compressed output and checksums.
