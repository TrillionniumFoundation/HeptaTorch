from pathlib import Path,PurePosixPath
import ctypes,errno,hashlib,json,math,os,posixpath,selectors,stat,subprocess,sys,tarfile,time,traceback
B=Path('/home/qq/heptatorch-work/20261210-96be4b2d')
PREFLIGHT_BYTES=5788
PREFLIGHT_SHA='a00fee7d13c5819832dbd14337973430a4b7497de03069c8112b310f8ec8b07e'
def need(x,m):
 if not x:raise ValueError(m)
def signature(s):return(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def absent(p):
 try:p.lstat()
 except FileNotFoundError:return True
 return False
def sha_file(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def encode(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,raw):
 fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
 with os.fdopen(fd,'wb')as f:f.write(raw);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==raw,'whole create-only restoration receipt')
 return dict(path=str(p),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),mode=stat.S_IMODE(p.stat().st_mode))
def checked_file(path,expected):
 p=Path(path);before=p.lstat();need(stat.S_ISREG(before.st_mode)and before.st_nlink==1,'regular single-link original input: '+str(p))
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW);digest=hashlib.sha256();size=0
 with os.fdopen(fd,'rb')as f:
  need(signature(os.fstat(f.fileno()))==signature(before),'same original input descriptor: '+str(p))
  while True:
   block=f.read(1024*1024)
   if not block:break
   digest.update(block);size+=len(block)
  need(signature(os.fstat(f.fileno()))==signature(before)and signature(p.lstat())==signature(before),'stable complete original input: '+str(p))
 need(size==before.st_size and digest.hexdigest()==expected['sha256'],'whole original input SHA: '+str(p))
 if 'bytes'in expected:need(size==expected['bytes'],'whole original input extent: '+str(p))
 if 'mode'in expected:need(stat.S_IMODE(before.st_mode)==expected['mode'],'original input mode: '+str(p))
 return dict(path=str(p),bytes=size,sha256=digest.hexdigest(),mode=stat.S_IMODE(before.st_mode),uid=before.st_uid,gid=before.st_gid,device=before.st_dev,inode=before.st_ino,links=before.st_nlink,mtime_ns=before.st_mtime_ns,ctime_ns=before.st_ctime_ns)
def whole_external(mapping):
 actual={};failures=[]
 for path,expected in sorted(mapping.items()):
  try:actual[path]=checked_file(path,expected)
  except(OSError,ValueError)as e:failures.append(dict(path=path,error_type=type(e).__name__,error=str(e)))
 need(not failures,'complete required external-input preflight: '+json.dumps(failures,sort_keys=True))
 return actual

def version_of(row):
 return ':'.join(str(row[k])for k in('device','inode','bytes','mtime_ns','ctime_ns'))
def check_version(row,expected):
 if 'version'in expected:need(version_of(row)==expected['version'],'exact current immutable-read version: '+row['path'])
 return row
def census_required(mapping):
 present={};missing=[];failures=[]
 for path,expected in sorted(mapping.items()):
  try:present[path]=checked_file(path,expected)
  except FileNotFoundError as e:missing.append(dict(path=path,error_type=type(e).__name__,error=str(e)))
  except(OSError,ValueError)as e:failures.append(dict(path=path,error_type=type(e).__name__,error=str(e)))
 return dict(present=present,missing=missing,failures=failures)
def directory_row(path):
 s=Path(path).lstat();need(stat.S_ISDIR(s.st_mode),'ordinary existing directory: '+str(path))
 return dict(path=str(path),mode=stat.S_IMODE(s.st_mode),uid=s.st_uid,gid=s.st_gid,device=s.st_dev,inode=s.st_ino,links=s.st_nlink,bytes=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
def target_snapshot(target,expected_files,expected_dirs,extra=None):
 wanted=dict(expected_files);wanted.update(extra or {})
 rows={};dirs={};actual_files=set();actual_dirs={str(target)}
 for root,subdirs,files in os.walk(target,followlinks=False):
  for name in subdirs:
   p=Path(root)/name;directory_row(p);actual_dirs.add(str(p))
  for name in files:
   p=Path(root)/name;s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,'only exact ordinary target files');actual_files.add(str(p))
 need(actual_files==set(wanted)and actual_dirs==set(expected_dirs),'complete exact target file and directory census')
 for path,expected in sorted(wanted.items()):rows[path]=check_version(checked_file(path,expected),expected)
 for path,expected in sorted(expected_dirs.items()):
  row=directory_row(path);need(all(row[k]==expected[k]for k in('mode','uid','gid')),'original directory permissions and owner');dirs[path]=row
 return dict(files=rows,directories=dirs)
def parent_chain(path):
 p=Path(path)
 for q in reversed((p,)+tuple(p.parents)):
  need(stat.S_ISDIR(q.lstat().st_mode),'no symlink in publication directory chain')
