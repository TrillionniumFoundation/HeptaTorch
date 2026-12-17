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

import tarfile
def restore_public(config):
 root=pathlib.Path(config['output'])
 package=root/'repository/reports/public_f64_logical192_unified2629_v1'
 manifest=json.loads((package/'manifest.json').read_bytes())
 need(manifest['source_sha256']=='f1ba50912c3c28fce27fbc88eaa1748b37e877623a4f36e8522d7a03cf4674b0' and manifest['native_sha256']=='2226d7758eb6f025c7513e53d03bbc211a85c9851cd1590bddfe1dfa0f6f0519','exact separately qualified2629 image')
 need(manifest['complete_files']==2255 and manifest['complete_file_bytes']==65222316 and manifest['native_cases']==192 and manifest['native_children']==196 and manifest['frames']==3731 and manifest['packet_controls']==18 and manifest['actual_OOM_controls']==2,'complete fixed original population and archive scope')
 archive=package/'complete-records.tar.xz'
 need(ident(archive.read_bytes())==manifest['archive'],'whole compressed original archive')
 restored=root/'restored-originals';restored.mkdir();original_root=pathlib.Path(manifest['original_root'])
 pins=manifest['files'];members=[];total=0
 with tarfile.open(archive,'r:xz') as tar:
  entries=tar.getmembers()
  need(len(entries)==len(pins)==2255 and len({x.name for x in entries})==len(entries) and {x.name for x in entries}==set(pins),'all original members exactly once')
  for entry in entries:
   rel=pathlib.PurePosixPath(entry.name)
   need(entry.isfile() and not rel.is_absolute() and '..' not in rel.parts and str(rel)==entry.name,'bounded ordinary archive member')
   pin=pins[entry.name];raw=tar.extractfile(entry).read()
   need(entry.size==len(raw)==pin['bytes'] and ident(raw)['sha256']==pin['sha256'] and entry.mode==pin['mode'],'all complete archive bytes and modes')
   original=original_root/rel;a=original.lstat()
   need(stat.S_ISREG(a.st_mode) and not original.is_symlink() and original.read_bytes()==raw and stat.S_IMODE(a.st_mode)==pin['mode'],'entire original member unchanged')
   b=original.stat();fields=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
   need(fields(a)==fields(b),'whole original stable during reread')
   p=restored/rel;p.parent.mkdir(parents=True,exist_ok=True)
   with p.open('xb') as stream:stream.write(raw)
   p.chmod(pin['mode']);need(p.read_bytes()==raw and stat.S_IMODE(p.stat().st_mode)==pin['mode'],'complete independent restored member')
   total+=len(raw);members.append(dict(path=str(rel),**pin))
 for filename,row in manifest['original_reports'].items():
  original=pathlib.Path(row['original_path']);relative=original.relative_to(original_root)
  raw=(restored/relative).read_bytes()
  need(ident(raw)=={k:row[k] for k in ('bytes','sha256')} and raw==(package/filename).read_bytes() and json.loads(raw)['status']==row['status'],'whole native qualifier pure and suite originals preserved')
 need(total==65222316,'all original member bytes')
 result=dict(status='PASS_ROOT_COMPLETE_GIT_AND2255_ORIGINAL_RESTORATION',files=2255,bytes=total,all_original_bytes_and_modes_equal=True,restored_members=members,manifest=ident((package/'manifest.json').read_bytes()),external_inputs_duplicated=False,native_executed=False,Torch_executed=False,original_archive_uploader_terminal_unconfirmed=True)
 save(root/'root-full-restoration.json',result)
 print(json.dumps(dict(status=result['status'],files=2255,bytes=total,root_report=dict(path=str(root/'root-full-restoration.json'),**ident((root/'root-full-restoration.json').read_bytes())))),flush=True)
