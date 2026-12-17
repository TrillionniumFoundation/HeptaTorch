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

def restore_capsule(config):
 out=pathlib.Path(config['output']);package=out/'repository/artifacts/current_runtime/unified_sqrt_l9_2662_v1'
 script=package/'restore.py'
 need(ident(script.read_bytes())['sha256']=="b4d3e997ec03696b6994e3970eef77b7db8cf32c488b06da02f1be4e71923f86",'entire reviewed original capsule restorer')
 spec=importlib.util.spec_from_file_location('root_complete_common2662_capsule_restorer',script);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
 previous=sys.argv[:];sys.argv=[str(script),'--output',str(out/'restored-capsule')]
 try:module.main()
 finally:sys.argv=previous
 report=json.loads((out/'restored-capsule/restore-report.json').read_bytes())
 need(report['status']=='PASS_COMPLETE_PINNED_CAPSULE_RESTORE' and report['files']==207 and report['logical_file_bytes']==84266020 and report['all_bytes_and_modes_restored'],'all207 complete original capsule members')
 need(ident((out/'restored-capsule/runtime/aggregate.hepta').read_bytes())==dict(bytes=8800562,sha256='7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853'),'entire current HIA source')
 need(ident((out/'restored-capsule/native/heptatorch').read_bytes())==dict(bytes=10219520,sha256='631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de'),'entire current native ELF')
 v=config['map']['verification']
 need(v['status']=='PASS_GIT_RETRIEVED_COMPLETE_CAPSULE_AND_FRESH_PORTABLE_COLD_BUILD' and v['all_160_fresh_products_byte_equal'] is True and v['fresh_native_processes']==52 and v['fresh_coordinator_processes']==2 and v['runtime_qualified'] is False and v['full_pytorch_rewrite_complete'] is False,'explicit original whole fresh-cold-build claim and limits')
 result=dict(status='PASS_ROOT_GIT27_AND_COMPLETE207_CAPSULE_RESTORATION',files=207,logical_file_bytes=84266020,restoration=report,original_fresh_build_verification=v,root_native_executed=False,root_compiler_executed=False,root_Torch_executed=False,default_image_promoted=False,independent_CI_qualified=False,full_pytorch_rewrite_complete=False)
 save(out/'root-full-capsule-restoration.json',result)
 print(json.dumps(dict(status=result['status'],files=207,bytes=84266020,root_report=dict(path=str(out/'root-full-capsule-restoration.json'),**ident((out/'root-full-capsule-restoration.json').read_bytes())))),flush=True)
