#!/usr/bin/env python3
"""Deploy only the exact published branch252 source capsule and run its original source gate."""
from pathlib import Path,PurePosixPath
import gzip,hashlib,io,json,os,stat,subprocess,sys,tarfile,time,traceback
ARCHIVE=Path('/tmp/heptatorch-branch252-native2962-fixed-sources-c10d-v1.tar.gz')
ROOT=Path('/tmp/heptatorch-branch252-native2962-c10d-v1')
EXPECTED={'bytes':1036044,'sha256':'ef89fd93b89e808668b0b01d08f642fd02983ff080be583de0e993cd8f4313e5'}
MANIFEST_SHA='894ea4617dd99b432cea7aaf9a3094d6d3c4a9f446a21184157b63dd2f42cbd4'
def need(value,message):
 if not value:raise AssertionError(message)
def save(path,value):
 with path.open('x') as f:json.dump(value,f,sort_keys=True,indent=2,allow_nan=False);f.write('\n')
def identity(path):
 a=path.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,'one regular immutable input')
 with path.open('rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
 b=path.lstat();fields=('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns','st_nlink')
 need(all(getattr(a,k)==getattr(b,k) for k in fields),'whole input physically stable')
 return {'bytes':a.st_size,'sha256':h,'mode':stat.S_IMODE(a.st_mode),'physical':{k:getattr(a,k)for k in fields}}
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'same isolated Python flags')
 fs=os.statvfs('/tmp');need(fs.f_bavail*fs.f_frsize>=20*(1<<30),'twenty GiB current source/output device floor')
 before=identity(ARCHIVE);need({k:before[k]for k in ('bytes','sha256')}==EXPECTED,'entire exact source archive')
 with gzip.open(ARCHIVE,'rb')as f:tarbytes=f.read()
 payload={};last=0
 with tarfile.open(fileobj=io.BytesIO(tarbytes),mode='r:')as archive:
  for item in archive:
   n=item.name;p=PurePosixPath(n)
   need(n and p.as_posix()==n and not p.is_absolute() and '..'not in p.parts and n not in payload,'one canonical source member')
   need(item.isfile() and item.mode==0o644,'exact regular source mode; no links')
   raw=archive.extractfile(item).read();need(len(raw)==item.size,'entire source member')
   payload[n]=raw;last=max(last,((item.offset_data+item.size+511)//512)*512)
 need(len(tarbytes)-last>=1024 and len(tarbytes)%512==0 and not any(tarbytes[last:]),'complete TAR zero ending and full gzip CRC/EOF')
 manifest_raw=payload.pop('source-manifest.json')
 need(len(manifest_raw)==3906 and hashlib.sha256(manifest_raw).hexdigest()==MANIFEST_SHA,'entire fixed source manifest')
 manifest=json.loads(manifest_raw)
 need(manifest['source_commit']=='2e0d6771d7008c13defe47726946fa1b55f9a864' and manifest['count']==len(payload)==15,'entire pinned published source population')
 need({x['rel']for x in manifest['files']}==set(payload),'no omitted or added source')
 for row in manifest['files']:
  b=payload[row['rel']]
  need(row['mode']=='100644' and len(b)==row['bytes'] and hashlib.sha256(b).hexdigest()==row['sha256'] and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==row['git_blob'],'every original Git source byte')
  if row['rel'].endswith('.py'):compile(b,row['rel'],'exec')
 need(identity(ARCHIVE)==before,'source archive unchanged after complete read')
 ROOT.mkdir(exist_ok=False);source=ROOT/'source';source.mkdir()
 (ROOT/'source-manifest.json').write_bytes(manifest_raw)
 for name,b in payload.items():
  p=source/name;p.parent.mkdir(parents=True,exist_ok=True)
  with p.open('xb')as f:f.write(b)
  p.chmod(0o644)
 before_sources={n:identity(source/n) for n in sorted(payload)}
 save(ROOT/'sources-before.json',before_sources)
 argv=[sys.executable,'-I','-S','-B',str(source/'fixture/branch252.py'),'--population','full252','--check-inputs','--output',str(ROOT/'source-check')]
 save(ROOT/'source-gate-request.json',{'argv':argv,'child_timeout_seconds':120,'native_or_Torch_executed':False})
 started=time.monotonic();child=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=120)
 (ROOT/'source-gate.stdout').write_bytes(child.stdout);(ROOT/'source-gate.stderr').write_bytes(child.stderr)
 save(ROOT/'source-gate-terminal.json',{'argv':argv,'exit_code':child.returncode,'elapsed_seconds':time.monotonic()-started,'stdout_bytes':len(child.stdout),'stderr_bytes':len(child.stderr),'stdout_EOF':True,'stderr_EOF':True})
 need(child.returncode==0 and not child.stderr,'original source gate clean terminal')
 gate=json.loads((ROOT/'source-check/report.json').read_bytes())
 need(gate['status']=='PASS_OVERLAP_BRANCH252_FIXED_INPUTS_AND_OWNER_SOURCE_ONLY' and gate['planned_cases']==252 and gate['backward_calls']==756 and gate['native_executed']is False and gate['Torch_executed']is False,'whole original 252 source and Owner gate')
 after_sources={n:identity(source/n)for n in sorted(payload)}
 save(ROOT/'sources-after.json',after_sources);need(before_sources==after_sources and identity(ARCHIVE)==before,'all source and reference bytes/modes/identities unchanged')
 result={'status':'PASS_FROZEN_252_SOURCE_DEPLOYMENT_AND_ORIGINAL_SOURCE_GATE','source_files':15,'source_bytes':1876297,'cases':252,'planned_backwards':756,'source_commit':manifest['source_commit'],'archive':before,'source_gate_report':identity(ROOT/'source-check/report.json'),'source_before_after_equal':True,'native_or_Torch_executed':False}
 save(ROOT/'deployment-report.json',result);print(json.dumps(result,sort_keys=True),flush=True)
if __name__=='__main__':
 try:main()
 except BaseException:
  error={'status':'FAIL_SOURCE_DEPLOYMENT_OR_ORIGINAL_SOURCE_GATE','traceback':traceback.format_exc(),'native_or_Torch_executed':False}
  if ROOT.is_dir() and not (ROOT/'deployment-failure.json').exists():save(ROOT/'deployment-failure.json',error)
  print(json.dumps(error),flush=True);raise
