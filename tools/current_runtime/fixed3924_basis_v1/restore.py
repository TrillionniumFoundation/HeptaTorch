"""Restore the pinned 3924 build basis from this checkout's complete archive.

This restores immutable data and tool bytes. Historical identities and the failed
outer entry outcome do not become new native, paired or public qualification.
"""
from pathlib import Path, PurePosixPath
import argparse,base64,gzip,hashlib,json,os,stat,sys,tarfile,traceback

LOCK_SHA='02452752ed56eb9550cb2cb31acd173b5a59da46f66e288869239f13d716ab79'
LOCK_BYTES=19556
EVENTS=[]
def audit(event,args):
 if event in('subprocess.Popen','os.system','os.fork','os.forkpty','os.posix_spawn','os.exec','socket.connect','socket.getaddrinfo','urllib.Request')or(event=='import'and args and str(args[0]).split('.')[0]=='torch'):
  EVENTS.append(event);raise RuntimeError('basis restoration cannot execute tools, Torch or network')
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def identity(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def relative(name):
 p=PurePosixPath(name);need(type(name)is str and name and not p.is_absolute()and '..'not in p.parts and '.'not in p.parts and p.as_posix()==name,'closed relative path '+repr(name));return p
def save(path,raw,mode=0o644):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb')as out:out.write(raw);out.flush();os.fsync(out.fileno())
 path.chmod(mode)
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'use Python -I -S -B with assertions enabled')
 sys.addaudithook(audit);os.umask(0o022);here=Path(__file__).resolve().parent
 parser=argparse.ArgumentParser(allow_abbrev=False);parser.add_argument('--repository',type=Path,default=here.parents[2]);parser.add_argument('--output',type=Path,required=True);a=parser.parse_args()
 repository=a.repository.resolve(strict=True);output=a.output.absolute();output.mkdir(parents=True,exist_ok=False);output=output.resolve(strict=True);inputs={}
 def read(path,want=None):
  path=Path(path);before=path.lstat();need(stat.S_ISREG(before.st_mode)and before.st_nlink==1 and not path.is_symlink(),'ordinary input '+str(path));raw=path.read_bytes();need(identity(before)==identity(path.lstat()),'unchanged complete input')
  row=dict(**pin(raw),mode=stat.S_IMODE(before.st_mode),physical=identity(before));name=str(path)
  if want is not None:need(pin(raw)=={k:want[k]for k in('bytes','sha256')},'whole fixed input pin '+name)
  need(name not in inputs or inputs[name]==row,'same input bytes and identity across reads');inputs[name]=row;return raw
 try:
  source_raw=read(Path(__file__));lock_raw=read(here/'basis-lock.json',dict(bytes=LOCK_BYTES,sha256=LOCK_SHA));lock=json.loads(lock_raw)
  need(lock['schema']=='heptatorch.fixed3924.complete-basis-restoration.v1'and lock['restored_files']==69 and lock['transport_parts']==1241 and lock['archive_files']==1138 and lock['archive_unique_blobs']==429,'complete fixed closure')
  save(output/'restore.executed.py',source_raw);save(output/'basis-lock.json',lock_raw)
  save(output/'request.json',enc(dict(argv=sys.argv,repository=str(repository),output=str(output),source=pin(source_raw),lock=pin(lock_raw),native_executed=False,network_used=False)))
  archive_root=repository/relative(lock['archive_directory']);manifest_raw=read(repository/relative(lock['archive_manifest_path']),lock['manifest']);manifest=json.loads(manifest_raw)
  index_raw=read(repository/relative(lock['transport_index_path']),lock['transport_index']);index=json.loads(index_raw)
  need(index['archive']==lock['archive']and index['raw_tar']==lock['raw_tar']and index['manifest']==lock['manifest'],'complete archive index joins')
  need(manifest['outcome']==lock['source_archive_full_entry_outcome']=='FAILED_OR_INCOMPLETE_PORTABLE_ENTRY','historical failed outer entry remains failed')
  original_rows=manifest['files'];need(len(original_rows)==1138 and len({r['path']for r in original_rows})==1138,'whole original manifest census');original={r['path']:r for r in original_rows};blobs={}
  for row in original_rows:
   relative(row['path']);item={k:row[k]for k in('bytes','sha256')};need(row['sha256']not in blobs or blobs[row['sha256']]==item,'consistent content-addressed input');blobs[row['sha256']]=item
  need(len(blobs)==429,'complete original unique blob census')
  selected=lock['files'];need(len(selected)==69 and len({r['path']for r in selected})==69,'complete unique output closure');by_blob={}
  for row in selected:
   relative(row['path']);relative(row['archive_path']);want=original[row['archive_path']];need(all(row[k]==want[k]for k in('bytes','sha256','mode'))and row['mode']in(0o644,0o500),'whole selected source bytes and mode');by_blob.setdefault(row['sha256'],[]).append(row)
  contract_raw=read(repository/relative(lock['contract']['path']),lock['contract']);contract=json.loads(contract_raw);smap={r['path']:r for r in selected}
  def same(name,want):need({k:smap[name][k]for k in('bytes','sha256')}==want,'exact baseline-contract join '+name)
  need(len(contract['units'])==31,'all 31 baseline units')
  for unit in contract['units']:
   same('basis/'+unit['name']+'.hepta',unit['source']);same('basis/'+unit['name']+'.o',unit['object'])
  for name,want in contract['toolchain'].items():same('basis/toolchain/'+name,want)
  same('basis/manifest.json',contract['manifest']);same('basis/heptatorch',contract['native'])
  parts=index['parts'];need(len(parts)==1241,'all original transport parts')
  expected={r['path']for r in parts};observed=set()
  for path in (archive_root/'parts').rglob('*'):
   need(not path.is_symlink(),'no source part symlink')
   if path.is_file():observed.add(path.relative_to(archive_root).as_posix())
  need(observed==expected,'closed complete transport part census')
  def part(number):
   row=parts[number];need(row['path']=='parts/part-%04d.b64'%number and row['offset']==number*49152,'canonical whole transport sequence')
   raw=read(archive_root/relative(row['path']),row);need(hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==row['git_blob'],'whole published Git blob')
   decoded=base64.b64decode(raw,validate=True);need(base64.b64encode(decoded)==raw and pin(decoded)==row['decoded']and 0<len(decoded)<=49152,'canonical complete raw-base64 part')
   if number+1<len(parts):need(len(decoded)==49152,'complete nonfinal transport part')
   return decoded
  digest=hashlib.sha256();total=0
  for number in range(len(parts)):
   raw=part(number);digest.update(raw);total+=len(raw)
  need(dict(bytes=total,sha256=digest.hexdigest())==lock['archive'],'whole compressed archive before restoration')
  class Parts:
   def __init__(self):self.number=0;self.buffer=b'';self.delivered=0
   def read(self,n=-1):
    if n==0:return b''
    result=[];count=0
    while n<0 or count<n:
     if not self.buffer:
      if self.number==len(parts):break
      self.buffer=part(self.number);self.number+=1
     take=len(self.buffer)if n<0 else min(len(self.buffer),n-count);result.append(self.buffer[:take]);self.buffer=self.buffer[take:];count+=take
    raw=b''.join(result);self.delivered+=len(raw);return raw
  class RawTar:
   def __init__(self,stream):self.stream=stream;self.bytes=0;self.digest=hashlib.sha256()
   def read(self,n=-1):
    raw=self.stream.read(n);self.bytes+=len(raw);self.digest.update(raw);return raw
  compressed=Parts();seen=set();restored_names=set();verified=[]
  with gzip.GzipFile(fileobj=compressed,mode='rb')as gz:
   raw_tar=RawTar(gz)
   with tarfile.open(fileobj=raw_tar,mode='r|')as tar:
    for member in tar:
     name=member.name;relative(name);need(member.isfile()and not member.issym()and not member.islnk()and name not in seen and member.mode==0o644 and member.mtime==0,'unique ordinary archive member');seen.add(name);stream=tar.extractfile(member)
     if name=='manifest.json':
      need(member.size==len(manifest_raw)and stream.read()==manifest_raw,'whole embedded original manifest');continue
     need(name.startswith('blobs/')and name[6:]in blobs,'closed complete content-addressed member');d=name[6:];want=blobs[d];need(member.size==want['bytes'],'whole member length');targets=[]
     for row in by_blob.get(d,[]):
      target=output/relative(row['path']);target.parent.mkdir(parents=True,exist_ok=True);targets.append((target,target.open('xb'),row))
     digest=hashlib.sha256();count=0
     try:
      while True:
       chunk=stream.read(1024*1024)
       if not chunk:break
       digest.update(chunk);count+=len(chunk)
       for target,dest,row in targets:dest.write(chunk)
      need(dict(bytes=count,sha256=digest.hexdigest())==want,'every complete archive blob')
      for target,dest,row in targets:dest.flush();os.fsync(dest.fileno())
     finally:
      for target,dest,row in targets:dest.close()
     for target,dest,row in targets:target.chmod(row['mode']);restored_names.add(row['path'])
     verified.append(dict(member=name,**want))
   while raw_tar.read(1024*1024):pass
  need(seen=={'manifest.json'}|{'blobs/'+d for d in blobs},'entire original archive verified')
  need(dict(bytes=raw_tar.bytes,sha256=raw_tar.digest.hexdigest())==lock['raw_tar'],'whole raw tar including padding and EOF')
  need(compressed.delivered==lock['archive']['bytes']and compressed.number==len(parts)and not compressed.buffer,'entire compressed stream consumed')
  need(restored_names=={r['path']for r in selected},'all 69 requested files restored');restored=[]
  for row in selected:
   path=output/relative(row['path']);s=path.lstat();raw=path.read_bytes();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not path.is_symlink()and identity(s)==identity(path.lstat())and pin(raw)=={k:row[k]for k in('bytes','sha256')}and stat.S_IMODE(s.st_mode)==row['mode'],'every complete restored byte and original mode');restored.append(dict(path=row['path'],archive_path=row['archive_path'],**pin(raw),mode=row['mode'],new_physical=identity(s)))
  build=json.loads((output/'basis/build.json').read_bytes());need(build['source_sha256']==smap['basis/runtime.hepta']['sha256']and build['native_sha256']==contract['native']['sha256']and build['limits']==contract['limits'],'whole baseline report and original limits')
  for name,row in inputs.items():need(identity(Path(name).lstat())==row['physical'],'all original source inputs unchanged')
  need(not EVENTS,'no process, Torch or network used')
  report=dict(schema='heptatorch.fixed3924.basis-restoration-result.v1',status='PASS_COMPLETE_FIXED3924_BASIS_RESTORATION',repository=str(repository),output=str(output),basis=str(output/'basis'),aggregate=str(output/'aggregate.hepta'),lock=pin(lock_raw),archive=lock['archive'],raw_tar=lock['raw_tar'],manifest=lock['manifest'],transport_parts=len(parts),all_archive_files=1138,all_unique_blobs_verified=429,verified_blobs=verified,restored_files=len(restored),restored_logical_bytes=sum(r['bytes']for r in restored),restored=restored,inputs=inputs,all_input_bytes_unchanged=True,all_original_modes_preserved=True,restored_identities_are_new=True,historical_identities_used_as_current=False,source_archive_full_entry_outcome=manifest['outcome'],source_archive_paired_or_public_qualification=False,native_executed=False,build_executed=False,Torch_executed=False,network_used=False,qualification_transferred=False,default_runtime_changed=False,forbidden_events=EVENTS)
  save(output/'report.json',enc(report));print(json.dumps({k:report[k]for k in('status','basis','aggregate','restored_files','restored_logical_bytes','all_archive_files','all_unique_blobs_verified','archive','qualification_transferred')},sort_keys=True));return 0
 except BaseException:
  failure=dict(status='FAIL_BASIS_RESTORATION',traceback=traceback.format_exc(),inputs=inputs,forbidden_events=EVENTS,native_executed=False,qualification_transferred=False)
  save(output/'failure.json',enc(failure));raise
if __name__=='__main__':raise SystemExit(main())
