from pathlib import Path
import json,hashlib,shutil,ast
R=Path('/run/heptatorch-f64-leafview-ad3815-v1');P=R/'native-package';P.mkdir(exist_ok=False)
oldroot=Path('/run/heptatorch-f64-leafview-joint3815-recovery-v2/native-package')
for p in oldroot.iterdir():
 assert p.is_file()
 target=P/('basis-joint3815-build.py'if p.name=='build.py'else p.name);shutil.copyfile(p,target);target.chmod(0o644)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
old=(oldroot/'build.py').read_text();proof=pin((R/'source-v1/source-admission.json').read_bytes())
edits=[
 ("S=A.source;SHA='0a950cd8417319322cf736180b8811cebb04004469d59160d104caf4f34f01e1'","S=A.source;SHA='c3a05a98bfefb19d1eeafef1dfe202192d089e0175de8de3c6ef005b5f0163bf'"),
 ("assert pin(S.read_bytes())==dict(bytes=12485885,sha256=SHA)","assert pin(S.read_bytes())==dict(bytes=12491391,sha256=SHA)"),
 ("dict(bytes=11817,sha256='11b075194f6e1de2015af357496983f220cd6fb3cc6ee95c5209c024656457fd')","dict(bytes=%d,sha256='%s')"%(proof['bytes'],proof['sha256'])),
 ("assert proof['whole_function_delta_matches_actual3790'] and proof['functions']==3815","assert proof['status']=='PASS_COMPLETE_SOURCE_AND_GENUINE_LEAF_VIEW_AD_DOMAIN' and proof['functions']==3821 and proof['unchanged_parent_functions']==3811 and len(proof['negative_controls'])==6 and all(x['rejected'] for x in proof['negative_controls']) and proof['complete_original_image_admission']['status']=='PASS_WHOLE_LEAF_VIEW_SOURCE_AND_PAIRED_ADMISSION'"),
 ("dict(bytes=12464498,sha256='73eefbf346434958dedcac19cb06f910058551d9321be9d5d761b194edcdd859')","dict(bytes=12485885,sha256='0a950cd8417319322cf736180b8811cebb04004469d59160d104caf4f34f01e1')"),
 ("'f64-leaf-view-joint3815-v1'","'f64-leaf-view-ad3821-v1'"),
 ("'f64leafviewjointv1'","'f64leafviewadv1'")
]
new=old
for a,b in edits:
 assert new.count(a)==1;new=new.replace(a,b,1)
rev=new
for a,b in reversed(edits):
 assert rev.count(b)==1;rev=rev.replace(b,a,1)
assert rev==old
def function(t,n):return ast.dump(next(x for x in ast.parse(t).body if isinstance(x,ast.FunctionDef)and x.name==n),include_attributes=False)
assert function(old,'run')==function(new,'run')
for name in ('pin','basis_path'):assert function(old,name)==function(new,name)
(P/'build.py').write_text(new)
d=dict(schema='whole-original3815-builder-to-leafviewAD-v1',before=pin(old.encode()),after=pin(new.encode()),edits=[dict(before=a,after=b)for a,b in edits],original_phase_AST_unchanged=True,original_basis_path_AST_unchanged=True,old_phase_timeout=1200,old_unit_count=31)
(P/'leafview-ad-build-inverse.json').write_text(json.dumps(d,sort_keys=True,indent=2)+'\n')
for p in P.iterdir():p.chmod(0o644)
report=dict(status='PASS_COMPLETE_BUILDER_INVERSE_AND_ORIGINAL_RESOURCE_AST',files=[dict(path=p.name,**pin(p.read_bytes()))for p in sorted(P.iterdir())],inverse=d,source_proof=proof)
(R/'builder-preparation.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');(R/'builder-preparation.json').chmod(0o644)
print(json.dumps({'files':len(report['files']),'builder':pin(new.encode()),'proof':proof},sort_keys=True))
