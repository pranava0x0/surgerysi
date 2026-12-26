# Read and use the ecosystem map

Open [the self-contained interactive map](ecosystem-map.html) locally in a browser. It needs no account, network service, CDN, analytics or paid API. Search an organization, person, project or geography; select an entity to see its sources, evidence stage, incoming/outgoing relationships and associated financing. The complete relationship table is keyboard-accessible even when the SVG is inconvenient to navigate.

The map includes **155 organizations, 68 people and 214 relationship records**. It is a documented network, not a market-share chart. Node size and position carry no quantitative meaning. Nodes with no verified relationship remain searchable. Each visible connection corresponds to a CSV record; multiple records can connect the same pair. No connections are inferred from co-appearance in a news article, shared interests or similarity of names.

Selected source-backed relationships illustrate the different edge meanings:

```mermaid
flowchart LR
  Stryker -->|conditional equity; E002| CMR
  Stryker -->|exclusive acquisition option; E002| CMR
  Sofinnova -->|financing; E001| Moon
  NVentures -->|financing; E001| Moon
  Eclipse -->|Series B; E013| ForSight
  ForSight -->|reported first-human investigator site; E038| AsianEye[Asian Eye Institute]
  Theator -->|research collaboration; E030| Mayo
  Mayo -->|named financing participant; E006| Theator
  SST[SST / Aimbient] -->|provider-reported deployment; E031| Duke
  ARPAH[ARPA-H] -->|conditional AIR performer award; S091| Stanford
  JHU[Johns Hopkins] -->|study coauthorship; S006| Stanford
  CUHK -->|dataset clinical collaboration; S026| PWH[Prince of Wales Hospital]
  HKUST -->|cardiac video coauthorship; S033| Guangdong[Guangdong Provincial People's Hospital]
```

This diagram is a deliberately selected view; the offline viewer and downloadable files contain the complete captured network. A manufacturer-reported site is not independently established effectiveness. A financing connection does not allocate the entire round to each investor. “Public professional involvement” can mean clinical collaboration, investigator role, executive position or named investment; read its description rather than assuming employment.

Data files:

- [institutions.csv](../data/institutions.csv): organization names, roles, projects, geography, dated stage, funding/person references and uncertainties.
- [people.csv](../data/people.csv): public professional roles and their source dates; no private contact information.
- [funding.csv](../data/funding.csv): 25 rounds, contributions, facilities, program envelopes, calls and grant acknowledgments. Blank amount means unverified, never zero. No grand total is meaningful.
- [ecosystem_edges.csv](../data/ecosystem_edges.csv): typed, dated relationships and source IDs.
- [ecosystem_graph.json](../data/ecosystem_graph.json): full graph plus compact source metadata for reuse.
- [ecosystem_sources.jsonl](../data/ecosystem_sources.jsonl): E001–E040 evidence records; S-prefixed references resolve through the project's core source ledger.

Identifiers are stable within their files. **R-prefixed edge IDs are file-scoped** and are unrelated to R-prefixed regulatory records. Entity references use I (organizations) and P (people); financing references use F. The missing I106 is an intentionally removed invalid placeholder, not missing research. Parent/subset financing relationships must be respected when analyzing values; currency conversions have not been applied.

Regenerate derived graph data and the HTML with `python3 audit/build_ecosystem.py` from the canonical AISurgery directory. The template is [audit/ecosystem_viewer_template.html](../audit/ecosystem_viewer_template.html). Regeneration uses local CSV/JSONL only and performs no network requests. Read the [ecosystem analysis](ecosystem.md) before interpreting the map as a comparison of clinical maturity.