def compare_directories(before,after,target,allow_root_change):
 need(set(before)==set(after),'identical directory set')
 for path,old in before.items():
  omitted={'bytes','mtime_ns','ctime_ns'}if allow_root_change and path==str(target)else set()
  need({k:v for k,v in old.items()if k not in omitted}=={k:v for k,v in after[path].items()if k not in omitted},'preserved directory identity except root entry insertion times/size')
def same_renamed_file(staged,final):
 omitted={'path','ctime_ns'}
 need({k:v for k,v in staged.items()if k not in omitted}=={k:v for k,v in final.items()if k not in omitted},'same staged inode, whole bytes/mode/owner/mtime and links after file rename; only rename ctime may change')
RUN={}
def entry_snapshot(path):
 p=Path(path);root=directory_row(p);children={}
 for q in sorted(p.iterdir()):
  s=q.lstat()
  need(stat.S_ISREG(s.st_mode)or stat.S_ISDIR(s.st_mode),'no link or special preserved entry: '+str(q))
  if stat.S_ISREG(s.st_mode):need(s.st_nlink==1,'single-link preserved ordinary file')
  children[q.name]=dict(path=str(q),kind='directory'if stat.S_ISDIR(s.st_mode)else'regular',
   mode=stat.S_IMODE(s.st_mode),uid=s.st_uid,gid=s.st_gid,device=s.st_dev,inode=s.st_ino,
   links=s.st_nlink,bytes=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
 return dict(directory=root,children=children)
def complete_source_tree(q,expected_files):
 actual=set();directories={}
 for root,subdirs,files in os.walk(q,followlinks=False):
  subdirs.sort();files.sort();directories[str(Path(root))]=directory_row(root)
  for name in subdirs:directory_row(Path(root)/name)
  for name in files:
   p=Path(root)/name;s=p.lstat()
   need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,'only original regular single-link production sources')
   actual.add(str(p))
 need(actual==set(expected_files),'entire unchanged267 production source membership')
 return dict(files=sorted(actual),directories=directories)
def stable_archive_stat(s,row):
 expected=(row['device'],row['inode'],stat.S_IFREG|row['mode'],row['links'],row['bytes'],row['mtime_ns'],row['ctime_ns'])
 need(signature(s)==expected and s.st_uid==row['uid']and s.st_gid==row['gid'],'same exact checked original archive descriptor')
def same_checked_descriptor(s,row,label):
 expected=(row['device'],row['inode'],stat.S_IFREG|row['mode'],row['links'],row['bytes'],row['mtime_ns'],row['ctime_ns'])
 need(signature(s)==expected and s.st_uid==row['uid']and s.st_gid==row['gid'],label)
def checked_restoration_runtime(cfg):
 rows={}
 for name,path,size,digest in(
  ('recovery_python','/usr/bin/python3.14',7477160,'52e0a13e60a981d8c4b6478be2ba5176f69da07948a056bf49cf6f077e30cb41'),
  ('zstd_decoder','/usr/bin/zstd',1103288,'bfced8f9e4fdc1e44e7b213b616bb4c74b74c57c62792fc0ecabba266d16993c')):
  spec=cfg[name]
  need(spec['path']==path and spec['bytes']==size and spec['sha256']==digest
   and spec['mode']==0o755 and spec['uid']==spec['gid']==0 and spec['links']==1,'fixed observed ordinary restoration runtime')
  row=check_version(checked_file(path,spec),spec)
  need(row['uid']==row['gid']==0 and row['links']==1,'preserved root-owned restoration runtime')
  rows[name]=row
 need(sys.executable==cfg['recovery_python']['path']and sys.version_info[:2]==(3,14),'same explicitly pinned recovery interpreter')
 same_checked_descriptor(os.stat('/proc/self/exe'),rows['recovery_python'],'loaded recovery interpreter is the pinned regular executable')
 return rows
def check_decoder_policy(cfg):
 p=cfg['decoder_policy']
 need(p==dict(argv=['/usr/bin/zstd','--decompress','--stdout','--no-progress','--memory=8388608','-'],
  child_environment={'LANG':'C','LC_ALL':'C'},window_memory_limit_bytes=8388608,
  pipe_read_bytes_max=65536,stderr_bytes_max=65536,child_timeout_seconds=300,
  tar_header_bytes=512,tar_metadata_header_bytes_max=65536,tar_longname_bytes_max=4096,
  tar_metadata_headers_max=8,total_uncompressed_bytes_max=1029575432,tarfile_mode='r|',
  raw_tar_header_validation_precedes_tarfile_header_parse=True,frame_format_prefix_hex='28b52ffd',
  child_processes=1,executable_opened_and_checked_before_exec=True,complete_archive_input_fd_only=True,
  no_optional_python_zstd_module=True),'complete fixed decoder command and resource policy')
 need(p['total_uncompressed_bytes_max']==cfg['archive_uncompressed_stream_bytes_max'],'one stream bound before every tar header')
 return p
