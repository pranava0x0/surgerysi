"""Cross-tabulate public Open-H split metadata. No media, model, or patient data."""
import csv
import json
from pathlib import Path
from urllib.request import urlopen

PIN = 'cd240b2eeac221a9726246d72aa076de4182c214'
BASE = 'https://huggingface.co/datasets/nvidia/PhysicalAI-Robotics-Open-H-Embodiment/raw/' + PIN + '/Surgical/obuda/'
TASKS = ['pegtransfer_1', 'pegtransfer_2', 'rollercoaster_1', 'frs_dome_1',
         'needlethreading_1', 'needlethreading_2', 'pork_1', 'seaspike_1',
         'seaspike_2', 'seaspike_3', 'skinphantom_1']
ROLES = ['train', 'val', 'test']
OUTCOMES = ['perfect', 'recovery', 'failure']


def parse(ranges, n):
    ids = set()
    for pair in ranges.split(','):
        start, stop = map(int, pair.strip().split(':'))
        assert 0 <= start < stop <= n
        new = set(range(start, stop))
        assert ids.isdisjoint(new)
        ids.update(new)
    return ids


def audit(task):
    def get(file):
        with urlopen(BASE + task + '/meta/' + file, timeout=25) as response:
            return response.read()
    info = json.loads(get('info.json'))
    episodes = [json.loads(line) for line in get('episodes.jsonl').splitlines()]
    n = info['total_episodes']
    universe = set(range(n))
    assert sorted(row['episode_index'] for row in episodes) == list(range(n))
    assert sum(row['length'] for row in episodes) == info['total_frames']
    sets = {k: parse(info['splits'][k], n) for k in ROLES + OUTCOMES}
    for keys in [ROLES, OUTCOMES]:
        assert sum(len(sets[k]) for k in keys) == len(set.union(*(sets[k] for k in keys)))
    assert set.union(*(sets[k] for k in OUTCOMES)) == universe
    sets['outside'] = universe - set.union(*(sets[k] for k in ROLES))
    for role in ROLES + ['outside']:
        yield [task, role, *(len(sets[role] & sets[k]) for k in OUTCOMES), len(sets[role])]


if __name__ == '__main__':
    rows = [r for task in TASKS for r in audit(task)]
    with (Path(__file__).resolve().parents[1] / 'data/peg_audit.csv').open('w', newline='') as out:
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow(['task', 'split', *OUTCOMES, 'episodes'])
        writer.writerows(rows)
