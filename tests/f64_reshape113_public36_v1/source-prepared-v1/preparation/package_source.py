#!/usr/bin/env python3
"""Freeze existing public reshape sources and real source-only checks."""
from pathlib import Path
import argparse,base64,hashlib,json,os,stat
HERE=Path(__file__).resolve().parent
PREFIX='tests/f64_reshape113_public36_v1/source-prepared-v1'
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def oid(raw):return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 os.umask(0o022);p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 files={}
 def collect(folder,target):
  for q in sorted(folder.rglob('*')):
   need(not q.is_symlink(),'ordinary input tree')
   if q.is_file():files[target+'/'+q.relative_to(folder).as_posix()]=q.read_bytes()
 collect(HERE/'reference-v2','reference');collect(HERE/'native-v2','native');collect(HERE/'native-source-check-v2','actual-native-source-check')
 for name in('make_cases.py','reference_driver.py','prepare_reference.py','reference_check_source.py','native_driver.py','prepare_native.py','native_check_source.py','package_source.py','reference-source-check-v2.json','native-source-check-v1.json'):files['preparation/'+name]=(HERE/name).read_bytes()
 for name in('run.py','basis-native-driver-template.py','source-lock.json'):files['previous-native-draft-v1/'+name]=(HERE/'native-v1'/name).read_bytes()
 rows=[]
 for name in('run.py','basis-native-driver-template.py'):
  before=files['previous-native-draft-v1/'+name];after=files['native/'+name];text=before.decode();changes=[]
  for old,new in[("   before=s.tensor(base)if dtype==4 else None\n","   before=s.tensor(base)if dtype==4 else None\n   if before is not None:record['before_refusal']=before\n"),("def identity(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]","def identity(s):return[s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]")]:
   need(text.count(old)==1,'whole draft forward edit');text=text.replace(old,new,1);changes.append(dict(before=old,after=new))
  need(text.encode()==after,'entire new draft equals the explicit two edits')
  for change in reversed(changes):need(text.count(change['after'])==1,'whole draft inverse occurrence');text=text.replace(change['after'],change['before'],1)
  need(text.encode()==before,'entire previous draft restored');rows.append(dict(path=name,before=pin(before),after=pin(after),changes=changes))
 files['preparation/native-draft-v1-v2-whole-inverse.json']=enc(dict(schema='heptatorch.reshape113.native-draft-whole-inverse.v1',files=rows,meaning='Retain the real stale-handle before snapshot and use the exact existing J physical identity field order. No native execution or expectation is changed.'))
 reference=json.loads(files['preparation/reference-source-check-v2.json']);native=json.loads(files['actual-native-source-check/report.json']);need(reference['status']=='PASS_F64_RESHAPE113_REFERENCE_SOURCE_ONLY'and native['status']=='PASS_COMPLETE_PUBLIC36_SOURCE_ONLY','both real complete source gates')
 files['README.md']=b'# Ordinary public F64 reshape: frozen24+12 source package\n\nThe32-file fixed-reference source preserves the entire original19-file collector, all11 predicates, generation3 runtime, before/after custody, strict-oracle.lock and1200-second worker/3600-second outer budget. It defines24 new untracked F64 reshape cases and160 complete14 snapshots. Original84 references are never recollected.\n\nThe17-file native observer uses the same24 mathematical cases plus12 exact ordinary public refusal cases. All initialized Storage bytes, logical words, signed zeros, NaN payloads, public versions, view/leaf metadata, source release, mutations, response frames, PIDs and EOF are retained. Original transport functions and raw replay are whole-file reversible. The new source gates and their negative controls actually ran successfully.\n\nNo new Torch collection or native run is claimed here. Execution requires the separately frozen full3838 J admission before and after the matrix. Tracked F64 reshape, original35 and the paused private Owner qualification remain open.\n'
 result=[]
 for rel,raw in sorted(files.items()):
  raw.decode('utf-8');path=PREFIX+'/'+rel;q=a.output/path;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(raw);q.chmod(0o644);need(q.read_bytes()==raw,'entire local publication readback');result.append(dict(path=path,**pin(raw),git_blob=oid(raw),base64=base64.b64encode(raw).decode()))
 manifest=dict(schema='heptatorch.immutable-publication.v1',description='Prepared ordinary public F64 reshape24+12 with complete original controllers, whole source inverses, actual source checks and refusal controls; no Torch or native execution.',reference_source_files=32,native_source_files=17,positive_cases=24,positive_snapshots=160,positive_fields=2240,negative_protocol_cases=12,negative_snapshots=19,original84_reference_resampled=False,Torch_executed=False,native_executed=False,numerical_qualification=False,complete_J_pending=True,files=[{k:v for k,v in row.items()if k!='base64'}for row in result]);raw=enc(manifest);path=PREFIX+'/publication-manifest.json';q=a.output/path;q.write_bytes(raw);q.chmod(0o644);result.append(dict(path=path,**pin(raw),git_blob=oid(raw),base64=base64.b64encode(raw).decode()));(a.output/'publication-rows.json').write_bytes(enc(result));summary=dict(files=len(result),manifest={k:v for k,v in result[-1].items()if k!='base64'});(a.output/'summary.json').write_bytes(enc(summary));print(json.dumps(summary,sort_keys=True))
if __name__=='__main__':main()
