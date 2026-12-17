"""Freeze actual nine-group sources and complete preflight outcomes; never change refs."""
import base64, hashlib, json, lzma, stat, subprocess, sys, time
from pathlib import Path, PurePosixPath
OUT=Path('/data/heptatorch-26f138-nine-common2662-complete-source-publication-v2')
REPO='TrillionniumFoundation/HeptaTorch'
PREFIX='reports/original9_common2662_complete_source_v2'
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def whole(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'unique regular source/evidence '+str(p))
 b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns','st_nlink')),'stable whole source/evidence '+str(p))
 return b,dict(**pin(b),mode=stat.S_IMODE(a.st_mode))
def save(path,raw,mode=0o644):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb') as f:f.write(raw)
 path.chmod(mode)
def ordinary(name):
 p=PurePosixPath(name);need(not p.is_absolute() and '..' not in p.parts and str(p)==name,'bounded exact Git relative path');return name
def main():
 supplied=json.loads(lzma.decompress(base64.b64decode(sys.stdin.buffer.read())))
 need(Path(__file__).read_bytes()==supplied['publisher'].encode(),'entire actual executed publisher source')
 shared=Path('/data/heptatorch-26f138-original9-unified2662-v1/source/tests/original9_unified2662_common_v1')
 need(sorted(p.relative_to(shared).as_posix() for p in shared.rglob('*') if p.is_file())==['README.md','check_build.py','source_guard.py'],'all and only the exact three actual shared source files')
 OUT.mkdir();captured=OUT/'captured';restored=OUT/'git-restored';cache=OUT/'git-cache';captured.mkdir();restored.mkdir();cache.mkdir()
 selection={};origins={};tree_censuses={}
 def select(name,path,expected=None):
  ordinary(name);need(name not in selection,'unique complete publication destination')
  raw,identity=whole(path)
  if expected is not None:need(identity==expected,'actual source equals every previously frozen local byte and mode '+str(path))
  selection[name]=identity;origins[name]=str(path);save(captured/name,raw,identity['mode'])
 for row in supplied['fixed_files']:select(row['git_path'],row['desktop_path'],row['identity'])
 for row in supplied['observed_files']:select(row['git_path'],row['desktop_path'])
 for row in supplied['observed_trees']:
  root=Path(row['desktop_root']);paths=[]
  for p in sorted(root.rglob('*')):
   if p.is_dir():continue
   relative=p.relative_to(root).as_posix();paths.append(relative);select(row['git_prefix']+'/'+relative,p)
  need(paths,'nonempty complete static preflight controller/source tree');tree_censuses[str(root)]=paths
 report_rows={}
 for name in supplied['preflight_reports']:
  j=json.loads((captured/name).read_bytes());report_rows[name]=dict(identity=selection[name],status=j.get('status'),native_executed=j.get('native_executed'),Torch_executed=j.get('Torch_executed'),error=j.get('error'),numerical_qualification_inferred=False)
  need(not j.get('native_executed') and not j.get('Torch_executed'),'source-only preflight remains source-only')
 proof=dict(status='PASS_ALL_SELECTED_SOURCE_BYTES_MODES_AND_COMPLETE_PREFLIGHT_OUTCOMES_CAPTURED',files=selection,origins=origins,complete_static_tree_censuses=tree_censuses,
  complete_files=len(selection),complete_bytes=sum(x['bytes'] for x in selection.values()),complete_preflight_outcomes=report_rows,
  source_sha256='7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853',native_sha256='631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de',
  numerical_qualification_executed=False,numerical_qualification_inferred=False,native_executed=False,Torch_executed=False,old_failed_reports_reclassified=False,full_project_status='HOLD')
 for name,b in [('selection.json',enc(proof)),('publish.py',supplied['publisher'].encode()),('README.md',supplied['readme'].encode())]:
  path=PREFIX+'/'+name;save(captured/path,b);selection[path]=dict(**pin(b),mode=0o644)
 print(json.dumps(dict(event='COMPLETE_FROZEN_SOURCE_CAPTURE',files=len(selection),bytes=sum(x['bytes'] for x in selection.values()),original_preflight_statuses={k:v['status'] for k,v in report_rows.items()})),flush=True)
 fetched={};failures=[];rows=[]
 def api(args,data=None):
  r=subprocess.run(['gh','api',*args],input=data,capture_output=True,timeout=240)
  if r.returncode:
   failures.append(dict(args=args,exit_code=r.returncode,stdout_base64=base64.b64encode(r.stdout).decode(),stderr_base64=base64.b64encode(r.stderr).decode()))
   (OUT/'complete-Git-errors.json').write_bytes(enc(failures));raise RuntimeError('actual Git failure retained; no credential switching')
  return json.loads(r.stdout)
 for name,identity in sorted(selection.items()):
  raw,actual=whole(captured/name);need(actual==identity,'captured source unchanged before Git');sha=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest();reuse=sha in fetched
  if not reuse:
   made=api(['--method','POST','repos/'+REPO+'/git/blobs','--input','-'],enc(dict(encoding='base64',content=base64.b64encode(raw).decode())))
   need(made['sha']==sha,'whole immutable Git created blob')
   got=api(['repos/'+REPO+'/git/blobs/'+sha]);body=base64.b64decode(got['content'])
   need(got['sha']==sha and got['size']==len(raw) and got['encoding']=='base64' and body==raw,'complete Git blob returned byte for byte')
   save(cache/sha,body);fetched[sha]=pin(body)
  got=(cache/sha).read_bytes();need(got==raw and pin(got)==fetched[sha],'same whole fetched blob independently equals this complete path')
  save(restored/name,got,identity['mode']);need(whole(restored/name)==(raw,identity),'complete path bytes and mode restored')
  row=dict(path=name,desktop_path=str(captured/name),git_sha=sha,blob_sha=sha,**identity,encoding=('base64' if name.endswith(('.xz','.gz','.bin')) else 'utf-8'),complete_git_readback_equal=True,reused_same_job_complete_GET_cache=reuse)
  rows.append(row)
  print(json.dumps(dict(event='FULL_GIT_BODY_PATH_RESTORED',path=name,bytes=len(raw),reused_complete_GET=reuse)),flush=True)
 for name,path in origins.items():need(whole(path)==whole(captured/name)==whole(restored/name),'every actual original and Git-restored source byte and mode unchanged')
 for root,expected in tree_censuses.items():need(sorted(p.relative_to(root).as_posix() for p in Path(root).rglob('*') if p.is_file())==expected,'complete static input tree census unchanged')
 verification=dict(status='PASS_ALL_CURRENT_NINE_GROUP_SOURCES_AND_COMPLETE_PREFLIGHT_RECORDS_FULL_GIT_GET_AND_RESTORE',complete_files=len(rows),complete_bytes=sum(r['bytes'] for r in rows),unique_whole_Git_bodies_fetched=len(fetched),each_selected_path_independently_equal=True,all_actual_original_sources_and_modes_unchanged=True,all_preflight_failure_records_preserved=True,all35_qualified=False,full_project_status='HOLD',git_ref_modified=False,numerical_qualification_executed=False)
 p=captured/PREFIX/'verification.json';save(p,enc(verification));raw=p.read_bytes();sha=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
 made=api(['--method','POST','repos/'+REPO+'/git/blobs','--input','-'],enc(dict(encoding='base64',content=base64.b64encode(raw).decode())));need(made['sha']==sha,'verification immutable blob')
 got=api(['repos/'+REPO+'/git/blobs/'+sha]);body=base64.b64decode(got['content']);need(body==raw and got['size']==len(raw),'entire verification Git body');save(restored/PREFIX/'verification.json',body)
 rows.append(dict(path=PREFIX+'/verification.json',desktop_path=str(p),git_sha=sha,blob_sha=sha,**pin(raw),mode=0o644,encoding='utf-8',complete_git_readback_equal=True))
 result=dict(schema='heptatorch.original9.common2662.complete-source-publication-map.v2',status=verification['status'],files=rows,verification=verification,complete_Git_failures=failures,git_ref_modified=False,numerical_qualification_executed=False,all35_qualified=False,full_project_status='HOLD')
 p=OUT/'publication-map.json';save(p,enc(result));raw=p.read_bytes();sha=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
 made=api(['--method','POST','repos/'+REPO+'/git/blobs','--input','-'],enc(dict(encoding='base64',content=base64.b64encode(raw).decode())));need(made['sha']==sha,'map immutable blob')
 got=api(['repos/'+REPO+'/git/blobs/'+sha]);body=base64.b64decode(got['content']);need(body==raw and got['size']==len(raw),'entire map Git body');save(OUT/'map-Git-readback.json',body)
 print(json.dumps(dict(status=verification['status'],files=len(rows),unique_whole_Git_bodies_fetched=len(fetched)+2,map=dict(blob_sha=sha,**pin(raw)))),flush=True)
if __name__=='__main__':main()
