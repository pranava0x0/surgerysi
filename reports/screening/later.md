# Can a simple rule read a device report?

We tested whether the text documented a machine error at **any** time. A report can describe a serious problem while saying nothing about error messages. Converting that silence into “no errors reported” changes the evidence.

## How we checked

1. We wrote a [short rule](error_language.py) using the [29 summaries](alarm-vignettes.csv) from 2025. It searches for words like “error” and “fault” and nearby negatives. A positive match takes priority over a denial. With no match, the rule returns unknown. It got 28/29 on the examples used to develop it. It misunderstood a sentence starting with “neither.” We froze the rule before scoring the later set. SHA-256 was `adb0a41efc8876adc346cf2d79a6402d265ef329d234f84c2b446bd9b50a6b88`.
2. We repeated the [FDA selection](robot-screen.md) for reports received from January 1 through September 30, 2026. The date refers to receipt. Some operations occurred earlier. We kept all 14 matching heart reports and the nine hysterectomy reports coded for sealing failure. We joined all entries labeled “Description of Event or Problem” within each report, preserving the wording and replacing line breaks with spaces. The separate manufacturer narratives were excluded. The [field comparison](robot-screen.md#what-was-in-the-manufacturers-follow-up) shows why the distinction matters.
3. Two Sol 6.2 agents separately classified those descriptions without seeing predictions. Both assigned the same labels to all 23. Twelve described an explicit indication, two made a negative statement and nine left the issue unspecified. These are two runs of the same model family, with no clinician adjudication. [Labels and rationales](later-labels.csv)
4. We ran the rule once per record. The two local models used the [same question](alarm_test.py) and all three answer orders. An order-independent rule does not face that extra source of variation. The decision column gives the models credit for individual answers. The last column focuses on whether an omitted detail became an explicit denial. Astra was tested only on rewritten summaries.

## Results

| Method | Correct decisions | Correct in every order | Missing detail read as a denial |
|---|---:|---:|---:|
| Keyword rule with negation | 22/23 | 22/23 (one pass) | 0/9 |
| Gemma 4 E4B | 66/69 | 21/23 | 1/27 |
| Nemotron 3 Nano 4B | 49/69 | 13/23 | 16/27 |

On the nine reports with missing information, Gemma gave the correct answer every time for eight reports. Nemotron did so for one. Both got both explicit negatives right across all orders. When the task is to find evidence in a report, start with a rule and have a reviewer check the source. A one-report difference between the rule and Gemma is too small to establish which will work better on another sample.

The rule missed [report 25142310](https://www.accessdata.fda.gov/scripts/cdrh/cfdocs/cfmaude/detail.cfm?mdrfoi__id=25142310). The description identifies a failed self-test without naming an error message or log. Reviewers counted this as a positive machine indication. The first option in the quiz is narrower, so a reader could reasonably choose unknown. The [score table](later-scores.csv) also gives results excluding this item. The rule then gets 22/22.

The later descriptions have a different balance of labels from the summaries and come from the same manufacturer. Two records (24709889 and 50064833) were already familiar from the [case review](robot-cases.md). Repeated wording may make the rule look stronger than it is. This is a retrospective text audit. It cannot show when the machine knew about an issue or whether clinicians could have acted sooner. [FDA reporting limits](https://www.fda.gov/medical-devices/mandatory-reporting-requirements-manufacturers-importers-and-device-user-facilities/about-manufacturer-and-user-facility-device-experience-maude-database)

## Reproduce

Follow the [local instructions](local.md) with `--later`. The [scoring script](later.py) checks both the report keys and a SHA-256 digest of the joined fields. The checked-in files contain short paraphrases and counts. The original descriptions stay in the private working directory.
