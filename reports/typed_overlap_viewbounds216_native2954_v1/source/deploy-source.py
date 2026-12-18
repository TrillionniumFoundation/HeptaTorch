#!/usr/bin/env python3
"""Stage exact Git-bound sources and check the complete216 plan; no native execution."""
import ast,base64,hashlib,json,os,stat,subprocess,sys,traceback
from pathlib import Path,PurePosixPath
ROOT=Path('/tmp/heptatorch-typed-overlap-viewbounds216-native2954-c10d-v1')
EXPECTED={"basis/overlap108.py":{"bytes":26355,"git_sha":"a4dcd3a8cef23b78e000cf2b8c567808eec25d10","sha256":"be6903b9add3b51620a49685ec17088ce237abdbc4427e441f85cfa248025424"},"basis/run_bound108.py":{"bytes":4855,"git_sha":"89a3cfbd709f44870b0cbd64792e40677cd92372","sha256":"6f53b52c09b48189c8aad486fd85468567687cac1da310598c6658cf64589730"},"fixture/references/viewbounds216.json.gz":{"bytes":355859,"git_sha":"bf431b3c1b5a17b00651112590e3d4539ab62b00","sha256":"1c1c7ff6ccc2945c609fc17928bbefe7f72b8405b776603ac3732e70804a4af8"},"fixture/source/owner_client.py":{"bytes":9780,"git_sha":"be3c2f608bea3971be3e0bd72a1322f5f64f2106","sha256":"dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"},"fixture/source/owner_memory.py":{"bytes":6156,"git_sha":"6415e3e76c81a65e166edeacbcdbdfbeb94e8c1e","sha256":"59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547"},"fixture/source/protocol.py":{"bytes":4215,"git_sha":"89bae4e52991554e40824eb4abdafe2f6f9a29b7","sha256":"7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9"},"fixture/special4_original.py":{"bytes":25949,"git_sha":"5a334726b955395f804ed1d52de17031287a2a9a","sha256":"b4fade1b61e3ac8b90686880fcaf28d05978ee1a4259a1fc3b02e34c9d999562"},"fixture/viewbounds216.py":{"bytes":28083,"git_sha":"bce030530b260a97f8b3d9ed0da36c765dee0e1f","sha256":"72f8fde4f5ecfe2d31eba6c7a435d7b4359cf59fc53c56e2cade2105cdbba1f3"},"observer-inverse.json":{"bytes":17792,"git_sha":"33f926ee4ec1511e2776e53273e5d9b180004780","sha256":"7360a8ebd8ada7ce78f6ee91e7c3c627b3026560262cd375ffc926821c68afc7"},"run_bound.py":{"bytes":4855,"git_sha":"e080a8a02c7e34306aefac8ad9bbe2b3ab374b10","sha256":"043d07abf4345b1117292023f09466a1171eb4ffa664054c3e89bb76a17cc06a"},"wrapper-inverse.json":{"bytes":1356,"git_sha":"876d12c727bc3908ce65e66cb960027871b6c704","sha256":"6a2458f3a9de932cf07cfdfed774205c00bb1706bf5b202033bd1bf7e00a9430"}}
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def git_sha(raw):return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
def save(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2)+'\n')
def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 assert not ROOT.exists();ROOT.mkdir(mode=0o700)
 source_path=Path(__file__).resolve();source_before=source_path.read_bytes()
 report=dict(status='FAIL_FROZEN216_SOURCE_DEPLOYMENT',native_executed=False,Torch_executed=False)
 try:
  free=os.statvfs(ROOT).f_bavail*os.statvfs(ROOT).f_frsize
  assert free>=20*(1<<30),'retain twenty GiB output filesystem floor'
  request_raw=sys.stdin.buffer.read((1<<20)+1);assert len(request_raw)<=1<<20
  request=json.loads(request_raw);assert set(request)=={'schema','files'} and request['schema']=='heptatorch.frozen216-source-transfer.v1'
  assert set(request['files'])==set(EXPECTED)
  records={}
  for name,wanted in EXPECTED.items():
   relative=PurePosixPath(name);assert not relative.is_absolute()and '..'not in relative.parts and str(relative)==name
   raw=base64.b64decode(request['files'][name],validate=True)
   assert len(raw)==wanted['bytes']and git_sha(raw)==wanted['git_sha']
   if 'sha256'in wanted:assert pin(raw)['sha256']==wanted['sha256']
   target=ROOT/'source'/name;target.parent.mkdir(parents=True,exist_ok=True)
   with target.open('xb')as stream:stream.write(raw)
   target.chmod(0o644);status=target.lstat()
   assert stat.S_ISREG(status.st_mode)and status.st_nlink==1 and target.read_bytes()==raw
   fields=('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns','st_nlink')
   records[name]=dict(**pin(raw),git_sha=git_sha(raw),physical={k:getattr(status,k)for k in fields})
   if name.endswith('.py'):ast.parse(raw,filename=name)
  save(ROOT/'source-manifest.json',records)
  (ROOT/'deployed-by.py').write_bytes(source_before)
  argv=[sys.executable,'-I','-S','-B',str(ROOT/'source/fixture/viewbounds216.py'),'--population','full216','--check-inputs','--output',str(ROOT/'source-check-full')]
  save(ROOT/'source-check-request.json',dict(argv=argv,timeout_seconds=180))
  child=subprocess.run(argv,capture_output=True,timeout=180)
  (ROOT/'source-check.stdout').write_bytes(child.stdout);(ROOT/'source-check.stderr').write_bytes(child.stderr)
  terminal=dict(argv=argv,exit_code=child.returncode,stdout_EOF=True,stderr_EOF=True,stdout=pin(child.stdout),stderr=pin(child.stderr))
  save(ROOT/'source-check-terminal.json',terminal)
  assert child.returncode==0 and not child.stderr
  checked=json.loads((ROOT/'source-check-full/report.json').read_bytes())
  assert checked['status']=='PASS_OVERLAP_VIEWBOUNDS216_FIXED_INPUTS_AND_OWNER_SOURCE_ONLY'and checked['planned_cases']==216 and checked['backward_calls']==648
  assert checked['native_executed']is False and checked['Torch_executed']is False
  assert {p.relative_to(ROOT/'source').as_posix()for p in (ROOT/'source').rglob('*')if p.is_file()}==set(EXPECTED)
  for name,before in records.items():
   path=ROOT/'source'/name;status=path.lstat();raw=path.read_bytes()
   assert stat.S_ISREG(status.st_mode)and status.st_nlink==1 and pin(raw)=={k:before[k]for k in('bytes','sha256')}
   assert git_sha(raw)==before['git_sha']and all(getattr(status,k)==v for k,v in before['physical'].items())
  assert source_path.read_bytes()==source_before
  report.update(status='PASS_COMPLETE_FROZEN216_SOURCES_AND_ORIGINAL_OWNER_PREDICATES_ONLY',files=len(EXPECTED),planned_cases=216,planned_backward_calls=648,manifest=records,source_check=terminal,deployer=pin(source_before),request=pin(request_raw),free_before=free,all_complete_source_inputs_unchanged=True)
 except BaseException:report['error']=traceback.format_exc()
 save(ROOT/'deployment-report.json',report)
 print(json.dumps({k:report.get(k)for k in('status','files','planned_cases','error')}),flush=True)
 return 0 if report['status'].startswith('PASS_')else 1
if __name__=='__main__':raise SystemExit(main())
