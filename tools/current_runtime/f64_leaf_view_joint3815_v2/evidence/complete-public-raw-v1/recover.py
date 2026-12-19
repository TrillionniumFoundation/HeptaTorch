#!/usr/bin/env python3
"""Verify and replay all saved public14 and Storage164 frames without execution."""
from pathlib import Path,PurePosixPath
import argparse,hashlib,importlib.util,io,json,sys,tarfile,zlib
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def load(path,name):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 index=json.loads((a.directory/'index.json').read_bytes());parts=json.loads((a.directory/'parts-index.json').read_bytes());packed=bytearray()
 for r in parts['parts']:
  q=PurePosixPath(r['path']);assert not q.is_absolute() and '..' not in q.parts
  b=(a.directory/r['path']).read_bytes();assert pin(b)=={k:r[k] for k in ('bytes','sha256')};packed.extend(b)
 assert pin(packed)==parts['archive']==index['gzip']
 d=zlib.decompressobj(31);raw=d.decompress(packed)+d.flush();assert d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==index['tar']
 F=a.output/'files';F.mkdir()
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:') as t:
  ms=t.getmembers();ns=[m.name for m in ms];assert len(ns)==len(set(ns))==index['members']
  manifest=json.loads(t.extractfile('archive-manifest.json').read());rows={r['path']:r for r in manifest['files']};assert set(ns)==set(rows)|{'archive-manifest.json'} and len(rows)==index['files']
  for m in ms:
   q=PurePosixPath(m.name);assert m.isfile() and not q.is_absolute() and '..' not in q.parts and str(q)==m.name
   b=t.extractfile(m).read()
   if m.name in rows:assert pin(b)=={k:rows[m.name][k] for k in ('bytes','sha256')} and m.mode==rows[m.name]['mode']
   out=F/m.name;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(b);out.chmod(m.mode)
 N=json.loads((F/'public14-native-v1/report.json').read_bytes());P=json.loads((F/'public14-pure-v1/report.json').read_bytes());T=json.loads((F/'fixed-reference/report.json').read_bytes())
 assert N['status']=='PASS_COMPLETE_PUBLIC8_NATIVE_OBSERVATIONS' and P['status']=='PASS_EXACT_FIXED_PUBLIC14_FIELDS' and P['difference_count']==0
 assert N['cases']==P['cases']==T['cases']==8 and N['snapshots']==P['snapshots']==T['snapshots']==1552
 C=load(F/'basis-public14/reader.py','independent_fresh3815_public14_reader');plan=json.loads((F/'basis-public14/cases.json').read_bytes())
 fields=0;snapshots=0;replays=[]
 def compare(x,y,path):
  nonlocal fields,snapshots
  if isinstance(x,dict) and 'logical_hex' in x:
   assert set(x)==set(C.FIELDS) and set(y)==set(C.FULL)
   for k in C.FIELDS:assert type(x[k]) is type(y[k]) and x[k]==y[k],(path,k)
   snapshots+=1;fields+=14
  elif isinstance(x,dict):
   assert isinstance(y,dict) and set(x)==set(y)
   for k in x:compare(x[k],y[k],path+'/'+k)
  elif isinstance(x,list):
   assert isinstance(y,list) and len(x)==len(y)
   for i,(xx,yy) in enumerate(zip(x,y,strict=True)):compare(xx,yy,path+'/'+str(i))
  else:assert type(x) is type(y) and x==y,path
 keys=('name','spec','initial','cycles','held_gradients','held_states_after_optimizer_release','snapshots','default_dtype_trace')
 for i,(case,nrow,trow) in enumerate(zip(plan['cases'],N['rows'],T['rows'],strict=True)):
  folder=F/'public14-native-v1'/f'{i:02d}';terminal=json.loads((folder/'transport.json').read_bytes());ledger=json.loads((folder/'frames.json').read_bytes());assert terminal==nrow['transport']
  assert terminal['exit_code']==0 and terminal['stdin_closed_normally'] and terminal['stdout_EOF'] and terminal['stderr_EOF']
  request=(folder/'requests.frames.bin').read_bytes();response=(folder/'responses.frames.bin').read_bytes()
  assert pin(request)==terminal['requests'] and pin(response)==terminal['responses'] and (folder/'stderr.bin').read_bytes()==(folder/'stdout-after-eof.bin').read_bytes()==b''
  frames=C.decode_saved_frames(request,response,ledger,terminal['pid']);result=C.SavedAdamDefaultReader(frames,nrow,case).run();assert result['frames']==terminal['frames']==nrow['frames'];replays.append(dict(index=i,**result))
  compare({k:nrow[k] for k in keys},{k:trow[k] for k in keys},case['name'])
 assert snapshots==1552 and fields==21728 and sum(r['frames'] for r in replays)==9756 and C.AUDIT==dict(process_attempts=0,Torch_import_attempts=0)
 sys.path[:0]=[str(F/'basis-storage164'),str(F/'basis-storage164/basis')]
 import common
 SN=json.loads((F/'storage164-native-v1/report.json').read_bytes());SP=json.loads((F/'storage164-pure-v1/report.json').read_bytes());assert SN['status']==SP['status']=='PASS'
 common.NATIVE=SN['native']['sha256'];common.NATIVE_BYTES=SN['native']['bytes']
 from transport import Replay
 from population import population
 from observer import Observer
 inputs=common.Inputs();storage_rows=[]
 for i,case in enumerate(population()):
  folder=F/'storage164-native-v1'/('case-%03d'%i);session=Replay(folder,inputs);observer=Observer(session)
  observed=observer.layout(case['case']) if case['kind']=='layout' else observer.capacity(case)
  row=dict(index=i,status='PASS',plan=case,observed=observed,process=session.finish(),frames=session.frames,checks=observer.checks)
  assert row==json.loads((folder/'result.json').read_bytes())==SN['rows'][i]==SP['rows'][i];storage_rows.append(row)
 assert inputs.recheck() and len(storage_rows)==164 and sum(r['frames'] for r in storage_rows)==9094 and sum(r['checks'] for r in storage_rows)==25164
 assert C.AUDIT==dict(process_attempts=0,Torch_import_attempts=0)
 report=dict(status='PASS_INDEPENDENT_ALL_PUBLIC_RAW_AND_EXACT_REPLAY',members=len(ms),files=len(rows),gzip=index['gzip'],tar=index['tar'],public14=dict(cases=8,cycles=64,snapshots=snapshots,fields=fields,frames=9756,difference_count=0),storage164=dict(cases=164,frames=9094,checks=25164,failed=0),audit=C.AUDIT,raw_ELF_and_objects_included=False,original_owner_tables_qualified=False,original35_qualified=False)
 (a.output/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
