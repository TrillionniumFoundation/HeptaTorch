"""Recover already-tested exact candidate bytes; never rerun or confer qualification."""
from pathlib import Path
import hashlib
import json

P = Path(__file__).resolve().parent
def pin(b):
    return {'bytes': len(b), 'sha256': hashlib.sha256(b).hexdigest()}
def need(ok, msg):
    if not ok:
        raise ValueError(msg)
def put(p, b):
    p.parent.mkdir(parents=True, exist_ok=True)
    if p.exists():
        need(p.read_bytes() == b, 'existing candidate bytes differ')
    else:
        with p.open('xb') as f:
            f.write(b)
patch = json.loads((P / 'prepared/PATCH_WITH_WHOLE_INVERSES.json').read_bytes())
relation = json.loads((P / 'prepared/COMPLETE110_RELATION.json').read_bytes())
rows = []
for row in relation['members']:
    name = row['member']
    before = (P / 'inputs/current110' / name).read_bytes()
    need(pin(before) == row['before'], 'entire original member')
    after = before
    if name in patch['files']:
        change = patch['files'][name]
        need(pin(before) == change['before'], 'complete patch before')
        if 'edits' in change:
            for e in change['edits']:
                need(pin(after) == e['whole_before'], 'entire edit input')
                old, new, at = e['before_utf8'].encode(), e['after_utf8'].encode(), e['offset']
                need(after[at:at+len(old)] == old, 'exact original span')
                current = after[:at] + new + after[at+len(old):]
                need(pin(current) == e['whole_after'], 'entire edit output')
                need(current[:at] + old + current[at+len(new):] == after, 'whole inverse')
                after = current
        else:
            need(before == change['before_utf8'].encode(), 'whole manifest before')
            after = change['after_utf8'].encode()
        need(pin(after) == change['after'], 'complete patch after')
    need(pin(after) == row['after'], 'entire frozen candidate member')
    put(P / 'candidate' / name, after)
    need((P / 'candidate' / name).read_bytes() == after, 'entire output reread')
    rows.append({'member': name, **pin(after), 'changed': after != before})
need(len(rows) == 110 and sum(r['changed'] for r in rows) == 3, 'exact complete110 population')
result = {'schema': 'r54.logical-not.frozen-candidate-byte-recovery.v1',
          'status': 'PASS_ALL110_BYTES_EQUALS_PREVIOUSLY_TESTED_CANDIDATE',
          'files': rows, 'original_tests_repeated': False,
          'native_execution': False, 'SOURCE_qualification': None}
put(P / 'prepared/FROZEN_CANDIDATE_RECOVERY.json', (json.dumps(result, sort_keys=True, indent=2)+'\n').encode())
print(json.dumps({'files':len(rows),'changed':sum(r['changed'] for r in rows),'bytes':sum(r['bytes'] for r in rows)}))
