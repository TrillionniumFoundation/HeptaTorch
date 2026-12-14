from pathlib import Path
import hashlib,io,json,stat,sys,tarfile
root=Path('/home/qian-qi/heptatorch-1b03-typed-vjp-src')
meta=json.loads(sys.stdin.read());out=root/'evidence1994-actual-v1';out.mkdir(exist_ok=False)
for name,raw in meta.items():
 p=out/'authority'/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(raw)
for scope in ('build-a','build-b','cold-pair','reference24','math','native213','inherited212'):
 status=json.loads(meta[scope+'/status.raw.json']);stream=json.loads(meta[scope+'/streams.raw.json'])
 assert status['state']=='succeeded' and status['exit_code']==0 and status['output_complete'] and status['output_durable'] and not any(status['log_truncated'].values())
 for ch in ('stdout','stderr'):
  x=stream[ch];assert x['offset']==0 and x['eof'] and x['next_offset']==x['size']==status['log_bytes'][ch]['seen']==status['log_bytes'][ch]['stored']
  assert bytes.fromhex(x['bytes_hex'])==x['text'].encode()
retirement=json.loads(meta['first-cold-pair-launch-unobserved/retired.raw.json'])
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
 manifest=dict(schema='heptatorch.common1994.complete-actual-archive.v1',files=before,source_sha256='dc0c943867bd784a528a4b2079d6397ab92597104eae01f212650260af6fce5b',native_sha256='34a7855682c38623b6977f89a17f84bd8e9e1754b75225bc9f9b18de879ff07d',all_full_1988_and_1972_ancestor_artifacts_stored_separately=True,shared_successor_core_commit='aa6349c93d8eb74946badcd1dec4b6e5ebc52790',source_and_profile_commit='baa351a9d0f7f6157f81721ee7e6914c98aba4e5')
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
shared=Path('/home/qian-qi/heptatorch-1b03-vjp214-src/tests/original24_successor_scope_v1')
archive('numerical-and-inherited',{'reference24':root/'original24-reference','native213':root/'native213-original24-v1','inherited212':root/'native213-inherited212-v1','authority':out/'authority','source-package':root/'tools/current_runtime/typed_view_vjp_geometry_common_v1','profile-and-reader':root/'tests/typed_view_vjp_geometry_common_v1','shared-scope-core':shared})
archive('cold-build-pair',{'common1994-a':root/'common1994-a','common1994-b':root/'common1994-b','cold-pair1994.json':root/'cold-pair1994-observed-v2.json','authority':out/'authority','source-package':root/'tools/current_runtime/typed_view_vjp_geometry_common_v1','profile-and-reader':root/'tests/typed_view_vjp_geometry_common_v1'})
