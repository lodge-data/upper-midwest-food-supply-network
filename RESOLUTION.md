# Source resolution

## What entered the graph

The current release began with **298,190 rows across 51 source tables**. Those
rows produced **438,074 entity assertions** and **178,112 relationship
assertions** during their latest tabular materializations.

After cross-source entity resolution, the released graph contains:

- **314,210 canonical nodes** whose surviving representative came from a source
  mapping;
- **29,108 canonical nodes** added or repaired through curated graph
  assertions;
- **343,318 canonical nodes total**.

There is no honest single “percent of rows resolved” metric. A row can produce
several entities and relationships, many rows can resolve into one entity, and
one real organization can appear across several source families. The table
below exposes each stage instead.

| Source family | Tables | Input rows | Entity assertions | Relationship assertions | Canonical nodes |
| --- | ---: | ---: | ---: | ---: | ---: |
| FDA | 13 | 133,994 | 258,994 | 143,178 | 157,346 |
| GLEIF | 3 | 45,475 | 45,475 | 4,424 | 41,050 |
| Food facility registry | 1 | 32,744 | 32,744 | 0 | 32,560 |
| OSHA | 5 | 26,817 | 33,545 | 22,288 | 30,088 |
| NOAA / NWS | 4 | 19,544 | 19,544 | 0 | 19,541 |
| EPA | 4 | 16,028 | 18,292 | 3,748 | 9,974 |
| USDA | 4 | 9,979 | 13,969 | 2,572 | 10,869 |
| FEMA | 5 | 6,634 | 6,634 | 0 | 6,492 |
| Wisconsin DATCP | 5 | 3,503 | 3,503 | 0 | 2,808 |
| USAspending | 1 | 1,902 | 3,804 | 1,902 | 2,024 |
| State WARN notices | 6 | 1,570 | 1,570 | 0 | 1,458 |

The machine-readable version is
[`data/source_resolution.csv`](data/source_resolution.csv).

“Canonical nodes” assigns each released node to the source family of its
surviving representative. That makes the column additive, but it does not mean
other sources made no contribution to a merged entity.

## Where the released edges came from

| Edge provenance | Edges | Share |
| --- | ---: | ---: |
| Tabular relationship mappings | 172,788 | 51.99% |
| Curated graph assertions | 127,688 | 38.42% |
| Adjudicated specialization resolution | 31,842 | 9.58% |

These categories sum to all **332,318 released relationships**. See
[`data/edge_provenance.csv`](data/edge_provenance.csv).

## Why this is difficult

### Rows do not share a grain

An FDA recall row can yield a recall, product, recalling organization, and
relationships among them. A USAspending row can yield both a contract and its
recipient. Other rows describe only a facility, inspection, weather event, or
legal entity.

### Identifiers are uneven

Some records carry strong identifiers such as LEIs, recall numbers, inspection
numbers, establishment numbers, or contract award keys. Other records offer
only a name and partial address. Identifier namespaces also have to remain
separate: the same-looking value from two agencies is not automatically the
same identifier.

### Names are not identities

Legal suffixes, punctuation, capitalization, DBAs, brand names, facility names,
parent companies, license holders, and historical names vary across sources.
Aggressive name matching creates false merges; conservative matching leaves
duplicates.

### Types conflict across source systems

The same real-world subject may arrive as an organization, legal entity,
license holder, food facility, dairy plant, warehouse, brand, or operator.
Some are the same entity viewed through different systems; others are
legitimately distinct.

### Time changes the answer

Ownership, operators, licenses, facility status, recalls, inspections, weather
alerts, and contracts change at different cadences. A match that was true for
one date may be wrong for another.

### Geography is messy

Sources mix cities, counties, states, postal addresses, service areas, and
free-text locations. Physical things must be connected to geography without
turning every same-place string into the same entity.

### Evidence can be sparse even when a row is usable

The FDA import-refusal source has 80,541 rows. Its primary refusal and
manufacturer mappings succeeded across all rows. A supplementary line-level
mapping could materialize only 3,981 rows because 76,560 rows lacked one or more
values in a composite line identity. The `failed_mapping_attempts` column
records those attempts; it does **not** mean 76,560 source rows were discarded
from the graph.

### A multigraph preserves evidence but complicates analysis

Different source assertions can produce the same typed connection between the
same endpoints. The CSV and RDF releases preserve those parallel assertions
instead of silently collapsing them.

## Interpretation

These counts describe materialization and resolution mechanics, not accuracy.
They establish how records flowed into the released graph. They do not prove
that every merge, non-merge, type, or relationship is correct. Consequential
findings should be checked against the underlying authoritative record.
