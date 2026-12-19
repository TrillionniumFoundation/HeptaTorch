#!/usr/bin/env python3
import ast,hashlib,json,shutil
from pathlib import Path
R=Path('/run/heptatorch-beta27-comparison-v1');R.mkdir(exist_ok=False)
B=Path('/run/heptatorch-scalar66-powcompat3811-v1/legacy65-wide8-package-v1');C=Path('/run/heptatorch-optimizer-f64-workbench-v4/beta27-reference-source-v1/cases.json')
REF=Path('/run/heptatorch-optimizer-f64-workbench-v4/beta27-complete-fixed-reference-report.json')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
assert pin(C.read_bytes())==dict(bytes=53985,sha256='da08c0ce68f1ab97f9c435670c87ba57abd24dd7dad7d45aedf2af67b9087cf3')
assert pin(REF.read_bytes())==dict(bytes=2359675,sha256='da47d3740d6e13b083dbf1275972d1d1c022758d40ba2830296e421a7067825a')
def segment(src,name):
 tree=ast.parse(src);return ast.get_source_segment(src,next(n for n in tree.body if getattr(n,'name',None)==name))
roots={'baseline':Path('/run/heptatorch-scalar66-f32-wide-recovery-v2'),'candidate':Path('/run/heptatorch-scalar66-powcompat3811-v1')}
for role,root in roots.items():
 P=R/(role+'-package-v1');shutil.copytree(B,P);originals={};edits=[]
 def edit(name,changes):
  p=P/name;old=p.read_text();text=old
  for a,b in changes:
   assert a in text,(name,a);text=text.replace(a,b)
  if text!=old:originals[name]=old.encode();p.write_text(text);edits.append(dict(path=name,before=pin(old.encode()),after=pin(text.encode()),replacements=[dict(before=a,after=b) for a,b in changes]))
 common=[("dict(bytes=27472,sha256='2bab9e99085701c99138b03cda58ae345a0edfa3510b1989429c895bdd394349')","dict(bytes=53985,sha256='da08c0ce68f1ab97f9c435670c87ba57abd24dd7dad7d45aedf2af67b9087cf3')"),('cases=8,cycles=64','cases=16,cycles=128'),('PASS_COMPLETE_PUBLIC8_NATIVE_OBSERVATIONS','PASS_COMPLETE_PUBLIC16_BETA27_NATIVE_OBSERVATIONS'),('heptatorch.scalar65.wide8-','heptatorch.scalar65.beta27-')]
 edit('run_native.py',common+[("==8 and plan['expected_cycle_count']==64 and plan['expected_snapshot_count']==1552","==16 and plan['expected_cycle_count']==128 and plan['expected_snapshot_count']==3104"),('FAIL_PUBLIC8_NATIVE','FAIL_PUBLIC16_BETA27_NATIVE')])
 edit('compare_component.py',common+[("dict(bytes=1190549,sha256='e1ce9aff8448712bd1fd7690b2049d91a1c6423c4baddd84e17efcaf318353eb')","dict(bytes=2359675,sha256='da47d3740d6e13b083dbf1275972d1d1c022758d40ba2830296e421a7067825a')"),('OBSERVED_FIXED_TORCH_ADAM_BINARY64_OPTIONS_F64_PUBLIC8','OBSERVED_FIXED_TORCH_ADAM_BETA27_POWER_F64_PUBLIC16'),("reference['cases']==native['cases']==8 and reference['cycles']==native['cycles']==64 and reference['snapshots']==native['snapshots']==1552","reference['cases']==native['cases']==16 and reference['cycles']==native['cycles']==128 and reference['snapshots']==native['snapshots']==3104"),('len(snapshots)==1552 and total_fields==1552*12','len(snapshots)==3104 and total_fields==3104*12')])
 if role=='baseline':
  edit('native.py',[('12464498','12314385'),('73eefbf346434958dedcac19cb06f910058551d9321be9d5d761b194edcdd859','056985dd75734f12732987b90566c7fb8db2381f30de54e4581847da57467ec9'),('13209600','13111296'),('8b007c312300b34c4f3411b378c38bd66db1ee064969806761d3f36bac84aef3','cb8d7e19620e6dad206a60c5d87ced8a65b6cc66add1632d8f210c4909377211')])
 originals['cases.json']=(P/'cases.json').read_bytes();(P/'cases.json').write_bytes(C.read_bytes())
 originals['source-lock.json']=(P/'source-lock.json').read_bytes()
 for n,b in originals.items():
  q=P/'beta27-basis'/n;q.parent.mkdir(exist_ok=True,parents=True);q.write_bytes(b)
 for e in edits:
  actual=(P/e['path']).read_text()
  for x in reversed(e['replacements']):actual=actual.replace(x['after'],x['before'])
  assert actual.encode()==originals[e['path']],e['path']
 assert (P/'reader.py').read_bytes()==(B/'reader.py').read_bytes() and (P/'public_wire.py').read_bytes()==(B/'public_wire.py').read_bytes()
 assert segment((P/'native.py').read_text(),'observe')==segment((B/'native.py').read_text(),'observe')
 for f in P.rglob('*.py'):ast.parse(f.read_text())
 derived=dict(schema='heptatorch.beta27.consumer-derivation.v1',role=role,root=str(root),basis=str(B),changes=edits,whole_modified_file_inverses_verified=True,full_observe_unchanged=True,whole_reader_and_wire_unchanged=True,plan=pin(C.read_bytes()),reference=pin(REF.read_bytes()),cases=16,cycles=128,snapshots=3104,fields_per_snapshot=12,all_expected_bytes_unchanged=True)
 (P/'beta27-derivation.json').write_text(json.dumps(derived,sort_keys=True,indent=2)+'\n')
 files=[dict(path=str(f.relative_to(P)),**pin(f.read_bytes())) for f in sorted(P.rglob('*')) if f.is_file() and f!=P/'source-lock.json']
 (P/'source-lock.json').write_text(json.dumps(dict(schema='heptatorch.beta27.closed-consumer.v1',files=files),sort_keys=True,indent=2)+'\n')
 print(json.dumps(dict(role=role,files=len(files)+1,modified=[e['path'] for e in edits],status='PASS_WHOLE_INVERSES_AND_UNCHANGED_OBSERVATION')))
shutil.copyfile('/run/heptatorch-scalar66-powcompat3811-v1/inputs/basis-process.py',R/'basis-process.py')
shutil.copyfile(__file__,R/'derive.py')
