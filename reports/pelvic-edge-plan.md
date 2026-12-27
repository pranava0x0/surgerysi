# PX1 · Can overlap certify relative edge motion?

AISurgery · 27 December 2026 UTC · [Measurement motivation](https://doi.org/10.1002/mp.16389) · [Cine motivation](https://pubmed.ncbi.nlm.nih.gov/38185941/)

Local design recorded after reasoning about the expected failure mechanisms and before the grid run. No external timestamp or unseen participant sample. Exhaust all conditions. No fitting, post-result selection or model evaluation. Only integer-coordinate geometric masks. Never load a scan, participant record or source polygon.

## Two-frame contrast

Use a filled ellipse with integer radii x ∈ {19, 22, 25, 28, 31, 34}, y ∈ {12, 15, 18, 21} and a separate 13 × 13 square reference. Positive y points down. At frame two shift both by −6 or +6 pixels and move the ellipse another −3 relative to the square. Add a centered rectangular tab just outside the ellipse’s vertical extent. Fully cross widths 1, 3, 5, 9 and heights 6, 10, 14. Evaluate the following five cases on each layout.

* Extra attached tab below, absent in truth.
* Equal-area attached tab above, absent in truth.
* Equal-area detached tab below with one empty row, absent in truth.
* Genuine attached tab below. The reader sees the exact same masks as the first case. Truth now includes the tab.
* Clean masks, no tab. Retain one per layout and common shift, without duplicating over tab sizes.

Truth is change in maximum target y minus change in reference centroid y. Truth never uses the estimated masks. Primary reference bias is zero. Repeat all cases with the observed reference alone offset at frame two by −4 or +4 pixels. Report separately. No clipping. No measurement units beyond pixels.

Compare the unreferenced extreme, referenced extreme, referenced largest four-connected component extreme, and the fifth deepest column maximum of that component relative to the reference. A guard emits the component extreme only when its sign and the fifth-column sign agree and are nonzero. Measure direction errors (zero counts as wrong), mean absolute error among answers, abstentions and coverage. For each bottom/top artifact pair check identical target Dice, including a separate subset with Dice at least 0.99. Falsify sufficiency of that cutoff for the referenced extreme if any such matched pair has opposite estimated directions. For identical inputs with opposing truth count failures and withheld pairs. The guard fails a joint criterion if it makes any wrong direction call or covers less than half of these ambiguous pairs. No tuning to the cutoff.

## Cine stress

Use nine positions 0 through 8 with relative displacements [0,1,2,4,6,4,2,1,0]. Apply common y shift [0,2,4,2,0,−2,−4,−2,0] to both marks. Hold reference bias at zero. Insert one attached bottom tab at position 2 or 6. Use the same sizes and layouts with artifact and genuine interpretations plus one clean sequence per layout. Compare the referenced extreme and fifth-column reader, each with and without a centered three-position median on extracted values (repeat endpoints). This offline filter uses future evidence. Compare maximum excursion above the first value to the truth, mean absolute pixel error, and how often the unique true peak is the sole estimated maximum, among tied maxima or absent from the maxima. Test whether any filter reduces artifact error without increasing genuine-tab error versus the unfiltered referenced extreme. Report clean attenuation. No biological modeling.

## Checks

Validate pixel counts and connectivity, matched Dice, equal reader inputs, opposite true movements, camera invariance of referenced readers, reference-bias effects, paired denominators, median endpoints and tie scoring. Fail on invalid masks. Retain only aggregates, plan, code and tests. The grid is deterministic and correlated within layout. No population intervals or inference to ultrasound or operative performance.
