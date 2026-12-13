from pathlib import Path,PurePosixPath
import ctypes,errno,hashlib,json,os,posixpath,stat,subprocess,sys,tarfile,traceback
B=Path('/home/qq/heptatorch-work/20261209-4aeb/isolated-original35-1009-v1')
A=B/'oracle.tar.zst'
I=Path('/home/qq/heptatorch-work/20261210-96be4b2d/wide-data-alias-fixed3-original-execution-prerequisites-after14b3f-v1/original-pool-member-index.json')
TARGET=B/'oracle'
OUT=Path('/home/qq/heptatorch-work/20261210-96be4b2d/wide-data-alias-fixed3-original-pool-restoration-after14b3f-v1')
STAGE=OUT/'staging'
NAME='oracle'
ARCHIVE_SHA='550a5914e4c442014670948322b0a300c85c1bb20c40365ce997f33c86fa2981'
INDEX_SHA='9f983b9322ad9b1c839d4e22bee2452fa8b73b3bea87e7467172a3248aba2f5a'
WATCH={}
PUBLISHED=False
CREATED_OUTPUT=False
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
def read_exact(path,pin):
 path=Path(path)
 need(path.is_absolute()and str(path)==posixpath.normpath(str(path)), 'fixed absolute input')
 for parent in reversed(path.parents):need(stat.S_ISDIR(parent.lstat().st_mode),'ordinary original input ancestor')
 before=path.lstat()
 need(stat.S_ISREG(before.st_mode)and before.st_nlink==1 and before.st_size==pin['bytes']and stat.S_IMODE(before.st_mode)==pin['mode'],'complete pinned input metadata '+str(path))
 need(0<=before.st_size<=32*1024*1024,'bounded full input capture')
 if 'version'in pin:need(':'.join(str(x)for x in(before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_ctime_ns))==pin['version'],'original observed file version '+str(path))
 fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
 with os.fdopen(fd,'rb')as stream:
  need(signature(os.fstat(stream.fileno()))==signature(before),'same pinned input descriptor')
  raw=stream.read(before.st_size+1)
  need(signature(os.fstat(stream.fileno()))==signature(before)==signature(path.lstat()),'whole input stable during read')
 need(len(raw)==pin['bytes']and hashlib.sha256(raw).hexdigest()==pin['sha256'],'whole pinned input bytes '+str(path))
 observation=dict(pin=pin,signature=[str(x)for x in signature(before)])
 need(str(path)not in WATCH or WATCH[str(path)]==observation,'all original evidence remains unchanged')
 WATCH[str(path)]=observation
 return raw

