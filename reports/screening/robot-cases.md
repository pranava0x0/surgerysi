# When did the device problem first become apparent?

These seven FDA MAUDE examples retain device observations and later findings relevant to timing. The first reported sign may follow the start of a fault.

| Specialty and device | First reported sign | Later investigation | Timing interpretation | FDA MAUDE key |
|---|---|---|---|---|
| Gynecology · X cart | At setup the power plug would not connect. | Service confirmed cable damage. | Compare with routine setup detection. | [24709734](https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfmaude/detail.cfm?mdrfoi__id=24709734&pc=NAY) |
| Gynecology · Xi vision system | Fault 86 during use recurred after restart. | Bench testing reproduced fault 86. | Earlier warning unknown. | [20868802](https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfmaude/detail.cfm?mdrfoi__id=20868802&pc=NAY) |
| Cardiac · Si cart | Arm fault 23003 recurred during use. | Service reported a different code (22003) and a failing sensor. | Separate the observed alarm from the service diagnosis. | [20241832](https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfmaude/detail.cfm?mdrfoi__id=20241832&pc=NAY) |
| Cardiac · Xi generator | M-36 and intermittent M-31 appeared during use. | Field confirmation, cause unresolved. | Track intermittent alerts. | [50064833](https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfmaude/detail.cfm?mdrfoi__id=50064833&pc=NAY) |
| Cardiac · EndoWrist retractor | Impaired grip and a protruding cable during use. | Bench testing confirmed a broken cable. | Break time relative to observation unknown. | [20058159](https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfmaude/detail.cfm?mdrfoi__id=20058159&pc=NAY) |
| Cardiac · Xi console | Power loss and a nonrecoverable fault near the end of use. | Shared circuit possible, intrinsic defect unconfirmed. | Include power supply evidence. | [24469182](https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfmaude/detail.cfm?mdrfoi__id=24469182&pc=NAY) |
| Cardiac · Xi cart | Arm fault 23008 first seen after use. | Service reproduced the error. | Earlier detectability unknown. | [24709889](https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfmaude/detail.cfm?mdrfoi__id=24709889&pc=NAY) |

## Recall evidence

- A Class II recall initiated in 2025 documents a software implementation problem that let arms remain in clinical use after failing a service diagnostic. The test did not convey pass/fail to the service technicians. An on-demand evaluation could simulate missing diagnostic results and check whether the output flags the missing result. No connection between this recall and the above cases was established. [FDA recall record 217501](https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfRES/res.cfm?id=217501)
- An earlier Class II da Vinci Xi recall documents a manufacturing variation that could cause persistent fault 23087 and loss of arm functionality before or during surgery. The recall was terminated in 2022 and concerns the specified units. [FDA recall Z-1960-2020](https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfRES/res.cfm?id=180598)

## On-demand screening evaluation

Tag first observable evidence as setup, intraoperative, or post-case. Record the observation and the confirmation times separately. Replay only signals that would have been available at the chosen screening time. Score detection by phase, false alerts per run, time gained versus the first existing alarm or human observation, and cases with insufficient input. Use synthetic or authorized bench data and record input gaps. The cases are curated examples from one manufacturer. They do not establish incidence, comparative device safety, pre-fault warning, or screening performance. FDA notes incomplete reporting, uncertain causation, and missing usage denominators. [FDA MAUDE limitations](https://www.fda.gov/medical-devices/mandatory-reporting-requirements-manufacturers-importers-and-device-user-facilities/about-manufacturer-and-user-facility-device-experience-maude-database)
