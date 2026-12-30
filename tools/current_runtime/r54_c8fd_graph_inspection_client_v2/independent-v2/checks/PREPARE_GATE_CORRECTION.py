"""Call the unchanged internal direct-probe API under its production owner gate."""
import hashlib
import json
from pathlib import Path
P = Path(__file__).resolve().parent
def pin(b):
    return dict(bytes=len(b), sha256=hashlib.sha256(b).hexdigest())
before = (P / 'CHECK_CLIENT_GUARD_LIFETIME.v2.corrected.py').read_bytes()
assert pin(before) == dict(bytes=18792, sha256='5cfed57fb1378933459e793d067452bc288a741a96218d578df8c98b6fbcf027')
s, steps = before.decode(), []
changes = [
    ("        try:\n            tensor._OwnedGraphNativeSession._graph_probe(session, 23, 3)\n", "        try:\n            with owner._gate:\n                tensor._OwnedGraphNativeSession._graph_probe(session, 23, 3)\n"),
    ('INDEPENDENT_CLIENT_LIFETIME_ACTUAL.v2.corrected.json', 'INDEPENDENT_CLIENT_LIFETIME_ACTUAL.v2.final.json')]
for a, b in changes:
    assert s.count(a) == 1
    old, off = s, s.index(a)
    s = s[:off] + b + s[off + len(a):]
    steps.append(dict(ordinal=len(steps) + 1, offset_utf8=len(old[:off].encode()), before=a, after=b,
                      input=pin(old.encode()), output=pin(s.encode())))
reverse = s
for step in reversed(steps):
    assert pin(reverse.encode()) == step['output'] and reverse.count(step['after']) == 1
    reverse = reverse.replace(step['after'], step['before'], 1)
    assert pin(reverse.encode()) == step['input']
assert reverse.encode() == before
compile(s, 'CHECK_CLIENT_GUARD_LIFETIME.v2.final.py', 'exec')
inverse = dict(schema='r54.independent-lifetime-checker.direct-probe-gate-correction.v1',
               reason='The production direct-probe callers already hold TensorSession._gate. The independent direct-call fixture must hold the same gate; the original transport test checks it.',
               before=pin(before), after=pin(s.encode()), before_utf8=before.decode(), after_utf8=s,
               ordered_steps=steps, full_reverse_equal=True, production_source_changed=False)
for name, raw in [('CHECK_CLIENT_GUARD_LIFETIME.v2.final.py', s.encode()),
                  ('WHOLE_LIFETIME_DIRECT_PROBE_GATE_CORRECTION.json', (json.dumps(inverse, sort_keys=True, indent=2) + '\n').encode())]:
    with (P / name).open('xb') as out:
        out.write(raw)
    assert (P / name).read_bytes() == raw
    print(json.dumps(dict(file=name, **pin(raw)), sort_keys=True))