def actual_inspection(config,report):
 raw=config['actual14d17_authority_text'].encode()
 need(len(raw)==120555 and hashlib.sha256(raw).hexdigest()=='23f5e028b7a18ae404aab2eecf9ec9c24152d04aee13436264698c61b8365f17','complete original actual14d17 authority')
 whole=json.loads(raw)
 def payload(sdk):
  need(not sdk.get('isError',False),'positive original SDK')
  rows=[r['text']for r in sdk['content']if r['type']=='text'];need(len(rows)==1,'one complete original SDK text');return json.loads(rows[0])
 launch=payload(whole['launch_SDK']);terminal=payload(whole['terminal_SDK']);page=payload(whole['output_SDK'])
 job='1a2710f585c-10ced-14d17'
 need(whole['job_id']==launch['job']['id']==terminal['job_id']==page['job_id']==job and launch['reused']is False,'same original unique inspection job')
 request=whole['exact_request'];canonical=json.dumps(request,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
 need(hashlib.sha256(canonical).hexdigest()=='c69039138d0cfbe6c274f8f0445829a07d1410461884e1a19202e9bc72427f50','full original approved inspection request')
 need(launch['job']['request_digest']==whole['request_digest']=='bd0e9b786c9fdbe96257be312b31e928930a10d0f11ea6c21558eae28b7bf4f3','original launch request digest')
 need(launch['job']['args']==request['args']and launch['job']['cwd']==request['cwd']and launch['job']['executable']==request['executable']and launch['job']['env_keys']==[],'actual original argv and environment')
 need(terminal['state']=='succeeded'and terminal['exit_code']==0 and not terminal['cancelled']and not terminal['timed_out']and terminal['output_complete']and terminal['output_durable'],'complete original inspection terminal')
 for name,size in(('stdout',4968),('stderr',0)):
  stream=page[name];data=stream['text'].encode()
  need(stream['offset']==0 and stream['next_offset']==stream['size']==len(data)==size and stream['eof']and bytes.fromhex(stream['bytes_hex'])==data,'whole original dual stream')
  need(terminal['log_bytes'][name]['seen']==terminal['log_bytes'][name]['stored']==size and not terminal['log_truncated'][name]and terminal['log_synced'][name]and terminal['log_errors'][name]is None,'original durable stream accounting')
 emitted=json.loads(page['stdout']['text'])
 need(emitted['report']==report and emitted['report_receipt']==config['inputs']['report']['pin_without_version'],'actual stdout equals full physical report')
 return whole

def preparation_inputs():
 raw=sys.stdin.buffer.read(1024*1024+1)
 need(len(raw)<=1024*1024 and hashlib.sha256(raw).hexdigest()==EXPECTED_CONFIG_SHA256,'exact restoration configuration')
 config=json.loads(raw);need(config['schema']=='heptatorch.fixed3-original-pool-restoration-after14b3f.v1','fixed restoration schema')
 source=config['inputs']['inspection_controller'];body=read_exact(source['path'],source['pin'])
 module=dict(__name__='_nativeops_complete_readonly_basis',__file__=source['path'])
 exec(compile(body,source['path'],'exec',dont_inherit=True,optimize=0),module)
 inputs={}
 for label,item in config['inputs'].items():
  if label=='inspection_controller':continue
  data=read_exact(item['path'],item['pin']);inputs[label]=json.loads(data)
 report=inputs['report'];actual_inspection(config,report)
 need(report['status']=='COMPLETE_READONLY_PREREQUISITE_INSPECTION'and report['basis_errors']=={}and report['original_pool_archive_whole_index_reconstructed']is True,'actual complete original inspection and archive')
 need(report['current_pool_counts']=={'missing':25026}and report['current_pool_extra_entries']==0 and report['current_pool_root_status']=='missing','only whole original absent pool')
 need(report['fixed_inputs']==37 and report['fixed_counts']=={'matching':28,'missing':9}and report['current_shared_counts']=={'matching':12567},'all actual fixed prerequisites')
 need(report['shared179_complete_physical_identity_retained']and report['two_complete_pool_base_censuses_identical']and report['two_complete_shared_censuses_identical']and report['all_fixed_original_input_observations_unchanged'],'complete original observations remained stable')
 expected_roles={'inspection_controller','inspection_config','report','fixed_input_census','current_pool_census','current_base_census','current_shared_census','execution_prerequisites','official_anchor'}
 need(set(config['inputs'])==expected_roles,'all independently declared evidence roles')
 for role,label in(('inspection_controller','controller'),('inspection_config','config'),('fixed_input_census','fixed_input_census'),('current_pool_census','current_pool_census'),('current_base_census','current_base_census'),('current_shared_census','current_shared_census'),('execution_prerequisites','execution_prerequisites')):
  item=config['inputs'][role];p=report['outputs'][label]
  need(item['path']==p['path']and all(item['pin'][k]==p[k]for k in('bytes','sha256','mode')),'all physical evidence bound to original report '+role)
 need(str(I)==report['outputs']['original_pool_index']['path']and report['outputs']['original_pool_index']['bytes']==10166923 and report['outputs']['original_pool_index']['sha256']==INDEX_SHA,'exact actual complete member index')
 need(config['output']==str(OUT)and config['target']==str(TARGET)and config['archive']==str(A),'only declared restoration paths')
 return config,module,inputs,raw

def validate_current_prerequisites(config,module,inputs,byname):
 original=inputs['inspection_config'];fixed=inputs['fixed_input_census'];base=inputs['current_base_census'];pool=inputs['current_pool_census'];shared=inputs['current_shared_census'];execution=inputs['execution_prerequisites']
 need(len(original['fixed_inputs'])==len(fixed)==37 and set(fixed)==set(original['fixed_inputs']),'all original37 fixed roles')
 labels={'custody:python.bin','custody:torch-INSTALLER','custody:torch-METADATA','custody:torch-RECORD','custody:torch-WHEEL','custody:torch-direct_url.json','custody:torch-extension.bin','custody:torch-init.py','custody:torch-version.py'}
 need({label for label,row in fixed.items()if row['status']=='missing'}==labels and all(row['status']in('matching','missing')for row in fixed.values()),'only exact nine known pool dependencies missing')
 for label,item in original['fixed_inputs'].items():
  row=module['pinned'](item['path'],item['pin'])[0];need(row==fixed[label],'complete current fixed input still equals actual14d17 '+label)
  if label in labels:
   need(row['ancestor']==str(TARGET)and item['path'].startswith(str(TARGET)+'/'),'known missing dependency lies only below original absent pool')
   name=NAME+'/'+str(Path(item['path']).relative_to(TARGET));member=byname[name]
   need(member['kind']=='regular'and all(item['pin'][key]==member[key]for key in('bytes','sha256','mode')),'every missing custody payload matches exact original archive')
 need(original['pool']==str(TARGET)and original['python_base']==str(B/'python-base')and original['strict_lock']==str(B/'strict-oracle.lock'),'original pool/base/lock paths')
 need(pool['current']['root']['status']=='missing'and pool['current']['entries']=={}and pool['comparison']['counts']=={'missing':25026}and pool['comparison']['extra_entries']=={},'complete original absent-root observation')
 need(set(pool['comparison']['rows'])==set(byname),'all25026 physical comparison rows retained')
 for name,row in pool['comparison']['rows'].items():need(row['status']=='missing'and row['actual']is None and row['expected']==byname[name]and row['coverage']=='ancestor_absent','full original member comparison '+name)
 need(module['tree'](TARGET)==pool['current'],'same complete absent original target')
 archive=pool['original_archive'];need(module['pinned'](A,original['pool_archive']['pin'])[0]==archive,'same original full archive and physical identity')
 need(base['enumeration_complete']and len(base['entries'])==4951 and base['regular_bytes']==103490508 and all(r['status']=='observed'for r in base['entries'].values()),'complete current external base observation')
 need(all(r.get('target_within_tree',True)for r in base['entries'].values()),'all current base links stay within preserved base')
 need(module['tree'](original['python_base'])==base,'whole external base bytes/types/modes/identities unchanged')
 need(execution['original_pyvenv_home_matches_base']and execution['base_interpreter_matches_original_archive']and execution['original_archive_python']==dict(bytes=31062600,sha256='4a1fe4df3f608f79f79d2f18693ba4440eca4998cf9806b480e48c84a6fc5b6d'),'original pyvenv and exact original interpreter source')
 lock=module['physical'](original['strict_lock'])[0]
 need(lock==execution['strict_lock']and lock['kind']=='regular'and lock['links']==2 and lock['bytes']==0,'preserve actual original two-link strict lock')
 _,members=module['anchor_members'](read_exact(config['inputs']['official_anchor']['path'],config['inputs']['official_anchor']['pin']))
 need(shared['counts']=={'matching':12567}and len(shared['members'])==12567 and module['installed_census'](Path(original['shared_installed']),members)==shared,'complete current12567 shared installed files retain actual identity')
 need(execution['loader']['original']=='/lib64/ld-linux-x86-64.so.2'and execution['loader']['status']=='blocked'and execution['loader']['at']=='/usr/lib64/ld-linux-x86-64.so.2','preserve original precise loader observation boundary')
 loader_roots=['/lib64','/lib','/usr/lib','/usr/lib64']
 loader=module['resolved_interpreter'](execution['loader']['original'],loader_roots)
 need(loader['status']=='observed'and loader['entity']['kind']=='regular'and loader['entity']['whole_payload_read']and loader['entity']['mode']&0o111,'complete read-only actual original ELF loader chain')
 need(os.stat(OUT.parent).st_dev==os.stat(TARGET.parent).st_dev,'staging and exact original publication on same filesystem')
 return dict(original=original,fixed=fixed,base=base,shared=shared,members=members,lock=lock,loader=loader,loader_roots=loader_roots,archive=archive,missing_labels=labels,source_input_roles=37)

def unchanged_prerequisites(module,state,published):
 original=state['original']
 for label,item in original['fixed_inputs'].items():
  row=module['pinned'](item['path'],item['pin'])[0]
  if published and label in state['missing_labels']:
   need(row['status']=='matching'and row['links']==1 and row['uid']==os.getuid()and row['gid']==os.getgid(),'restored whole original custody dependency '+label)
  else:need(row==state['fixed'][label],'all unchanged fixed original input identities '+label)
 need(module['tree'](original['python_base'])==state['base'],'complete external base remains unchanged')
 need(module['installed_census'](Path(original['shared_installed']),state['members'])==state['shared'],'whole12567 shared installed files remain unchanged')
 need(module['physical'](original['strict_lock'])[0]==state['lock'],'original two-link strict lock remains unchanged')
 need(module['resolved_interpreter']('/lib64/ld-linux-x86-64.so.2',state['loader_roots'])==state['loader'],'original loader chain/bytes unchanged')
 need(module['pinned'](A,original['pool_archive']['pin'])[0]==state['archive'],'original archive remains unchanged')
 for path in list(WATCH):read_exact(path,WATCH[path]['pin'])

def verify_published_members(rows,staged_identities):
 actual={NAME}
 for root,dirs,files in os.walk(TARGET,followlinks=False):
  for name in dirs+files:actual.add(NAME+'/'+str((Path(root)/name).relative_to(TARGET)))
 need(actual=={row['name']for row in rows},'all25026 published paths, no omissions or extras')
 records=[]
 for row in rows:
  path=TARGET.parent/row['name'];observed=path.lstat()
  need((observed.st_dev,observed.st_ino)==tuple(staged_identities[row['name']]),'same actual staged inode after no-replace publication')
  need(stat.S_IMODE(observed.st_mode)==row['mode']and observed.st_uid==row['uid']and observed.st_gid==row['gid'],'all published original mode/owner')
  record=dict(name=row['name'],kind=row['kind'],mode=stat.S_IMODE(observed.st_mode),uid=observed.st_uid,gid=observed.st_gid,links=observed.st_nlink,bytes=observed.st_size,signature=[str(x)for x in signature(observed)],same_staged_inode=True)
  if row['kind']=='regular':
   digest=sha_file(path);need(stat.S_ISREG(observed.st_mode)and observed.st_nlink==1 and observed.st_size==row['bytes']and digest==row['sha256'],'whole published original file payload');record['sha256']=digest
  elif row['kind']=='directory':need(stat.S_ISDIR(observed.st_mode),'all published ordinary directories')
  else:
   link=os.readlink(path);need(stat.S_ISLNK(observed.st_mode)and link==row['linkname'],'exact original published internal link');record['linkname']=link
  need(signature(path.lstat())==signature(observed),'each complete published member stable during verification')
  records.append(record)
 return records

def restoration_failure(exc):
 if CREATED_OUTPUT and OUT.is_dir()and not OUT.is_symlink():
  try:target_fact=dict(exists=True,signature=[str(x)for x in signature(TARGET.lstat())])
  except FileNotFoundError:target_fact=dict(exists=False)
  except OSError as observed:target_fact=dict(exists=None,error_type=type(observed).__name__,errno=observed.errno)
  body=dict(schema='heptatorch.fixed3-original-pool-restoration-failure.v1',status='FAILED',original_failed_reference_preserved=True,error_type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc(),published_by_this_controller=PUBLISHED,target_fact=target_fact,stage_retained=True,automatic_cleanup=False,automatic_retry=False,Torch_executed=False,numerical_reference_executed=False)
  put(OUT/'failure.json',encode(body))

def main():
 global PUBLISHED,CREATED_OUTPUT
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,'isolated restoration controller')
 CONFIG,BASIS,EVIDENCE,CONFIG_RAW=preparation_inputs()
 need(absent(TARGET)and absent(OUT),'only original missing directory and fresh restoration namespace')
 index_raw=read_exact(I,dict(bytes=10166923,sha256=INDEX_SHA,mode=0o600));need(len(index_raw)==10166923 and hashlib.sha256(index_raw).hexdigest()==INDEX_SHA,'complete previously inspected member index')
 index=json.loads(index_raw);rows=index['records'];byname={r['name']:r for r in rows}
 need(index['archive']==dict(path=str(A),bytes=331372203,sha256=ARCHIVE_SHA,mode=0o600),'exact inspected original archive')
 need(len(rows)==len(byname)==25026 and sum(r['kind']=='regular'for r in rows)==23005 and sum(r['kind']=='directory'for r in rows)==2020 and sum(r['kind']=='symlink'for r in rows)==1 and all(r['kind']in('regular','directory','symlink')for r in rows),'complete original census, no hardlinks or special files')
 need(sum(r['bytes']for r in rows if r['kind']=='regular')==1090372062,'complete archived regular extent')
 for r in rows:
  n=r['name'];parts=PurePosixPath(n);need(not parts.is_absolute()and '..'not in parts.parts and str(parts)==n and parts.parts[0]==NAME and '\\'not in n,'safe original member')
  need(r['uid']==os.getuid()and r['gid']==os.getgid()and r['mode']&~0o777==0,'preserve original ordinary owner and permission modes')
  for parent in parts.parents:
   if str(parent)!='.':need(str(parent)in byname and byname[str(parent)]['kind']=='directory','all parents are declared directories')
  if r['kind']=='symlink':
   link=r['linkname'];need(r['mode']==0o777 and link and not PurePosixPath(link).is_absolute()and '\\'not in link,'ordinary relative symlink')
   resolved=posixpath.normpath(posixpath.join(posixpath.dirname(n),link))
   need(resolved==r['resolved_target']and resolved in byname,'complete original internal symlink')
   seen={n};at=resolved
   while byname[at]['kind']=='symlink':
    need(at not in seen,'no original symlink cycle');seen.add(at);at=byname[at]['resolved_target'];need(at in byname,'all symlink chains internal')
 need(byname[NAME]['kind']=='directory','original root directory')
 STATE=validate_current_prerequisites(CONFIG,BASIS,EVIDENCE,byname)
 libc=ctypes.CDLL(None,use_errno=True);rename=libc.renameat2
 rename.argtypes=(ctypes.c_int,ctypes.c_char_p,ctypes.c_int,ctypes.c_char_p,ctypes.c_uint);rename.restype=ctypes.c_int
 v=os.statvfs(B);need(v.f_bavail*v.f_frsize>2*1090372062+64*1024*1024,'sufficient independent restoration capacity')
 a=A.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and a.st_size==331372203 and stat.S_IMODE(a.st_mode)==0o600 and sha_file(A)==ARCHIVE_SHA,'original archive complete before extraction')
 unchanged_prerequisites(BASIS,STATE,False)
 need(absent(TARGET)and absent(OUT),'fresh namespace before writing')
 OUT.mkdir(mode=0o700);CREATED_OUTPUT=True;STAGE.mkdir(mode=0o700)
 put(OUT/'configuration.json',CONFIG_RAW)
 put(OUT/'restoration-controller.py',CONTROLLER_SOURCE.encode())
 put(OUT/'source-prerequisites-before.json',encode(dict(fixed=STATE['fixed'],loader=STATE['loader'],lock=STATE['lock'],base_entries=4951,shared_files=12567,all_original_evidence=WATCH,only_target=str(TARGET))))
 for r in sorted((r for r in rows if r['kind']=='directory'),key=lambda r:len(PurePosixPath(r['name']).parts)):
  (STAGE/r['name']).mkdir(mode=0o700)
 seen=set()
 fd=os.open(A,os.O_RDONLY|os.O_NOFOLLOW)
 with os.fdopen(fd,'rb')as stream:
  need(signature(os.fstat(stream.fileno()))==signature(a),'same original archive descriptor')
  with tarfile.open(fileobj=stream,mode='r|*')as tar:
   for m in tar:
    rawname=m.name;name=str(PurePosixPath(rawname[2:]if rawname.startswith('./')else rawname))
    need(name in byname and name not in seen,'exact complete extraction census');seen.add(name);r=byname[name]
    kind='directory'if m.isdir()else'regular'if m.isfile()else'symlink'if m.issym()else'unsupported'
    need(rawname==r['original_name']and kind==r['kind']and m.mode==r['mode']and m.size==r['bytes']and m.uid==r['uid']and m.gid==r['gid'],'same complete original archive member metadata')
    if kind=='regular':
     source=tar.extractfile(m);p=STAGE/name;outfd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600);digest=hashlib.sha256();size=0
     with os.fdopen(outfd,'wb')as output:
      while True:
       block=source.read(1024*1024)
       if not block:break
       output.write(block);digest.update(block);size+=len(block)
     need(size==r['bytes']and digest.hexdigest()==r['sha256'],'entire original member payload')
     p.chmod(r['mode'])
    elif kind=='symlink':need(m.linkname==r['linkname'],'exact symlink text')
  need(signature(os.fstat(stream.fileno()))==signature(a)and signature(A.lstat())==signature(a),'archive unchanged during full extraction')
 need(seen==set(byname),'all original members accounted')
 for r in rows:
  if r['kind']=='symlink':os.symlink(r['linkname'],STAGE/r['name'])
 for r in sorted((r for r in rows if r['kind']=='directory'),key=lambda r:len(PurePosixPath(r['name']).parts),reverse=True):
  (STAGE/r['name']).chmod(r['mode'])
 actual={NAME}
 for root,dirs,files in os.walk(STAGE/NAME,followlinks=False):
  for name in dirs+files:actual.add(str((Path(root)/name).relative_to(STAGE)))
 need(actual==set(byname),'complete restored physical path census')
 staged_identities={}
 for r in rows:
  p=STAGE/r['name'];s=p.lstat();staged_identities[r['name']]=[s.st_dev,s.st_ino]
  need(stat.S_IMODE(s.st_mode)==r['mode']and s.st_uid==r['uid']and s.st_gid==r['gid'],'original physical mode/owner')
  if r['kind']=='regular':need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and s.st_size==r['bytes']and sha_file(p)==r['sha256'],'complete restored physical file hash')
  elif r['kind']=='directory':need(stat.S_ISDIR(s.st_mode),'restored directory type')
  else:need(stat.S_ISLNK(s.st_mode)and os.readlink(p)==r['linkname'],'restored exact internal symlink')
 unchanged_prerequisites(BASIS,STATE,False)
 need(I.read_bytes()==index_raw and signature(A.lstat())==signature(a)and absent(TARGET),'original inputs unchanged and original target still absent')
 need(rename(-100,os.fsencode(STAGE/NAME),-100,os.fsencode(TARGET),1)==0,'atomic original-path publish without replacement errno='+str(ctypes.get_errno()))
 PUBLISHED=True
 parentfd=os.open(B,os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(parentfd)
 finally:os.close(parentfd)
 python=TARGET/'bin/python';pin=byname[NAME+'/bin/python']
 need(python.stat().st_size==31062600 and sha_file(python)==pin['sha256']=='4a1fe4df3f608f79f79d2f18693ba4440eca4998cf9806b480e48c84a6fc5b6d','actual restored archive Python identity')
 startup_code='import sys,json,hashlib,zlib,ctypes,struct,ast,subprocess,pathlib,sysconfig;print(json.dumps(dict(executable=sys.executable,version=sys.version,version_info=list(sys.version_info),isolated=sys.flags.isolated,no_site=sys.flags.no_site,dont_write_bytecode=sys.dont_write_bytecode,base_prefix=sys.base_prefix,stdlib=sysconfig.get_path("stdlib"),pathlib_file=pathlib.__file__),sort_keys=True))'
 startup_argv=[str(python),'-I','-S','-B','-c',startup_code]
 run=subprocess.run(startup_argv,cwd=B,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30)
 stdout=put(OUT/'python-startup.stdout',run.stdout);stderr=put(OUT/'python-startup.stderr',run.stderr)
 need(run.returncode==0 and run.stderr==b'','actual restored Python clean startup')
 startup=json.loads(run.stdout);need(startup['version_info'][:2]==[3,12]and startup['executable']==str(python)and startup['isolated']==startup['no_site']==1 and startup['dont_write_bytecode']is True,'original Python3.12 isolated readiness')
 need(startup['version_info'][:3]==[3,12,16]and startup['base_prefix']==str(B/'python-base')and startup['stdlib']==str(B/'python-base/lib/python3.12')and startup['pathlib_file']==str(B/'python-base/lib/python3.12/pathlib.py'),'actual original interpreter uses preserved complete external base')
 published_rows=verify_published_members(rows,staged_identities)
 unchanged_prerequisites(BASIS,STATE,True)
 final_fixed={label:BASIS['pinned'](item['path'],item['pin'])[0]for label,item in STATE['original']['fixed_inputs'].items()}
 need(all(row['status']=='matching'for row in final_fixed.values()),'all37 original roles now physically matching')
 target_census=put(OUT/'restored-pool-census.json',encode(dict(schema='heptatorch.original-pool-complete-published-census.v1',target=str(TARGET),original_index_sha256=INDEX_SHA,records=published_rows,members=len(published_rows),same_staged_inodes=True)))
 preserved=put(OUT/'preserved-prerequisites.json',encode(dict(fixed=final_fixed,original_fixed=STATE['fixed'],lock=STATE['lock'],loader=STATE['loader'],external_base_current_snapshot_sha256=CONFIG['inputs']['current_base_census']['pin']['sha256'],external_base_historical_manifest_available=False,external_base_all_current_bytes_modes_links_identities_unchanged=True,shared_installed_current_snapshot_sha256=CONFIG['inputs']['current_shared_census']['pin']['sha256'],all12567_shared_bytes_modes_identities_unchanged=True,restored_custody_roles=sorted(STATE['missing_labels']),all_other_fixed_inputs_unchanged=True,original_failed_reference_preserved=True)))
 transport=BASIS['compressed_output'](OUT,target_census)
 transport_pin=put(OUT/'transport-index.json',encode(dict(schema='heptatorch.original-pool-restoration-lossless-transport.v1',members=[dict(role='restored_pool_census',**transport)])))
 inputs_pin=put(OUT/'original-input-inventory.json',encode(WATCH))
 result=dict(schema='heptatorch.fixed3-original-pool-after14b3f-restoration.v1',status='PASS_ORIGINAL_POOL_RESTORED_COMPLETE_PREREQUISITES',target=str(TARGET),archive_sha256=ARCHIVE_SHA,member_index_sha256=INDEX_SHA,members=25026,regular_files=23005,directories=2020,internal_symlinks=1,regular_bytes=1090372062,all_original_archive_paths_bytes_modes_owners_links_verified=True,no_existing_target_replaced=True,original_archive_unchanged=True,restored_file_inodes_are_new=True,old_failed_jobs_preserved=True,original_inspection_job_id='1a26ed8367c-10ced-12eea',original_inspection_status='launch_unknown',independent_inspection_job_id='1a2710f585c-10ced-14d17',python=dict(path=str(python),bytes=pin['bytes'],sha256=pin['sha256'],mode=pin['mode']),startup=dict(argv=startup_argv,exit_code=run.returncode,stdout=stdout,stderr=stderr,observed=startup),numerical_qualification_reexecuted=False,Torch_executed=False,HIA_native_executed=False)
 result.update(failed_reference_job_id='1a270e9a214-10ced-14b3f',failed_reference_exit_code=127,source_roles=37,unique_source_paths=35,all15_original_custody_inputs_present=True,all_six_frozen_source_files_unchanged=True,strict_lock_links_preserved=2,shared_installed_files_unchanged=12567,external_base_entries_preserved=4951,external_base_regular_bytes_preserved=103490508,external_base_historical_identity_not_invented=True,only_original_oracle_root_restored=True,published_inodes_equal_staged=True,restored_pool_census=target_census,preserved_prerequisites=preserved,transport_index=transport_pin,original_input_inventory=inputs_pin,reference_request_replayed=False,reference_qualification_advanced=False)
 receipt=put(OUT/'report.json',encode(result));print(json.dumps(dict(report=receipt,result=result),sort_keys=True),flush=True)

if __name__=='__main__':
 try:main()
 except BaseException as exc:
  restoration_failure(exc)
  raise
