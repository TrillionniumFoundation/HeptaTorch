#!/usr/bin/env python3
"""Exact complete Scalar observations under one observed aggregate CI resource group."""
import argparse,ast,base64,ctypes,hashlib,importlib.util,io,json,os,shutil,signal,stat,struct,subprocess,sys,time,traceback,zipfile
from pathlib import Path,PurePosixPath
INPUTS={"ALL75_ASSETS.json":{"bytes":2635411,"sha256":"add5ef9642a69bb57cdccc16b1fc33910bab40fe21aae0ac801a5854c17b6e70"},"REFERENCE_PAGES.json":{"bytes":465433,"sha256":"c8f0f7189ab4a3e483ba001f2250523cb873188e758a363179d491dbd85171fa"},"ORIGINAL_CI_CONTROLLER.py":{"bytes":66111,"sha256":"cbfc04d73c0c611b51283d0667b6819f3de5a8813cff4cd00dceed35a727b29f"},"SCALAR_NATIVE_OBSERVER_BASIS.py":{"bytes":12482,"sha256":"544a1f85803ece01dc940fd8074b93c36557dfc99643e579119f9a35cda67d2b"},"OBSERVE_COMPLETE_SCALAR_LIVE_FAMILIES_V3.py":{"bytes":21678,"sha256":"74c4603b4c9cf55348992175fcb4fe94b3315950325c06bf7fa1941e51b84b2b"},"SCALAR_COMPLETE_ORIGINAL_POPULATION_V2.py":{"bytes":4613,"sha256":"f9414f008ac4699c9e88e451c16e58140d8b5395c82a59e799ecf8c5eac54eee"},"SCALAR_LIVE_FAMILY_ORIGINAL_OVERLAY.py":{"bytes":16409,"sha256":"200f2eee0bc02b685033ae348dd21332149be40f4082967c7b58e2a24577bd54"},"RUN_COMPLETE_SCALAR_LIVE_FAMILIES.py":{"bytes":8049,"sha256":"2a5a42e46259f51c5e33cc10b06052c6d8a3625ff963d0f9dd1a078532ef7a03"}}
NATIVE={'bytes':16769024,'sha256':'f16eca064f79e3a2cbb06361e2b08e77d5ab755cda1f448bcf1d6f31fed085ea'}
SOURCE={'bytes':15710801,'sha256':'647d8692ce816fc8dba2bb034b53ee0387850ac30bb86c25db75dabe2c270451'}
REFERENCE={'bytes':298778,'sha256':'e285474943c16cc5b2bbceb9f6cc56e9910276b4396237299cb858bdaf1a5182'}
CASES={'bytes':2530473,'sha256':'161cb5635cbe3bd4678b8ea49e63edbbca40b58d07205853f47b4f061eb87eea'}
INDEXES={'original-observer':{'bytes':2285,'sha256':'af0020952028e89c1c0a0940cc5570c53dcf054a3fce0779c35d72328d48032b'},'owner-root':{'bytes':3773,'sha256':'8607f8e365f7fae7508400256043cc6eb0cf681c16cb79d542d146a34c241a21'}}
OLD_STAGE_REGEX='(?:toolchain|native|source|machine|api112|copy112|fixed208|sgd-lifecycle|original3043-matching|original3043-canonical)'
NEW_STAGE_REGEX='(?:toolchain|native|source|machine|api112|copy112|fixed208|sgd-lifecycle|original3043-matching|original3043-canonical|scalar-runtime)'
INNER=1500
OUTER=1800
MEMORY=4294967296
SPACE_BEFORE=16*1024*1024
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def parse(raw):
 def pairs(xs):
  d={}
  for k,v in xs:need(k not in d,'duplicate JSON key');d[k]=v
  return d
 def bad(x):raise ValueError('nonfinite JSON '+x)
 return json.loads(raw,object_pairs_hook=pairs,parse_constant=bad)
