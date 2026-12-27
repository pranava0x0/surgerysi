# TB1 · Can scoring alone restore an omitted phase?

AISurgery · 27 December 2026 UTC · [Author evaluator, lines 82–111](https://github.com/RascalGdd/LungRes80/blob/8d534c52cc5f53fa4edd426377accb2ec3b4299d/evaluation_lungreco.py#L82-L111) · [Task](https://doi.org/10.1016/j.media.2026.104237)

Local design recorded after reading the evaluator and anticipating an overlap effect, before enumerating outcomes. No independent timestamp, holdout or model test. The code version, radius and constructed family define the scope. Use no footage, participant data, weights or actual annotations.

## Fixed inputs

Create symbolic reference runs A × 12, B × w, C × 12 for w = 1 through 12 sampled positions. Outside B predict correctly. Inside B predict A for q positions then C for w − q, for **every** integer q from 0 through w. This makes 90 omissions. Every raw sequence skips B. At each width pair q with w − q, the reversal with outer symbols exchanged. Compare q < w − q once (42 distinct pairs). Count the six self-pairs in trace totals only. A, B, C and D have no anatomical meaning.

## Endpoints

* At the repository default radius 5, falsify time-reversal invariance if any distinct pair differs in the number of B positions credited by the released boundary rule. Count unequal pairs and the largest absolute frame gap, and tabulate the number of exact sequences after scoring. A single exact sequence disproves the proposition that exact relaxed credit requires emitting B.
* Also compare exact sequence counts, unequal pairs and full segmental F1 at overlap threshold 0.50 per trace for strict scoring, the repository rule, a symmetric union of applicable boundary pairs, and that union restricted to reference runs containing at least one correct raw prediction. Report the repository ADC definition on individual examples. These are offline scoring policies. No method changes model outputs at inference.
* Repeat the grid at radii 0, 1 and 3. Count each (w, q) once. No frequency interpretation or sampling intervals. All schemes must agree at zero. No overlap means no directional difference on this grid. Union and restricted union must be symmetric on the omission grid.

## Controls

For every width and radius check the reference itself, an unrelated D replacing B, an A–B–A return with B omitted, and a single correct B at the left-middle position with A before it and C after it within the run. Count width one as a perfect control in that last family. Check a single A–C boundary with lag exactly the radius and one position farther. A run with one correct position challenges the restricted rule. Full exact credit in the absence of raw B must be impossible for that rule. Compare the independent implementation against a hash-pinned public evaluator where feasible. Report any mismatch. Do not edit or execute a model or change the design after seeing the grid.