class BoundedZstdDecoder:
 def __init__(self,stream,archive_row,decoder_row,policy):
  self.stream=stream;self.archive_row=archive_row;self.decoder_row=decoder_row;self.policy=policy
  self.pending=bytearray();self.stderr=bytearray();self.stderr_overflow=b'';self.total=0
  self.stdout_eof=False;self.stderr_eof=False;self.limit_exceeded=False;self.timed_out=False
  self.closed=False;self.returncode=None;self.started=time.monotonic();self.digest=hashlib.sha256()
  self.process=None;self.selector=selectors.DefaultSelector();self.exec_fd_identity=None
  fd=os.open(decoder_row['path'],os.O_RDONLY|os.O_NOFOLLOW)
  try:
   same_checked_descriptor(os.fstat(fd),decoder_row,'exact opened zstd executable before exec')
   self.exec_fd_identity=dict(decoder_row)
   self.process=subprocess.Popen(policy['argv'],executable='/proc/self/fd/'+str(fd),
    stdin=stream,stdout=subprocess.PIPE,stderr=subprocess.PIPE,bufsize=0,
    close_fds=True,pass_fds=(fd,),cwd=str(B),env=policy['child_environment'])
  except BaseException:
   self.selector.close();raise
  finally:os.close(fd)
  try:
   for channel,pipe in(('stdout',self.process.stdout),('stderr',self.process.stderr)):
    os.set_blocking(pipe.fileno(),False);self.selector.register(pipe,selectors.EVENT_READ,channel)
  except BaseException:
   self.close();raise
 def _pump(self):
  need(self.process is not None,'one owned decoder child')
  if not self.selector.get_map():return
  if time.monotonic()-self.started>=self.policy['child_timeout_seconds']:
   self.timed_out=True;raise TimeoutError('fixed zstd child exceeded300seconds')
  for key,_ in self.selector.select(timeout=1):
   channel=key.data
   allowance=self.policy['pipe_read_bytes_max']
   if channel=='stderr':allowance=min(allowance,self.policy['stderr_bytes_max']-len(self.stderr)+1)
   try:block=os.read(key.fileobj.fileno(),allowance)
   except BlockingIOError:continue
   if not block:
    self.selector.unregister(key.fileobj)
    if channel=='stdout':self.stdout_eof=True
    else:self.stderr_eof=True
    continue
   if channel=='stderr':
    remaining=self.policy['stderr_bytes_max']-len(self.stderr)
    self.stderr.extend(block[:remaining]);self.stderr_overflow=block[remaining:]
    need(not self.stderr_overflow,'decoder stderr exceeded fixed65536-byte retention limit')
   else:
    self.total+=len(block)
    if self.total>self.policy['total_uncompressed_bytes_max']:
     self.limit_exceeded=True;raise ValueError('total zstd output cap exceeded before tarfile receives bytes')
    self.digest.update(block);self.pending.extend(block)
    need(len(self.pending)<=self.policy['pipe_read_bytes_max'],'bounded decoder pipe buffer')
 def read(self,size):
  need(type(size)is int and 0<=size<=65536,'only bounded decoder reads')
  if size==0:return b''
  while not self.pending and not self.stdout_eof:self._pump()
  if not self.pending:return b''
  raw=bytes(self.pending[:size]);del self.pending[:len(raw)];return raw
 def finish(self):
  need(self.stdout_eof and not self.pending,'all decompressed bytes consumed through bounded tar guard')
  while self.selector.get_map():self._pump()
  self.returncode=self.process.wait(timeout=10)
  need(self.returncode==0,'original zstd decoder failed: '+self.stderr.decode('utf-8','replace'))
  need(self.stderr_eof and not self.stderr_overflow and not self.limit_exceeded and not self.timed_out,'complete bounded decoder terminal streams')
  need(os.lseek(self.stream.fileno(),0,os.SEEK_CUR)==self.archive_row['bytes'],'all original compressed bytes consumed from the checked descriptor')
  return self.snapshot()
 def snapshot(self):
  return dict(argv=self.policy['argv'],child_environment=self.policy['child_environment'],
   executable=self.exec_fd_identity,pid=None if self.process is None else self.process.pid,
   returncode=self.returncode,stdout_bytes=self.total,stdout_sha256=self.digest.hexdigest(),
   stdout_eof=self.stdout_eof,stderr_bytes=len(self.stderr),stderr_hex=bytes(self.stderr).hex(),
   stderr_sha256=hashlib.sha256(self.stderr).hexdigest(),stderr_eof=self.stderr_eof,
   stderr_overflow_hex=self.stderr_overflow.hex(),output_limit_exceeded=self.limit_exceeded,
   timed_out=self.timed_out,window_memory_limit_bytes=self.policy['window_memory_limit_bytes'],
   total_uncompressed_bytes_max=self.policy['total_uncompressed_bytes_max'],
   input_descriptor_bytes=self.archive_row['bytes'],same_opened_executable=True)
 def close(self):
  if self.closed:return
  self.closed=True
  if self.process is not None:
   if self.process.poll()is None:self.process.kill()
   self.returncode=self.process.wait(timeout=10)
   for pipe in(self.process.stdout,self.process.stderr):
    if pipe is not None:pipe.close()
  self.selector.close()
