# AI Surgery · Mac Mini handoff to Dot and Air

This handoff records earlier checkpoints. The eight Mini paths became tracked in `3d9e1e2`. All untracked-file instructions, baseline comparisons and the old Air manifest digest below are historical. For the combined candidate use the [current validation workflow](../README.md#validation-and-maintenance) and [join review](surgical-expansion-join-review.md).

**Historical checkpoint · 2026-12-26 06:03 UTC · local review only**

The session title, canonical AISurgery root and `research/dec26-expansion` agree. Dot's fast-forward to `920313645e0da55fe2113e1e4dde3b03f3c7845c` is present. Local status was one ahead of the locally recorded upstream. No fetch or remote PR inspection. All five prior Mini files were present before this continuation. Three additions bring this review to **eight untracked files**. The Air’s tracked tree remains intact.

Start with the [Air comparison, source receipts and join results](surgical-expansion-join-review.md). Sol’s high-priority corrections are in XC1 and XC4, the restricted deposit in XC3 and the reader linkage in XR1/XG6 of the [evidence supplement](cardiac-gyn-evidence-expansion.md). The [roadmap](next-experiment-roadmap.md) distinguishes what the Air already tested from work that still requires independent metadata.

* [Original controls](../research/surgical_expansion_controls.py) and [tests](../research/test_surgical_expansion_controls.py) now reject malformed tuple keys, bare strings and blank identifiers.
* [Join gate](../research/surgical_expansion_join_gate.py) and [tests](../research/test_surgical_expansion_join_gate.py) check four pinned aggregate files and run independent synthetic fault injections. The real row-level status is unavailable. Simultaneous corruption of the trusted reference and export is a tested blind spot.
* The remaining file is this handoff. No tracked docs, result tables, guide code, datasets, source ledgers, manifests or frozen snapshots were edited. No training, patient media, outreach, paid calls, commit, push or new PR.

### Final Sol follow-up

Reproduced both join defects on the original fixture. The gate now refuses a declared child with no references and includes unexpected rows when checking claimed parent roles. The aggregate check compares each phase against fixed recording and second counts for the named cadence. All 23 Mini tests passed, including 42 single-field mutations, 12 count-preserving phase substitutions and controls for reordered or overlapping exports. See the [scope and limitations](surgical-expansion-join-review.md). No Air row-level certification is possible without an independent acquisition map and upstream ledger.

The final candidate check used a temporary Git index limited to these eight paths. File bytes were checked against its object IDs. Whitespace, credential, signed-link, contact and sensitive-data checks found no unresolved flags. One long-string alert was the public FDA guidance URL in XR3, verified by inspection. The real index stayed unchanged. These are limited pattern checks. Dot should repeat checks on the combined diff. No new model comparisons, source downloads or historical response-hash revalidation.

### Earlier validation on the Air snapshot · 05:07 UTC

17 Mini tests passed. Phase C and the documentary validator passed with output writes suppressed. All 29 frozen files checked. All 163 tracked entries of the existing Air integrity inventory matched. The inventory also lists an untracked machine-specific `.DS_Store` missing on the Mini. Do not create it. The manifest itself matches the baseline. The nine groups exported by the Air's result builder matched the checked-in JS bytes. No browser UI test or clinical replication. Limited sensitive-pattern and link checks are review aids only.

### Remaining decisions for Dot and Air

1. Keep the extra 12 TMVP videos as surgeon-separated by author report, with unknown site, temporal and patient independence. Preserve the 27 validation role and generator naming conflict. Resolve XC4’s segment units and annotator workload before any duration-based analysis.
2. Retain the Zenodo v1 and published cardiac counts separately until a crosswalk exists. Flag the matching Japanese reader evidence for possible reuse. Keep the distinct product and paper records. The second visual AutoLaparo table read is complete. Release-level reconciliation remains open.
3. Have a future authorized data steward freeze parent, stream, clock and label lineage independently before export. Return aggregate counts only. Without those inputs the existing Air tables cannot be certified at row level. Dot owns combined diff review and any later integration on the same PR.

## Checkpoint 1 · 2026-12-26 04:33 UTC

The current session title names AI Surgery. The existing AISurgery root, surgerysi origin, research/dec26-expansion branch and clean starting HEAD `9cb40ee` agree. Read the baseline, specialty reports, data dictionary and relevant tables, agenda, counterchecks and four experiments. No repeat runs. Preserve the existing shared PR. Dot owns integration after review.

Primary-source triage found a split naming discrepancy and an additional mitral evaluation set in [Lan et al. §§3 and 5](https://openreview.net/pdf/ac145a17582c8b255095a2f143d9d915279757c1.pdf), conflicting marginals on the [AutoLaparo page](https://autolaparo.github.io/) versus [paper p. 5](https://arxiv.org/pdf/2208.02049#page=5), and a later [IS5000 software clearance](https://www.accessdata.fda.gov/cdrh_docs/pdf26/K261823.pdf). Verify joins and denominators before using any of these as benchmark inputs. No change to canonical records.

## Checkpoint 2 · 2026-12-26 04:40 UTC · historical before the fast-forward

Five new, untracked files in the existing canonical checkout. Normal `git diff` omits them. No edits to tracked content, original data, evidence IDs, guide or integrity outputs. No new branch, checkout, commit, push, release or PR. No clinical files, paid services, model runs or outreach. This is a coherent stopping point ahead of the 07:26 ET deadline.

| File | Inspect first |
|---|---|
| [Evidence expansion](cardiac-gyn-evidence-expansion.md) | Local X keys, primary links, sections, dates, access limits, roles, grants and device records |
| [Roadmap](next-experiment-roadmap.md) | Completed controls followed by four future experiments and stop decisions |
| [Controls](../research/surgical_expansion_controls.py) | Transcribed counts, exact expected crossings, key comparisons and grouped calibration |
| [Tests](../research/test_surgical_expansion_controls.py) | Seven offline tests including nulls, deliberately mismatched keys and exhaustive small allocations |
| This handoff | Scope, commands and open checks for Dot and Air |

## Offline Mini controls

Run from the repository root with Python 3.9 or newer.

~~~sh
git status --short --branch
python3 -B research/surgical_expansion_controls.py
python3 -B research/surgical_expansion_join_gate.py
python3 -B -m unittest discover -s research -p 'test_surgical_expansion*.py' -v
~~~

### Earlier project-wide checks for Dot

These commands are separate from the eight-file follow-up. The validator normally writes three files. This invocation suppresses those writes in memory.

~~~sh
python3 -B research/verify.py
python3 -B - <<'PY'
import re
import runpy
from pathlib import Path
from unittest.mock import patch

with patch.object(Path, 'write_text', return_value=0) as sink:
    check = runpy.run_path('audit/validate.py')
assert check['result']['passed'] and sink.call_count == 3
for path in Path('research').glob('*surgical_expansion*.py'):
    for label, pattern in check['patterns'].items():
        assert not re.search(pattern, path.read_text()), (path, label)
PY
~~~

### Historical only · untracked review before 3d9e1e2

The following printed the eight additions before tracking. Git returns 1 for a difference.

~~~sh
for item in reports/cardiac-gyn-evidence-expansion.md reports/next-experiment-roadmap.md reports/surgical-expansion-{handoff,join-review}.md research/{,test_}surgical_expansion_{controls,join_gate}.py
do
  git diff --no-index -- /dev/null "$item" || test "$?" = 1 || exit 1
done
~~~

### Historical only · pinned Air inventory and payload at 9203136

~~~sh
python3 -B - <<'PY'
import json,hashlib,runpy,subprocess
from pathlib import Path
tracked=set(subprocess.check_output(['git','ls-files'],text=True).splitlines())
manifest='audit/sha256-manifest.json'
raw=Path(manifest).read_bytes()
assert hashlib.sha256(raw).hexdigest()=='27c92bcba7b52a117110c06d40088d9f92dd1bd50625d443611f3023c4e2a657'
inventory=json.loads(raw)['files']
assert tracked-{manifest}=={r['path'] for r in inventory if r['path'] in tracked}
for row in inventory:
    if row['path'] not in tracked:
        print('excluded untracked machine entry',row['path'])
        continue
    data=Path(row['path']).read_bytes()
    assert len(data)==row['bytes'] and hashlib.sha256(data).hexdigest()==row['sha256'],row['path']
print('matched tracked',len(tracked)-1,'plus pinned manifest')
payload=runpy.run_path('audit/results.py')['build']()
rendered='const resultsData = '+json.dumps(payload,ensure_ascii=False,separators=(',',':'),allow_nan=False)+';\n'
assert rendered.encode()==Path('docs/results-data.js').read_bytes()
print('site payload matches',list(payload))
PY
~~~
