"""Use the actual original paired phase receipts, preserving the failed first wrapper."""
from pathlib import Path
import ast,hashlib,json,os
HERE=Path(__file__).resolve().parent
OLD=HERE/'functional-single-cold-v1/package'
OUT=HERE/'functional-single-cold-v2/package'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(420);assert p.read_bytes()==b and p.lstat().st_nlink==1
def main():
 os.umask(0o022);assert not OUT.exists();OUT.mkdir(parents=True)
 index=json.loads((OLD/'source-lock.json').read_bytes())
 for r in index['files']:
  b=(OLD/r['path']).read_bytes();assert pin(b)=={k:r[k]for k in('bytes','sha256')}
  if r['path']not in('witness.py','binding.json'):put(OUT/r['path'],b)
 before=(OLD/'witness.py').read_bytes()
 a="  control=root/name;raw=read(control/'runner.json');r=json.loads(raw);need(read(control/'terminal.json')==raw,'complete original phase receipt join')"
 b="""  control=root/name;raw=read(control/'runner.json');r=json.loads(raw)
  if name in binding['nested_receipts']:
   row=binding['nested_receipts'][name];phases=json.loads(read(root/row['path'],row));selected=[p['receipt']for p in phases if p['name']==row['phase_name']];need(selected==[r],'complete original paired phase-list receipt join')
  else:need(read(control/'terminal.json')==raw,'complete original public phase terminal join')"""
 assert before.decode().count(a)==1;after=before.decode().replace(a,b,1).encode();ast.parse(after);assert after.decode().count(b)==1 and after.decode().replace(b,a,1).encode()==before
 put(OUT/'witness.py',after);put(OUT/'controller-basis/basis-witness-v1.py',before);put(OUT/'witness-v2-inverse.json',enc(dict(before=pin(before),after=pin(after),edits=[dict(before=a,after=b,count=1)],whole_original_recovered=True,reason='Original paired builder records terminal receipts in phases-through files and runner.json, without terminal.json.')))
 binding=json.loads((OLD/'binding.json').read_bytes());R=Path(binding['actual_root']);nested={}
 for name,filename,phase in[('paired-native/complete-source-control','paired-native/phases-through-complete-source.json','complete-source'),('paired-native/native-first-control','paired-native/phases-through-native-first.json','native-first')]:
  raw=(R/filename).read_bytes();phases=json.loads(raw);r=json.loads((R/name/'runner.json').read_bytes());assert[p['receipt']for p in phases if p['name']==phase]==[r];nested[name]=dict(path=filename,phase_name=phase,**pin(raw))
 binding['nested_receipts']=nested;put(OUT/'binding.json',enc(binding))
 files=[dict(path=p.relative_to(OUT).as_posix(),mode=420,**pin(p.read_bytes()))for p in sorted(OUT.rglob('*'))if p.is_file()]
 raw=enc(dict(schema='heptatorch.original84-36.single-cold-functional-source.v2',files=files));put(OUT/'source-lock.json',raw)
 report=dict(status='PREPARED_ACTUAL_ORIGINAL_PAIRED_PHASE_RECEIPTS',source_lock=pin(raw),files=len(files)+1,prior_failed_source_control=str(OLD.parent/'source-control'),original141_consumer_files_unchanged=True,paired_qualification_granted=False,public_entry_qualification_granted=False)
 put(OUT.parent/'preparation.json',enc(report));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
