import ast,base64,hashlib,importlib.util,json,pathlib,stat,subprocess,sys
REPOSITORY='TrillionniumFoundation/HeptaTorch'
def need(ok,message):
 if not ok:raise ValueError(message)
def ident(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(path,value):
 with path.open('xb') as stream:stream.write((json.dumps(value,sort_keys=True,indent=2)+'\n').encode())
def main(config):
 out=pathlib.Path(config['output']);out.mkdir(parents=True,exist_ok=False);rows=[]
 save(out/'request.json',config)
 for row in config['map']['files']:
  blob=row.get('blob') or row.get('git_blob') or row.get('blob_sha')
  p=subprocess.run(['gh','api','repos/'+REPOSITORY+'/git/blobs/'+blob],capture_output=True,check=True,timeout=120)
  response=json.loads(p.stdout);need(response['sha']==blob and response['encoding']=='base64','exact complete Git object')
  raw=base64.b64decode(response['content'].encode(),validate=False)
  need(response['size']==len(raw)==row['bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],'full Git bytes')
  need(hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==blob,'full Git object hash')
  original=pathlib.Path(row.get('local_path') or row.get('local') or row.get('desktop_path'))
  a=original.lstat();need(stat.S_ISREG(a.st_mode) and not original.is_symlink(),'ordinary original file')
  old=original.read_bytes();b=original.stat()
  physical=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
  need(physical(a)==physical(b) and old==raw,'complete stable original and Git equal')
  rel=pathlib.PurePosixPath(row['path']);need(not rel.is_absolute() and '..' not in rel.parts,'bounded source tree')
  target=out/'repository'/rel;target.parent.mkdir(parents=True,exist_ok=True)
  with target.open('xb') as f:f.write(raw)
  if target.suffix=='.py':ast.parse(raw,filename=str(target))
  rows.append(dict(path=row['path'],blob=blob,**ident(raw),complete_original_and_Git_equal=True))
  if len(rows)%8==0:print(json.dumps(dict(stage='whole-git-readback',files=len(rows))),flush=True)
 result=dict(status='PASS_ROOT_COMPLETE_GIT_AND_ORIGINAL_READBACK',files=rows,native_executed=False,Torch_executed=False)
 if config.get('restore'):
  package=out/'repository'/config['restore']['package'];script=package/config['restore']['script']
  spec=importlib.util.spec_from_file_location('root_exact_sqrt19_original_restore',script);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
  restored=module.restore(package,out/'restored-originals')
  need(restored['original_files']==19 and restored['original_bytes']==271045738 and restored['old_failed_cases']==12 and restored['old_finite_1ulp_differences']==6251 and restored['new_word_differences']==0,'whole old failure and new success retained')
  result.update(status='PASS_ROOT_COMPLETE_GIT_AND19_ORIGINAL_RESTORATION',restoration=restored)
 save(out/'root-readback.json',result)
 print(json.dumps(dict(status=result['status'],files=len(rows),root_readback=dict(path=str(out/'root-readback.json'),**ident((out/'root-readback.json').read_bytes())))),flush=True)

def restore_clone720(config):
 out=pathlib.Path(config['output'])
 package=pathlib.Path(config['existing_full_Git_package'])
 script=package/'read_originals.py'
 need(ident(script.read_bytes())['sha256']=="25d38768fdcb6978626fa6e9e5001aef30d62d923737c05cf50633d264188bc3",'reviewed entire archive reader')
 spec=importlib.util.spec_from_file_location('root_complete_clone720_original_reader',script)
 module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
 report=module.read(package,out/'restored-originals')
 need(report['status']=='PASS_COMPLETE_CLONE720_ARCHIVE_RESTORATION' and report['complete_original_files']==342 and report['complete_original_bytes']==125994066 and report['full_corpus_reader_negatives']==2 and report['raw_owner_cas_archived'] is False,'complete bounded original archive and both negatives')
 reread=[]
 for name,pin in report['originals'].items():
  original=pathlib.Path(name);need(name.startswith('/data/heptatorch-') or (name=="/home/qian-qi/heptatorch-1b03-generator131-current2019-src-v5/repository/tests/rankn_float_copysign_v1/reference_environment.py" and pin['sha256']=="04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1"),'task original path or exact original archived reference-environment source')
  a=original.lstat();need(stat.S_ISREG(a.st_mode) and not original.is_symlink(),'ordinary original record')
  raw=original.read_bytes();b=original.stat()
  fields=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
  need(fields(a)==fields(b) and ident(raw)=={k:pin[k] for k in ('bytes','sha256')} and raw==pathlib.Path(pin['path']).read_bytes(),'full original stable bytes independently equal restored bytes')
  reread.append(dict(original=name,**ident(raw)))
 result=dict(status='PASS_ROOT_GIT69_AND_COMPLETE342_ORIGINALS',git_files=69,complete_original_files=342,complete_original_bytes=125994066,originals=reread,restoration=report,raw_owner_cas_archived=False,original_uploader_terminal_unconfirmed=True,native_executed=False,Torch_executed=False,common2662_qualified=False)
 save(out/'root-full-restoration.json',result)
 print(json.dumps(dict(status=result['status'],complete_original_files=342,complete_original_bytes=125994066,root_report=dict(path=str(out/'root-full-restoration.json'),**ident((out/'root-full-restoration.json').read_bytes())))),flush=True)

def resume_full_originals(config):
 out=pathlib.Path(config['output']);out.mkdir(parents=True,exist_ok=False)
 save(out/'request.json',config)
 before=pathlib.Path(config['prior_Git_readback'])
 raw=before.read_bytes()
 need(ident(raw)==dict(bytes=22008,sha256='188217dc18a484b080e1758a0a1761ec81f5e4a5294198c4a39a6d3e7e9c2ba9'),'whole prior completed69 Git readback preserved')
 old=json.loads(raw)
 need(old['status']=='PASS_ROOT_COMPLETE_GIT_AND_ORIGINAL_READBACK' and len(old['files'])==69,'all69 actual original Git reads completed before path guard failure')
 repository=before.parent/'repository';checked=[]
 for row in config['map']['files']:
  p=repository/row['path'];raw=p.read_bytes();blob=row['blob']
  need(ident(raw)=={k:row[k] for k in ('bytes','sha256')} and hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==blob,'complete existing immutable Git bytes')
  original=pathlib.Path(row['local_path']);a=original.lstat();need(stat.S_ISREG(a.st_mode) and not original.is_symlink(),'ordinary archive publication source')
  need(original.read_bytes()==raw,'all whole original69 publication bytes unchanged')
  b=original.stat();fields=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
  need(fields(a)==fields(b),'full original publication stable')
  checked.append(dict(path=row['path'],blob=blob,**ident(raw)))
 save(out/'root-readback.json',dict(status='PASS_ROOT_RECHECK_EXISTING_COMPLETE69_GIT_OBJECTS',files=checked,prior_original_path_guard_failure_preserved=True,original_Git_fetch_reexecuted=False))
 restore_clone720(config)
