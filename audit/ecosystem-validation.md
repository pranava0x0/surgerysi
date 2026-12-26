# Ecosystem validation

Snapshot and checks: 26 December 2026. Scope is the ecosystem agent's files; the root project performs the integrated source, privacy, local-link and package-hash review separately.

**Passed:** `python3 audit/validate_ecosystem.py` verifies unique file-scoped IDs; organization/person/financing/source references; positive documented amounts with explicit currency; graph JSON parity with CSVs; all source references in the two ecosystem Markdown reports; absent external script/network APIs; JavaScript syntax; and rendering all **234 entity selections** under a minimal DOM stub. The separate [Chromium test](map_smoke.py) checked search, keyboard navigation, filtering, selected headings and viewport overflow across all 234 selections at 390, 900 and 1366 pixels after fixing grid overflow. Graph and table regions scroll locally. Screen-reader and clinical validation remain outside scope.

Final captured counts: **159 organizations, 75 people, 32 financing/grant records, 232 edges, 61 E-prefixed sources**. The organization count includes 63 separately classified investors/funders and 33 company-related nodes, including Jmees. I106 was removed as an invalid inferred placeholder; valid stable IDs were preserved. R-prefixed edge IDs are file-scoped and separate from regulatory tracker identifiers.

Manual claim checks preserved the following material distinctions:

- Stryker's CMR financing is conditional; acquisition option is not completed acquisition.
- Caresyntax's $180m headline combines $80m equity and up-to-$100m debt. Syndicate membership does not establish allocation between components. Redirected source and successor-asset uncertainty are visible.
- British Patient Capital's Proximie contribution and Angelini/EIB's MMI contribution overlap parent rounds. Theator and Virtual Incision extension amounts are incremental, not the cumulative total again.
- AIR and SAVE program envelopes, a Foundation per-project call ceiling, and acknowledged grants with unknown amounts remain different event types. No cross-currency grand total is calculated.
- Hominis/Anovo branding is distinguished from the original FDA decision model; later MIRA and Dexter labels were checked separately. ForSight's first-human statement is developer-reported robot assistance, not verified clinical autonomy or commercial authorization.
- Provider announcements and investor-affiliated research remain distinguishable from independent outcome evidence. Memoized historical executive roles do not become current-role assertions; Osso's current role change was verified.

No protected full source material, images, patient-level records, private contact details, credentials or accounts were collected for these files. Original source bytes were not archived, so there are no original-byte hashes to claim. Derived-file hashes belong to the root package manifest. The standalone HTML embeds derived facts and source metadata only and requires no network services. Source links do contact their original hosts if a user chooses to open them.

Remaining limits: this is a purposive research sample, not a complete global census; roles and financing are dated; issuer/provider claims generally lack independent replication; E001 has redirected/rendered-summary limitations; E004 and E029 retain indexed evidence limitations. Most primary pages were read at selected relevant sections. Unknown investor allocations, undisbursed ceilings, non-US regulator records and latest corporate continuity remain open. Structural validation does not certify clinical efficacy, legal status, investment value or every source-to-claim interpretation.
