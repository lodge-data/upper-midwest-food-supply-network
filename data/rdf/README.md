# RDF files

- [`network.nq.gz`](network.nq.gz) is the full 5,748,406-statement RDF 1.1
  N-Quads dataset.
- [`vocabulary.ttl`](vocabulary.ttl) defines the 38 classes, 20 relationship
  predicates, and 10 graph-metric or edge-metadata properties.

Parallel relationships are preserved as separate named graphs keyed by
`edge_id`. See the repository's [RDF guide](../../RDF.md) for the IRI scheme,
loading instructions, validation details, and SPARQL examples.

These files are deterministically generated from the CSV release:

```bash
python3 scripts/build_rdf.py
```
