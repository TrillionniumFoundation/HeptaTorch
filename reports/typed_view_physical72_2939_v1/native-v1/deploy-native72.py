#!/usr/bin/env python3
"""Restore only frozen source bytes and run the complete source-only typed physical72 gate."""
import hashlib,json,stat,subprocess,sys,traceback,zipfile
from pathlib import Path,PurePosixPath
ROOT=Path('/tmp/heptatorch-typed-physical72-native-c10d-v1')
CAPSULE=Path('/tmp/heptatorch-typed-physical72-capsule-c10d-v1.zip')
MANIFEST={"basis/empty_views.py":{"bytes":23723,"mode":420,"sha256":"fdf6466c3443f174ac0f69e39f1a1b728dd4bb20f11cfd1bedc97d8647968c36"},"basis/run_bound.py":{"bytes":4781,"mode":420,"sha256":"947478613bc0da6052ba7169f6f09dfe669ee2dea3a54ea7e62b07dc5535a5e4"},"fixture/physical72.py":{"bytes":22049,"mode":420,"sha256":"71a0d0c99dc45853f5c70e5b2bac4cf9ec3590c3d9dad287258a3543543eaaa9"},"fixture/references/bf16-physical36.json.gz":{"bytes":35497,"mode":420,"sha256":"fc402e6efb928f151fba8128fa7f06093cff04f416e31eb8def0aa727d492612"},"fixture/references/f16-physical36.json.gz":{"bytes":35769,"mode":420,"sha256":"14416a8630e32c7697211b61ea64883f65945176b3d4365486b3e70490c7fc71"},"fixture/source/owner_client.py":{"bytes":9780,"mode":420,"sha256":"dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"},"fixture/source/owner_memory.py":{"bytes":6156,"mode":420,"sha256":"59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547"},"fixture/source/protocol.py":{"bytes":4215,"mode":420,"sha256":"7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9"},"fixture/special4_original.py":{"bytes":25949,"mode":420,"sha256":"b4fade1b61e3ac8b90686880fcaf28d05978ee1a4259a1fc3b02e34c9d999562"},"run_bound.py":{"bytes":4697,"mode":420,"sha256":"082013b7d6e1493ae5ea03bbd139dcefc309480865106ba1279134e9f37296cb"},"source-inverse.json":{"bytes":20657,"mode":420,"sha256":"154da4b82eb29bb79bc9a500f6dc59458bd21a00e1ca356ab56979184854aa57"}}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def save(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2)+'\n')
def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 assert not ROOT.exists()
 ROOT.mkdir();report=dict(status='FAIL_SOURCE_DEPLOYMENT',native_executed=False,Torch_executed=False)
 try:
  source=Path(__file__).read_bytes();(ROOT/'deployed-by.py').write_bytes(source)
  raw=CAPSULE.read_bytes()
  assert len(raw)==100513 and sha(raw)=='389a2343cb6a2a962bd7e295a037023679b4e319d177e50728d5806214008cad'
  with zipfile.ZipFile(CAPSULE)as z:
   assert len(z.infolist())==len(MANIFEST) and set(z.namelist())==set(MANIFEST)
   for name,row in MANIFEST.items():
    assert not PurePosixPath(name).is_absolute() and '..'not in PurePosixPath(name).parts
    info=z.getinfo(name);assert stat.S_ISREG(info.external_attr>>16)
    payload=z.read(name);assert len(payload)==row['bytes'] and sha(payload)==row['sha256']
    target=ROOT/'source'/name;target.parent.mkdir(parents=True,exist_ok=True)
    with target.open('xb')as stream:stream.write(payload)
    target.chmod(row['mode'])
  argv=[sys.executable,'-I','-S','-B',str(ROOT/'source/fixture/physical72.py'),'--output',str(ROOT/'source-check-full'),'--population','full72','--check-inputs']
  save(ROOT/'source-check-request.json',dict(argv=argv,timeout_seconds=180))
  child=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=180)
  (ROOT/'source-check.stdout').write_bytes(child.stdout);(ROOT/'source-check.stderr').write_bytes(child.stderr)
  terminal=dict(argv=argv,exit_code=child.returncode,stdout_EOF=True,stderr_EOF=True,stdout_bytes=len(child.stdout),stdout_sha256=sha(child.stdout),stderr_bytes=len(child.stderr),stderr_sha256=sha(child.stderr))
  save(ROOT/'source-check-terminal.json',terminal)
  assert child.returncode==0 and not child.stderr
  check=json.loads((ROOT/'source-check-full/report.json').read_bytes())
  assert check['status']=='PASS_PHYSICAL_DIV72_FIXED_INPUTS_AND_OWNER_SOURCE_ONLY' and check['planned_cases']==72 and check['backward_calls']==72
  for name,row in MANIFEST.items():
   path=ROOT/'source'/name;payload=path.read_bytes()
   assert not path.is_symlink() and path.stat().st_nlink==1 and stat.S_IMODE(path.stat().st_mode)==row['mode']
   assert len(payload)==row['bytes'] and sha(payload)==row['sha256']
  assert CAPSULE.read_bytes()==raw and Path(__file__).read_bytes()==source
  report.update(status='PASS_COMPLETE_TYPED_PHYSICAL72_SOURCE_DEPLOYMENT_AND_ORIGINAL_OWNER_PREDICATES_ONLY',files=len(MANIFEST),manifest=MANIFEST,capsule=dict(bytes=len(raw),sha256=sha(raw)),source_check=terminal,planned_cases=72,planned_backward_calls=72,all_fixed_sources_unchanged=True)
 except BaseException:report['error']=traceback.format_exc()
 save(ROOT/'deployment-report.json',report)
 print(json.dumps({k:report.get(k)for k in ('status','files','planned_cases','error')}),flush=True)
 return 0 if report['status'].startswith('PASS_')else 1
if __name__=='__main__':raise SystemExit(main())
