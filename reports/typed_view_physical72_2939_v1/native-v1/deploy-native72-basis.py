#!/usr/bin/env python3
"""Restore only frozen source bytes and run the complete source-only Half gate."""
import hashlib,json,stat,subprocess,sys,traceback,zipfile
from pathlib import Path,PurePosixPath
ROOT=Path('/tmp/heptatorch-f16-empty348-native-c10d-v1')
CAPSULE=Path('/tmp/heptatorch-f16-empty348-native-capsule-c10d-v1.zip')
MANIFEST={"basis/empty_views.py":{"bytes":23448,"mode":420,"sha256":"d87c1d021de5b395a81d6256379aedd0b6a0467bc292cf878830552d44b57c81"},"basis/run_bound.py":{"bytes":4783,"mode":420,"sha256":"f50ba2fa31fe0bec36ebe42edcf51b6051e9b84cd2130460e09efb54f713dc17"},"fixture/empty_views.py":{"bytes":23723,"mode":420,"sha256":"fdf6466c3443f174ac0f69e39f1a1b728dd4bb20f11cfd1bedc97d8647968c36"},"fixture/references/reference348.json.gz":{"bytes":77635,"mode":420,"sha256":"42ca46a890c8c72d6144117db5115b31dae5d80e81eb0999ec4d3942b5dc7ee8"},"fixture/source/owner_client.py":{"bytes":9780,"mode":420,"sha256":"dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"},"fixture/source/owner_memory.py":{"bytes":6156,"mode":420,"sha256":"59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547"},"fixture/source/protocol.py":{"bytes":4215,"mode":420,"sha256":"7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9"},"fixture/special4_original.py":{"bytes":25949,"mode":420,"sha256":"b4fade1b61e3ac8b90686880fcaf28d05978ee1a4259a1fc3b02e34c9d999562"},"run_bound.py":{"bytes":4781,"mode":420,"sha256":"947478613bc0da6052ba7169f6f09dfe669ee2dea3a54ea7e62b07dc5535a5e4"},"source-inverse.json":{"bytes":7509,"mode":420,"sha256":"482838316f2d717ced6e5eb4103e6f2a82f190409fc1254334a8905dbdf6c71b"}}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def save(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2)+'\n')
def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 assert not ROOT.exists()
 ROOT.mkdir();report=dict(status='FAIL_SOURCE_DEPLOYMENT',native_executed=False,Torch_executed=False)
 try:
  source=Path(__file__).read_bytes();(ROOT/'deployed-by.py').write_bytes(source)
  raw=CAPSULE.read_bytes()
  assert len(raw)==92570 and sha(raw)=='f1c3fa498c19b4daff2c2715d13c376268e130ab07422a19efa1f381ec6f440e'
  with zipfile.ZipFile(CAPSULE)as z:
   assert len(z.infolist())==len(MANIFEST) and set(z.namelist())==set(MANIFEST)
   for name,row in MANIFEST.items():
    assert not PurePosixPath(name).is_absolute() and '..'not in PurePosixPath(name).parts
    info=z.getinfo(name);assert stat.S_ISREG(info.external_attr>>16)
    payload=z.read(name);assert len(payload)==row['bytes'] and sha(payload)==row['sha256']
    target=ROOT/'source'/name;target.parent.mkdir(parents=True,exist_ok=True)
    with target.open('xb')as stream:stream.write(payload)
    target.chmod(row['mode'])
  argv=[sys.executable,'-I','-S','-B',str(ROOT/'source/fixture/empty_views.py'),'--output',str(ROOT/'source-check-full'),'--population','full348','--check-inputs']
  save(ROOT/'source-check-request.json',dict(argv=argv,timeout_seconds=180))
  child=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=180)
  (ROOT/'source-check.stdout').write_bytes(child.stdout);(ROOT/'source-check.stderr').write_bytes(child.stderr)
  terminal=dict(argv=argv,exit_code=child.returncode,stdout_EOF=True,stderr_EOF=True,stdout_bytes=len(child.stdout),stdout_sha256=sha(child.stdout),stderr_bytes=len(child.stderr),stderr_sha256=sha(child.stderr))
  save(ROOT/'source-check-terminal.json',terminal)
  assert child.returncode==0 and not child.stderr
  check=json.loads((ROOT/'source-check-full/report.json').read_bytes())
  assert check['status']=='PASS_EMPTY_VIEW_FIXED_INPUTS_AND_OWNER_SOURCE_ONLY' and check['planned_cases']==348 and check['backward_calls']==696
  for name,row in MANIFEST.items():
   path=ROOT/'source'/name;payload=path.read_bytes()
   assert not path.is_symlink() and path.stat().st_nlink==1 and stat.S_IMODE(path.stat().st_mode)==row['mode']
   assert len(payload)==row['bytes'] and sha(payload)==row['sha256']
  assert CAPSULE.read_bytes()==raw and Path(__file__).read_bytes()==source
  report.update(status='PASS_COMPLETE_HALF348_SOURCE_DEPLOYMENT_AND_ORIGINAL_OWNER_PREDICATES_ONLY',files=len(MANIFEST),manifest=MANIFEST,capsule=dict(bytes=len(raw),sha256=sha(raw)),source_check=terminal,planned_cases=348,planned_backward_calls=696,all_fixed_sources_unchanged=True)
 except BaseException:report['error']=traceback.format_exc()
 save(ROOT/'deployment-report.json',report)
 print(json.dumps({k:report.get(k)for k in ('status','files','planned_cases','error')}),flush=True)
 return 0 if report['status'].startswith('PASS_')else 1
if __name__=='__main__':raise SystemExit(main())
