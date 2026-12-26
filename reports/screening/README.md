# When would a second look help?

[Interactive guide](../../docs/screening.html) · [Text model study](models.md) · [Gyn tissue](tissue-gyn.md) · [Heart grafts](tissue-heart.md) · [FDA analysis](robot-screen.md) · [Robot case histories](robot-cases.md)

## Where the question came from

The [original Veridien post](https://x.com/VeridienAI/status/2136269723289751916) describes an Isaac Sim hysterectomy with GPT-6.3 Astra and Claude Opus 5.6. We verified the full post in the browser, plus the [author’s follow-up](https://x.com/VeridienAI/status/2136269735167963250) linking the benchmark. The post was dated December 24 in US Eastern time, December 25 UTC. The developer describes 61,000 simulated tissue elements. That count alone cannot establish tissue realism.

In the [developer’s grading notes](https://veridienlabs.com/benchmarks/#hysterectomy), both systems reached removal. Astra scored 25/100 and passed 8/14 checks. Opus scored 20/100 and passed 7/14. Both cut vessels that had been sealed on only one side. The simulator showed no leak. Both missed the planned cut line. In the Opus run an arm struck the camera housing beyond the simulated camera view. A safety check based only on visible bleeding would have missed both seal violations. Detecting the collision would require an additional view or position measurements. The scripted reference also exceeded a hardware constraint. One attempt per model leaves no basis for a clinical ranking. We verified the claims in the text, without independently replaying trajectories. The current benchmark HTML had a different file digest from the previous capture. We rechecked the hysterectomy card directly.

SurgAtlas supplied our separate question bank. We originally chose it because the authors link multiple-choice items to video segments, which let us remove the video and measure the remaining clues. It cannot establish whether a system would have recognized those simulated failures. Answering an exam question, spotting an issue and preventing an injury have different reference standards.

## Where to invest effort

| Priority | Question | Data to request | First result that matters |
|---|---|---|---|
| 1. Hysterectomy instrument concern | When a surgeon suspects poor sealing, what can the machine establish before an existing fault? | Authorized practice sessions with synchronized request, camera, device status, existing alarms and independent integrity measurements | Extra confirmed problems identified before the existing alarm, false flags on normal attempts, and cases returning insufficient evidence |
| 2. Endometriosis survey | Does a second look add red or white lesions a reader missed? | Full survey recordings including negative cases, independent expert tracks, pathology links where available | Additional unique supported findings per case at a fixed false-prompt budget |
| 3. Heart bypass | When a flow trace looks ordinary, can a second view recover an independently verified graft problem? | Paired numerical flow, imaging, timestamps and adjudicated graft outcomes from multiple sites | Extra confirmed abnormalities captured within a fixed review budget, counting unreadable studies |
| 4. Cardiac robot motion | Does unexpected motion start before a warning that staff already see? | Bench commands, actual position, independent tracker, camera motion and existing alert times | Verified seconds gained over routine detection, with false alerts per hour |

The first priority needs the least clinical data to test mechanically. The other questions require different reference measurements. No unreviewed output should control a device or influence care.

## What can be done now

- Use the published study tables to check where existing methods disagree. We reproduced these counts in the [heart](tissue-heart-counts.py) and [gynecology](tissue-gyn-metrics.py) calculations.
- Audit commercial reports for what can actually be observed. The [FDA screen](fda_screen.py) is reproducible from the public API. The [29 rewritten evidence examples](alarm-vignettes.csv) remove report IDs from model inputs. These shortened examples differ from the [historical scored prompts](models.md#device-reports). The [later FDA audit](later.md) separates 22 descriptions that fit the question from the broader 23-item reference.
- Freeze each research question, its comparator, the time of the request and the cost of a false prompt. Include ordinary sessions, recoveries and ambiguous cases. The analysis must count eligible events when nobody requests a check. Record lead time relative to both first concern and existing fault.

## What requires a lab or hospital

First test with an isolated practice rig and a locked, read-only recorder. Clock synchronization, data quality and independent reference labels come before predictions. Have two reviewers annotate events without seeing model predictions. Retain disagreements. Compare the same sessions with and without each data source, reserving complete devices and sessions for the final evaluation.

Before accessing clinical recordings, obtain applicable institutional review, data-use permissions and privacy controls. Start with authorized retrospective cases. Then test in silent mode with results hidden from care teams. A randomized reader study can measure how behavior changes. A claim that the system reduces patient harm requires separate prospective outcome evidence.
