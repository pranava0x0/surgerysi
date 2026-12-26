# What could a surgical robot check on request?

A report about a hysterectomy describes a surgeon questioning the seal quality. The instrument fault came about ten minutes later. The useful research question is whether a second check at that first concern would have found an abnormality. The narrative gives us a clock to beat. It supplies neither the earlier telemetry nor an independent measurement of seal quality. [FDA report 23468573](https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfmaude/detail.cfm?mdrfoi__id=23468573)

## A public-data experiment

We retrieved Intuitive manufacturer reports that the FDA received during calendar 2025. We first searched all available narrative fields. We then kept only the FDA event type “Malfunction” and required a phrase explicitly naming the procedure and its timing in the description of the event. The [script](fda_screen.py) specifies the exact wording. This favors a common reporting template and misses alternate wording. Reports categorized as injury or death fall outside this screen. No clinical event rate can be calculated. [openFDA event API](https://open.fda.gov/apis/device/event/) · [FDA limitations](https://www.fda.gov/medical-devices/mandatory-reporting-requirements-manufacturers-importers-and-device-user-facilities/about-manufacturer-and-user-facility-device-experience-maude-database)

| Step | Heart | Hysterectomy |
|---|---:|---:|
| Mention of cardiac, mitral, coronary or CABG / hysterectomy | 123 | 1,081 |
| Classified as malfunction | 20 | 859 |
| Matched da Vinci procedure and timing wording | 17 | 788 |
| Wording before the procedure | 2 | 29 |
| Wording during the procedure | 15 | 748 |
| Wording after the procedure | 0 | 11 |

We checked all three excluded heart descriptions. Two mentioned a cardiac probe grasper without identifying heart surgery. One named mitral repair later in the description and was a real miss. Thus a surgical instrument name can generate an irrelevant hit, and a strict phrase can drop an eligible report. The timing phrases describe how the report was introduced. Setup can extend into anesthesia or port placement. The phrases cannot establish when an earlier warning was possible.

Six of the 17 heart reports and 58 of the 788 hysterectomy reports carried the specific problem code “Unintended System Motion.” The hysterectomy set also included 97 “Output Problem,” 92 “Visual Prompts will not Clear,” 70 “Material Split, Cut or Torn,” and 12 “Failure to Seal.” Reports can have multiple codes. The sets represent different operations, coding practices and exposure. Comparing their counts cannot establish relative risk.

## Do reports of sealing problems support an alarm-only screen?

We read the event descriptions of all 12 matching reports coded “Failure to Seal.” Even that code spans different complaints, including jaws failing to close and a blade failing to retract. An occurrence of *error*, *errors*, *fault*, *faults* or *faulted* retrieved six descriptions. Five contained explicit negative statements. Treating keyword hits as alarms would invert their meaning.

| What the description actually supports | Report keys |
|---|---|
| Staff suspected a problem before a later explicit fault | [23468573](https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfmaude/detail.cfm?mdrfoi__id=23468573) |
| Negative statement about errors, including absence of reported or associated errors | 21135357, 22583880, 22611413, 22912033, 23528883 |
| No usable error chronology in the reviewed field | 21088979, 21171981, 21361648, 23344762, 23761289, 23775278 |

These are single-reviewer, exploratory labels for one text field. Later investigations may add information. Reports 22583880 and 22611413 have nearly identical narratives. We count separate report keys, never assume independent incidents. The six unknowns stay unknown. A negative description cannot exclude an unrecorded signal.

## What was in the manufacturer’s follow-up?

We linked the event description and the additional manufacturer narrative for each of the 12 keys. In the five with negative statements, three manufacturer narratives mention generator errors. Two have the same event date and very similar text. Collapsing that possible duplicate pair leaves two of four. The extra field can include findings from later tests or different parts of the system. It cannot establish that an alert was visible at the time.

| Event description | What further investigation added |
|---|---|
| [21135357](https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfmaude/detail.cfm?mdrfoi__id=21135357) · No error reported during the problem | A conductor was broken. The instrument failed electrical continuity and cautery tests. |
| [22583880](https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfmaude/detail.cfm?mdrfoi__id=22583880) and [22611413](https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfmaude/detail.cfm?mdrfoi__id=22611413) · No associated errors or displayed messages | One filing reports generator code 25913. The other mentions high initial impedance. Testing could not reproduce the problem. Count the possible duplicate only once in a sensitivity check. |
| [22912033](https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfmaude/detail.cfm?mdrfoi__id=22912033) · No reported error | Returned hardware showed damage that prevented testing. Its state at the time of the complaint remains uncertain. |
| [23528883](https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfmaude/detail.cfm?mdrfoi__id=23528883) · Normal sounds despite a visual concern | The device passed bench tests. Generator code 25913 appeared in logs with no established connection to the complaint. |

The most informative [case](https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfmaude/detail.cfm?mdrfoi__id=23468573) is outside that negative subset. Staff reported hearing completion tones despite what they described as an incomplete seal. The subsequent review mentions three high initial impedance events among 74 recorded seal events, a grip problem and a dislodged ring. The filing does not place those signals relative to the first concern. It has no independent measurement of tissue integrity. A “cycle complete” indicator answers a different question from “did the seal hold?”

For a first prototype, keep separate fields for what staff saw, what the generator recorded, what the instrument recorded, how the tissue appeared and what independent testing established. Each needs its own time and an option for missing information. A broken conductor and a visual concern with a passing bench test should produce different research labels.

[All 12 paired findings](seal-followup.csv) · [Verify the source text and three cited log findings](seal_followup.py). Run `python3 -B reports/screening/seal_followup.py` from the repository root. The script checks field hashes against openFDA. The interpretations are manual.

## The experiment to run next

1. **Before a case.** On an authorized test bench, compare existing setup checks with a read-only review of prior diagnostics, unresolved recurring faults and missing test outcomes. Count additional confirmed faults found before ordinary detection, plus unnecessary flags per 100 ordinary setups. A missing diagnostic result must remain unknown. [FDA recall 217501](https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfRES/res.cfm?id=217501)
2. **At the first concern.** In recorded bench sessions, freeze evidence at the request. Compare explicit alarms alone, device logs alone, images alone and both together. Include normal attempts, recovered faults and requests with no usable signal. Use independent bench findings as the reference. For seal questions, device status, visual appearance and independently verified integrity are distinct outcomes. A service diagnosis recorded tomorrow cannot enter today's model.
3. **For cardiac drift.** Test unintended movement against ordinary camera motion, intended repositioning and motion of the target itself. Compare synchronized measured versus requested position and an independent tracking reference, where available. A camera image alone cannot establish the command. [FDA report 21679195](https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfmaude/detail.cfm?mdrfoi__id=21679195)
4. **Score whether time was gained.** Record the first human concern, first existing alarm, check request, result delivery and independent fault time separately. Credit a warning only if the correct result arrived before the specified comparator. A check requested by staff cannot claim to beat the concern that triggered it. Measure misses among all eligible faults including cases nobody checked. Also report false alerts per hour, unnecessary interruptions, unreadable checks and 95th-percentile response time. Keep complete cases, devices and sites on separate sides of the split.

This is a retrospective research design. A reduction in interruptions or injuries would need a prospective comparison with routine practice. Nothing here controls equipment or clears a device for use.

[Seven case histories and two recalls](robot-cases.md) · [Aggregate counts](fda-counts.csv)

## Reproduce

Run `python3 -B fda_screen.py | diff -u fda-counts.csv -` within this folder. The script uses the public openFDA endpoint and retains no narratives on disk. We used the 2026-12-09 API update, fetched 2026-12-26. The manual labels are fixed to the reviewed report IDs. Counts can change with FDA updates. SHA-256 of sorted included report keys joined by LF, no trailing LF, was `1112acfe806342f2b7df3f185a823cc0f8c13c233bb6e74d3524af6239bfeebe` (heart) and `d70738f93d13b5156454c662f41853d91a2d3266b8be5608ed3d32f4df0d9e4c` (hysterectomy).

## Scoring a bench replay

Run `python3 -B reports/screening/replay_timing.py --test` to exercise the [scorer](replay_timing.py) on synthetic timing checks, or supply a CSV path instead of `--test`. We have no time-aligned bench records yet. The FDA case does not supply these inputs.

Use one row per method for each eligible check opportunity, whether a request was made or not. Define the opportunities, the independent fault reference and the last useful response time before collecting scores. For a seal experiment the reference would be a failed or intact seal. A separate analysis can use a hardware fault as its reference. Do not combine them into one outcome.

| Column | Meaning |
|---|---|
| `session`, `opportunity`, `method` | Anonymous bench IDs and replay method, such as video, logs or both |
| `reference` | Independent finding of `fault`, `normal` or `unverified` |
| `request_s`, `existing_alert_s` | First request and first related routine alert, blank when absent |
| `end_s` | Prespecified end of the useful observation window |
| `last_input_s`, `delivered_s` | Time the last input became available and time the result arrived. Leave both blank for a missing output. |
| `result` | `flag`, `clear`, `unsure`, `no_result` or `no_request` |

All times are seconds on a single synchronized clock. Match methods on identical opportunities and requests. Use the time an input became available, which may be later than its internal timestamp. Independently check the recorded feed for future information. The script can only check declared times.

A flag has to arrive strictly before both the routine alert and the end to earn lead time. No routine alert means no measurable lead. Those timely flags count separately. Report early flags against **all** verified faults, including those without requests. False flags and false reassurance count even when late. Review unverified cases separately. The median lead applies only to earlier correct flags. The 95th percentile response time includes abstentions but excludes missing results, which have their own count. Synthetic checks solely establish that these rules execute as intended.