def enc(value):return (json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def physical(path):
 p=Path(os.path.abspath(path));need(not any(x.is_symlink()for x in(p,*p.parents)),'ordinary nonsymlink complete input')
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC|os.O_NONBLOCK)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,'one ordinary physical file');blocks=[]
  while True:
   b=os.read(fd,65536)
   if not b:break
   blocks.append(b)
  raw=b''.join(blocks);z=os.fstat(fd);v=lambda s:[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
  need(v(a)==v(z)==v(p.lstat())and len(raw)==a.st_size,'whole physical file stable through EOF')
  return raw,{'path':str(p),**pin(raw),'version':v(z)}
 finally:os.close(fd)
def put(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb')as f:need(f.write(raw)==len(raw),'whole create-only write');f.flush();os.fsync(f.fileno())
 got,row=physical(path);need(got==raw,'whole physical write readback');return row
def dump(path,value):return put(path,enc(value))
def checked(path,wanted):
 raw,row=physical(path);need(pin(raw)==wanted,'complete fixed input '+str(path));return raw,row
def load(path,name):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);sys.modules[name]=m;s.loader.exec_module(m);return m
def containing(relative):
 p=PurePosixPath(relative);need(not p.is_absolute()and str(p)==relative and p.parts and '..'not in p.parts,'contained exact relative path');return p
def resource_module(prepared):
 original,row=checked(prepared/'basis/ORIGINAL_CI_CONTROLLER.py',INPUTS['ORIGINAL_CI_CONTROLLER.py'])
 before=original.decode();need(before.count(OLD_STAGE_REGEX)==1,'one entire original resource selector site')
 after=before.replace(OLD_STAGE_REGEX,NEW_STAGE_REGEX);need(after.count(NEW_STAGE_REGEX)==1 and after.replace(NEW_STAGE_REGEX,OLD_STAGE_REGEX)==before,'whole controller exact selector inverse')
 actual,_=physical(prepared/'resource.py');need(actual==after.encode(),'complete generated resource controller')
 oldnodes=ast.parse(before).body;newnodes=ast.parse(after).body;need(len(oldnodes)==len(newnodes),'complete original module shape')
 altered=[]
 for x,y in zip(oldnodes,newnodes):
  if ast.dump(x,include_attributes=False)!=ast.dump(y,include_attributes=False):altered.append(getattr(x,'name',None))
 need(altered==['observe_limits'],'only service-name literal changed in whole resource controller')
 return load(prepared/'resource.py','_scalar_original_full_resource_controller')
def prepare(args):
 out=args.output;need(not out.exists(),'fresh complete input preparation');out.mkdir(parents=True)
 need(shutil.disk_usage(out).free>=SPACE_BEFORE,'original16MiB persistent-space preflight')
 files=[];basis={}
 for name,wanted in INPUTS.items():
  raw,row=checked(args.basis/name,wanted);basis[name]=raw;files.append(put(out/'basis'/name,raw))
 own,_=physical(Path(__file__));files.append(put(out/'CONTROLLER.py',own))
 assets=parse(basis['ALL75_ASSETS.json']);need(len(assets['files'])==75,'whole original75 asset records')
 original_paths=set();all75=[]
 for row in assets['files']:
  need(row['path']not in original_paths,'one original asset path');original_paths.add(row['path']);raw=row['utf8'].encode()
  need(pin(raw)=={k:row[k]for k in('bytes','sha256')},'every original75 asset body')
  all75.append({'path':row['path'],**pin(raw)})
 for label,prefix,count in(('original-observer',assets['root']+'/observer-r53-v1/',14),('owner-root',assets['root']+'/repository/tests/f64_rankn_fill_cross40_v4/',25)):
  selected={r['path'][len(prefix):]:r['utf8'].encode()for r in assets['files']if r['path'].startswith(prefix)}
  need(len(selected)==count and pin(selected['source-index.json'])==INDEXES[label],'complete fixed original source closure')
  index=parse(selected['source-index.json']);need(set(selected)==set(index['files'])|{'source-index.json'},'all and only complete original indexed files')
  for name,raw in selected.items():
   containing(name)
   if name!='source-index.json':need(pin(raw)==index['files'][name],'every indexed original source')
   files.append(put(out/label/name,raw))
 pages=parse(basis['REFERENCE_PAGES.json']);need(len(pages['pages'])==5,'all original reference capture pages');blocks=[];offset=0;first=pages['pages'][0]
 for i,page in enumerate(pages['pages']):
  raw=base64.b64decode(page['data_base64'],validate=True)
  need(page['offset']==offset and page['next_offset']==offset+len(raw)and page['size']==REFERENCE['bytes']and page['path']==first['path']and page['version']==first['version'],'whole fixed-version reference page chain')
  need(hashlib.sha256(raw).hexdigest()==page['chunk_sha256']and page['eof']==(i==4),'every complete reference page SHA and EOF')
  blocks.append(raw);offset+=len(raw)
 archive=b''.join(blocks);need(pin(archive)==REFERENCE,'whole original reference archive')
 census=[]
 with zipfile.ZipFile(io.BytesIO(archive))as z:
  infos=z.infolist();need(len(infos)==97 and len({i.filename for i in infos})==97,'all97 original reference members')
  for info in infos:
   containing(info.filename);raw=z.read(info);need(len(raw)==info.file_size,'every complete reference CRC and EOF')
   census.append({'path':info.filename,**pin(raw),'git_blob_sha':hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest(),'CRC32':info.CRC})
  cases=z.read('attempt-v3/EXPLICIT_CPP_CASES.json')
 need(pin(cases)==CASES,'entire original7398 request bytes')
 document=parse(cases);need(document['type_class_rows']==3888 and document['payload_boundary_rows']==3510 and len(document['rows'])==7398 and [x['id']for x in document['rows']]==list(range(7398)),'all original request classes order and payload witnesses')
 files.append(put(out/'reference.zip',archive));files.append(put(out/'EXPLICIT_CPP_CASES.json',cases))
 files.append(dump(out/'REFERENCE_CENSUS.json',{'archive':REFERENCE,'all97_complete_CRC_SHA256_GitSHA_EOF':True,'members':census,'new_reference_execution':False}))
 original=basis['ORIGINAL_CI_CONTROLLER.py'].decode();need(original.count(OLD_STAGE_REGEX)==1,'single original service selector')
 overlay=original.replace(OLD_STAGE_REGEX,NEW_STAGE_REGEX)
 files.append(put(out/'resource.py',overlay.encode()))
 files.append(dump(out/'WHOLE_RESOURCE_CONTROLLER_INVERSE.json',{'before_utf8':original,'after_utf8':overlay,'before':pin(original.encode()),'after':pin(overlay.encode()),'edits':[{'before':OLD_STAGE_REGEX,'after':NEW_STAGE_REGEX}],'all_original_functions_retained':True,'whole_forward_and_inverse_equal':overlay.replace(NEW_STAGE_REGEX,OLD_STAGE_REGEX)==original,'resource_constants_and_algorithms_unchanged':True,'explicit_call_runtime_seconds':1800,'explicit_call_nice':19}))
 R=resource_module(out)
 need(R.MEMORY_MAX==MEMORY and R.WALL_SECONDS==600 and R.duration_seconds('30min')==OUTER and R.duration_seconds('25min')==INNER,'actual original duration parser and unchanged constants')
 for file in out.rglob('*.py'):ast.parse(physical(file)[0],filename=str(file))
 manifest={'schema':'heptatorch.scalar-result.formal-runtime-inputs.v1','status':'PASS_COMPLETE_RUNTIME_INPUT_MATERIALIZATION_ONLY','files':files,'complete_original75_assets':all75,'original_source_counts':{'observer':14,'Owner':25},'original_reference':REFERENCE,'source_owned_native':NATIVE,'source_owned_core':SOURCE,'resource_policy':{'child_seconds':INNER,'outer_seconds':OUTER,'aggregate_memory_max_bytes':MEMORY,'nice':19,'CPU_quota':None,'RLIMIT_AS_substitution':False,'persistent_min_free_bytes':SPACE_BEFORE},'qualification':False,'native_executed':False,'reference_executed':False}
 row=dump(out/'MATERIALIZATION_REPORT.json',manifest)
 print(json.dumps({'status':manifest['status'],'files':len(files),'manifest':row},sort_keys=True),flush=True)
 return 0
def prepared_inputs(prepared,manifest_pin=None):
 raw,row=physical(prepared/'MATERIALIZATION_REPORT.json')
 if manifest_pin is not None:need(pin(raw)==manifest_pin,'whole parent-bound preparation manifest')
 j=parse(raw);need(j['status']=='PASS_COMPLETE_RUNTIME_INPUT_MATERIALIZATION_ONLY'and j['source_owned_native']==NATIVE and j['source_owned_core']==SOURCE and j['original_reference']==REFERENCE,'exact prepared profile')
 observed={}
 for item in j['files']:
  p=Path(item['path']);need(p.is_absolute()and p.is_relative_to(prepared),'all prepared paths contained')
  got,current=physical(p);need(current==item,'every complete prepared physical identity unchanged');observed[p.relative_to(prepared).as_posix()]=current
 actual={p.relative_to(prepared).as_posix()for p in prepared.rglob('*')if p.is_file()}
 need(actual==set(observed)|{'MATERIALIZATION_REPORT.json'},'complete prepared input closure and no extras')
 for name,w in INPUTS.items():checked(prepared/'basis'/name,w)
 checked(prepared/'reference.zip',REFERENCE);checked(prepared/'EXPLICIT_CPP_CASES.json',CASES)
 return j,row
def group_path(name):
 rel=PurePosixPath(name);need(rel.is_absolute()and '..'not in rel.parts and str(rel)==name,'canonical dedicated task cgroup')
 actual=[x[3:]for x in Path('/proc/self/cgroup').read_text().splitlines()if x.startswith('0::')]
 need(actual==[name],'actual unchanged dedicated cgroup membership')
 return Path('/sys/fs/cgroup').joinpath(*rel.parts[1:])
def pid_identity(pid,cgroup_name):
 root=Path('/proc')/str(pid)
 try:
  cg=(root/'cgroup').read_text();raw=(root/'stat').read_text();end=raw.rfind(')');need(end>0,'complete Linux process stat')
  fields=raw[end+2:].split();start=int(fields[19]);need('0::'+cgroup_name in cg.splitlines(),'only this exact owned task cgroup process')
  return {'pid':pid,'start_ticks':start,'proc_stat':raw,'proc_cgroup':cg}
 except FileNotFoundError:return None
def reap_adopted(records,excluded=()):
 children=Path('/proc/self/task')/str(os.getpid())/'children'
 for candidate in [int(x)for x in children.read_text().split()]:
  if candidate in excluded:continue
  try:pid,status=os.waitpid(candidate,os.WNOHANG)
  except ChildProcessError:continue
  if pid:records.append({'pid':pid,'wait_status':status,'exit_code':os.waitstatus_to_exitcode(status)})
def clear_owned_descendants(cgroup,parent_pid,records,reaped,excluded=()):
 protected={os.getpid(),parent_pid};seen=[];start=time.monotonic();sent=set()
 while True:
  reap_adopted(reaped,excluded)
  pids={int(x)for x in(cgroup/'cgroup.procs').read_text().split()};extra=pids-protected
  need(protected<=pids,'outer controller and worker remain in owned cgroup')
  for pid in sorted(extra):
   current=pid_identity(pid,'/'+str(cgroup.relative_to('/sys/fs/cgroup')))
   if current is None:continue
   key=(pid,current['start_ticks']);seen.append(current);sig=signal.SIGKILL if time.monotonic()-start>=5 else signal.SIGTERM
   if(key,int(sig))not in sent:
    again=pid_identity(pid,'/'+str(cgroup.relative_to('/sys/fs/cgroup')))
    if again is not None and again['start_ticks']==current['start_ticks']:
     try:os.kill(pid,sig);records.append({'identity':current,'signal':int(sig)})
     except ProcessLookupError:pass
    sent.add((key,int(sig)))
  if not extra:break
  need(time.monotonic()-start<15,'whole owned-descendant cleanup must terminate within15seconds')
  time.sleep(0.05)
 reap_adopted(reaped,excluded);return seen
def worker(args):
 started=time.monotonic();deadline=started+INNER;out=args.output
 need(not out.exists(),'fresh complete worker output');out.mkdir(parents=True)
 need(shutil.disk_usage(out).free>=SPACE_BEFORE,'unchanged16MiB persistent preflight before any observer')
 own,own_row=checked(Path(__file__),{'bytes':args.controller_bytes,'sha256':args.controller_sha256})
 need(os.getppid()==args.parent_pid and os.getpriority(os.PRIO_PROCESS,0)==19,'actual formal controller parent and nice19')
 group=group_path(args.cgroup);need((group/'memory.max').read_text().strip()==str(MEMORY),'aggregate4GiB inherited by all worker descendants')
 need((group/'cpu.max').read_text().split()[0]=='max','no new CPU controller quota')
 manifest,manifest_row=prepared_inputs(args.prepared,{'bytes':args.manifest_bytes,'sha256':args.manifest_sha256})
 native,native_row=checked(args.binary,NATIVE);del native
 libc=ctypes.CDLL(None,use_errno=True);old=ctypes.c_int()
 need(libc.prctl(37,ctypes.byref(old),0,0,0)==0,'read actual original subreaper setting')
 need(old.value==0 and libc.prctl(36,1,0,0,0)==0,'enable isolated worker descendant reaping')
 processes=[];adopted=[];actions=[];failure=None;populations={};unexpected=False
 dump(out/'REQUEST.json',{'schema':'heptatorch.scalar-result.formal-runtime-worker-request.v1','controller':own_row,'prepared_manifest':manifest_row,'native':native_row,'actual_parent_pid':args.parent_pid,'worker_pid':os.getpid(),'cgroup':args.cgroup,'inner_seconds':INNER,'outer_seconds':OUTER,'aggregate_memory_max_bytes':MEMORY,'nice':19,'original_subreaper':old.value,'existing_children':[],'runtime_qualified':False})
 def actual(argv,label):
  nonlocal unexpected
  proc_out=out/(label+'-process');proc_out.mkdir();stdout_path=proc_out/'stdout.bin';stderr_path=proc_out/'stderr.bin'
  env={'PATH':'/usr/bin:/bin','LC_ALL':'C','PYTHONDONTWRITEBYTECODE':'1','OMP_NUM_THREADS':'1','MKL_NUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1','NUMEXPR_NUM_THREADS':'1','VECLIB_MAXIMUM_THREADS':'1'}
  begin=time.monotonic();need(begin<deadline,'one original1500-second combined child deadline');process=None;code=None;timed_out=False
  with stdout_path.open('xb')as stdout,stderr_path.open('xb')as stderr:
   try:
    process=subprocess.Popen(argv,cwd=out,env=env,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,start_new_session=True)
    code=process.wait(timeout=max(0.001,deadline-time.monotonic()))
   except subprocess.TimeoutExpired:
    timed_out=True
   finally:
    members=(group/'cgroup.procs').read_text();left={int(x)for x in members.split()}-{os.getpid(),args.parent_pid}
    if left or timed_out:
     unexpected=unexpected or bool(left and not timed_out);clear_owned_descendants(group,args.parent_pid,actions,adopted,(process.pid,)if process else())
    if process is not None:
     try:code=process.wait(timeout=5)
     except ChildProcessError:code=process.returncode
    stdout.flush();stderr.flush();os.fsync(stdout.fileno());os.fsync(stderr.fileno())
  reap_adopted(adopted);remaining=(group/'cgroup.procs').read_text();clean={int(x)for x in remaining.split()}=={os.getpid(),args.parent_pid}
  need(clean and not any(x.is_dir()for x in group.iterdir()),'complete stream EOF requires no surviving owned descendants')
  _,so=physical(stdout_path);_,se=physical(stderr_path)
  row={'label':label,'argv':argv,'cwd':str(out),'environment':env,'pid':process.pid if process else None,'returncode':code,'elapsed_seconds':time.monotonic()-begin,'absolute_worker_deadline_monotonic':deadline,'worker_seconds_remaining_at_launch':deadline-begin,'timed_out':timed_out,'reaped':process is not None and process.poll()is not None,'stdout':so,'stderr':se,'stdout_EOF':clean,'stderr_EOF':clean,'cgroup_members_after':remaining,'cleanup_actions_so_far':list(actions),'unexpected_descendants':unexpected}
  dump(proc_out/'TERMINAL.json',row);processes.append(row)
  need(code==0 and not timed_out and not unexpected and se['bytes']==0,'actual complete observer process success and clean EOF')
 try:
  initial=(group/'cgroup.procs').read_text();need({int(x)for x in initial.split()}=={os.getpid(),args.parent_pid},'no pre-existing native or worker descendants')
  b=args.prepared/'basis'
  actual([sys.executable,'-I','-S','-B',str(b/'SCALAR_NATIVE_OBSERVER_BASIS.py'),'--owner-root',str(args.prepared/'owner-root'),'--capture-basis',str(args.prepared/'original-observer/observe.py'),'--cases',str(args.prepared/'EXPLICIT_CPP_CASES.json'),'--binary',str(args.binary),'--output',str(out/'neutral'),'--require-aggregate-memory-max'],'neutral')
  nr=parse(physical(out/'neutral/REPORT.json')[0])
  need(nr['status']=='PASS_COMPLETE_NATIVE_SCALAR_OWNER_OBSERVATION_ONLY'and nr['failure']is None and nr['native_exit_code']==0 and nr['aggregate4GiB_required']is True,'whole neutral actual report')
  counts={k:len(nr[k])for k in('matrix','settings','default_transitions','default_mutation_rollbacks','protocol_refusals')}
  need(counts=={'matrix':7398,'settings':7012,'default_transitions':2304,'default_mutation_rollbacks':2304,'protocol_refusals':3696}and nr['frames']==20411 and nr['complete_Owner_endpoints']==40822,'all original neutral populations')
  populations['neutral']={'counts':counts,'frames':nr['frames'],'Owner_endpoints':nr['complete_Owner_endpoints'],'native_pid':nr['actual_native_pid']}
  actual([sys.executable,'-I','-S','-B',str(b/'RUN_COMPLETE_SCALAR_LIVE_FAMILIES.py'),'--observer',str(b/'OBSERVE_COMPLETE_SCALAR_LIVE_FAMILIES_V3.py'),'--original-observer',str(args.prepared/'original-observer'),'--owner-root',str(args.prepared/'owner-root'),'--scalar-basis',str(b/'SCALAR_NATIVE_OBSERVER_BASIS.py'),'--population',str(b/'SCALAR_COMPLETE_ORIGINAL_POPULATION_V2.py'),'--family-overlay',str(b/'SCALAR_LIVE_FAMILY_ORIGINAL_OVERLAY.py'),'--reference-archive',str(args.prepared/'reference.zip'),'--binary',str(args.binary),'--output',str(out/'live-family'),'--durable-archive',str(out/'LIVE_FAMILIES_COMPLETE.zip'),'--require-aggregate-memory-max'],'live-family')
  lr=parse(physical(out/'live-family/native/REPORT.json')[0])
  need(lr['status']=='PASS_COMPLETE_NATIVE_SCALAR_BOTH_ORIGINAL_LIVE_FAMILIES'and lr['error']is None and lr['aggregate4GiB_required']is True and len(lr['families'])==2,'both whole original live family reports')
  need([f['name']for f in lr['families']]==['dtype5-rank5-family217','dtype5-rank5-family220'],'exact original selected live fixtures')
  for f in lr['families']:
   need(f['counts']=={k:counts[k]for k in('matrix','default_transitions','default_mutation_rollbacks','protocol_refusals')}and f['mixed']==146 and f['foreign']==12 and f['framing']==24 and f['native_exit_code']==0,'complete live Scalar and native termination populations')
   need(f['original_full_family_result']['original']['exact_owner_refusals']==25 and f['complete_Owner_endpoints']==2*f['frames'],'all original Owner refusals and whole endpoints')
  populations['live_families']=lr['families']
  prepared_inputs(args.prepared,{'bytes':args.manifest_bytes,'sha256':args.manifest_sha256});need(physical(args.binary)[1]==native_row and physical(Path(__file__))[1]==own_row,'complete native and controller physical identity unchanged')
  need(time.monotonic()<=deadline and not adopted and not actions,'normal complete observations within original child deadline without descendant cleanup')
 except BaseException:failure=traceback.format_exc()
 finally:
  try:
   left={int(x)for x in(group/'cgroup.procs').read_text().split()}-{os.getpid(),args.parent_pid}
   if left:unexpected=True;clear_owned_descendants(group,args.parent_pid,actions,adopted)
   need(libc.prctl(36,old.value,0,0,0)==0,'restore exact prior subreaper setting')
  except BaseException:failure=(failure or '')+'\ncleanup: '+traceback.format_exc()
 report={'schema':'heptatorch.scalar-result.formal-complete-runtime-worker.v1','status':'PASS_COMPLETE_SCALAR_OBSERVATIONS_ONLY'if failure is None else'FAIL_COMPLETE_SCALAR_OBSERVATIONS','error':failure,'elapsed_seconds':time.monotonic()-started,'actual_inner_seconds':INNER,'original_outer_seconds':OUTER,'aggregate_memory_max_bytes':MEMORY,'nice':19,'processes':processes,'populations':populations,'adopted_children':adopted,'termination_actions':actions,'unexpected_descendants':unexpected,'runtime_qualified':False,'independent_full_frame_admission_completed':False,'Torch_executed':False,'production_registry_changed':False}
 dump(out/'REPORT.json',report);print(json.dumps({'status':report['status'],'error':failure,'elapsed_seconds':report['elapsed_seconds']},sort_keys=True),flush=True);return int(failure is not None)
def stage(args):
 out=args.output;need(not out.exists(),'fresh formal runtime stage');out.mkdir(parents=True)
 R=resource_module(args.prepared);watched={};report={'schema':'heptatorch.scalar-result.formal-runtime-stage.v1','status':'FAIL','head':args.head,'runtime_qualified':False,'production_registry_changed':False,'full_pytorch_rewrite_complete':False,'error':None}
 def bind(path,expected=None):
  raw,row=R.read(path,expected);key=str(path);need(key not in watched or watched[key]==row,'one complete stage input physical identity');watched[key]=row;return raw
 try:
  need(len(args.head)==40 and all(x in'0123456789abcdef'for x in args.head),'exact current checkout head')
  limits=R.observe_limits(args.unit,19,memory_max=MEMORY,wall_seconds=OUTER);report['observed_limits']=limits;dump(out/'OBSERVED_LIMITS.json',limits)
  prepared,manifest_row=prepared_inputs(args.prepared);manifest_pin={k:manifest_row[k]for k in('bytes','sha256')}
  own,own_row=physical(Path(__file__));copied,controller_row=physical(args.prepared/'CONTROLLER.py');need(own==copied,'entire stage and child controller bytes identical')
  suffix=args.unit.removeprefix('heptatorch-current110-scalar-runtime-');need(suffix!=args.unit,'explicit independent runtime unit')
  outer={};statuses={'source':'PASS_COMPLETE110_SOURCE_ONLY','toolchain':'PASS_NEW_EXACT_TOOLCHAIN_BUILD','native':'PASS_INDEPENDENT_NATIVE_BUILD_ONLY','machine':'PASS_INDEPENDENT_COMPLETE64_MACHINE_READBACK_ONLY'}
  for label,wanted in statuses.items():
   data=parse(bind(args.ci_root/label/'REPORT.json'));need(data['status']==wanted and data['head']==args.head and data['stage']==label and data['all_watched_inputs_unchanged']is True,'same-head complete original preceding stage')
   lim=data['limits'];need(lim['service']=='heptatorch-current110-'+label+'-'+suffix and lim['runtime_max_seconds']==600 and lim['aggregate_memory_max_bytes']==MEMORY and lim['nice']==(0 if label in('source','native')else 19),'same-run original stage and exact original600 resources')
   process=data['process'];need(process['exit_code']==0 and process['child_reaped']and process['stdout_EOF']and process['stderr_EOF']and process['all_child_processes_terminated'],'every original stage actual clean process termination')
   for key in('stdout','stderr'):
    stream=process[key];need(Path(stream['path']).is_relative_to(args.ci_root/label),'whole same-stage stream path');bind(Path(stream['path']),(stream['bytes'],stream['sha256']))
   need(process['stderr']['bytes']==0,'empty original successful stage stderr');outer[label]=data
  src=outer['source']['source_result'];need(src['source_files']==110 and src['all_inputs_unchanged']and src['source']['source_sha256']==SOURCE['sha256'],'complete fixed current110 candidate source')
  need({k:src['source'][k]for k in('functions','complete_core_bodies_matched','blocks','instructions','units_planned')}=={'functions':4482,'complete_core_bodies_matched':4482,'blocks':44491,'instructions':210595,'units_planned':64},'all4482 original candidate source counts')
  native=parse(bind(args.ci_root/'native/result/REPORT.json'));machine=parse(bind(args.ci_root/'machine/result/REPORT.json'))
  need(native==outer['native']['native_result']and machine==outer['machine']['machine_result'],'whole original inner/outer report joins')
  cold=args.ci_root/'native/result/cold';binary=cold/'heptatorch'
  need(native['status']=='PASS_CI_FRESH_ORIGINAL65_BUILD'and len(native['children'])==65 and native['all65_children_completed']and native['all65_products_fully_read'],'all65 fresh actual compiler and linker processes')
  need(native['native']=={'path':str(binary),**NATIVE}and machine['native']==native['native'],'same full source-owned f16 image through every original gate')
  bind(binary,(NATIVE['bytes'],NATIVE['sha256']));bind(cold/'runtime.hepta',(SOURCE['bytes'],SOURCE['sha256']))
  build=parse(bind(cold/'build.json',(native['build']['bytes'],native['build']['sha256'])))
  need(build['native_sha256']==NATIVE['sha256']and build['native_bytes']==NATIVE['bytes']and build['source_sha256']==SOURCE['sha256']and len(build['units'])==64 and len(build['processes'])==65 and build['objects_reused']is False,'whole fixed cold build and all original65 process records')
  for child in build['processes']:need(child['started']and child['exit_code']==0 and child['stdout_EOF']and child['stderr_EOF']and child['stderr_bytes']==0,'every actual original65 child exited cleanly')
  for unit in build['units']:
   name=unit['name'];containing(name);need('/'not in name,'one complete object basename');bind(cold/(name+'.o'),(unit['object_bytes'],unit['object_sha256']))
  proof=R.complete_machine_result(machine,native,args.ci_root/'machine',bind);need(proof==outer['machine']['machine_proof_readback'],'whole unchanged original machine proof and path join')
  report['same_run_preceding_stages']={k:{'status':v['status'],'head':v['head'],'limits':v['limits']}for k,v in outer.items()}
  report['complete_original_machine_proof_readback']=proof;report['native']=native['native'];report['source']=SOURCE
  dump(out/'BEFORE_INPUTS.json',watched)
  argv=[sys.executable,'-I','-S','-B',str(args.prepared/'CONTROLLER.py'),'worker','--prepared',str(args.prepared),'--binary',str(binary),'--output',str(out/'worker'),'--parent-pid',str(os.getpid()),'--cgroup',limits['cgroup'],'--manifest-bytes',str(manifest_pin['bytes']),'--manifest-sha256',manifest_pin['sha256'],'--controller-bytes',str(len(copied)),'--controller-sha256',pin(copied)['sha256']]
  code,stdout,stderr,process=R.child(argv,args.repo,out,limits['cgroup']);report['worker_process']=process
  need(code==0 and not stderr and process['stdout_EOF']and process['stderr_EOF'],'complete combined1500-second worker clean exit and EOF')
  actual=parse(bind(out/'worker/REPORT.json'));need(actual['status']=='PASS_COMPLETE_SCALAR_OBSERVATIONS_ONLY'and actual['error']is None and actual['actual_inner_seconds']==INNER and actual['original_outer_seconds']==OUTER and actual['aggregate_memory_max_bytes']==MEMORY and actual['nice']==19 and not actual['runtime_qualified'],'whole bounded observations remain separate from universal admission')
  report['complete_worker']=actual;prepared_inputs(args.prepared,manifest_pin)
  for path,row in watched.items():
   _,after=R.read(Path(path),(row['bytes'],row['sha256']));need(after==row,'all complete inputs and actual gates physically unchanged')
  need(physical(Path(__file__))[1]==own_row and physical(args.prepared/'CONTROLLER.py')[1]==controller_row,'whole controller source identity unchanged')
  cg=group_path(limits['cgroup']);after=(cg/'memory.events').read_text()
  events=lambda raw:{x.split()[0]:int(x.split()[1])for x in raw.splitlines()}
  before_events=events(limits['memory_events_before']);after_events=events(after)
  need(all(after_events[k]==before_events[k]for k in('oom','oom_kill','oom_group_kill')),'no aggregate memory OOM or descendant OOM kill')
  report['memory_events_after']=after;report['memory_peak']=(cg/'memory.peak').read_text();report['all_complete_inputs_unchanged']=True
  report['status']='PASS_FORMAL_COMPLETE_SCALAR_OBSERVATIONS_ONLY'
 except BaseException:report['error']=traceback.format_exc()
 dump(out/'REPORT.json',report);dump(out/'FINAL_INPUTS.json',watched)
 print(json.dumps({'status':report['status'],'error':report['error'],'runtime_qualified':False},sort_keys=True),flush=True)
 return int(report['error']is not None)
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,'Python -I -S -B without optimization required')
 p=argparse.ArgumentParser(allow_abbrev=False);sub=p.add_subparsers(dest='command',required=True)
 q=sub.add_parser('prepare',allow_abbrev=False);q.add_argument('--basis',type=Path,required=True);q.add_argument('--output',type=Path,required=True)
 q=sub.add_parser('stage',allow_abbrev=False)
 for key in('prepared','ci-root','repo','output'):q.add_argument('--'+key,type=Path,required=True)
 for key in('unit','head'):q.add_argument('--'+key,required=True)
 q=sub.add_parser('worker',allow_abbrev=False)
 for key in('prepared','binary','output'):q.add_argument('--'+key,type=Path,required=True)
 for key in('parent-pid','manifest-bytes','controller-bytes'):q.add_argument('--'+key,type=int,required=True)
 for key in('cgroup','manifest-sha256','controller-sha256'):q.add_argument('--'+key,required=True)
 a=p.parse_args()
 for key,value in vars(a).items():
  if isinstance(value,Path):setattr(a,key,Path(os.path.abspath(value)))
 return {'prepare':prepare,'stage':stage,'worker':worker}[a.command](a)
if __name__=='__main__':raise SystemExit(main())

