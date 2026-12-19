from pathlib import Path
import shutil,json,hashlib
R=Path('/run/heptatorch-leafview-ad-diagnostic3815-v1');old=R/'package-v3';new=R/'package-v4';new.mkdir(exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
for p in old.iterdir():shutil.copyfile(p,new/p.name);(new/p.name).chmod(0o644)
s=(old/'run.py').read_text()
edits=[
 ("('root','admission-package','build-basis','basis14','parent','basis-source','output')","('root','admission-package','build-basis','basis14','parent','basis-source','candidate-root','candidate-admission','output')"),
 (" admitted=A.admit(a.root.resolve(),a.build_basis.resolve(),a.basis14.resolve(),read,a.parent.resolve(),a.basis_source.resolve())"," admitted=A.admit(a.root.resolve(),a.build_basis.resolve(),a.basis14.resolve(),read,a.parent.resolve(),a.basis_source.resolve())\n V=module(a.candidate_admission/'image_admission.py','leafview_diagnostic_complete_candidate_admission')\n candidate_admitted=V.admit(a.candidate_root.resolve(),a.build_basis.resolve(),a.basis14.resolve(),read,(a.root/'source-v1/aggregate.hepta').resolve(),a.basis_source.resolve(),a.root.resolve(),a.admission_package.resolve(),a.parent.resolve())"),
 ("binary=a.root/'build-v1/native-first/heptatorch';rows=[]","binary=a.candidate_root/'build-v1/native-first/heptatorch';rows=[]"),
 ("report=dict(status='PASS_COMPLETE_LEAFVIEW_AD_DIAGNOSTIC_SOURCE',cases=84,complete_image_admission=admitted,inputs=inputs","report=dict(status='PASS_COMPLETE_LEAFVIEW_AD_DIAGNOSTIC_SOURCE',cases=84,complete_image_admission=admitted,complete_candidate_admission=candidate_admitted,inputs=inputs"),
 ("snapshots=sum(r['snapshots']for r in rows),complete_image_admission=admitted,inputs=inputs","snapshots=sum(r['snapshots']for r in rows),complete_image_admission=admitted,complete_candidate_admission=candidate_admitted,inputs=inputs")
]
t=s
for a,b in edits:assert t.count(a)==1;t=t.replace(a,b,1)
rev=t
for a,b in reversed(edits):assert rev.count(b)==1;rev=rev.replace(b,a,1)
assert rev==s
(new/'run.py').write_text(t)
d=json.loads((old/'driver-inverse.json').read_bytes());d['edits'] +=[dict(before=a,after=b)for a,b in edits];d['after']=pin(t.encode());(new/'driver-inverse.json').write_text(json.dumps(d,sort_keys=True,indent=2)+'\n')
rows=[]
for p in sorted(new.iterdir()):
 if p.name!='source-lock.json':rows.append(dict(path=p.name,**pin(p.read_bytes())))
(new/'source-lock.json').write_text(json.dumps(dict(schema='ordinary-public-leafview-ad-candidate-source-v4',files=rows),sort_keys=True,indent=2)+'\n')
for p in new.iterdir():p.chmod(0o644)
assert (new/'cases.json').read_bytes()==(old/'cases.json').read_bytes()
(R/'preparation-v4.json').write_text(json.dumps(dict(before=pin(s.encode()),after=pin(t.encode()),edits=[dict(before=a,after=b)for a,b in edits],cases=pin((new/'cases.json').read_bytes()),math_and_public_transport_unchanged=True),sort_keys=True,indent=2)+'\n')
print(json.dumps(dict(driver=pin(t.encode()),edits=len(edits),cases_unchanged=True)))
