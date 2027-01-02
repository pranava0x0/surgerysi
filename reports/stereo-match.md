# Separating camera motion, timing and stream identity

Open **Calibration** or **Robot match** in the stereo lab. The [protocol](stereo-match-plan.md) sets the criteria for the two experiments. The [sequence test](stereo-sequence-plan.md) was designed after seeing the single-window results. [Scores and example traces](stereo-match.json) · [Sequence scores](stereo-sequence.json) · [Earlier depth experiment](stereo-delay.md)

## A delayed image and a moving camera can produce identical rows

Let v(t) be a mark's projected vertical coordinate. A right camera delayed by d sees v(t−d). A synchronous camera with a vertical image shift of v(t−d)−v(t) records exactly the same row. We reused the noise samples so even the noisy target pairs are identical. No rule using only these traces can distinguish these two causes on both trials.

A stationary mark at a known common row provides a separate observation of camera translation. Subtract its measured right-minus-left row at each right frame. Then minimize the target root mean square row difference over integer lags −6 through +6, comparing left t with corrected right t plus lag. Withhold if the best error exceeds 0.8 px, the next smallest error is less than 0.15 px worse, or fewer than 48 samples remain on common support. Each observation has independent 0.18 px Gaussian noise within a trial. This construction assumes rectified views and a translation shared by both marks.

Each column pair below gives exact lag counts out of 64 for the **mitral ring / cystoscopy inlet**. All trajectories use invented geometry. Each surface reuses 32 positive and 32 negative four-frame paths across conditions. In the mimic the timing offset is zero. The recorded robot task supplies no specialty validation.

| Condition | Zero lag | Correlation | Target RMS | Fixed mark with rejection |
|---|---:|---:|---:|---:|
| Delay only | 0 / 0 | 64 / 64 | 64 / 64 | 64 / 64 |
| Vertical shift mimicking delay | 64 / 64 | 0 / 0 | 0 / 0 | 64 / 64 |
| Delay, drift and step | 0 / 0 | 64 / 64 | 64 / 63 | 64 / 64 |
| Same perturbation with glare | 0 / 0 | 42 / 36 | 39 / 39 | 64 / 64 |
| Reference hidden during drift | 0 / 0 | 64 / 64 | 64 / 63 | 0 / 0 |

With the reference hidden the rule withheld every estimate, including recoverable ones. It also withheld on every wrong-path, stationary and repeating-path control for both geometries. All three baselines issued estimates on every control. The simulated rule met the prespecified thresholds. This is a controlled example of what the additional measurement identifies. It cannot establish clock accuracy in physical cameras.

The [generator](../research/stereo_match.py) projects vertex zero of the [bending surfaces](../research/stereo_geometry.py) except in the still and period-eight controls. The crop spans indices 8–119 of the source path. Drift runs from −1 to +1 px plus a 1.5 px step at source index 60. Glare erases right crop indices 42–65 and leaves 60 common target samples. The wrong view uses a separate seed 10,000 higher. The calibrated estimate uses a separate noisy observation of the stationary mark in each view. No timestamp enters this estimate.

## Matching robot video to motion

