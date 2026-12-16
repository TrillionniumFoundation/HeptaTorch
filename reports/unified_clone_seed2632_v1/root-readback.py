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
 if config.get('source_tar'):
  import io,lzma,tarfile
  package=out/'repository'/config['source_tar']
  manifest=json.loads((package/'manifest.json').read_bytes())
  need(manifest['file_count']==29 and manifest['payload_bytes']==74196724 and manifest['functions']==2632 and manifest['source_composition_stages']==19 and manifest['runtime_qualified'] is False,'full exact source-only scope')
  packed=(package/manifest['archive']['path']).read_bytes()
  need(ident(packed)=={k:manifest['archive'][k] for k in ('bytes','sha256')},'whole original source archive')
  decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);raw=decoder.decompress(packed,max_length=80*1024*1024)
  need(decoder.eof and not decoder.unused_data,'full single XZ stream')
  restored=[];target=out/'restored-source-reports';target.mkdir()
  with tarfile.open(fileobj=io.BytesIO(raw),mode='r:') as archive:
   members=archive.getmembers();need(len(members)==29 and len({m.name for m in members})==29 and {m.name for m in members}==set(manifest['files']),'all and only original29 reports')
   for member in members:
    rel=pathlib.PurePosixPath(member.name);row=manifest['files'][member.name]
    need(member.isfile() and not rel.is_absolute() and '..' not in rel.parts and member.mode==row['mode'],'bounded ordinary original report and mode')
    body=archive.extractfile(member).read();need(ident(body)=={k:row[k] for k in ('bytes','sha256')},'whole original JSON archive member')
    json.loads(body)
    original=pathlib.Path(row['desktop_path']);a=original.lstat();old=original.read_bytes();b=original.stat()
    need(stat.S_ISREG(a.st_mode) and not original.is_symlink() and old==body and stat.S_IMODE(a.st_mode)==row['mode'] and (a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(b.st_size,b.st_mtime_ns,b.st_ctime_ns),'every complete stable original JSON byte')
    dest=target/rel;dest.parent.mkdir(parents=True,exist_ok=True)
    with dest.open('xb') as stream:stream.write(body)
    dest.chmod(row['mode']);restored.append(dict(path=member.name,**ident(body),original_full_bytes_equal=True))
  result.update(status='PASS_ROOT_COMPLETE_GIT_AND29_SOURCE_REPORT_RESTORATION',source_report_originals=restored,original_files=len(restored),original_bytes=sum(r['bytes'] for r in restored),runtime_qualified=False)
 save(out/'root-readback.json',result)
 print(json.dumps(dict(status=result['status'],files=len(rows),root_readback=dict(path=str(out/'root-readback.json'),**ident((out/'root-readback.json').read_bytes())))),flush=True)