class BoundedTarHeaders:
 def __init__(self,decoder,policy):
  self.decoder=decoder;self.policy=policy;self.pending=bytearray();self.eof=False;self.returned=0
  self.regular=0;self.metadata_headers=0;self.zero_tail_bytes=0;self.raw_headers=[]
  self.iterator=self._pieces()
 def _exact(self,size,allow_eof=False):
  need(type(size)is int and 0<=size<=65536,'bounded raw tar header/body read')
  value=bytearray()
  while len(value)<size:
   block=self.decoder.read(size-len(value))
   if not block:
    need(allow_eof and not value,'complete raw tar block before downstream parsing')
    return b''
   value.extend(block)
  return bytes(value)
 def _pax(self,body):
  pos=0;records=[]
  while pos<len(body):
   space=body.find(b' ',pos,min(len(body),pos+10))
   need(space>pos and body[pos:space].isdigit(),'bounded PAX decimal record length')
   length=int(body[pos:space]);end=pos+length
   need(space+3<=end<=len(body)and body[end-1:end]==b'\n','complete bounded PAX record')
   record=body[space+1:end-1];eq=record.find(b'=')
   need(0<eq<=64,'bounded PAX key')
   key=record[:eq].decode('ascii');value=record[eq+1:].decode('utf-8')
   need(key in{'mtime','atime','ctime','path','uid','gid','uname','gname','size'},'only ordinary bounded PAX fields; no sparse/link extensions')
   need(len(value.encode('utf-8'))<=4096,'bounded PAX value')
   if key=='path':need(value in('source-controls.json','./source-controls.json'),'only exact original PAX path')
   if key in('uid','gid','size'):
    need(len(value)<=32 and value.isascii()and value.isdecimal(),'bounded PAX integer')
    need(int(value)==(1028526856 if key=='size'else 1000),'exact original PAX identity')
   if key in('mtime','atime','ctime'):
    need(len(value)<=128 and math.isfinite(float(value)),'bounded finite PAX timestamp')
   records.append(dict(key=key,value=value));pos=end
  need(pos==len(body),'all original PAX bytes framed')
  return records
 def _pieces(self):
  while True:
   header=self._exact(512,allow_eof=True)
   need(header,'tar archive must end with two explicit zero blocks')
   if not any(header):
    second=self._exact(512);need(not any(second),'second complete tar end block')
    self.zero_tail_bytes=1024;yield header;yield second
    while True:
     tail=self.decoder.read(65536)
     if not tail:break
     need(not any(tail),'no nonzero tar suffix after the one original member')
     self.zero_tail_bytes+=len(tail);yield tail
    need(self.zero_tail_bytes%512==0 and self.regular==1,'complete aligned tar padding and exactly one regular member')
    return
   m=tarfile.TarInfo.frombuf(header,'utf-8','strict')
   need(type(m.size)is int and m.size>=0,'bounded raw tar size before tarfile stream parser')
   row=dict(name=m.name,type_hex=m.type.hex(),bytes=m.size,mode=m.mode,uid=m.uid,gid=m.gid,
    header_sha256=hashlib.sha256(header).hexdigest(),header_hex=header.hex())
   if m.type in(tarfile.XHDTYPE,tarfile.XGLTYPE,tarfile.GNUTYPE_LONGNAME):
    self.metadata_headers+=1
    need(self.metadata_headers<=self.policy['tar_metadata_headers_max'],'at most eight bounded extension headers')
    limit=self.policy['tar_longname_bytes_max']if m.type==tarfile.GNUTYPE_LONGNAME else self.policy['tar_metadata_header_bytes_max']
    need(0<m.size<=limit,'extension payload cap enforced before yielding its header to tarfile')
    body=self._exact(m.size);padding=self._exact((-m.size)%512)
    need(not any(padding),'zero original extension padding')
    if m.type==tarfile.GNUTYPE_LONGNAME:
     rawname=body.rstrip(b'\0');need(rawname in(b'source-controls.json',b'./source-controls.json'),'only exact original GNU longname')
    else:row['pax_records']=self._pax(body)
    row['metadata_hex']=body.hex();self.raw_headers.append(row)
    yield header;yield body
    if padding:yield padding
    continue
   need(m.type in(tarfile.REGTYPE,tarfile.AREGTYPE)and m.name in('source-controls.json','./source-controls.json')
    and not m.linkname and m.size==1028526856 and m.mode==0o644 and m.uid==m.gid==1000,
    'raw regular member identity verified before tarfile parses or reads it')
   self.regular+=1;need(self.regular==1,'exactly one original regular payload')
   self.raw_headers.append(row);yield header
   remaining=m.size
   while remaining:
    block=self._exact(min(65536,remaining));remaining-=len(block);yield block
   padding=self._exact((-m.size)%512);need(not any(padding),'zero original payload padding')
   if padding:yield padding
 def read(self,size):
  need(type(size)is int and size>=0,'no unbounded tar guard read')
  if size==0:return b''
  wanted=min(size,65536);value=bytearray()
  while len(value)<wanted:
   if not self.pending:
    if self.eof:break
    try:self.pending.extend(next(self.iterator))
    except StopIteration:self.eof=True;break
    need(len(self.pending)<=65536,'bounded raw tar guard buffer')
   take=min(wanted-len(value),len(self.pending));value.extend(self.pending[:take]);del self.pending[:take]
  self.returned+=len(value);return bytes(value)
 def finish(self):
  need(self.eof and not self.pending and self.regular==1 and self.metadata_headers<=8,
   'all raw tar headers, metadata, one payload and final zero padding consumed')
  need(self.returned==self.decoder.total,'every decompressed byte passed through the bounded raw header guard')
  return dict(raw_headers=self.raw_headers,regular_members=self.regular,metadata_headers=self.metadata_headers,
   zero_tail_bytes=self.zero_tail_bytes,uncompressed_stream_bytes=self.returned,
   extension_headers_bounded_before_tarfile=True)
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,'isolated unoptimized stdlib-only restoration')
 cfg_raw=sys.stdin.buffer.read(PREFLIGHT_BYTES+1)
 need(len(cfg_raw)==PREFLIGHT_BYTES and hashlib.sha256(cfg_raw).hexdigest()==PREFLIGHT_SHA,'one complete immutable restoration configuration')
 cfg=json.loads(cfg_raw)
 decoder_policy=check_decoder_policy(cfg)
 need(cfg['schema']=='heptatorch.where1524.fixed60.original-source-report-restoration.v1','only original fixed60 prerequisite restoration')
 target=Path(cfg['target']['path']);source=target.parent;out=Path(cfg['output']);stage=out/'staging'
 q=Path(cfg['qualification_directory']);old=Path(cfg['original_failed_directory'])
 need(target==B/'tensor-unified-leaf-where1524-draft-v1/source-v2/source-controls.json'
  and out==B/'where1524-fixed60-original-source-report-restoration-after16d87-v1'
  and q==B/'HeptaTorch/tools/current_runtime/tensor_where_unified1524_fixed60_qualification_v2'
  and old==B/'where1524-fixed60-native-qualification-v2','exact original source, frozen267, failed output and fresh evidence paths')
 need(cfg['target']==dict(path=str(target),bytes=1028526856,sha256='cadfff867d42a683c8c6a70dc10ed05ca154099b637af9e6ac8e008b37905176',mode=0o644,uid=1000,gid=1000),'whole original missing report identity')
 need(os.getuid()==cfg['target']['uid']and os.getgid()==cfg['target']['gid'],'original unprivileged file owner')
 for p in(source,q,old,out.parent):parent_chain(p)
 need(absent(target)and absent(out),'original report missing and new restoration output absent')
 i_spec=cfg['source_inventory'];i_path=Path(i_spec['path'])
 need(i_path==B/'where1524-fixed60-source-controls-v2/input-inventory.json'
  and i_spec['bytes']==1428292 and i_spec['sha256']=='8f712b3fbf6948ffa027ba1a70947f6b2bb065850efa1531b7d4746f53290f9e','entire original successful16a4e source ledger')
 index_before=check_version(checked_file(i_path,i_spec),i_spec)
 inv_raw=i_path.read_bytes()
 need(len(inv_raw)==i_spec['bytes']and hashlib.sha256(inv_raw).hexdigest()==i_spec['sha256'],'whole ledger read without integer conversion')
 required=json.loads(inv_raw)
 need(len(required)==cfg['required_count']==3349 and sum(r['bytes']for r in required.values())==cfg['required_bytes']==1424444357,'all3349 exact previous successful SOURCE input rows')
 for path,row in required.items():
  p=Path(path)
  need(p.is_absolute()and '..'not in p.parts and str(p)==path and set(row)=={'bytes','sha256','mode','physical_metadata'},'complete normalized original ledger row')
  need(type(row['bytes'])is int and row['bytes']>=0 and type(row['mode'])is int and row['mode']in(0o400,0o500,0o600,0o644)
   and type(row['sha256'])is str and len(row['sha256'])==64 and set(row['sha256'])<=set('0123456789abcdef'),'original extent/mode/SHA schema')
  m=row['physical_metadata']
  need(type(m)is list and len(m)==7 and all(type(x)is int and x>=0 for x in m)
   and m[2]==row['bytes']and stat.S_ISREG(m[3])and stat.S_IMODE(m[3])==row['mode']and m[6]==1,'all seven original historical metadata fields retained losslessly')
  need(not p.is_relative_to(out),'unique restoration output outside all3349 original inputs')
 need(all(required[str(target)][k]==cfg['target'][k]for k in('bytes','sha256','mode')),'restore only the one original ledger member')
 q_files={p:r for p,r in required.items()if Path(p).is_relative_to(q)}
 need(len(q_files)==cfg['qualification_file_count']==267,'all267 production sources remain required')
 contract_spec=cfg['qualification_contract'];contract_path=Path(contract_spec['path'])
 need(contract_path==q/'source-contract.json'and all(q_files[str(contract_path)][k]==contract_spec[k]for k in('bytes','sha256','mode')),'same complete frozen267 contract')
 old_spec=cfg['original_failure']
 need(Path(old_spec['path'])==old/'failure.json'and old_spec['bytes']==1776
  and old_spec['sha256']=='786c67ade058cb9c854200d2507c469a311238ac98e26d2b76c328cc6c52c034','original16d87 failure record')
 old_before=check_version(checked_file(old_spec['path'],old_spec),old_spec);old_dir=entry_snapshot(old)
 need(set(old_dir['children'])=={'failure.json'},'original failed native produced only the retained failure file')
 source_before=entry_snapshot(source)
 need(target.name not in source_before['children'],'no target replacement')
 a_spec=cfg['archive'];a_path=Path(a_spec['path'])
 need(a_path==source/'source-controls.json.tar.zst'and a_spec['bytes']==95349093
  and a_spec['sha256']=='761ff4a0b9092fb8e3e0fdb4ffb3f1b15290932e8ec0f488d906f6d7b897a85c'
  and a_spec['mode']==0o600,'one original compressed archive')
 archive_before=check_version(checked_file(a_path,a_spec),a_spec)
 need(archive_before['uid']==1000 and archive_before['gid']==1000,'unchanged original archive owner')
 need(cfg['archive_member_policy']==dict(allowed_original_names=['source-controls.json','./source-controls.json'],
  canonical_name='source-controls.json',logical_members=1,regular_files=1,directories=0,links=0,allow_special_files=False,
  member_name_observed_before_execution=False),'exact conditional single-file policy; unobserved header not claimed as fact')
 need(cfg['archive_uncompressed_stream_bytes_max']==1028526856+1048576
  and cfg['minimum_free_bytes']==1028526856+64*1024*1024
  and cfg['maximum_receipt_bytes']==32*1024*1024,'bounded extraction and evidence budget')
 fs=os.statvfs(out.parent);free=fs.f_bavail*fs.f_frsize
 need(free>=cfg['minimum_free_bytes'],'space for one1028526856-byte staged file and64MiB margin')
 need(source_before['directory']['device']==out.parent.lstat().st_dev==archive_before['device'],'same filesystem for one atomic file rename')
 out.mkdir(mode=0o700);stage.mkdir(mode=0o700);RUN.update(out=out,published=False)
 receipt_total=0;receipts={}
 def receipt(name,value):
  nonlocal receipt_total
  need(PurePosixPath(name).parts==(name,)and name not in receipts,'unique fixed receipt basename')
  raw=value if isinstance(value,bytes)else encode(value)
  need(receipt_total+len(raw)<=cfg['maximum_receipt_bytes'],'bounded complete restoration receipts')
  row=put(out/name,raw);need(row['mode']==0o600,'new receipt mode0600')
  receipt_total+=len(raw);receipts[name]=row;return row
 receipt('frozen-config.json',cfg_raw)
 before=census_required(required);before_receipt=receipt('complete-required-before.json',before)
 need(not before['failures']and{r['path']for r in before['missing']}=={str(target)}
  and set(before['present'])==set(required)-{str(target)},'all other3348 inputs present and exact; missing/mismatches recorded before publication')
 py_spec=cfg['native_python']
 need(py_spec['path']==str(B/'native-activation-oracle-v1/python-base/bin/python3.12')and py_spec['bytes']==31062600
  and py_spec['sha256']=='4a1fe4df3f608f79f79d2f18693ba4440eca4998cf9806b480e48c84a6fc5b6d'and py_spec['mode']==0o755
  and py_spec['path']not in required,'one explicit original native launcher outside the3349 SOURCE ledger')
 native_python_before=check_version(checked_file(py_spec['path'],py_spec),py_spec)
 runtime_before=checked_restoration_runtime(cfg)
 receipt('restoration-runtime-before.json',dict(files=runtime_before,python_version=sys.version,decoder_policy=decoder_policy))
 q_before=complete_source_tree(q,q_files)
 contract_raw=contract_path.read_bytes()
 need(len(contract_raw)==contract_spec['bytes']and hashlib.sha256(contract_raw).hexdigest()==contract_spec['sha256'],'whole original qualification contract')
 contract=json.loads(contract_raw)
 need(set(contract['local_inputs'])|{'source-contract.json'}=={Path(p).relative_to(q).as_posix()for p in q_files},'exact267-source contract census')
 for name,row in contract['local_inputs'].items():
  need(all(row[k]==q_files[str(q/name)][k]for k in('bytes','sha256','mode')),'each frozen267 source pin remains exact')
 receipt('preserved-directory-before.json',dict(source=source_before,qualification=q_before,old_failure=old_dir))
 libc=ctypes.CDLL(None,use_errno=True);rename=libc.renameat2
 rename.argtypes=(ctypes.c_int,ctypes.c_char_p,ctypes.c_int,ctypes.c_char_p,ctypes.c_uint);rename.restype=ctypes.c_int
 staged_path=stage/'source-controls.json';members=[];seen=set();decompressed_bytes=0
 fd=os.open(a_path,os.O_RDONLY|os.O_NOFOLLOW)
 with os.fdopen(fd,'rb')as stream:
  stable_archive_stat(os.fstat(stream.fileno()),archive_before)
  need(os.pread(stream.fileno(),4,0)==bytes.fromhex('28b52ffd')and os.lseek(stream.fileno(),0,os.SEEK_CUR)==0,'fixed zstd frame magic and complete original descriptor at byte zero')
  decoder=BoundedZstdDecoder(stream,archive_before,runtime_before['zstd_decoder'],decoder_policy)
  guard=BoundedTarHeaders(decoder,decoder_policy)
  try:
   with tarfile.open(fileobj=guard,mode='r|',bufsize=65536)as tar:
    for m in tar:
     rawname=m.name
     need(not members and rawname in cfg['archive_member_policy']['allowed_original_names'],'only one explicitly named logical archive member')
     n=rawname[2:]if rawname.startswith('./')else rawname
     need(n=='source-controls.json'and PurePosixPath(n).parts==(n,)and n not in seen,'one safe exact archive basename');seen.add(n)
     need(m.isfile()and not m.islnk()and not m.issym()and not m.linkname
      and m.size==1028526856 and m.mode==0o644 and m.uid==1000 and m.gid==1000,'original regular member type/extent/mode/owner; no links or special entries')
     payload=tar.extractfile(m);need(payload is not None,'complete regular member stream')
     outfd=os.open(staged_path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
     digest=hashlib.sha256();size=0
     try:
      with os.fdopen(outfd,'wb')as destination:
       while True:
        block=payload.read(1024*1024)
        if not block:break
        size+=len(block);need(size<=1028526856,'bounded single staged payload')
        digest.update(block);destination.write(block)
       need(size==1028526856 and digest.hexdigest()==cfg['target']['sha256'],'every original payload byte restored, no regeneration')
       os.fchmod(destination.fileno(),0o644);destination.flush();os.fsync(destination.fileno())
     finally:payload.close()
     members.append(dict(original_name=rawname,canonical_name=n,type_hex=m.type.hex(),kind='regular',bytes=size,
      sha256=digest.hexdigest(),mode=m.mode,uid=m.uid,gid=m.gid,linkname=m.linkname,pax_headers=dict(m.pax_headers),
      archive_mtime_representation=repr(m.mtime)))
    need(len(members)==1 and seen=={'source-controls.json'},'complete one-member archive census')
    decompressed_bytes=tar.fileobj.tell()
    need(decompressed_bytes<=cfg['archive_uncompressed_stream_bytes_max'],'bounded tar structure')
    while True:
     tail=tar.fileobj.read(65536)
     if not tail:break
     decompressed_bytes+=len(tail)
     need(decompressed_bytes<=cfg['archive_uncompressed_stream_bytes_max']and not any(tail),'only bounded zero tar padding after complete logical archive')
   raw_tar_result=guard.finish();decoder_result=decoder.finish()
   need(decompressed_bytes==raw_tar_result['uncompressed_stream_bytes']==decoder_result['stdout_bytes'],'same complete bounded tar stream in all three readers')
  finally:
   try:decoder.close()
   finally:RUN['decoder_result']=decoder.snapshot()
  stable_archive_stat(os.fstat(stream.fileno()),archive_before);stable_archive_stat(a_path.lstat(),archive_before)
 receipt('decoder-and-raw-tar.json',dict(decoder=decoder_result,raw_tar=raw_tar_result))
 need(set(p.name for p in stage.iterdir())=={'source-controls.json'},'only original selected file staged')
 staged=checked_file(staged_path,cfg['target'])
 need(staged['uid']==1000 and staged['gid']==1000 and staged['device']==archive_before['device'],'original staged owner and same filesystem')
 receipt('complete-archive-member.json',dict(archive=archive_before,members=members,
  logical_members=1,regular_files=1,uncompressed_stream_bytes=decompressed_bytes,all_payload_bytes_verified=True))
 mid=census_required(required);receipt('complete-required-before-publication.json',mid)
 need(not mid['failures']and{r['path']for r in mid['missing']}=={str(target)}
  and mid['present']==before['present'],'all3348 existing dependencies unchanged before atomic publication')
 need(entry_snapshot(source)==source_before and complete_source_tree(q,q_files)==q_before and entry_snapshot(old)==old_dir,'all original source/qualification/old-failure directories unchanged before publication')
 need(check_version(checked_file(old_spec['path'],old_spec),old_spec)==old_before
  and check_version(checked_file(a_path,a_spec),a_spec)==archive_before
  and check_version(checked_file(i_path,i_spec),i_spec)==index_before
  and check_version(checked_file(py_spec['path'],py_spec),py_spec)==native_python_before,'original failure, complete ledger, archive and native launcher unchanged')
 need(checked_restoration_runtime(cfg)==runtime_before,'same complete recovery interpreter and decoder before publication')
 need(absent(target),'original report still absent; no replacement')
 stagefd=os.open(stage,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW);targetfd=os.open(source,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
 try:
  need(signature(os.fstat(targetfd))==signature(source.lstat())
   and directory_row(source)==source_before['directory'],'one frozen original source directory descriptor')
  need(os.fstat(stagefd).st_dev==os.fstat(targetfd).st_dev,'same filesystem atomic publication')
  ctypes.set_errno(0)
  rc=rename(stagefd,b'source-controls.json',targetfd,b'source-controls.json',1)
  need(rc==0,'single RENAME_NOREPLACE errno='+str(ctypes.get_errno()))
  RUN['published']=True;os.fsync(targetfd);os.fsync(stagefd)
 finally:os.close(targetfd);os.close(stagefd)
 final=checked_file(target,cfg['target']);same_renamed_file(staged,final)
 publication=receipt('publication.json',dict(staged=staged,published=final,
  same_inode_preserved=True,only_rename_ctime_may_change=True,atomic_no_replace=True))
 need(not list(stage.iterdir()),'staged file moved exactly once')
 source_after=entry_snapshot(source)
 need(set(source_after['children'])==set(source_before['children'])|{'source-controls.json'}
  and{n:r for n,r in source_after['children'].items()if n!='source-controls.json'}==source_before['children'],'all original siblings including archive untouched, exactly one file added')
 compare_directories({str(source):source_before['directory']},{str(source):source_after['directory']},source,True)
 need(complete_source_tree(q,q_files)==q_before and entry_snapshot(old)==old_dir,'original267 source and failed native directories untouched')
 after=census_required(required);after_receipt=receipt('complete-required-after.json',after)
 need(not after['missing']and not after['failures']and set(after['present'])==set(required),'all3349 original inputs now present and exact')
 need({p:after['present'][p]for p in before['present']}==before['present'],'all3348 pre-existing full identities unchanged')
 need(after['present'][str(target)]==final,'restored same inode remains exact after complete preflight')
 need(check_version(checked_file(old_spec['path'],old_spec),old_spec)==old_before
  and check_version(checked_file(a_path,a_spec),a_spec)==archive_before
  and check_version(checked_file(i_path,i_spec),i_spec)==index_before
  and check_version(checked_file(py_spec['path'],py_spec),py_spec)==native_python_before,'original failure/ledger/archive/launcher unchanged after full restoration')
 need(checked_restoration_runtime(cfg)==runtime_before,'same complete recovery interpreter and decoder after full restoration')
 receipt('preserved-directory-after.json',dict(source=source_after,qualification=complete_source_tree(q,q_files),old_failure=entry_snapshot(old)))
 restored=receipt('restored-original-report.json',final)
 result=dict(schema='heptatorch.where1524.fixed60.original-source-report-restoration-result.v1',
  status='PASS_ONLY_ORIGINAL_REPORT_RESTORED_AND_ALL3349_PREREQUISITES_RECHECKED',
  required_files=3349,required_bytes=1424444357,unchanged_existing_required_files=3348,
  restored_files=1,restored_bytes=1028526856,production_source_files_unchanged=267,
  archive_preserved=True,archive_logical_members=1,archive_regular_files=1,
  archive_full_sha256=archive_before['sha256'],all_archive_payload_bytes_verified=True,
  original_source_inventory=index_before,original_failed16d87=old_before,native_python=native_python_before,extra_launcher_files=1,
  preserved_before=before_receipt,preserved_after=after_receipt,restored=restored,publication=publication,
  original_directory_only_size_mtime_ctime_changed=True,all_other_directory_entries_unchanged=True,
  new_inode_not_misrepresented_as_historical_inode=True,same_staged_inode_retained=True,
  free_bytes_before=free,staged_payload_peak_bytes=1028526856,uncompressed_stream_bytes=decompressed_bytes,
  receipt_bytes_before_report=receipt_total,restoration_runtime=runtime_before,decoder=decoder_result,
  decoder_child_processes=1,tar_extension_headers_checked_before_stream_parser=True,
  Torch_executed=False,Tensor_executed=False,compiler_executed=False,SOURCE_controls_executed=False,
  original_report_regenerated=False,old_native_job_replayed=False,new_native_job_started=False)
 report=receipt('report.json',result)
 print(json.dumps(dict(result=result,report=report),sort_keys=True),flush=True)
if __name__=='__main__':
 try:main()
 except BaseException:
  detail=dict(schema='heptatorch.where1524.fixed60.original-source-report-restoration-failure.v1',
   status='FAILED_RESTORATION_PRESERVE_PARTIAL_STATE',published_original_target=RUN.get('published',False),
   traceback=traceback.format_exc(),decoder_original_result=RUN.get('decoder_result'),automatic_retry=False,old_native_job_replayed=False)
  try:
   if 'out'in RUN:put(RUN['out']/'restoration-failure.json',encode(detail))
  except BaseException:print(traceback.format_exc(),file=sys.stderr,flush=True)
  raise
