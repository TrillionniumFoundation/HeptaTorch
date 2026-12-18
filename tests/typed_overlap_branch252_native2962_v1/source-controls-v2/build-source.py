#!/usr/bin/env python3
"""Repair the source generator with exact forward and inverse byte edits."""
import ast
import hashlib
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent
original = (ROOT / 'basis-derive-v1.py').read_bytes()
assert len(original) == 19322 and hashlib.sha256(original).hexdigest() == '83d5fa7338fe4d7a994ec403c412b06703d4c12088cefca138627604e7ca7859'
text = original.decode('ascii')
edits = []
def replace(label, old, new):
    global text
    assert text.count(old) == 1, (label, text.count(old))
    at = text.index(old)
    edits.append(dict(label=label, offset=at, old=old, new=new))
    text = text[:at] + new + text[at + len(old):]
for name in ('HELPERS', 'FORWARD', 'FINAL'):
    tree = ast.parse(text)
    node = next(n for n in tree.body if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and n.targets[0].id == name)
    before = ast.get_source_segment(text, node)
    value = ast.literal_eval(node.value)
    assert all(not line or line.startswith(' ') for line in value.splitlines())
    value = '\n'.join(line[1:] if line else line for line in value.split('\n'))
    after = name + " = '''" + value + "'''"
    replace('match-real-parent-block-indent-' + name, before, after)
before = "\"   def read_value(token):\\n    memory,_=owner('observe-value');return tensor(memory,token)\\n\""
after = "\"  def read_value(token):\\n   memory,_=owner('observe-value');return tensor(memory,token)\\n\""
assert text.count(before) == 2
replace('helper-selection-real-two-space-scope', before + ', ' + before, after + ', ' + after)
replace('forward-start-real-three-space-scope', "source.text.index('    view=None;current=leaf\\n')", "source.text.index('   view=None;current=leaf\\n')")
before = "'    held_final=[read_value(token)for token in held]\\n'"
after = "'   held_final=[read_value(token)for token in held]\\n'"
assert text.count(before) == 2
for index in range(2):
    at = text.index(before)
    old = text[at - 22:at + len(before) + 15]
    replace('final-boundary-real-three-space-scope-' + str(index), old, old.replace(before, after))
replace('release-boundary-real-three-space-scope', 'source.text.index("    call((211,1,4,leaf,0,0,0,0),\'release-leaf\')", start)', 'source.text.index("   call((211,1,4,leaf,0,0,0,0),\'release-leaf\')", start)')
tree = ast.parse(text)
function = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'derive')
before = ast.get_source_segment(text, function)
marker = '    source = Derivation(observer)\n'
admission, construction = before.split(marker, 1)
assert admission.endswith("    assert rows is reference_data['cases'] and len(rows) == 252\n")
after = admission + '    return _construct_sources(observer, bound, reference, compressed, reader, population)\n\n\n' + 'def _construct_sources(observer, bound, reference, compressed, reader, population):\n' + marker + construction
replace('separate-pure-construction-after-unchanged-reference-admission', before, after)
candidate = text.encode('ascii')
compile(candidate, '<branch252-deriver-v2>', 'exec', dont_inherit=True, optimize=0)
backward = candidate
for edit in reversed(edits):
    at, old, new = edit['offset'], edit['old'].encode(), edit['new'].encode()
    assert backward[at:at + len(new)] == new
    backward = backward[:at] + old + backward[at + len(new):]
assert backward == original
forward = original
for edit in edits:
    at, old, new = edit['offset'], edit['old'].encode(), edit['new'].encode()
    assert forward[at:at + len(old)] == old
    forward = forward[:at] + new + forward[at + len(old):]
assert forward == candidate
def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
with (ROOT / 'derive.py').open('xb') as stream:
    stream.write(candidate)
report = dict(status='SOURCE_EDITED_PENDING_CONSTRUCTION_CONTROL', original=pin(original), candidate=pin(candidate), edits=edits, whole_forward_and_inverse=True, actual_reference_admission_prefix_unchanged=True, actual_reference_produced=False, native_executed=False)
with (ROOT / 'whole-source-inverse.json').open('x') as stream:
    json.dump(report, stream, indent=2, sort_keys=True)
    stream.write('\n')
print(json.dumps({k:v for k,v in report.items() if k != 'edits'}, sort_keys=True))
