#!/usr/bin/env python3
"""Verify crosswalk completeness against actual committed manifests; no execution credit."""
import json
from pathlib import Path
root=Path(__file__).resolve().parent
factory=root.parent
cross=json.loads((root/'CROSSWALK.json').read_text())
index=json.loads((root/'INDEX.json').read_text())
historical=json.loads((factory/'acceptance-20261203/matrix/INDEX.json').read_text())
repo=factory.parent.parent
goals={x['id'] for x in index['ids']}
assert len(goals)==200
rows={x['criterion_number']:x for x in cross['criteria']}
assert set(rows)==set(range(1,81))
case_ids=set(); control_ids=set()
for rel in historical['groups']:
    group=json.loads((repo/rel).read_text())
    for c in group['cases']:
        row=rows[c['criterion_number']]
        assert c['criterion']==row['title'] and c['id'] in row['historical_cases']
        assert set(row['relevant_goals']) <= goals and row['relevant_goals']
        assert c['id'] not in case_ids
        case_ids.add(c['id'])
        for control in c['controls']:
            assert control['id'] not in control_ids
            control_ids.add(control['id'])
assert case_ids=={x for row in rows.values() for x in row['historical_cases']}
assert len(case_ids)==400 and len(control_ids)==2000
print('CROSSWALK STRUCTURE PASS: 80 criteria, 400 cases, 2000 inherited control links; no historical execution credit.')
