#!/usr/bin/env python3
"""Pure text derivation of a separate ADleaf20 reference-only workflow."""
from pathlib import Path
import hashlib,json,re
R=Path(__file__).resolve().parent;O=R/'generated'
old=(R/'parent/workflow.yml').read_text()
old_expected=json.loads(re.search(r'^          expected = (.+)$',old,re.M)[1])
new=old.replace('Typed SavedOriginal220 independent16 official reference observations','Typed Saved ADleaf228 independent20 official reference observations')
for a,b in [('typed-saved-original220','typed-saved-adleaf228'),('typed_saved_original220_reference_v1','typed_saved_adleaf228_reference_v1'),
            ('typed_saved_original220_v1','typed_saved_adleaf228_v1'),
            ('all16','all20'),('Collect16','Collect20'),('saved-original16','saved-adleaf20')]:
 new=new.replace(a,b)
new=new.replace('# Capture all20 frozen noAD SavedVariable lifetimes; retain every actual Version, alias and error.',
 '# Capture all20 frozen F32 AD leaf SavedVariable lifetimes; retain every actual Version, alias, grad binding and error.')
new=new.replace('Scope: all20 unchanged six-dtype/rank0..64 noAD SavedVariable lifetimes under full before/after12567-member private official Torch custody. Actual Versions, full17 fields, source-drop retention, mutation errors and directed aliases remain original. Public unpack returns the raw SavedVariable Tensor without detach; TensorImpl, Python and Storage identities and Saved-only retention are observed. No backward, HIA build, candidate/native execution, native comparison or general SavedVariable/autograd compatibility claim.',
 'Scope: all20 unchanged F32/rank0..4 AD leaf SavedVariable lifetimes under full before/after12567-member private official Torch custody. Real leaf backward, grad accumulation, clear/rebuild, actual Versions, full17 fields, Saved-only retention, stale errors and all directed aliases are recorded. The Saved holder accepts the leaf inside a non-Tensor tuple, so its only graph edge owns an independent trigger. Public unpack is raw, without detach; TensorImpl, Python and Storage identities and gradient bindings remain unnormalized. No HIA build, native execution, native comparison, hooks/nonleaf or general SavedVariable/autograd qualification.')
expected={}
prefix='tools/ci/typed_saved_adleaf228_reference_v1/'
for name,pin in old_expected.items():
 target=name.replace('typed_saved_original220_reference_v1','typed_saved_adleaf228_reference_v1').replace('typed_saved_original220_v1','typed_saved_adleaf228_v1')
 if target.startswith(prefix):
  raw=(O/target[len(prefix):]).read_bytes();pin=[len(raw),hashlib.sha256(raw).hexdigest()]
 elif target=='tools/current_runtime/typed_saved_adleaf228_v1/aggregate.hepta':
  pin=[6748956,'00b436448456793d0a463d7e46886f9bd8139a7f3ae593173ed0ed4429294f9b']
 expected[target]=pin
new=re.sub(r'^          expected = .+$',lambda m:'          expected = '+json.dumps(expected,separators=(',',':')),new,count=1,flags=re.M)
assert len(expected)==20
assert new.count('shell: bash')==4 and '--path'not in new
assert new.count('--root "runner-temp=$RUNNER_TEMP" --root "workspace=$GITHUB_WORKSPACE"')==2
assert 'branches: [codex/hia-native-20261210-closure]'in new
start=new.index('    paths:\n')+len('    paths:\n');end=new.index('  workflow_dispatch:',start)
new=new[:start]+''.join('      - '+n+'\n'for n in sorted({'.github/workflows/typed-saved-adleaf228-reference.yml',*expected}))+new[end:]
p=O/'workflow.yml';p.write_text(new)
steps=len(re.findall(r'^      - name:',new,re.M))
(R/'workflow-derivation.json').write_text(json.dumps(dict(schema='saved-adleaf228-reference-workflow-whole-inverse-v1',
 parent=old,current=new,old_expected=old_expected,expected=expected,
 whole_forward=dict(before=old,after=new),whole_inverse=dict(before=new,after=old),
 source_input_count=20,python_ast_modules=14,unchanged_step_count=steps,
 native_and_cold_execution=False,official_execution=None),indent=2)+'\n')
print(json.dumps(dict(workflow_bytes=len(new.encode()),sha256=hashlib.sha256(new.encode()).hexdigest(),inputs=len(expected),paths=21,steps=steps)))

