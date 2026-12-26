# Can four frames reveal more than five?

**Mini · VH1 · 26 December 2026 · base 8d7ae93.** Four uneven samples preserved a unique answer in **77.33%** of a weighted synthetic stress test versus **49.52%** for five regular samples. The difference of **+27.81 percentage points** measures information availability. Just **4 of 20 Test recordings in 3 prefix groups** supplied the 14 interruption lengths. The schedules already differed by 50 points without interruptions. Seven regular views retained 100% here. These results cannot establish model accuracy, a clinical capture rate or a general advantage of fewer frames.

[Try the development example locally](../docs/index.html#experiments/checks) · [Locked plan](visual-holdout.md) · [Derived lengths and source hashes](visual-occlusion.csv) · [Analysis](../research/visual_occlusion.py) · [Blind harness](../research/visual_holdout.py) · [Tests](../research/test_visual_holdout.py)

**What exists.** One completed mathematical stress test using public annotation lengths and a separate, frozen synthetic visual pilot awaiting independent review and responses. Zero patient images, real operations, expert-labeled visual questions or native video inputs in the pilot. The two visual settings isolate different nuisance motions. Neither has been validated against surgical motion.

## Why change the test?

The [screening table](screening/models.md) covers 232 questions, 204 generated and 28 expert-reviewed. The headline scene comparison used 78 generated heart items from 32 videos and 33 gynecology items from ten videos. Only three expert-reviewed gynecology items exist here, one about a visible scene. Across four rotations, Astra with stem and options scored 92.6% and 93.9%, respectively. Removing the stem still gave 86.5% and 89.4%. The [Astra runner](screening/astra_eval.py) generated letters in randomized groups at low effort. The [local protocol](screening/local.md) selected among next tokens with a fresh context per prompt. Different interfaces confound a model comparison. None of these numbers measures seeing a scene.

In the [prior motion test](vision-eval.md), both SmolVLM sizes got 40/160 ordered answers and 0/80 both-correct rotations across 20 held-out pairs. The [earlier generator](paired-controls.md) exchanged two movements. VH1 asks which of four persistent velocities is compatible with the images **after sampling**. A wrong answer can reflect a many-to-one observation even with a flawless observer.

## Evidence and selection

Targeted primary-source review on 2026-12-26. We looked for heart tracking, hysterectomy camera motion, target occlusion metadata, simulator state, temporal necessity and uniform versus irregular video sampling. Selection required clear reuse rights, an auditable unit and a reference independent of a model's output. These are candidate sources and close comparisons, not an exhaustive novelty search.

| Candidate and locator | What it supports | Decision |
|---|---|---|
| Heart · [Stenmark et al., 2026, Methods and limitations](https://link.springer.com/content/pdf/10.1007/s11701-026-03775-x.pdf) and [linked Zenodo description and access](https://zenodo.org/records/23164700) | Two overhead cameras, selected visible structures, resampled images. Six evaluation clips from three cases with 2,400 frames. Propagated and corrected masks can share errors. The paper's 72 clips and 27,461 frames differ from the restricted deposit's 37 surgeries, 194 clips and 86,241 frames. | No archive access or inferred crosswalk. Simulate periodic change in ellipse axes. A future retrospective test would need independently traced identities across visibility gaps and synchronized views of each operation. |
| Gynecology · [AutoLaparo paper §§2–3](https://arxiv.org/pdf/2208.02049#page=5) and [author tasks and access](https://autolaparo.github.io/) | 21 hysterectomies at one hospital, 25 fps, camera motion and segmentation tasks. Pan and zoom can look like local movement. Academic request and stated CC BY-NC-SA conditions. [Prior audit](cardiac-gyn-evidence-expansion.md) records conflicting totals. | No clips or labels imported. Shift and enlarge a ring inside a fixed circular field. A release manifest must connect clip, motion onset, operation and masks. A single site cannot test site transfer. |
| Gynecology · [Takenaka et al., 2026, reader study](https://pmc.ncbi.nlm.nih.gov/articles/PMC13105684/pdf/) | Patient split reported. Sixteen readers at eight facilities saw selected half-second clips twice. Thirty cases per organ. Reader facilities do not establish a held-out acquisition site. | Localization responses do not identify individual tracks through time. No media rights assumed. |
| Simulator · [Scheikl et al., LapGym, JMLR 2023, DeflectSpheresEnv state table](https://www.jmlr.org/papers/volume24/23-0207/23-0207.pdf) | Positions and active sphere identity suggest an independent state reference. | Use original parametric markers with exact hidden identity. No LapGym assets, dynamics, controller or clinical fidelity claim. |
| Tracking · [B. P. D. Silva et al., IMI-Tracker, IEEE Access 14, 101049–101062, 2026](https://doi.org/10.1109/ACCESS.2026.3708670) | [Author repository and citation](https://github.com/BrunoSil22/SurgT-Event-Annotations/blob/556d7437c6b11c51925724525e3f0270f1de1d10/README.md), [event definitions](https://github.com/BrunoSil22/SurgT-Event-Annotations/blob/556d7437c6b11c51925724525e3f0270f1de1d10/docs/EVENTS.md) | Use only the timing annotations below. No assumption about specialty, patient, site, or correspondence to either cohort above. |

**Attribution and changes.** Silva et al., SurgT Event Annotations, revision `556d7437c6b11c51925724525e3f0270f1de1d10`, [source tree](https://github.com/BrunoSil22/SurgT-Event-Annotations/tree/556d7437c6b11c51925724525e3f0270f1de1d10/annotations), [license](https://github.com/BrunoSil22/SurgT-Event-Annotations/blob/556d7437c6b11c51925724525e3f0270f1de1d10/LICENSE). Derived CSV shared under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Applies to annotation metadata only. We selected instrument occlusion, merged intervals and discarded absolute times and other tags. Each row identifies `annotations/{split}/case_{prefix}_{sequence}_events.json`, its SHA-256 and bytes, raw selected event count and sorted inclusive run lengths. Empty means no selected event recorded. We used no SurgT videos. The paper citation follows the repository. The rules and numbers come directly from the repository and JSON.

**Independent source replay · 26 December 2026.** Re-read the pinned license, author README and event guide. The license gives the CC BY 4.0 terms. The README limits the data grant to metadata. The guide defines `i_o` as partial or full instrument obstruction of the target point in either view, excluding primarily tissue or needle occlusion. Indices start at zero and include both ends. Silence about a frame does not certify visibility.

A separate curl-based replay fetched all 32 JSON bodies (17,174 bytes). Without importing the study code, it checked dataset and video names, expanded each selected interval into a set of frame numbers, grouped consecutive numbers and regenerated the CSV. Every source hash, count, length and output byte matched. The ordinary replay also matched. These checks share the same upstream revision and do not independently validate the annotations. No upstream bodies are bundled. The replay now checks all three document hashes before fetching annotations.

| Pinned path | Bytes | SHA-256 |
|---|---:|---|
| LICENSE | 18,657 | `9ba9550ad48438d0836ddab3da480b3b69ffa0aac7b7878b5a0039e7ab429411` |
| README.md | 3,413 | `79fddac76254f997b64f587929916280a3e3a1ba38b51bf87e4cb70b8aeb2480` |
| docs/EVENTS.md | 3,618 | `56c2a8c05cc13acabcb3acd6897d2a2537bbf37c183d483b1ba63fdf0bd4d420` |

**Closest prior work.** [Liu et al., CVPR 2021, indexed PDF p. 1](https://openaccess.thecvf.com/content/CVPR2021/papers/Liu_No_Frame_Left_Behind_Full_Video_Action_Recognition_CVPR_2021_paper.pdf) discuss lost information in frame subsampling. Direct page retrieval returned 403, so this comparison uses the indexed first page. [TOC-Bench v2, abstract](https://arxiv.org/abs/2605.09904v2) probes identity across occlusion and filters for temporal necessity. [Decomposing Channel Use v3, abstract](https://arxiv.org/abs/2607.12304v3) contrasts pixel reversal and temporal position cues. Both latter sources are preprints. The specific test here combines known pixel collisions, an uneven grid requiring two complementary clues and a separate public distribution of interruption lengths. Temporal aliasing itself is established. Priority for this combination is unknown.

## Completed experiment · evidence surviving a blackout

All five beads look alike after the first image. Move the ring contents by one or two slots clockwise or counterclockwise over twelve ticks. Every path finishes with the same five occupied locations. A frame at tick 6 reveals magnitude alone. At tick 8, clockwise one and counterclockwise two coincide, as do the other two alternatives. Together those frames specify the answer. Sampling at 3, 6 and 9 instead makes the two faster paths identical. This geometry deliberately favors the complementary times. Selecting alternate rates or an asymmetric marker could remove the effect.

The [local plan](visual-holdout.md) fixed schedules, weights and the sign criterion before the Test calculation. Two Test examples had been inspected for schema. The digest verifies plan contents only. Timing has no independent timestamp or external registration. We enumerate all four rates equally and every placement of a **single** blackout conditional on its length. Start and finish stay visible. An annotated partial or complete obstruction of the target center in either view becomes complete loss of a synthetic frame. The transformation is intentionally severe. We discard onset, coincident events and natural frequency. Unknown visibility is never counted as a clean recording.

| Split | JSON files | With instrument occlusion | Raw events / merged runs | Frame lengths | Eligible prefixes |
|---|---:|---:|---:|---:|---|
| Validation | 12 | 7 | 41 / 41 | 1–179 | 2, 3 |
| Test | 20 | 4 | 14 / 14 | 2–44 | 3, 4, 5 |

Test and Validation are calculated separately. Test 3_1 contributes ten runs, 4_1 one, 5_3 two and 5_4 one. Average placements within each run, runs within each file and files within each prefix. Then weight the three Test prefixes equally. The four files therefore carry weights 1/3, 1/3, 1/6 and 1/6. The 14 runs do not form 14 independent observations. Prefixes are local naming groups. Recording and patient independence within or across splits is unknown. The range below omits one eligible prefix at a time. It is a sensitivity check, not a confidence interval.

| Split · annotation frames per tick | Uneven 4 | Regular 5 | Regular 4 | Regular 7 | Difference 4 uneven minus 5 regular, points | Omit one, points |
|---|---:|---:|---:|---:|---:|---:|
| No interruption | 100% | 50% | 0% | 100% | +50 | — |
| Complete interior loss | 0% | 0% | 0% | 0% | 0 | — |
| Validation · 6 | 46.54% | 38.24% | 0% | 80.08% | +8.30 | +3.05 to +13.55 |
| **Test · 6** | **77.33%** | **49.52%** | **0%** | **100%** | **+27.81** | **+19.57 to +33.29** |
| Validation · 3 | 29.82% | 31.92% | 0% | 64.86% | −2.09 | −5.12 to +0.93 |
| Test · 3 | 59.88% | 47.86% | 0% | 96.67% | +12.03 | −1.08 to +24.20 |
| Validation · 12 | 61.53% | 41.24% | 0% | 83.50% | +20.30 | +16.43 to +24.16 |
| Test · 12 | 88.10% | 50% | 0% | 100% | +38.10 | +33.57 to +40.43 |

At six frames per tick, six Validation runs and zero Test runs exceeded the 71-frame interior. At three and twelve the respective capped counts were 11/1 and 3/0 (Validation/Test). The primary Test contrast met the sign rule. The shorter scale failed it. Even with no loss the grids differ by 50 points. Interruptions **reduce** that advantage. There is no support here for a general advantage of fewer frames. Zero uniqueness can still allow better than chance guessing among fewer alternatives.

## Frozen visual pilot · held-out evaluation pending

VH1 uses clean contact sheets without blackouts so an evaluator failure can be separated from the interruption calculation. Each parent fixes orientation, target and field motion. The generator keeps every trajectory and rendering of one parent together. Four development parents, two per setting, have amplitude factors 0.5–0.7. Sixteen evaluation parents, eight per setting, have factors 0.8–1.0. This is a held-out parameter range within the same renderer. The generator and seeds are inspectable. Anyone who saw development logic or the repository could reconstruct the test. Do not call this an unseen clinical cohort or a private benchmark.

* **Units.** One development parent yields the [practice strip](../docs/visual-demo.png). Development has 16 trajectories and 144 prompts. Evaluation has 64 trajectories, 32 opposite-direction pairs and 576 prompts. There are 448 PNG presentations (288 distinct decoded images) and 128 text-only presentations with no PNG in evaluation. Each panel is 192 × 168 RGB. Thirteen-panel sheets wrap after five columns. Sheets test visual reasoning from labeled samples, without a decoder or native video time base.
* **Labels.** One gold halo identifies the query initially. The latent signed displacement gives four plausible answers. Reversing direction holds distance fixed. Changing speed holds direction fixed. A one-slot clockwise path and two-slot counterclockwise path match at tick 8. A two-slot clockwise path and its reverse match at all five regular samples. In both examples wording and endpoints are identical. Within each parent all four worlds share a permuted answer list and every letter is correct once per view. Presentation order uses opaque digests unrelated to sort order of labels.
* **Evidence.** Four uneven and full ordered views distinguish all paths. Regular five distinguishes the slow paths. Regular four and a single tick 8 each leave two pairs of possibilities. Shuffling the eleven interior panels of the full sequence identically within opposite pairs erases direction. Endpoints, question without media and choices without question each leave all four possibilities. Text includes response instructions. Tests check pixel equivalence, reverse interiors, balanced options, split separation and the decoded blind package. Ambiguous trials require a forced guess plus a separate abstention. These are designed ambiguities, never expert diagnoses.
* **Adjudication before release.** A reviewer independent of construction should check development orientation, visibility, tick order, ambiguity and the regenerated hashes. An independent verifier should reconstruct evaluation equivalence classes from pixels before unblinding. Reject a version with clipping, accidental distinguishing marks, disagreement about labels, missing provenance or cross-split duplicates. Log the issue and freeze a successor before any new scoring. Never drop difficult cases after seeing responses.
* **Run isolation.** Dot retains the code, keys, plan, archive and ID mapping. A broker should deliver one prompt per fresh session with a neutrally named PNG only when required. Join replies to IDs locally. Keep the eventual evaluator isolated from the checkout, shared mounts, tools, connectors, memory, search, sibling answers and this report. An empty working directory or a read-only shell alone still permits reads. Do not treat this Mini preflight as that isolation. Fix model, scaling, decoding, seed if available and resource limit on development only. Log model, modality, tool activity, format failures and deviations without storing transcripts.
* **Scoring.** Use a complete CSV with header `trial_id,choice,abstain,confidence`. Require exactly one A–D response, 0/1 abstention and probability of forced correctness per trial. Report format failures separately. The scorer rejects an incomplete run. Both directions must be right for a pair, including forced guesses on abstentions. Average the two pair indicators per parent. Apply the [locked decision rule](visual-holdout.md) with 5,000 paired parent resamples within settings, seed 631. Report full minus shuffled and full minus text alongside the primary comparison. These descriptive intervals reflect resampling the 16 synthetic evaluation parents conditional on the responses. They omit evaluator rerun variability, changes to the simulator and clinical population uncertainty.
* **Diagnostics.** Uniform independent guessing gives 25% per item, 6.25% per pair and 1/256 per four-path set. A fixed letter gives 25%, 0% and 0%. A single frame may separate opposite signs yet confuse magnitude. The exploratory all-four-correct measure catches that shortcut. Inspect all controls before attributing a gain to temporal reasoning. Report forced accuracy, mean squared error of confidence against forced correctness, coverage, error among accepted (undefined at zero coverage), and abstention by unique versus ambiguous evidence. Flag a deterministic responder solving identical opposite inputs as a protocol failure. Stochastic guesses can solve such pairs occasionally.

### What a perfect deterministic observer could score

Each parent has four equally represented answers. Assume identical prompts and pixels always elicit the same choice, without trial IDs or side information. One choice can solve at most one member of each group of identical images. The scorer enumerates those choices and reports separate maxima for forced accuracy, both directions at a given magnitude and all four trajectories. Tests verify the groups against rendered pixels. These bounds describe observations within a fixed parent. They do not guarantee that a viewer can recover the parent geometry from a single image.

| Clean pilot input | Unique answers out of four | Forced ceiling | Both directions ceiling | All four ceiling |
|---|---:|---:|---:|---:|
| Four uneven or full ordered | 4 | 100% | 100% | 100% |
| Five regular | 2 | 75% | 50% | 0% |
| Four regular or tick 8 alone | 0 | 50% | 50% | 0% |
| Shuffled interiors | 0 | 50% | 0% | 0% |
| Endpoints, text or choices only | 0 | 25% | 0% | 0% |

Five regular views leave the fast opposite paths indistinguishable. A perfect deterministic observer can solve the slow pair and one fast path. A four-versus-five gain can therefore arise from geometry alone. Even a positive pilot signal cannot isolate model skill. The shuffled control permutes panels, removes interior timestamps and explicitly tells the viewer they were shuffled. Full versus shuffled mixes order, timing and wording. A future version should compare ordered and shuffled interiors with the same neutral wording and timestamp policy. VH1 remains frozen.

### Development transport check · two unscored requests

On 26 December the Mini used the signed-in ChatGPT client (Codex CLI 0.180.0-alpha.5.1), requesting `gpt-6.3-astra` at high effort through the subscription. Two fresh ephemeral sessions received the first development prompt in each of the four-view and text conditions. Only the former received a neutrally named temporary PNG. A transport instruction requested a JSON response including the printed ticks. Both returned valid choice, abstention and confidence fields. The image reply listed 0, 6, 8 and 12. The text reply listed no ticks. No choices were checked against labels.

The client ignored user configuration and disabled web search, memory reads, subagents, shell execution features, apps, plugins and hooks. An additional macOS read restriction denied the child access to the checkout, checked with a failed README read. The event streams showed one completed agent message apiece and no tool activity. No prompt archives, response transcripts or attachment files were retained by the harness. This verifies a small delivery path only. It cannot establish full-run quota, model accuracy or independent isolation. No held-out prompt, key or ID was submitted.

## Reproduction and review

From the checkout root, Python 3.9.6 and Pillow 11.3.0 on the Mini. The default analysis uses only the standard library and the pinned CSV. Both stimulus commands verify the frozen digest. ZIP creation refuses an existing path. Use an unused private local filename outside the checkout.

~~~sh
python3 -B research/visual_occlusion.py
python3 -B research/visual_holdout.py dev
python3 -B research/visual_holdout.py eval
python3 -B -m unittest discover -s research -p 'test*.py'
python3 -B research/verify.py
python3 -B audit/validate_ecosystem.py
python3 -B audit/guide_smoke.py
python3 -B audit/screening_smoke.py
~~~

Optional independent reproduction of the metadata checks three pinned documents and reads 32 public JSON files. Browser tests need Playwright and Chromium. The final command below requires actual independent responses.

~~~sh
python3 -B research/visual_occlusion.py --fetch | cmp - reports/visual-occlusion.csv
python3 -B research/visual_holdout.py dev --demo /tmp/vh1-practice.png
python3 -B research/visual_holdout.py dev --pack /tmp/vh1-dev.zip
python3 -B research/visual_holdout.py eval --pack /tmp/vh1-eval.zip
python3 -B research/visual_holdout.py eval --score /tmp/vh1-responses.csv
~~~

| SHA-256 scope | Digest |
|---|---|
| Local protocol bytes | `c3aa4e0228fcec3cc67abb839669b6acfbaedb21a9f7e1c621e9ab762676d393` |
| Derived CSV bytes | `0629de122989f1a78841a2d2000fc2a9ddc46626b6b3d684dfb9837f89425001` |
| Development presentation order, IDs, prompts, dimensions and raw RGB | `22c861ca7b706392ada7bb9c7f1c05edc28df7c8f0371031f022d367a1353352` |
| Evaluation, same serialization in export() | `4de16fb18a7d2a84a9365f2db78058bb3236df14a36d34b0be8c3ce45d68a07c` |

**Next gate for real evidence.** Require documented authorization for research, derivatives and the chosen evaluator separately. Keep any future governed media off Git and the public guide. Require a custodian crosswalk of site, subject, operation, camera, timestamps, clip boundaries, source digest and annotation revision. Group connected duplicates and all views by subject and operation before splitting. Reserve a whole acquisition site if verified. Unknown links stay out of the confirmatory pool. Check pretraining and near-duplicate exposure where records permit and disclose residual uncertainty. Two independent blinded readers would label the same target across a gap, with a third resolving disagreements using a separate full timeline. Preserve unresolvable cases as an ambiguity stratum. Freeze before testing. Report reader agreement, operation-weighted errors and coverage by specialty and site. Neither candidate is cleared for that experiment here.

## Mini handoff for Dot

The local source replay reproduced the CSV byte for byte. All 37 research tests passed, including 14 VH1 checks. The in-memory evaluation archive contained 576 prompts and 448 images, with decoded pixels checked against the renderer. Phase C and ecosystem checks passed. Local Chromium smoke tests passed via both entry paths using cached Playwright dependencies and the installed browser. Guide widths were 320, 390, 768, 1024 and 1440 px. Screening widths were 320, 390, 900 and 1280 px. The guide tests used Enter and Space and checked per-tick descriptions in the Chromium accessibility tree on both schedules. Screen-reader speech, physical phones, a deployed site, held-out evaluator performance and actual clinical media were untested.

The candidate inventory used the existing validator with the seven additions included in memory and receipt writes suppressed. It checked 217 paths, 201 historical source records, 29 frozen snapshot files and 418 local links. Limited sensitive-pattern checks were clear. The new sources and hashes are local to this supplement. Historical receipts remain unchanged. The prior review found a stale validation receipt under `--check-index`. The in-memory check does not satisfy that release gate. Dot should review the candidate diff including untracked files and regenerate the standard inventory only at the coordinated staging step. Review the measurement contract before arranging an isolated evaluator. The proposed guide image uses only development frames.
