from pathlib import Path
import ast,hashlib,json,shutil
B=Path('/run/heptatorch-scalar66-powcompat3811-portable-recovery-v2/actual-v1/work/public48-v2')
D=Path('/run/heptatorch-wide8-full14-v1/package-v4')
R=Path('/run/heptatorch-mixed48-public14-v1');P=R/'package';P.mkdir(parents=True,exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def write(p,b):assert not p.exists();p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);p.chmod(0o644)
def save(p,v):write(p,(json.dumps(v,sort_keys=True,indent=2)+'\n').encode())
def change(s,b,a,ed):
 assert s.count(b)==1,(b,s.count(b));ed.append(dict(before=b,after=a));return s.replace(b,a,1)
def inverse(b,a,ed):
 s=b.decode()
 for e in ed:assert s.count(e['before'])==1;s=s.replace(e['before'],e['after'],1)
 assert s.encode()==a
 for e in reversed(ed):assert s.count(e['after'])==1;s=s.replace(e['after'],e['before'],1)
 assert s.encode()==b
lock=json.loads((B/'source-lock.json').read_bytes());assert len(lock['files'])==20
assert {p.relative_to(B).as_posix() for p in B.rglob('*') if p.is_file()}=={x['path']for x in lock['files']}|{'source-lock.json'}
for r in lock['files']:
 p=B/r['path'];assert not p.is_symlink() and pin(p.read_bytes())=={k:r[k]for k in('bytes','sha256')}and p.stat().st_mode&511==420
shutil.copytree(B,P/'basis48')
for name in ('native.py','reference.py','cases.json'):write(P/name,(B/name).read_bytes())
recipe=json.loads((D/'derivation.json').read_bytes());write(P/'public14-basis-derivation.json',(D/'derivation.json').read_bytes())
docs=[]
for name in ('public_wire.py','reader.py','compare_component.py'):
 b=(B/name).read_bytes();s=b.decode();ed=[]
 for e in next(x for x in recipe['files']if x['path']==name)['edits']:
  def adapt(v):return v.replace('HTOPT065','HTOPT066').replace('1552','9312').replace('heptatorch.scalar65.wide8','heptatorch.scalar66.wide48')
  s=change(s,adapt(e['before']),adapt(e['after']),ed)
 a=s.encode();inverse(b,a,ed);write(P/name,a);docs.append(dict(path=name,basis_path='basis48/'+name,before=pin(b),after=pin(a),edits=ed))
 for n in ('public_wire.py','reader.py'):
  if name==n:assert a==(D/n).read_bytes().replace(b'HTOPT065',b'HTOPT066')
b=(B/'run_native.py').read_bytes();s=b.decode();ed=[]
s=change(s,"for n in ('root','output'):","for n in ('root','output','admission-package','build-basis','basis14','parent','basis-source'):",ed)
a0=s.index(" pair=json.loads(admit(root/'build-v2/paired.json'))")
b0=s.index(" raw=admit(HERE/'cases.json'",a0)
block=s[a0:b0]
bound=" spec=importlib.util.spec_from_file_location('complete_current3815_public_image',a.admission_package/'image_admission.py')\n A=importlib.util.module_from_spec(spec);spec.loader.exec_module(A)\n accepted=A.admit(root,a.build_basis.resolve(),a.basis14.resolve(),admit,a.parent.resolve(),a.basis_source.resolve())\n N.SOURCE=accepted['source'];N.NATIVE=accepted['native']\n"
s=change(s,block,bound,ed)
s=change(s,"root/'build-v2/native-first/heptatorch'","root/'build-v1/native-first/heptatorch'",ed)
s=change(s,"schema='heptatorch.scalar66.wide48-native-component.v1'","schema='heptatorch.scalar66.wide48-direct-public14-native.v1'",ed)
s=change(s,"all_inputs_unchanged=True,source=N.SOURCE","all_inputs_unchanged=True,complete_image_admission=accepted,source=N.SOURCE",ed)
a=s.encode();inverse(b,a,ed);write(P/'run_native.py',a);docs.append(dict(path='run_native.py',basis_path='basis48/run_native.py',before=pin(b),after=pin(a),edits=ed))
save(P/'derivation.json',dict(schema='heptatorch.scalar66.wide48-full14.complete-inverses.v1',files=docs,cases_byte_identical=True,native_observe_byte_identical=True,reference_byte_identical=True,original_numeric_comparisons_preserved=True,source_admission='Complete current3815 source and both31unit/66product readers; no qualification inherited from public8.'))
write(P/'README.md',b'# Genuine-view public14 for the original mixed/F32 wide48\n\nThe entire original48 plan, reference producer, mathematical observer and fixed Torch reference remain unchanged. Complete original48 sources are retained under basis48. Only the public Tensor factory now constructs real views and directly queries is_view plus all Storage bytes; the saved-frame reader mirrors each actual public request. HTOPT066 remains the optimizer version. Every consumer binds the full3815 source and paired image through its complete current admission. The original Owner8 tables and original35 remain unqualified.\n')
for p in P.rglob('*.py'):ast.parse(p.read_bytes());compile(p.read_bytes(),str(p),'exec')
save(R/'preparation.json',dict(status='PASS_COMPLETE_WHOLE_SOURCE_DERIVATIONS',original48_sources=21,derived_files=len(docs),cases=48,cycles=384,snapshots=9312,fields=130368,reference=dict(bytes=7126759,sha256='c2884ab8380dc1fb0030d2fa972c0b93b6703dfd88768f2e910a936be317ac6b'),native_executed=False,Torch_executed=False,files={p.relative_to(P).as_posix():pin(p.read_bytes())for p in sorted(P.rglob('*'))if p.is_file()}))
print(json.dumps(dict(status='PASS_COMPLETE_WHOLE_SOURCE_DERIVATIONS',files=len(list(P.rglob('*'))),package=str(P))))
