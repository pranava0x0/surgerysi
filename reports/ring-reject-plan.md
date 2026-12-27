# RP2 · Is there a valid match at all?

AI Surgery · 27 Dec 2026. Local plan before generating or fitting RP2. No external timestamp. Use original synthetic rings only. Do not tune on the holdout.

## Falsifiable test

Can a trained rejection head simultaneously retain exact in-range matches and refuse independently generated invalid pairs? Search for evidence against an answer as well as for it. Use the same four observed strips per decision. Supply the nominal sensor mixing matrices and two fixed nuisance directions to analytical preprocessing. Compare a learned readout with analytical and untrained readouts on exactly the same proposals. Include RP1's archived learned policy without refitting.

## Independent data

Use RP1's 40-sector coordinate and smooth training signals. Generate new parent blocks starting at 12100000, 12200000, 12300000 for train, calibration and test. Each block has four independent strata in order (ordinary, unrelated, one unmatched rim, outside). Offset each stratum by 10,000 and donor seeds by 5,000. Use separate pose streams. Per stratum use 512 train, 192 calibration and 320 test parents. No shared source objects across strata or splits. Hash original strips and check disjointness. Repeated sensor renditions and ambiguity probes of a test parent are paired challenges, never additional independent parents.

In-range shifts uniform from −8 to +8 with independent direction and swap. Outside uses magnitude 12–18 in training and calibration, **9 or 10** at test. Unrelated uses both echoes from a different parent. One-unmatched replaces just one echo before transformation. Test on alternating unseen ridges and arcs. For ordinary test parents separately replay reflected twins and identical averaged echoes.

Fit and calibrate on RP1's sensor equations only. Replay identical test latents and noise under four conditions, keeping results separate. Base uses the original sensors. Gain changes radial response by fixed nonuniform multipliers without updating the inverse. New uses a distinct fixed bin remix with the correct updated inverse. Stale uses the identical remixed pixels with the old inverse. Sensor descriptions are assumptions, never inferred from labels. No test-specific score normalization.

## Decision policies

Fit both signals and both background coefficients by least squares per sector using the supplied response. Normalize reconstructed signals per ring. Score both assignments and directions over the full circle. The only admissible answers have shifts within ±8. Find the best admissible mean correlation. Any tied admissible maximum within 1e−9 withholds. Include evidence from individual rings, their disagreement, the next admissible peak, wrong-pair alternatives and the strongest forbidden peak. Never pass parent ID, true pose, sensor family, validity or latent coefficients to the readout.

Train a one-hidden-layer 12-unit tanh network by binary cross entropy to recognize an **exact valid proposal** against all other proposals, with equal total weight for ordinary and pooled negative strata. Adam 0.01, batch 64, 30 epochs, seed 12400000. Standardize with training statistics. Compare its unchanged initialization, a shuffled-target fit, robust analytical score min(weaker ring, 4 × lead over best competitor including forbidden offsets), and RP1-style in-range confidence on these same reconstructed signals. Control for the guard search by testing the robust score without forbidden peaks. Report original RP1 separately on the frozen RP1 weights and cutoff.

Freeze each new policy's cutoff at the larger of the ordinary calibration 20th percentile and each negative stratum's 95th percentile, strict greater-than. No exceptions for low coverage. Report coverage, misses, errors among accepted valid-source trials, calls per negative stratum and ties. Compare evidence distributions and learned confidence Brier score for exact valid proposals per stratum. Give a descriptive top-80% ordinary comparison including negative calls at that retrospective cutoff. No substitution for frozen results.

## Gates

For each sensor condition require ordinary coverage ≥70%, error among ordinary answers ≤5%, false calls ≤5% in **each** negative stratum, and zero calls on each exact ambiguity. Require all four conditions to claim transfer. Evaluate base separately. Report paired 95% percentile intervals on the learned minus robust differences in correct ordinary calls and negative calls per parent (4,000 resamples within shape family, seed 12410000). No claim that learning adds value from passing a gate alone. No clinical interpretation.
