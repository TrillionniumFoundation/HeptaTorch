"""Preserve the failed checker; require both exact reentrant resync passes."""
import hashlib
import json
from pathlib import Path

P = Path(__file__).resolve().parent


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


before = (P / 'CHECK_CLIENT_GUARD_LIFETIME.v2.py').read_bytes()
assert pin(before) == dict(bytes=18755, sha256='06e9690c8e94acb3fbbc9c66f2a149a2b789f0f9d6651d6fe5b45d59f6e4fb97')
s, steps = before.decode(), []


def edit(a, b):
    global s
    assert s.count(a) == 1
    old, off = s, s.index(a)
    s = s[:off] + b + s[off + len(a):]
    steps.append(dict(ordinal=len(steps) + 1, offset_utf8=len(old[:off].encode()), before=a, after=b,
                      input=pin(old.encode()), output=pin(s.encode())))


for case in ('nested_mutation_in_real_transport_event_is_synchronized',
             'mutable_conversion_reentrant_release_under_gate',
             'original_expected_opcode_conversion_reentrant_release'):
    suffix = "        results.append(dict(case='" + case + "', frames=frames, probes=probes))"
    a = "        assert probes == [(23, 2)] and not owner._native_graph_owners\n" + suffix
    b = "        assert probes == [(23, 2), (23, 2)] and not owner._native_graph_owners\n" + suffix
    edit(a, b)
edit('INDEPENDENT_CLIENT_LIFETIME_ACTUAL.v2.json', 'INDEPENDENT_CLIENT_LIFETIME_ACTUAL.v2.corrected.json')
reverse = s
for step in reversed(steps):
    assert pin(reverse.encode()) == step['output'] and reverse.count(step['after']) == 1
    reverse = reverse.replace(step['after'], step['before'], 1)
    assert pin(reverse.encode()) == step['input']
assert reverse.encode() == before
compile(s, 'CHECK_CLIENT_GUARD_LIFETIME.v2.corrected.py', 'exec')
inverse = dict(schema='r54.independent-lifetime-checker.explicit-rescan-count-correction.v1',
               reason='The nested successful mutation syncs once, then the changed epoch requires the outer inspection to sync again. The still-live Python test variable remains in the weak registry, so both passes probe its lease.',
               before=pin(before), after=pin(s.encode()), before_utf8=before.decode(), after_utf8=s,
               ordered_steps=steps, full_reverse_equal=True, production_source_changed=False)
for name, raw in [('CHECK_CLIENT_GUARD_LIFETIME.v2.corrected.py', s.encode()),
                  ('WHOLE_LIFETIME_RESCAN_COUNT_CORRECTION.json', (json.dumps(inverse, sort_keys=True, indent=2) + '\n').encode())]:
    with (P / name).open('xb') as out:
        out.write(raw)
    assert (P / name).read_bytes() == raw
    print(json.dumps(dict(file=name, **pin(raw)), sort_keys=True))