We reused the [UIC SITL CRCD data](https://huggingface.co/datasets/SITL-Eng/CRCD/tree/f597d230356f4e6d46516b83c2baa4f52c923358/data) by Oh et al. under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Extraction and transformations](stereo-delay.md#extraction-and-scoring) describe the two ex vivo porcine gallbladder excerpts. B_1 is disjoint from A_1 but has been analyzed before. All test windows are from one recording. Matching means membership in the original 100-frame group. The common time base supplies no independent truth for physical latency.

Fit a 12-input ridge predictor of stereo image change on the first five A_1 windows. On each candidate pair score every lag by the lower correlation over the two 30-sample joint intervals. The image samples can overlap between intervals across candidate lags. Accept only if the peak exceeds the maximum of 20 mismatched calibration pairs from the last five A_1 windows (0.269600 rounded). This split and score differ from the earlier ten-window ridge. The test compares all ten B_1 image windows against all ten joint windows. No timestamp or window identity enters the score.

| Reader | True native /10 | Wrong native /90 | Wrong shifted /360 | Changes issued /40 | Within one frame /40 |
|---|---:|---:|---:|---:|---:|
| Thresholded ridge | 2 | 13 | 50 | 8 | 8 |
| Same score without threshold | 10 | 90 | 360 | 40 | 26 |
| Summed joint correlation | 10 | 90 | 360 | 40 | 28 |
| Zero lag | 10 | 90 | 360 | 40 | 0 |
| Always withhold | 0 | 0 | 0 | 0 | 0 |

The threshold failed both acceptance and recovery criteria. Eight correct changes among eight issued came from just two windows. Only 2 of the 15 accepted native pairs were true. A wrong shifted pair counts whenever the shifted input passes, independent of native acceptance. A change requires two decisions and compares shifted lag minus native lag with the injection. The four shifts reuse each window. No binomial independence assumption applies.

### Shift recovery on mismatched streams

In an exploratory count after scoring, **45 of 46** wrong pairs accepted at both native and shifted timing reproduced the added shift within one frame. These comparisons reused 13 distinct mismatches. All eight issued true changes came from windows 1 and 4. A chance correlation peak can move with the image trace even when the joint trace belongs to a different window. Reproducing a shift therefore provides little evidence here that the streams belong together.

The calculation below uses the [stored scores](stereo-match.json) from the project root. It excludes the diagonal. Of the 50 mismatches accepted after shifting, four failed at native timing.

```python
import json
from pathlib import Path

motion = json.loads(Path("reports/stereo-match.json").read_text())["motion"]
native = motion["tests"][2]
errors = []
for shift, grid in zip((-4, -2, 0, 2, 4), motion["tests"]):
    if shift == 0:
        continue
    for i, row in enumerate(grid):
        for j, shifted in enumerate(row):
            base = native[i][j]
            if i != j and min(base["score"], shifted["score"]) > motion["threshold"]:
                errors.append((i, j, abs(shifted["lag"] - base["lag"] - shift)))
print(sum(e <= 1 for i, j, e in errors), len(errors), len({(i, j) for i, j, e in errors}))
```

## Five windows in order

The [sequence reader](../research/stereo_sequence.py) refits on all A_1 windows and ranks 120 assignments by maximum mean within-window correlation at one common lag. The 60-sample support and ±8 search match the pair experiment. Each alternative gets its own lag. Ties take the worse rank. The first six ranks pass. This relative rule always favors some orders, even if the actual partner is absent.

| Added frames | First half rank | First lag | Second half rank | Second lag |
|---:|---:|---:|---:|---:|
| −4 | 4 | −6 | 8 | −4 |
| −2 | 8 | −8 | 12 | −2 |
| 0 | 3 | −7 | 12 | 0 |
| +2 | 7 | −5 | 12 | +2 |
| +4 | 7 | −3 | 12 | +4 |

All 88 native and 352 shifted assignments with every window displaced were rejected. Opposite-half and reversed candidates were rejected in all ten tests each. Only one native sequence passed. The only issued change was +1 for a −4 injection. The reader recovered 0/8 changes against 7/8 for ungated summed correlation and 0/8 for zero change. The recovery criterion failed. The second half tracked every shift but never passed at native timing. These rankings describe two adjacent excerpts, not independent recordings or calibrated probabilities.

## Vertical shear across the image

[Spatial protocol](stereo-shear-plan.md) · [Simulation](../research/stereo_shear.py) · [Per-path decisions](stereo-shear.json)

A fixed mark on the left cannot measure a shift that depends on column. Let u be the right target column divided by 80 px. Add 4u sin(0.13t) px to the earlier drift and step, using the source frame index t. Measure the same shift at u = −1 and +1 with noisy references, then interpolate between them at the noisy observed target column. Refuse extrapolation. A third mark at zero vetoes the fit when its RMS difference from the midpoint exceeds 0.65 px. All readers now use the same residual and separation gates, including the uncorrected reader.

For each surface, 64 fresh synchronized paths and the corresponding signed-delay paths gave the following outcomes. Each table cell applies separately to all 64 paths in each timing condition. The middle check met its criteria but added no decisions over the two-mark rule.

| Field | Left mark | Two edges | With center veto |
|---|---|---|---|
| Translation | Exact | Exact | Exact |
| Shear | Withheld | Exact | Exact |
| Shear plus visible curvature | Withheld | Withheld | Withheld |
| Curvature invisible to all three marks | Withheld | Withheld | Withheld |
| Target alone mimics another lag | Withheld | Wrong | Wrong |

The uncorrected rule withheld throughout. The curvature terms were 2 cos(0.21t)(1−u²) and 5 cos(0.21t)u(1−u²) px respectively. The second vanishes at all three references. The moving point still failed the residual test. In the final condition we added the exact difference between an alternative target row and the observed ideal row at that frame, leaving the reference observations unchanged. The alternative lag was the opposite signed lag, or alternating ±4 when synchronized. The resulting low residual supported the wrong lag.

## A second moving point

[Moving-point protocol](stereo-witness-plan.md) · [Generator](../research/stereo_witness.py) · [Lag profiles](stereo-witness.json)

On new seeds, vertex 18 represents a mark on the opposite side of the ring or at the other inlet. Each point has independent observation noise. They share the same camera field and fixed references. Require both corrected estimates to agree. On each surface, in each timing condition, this recovered all 64 clean paths and withheld on 64/64 target-only distortions and 64/64 missing second points. It accepted 64/64 wrong lags when both moving points mimicked the same alternative lag. The target-only and clean criteria passed. Shared corruption remains indistinguishable to this rule.

## Irregular light as a separate measurement

[Light protocol](stereo-light-plan.md) · [Generator and gate](../research/stereo_light.py) · [Traces and decisions](stereo-light.json)

In a further synthetic experiment each view measures the brightness of one irregular light. Generate 128 independent uniform values between −1 and 1. Use right gain 0.7, offset 0.4 and independent Gaussian noise with standard deviation 0.14 on both views. Remove five random left samples and ten contiguous right samples. The reader receives only the measured traces. It uses common support, at least 48 samples, peak correlation at least 0.65 and a lead of at least 0.20 over the next lag. The repeating control tiles eight samples. The unrelated control uses an independent source. The mistimed trace reverses the sign of the imposed delay.

Each cell gives **exact / wrong / withheld** on 64 new signed-delay paths. Counts were identical for the two surfaces. The conditions reuse paths within a surface. These synthetic controls were designed after observing earlier failures.

| Perturbation | Two moving points | Light only | Require agreement |
|---|---|---|---|
| Clean | 64 / 0 / 0 | 64 / 0 / 0 | 64 / 0 / 0 |
| Both rows distorted | 0 / 64 / 0 | 64 / 0 / 0 | 0 / 0 / 64 |
| Unrelated or repeating light, each | 64 / 0 / 0 | 0 / 0 / 64 | 0 / 0 / 64 |
| Light mistimed | 64 / 0 / 0 | 0 / 64 / 0 | 0 / 0 / 64 |
| Both channels wrong together | 0 / 64 / 0 | 0 / 64 / 0 | 0 / 64 / 0 |

The combined rule met the single-channel fault criteria. Disagreement cannot tell us which channel failed. Withholding also costs 64 valid motion estimates when only the light is unreliable. No light signal from CRCD was used. There is no independent acquisition clock in the recorded experiment.

## Reproduction

Use the [prior environment and feature extraction](stereo-delay.md#reproduction). With the retained feature file these commands are offline. No patient images or raw video enter the outputs.

```sh
python3 research/stereo_match.py "$FEATURE_FILE"
python3 research/stereo_sequence.py "$FEATURE_FILE"
python3 research/stereo_shear.py
python3 research/stereo_witness.py
python3 research/stereo_light.py
python3 -m unittest discover -s research -p test_stereo_match.py
```

[Decision code](../research/stereo_match.py) · [Offline tests](../research/test_stereo_match.py) · [Browser data](../docs/stereo-match-data.js)
