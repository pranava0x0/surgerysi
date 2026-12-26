# Initial public-metadata provenance audit

This is a small completed documentary audit, not a data-file comparison. The [relation table](../data/dataset_relations.csv) records three published cross-split overlap examples and one parent/derivative relation [S062](https://github.com/CAMMA-public/camma_dataset_overlaps) [S086](https://ftp.itec.aau.at/datasets/ENID/index.html). It is deliberately a selected inventory; no raw video, patient identifiers or source repository scripts were downloaded or executed.

The resulting measurement lesson is concrete: a training set and a nominally different test dataset can share source cases. Any future study using these families should establish case independence before interpreting an external-test score. Dataset names and release filenames alone do not establish independence.

Next, a permission-compatible metadata audit could add complete release-version mappings, nonidentifying case groups and uncertain relations. An absent mapping must remain unknown; it is not evidence that there is no overlap. The source repository's own split conventions should be pinned before carrying counts to a newer release.

This audit does not allege that a particular published model was contaminated. That claim would require its actual training corpus, release version and evaluation split. The table identifies relationships that make such an audit necessary.
