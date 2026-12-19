from pathlib import Path
import json,hashlib,ast
R=Path('/run/heptatorch-f64-leafview-ad3815-v1');P=R/'admission-preparation-v1';P.mkdir(exist_ok=False)
old=Path('/run/heptatorch-f64-leafview-joint3815-recovery-v2/public14-package/image_admission.py').read_text()
start=old.index(" M=load(package/'compose.py'")
end=old.index(" pair=json.loads(read(root/'build-v1/paired.json'))",start)
oldsource=old[start:end]
newsource=""" M=load(package/'compose.py','actual_leaf_view_AD_composer')
 L=load(baseline_root/'source-package/compose.py','actual_parent3815_composer')
 original_admission=load(baseline_admission/'image_admission.py','complete_original3815_image_admission')
 parent_admitted=original_admission.admit(baseline_root,basis_root,basis,read,ancestor_input,basis_source)
 graft_lock=json.loads(read(package/'graft-lock.json'))
 parent=read(parent_input,graft_lock['parent']);source=read(source_dir/'aggregate.hepta',SOURCE)
 source_proof_raw=read(source_dir/'source-admission.json',dict(bytes=81725,sha256='c320a07ad17a33d5f82ab789f1e6c0cb464c52b20cfdc4319dd2ee062db0d3d3'))
 source_proof=json.loads(source_proof_raw)
 derived,old,current=M.derive(parent,read(package/'kernels.hepta'),graft_lock)
 B=L.module(baseline_root/'source-package/checkers/basis-dense-builder.py','actual_leaf_view_complete_builder')
 assert derived==source and B.parse_source(source)['definitions']==current
 assert len(old)==3815 and len(current)==3821 and source_proof['functions']==3821 and source_proof['unchanged_parent_functions']==3811
 assert source_proof['status']=='PASS_COMPLETE_SOURCE_AND_GENUINE_LEAF_VIEW_AD_DOMAIN' and source_proof['source']==SOURCE and source_proof['parent']==graft_lock['parent']
 assert source_proof['whole_parent_inverse'] and source_proof['whole_inputs_rechecked'] and source_proof['complete_call_DAG'] and source_proof['highest_ssa_slot']==1504
 assert source_proof['complete_original_image_admission']==parent_admitted
 assert len(source_proof['negative_controls'])==6 and all(c['rejected'] for c in source_proof['negative_controls'])
 for p,want in source_proof['inputs'].items():
  read(Path(p),{k:want[k] for k in ('bytes','sha256')});assert stat.S_IMODE(Path(p).stat().st_mode)==want['mode']
"""
edits=[
 ("SOURCE=dict(bytes=12485885,sha256='0a950cd8417319322cf736180b8811cebb04004469d59160d104caf4f34f01e1')","SOURCE=dict(bytes=12491391,sha256='c3a05a98bfefb19d1eeafef1dfe202192d089e0175de8de3c6ef005b5f0163bf')"),
 ("NATIVE=dict(bytes=13225984,sha256='837200aed19f567a2cf0c782589f0e60fca06c13dde6197ea530e25e64123a4f')","NATIVE=ACTUAL_NATIVE_PLACEHOLDER"),
 ("def admit(root,basis_root,basis,read,parent_input,basis_source):","def admit(root,basis_root,basis,read,parent_input,basis_source,baseline_root,baseline_admission,ancestor_input):"),
 (" for item in json.loads(read(here/'physical-binding-inverse.json'))['files']:\n  inverse(read(here/item['basis']),read(here/item['path']),dict(basis=item['before'],derived=item['after'],edits=item['edits']))\n"," inverse(read(here/'basis-image_admission.py'),read(here/'image_admission.py'),json.loads(read(here/'admission-inverse.json')))\n"),
 (oldsource,newsource),
 ("'physical-binding-inverse.json','build-inputs-lock.json'}","'physical-binding-inverse.json','build-inputs-lock.json','basis-joint3815-build.py','leafview-ad-build-inverse.json'}"),
 (" inverse(read(build_package/'basis-prereset-build.py'),read(build_package/'build.py'),json.loads(read(build_package/'physical-binding-inverse.json')))"," inverse(read(build_package/'basis-prereset-build.py'),read(build_package/'basis-joint3815-build.py'),json.loads(read(build_package/'physical-binding-inverse.json')))\n d=json.loads(read(build_package/'leafview-ad-build-inverse.json'));inverse(read(build_package/'basis-joint3815-build.py'),read(build_package/'build.py'),dict(basis=d['before'],derived=d['after'],edits=d['edits']))"),
 ("status='PASS_WHOLE_LEAF_VIEW_SOURCE_AND_PAIRED_ADMISSION',source=SOURCE","status='PASS_WHOLE_F64_LEAF_VIEW_AD_SOURCE_AND_PAIRED_ADMISSION',parent_admission=parent_admitted,source=SOURCE")
]
s=old
for a,b in edits:
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b,1)
rev=s
for a,b in reversed(edits):
 assert rev.count(b)==1;rev=rev.replace(b,a,1)
assert rev==old
ast.parse(s)
(P/'basis-image_admission.py').write_text(old)
(P/'image_admission.template.py').write_text(s)
(P/'edits-template.json').write_text(json.dumps([dict(before=a,after=b)for a,b in edits],sort_keys=True,indent=2)+'\n')
for p in P.iterdir():p.chmod(0o644)
print(json.dumps(dict(files=3,whole_edits=len(edits),template_bytes=len(s.encode()))))
