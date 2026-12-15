from pathlib import Path,PurePosixPath
import json,hashlib,base64,tarfile,io,os,stat,shutil
r=Path('/tmp/heptatorch_scope_empty6_native_v1');m=json.loads((r/'inputs/cold-archive-manifest.json').read_bytes())
b=base64.b64decode((r/'inputs/cold-complete.tar.xz.b64').read_bytes().strip(),validate=True)
assert len(b)==4257340 and hashlib.sha256(b).hexdigest()=='5297675f244004b016a0c045d0bf74f7b51f0cace447524851a709b3637a39b7'
assert shutil.disk_usage(r).free>=512<<20
out=r/'restored-cold';out.mkdir(mode=0o700);seen={}
with tarfile.open(fileobj=io.BytesIO(b),mode='r:xz')as t:
 for e in t:
  p=PurePosixPath(e.name);assert e.isreg() and str(p)==e.name and not p.is_absolute() and '..'not in p.parts and e.name not in seen
  raw=t.extractfile(e).read();wanted=m['members'][e.name]
  pin={'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'git_blob_sha1':hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()}
  assert pin=={k:wanted[k]for k in pin} and e.mode==wanted['mode'] and len(raw)==e.size
  q=out/e.name;q.parent.mkdir(parents=True,exist_ok=True)
  with q.open('xb')as f:f.write(raw)
  q.chmod(e.mode);assert q.read_bytes()==raw and stat.S_IMODE(q.stat().st_mode)==e.mode
  seen[e.name]=pin
assert set(seen)==set(m['members']) and len(seen)==181 and sum(x['bytes']for x in seen.values())==63975794
elf=out/'own-cold/native/heptatorch';assert stat.S_IMODE(elf.stat().st_mode)==0o500 and hashlib.sha256(elf.read_bytes()).hexdigest()=='93f4d05212de0845c09437a7fbc7babfe8405677c80189af24b4d8e28e220e56'
src=Path('/workspace/scratch/96be4b2d4f31/scope_audit_218_v300/chain2073-original26');dst=r/'original26';shutil.copytree(src,dst);manifest=json.loads((dst/'source-manifest.json').read_bytes())
for name,wanted in manifest['files'].items():
 raw=(dst/name).read_bytes();assert {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'git_blob_sha1':hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()}==wanted
assert len([x for x in dst.rglob('*')if x.is_file()])==26
ref=Path('/tmp/heptatorch_scope_empty6_resume_v1/complete-verification-v1/original-regular');repository=ref/'workspace';origin=ref/'runner-temp/typed-view-chain218-single-empty-probe-ci/chain-reference'
shutil.copytree(origin,r/'reference23')
plan=(origin/'producer/fixed-inputs.json').read_bytes();(r/'inputs/fixed6.json').write_bytes(plan)
supervisor=repository/'tests/current_runtime_process.py';body=supervisor.read_bytes();assert hashlib.sha256(body).hexdigest()=='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523';(r/'inputs/current_runtime_process.py').write_bytes(body)
report={'status':'RESTORED_COMPLETE_ORIGINAL_COLD_BYTES_WITH_NEW_PHYSICAL_IDENTITIES','files':len(seen),'bytes':sum(x['bytes']for x in seen.values()),'archive_sha256':hashlib.sha256(b).hexdigest(),'ELF':seen['own-cold/native/heptatorch'],'original_mode_preserved':True,'new_inodes_not_original':True,'no_native_execution':True,'no_cold_rebuild':True,'all_members':seen}
(r/'inputs/cold-restoration-report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items()if k!='all_members'},sort_keys=True))
