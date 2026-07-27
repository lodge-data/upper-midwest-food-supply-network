# Dataset card

## Summary

The Upper Midwest Food Supply Network is a typed property graph assembled from
public regulatory, facility, commercial, geographic, weather, and government
contract records. It is designed for network exploration, path finding,
contingency research, and entity-resolution research.

| Field | Value |
| --- | --- |
| Release | 2026.07.26 |
| Snapshot date | 2026-07-26 |
| Nodes | 343,318 |
| Edges | 332,318 |
| Node types | 38 |
| Relationship types | 20 |
| Formats | UTF-8 CSV.gz, RDF 1.1 N-Quads.gz, Turtle |
| Graph model | Directed typed multigraph |
| Geographic emphasis | Wisconsin and the Upper Midwest |
| License | ODC-By 1.0 for the database compilation |

## Intended uses

- Investigating multi-step connections across public records.
- Generating supply-chain continuity and contingency hypotheses.
- Teaching graph analysis and visualization with a realistic heterogeneous
  network.
- Benchmarking entity resolution, relationship classification, path search,
  community detection, or graph retrieval.
- Finding records that warrant verification in authoritative source systems.

## Out-of-scope uses

- Treating the graph as a complete bill of materials, supplier ledger, or
  customer list.
- Making safety, employment, credit, insurance, legal, or regulatory decisions
  about a person or organization without independent verification.
- Assuming an edge proves causality, current ownership, or present-day
  operational dependence.
- Interpreting missing nodes or edges as evidence of absence.

## Construction

Public records were normalized into typed entities and relationships, resolved
across sources, and projected into a graph. The public release replaces
internal identifiers with deterministic snapshot-local IDs and excludes raw
properties, internal provenance locators, tenant and project identifiers,
credentials, and application code.

The graph includes both source-derived and resolution-derived assertions.
Parallel edges are retained. Layout coordinates and graph metrics were computed
from the released projection.

The latest materializations processed 298,190 rows from 51 source tables. They
produced 438,074 entity assertions and 178,112 relationship assertions before
cross-source resolution. See [the resolution report](RESOLUTION.md) for
source-family counts, edge provenance, definitions, and caveats.

The RDF representation uses named graphs to preserve all parallel relationship
assertions and contains 5,748,406 quads. Its vocabulary is released separately
in Turtle.

## Validation performed

The 2026.07.26 release passed these checks:

- 343,318 unique node IDs.
- 332,318 unique edge IDs.
- No blank node labels.
- No self-loop edges.
- Every edge endpoint resolves to a released node.
- No internal UUIDs, local filesystem paths, tenant IDs, project IDs, access
  tokens, or API credentials in the public files.
- Email-like strings in exported labels were redacted.
- Spreadsheet formula-leading labels were neutralized.
- Both compressed CSV files pass gzip integrity checks.
- All 5,748,406 N-Quads statements were parsed and loaded by Oxigraph.
- The Turtle vocabulary was parsed by an RDF standards implementation.

The validation establishes structural and release-safety properties. It does
not establish that every entity-resolution or relationship decision is
semantically correct.

## Known limitations

- Same-name or near-duplicate entities remain in some source families.
- Some relationships are inferred from identifiers, normalized names, facility
  records, or shared source context rather than directly declared by a company.
- Multiple source assertions can appear as parallel edges with the same
  endpoints and relationship type.
- Federal datasets widen the graph beyond its Upper Midwest focus.
- Public records have different update cadences and may be stale.
- Labels inherit capitalization, punctuation, and naming conventions from
  source systems.
- The release omits raw evidence and full record properties; use it as an index
  for investigation, not as the final evidence package.

## Maintenance

Corrections should identify the released node or edge, explain the issue, and
cite a public authoritative source. Accepted corrections will be reflected in
a subsequent dated release rather than silently rewriting this snapshot.
