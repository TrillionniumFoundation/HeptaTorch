"""Prepare unchanged original84/36 consumers for a named single-cold functional scope."""
from pathlib import Path
import ast,hashlib,json,os,stat
HERE=Path(__file__).resolve().parent
R=Path('/run/heptatorch-scan3924-tracked-leaf-portable-v4/actual-v2')
P=HERE/'repository/tests/saved3840_public84_reshape36_v1/source-prepared-v1/package/inputs'
OUT=HERE/'functional-single-cold-v1/package'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644);assert p.read_bytes()==b and p.lstat().st_nlink==1
def derive(before,edits):
 text=before.decode()
 for a,b in edits:assert text.count(a)==1,(a,text.count(a));text=text.replace(a,b,1)
 after=text.encode();ast.parse(after)
 for a,b in reversed(edits):assert text.count(b)==1;text=text.replace(b,a,1)
 assert text.encode()==before
 return after,dict(before=pin(before),after=pin(after),edits=[dict(before=a,after=b,count=1)for a,b in edits],whole_original_recovered=True)
def main():
 os.umask(0o022);assert not OUT.exists();OUT.mkdir(parents=True);copies=[]
 for source,name,count in[(P/'observer','observer84',29),(P/'native36','observer36',17),(P/'comparison84','comparison84',5),(P/'comparison36','comparison36',12),(HERE/'ad84-recovered-v1/originals/ad84/package/admission','legacy-admission',78)]:
  files=sorted(p for p in source.rglob('*')if p.is_file());assert len(files)==count and not any(p.is_symlink()for p in source.rglob('*'))
  for p in files:
   b=p.read_bytes();assert p.stat().st_mode&511==420;q=OUT/name/p.relative_to(source);put(q,b);copies.append(dict(source=str(p),path=q.relative_to(OUT).as_posix(),**pin(b)))
 basis=(HERE/'functional-controller-draft-v1.py').read_bytes()
 edits=[
  ("save(a.output/'single-cold-before.json',enc(before))","save(a.output/'single-cold-before.json',enc(before));observation=a.output/'observation';observation.mkdir()"),
  ("D.observe(binary,a.output/('case-%03d'%case['index']),case)","D.observe(binary,observation/('case-%03d'%case['index']),case)"),
  ("araw=(a.actual/'report.json').read_bytes()","araw=(a.actual/'observation/report.json').read_bytes()"),
  ("P.run(package,a.actual,a.output/'raw-replay',pin(araw))","P.run(package,a.actual/'observation',a.output/'raw-replay',pin(araw))"),
  ("(a.actual/'report.json').read_bytes()==araw","(a.actual/'observation/report.json').read_bytes()==araw"),
  ("closed(a.source_lock_sha256);save(a.output/'report.json',enc(report));print(","closed(a.source_lock_sha256);save(a.output/'report.json',enc(report));\n if a.mode=='native':save(observation/'report.json',enc(report))\n print(")
 ]
 current,proof=derive(basis,edits);put(OUT/'run.py',current);put(OUT/'controller-basis/draft-controller-v1.py',basis)
 wb=(HERE/'single-cold-witness-draft-v1.py').read_bytes();wc,wp=derive(wb,[('for i in(0,1):','for i in(0,1,2):')]);put(OUT/'witness.py',wc);put(OUT/'controller-basis/draft-witness-v1.py',wb)
 reports=[]
 for name in ('complete-source.json','complete-source-parent-v3.json','complete-source-parent-v3-parent-v2.json','complete-source-parent-v3-parent-v2-parent.json'):
  p=R/'paired-native'/name;b=p.read_bytes();d=json.loads(b);reports.append(dict(path='paired-native/'+name,status=d['status'],**pin(b)))
 source=dict(bytes=12854820,sha256='64f3cdb5d211eb9e3f3b4fe9ebb543a0d2fdc05e50e674fdc906985bf37f75d5')
 projected=dict(bytes=11713841,sha256='c5f1ce5c1cc325f8e6731d042d0ee6644759f0655be3d7f04730aa6476b3ab72')
 image=dict(bytes=13639680,sha256='c0d3543464a91c785d41c74d490796b789fc6febff9830335733d319ef7971bf')
 assert pin((R/'tracked-leaf-v4/generated/aggregate.hepta').read_bytes())==source and pin((R/'tracked-leaf-v4/reachable/aggregate.hepta').read_bytes())==projected and pin((R/'paired-native/native-first/heptatorch').read_bytes())==image
 first_build=dict(bytes=49351,sha256='83361d10c9d13b332dfa8ff79befca27b179863f36ab12d6ba795fddd8a88c07');assert pin((R/'paired-native/native-first/build.json').read_bytes())==first_build
 outer=R.parent/'entry-actual-v2-control/terminal.json';references={}
 for name,path,w in [
  ('ad84',HERE/'ad84-recovered-v1/originals/ad84/fixed-reference-complete-originals.tar.gz',dict(bytes=1928520,sha256='95836d4713d8719e01547fee9816183fd037822d47b8aa35cd7fad86d5f17382')),
  ('reshape36',HERE/'reshape36-recovered-v1/originals/reshape36/fixed-reference-complete-originals.tar.gz',dict(bytes=1927496,sha256='46f754a0b39ff124d59bdef209f196c31afe90548cd532fca27751563f3db20b'))]:
  assert pin(path.read_bytes())==w;references[name]=dict(path=str(path),**w)
 binding=dict(scope='SINGLE_COLD_FUNCTIONAL_ONLY_PAIRED_AND_PUBLIC_ENTRY_UNQUALIFIED',paired_qualification_granted=False,public_entry_qualification_granted=False,actual_root=str(R),source=source,projected=projected,image=image,first_build=first_build,source_reports=reports,successful_controls=['parent-source-control','rank5-source-control','tracked-leaf-source-control','paired-native/complete-source-control','paired-native/native-first-control'],outer_terminal=dict(path=str(outer),**pin(outer.read_bytes())),references=references)
 put(OUT/'binding.json',enc(binding));put(OUT/'functional-wrapper-derivation.json',enc(dict(controller=proof,witness=wp,unchanged_original_files=copies,original_observe_replay_compare_negative_controls_unchanged=True,original_paired_admission_main_not_executed=True)))
 files=[dict(path=p.relative_to(OUT).as_posix(),mode=420,**pin(p.read_bytes()))for p in sorted(OUT.rglob('*'))if p.is_file()]
 raw=enc(dict(schema='heptatorch.original84-36.single-cold-functional-source.v1',files=files));put(OUT/'source-lock.json',raw)
 report=dict(status='PREPARED_UNCHANGED_ORIGINAL84_36_FUNCTIONAL_CONSUMERS',source_lock=pin(raw),files=len(files)+1,original_files=len(copies),binding=pin(enc(binding)),all_original_consumers_and_source_gates_unchanged=True,paired_qualification_granted=False,public_entry_qualification_granted=False)
 put(OUT.parent/'preparation.json',enc(report));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
