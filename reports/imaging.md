# AI Surgery · Radiology and surgical imaging

**AI Surgery · 27 December 2026 UTC · narrative review and synthetic pilot**

[Try the offline experiment](https://pranava0x0.github.io/surgerysi/depth.html) · [Static illustration](../docs/depth.svg) · [Reproduction](imaging-clock.md#replay) · [Evidence ledger](imaging-sources.jsonl)

## What one extra modality can hide

A projection collapses depth. A perpendicular section can restore it, provided the two views describe the same state. **A sharp correlation peak tells us where the section fits. It cannot establish when the section was captured.** In this deliberately ambiguous example, changing only that assumption moves the hidden ring ten cells while the two observed arrays stay byte-for-byte identical. No function of those arrays can always select the right state.

![For the same projected ring and speckled side section the aligned outline at minus five can be ten cells away from the hidden outline at plus five](../docs/depth.svg)

### The first test

A procedural nonhuman washer has a tilted rim, asymmetric studs and an offset tab. A 64³ grid yields a line sum along z and an x–z section through y=0. The side sensor approximates reflectivity with density and finite differences. It adds Rayleigh amplitude variation, gain loss with depth, signal dropout and noise. The projection has intensity-dependent noise and a vertical band pattern. Display colors and gamma are illustrative. Neither sensor implements physical CT, a calibrated perspective camera, wave propagation, RF acquisition, reconstruction or MRI.

The reference templates are computed from the original solid. The observation contains no mask or pose channel. Each method searches integer translations from −8 to +8. A maximizes full-field normalized cross-correlation (NCC) on the projection and fixes the unobservable depth at zero. B sums that projection NCC and side NCC at each candidate position. Known axes, matched scale, only two degrees of freedom, identical template physics and noise-free templates make this deliberately easy.

The [pre-score plan](imaging-plan.md) separates 48 calibration solids from 96 held-out solids with an additional rib, fluted bore and third stud. The four rows reuse the same 96 geometries and noise draws. A gate withholds B when horizontal peaks differ by more than one cell or the independent side peak beats a separated alternative by less than 0.228051265 NCC units. That cutoff is rank 5 of 48 on calibration. Alternatives must be ≥3 cells away along at least one axis. Error is Euclidean in grid cells. A miss exceeds two cells, an illustrative tolerance. Median and nearest-rank p95 precede any withholding.

| Side condition, each n=96 | A median / p95 | B median / p95 | B within 2 | B accepted | Misses among accepted | Good fits withheld |
|---|---:|---:|---:|---:|---:|---:|
| Synchronized | 4 / 6 | 0 / 0 | 96 | 96 | 0/96 | 0 |
| Shadow and shear | 4 / 6 | 0 / 0 | 96 | 0 | undefined | 96 |
| Horizontal shift + reversed depth | 4 / 6 | 9.43 / 13 | 0 | 0 | undefined | 0 |
| Reversed depth only | 4 / 6 | 8 / 12 | 0 | 96 | 96/96 | 0 |

A was within two cells in 15/96 in each row. The gate caught visible disagreement, unnecessarily withheld every good fit under the chosen shadow and missed every depth-only mismatch. The nominal 90% calibration radius, rank 45 of 48 errors, collapsed to zero. It covered 96, 96, 0 and 0 of 96 before gating in row order. This is a degenerate calibration exercise. Geometry shift and sensor mismatch invalidate an exchangeability assumption. Identical integer-grid recovery on the easy rows offers no estimate of real performance. There is no sampling basis for population rates.

**Counterfactual check.** For every depth mismatch the code re-renders a synchronized pair at the opposite true depth with matched noise. It asserts equality of both raw buffers by SHA-256 and equality of the joint fit. The demo's Paired setting is this twin for seed 1001. The nominal row above uses the original sign. The shared projection is exactly invariant because parallel summation omits depth and the solid stays inside the field. This is a constructed symmetry. Perspective, clipping and independent timing information can break it. A horizontal offset of five cells in the two-axis row can also push the side optimum against the search boundary.

**Follow-up.** [IC1](imaging-clock.md) tests timing marks and repeated readings. The pose-set experiment below remains a proposal.

**Proposed next test.** Return two hypotheses, {+|z|, −|z|}, only for the specified two-state ambiguity, plus an explicit unknown state for all other lags. Evaluate the set against arbitrary continuous lags to expose that shortcut. Add a synthetic independent clock witness with controlled missingness and jitter. Randomize witness availability within each identical pair. Compare truth coverage, set width, and confident errors against a single-pose fit. A useful result would shrink the set only when independent information arrives. This isolates synchronization from the separate active-observation project.

## Model and rights audit

Start at [the NVIDIA-Medtech index][IM01]. Dates below describe the stated event. File listings establish presence at review, never permission, successful loading, exact parameter count or integrity of a binary. Sizes are as displayed. All rights notes are screening findings. Recheck actual terms at a pinned revision before use. No checkpoint or clinical dataset was acquired.

| Model and dated evidence | Representation and training | Weight and permission boundary |
|---|---|---|
| [NV-Segment-CTMR 0.1][IM02] · card release 27 Oct 2025 | 218M, MONAI from scratch, SAM-like 3D transformer. NIfTI CT body, MR body or preprocessed brain T1, optional class prompts. The 345+ vocabulary spans contexts. | [Two formats][IM03], 872 MB each. Apache 2.0 code, NVIDIA OneWay noncommercial academic research weights. Do not pool with CT-only permissions. |
| [NV-Raw2Insights-US][IM04] · April 2026, v0.1-dev | 2.3M. A 1D RF encoder and 2D CNN regress a 32×32 sound-speed map using derived targets and MSE. Input is complex IQ, 180 transmits × 180 receives × 1,024 time samples, multistatic linear array. | [phase1.pt and phase2.pt][IM05], 1.86 and 7.94 MB, CC BY-NC 4.0. B-mode, our speckle proxy and other probe geometries cannot substitute for that input. |
| [NV-Reason-CXR-3B][IM06] · 27 Oct 2025 | Qwen2.5-VL-3B adaptation with supervised fine-tuning (SFT) then group relative policy optimization (GRPO). CXR-specific. Card says 3B, Hub rounds the package to 4B. | [Two shards][IM08] of 5 and 3.13 GB. [OneWay §3.3][IM07] restricts use to noncommercial research or educational evaluation for outside users. No blanket permission from the base model. |
| [NV-Reason-CT][IM09] · [paper v2][IM11] 25 Sep 2026, release day unresolved | COLIPRI-initialized Primus 3D ViT plus Qwen3.5-4B, 3D positional encoding, SFT and GRPO. Card gives 4.35B active and 4.69B total. | [10.6 GB model file][IM10], OpenMDW-1.1. Both counts exceed a strict 4B ceiling. Paper date does not date the checkpoint. |
| [Microsoft BiomedParse][IM12] · [v1 journal issue][IM15] 2025, v2 support 15 Oct 2025, 2D update 9 Sep 2026 | v1 jointly detects, recognizes and segments in nine 2D modalities. v2 targets volume segmentation with built-in existence detection. The update describes negative image–prompt pairs for 2D training. | [Gated listing][IM14] shows v1 1.8 GB and v2 4.46 GB. [Hub][IM13] CC BY-NC-SA 4.0 and R&D only. Repo Apache 2.0 does not erase this. Dedicated v2 2D weights still future in README. |
| [Liu et al. MedSAM-3][IM16] · v1 preprint 24 Nov 2025, v2 14 Sep 2026 | Concept text prompts for image and video masks. Distinguish paper agent from [released v1 LoRA][IM17]. | [Adapter][IM18] Apache 2.0 tag, [74.4 MB][IM19]. Requires [Meta SAM3][IM20], gated under separate terms. Full stack rights and size unresolved. |
| [MRI-CORE][IM21] · [v2 preprint][IM22] 22 Jul 2025 | SAM ViT-B initialization, DINOv2 self-supervision on MRI slices. Single-institution source, brain excluded from pretraining cohort. Test slice-order transfer separately. | [Lab README][IM23] specifies Apache 2.0 for code and models, external checkpoint link. Binary version, size and availability unverified. |
| [CT-RATE and CT-CLIP][IM24] · author v5 8 Feb 2026, [journal DOI](https://doi.org/10.1038/s41551-025-01599-y) | [Spatial then causal volume transformer plus report transformer][IM25] with contrastive matching. [Card][IM27] separates 25,692 scans, 50,188 reconstructions and 21,304 individuals. Multiple reconstructions are dependent. | [Repo][IM26] CC BY-NC-SA, [gated CT-CLIP_v2.pt][IM28] 1.77 GB. Dataset terms also prohibit redistribution and restrict commercial exploitation. No gate accepted. Publisher page could not be independently read, so journal day is left open. |
| [MerMED-FM][IM29] · Lancet Digital Health July 2026 issue | [85.8M ViT-B/16][IM30], teacher–student memory-based self-supervision. Seven pretraining modalities include CT, chest radiographs and US. MRI and endoscopy are absent from the listed seven. Classification transfer cannot establish alignment. | [Author release][IM31] says 1.6 GB MerMED.pth, teacher epoch 50 per card. CC BY-NC 4.0. Direct file listing unresolved. Legacy pickle loading warning in README. Exclude until safe provenance is verified. |
| [Endo-FM][IM34] · MICCAI 2023 project | Self-supervised video transfer to segmentation or detection. Test temporal consistency and specular dropout separately. | Apache 2.0 project, external checkpoint link. Separate file rights and availability unverified. |
| [Qwen3-0.6B][IM32] · current card, release date not established here | Text-only 0.6B, a candidate for explaining structured measurements, with a deterministic template as control. | [1.5 GB file][IM33], Apache 2.0. Beyond this pass's download cap. |

### A compact experiment to prioritize

1. **Pretrain on synthetic geometry only.** Generate disjoint CAD families with known pose, observation time, missing sections, distractor rings and absent objects. For each sensor use a separate input stem and a shared small convolutional feature pyramid. Predict occupancy, boundary and visibility. Contrast only known corresponding patches using geometric projection and visibility masks. A ray with two visible candidates gets a set of correspondences. Keep a shuffled-pair negative and a frozen random encoder control.
2. **Fine-tune for geometry.** Freeze the trunk first. Train shallow mask decoders and a translation cost volume, with BCE plus soft Dice, landmark reprojection and a visibility-weighted consistency loss. Compare head-only, last-block adapters and full tuning at equal pair counts. Track false positives on absent targets, foreground Dice, surface distance, independent target error and pose ambiguity separately. For a later rights-cleared frozen-feature comparison, 218M CTMR plus 600M text plus a budget of 20M for adapters is roughly 838M before any extra visual branch. A 40M synthetic branch would bring that planning sum to 878M, roughly 1.76 GB of dense 16-bit parameters alone. Activations, caches and training state are additional. Architecture budgets are proposed, not measurements.
3. **Post-train explanations only.** Pass candidate poses, provenance IDs, missing-clock flags, geometry rank, error bounds and abstention status as typed records. SFT the compact text model on synthetic record-to-summary pairs. Constrain output to known fields and reject invented units, numbers or certainty. Compare with a deterministic renderer for factual fidelity and unsupported assertions. No language model selects the transform or overrides abstention. No benefit from GRPO assumed. No such run was made.
4. **Calibrate after the split.** Freeze model and thresholds before new geometries. Fit temperature only on calibration logits for visibility, evaluate Brier score and reliability by corruption. For pose sets use residual quantiles stratified by observable view quality with explicit support counts. Report risk versus fraction accepted, unknown-clock subgroup, empirical coverage and width. Bootstrap by solid with all views together. [Mehrtash et al.][IM38] studied ensemble calibration in segmentation. That evidence cannot calibrate a pose or detect identical inputs. Use abstention when synchrony cannot be established.

## What an imaging pipeline must preserve

The [DICOM PS3.4 storage table][IM47] and linked PS3.3 sections returned **2026e** in this review. These are interchange options. Presence of a class in the standard does not guarantee a particular export supplies geometry. The right column gives proposed checks for synthetic fixtures. No DICOM files were processed.

| Stream | Real interchange and metadata to inspect | Proposed geometry and shift check |
|---|---|---|
| CT and reconstructed intraoperative volumes | CT Image or Enhanced CT. Also check whether a rotational acquisition is X-Ray 3D Angiographic. Preserve stored values, units, transform and reconstruction metadata. [CT rescale][IM57] and [enhanced transformation][IM58] govern when HU applies. | Sort by position along the slice normal, check gaps and duplicate planes. Generate synthetic projections before any display window. Test anisotropy, truncation and reconstruction blur. |
| MR or intraoperative MR | MR Image or Enhanced MR. Retain sequence, echo, temporal position, orientation and any available distortion metadata. [ISMRMRD][IM52] is a proposed raw acquisition format separate from reconstructed DICOM. | Normalize per sequence. Vary bias field and signal voids. Compare 2D slice features with ordered stacks and an order-shuffled control. Do not treat arbitrary MR intensity as attenuation. |
| Ultrasound, TEE and transperineal volumes | Ultrasound Image, Multi-frame or Enhanced US Volume. [US regions][IM51] can encode separate spatial units and deltas. Preserve probe calibration and sector geometry separately. [Zea][IM59] illustrates IQ in HDF5, a container that still needs acquisition definitions. | Separate channel IQ, beamformed envelope and displayed frames. For raw data require transmit sequence, sample rate, array geometry, sound-speed assumptions and time origin. For slices test angle, gain, shadow, compression and out-of-plane motion. |
| Radiographs | Digital X-Ray for Processing or Presentation. Preserve polarity, detector sampling, projection and processing status. | Map the 3D reference through calibrated projection. Test scale and flip errors. With unknown geometry report image-plane error alone. |
| Fluoroscopy or angiographic cine | XA, Enhanced XA, XRF or Enhanced XRF as appropriate. [XRF source and detector distances][IM53] can be optional. [Cine timing][IM55] includes frame increments where applicable. | Require intrinsics, extrinsics and per-frame pose origin for metric 2D–3D tests. Simulate frame drops, angle drift, occlusion and lag separately. A frame number alone cannot establish synchrony. |
| Endoscopy and stereo | VL Endoscopic or Video Endoscopic. For ordinary encoded clips retain presentation timestamps, calibration sidecars, crop, lens distortion, baseline and left/right identity where available. | Evaluate disparity on visible surfaces and withhold unmatched areas. Compare a depth-aware surface fit with silhouette-only matching. Stress smoke, saturation, low texture and moving surfaces. [SERV-CT][IM35] used ex vivo porcine stereo and CT. [Its abstract][IM36] describes repeated alignment uncertainty. No media reused. |

**Coordinate contract.** Carry a frame graph with source and destination, units, handedness, timestamp and uncertainty, calibration revision, inverse availability and original frame index. Respect [image position, direction cosines and pixel spacing][IM48] and [shared versus per-frame groups][IM56]. DICOM spacing is row then column. Advancing column index follows the first orientation triplet scaled by column spacing. Compute slice spacing from positions. Validate first and last voxel centers and a left–right asymmetric point through any NIfTI adapter. A converted tensor alone loses the acquisition chain.

For a time-indexed 3D point, compose the preoperative deformation into the intraoperative frame, then the sensor extrinsics and perspective projection. For a slice use the calibrated plane and reject out-of-plane correspondences. Keep estimated deformation and sensor motion separately identifiable. Store [spatial registration][IM49] matrices or [deformable registration][IM50] grids with explicit mapping direction and any pre/post transforms. Test the pull-back used to sample an image independently of the forward point map. Keep source references for [SEG][IM54] masks, distinguishing binary, fractional and label-map encodings. Fractional occupancy alone is not calibrated uncertainty.

**Registration ladder.** Establish rigid pose with independent landmarks or a similarity objective, then evaluate untouched targets. For 3D–3D multi-contrast pairs compare mutual information to surface-distance registration. Add constrained local deformation only after checking rigid residual structure, inverse consistency, Jacobian folding and interfaces that slide. For 2D–3D, [DiffPose, CVPR 2024][IM37] trains a pose regressor on rendered views then refines with differentiable projection. A synthetic follow-up should compare this to explicit search on held-out camera geometries with matched compute. Keep multiple peaks, evaluate both image reprojection and hidden 3D target error, and separate initialization failures from refinement failures. A good overlay on a single projection can leave depth unresolved.

## Two specialty research programs

### Cardiothoracic

**Cardiac timing versus pose.** A [2015 Medical Physics phantom study][IM39] estimated TEE probe pose from depth-resolved X-ray features. A [2021 study][IM40] used a cascade and template library on phantom and human data. Both support investigating probe localization. Neither makes probe alignment a measurement of tissue phase. The [FDA decision for EchoNavigator R5.0][IM45] dated 17 March 2026 concerns substantial equivalence for its specified indications. Its summary describes deriving echo probe position from X-rays for combined displays. That decision attaches to that device and version alone.

Propose a moving eccentric annulus with a fixed, visible probe proxy. Cross independently randomized probe miscalibration, cyclic phase lag and nonperiodic deformation. Use a reference 3D volume, projected fiducials and a sector-like section. Compare probe-only rigid alignment, phase-binned templates and a temporal fit with a latent clock offset. Reserve interior beads as targets, unseen by the optimizer. Report projected probe error alongside hidden bead error and phase-set coverage. Hold out frequencies and irregular cycles. A low first error with high second error is the failure of interest. No mapping to a device, intervention or human anatomy is assumed.

**Thoracic deformation.** [A 2013 porcine specimen study][IM41] used surface and airway constraints followed by intensity-corrected registration. [A 2023 six-case study][IM42] estimated deformation between preoperative CT and intraoperative CBCT after repositioning with sliding interfaces. These are different changes of state. Do not pool deflation and position change as one benchmark.

Use two compressible geometric shells with independent sliding surfaces, an internal branching lattice and hidden beads. Factor global rotation, partial collapse and relative slip independently. Compare a single affine map, a smooth displacement field and a piecewise field with normal-contact constraints and free tangent motion. Score withheld target error by distance to the interface, fold rate and surface overlap. Generate paired synthetic camera views where the visible shell is fixed and internal beads move. A model rewarded only for surface Dice should fail that control. Treat unmatched interiors as uncertain.

### Urogynecology

**Separate plane choice from mask quality.** A [2022 transperineal ultrasound study][IM43] separated selecting a plane of minimal hiatal dimensions from segmenting the hiatus on it. [Dynamic pelvic MRI research][IM44], online 22 October 2025 in volume 37 (2026), describes a six-person prospective pilot using optical flow for mid-sagittal regions across states. The studies have different observables and cohorts. Neither supplies paired MRI, ultrasound and surgical camera ground truth.

Use a tapered three-dimensional aperture and a deformable, offset second ring. Factor elevation tilt, plane translation, support motion, deformation phase and speckle dropout. The reference plane minimizes area within a specified orientation range. Include a near-cylindrical case with several essentially tied planes. Compare an oracle-plane mask, learned plane plus mask, and a volume mask with a derived plane. Report plane-angle and offset errors, area error, Dice on the same plane and the fraction of near-tied planes included in the returned set. Counterfactual control keeps the aperture fixed while translating only the second ring. A tracker that follows that ring should report spurious aperture motion.

**Cross-view transfer boundary.** A separate synthetic surface view should expose only the outer sheet. Hold its texture and projected contour fixed while displacing the hidden aperture. Test MRI-like biased slices versus US-like partially occluded sections at matched and mismatched phases. Compare image-only fusion to fusion conditioned on plane calibration and timestamps, with both randomly missing. Return no cross-frame correspondence when the plane, scale or time is unsupported. Pelvic imaging evidence cannot validate intraoperative reconstruction, implant localization, continence or prolapse outcomes.

## Governance and next use

[US FDA final guidance on predetermined change control plans, August 2025][IM46] recommends describing planned modifications, development and validation methods, and impact assessment. Use these categories as documentation prompts for simulation changes, calibration revisions and new input types. This is neither a regulatory determination nor a product submission. No clinical utility, human testing or device control is proposed.

Test the proposed encoder ablations on a separate geometry generator. Keep synthetic validation separate from any future externally governed evidence. The main go/no-go criterion for expanding the model is fewer confident misses at matched coverage in shifted conditions, with uncertainty intervals by held-out family. Identical-input twins must still trigger ambiguity without independent evidence. A model that appears to distinguish them has likely found leakage.

## Source notes

IM identifiers belong to this report. They are separate from the main atlas and may overlap its sources. The 59 records are readings, not 59 independent studies. Each SHA-256 fingerprints selected numbered web text returned to the original reviewer, not a publisher file or checkpoint. For each page the reviewer retained nonempty numbered lines matching `^L\d+(@P\d+)?: .+\S`, excluded lines with a question mark or at least 2,200 JavaScript code units and joined with LF without a trailing newline before hashing UTF-8. Dynamic extracts can change. No publisher captures, external images or weights are included.

Stable IDs link to original cards, standards, article records and repository sections. [The ledger](imaging-sources.jsonl) records one selected reading per ID. Missing dates, rights and weights remain unknown. Article dates and package releases are different events. The inspiration post was unavailable and contributed no observations.

[IM01]: https://github.com/NVIDIA-Medtech
[IM02]: https://huggingface.co/nvidia/NV-Segment-CTMR
[IM03]: https://huggingface.co/nvidia/NV-Segment-CTMR/tree/main/vista3d_pretrained_model
[IM04]: https://huggingface.co/nvidia/NV-Raw2Insights-US
[IM05]: https://huggingface.co/nvidia/NV-Raw2Insights-US/tree/main
[IM06]: https://huggingface.co/nvidia/NV-Reason-CXR-3B
[IM07]: https://huggingface.co/nvidia/NV-Reason-CXR-3B/blob/main/LICENSE
[IM08]: https://huggingface.co/nvidia/NV-Reason-CXR-3B/tree/main/
[IM09]: https://huggingface.co/nvidia/NV-Reason-CT
[IM10]: https://huggingface.co/nvidia/NV-Reason-CT/tree/main/
[IM11]: https://arxiv.org/abs/2609.27511
[IM12]: https://github.com/microsoft/BiomedParse
[IM13]: https://huggingface.co/microsoft/BiomedParse
[IM14]: https://huggingface.co/microsoft/BiomedParse/tree/main
[IM15]: https://arxiv.org/abs/2405.12971
[IM16]: https://arxiv.org/abs/2511.19046
[IM17]: https://github.com/Joey-S-Liu/MedSAM3
[IM18]: https://huggingface.co/lal-Joey/MedSAM3_v1
[IM19]: https://huggingface.co/lal-Joey/MedSAM3_v1/tree/main
[IM20]: https://huggingface.co/facebook/sam3
[IM21]: https://arxiv.org/html/2506.12186v2
[IM22]: https://arxiv.org/abs/2506.12186
[IM23]: https://github.com/mazurowski-lab/mri_foundation
[IM24]: https://arxiv.org/abs/2403.17834
[IM25]: https://arxiv.org/html/2403.17834v5
[IM26]: https://github.com/ibrahimethemhamamci/CT-CLIP
[IM27]: https://huggingface.co/datasets/ibrahimhamamci/CT-RATE
[IM28]: https://huggingface.co/datasets/ibrahimhamamci/CT-RATE/tree/main/models/CT-CLIP-Related
[IM29]: https://www.sciencedirect.com/science/article/pii/S2589750026000300
[IM30]: https://huggingface.co/youngzhou12/MerMED
[IM31]: https://github.com/yangzhou12/MerMED
[IM32]: https://huggingface.co/Qwen/Qwen3-0.6B
[IM33]: https://huggingface.co/Qwen/Qwen3-0.6B/tree/main
[IM34]: https://github.com/openmedlab/Endo-FM
[IM35]: https://github.com/surgical-vision/servcttk
[IM36]: https://arxiv.org/abs/2012.11779
[IM37]: https://pmc.ncbi.nlm.nih.gov/articles/PMC12505627/
[IM38]: https://arxiv.org/abs/1911.13273
[IM39]: https://pmc.ncbi.nlm.nih.gov/articles/PMC4644157/
[IM40]: https://pubmed.ncbi.nlm.nih.gov/33556925/
[IM41]: https://pubmed.ncbi.nlm.nih.gov/23298134/
[IM42]: https://pubmed.ncbi.nlm.nih.gov/36094966/
[IM43]: https://pmc.ncbi.nlm.nih.gov/articles/PMC9828486/
[IM44]: https://link.springer.com/article/10.1007/s00192-025-06374-w
[IM45]: https://www.accessdata.fda.gov/cdrh_docs/pdf25/K253614.pdf
[IM46]: https://www.fda.gov/regulatory-information/search-fda-guidance-documents/marketing-submission-recommendations-predetermined-change-control-plan-artificial-intelligence
[IM47]: https://dicom.nema.org/medical/dicom/current/output/chtml/part04/sect_B.5.html
[IM48]: https://dicom.nema.org/medical/dicom/current/output/chtml/part03/sect_C.7.6.2.html
[IM49]: https://dicom.nema.org/medical/dicom/current/output/chtml/part03/sect_C.20.2.html
[IM50]: https://dicom.nema.org/medical/dicom/current/output/chtml/part03/sect_C.20.3.html
[IM51]: https://dicom.nema.org/medical/dicom/current/output/chtml/part03/sect_C.8.5.5.html
[IM52]: https://ismrmrd.readthedocs.io/en/latest/
[IM53]: https://dicom.nema.org/medical/dicom/current/output/chtml/part03/sect_C.8.7.6.html
[IM54]: https://dicom.nema.org/medical/dicom/current/output/chtml/part03/sect_C.8.20.2.html
[IM55]: https://dicom.nema.org/medical/dicom/current/output/chtml/part03/sect_C.7.6.5.html
[IM56]: https://dicom.nema.org/medical/dicom/current/output/chtml/part03/sect_C.7.6.16.html
[IM57]: https://dicom.nema.org/medical/dicom/current/output/chtml/part03/sect_C.8.2.html
[IM58]: https://dicom.nema.org/medical/dicom/current/output/chtml/part03/sect_C.8.15.3.10.html
[IM59]: https://github.com/tue-bmd/zea
