# Source notes

This release connects records derived from public source families that include:

- U.S. Food and Drug Administration recall, food, import-alert, and
  import-refusal records.
- U.S. Department of Agriculture food, organic-operation, meat-establishment,
  and related facility records.
- Occupational Safety and Health Administration inspection, citation, injury,
  and establishment records.
- U.S. Environmental Protection Agency Facility Registry Service records.
- National Weather Service alerts and geographic references.
- USAspending federal contract award records.
- Wisconsin and other Upper Midwest public facility, licensing, dairy,
  workforce-notice, and regulatory records.
- Public organization and product information used to connect named entities.

The repository is a transformed database compilation, not a mirror of any
single source. Source systems differ in scope, definitions, update cadence,
accuracy, and licensing. Before relying on a finding, locate and verify the
current record in the relevant authoritative system:

- FDA: https://www.fda.gov/
- USDA: https://www.usda.gov/
- OSHA: https://www.osha.gov/
- EPA FRS: https://www.epa.gov/frs
- National Weather Service: https://www.weather.gov/
- USAspending: https://www.usaspending.gov/
- Wisconsin DATCP public records: https://datcp.wi.gov/Pages/About_Us/PublicRecords.aspx

Individual state records may originate from other agency systems.

The current source tables and materialization counts are summarized in
[`data/source_resolution.csv`](data/source_resolution.csv). The
[resolution report](RESOLUTION.md) explains how 298,190 rows became 438,074
entity assertions, how those assertions were resolved into canonical nodes, and
why source rows cannot be interpreted as a one-to-one node count.
