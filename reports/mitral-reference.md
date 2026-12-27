# MR1 · Who supplied the pressure label?

AISurgery · 27 Dec 2026 ET · [Adult heart](https://pranava0x0.github.io/surgerysi/#cardiothoracic/adult) · [Local plan](mitral-reference-plan.md) · [Development lock](mitral-reference-development.json) · [Held-out summaries](mitral-reference-input.json) · [Results](mitral-reference-receipt.json)

**A speed formula beat a pump-setting lookup by just 0.149 mmHg on independently instrumented peaks. Against labels calculated from Doppler itself, its lead reached 2.630 mmHg.** The first win depended on the only Hard valve condition. Both comparisons use three held-out settings on one physical phantom. Neither establishes performance on a new apparatus, a learned model or a patient.

## Where the measurements come from

- **MR1-A** · L. Christierson, P. Frieberg, T. Lala, J. Töger, P. Liuba, J. Revstedt, H. Isaksson and N. Hakacova, Lund University. [Zenodo v1, 13 Nov 2023](https://zenodo.org/records/10117609), DOI 10.5281/zenodo.10117609. Public [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Our derived numerical summaries and comparisons carry that license. We extracted condition maxima, paired pressure differences, counts and sensitivity summaries. No images, traces or workbooks redistributed. No endorsement implied.
- **MR1-B** · Same experiment, [Christierson et al., 23 May 2024](https://doi.org/10.1007/s13239-024-00732-3). Checked Methods on catheter pressure and echocardiography, flow cases and results via [full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC11582118/) and [Europe PMC XML](https://www.ebi.ac.uk/europepmc/webservices/rest/PMC11582118/fullTextXML). The team averaged simultaneous catheter recordings over 17 cycles. They used continuous-wave Doppler with two systems and averaged three cycles for GE or two for Philips. They used the Bernoulli relation with water density 998 kg/m³ to derive pressure differences from Doppler. Thus the speed and echo pressure label share a measurement. The catheter pair supplies a distinct instrument reference, with its own uncertainties.
- [VL1](valve-linkage.md) studied MRI timing on the same rig. MR1 uses two separate workbooks for a new pressure prediction task. Soft at 4.4 L/min lacks a 4D MRI acquisition following prolapse, but has both measurements here. The workbooks establish condition correspondence only. We cannot establish same-cycle matching or independent replication across rigs.

Checked 27 Dec 2026. One live replay uses 423,060 workbook bytes in memory, pinned to the following SHA-256 values. The XML checked during source review had 94,281 bytes and SHA-256 `1ae0930e92a063dfabd23c3b23e8666530f2618deb7cf521fe4766235341351e`. The live replay uses only the two workbooks.

| Original | Bytes | SHA-256 |
|---|---:|---|
| [Pressure](https://zenodo.org/records/10117609/files/pressure_atrium_ventricle.xlsx?download=1) | 407239 | `843b0779a6ae6029b0136a227c49fa340461b3ed5f6ecc88c4839664109cd6ac` |
| [Echo summaries](https://zenodo.org/records/10117609/files/Echo_meanMax_velPG.xlsx?download=1) | 15821 | `dec3cd60e9d294ff88e79e90507aef687a46fd789693ca4976b46fe57596c429` |

## What the test withholds

The local plan preceded extracting scores. Known inputs included the paper’s qualitative overestimation finding, the sheet structure, conditions and time support. We locked the code, source hashes, development summaries and all corrections before evaluating the two remaining stiffness families. Both partitions occupy the same public files. This was a local analytical holdout with no external timestamp, blinded custodian or independent site.

Each row contributes one condition. The three counts are atrial, ventricular and matched samples. Pair the pressure workbook’s A/B and E/F channels on equal timestamps beginning at 1 ms with 1 ms steps. Omit only the unpaired tails. Use column D of Velocity and Pressure gradient (mmHg) in the echo workbook, joined by the exact condition name.

| Valve and nominal L/min | Split | Samples A/V/paired | Maximum speed m/s | Forward peak mmHg | Doppler label mmHg |
|---|---|---:|---:|---:|---:|
| Medium 2.9 | Fit | 984/971/971 | 1.43 | 6.312 | 7.66 |
| Medium 4.4 | Fit | 997/1007/997 | 1.74 | 9.237 | 11.33 |
| Medium 5.4 | Fit | 983/982/982 | 1.96 | 10.947 | 14.38 |
| Soft 2.9 | Test | 972/972/972 | 1.18 | 5.595 | 5.21 |
| Soft 4.4 | Test | 988/1005/988 | 1.76 | 9.467 | 11.60 |
| Hard 4.4 | Test | 1006/1007/1006 | 2.10 | 12.895 | 16.51 |

The chosen forward peak is the maximum atrial minus ventricular pressure over all paired samples. The paper describes ventricular minus atrial pressure. We also test that order. Reversing subtraction before maximizing can select an entirely different moment. Neither window is asserted to reproduce the authors’ exact endpoint. Taking a maximum after averaging cycles can also differ from averaging maxima. The paper’s [Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC11582118/) reports Hard-4.4 mean maximum Doppler pressure of 2,360 Pa (17.70 mmHg), whereas the released workbook summary used here is 16.51 mmHg. Their exact aggregation is not reconciled; the coupled-reference MAE refers to the workbook, not a reproduction of Table 3.

The raw estimate in mmHg is 499 times squared speed divided by 133.322. For each reference, add its mean residual over the three Medium settings (−2.2892 forward, +0.0020 coupled). Compare with the Medium mean and a lookup that knows the pump setting and returns the Medium reference there. This deliberately confounded lookup cannot order two valves at the same output. Medium 5.4 informs calibration only. To pass, corrected speed must lower mean absolute error (MAE), win at least twice and correctly order the two 4.4 cases. A tie within 10⁻⁹ does not win.

## Results and falsification

All values below except counts and decisions are in mmHg. Lead equals lookup MAE minus corrected MAE. Each reference receives a separate calibration. The contrast combines label construction, instrument differences and calibration. It cannot isolate a causal effect of shared measurement alone.

| Reference | Medium mean MAE | Lookup MAE | Raw MAE | Corrected MAE | Lead | Wins | Gate |
|---|---:|---:|---:|---:|---:|---:|---|
| Forward maximum | 2.645 | 1.534 | 2.041 | 1.386 | +0.149 | 2/3 | Pass |
| Coupled Doppler | 3.926 | 2.633 | 0.004 | 0.003 | +2.630 | 3/3 | Pass |
| Maximum 20 ms mean | 2.699 | 1.589 | 2.006 | 1.326 | +0.263 | 2/3 | Pass |
| Maximum 50 ms mean | 2.801 | 1.718 | 2.166 | 1.221 | +0.497 | 2/3 | Pass |
| Forward 99th percentile | 2.702 | 1.593 | 1.998 | 1.316 | +0.278 | 2/3 | Pass |
| Opposite maximum | 7.284 | 3.438 | 10.113 | 4.577 | −1.140 | 2/3 | Fail |
| Raw estimate as its own label | 3.922 | 2.626 | 0 | 0 | +2.626 | 3/3 | Mechanical pass |

- **Reference dependence.** The lead grew by 2.4815 against coupled labels. Their near-zero residual is consistent with a shared formula and rounding. The exact self-label control returned zero error. Displayed decimals aid arithmetic checks and do not indicate instrument precision.
- **Fragility.** Corrected forward errors (estimate minus reference) were −2.673, −0.162 and +1.322 in test order. Lookup errors were +0.716, −0.229 and −3.657. Omitting each test case in turn left leads of +1.201, +0.189 and **−0.945**. All three forward window or percentile variants also lost without Hard. This is descriptive sensitivity with only three conditions, two from one stiffness family. The samples within a trace supply no independent test replicates.
- **Assignment control.** Only the actual assignment passed among all six velocity permutations for the primary reference. Swapping just the 4.4 speeds preserved pump settings and raised corrected MAE from 1.386 to 3.671. This one matched comparison cannot support population significance.

A useful replication would withhold another physical setup with multiple matched outputs per valve family and independent, time-aligned pressure traces. Fix the sign, phase window and aggregation before scoring. Keep the pump-only baseline and report the paired differences by apparatus.

## Replay

Run from the checkout root. The first two commands need only Python’s standard library. The optional third command used Python 3.9.6 with openpyxl 3.1.5 and validates the upstream bytes before parsing. A second calculation using floating-point channel joins and direct sliding sums agreed on all six sets of summaries to within 10⁻¹⁰.

```sh
python3 -B research/mitral_reference.py
python3 -B research/test_mitral_reference.py
python3 -B research/mitral_reference.py --source
```

[Scorer and source adapter](../research/mitral_reference.py) · [Regression checks](../research/test_mitral_reference.py)
