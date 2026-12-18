#!/usr/bin/env python3
"""Restore one exact finite-gate capsule, then execute its bound observer."""
import argparse,hashlib,json,os,stat,subprocess,sys,time,traceback,zipfile
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for key in('archive','target','cold','binder'):p.add_argument('--'+key,type=Path,required=True)
 p.add_argument('--archive-sha256',required=True);a=p.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,'isolated execution')
 need(not a.target.exists(),'fresh exclusive root');a.target.mkdir();started=time.monotonic();result={'status':'FAIL_SOURCE_RESTORE','Torch_executed':False}
 try:
  need(os.statvfs(a.target).f_bavail*os.statvfs(a.target).f_frsize>=20*(1<<30),'twenty GiB filesystem floor')
  raw=a.archive.read_bytes();need(hashlib.sha256(raw).hexdigest()==a.archive_sha256,'whole capsule SHA')
  with zipfile.ZipFile(a.archive)as z:
   names=z.namelist();need(len(names)==len(set(names)),'unique members')
   manifest=json.loads(z.read('manifest.json'));need(set(names)==set(manifest['files'])|{'manifest.json'},'complete population')
   for name,expected in manifest['files'].items():
    path=Path(name);need(not path.is_absolute() and '..'not in path.parts,'relative path')
    need(stat.S_IFMT(z.getinfo(name).external_attr>>16)==stat.S_IFREG,'regular files')
    body=z.read(name);need(pin(body)=={k:expected[k]for k in('bytes','sha256')},'whole member')
    target=a.target/'source'/path;target.parent.mkdir(parents=True,exist_ok=True)
    with target.open('xb')as f:f.write(body)
    target.chmod(expected['mode']);need(pin(target.read_bytes())==pin(body),'whole restored member')
  save(a.target/'input-manifest.json',manifest);result.update(capsule=pin(raw),restored_files=len(manifest['files']),processes=[])
  expected_binder=a.cold.parent/'repository/tests/typed_view_public_state2939_v1/binding.py'
  need(a.binder.absolute()==expected_binder.absolute(),'exact new complete binder path')
  body=(a.target/'source/binding.py').read_bytes()
  need(pin(body)==dict(bytes=9886,sha256='5c6726acf0d4be472c86ac06f08357dad34b26dfd6a6984908cf4a9b0e688b90'),'whole fixed new binder')
  if a.binder.exists():
   need(a.binder.is_file()and not a.binder.is_symlink()and a.binder.read_bytes()==body,'whole existing fixed binder')
  else:
   a.binder.parent.mkdir(parents=True,exist_ok=False)
   with a.binder.open('xb')as f:f.write(body)
   a.binder.chmod(0o644)
  need(a.binder.read_bytes()==body,'whole installed binder bytes')
  fixture=a.target/'source/fixture/empty_views.py';runner=a.target/'source/run_bound.py'
  commands=[('source-check',[sys.executable,'-I','-S','-B',str(fixture),'--check-inputs','--population','debug24','--output',str(a.target/'source-check')]),('bound-native',[sys.executable,'-I','-S','-B',str(runner),'--fixture',str(fixture),'--population','debug24','--cold',str(a.cold),'--binder',str(a.binder),'--output',str(a.target/'bound-native')])]
  for label,argv in commands:
   result['status']='FAIL_'+label.upper().replace('-','_');begin=time.monotonic()
   with (a.target/(label+'.stdout')).open('xb')as out,(a.target/(label+'.stderr')).open('xb')as err:child=subprocess.run(argv,stdin=subprocess.DEVNULL,stdout=out,stderr=err,check=False)
   terminal=dict(label=label,argv=argv,exit_code=child.returncode,stdout_EOF=True,stderr_EOF=True,stdout=pin((a.target/(label+'.stdout')).read_bytes()),stderr=pin((a.target/(label+'.stderr')).read_bytes()),elapsed_seconds=time.monotonic()-begin)
   result['processes'].append(terminal);save(a.target/(label+'.terminal.json'),terminal)
   need(child.returncode==0 and terminal['stderr']['bytes']==0,'actual complete '+label+' process')
  for name,expected in manifest['files'].items():
   target=a.target/'source'/name;need(pin(target.read_bytes())=={k:expected[k]for k in('bytes','sha256')}and stat.S_IMODE(target.stat().st_mode)==expected['mode'],'whole original input unchanged')
  result['status']='PASS_DEPLOYED_BOUND_DEBUG24_NATIVE_ONLY'
 except BaseException as error:result.update(error=str(error),error_type=type(error).__name__,traceback=traceback.format_exc())
 result.update(elapsed_seconds=time.monotonic()-started,full348_qualified=False);save(a.target/'report.json',result);print(json.dumps({k:result.get(k)for k in('status','restored_files','error')}),flush=True)
 return 0 if result['status'].startswith('PASS_')else 1
if __name__=='__main__':raise SystemExit(main())
