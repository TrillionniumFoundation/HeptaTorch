#!/usr/bin/env python3
"""Check complete original48 derivations and actual current3815 admission before observations."""
from pathlib import Path
import argparse,ast,hashlib,importlib.util,json,subprocess,sys
HERE=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def module(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def inverse(old,new,d):
 assert pin(old)==d['before']and pin(new)==d['after']
 s=old.decode()
 for e in d['edits']:assert s.count(e['before'])==1;s=s.replace(e['before'],e['after'],1)
 assert s.encode()==new
 for e in reversed(d['edits']):assert s.count(e['after'])==1;s=s.replace(e['after'],e['before'],1)
 assert s.encode()==old
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in ('root','output','admission-package','build-basis','basis14','parent','basis-source','reference'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False);inputs={}
 def read(p,want=None):
  assert p.is_file()and not p.is_symlink();b=p.read_bytes()
  if want is not None:assert pin(b)==want,(p,pin(b),want)
  inputs[str(p.resolve())]=pin(b);return b
 lock=json.loads(read(HERE/'source-lock.json'));assert not any(p.is_symlink()for p in HERE.rglob('*'))
 assert {p.relative_to(HERE).as_posix()for p in HERE.rglob('*')if p.is_file()}=={r['path']for r in lock['files']}|{'source-lock.json'}
 for row in lock['files']:
  path=HERE/row['path'];assert path.stat().st_mode&511==420;raw=read(path,{k:row[k]for k in('bytes','sha256')})
  if path.suffix=='.py':compile(raw,str(path),'exec')
 oldlock=json.loads(read(HERE/'basis48/source-lock.json'));assert len(oldlock['files'])==20
 for row in oldlock['files']:read(HERE/'basis48'/row['path'],{k:row[k]for k in('bytes','sha256')})
 doc=json.loads(read(HERE/'derivation.json'));controls=[]
 for d in doc['files']:
  old=read(HERE/d['basis_path']);new=read(HERE/d['path']);inverse(old,new,d)
  for label,x,y in [('old',old+b'\n',new),('new',old,new+b'\n')]:
   try:inverse(x,y,d)
   except AssertionError:controls.append(d['path']+'_'+label+'_rejected')
   else:raise AssertionError('changed whole source accepted')
 assert read(HERE/'cases.json')==read(HERE/'basis48/cases.json')and read(HERE/'native.py')==read(HERE/'basis48/native.py')and read(HERE/'reference.py')==read(HERE/'basis48/reference.py')
 cases=json.loads(read(HERE/'cases.json',dict(bytes=193826,sha256='a0c240d2f6842241b40980a50585c497fb865d54d9c57d2a0639d8f924390911')))
 refraw=read(a.reference,dict(bytes=7126759,sha256='c2884ab8380dc1fb0030d2fa972c0b93b6703dfd88768f2e910a936be317ac6b'));ref=json.loads(refraw)
 assert ref['cases']==cases['expected_case_count']==48 and ref['cycles']==cases['expected_cycle_count']==384 and ref['snapshots']==cases['expected_snapshot_count']==9312
 assert [r['spec']for r in ref['rows']]==cases['cases']and ref['case_source']==pin((HERE/'cases.json').read_bytes())
 A=module(a.admission_package/'image_admission.py','complete3815_physical_source_reader')
 accepted=A.admit(a.root.resolve(),a.build_basis.resolve(),a.basis14.resolve(),read,a.parent.resolve(),a.basis_source.resolve())
 helps=[]
 for name in ('run_native.py','compare_component.py'):
  argv=[sys.executable,'-I','-S','-B',str(HERE/name),'--help'];child=subprocess.run(argv,capture_output=True,timeout=30,env={'PATH':''});assert child.returncode==0 and not child.stderr
  helps.append(dict(argv=argv,exit_code=child.returncode,stdout=pin(child.stdout),stderr=pin(child.stderr)))
 W=module(HERE/'public_wire.py','full14_mixed48_wire');O=module(HERE/'basis48/public_wire.py','original48_wire')
 ordinary=[(13,1),(96,1,0),(96,1,1),(90,1,0),(90,1,1),(41,1),(53,),(91,1),(92,1,2),(97,0,96)]
 for c in ordinary:assert W.packet([c])==O.packet([c])
 for c,magic in [((96,1,2),b'HTINSP01'),((96,1,3),b'HTSTOR01'),((72,1),b'HTOPT066')]:assert W.packet([c])[:8]==magic
 # The original pure reader prevents any subsequent native/Torch process creation.
 C=module(HERE/'reader.py','mixed48_complete_source_pure_reader');census=[C.plan_census(x)for x in cases['cases']]
 assert len(C.FIELDS)==14 and len(C.BASIS_FIELDS)==12 and set(C.FIELDS)==set(cases['original_tensor_fields'])
 for path,want in inputs.items():assert pin(Path(path).read_bytes())==want
 assert C.AUDIT==dict(process_attempts=0,Torch_import_attempts=0)
 report=dict(status='PASS_COMPLETE_ORIGINAL48_FULL14_SOURCE_AND_IMAGE_ADMISSION',source=accepted['source'],native=accepted['native'],complete_image_admission=accepted,all_original48_sources_retained=True,whole_original_observer_unchanged=True,case_bytes_unchanged=True,reference_bytes_unchanged=True,cases=48,cycles=384,snapshots=9312,fields=130368,plan_census=census,negative_controls=controls,old_public_packet_controls=len(ordinary),helps=helps,inputs=inputs,all_inputs_rechecked=True,native_executed=False,Torch_executed=False,original14_qualified=False,original35_qualified=False)
 (a.output/'report.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps({k:report[k]for k in('status','cases','cycles','snapshots','fields','negative_controls','old_public_packet_controls','native_executed','Torch_executed')},sort_keys=True))
if __name__=='__main__':main()
