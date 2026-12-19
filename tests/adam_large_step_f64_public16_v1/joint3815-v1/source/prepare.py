#!/usr/bin/env python3
"""Bind the unchanged complete large-step consumers to the fresh joint3815 build."""
import ast,hashlib,json,shutil
from pathlib import Path
R=Path(__file__).resolve().parent
B=Path('/run/heptatorch-large-step-comparison-v1/candidate-package-v1')
J=Path('/run/heptatorch-f64-leafview-joint3815-recovery-v2')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def derive(raw,edits):
    text=raw.decode()
    for before,after in edits:assert text.count(before)==1; text=text.replace(before,after)
    restored=text
    for before,after in reversed(edits):assert restored.count(after)==1;restored=restored.replace(after,before)
    assert restored.encode()==raw;ast.parse(text)
    return text.encode(),dict(original=pin(raw),derived=pin(text.encode()),edits=[dict(before=b,after=a) for b,a in edits],whole_original_inverse=True)
lock=json.loads((B/'source-lock.json').read_bytes())
for row in lock['files']:assert pin((B/row['path']).read_bytes())=={k:row[k] for k in ('bytes','sha256')}
out=R/'package-v1';shutil.copytree(B,out);(out/'joint-basis').mkdir();proof={}
for name in ('native.py','run_native.py','source-lock.json'):(out/'joint-basis'/name).write_bytes((B/name).read_bytes())
raw=(B/'native.py').read_bytes()
new,proof['native.py']=derive(raw,[("SOURCE={'bytes': 12464498, 'sha256': '73eefbf346434958dedcac19cb06f910058551d9321be9d5d761b194edcdd859'}","SOURCE={'bytes': 12485885, 'sha256': '0a950cd8417319322cf736180b8811cebb04004469d59160d104caf4f34f01e1'}"),("NATIVE={'bytes': 13209600, 'sha256': '8b007c312300b34c4f3411b378c38bd66db1ee064969806761d3f36bac84aef3'}","NATIVE={'bytes': 13225984, 'sha256': '837200aed19f567a2cf0c782589f0e60fca06c13dde6197ea530e25e64123a4f'}")]);(out/'native.py').write_bytes(new)
raw=(B/'run_native.py').read_bytes();text=raw.decode();start=text.index(" pair=json.loads(admit(root/'build-v2/paired.json'))");stop=text.index(" raw=admit(HERE/'cases.json'",start)
original=text[start:stop];image=pin((J/'public14-package/image_admission.py').read_bytes())
replacement=''' admission_path=root/'public14-package/image_admission.py'
 admit(admission_path,IMAGE_PIN)
 spec=importlib.util.spec_from_file_location('joint3815_complete_original_image_admission',admission_path)
 A=importlib.util.module_from_spec(spec);spec.loader.exec_module(A)
 accepted=A.admit(root,a.build_basis.resolve(),a.view_basis.resolve(),admit,a.parent.resolve(),a.basis_source.resolve())
 assert accepted['source']==N.SOURCE and accepted['native']==N.NATIVE
 pair=json.loads(admit(root/'build-v1/paired.json'))
 modes=[]
 for row in pair['products']:
  sides=[root/'build-v1'/side/row['path'] for side in ('native-first','native-second')]
  actual=[p.stat().st_mode&0o777 for p in sides]
  expected=0o500 if row['path']=='heptatorch' else 0o644
  assert actual==[expected,expected]
  modes.append(dict(path=row['path'],mode=expected))
 accepted['all_66_product_modes_checked_on_both_builds']=True
 accepted['product_modes']=modes
'''.replace('IMAGE_PIN',repr(image))
new,proof['run_native.py']=derive(raw,[("for n in ('root','output'):","for n in ('root','output','build-basis','view-basis','parent','basis-source'):"),(original,replacement),("row=N.observe(root/'build-v2/native-first/heptatorch'","row=N.observe(root/'build-v1/native-first/heptatorch'"),("all_inputs_unchanged=True,source=N.SOURCE","all_inputs_unchanged=True,complete_image_admission=accepted,source=N.SOURCE")]);(out/'run_native.py').write_bytes(new)
save(out/'joint-binding-inverses.json',proof)
save(out/'joint-binding.json',dict(schema='heptatorch.large-step.joint3815-binding.v1',source=dict(bytes=12485885,sha256='0a950cd8417319322cf736180b8811cebb04004469d59160d104caf4f34f01e1'),native=dict(bytes=13225984,sha256='837200aed19f567a2cf0c782589f0e60fca06c13dde6197ea530e25e64123a4f'),complete_image_admission=image,only_source_image_and_full_build_admission_changed=True,original_observe_AST_unchanged=True,public_wire_reader_comparator_plan_unchanged=True,native_executed=False))
old_ast=ast.parse((B/'native.py').read_bytes());new_ast=ast.parse((out/'native.py').read_bytes())
find=lambda t:next(n for n in t.body if isinstance(n,ast.FunctionDef) and n.name=='observe')
assert ast.dump(find(old_ast),include_attributes=False)==ast.dump(find(new_ast),include_attributes=False)
for name in ('public_wire.py','reader.py','compare_component.py','cases.json'):assert (B/name).read_bytes()==(out/name).read_bytes()
files=[dict(path=str(p.relative_to(out)),**pin(p.read_bytes())) for p in sorted(out.rglob('*')) if p.is_file() and p!=out/'source-lock.json']
save(out/'source-lock.json',dict(schema='heptatorch.large-step.joint3815-closed-consumer.v1',files=files))
print(json.dumps(dict(status='PASS_COMPLETE_INVERSES_AND_UNCHANGED_NUMERICAL_OBSERVER_READER_PLAN',files=len(files)+1,admission=image)),flush=True)
