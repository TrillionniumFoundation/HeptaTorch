"""Complete, offset-checked derivations for the seven-body local checks."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2) + '\n').encode()


def derive(source, target, edits):
    before = (HERE / source).read_text()
    current = before
    steps = []
    for a, b in edits:
        assert a != b and current.count(a) == 1, (source, a)
        at = current.index(a)
        after = current[:at] + b + current[at + len(a):]
        assert after[:at] + a + after[at + len(b):] == current
        steps.append({'input': pin(current.encode()), 'offset': at,
                      'before': a, 'after': b, 'output': pin(after.encode())})
        current = after
    reverse = current
    for step in reversed(steps):
        at = step['offset']
        assert reverse[at:at + len(step['after'])] == step['after']
        reverse = reverse[:at] + step['before'] + reverse[at + len(step['after']):]
        assert pin(reverse.encode()) == step['input']
    assert reverse == before
    with (HERE / target).open('x') as f:
        f.write(current)
    with (HERE / (target + '.inverse.json')).open('xb') as f:
        f.write(enc({'before': {**pin(before.encode()), 'whole_utf8': before},
                     'after': {**pin(current.encode()), 'whole_utf8': current}, 'steps': steps}))


old = json.loads((HERE / 'low-f32-workspace-candidate-v1/retainedlayout_leaf_valid.inverse.json').read_bytes())
extra = json.loads((HERE / 'low-bound-leaf-candidate-v1/COMPLETE_FUNCTION_INVERSE.json').read_bytes())
assert old['after'] == extra['before']
cumulative = {'schema': 'r54.copy112.complete-function-candidate.v1',
              'function': 'retainedlayout_leaf_valid', 'before': old['before'],
              'after': extra['after'], 'steps': old['steps'] + extra['steps'],
              'scope': extra['scope']}
with (HERE / 'low-bound-leaf-candidate-v1/CUMULATIVE_FUNCTION_INVERSE.json').open('xb') as f:
    f.write(enc(cumulative))

derive('CHECK_CAPTURED_ENTRY_BOUNDARY.py', 'CHECK_CAPTURED_ENTRY_BOUNDARY.v2.py', [
    ("    return raw, fs\n", "    fs['gradient_get_public'] = (HERE / 'copy-gradient-query-candidate-v1/gradient_get_public.hepta').read_text()\n    return raw, fs\n"),
    ("               'normalization_cast_capture_r46_v1')},", "               'normalization_cast_capture_r46_v1', 'gradient_get_public')},")])

derive('CHECK_SIX_TYPED_CFG.v2.py', 'CHECK_SEVEN_TYPED_CFG.py', [
    ("sigs={n:H.signature(t)for n,t in fs.items()};r={}", "fs['retainedlayout_leaf_valid']=(HERE/'low-bound-leaf-candidate-v1/retainedlayout_leaf_valid.hepta').read_text()\nfs['gradient_get_public']=(HERE/'copy-gradient-query-candidate-v1/gradient_get_public.hepta').read_text()\nnew=new+('gradient_get_public',)\nsigs={n:H.signature(t)for n,t in fs.items()};r={}"),
    ("SIX_FUNCTION_TYPED_CFG_V2.json", "SEVEN_FUNCTION_TYPED_CFG.json"),
    ("PASS_ALL_SIX_COMPLETE_FUNCTION_TYPED_CFG", "PASS_ALL_SEVEN_COMPLETE_FUNCTION_TYPED_CFG")])

derive('BUILD_CAPTURED_FIXES.v3.py', 'BUILD_CAPTURED_FIXES.v4.py', [
    ('/tmp/heptatorch-copy112-captured-fixes-v3/candidate', '/tmp/heptatorch-copy112-captured-fixes-v4/candidate'),
    ("'retainedlayout_leaf_valid': 'low-f32-workspace-candidate-v1/retainedlayout_leaf_valid.inverse.json',", "'retainedlayout_leaf_valid': 'low-bound-leaf-candidate-v1/CUMULATIVE_FUNCTION_INVERSE.json',\n    'gradient_get_public': 'copy-gradient-query-candidate-v1/COMPLETE_FUNCTION_INVERSE.json',"),
    ("'exactly six changed functions'", "'exactly seven changed functions'"),
    ("r54.copy112.captured-fixes.complete64-source.v3", "r54.copy112.captured-fixes.complete64-source.v4"),
    ("'unchanged_functions': 4464", "'unchanged_functions': 4463"),
    ("build-v3/COMPLETE_SOURCE_CHECK.json", "build-v4/COMPLETE_SOURCE_CHECK.json")])
print(json.dumps({'status': 'PASS_COMPLETE_DERIVATIONS', 'new_controls': 3,
                  'cumulative_leaf_edits': len(cumulative['steps'])}))
