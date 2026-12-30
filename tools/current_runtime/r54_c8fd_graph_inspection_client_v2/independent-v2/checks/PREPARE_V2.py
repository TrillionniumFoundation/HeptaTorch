"""Derive a separate exact-source extension of the frozen lifetime checker."""
import hashlib
import json
from pathlib import Path

P = Path(__file__).resolve().parent


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


before = (P / 'CHECK_CLIENT_GUARD_LIFETIME.py').read_bytes()
assert pin(before) == dict(bytes=11077, sha256='727a684ca527050e2e1f550e5194025f16db3142569ad5eb1171d67cc676048a')
text, steps = before.decode(), []


def edit(old, new):
    global text
    assert text.count(old) == 1
    prior, offset = text, text.index(old)
    text = text[:offset] + new + text[offset + len(old):]
    steps.append(dict(ordinal=len(steps) + 1, offset_utf8=len(prior[:offset].encode()),
                      before=old, after=new, input=pin(prior.encode()), output=pin(text.encode())))


edit("BASE / 'matching_candidate/heptatorch/_tensor.py'", "BASE / 'matching_candidate_v2/heptatorch/_tensor.py'")
edit("dict(bytes=197457, sha256='1879d3bb348b6b48d0913a889368a8f8b785ca8a568bb0a0f29aa96d558109d0')", "dict(bytes=199341, sha256='71dff499c6218fca7ae4c9e7afa3d1e4481c8249e270894fef8ab9791d30686d')")
edit("BASE / 'MATCHING_CLIENT_CANDIDATE.json'", "BASE / 'MATCHING_CLIENT_CANDIDATE.v2.json'")
edit("BASE / 'matching_candidate' / row['path']", "BASE / 'matching_candidate_v2' / row['path']")
edit("str(BASE / 'matching_candidate')", "str(BASE / 'matching_candidate_v2')")
edit("            session._timeout = 1\n            owner.native = session\n", "            session._timeout = 1\n            # The original ten cases begin at a known successful boundary.\n            session._graph_inspection_boundary_clean = True\n            owner.native = session\n")
extra = (P / 'LIFETIME_V2_EXTRA_CASES.py.txt').read_text()
edit("    assert effects.events == []\n", extra + "\n    assert effects.events == []\n")
edit("r54.inspection.independent-production-lifetime-checks.v1", "r54.inspection.independent-production-lifetime-checks.v2")
edit("INDEPENDENT_CLIENT_LIFETIME_ACTUAL.json", "INDEPENDENT_CLIENT_LIFETIME_ACTUAL.v2.json")
after, reverse = text.encode(), text
for row in reversed(steps):
    assert pin(reverse.encode()) == row['output'] and reverse.count(row['after']) == 1
    reverse = reverse.replace(row['after'], row['before'], 1)
    assert pin(reverse.encode()) == row['input']
assert reverse.encode() == before
compile(after, 'CHECK_CLIENT_GUARD_LIFETIME.v2.py', 'exec')
inverse = dict(schema='r54.independent-lifetime-checker.complete-inverse.v2',
               before=pin(before), after=pin(after), before_utf8=before.decode(),
               after_utf8=text, ordered_steps=steps, full_reverse_equal=True,
               complete_added_test_region=pin(extra.encode()))
for filename, raw in [
    ('CHECK_CLIENT_GUARD_LIFETIME.v2.py', after),
    ('WHOLE_INDEPENDENT_LIFETIME_CHECKER_INVERSE.v2.json', (json.dumps(inverse, sort_keys=True, indent=2) + '\n').encode())
]:
    with (P / filename).open('xb') as stream:
        stream.write(raw)
    assert (P / filename).read_bytes() == raw
    print(json.dumps(dict(file=filename, **pin(raw)), sort_keys=True))
