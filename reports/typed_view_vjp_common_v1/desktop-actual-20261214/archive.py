from pathlib import Path
import hashlib,io,json,stat,sys,tarfile
root=Path('/home/qian-qi/heptatorch-1b03-typed-vjp-src')
meta=json.loads(sys.stdin.read());out=root/'evidence1988-actual-v1';out.mkdir(exist_ok=False)
for name,raw in meta.items():
 p=out/'authority'/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(raw)
for scope in ('build-a','build-b','cold-pair','reference24','native24','inherited-adview4'):
 status=json.loads(meta[scope+'/status.raw.json']);stream=json.loads(meta[scope+'/streams.raw.json'])
 assert status['state']=='succeeded' and status['exit_code']==0 and status['output_complete'] and status['output_durable'] and not any(status['log_truncated'].values())
 for ch in ('stdout','stderr'):
  x=stream[ch];assert x['offset']==0 and x['eof'] and x['next_offset']==x['size']==status['log_bytes'][ch]['seen']==status['log_bytes'][ch]['stored']
  assert bytes.fromhex(x['bytes_hex'])==x['text'].encode()
retirement=json.loads(meta['first-native-launch-unobserved/retired.raw.json'])
assert retirement['future_original_launch_fenced'] and retirement['state']=='retired_unobserved' and retirement['historical_execution_outcome']=='unknown'
def fields(s):return(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
def census(sources):
 rows={}
 for name,base in sources.items():
  paths=[base] if base.is_file() else sorted(base.rglob('*'))
  for p in paths:
   info=p.lstat()
   if stat.S_ISDIR(info.st_mode):continue
   assert stat.S_ISREG(info.st_mode),str(p)
   raw=p.read_bytes();assert fields(info)==fields(p.lstat()) and len(raw)==info.st_size
   key=name if p==base else str(Path(name)/p.relative_to(base))
   rows[key]=dict(path=str(p),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),physical_metadata=list(fields(info)))
 return rows
def archive(name,sources):
 before=census(sources)
 manifest=dict(schema='heptatorch.common1988.complete-actual-archive.v1',files=before,source_sha256='c6c9880b122da65632044173336de67908994b665be27f54fa2862b37c6f2da9',native_sha256='ae1a016f6e356ad330fc0fb95876585026561da8d16fcc98d80c5e347ca4198a',all_full_1972_ancestor_artifacts_stored_separately=True)
 raw=(json.dumps(manifest,sort_keys=True,indent=2)+'\n').encode();(out/(name+'-manifest.json')).write_bytes(raw)
 path=out/(name+'.tar.xz')
 with tarfile.open(path,'x:xz',preset=9) as t:
  for key,row in before.items():t.add(row['path'],arcname=key,recursive=False)
  member=tarfile.TarInfo('archive-manifest.json');member.size=len(raw);member.mode=0o644;t.addfile(member,io.BytesIO(raw))
 assert census(sources)==before
 with tarfile.open(path,'r:xz') as t:
  names=t.getnames();assert len(names)==len(set(names))==len(before)+1 and set(names)==set(before)|{'archive-manifest.json'}
  for key,row in before.items():
   member=t.getmember(key);assert member.isfile()
   b=t.extractfile(member).read();assert len(b)==row['bytes'] and hashlib.sha256(b).hexdigest()==row['sha256']
  assert t.extractfile('archive-manifest.json').read()==raw
 data=path.read_bytes();receipt=dict(status='PASS_COMPLETE_ACTUAL_ARCHIVE_MEMBER_ROUNDTRIP',path=str(path),bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest(),files=len(before),uncompressed_bytes=sum(x['bytes'] for x in before.values()),manifest_sha256=hashlib.sha256(raw).hexdigest())
 (out/(name+'-receipt.json')).write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
 print(json.dumps(receipt,sort_keys=True),flush=True)
common=Path('/home/qian-qi/heptatorch-1b03-run')
archive('numerical-and-adview',{'reference24':root/'original24-reference','native24':root/'native24-observed-v2','inherited-adview4':root/'inherited-adview4','reference48':common/'adview-original48-reference','authority':out/'authority','source-package':root/'tools/current_runtime/typed_view_vjp_common_v1','inherited-adview4-producer.py':root/'tests/common1988_adview_regression_v1/run.py','original-reference48-reader.py':common/'repo/tests/rankn_adview_common_v1/reference_binding.py'})
archive('cold-build-pair',{'common1988-a':root/'common1988-a','common1988-b':root/'common1988-b','cold-pair1988.json':root/'cold-pair1988.json','authority':out/'authority','source-package':root/'tools/current_runtime/typed_view_vjp_common_v1'})
