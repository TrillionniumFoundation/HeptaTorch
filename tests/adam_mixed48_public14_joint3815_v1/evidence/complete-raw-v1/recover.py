#!/usr/bin/env python3
"""Restore every original48 record and replay all genuine-view public14 frames."""
from pathlib import Path,PurePosixPath
import argparse,hashlib,importlib.util,io,json,tarfile,zlib
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def module(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 index=json.loads((a.directory/'index.json').read_bytes());parts=json.loads((a.directory/'parts-index.json').read_bytes());packed=bytearray()
 for row in parts['parts']:
  q=PurePosixPath(row['path']);assert not q.is_absolute()and '..'not in q.parts
  b=(a.directory/row['path']).read_bytes();assert pin(b)=={k:row[k]for k in('bytes','sha256')};packed.extend(b)
 assert pin(packed)==parts['archive']==index['gzip']
 d=zlib.decompressobj(31);raw=d.decompress(packed)+d.flush();assert d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==index['tar']
 F=a.output/'files';F.mkdir()
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:')as t:
  ms=t.getmembers();names=[m.name for m in ms];assert len(names)==len(set(names))==index['members']
  manifest=json.loads(t.extractfile('archive-manifest.json').read());rows={r['path']:r for r in manifest['files']};assert set(names)==set(rows)|{'archive-manifest.json'}and len(rows)==index['files']
  for m in ms:
   q=PurePosixPath(m.name);assert m.isfile()and not q.is_absolute()and '..'not in q.parts and str(q)==m.name
   b=t.extractfile(m).read()
   if m.name in rows:assert pin(b)=={k:rows[m.name][k]for k in('bytes','sha256')}and m.mode==rows[m.name]['mode']
   out=F/m.name;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(b);out.chmod(m.mode)
 package=F/'package';lock=json.loads((package/'source-lock.json').read_bytes())
 assert {p.relative_to(package).as_posix()for p in package.rglob('*')if p.is_file()}=={r['path']for r in lock['files']}|{'source-lock.json'}
 for row in lock['files']:assert pin((package/row['path']).read_bytes())=={k:row[k]for k in('bytes','sha256')}
 N=json.loads((F/'native-v1/report.json').read_bytes());P=json.loads((F/'pure-v1/report.json').read_bytes());T=json.loads((F/'fixed-reference/report.json').read_bytes());plan=json.loads((package/'cases.json').read_bytes())
 assert pin((F/'native-v1/report.json').read_bytes())==index['native_report']and pin((F/'pure-v1/report.json').read_bytes())==index['pure_report']
 assert pin((F/'fixed-reference/report.json').read_bytes())==dict(bytes=7126759,sha256='c2884ab8380dc1fb0030d2fa972c0b93b6703dfd88768f2e910a936be317ac6b')
 assert N['status']=='PASS_COMPLETE_PUBLIC48_NATIVE_OBSERVATIONS'and P['status']=='PASS_EXACT_FIXED_PUBLIC14_FIELDS'and P['difference_count']==0
 assert N['cases']==P['cases']==T['cases']==48 and N['cycles']==P['cycles']==T['cycles']==384 and N['snapshots']==P['snapshots']==T['snapshots']==9312
 C=module(package/'reader.py','independent_mixed48_public14_reader');snapshots=fields=0;replays=[]
 def compare(x,y,path):
  nonlocal snapshots,fields
  if isinstance(x,dict)and 'logical_hex'in x:
   assert set(x)==set(C.FIELDS)and set(y)==set(C.FULL)
   for k in C.FIELDS:assert type(x[k])is type(y[k])and x[k]==y[k],(path,k)
   snapshots+=1;fields+=14
  elif isinstance(x,dict):
   assert isinstance(y,dict)and set(x)==set(y)
   for k in x:compare(x[k],y[k],path+'/'+k)
  elif isinstance(x,list):
   assert isinstance(y,list)and len(x)==len(y)
   for i,(xx,yy)in enumerate(zip(x,y,strict=True)):compare(xx,yy,path+'/'+str(i))
  else:assert type(x)is type(y)and x==y,path
 keys=('name','spec','initial','cycles','held_gradients','held_states_after_optimizer_release','snapshots','default_dtype_trace')
 for i,(case,nrow,trow)in enumerate(zip(plan['cases'],N['rows'],T['rows'],strict=True)):
  folder=F/'native-v1'/f'{i:02d}';terminal=json.loads((folder/'transport.json').read_bytes());ledger=json.loads((folder/'frames.json').read_bytes());assert terminal==nrow['transport']
  assert terminal['exit_code']==0 and terminal['stdin_closed_normally']and terminal['stdout_EOF']and terminal['stderr_EOF']
  request=(folder/'requests.frames.bin').read_bytes();response=(folder/'responses.frames.bin').read_bytes()
  assert pin(request)==terminal['requests']and pin(response)==terminal['responses']and (folder/'stderr.bin').read_bytes()==(folder/'stdout-after-eof.bin').read_bytes()==b''
  frames=C.decode_saved_frames(request,response,ledger,terminal['pid']);result=C.SavedAdamDefaultReader(frames,nrow,case).run();assert result['frames']==terminal['frames']==nrow['frames'];replays.append(dict(index=i,**result))
  compare({k:nrow[k]for k in keys},{k:trow[k]for k in keys},case['name'])
 assert snapshots==9312 and fields==130368 and sum(r['frames']for r in replays)==58560 and C.AUDIT==dict(process_attempts=0,Torch_import_attempts=0)
 report=dict(status='PASS_INDEPENDENT_COMPLETE_MIXED48_PUBLIC14_REPLAY',members=len(ms),files=len(rows),gzip=index['gzip'],tar=index['tar'],cases=48,cycles=384,snapshots=snapshots,fields=fields,frames=58560,difference_count=0,words=P['words'],audit=C.AUDIT,all_record_SHA_and_modes_verified=True,raw_ELF_and_objects_included=False,autograd_qualified=False,original_owner_tables_qualified=False,original35_qualified=False)
 (a.output/'report.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
