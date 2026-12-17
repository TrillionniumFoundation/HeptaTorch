"""Publish a completed physical archive as immutable blobs, full GET, and forbidden-original restore."""
import argparse,base64,hashlib,json,stat,subprocess,sys
from pathlib import Path
OUT=Path('/data/heptatorch-26f138-cat4-logical147-metadata10-complete-publication-v1')
PREPARED=Path('/data/heptatorch-26f138-cat4-logical147-metadata10-complete-physical-v2')
PREFIX='reports/cat4_logical147_metadata10_common2662_complete_execution_v1'
REPO='TrillionniumFoundation/HeptaTorch'
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def whole(p):
 p=Path(p);s=p.lstat();need(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not p.is_symlink(),'ordinary unique complete file')
 b=p.read_bytes();z=p.lstat();need(len(b)==s.st_size and all(getattr(s,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns','st_nlink')),'unchanged whole file')
 return b,dict(**pin(b),mode=stat.S_IMODE(s.st_mode))
def save(p,b,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b)
 p.chmod(mode)
def terminal(row):
 s=row['status'];need(s['state']=='succeeded' and s['exit_code']==0 and s['output_complete'] and s['output_durable'] and s['terminal_publication_confirmed'],'complete actual capture succeeded')
 for key in ('stdout','stderr'):
  r=row['streams'][key];b=bytes.fromhex(r['bytes_hex'])
  need(r['offset']==0 and r['next_offset']==r['size']==len(b)==s['log_bytes'][key]['seen']==s['log_bytes'][key]['stored'] and r['eof'] and r['text']==b.decode(),'complete actual capture stream')
 need(row['streams']['stderr']['size']==0,'empty actual capture stderr')
def main():
 provided=json.load(sys.stdin);terminal(provided['actual_capture'])
 need(Path(__file__).read_bytes()==provided['publisher_source'].encode(),'actual entire publisher source')
 original=PREPARED/'package';selection_raw=whole(PREPARED/'package-selection.json')[0];selection=json.loads(selection_raw);expected=selection['files']
 need(sorted(p.name for p in original.iterdir())==sorted(expected),'entire original prepared package census')
 need(len(expected)==27 and selection['verification']['complete_files']==3213 and selection['verification']['complete_bytes']==128067917 and selection['verification']['complete_Owner_archives']==457 and selection['verification']['complete_Owner_logical_bytes']==370135248,'exact actual complete physical scope')
 OUT.mkdir();captured=OUT/'captured';restored=OUT/'git-restored';captured.mkdir();restored.mkdir();selected={}
 for name,identity in sorted(expected.items()):
  b,actual=whole(original/name);need(actual==identity,'entire prepared file byte and mode')
  path=PREFIX+'/'+name;save(captured/path,b,identity['mode']);selected[path]=identity
 for name,b in [('complete-capture-controller.json',enc(provided['actual_capture'])),('publication.py',provided['publisher_source'].encode()),('prepared-package-selection.json',selection_raw)]:
  path=PREFIX+'/'+name;save(captured/path,b);selected[path]=dict(**pin(b),mode=0o644)
 errors=[];cache={};rows=[]
 def api(args,data=None):
  child=subprocess.run(['gh','api',*args],input=data,capture_output=True,timeout=240)
  if child.returncode:
   errors.append(dict(argv=['gh','api',*args],exit_code=child.returncode,stdout_base64=base64.b64encode(child.stdout).decode(),stderr_base64=base64.b64encode(child.stderr).decode()))
   save(OUT/'complete-Git-errors.json',enc(errors));save(OUT/'partial-publication.json',enc(dict(files=rows,selected=selected,git_ref_modified=False)))
   raise RuntimeError('actual Git failure preserved without credential switching or retries')
  return json.loads(child.stdout)
 def transfer(path):
  b,identity=whole(captured/path);sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
  if sha not in cache:
   made=api(['--method','POST','repos/'+REPO+'/git/blobs','--input','-'],enc(dict(encoding='base64',content=base64.b64encode(b).decode())));need(made['sha']==sha,'whole created immutable Git blob')
   got=api(['repos/'+REPO+'/git/blobs/'+sha]);body=base64.b64decode(got['content']);need(got['sha']==sha and got['size']==len(b) and got['encoding']=='base64' and body==b,'complete returned Git body')
   cache[sha]=body
  body=cache[sha];need(body==b,'entire same-blob input equality');save(restored/path,body,identity['mode']);need(whole(restored/path)==(b,identity),'whole Git-restored bytes and mode')
  row=dict(path=path,desktop_path=str(captured/path),git_sha=sha,blob_sha=sha,**identity,encoding='base64' if path.endswith(('.xz','.gz','.bin')) else 'utf-8',complete_git_readback_equal=True);rows.append(row)
  print(json.dumps(dict(event='FULL_GIT_GET_AND_PATH_RESTORE',path=path,bytes=len(b),blob_sha=sha)),flush=True)
 for path in sorted(selected):transfer(path)
 package=restored/PREFIX
 command=[sys.executable,'-I','-S','-B',str(package/'restore_no_original.py'),'--package',str(package),'--output',str(OUT/'git-only-physical-restore')]
 child=subprocess.run(command,capture_output=True,timeout=1800)
 for name,b in [('git-only-restore.stdout',child.stdout),('git-only-restore.stderr',child.stderr)]:save(captured/PREFIX/name,b);transfer(PREFIX+'/'+name)
 need(child.returncode==0 and not child.stderr,'independent complete Git-only restore formal success')
 proof_raw=(OUT/'git-only-physical-restore/restore-no-original-observed.json').read_bytes();proof=json.loads(proof_raw)
 need(proof['complete_files']==3213 and proof['complete_bytes']==128067917 and proof['complete_Owner_archives']==457 and proof['complete_Owner_logical_bytes']==370135248 and not proof['original_roots_read_attempts'],'all original files and Owners from Git without original reads')
 for name,identity in expected.items():need(whole(original/name)==whole(captured/PREFIX/name)==whole(restored/PREFIX/name),'original prepared package still exactly equal')
 save(captured/PREFIX/'git-only-restore-observed.json',proof_raw);transfer(PREFIX+'/git-only-restore-observed.json')
 verification=dict(status='PASS_COMPLETE3213_ORIGINAL_FILES_AND457_OWNER_ARCHIVES_FULL_GIT_GET_AND_PORTABLE_RESTORE',complete_files=3213,complete_bytes=128067917,complete_Owner_archives=457,complete_Owner_logical_bytes=370135248,all_original_files_modes_and_prepared_package_unchanged=True,git_only_restore_argv=command,git_only_restore_exit_code=child.returncode,original_roots_read_attempts=proof['original_roots_read_attempts'],all_original_roots_forbidden=True,original_numerical_qualification_not_reexecuted=True,retained_finite_suites=['cat4','logical147','metadata10'],all35_qualified=False,full_project_status='HOLD',git_ref_modified=False)
 save(captured/PREFIX/'publication-verification.json',enc(verification));transfer(PREFIX+'/publication-verification.json')
 result=dict(schema='heptatorch.cat4-logical147-metadata10.common2662.complete-publication-map.v1',files=rows,verification=verification,complete_Git_failures=errors,git_ref_modified=False)
 b=enc(result);save(OUT/'publication-map.json',b);sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
 made=api(['--method','POST','repos/'+REPO+'/git/blobs','--input','-'],enc(dict(encoding='base64',content=base64.b64encode(b).decode())));need(made['sha']==sha,'map whole immutable Git blob')
 got=api(['repos/'+REPO+'/git/blobs/'+sha]);body=base64.b64decode(got['content']);need(body==b and got['size']==len(b),'map entire Git GET');save(OUT/'map-Git-readback.json',body)
 print(json.dumps(dict(status=verification['status'],publication_files=len(rows),map=dict(blob_sha=sha,**pin(b)))),flush=True)
if __name__=='__main__':main()
