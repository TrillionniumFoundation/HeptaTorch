import ast,base64,hashlib,json,os,pathlib,resource,signal,stat,sys,zlib
from pathlib import Path
F=('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns');watch={}
REQUEST_PIN={'bytes': 882638, 'sha256': '74a7ccb0fc5d3c89dd8d50078a5067f41a17fcc78dbfdbfe5741b510bad869b9'}
OUTPUT_ROOT='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-page-stack-linker-controls-v1'
EXACT_FILES=json.loads('{"BUILD.py":{"bytes":10159,"git_blob":"14259113d39372b0d0adfdf29923cfdadc3c6126","sha256":"d19ba230eb0d3975add4b67086cfce5251a9322e1f24ee0c1a4ae3688b32a4f4"},"BUILD_LAUNCH.ready.json":{"bytes":927,"git_blob":"bf813a9dc74c279c431adbfd4005f1143ea01265","sha256":"da00f9c7402ac4a84c478034dbaa8057295404c8e49c176f7172618db50233ad"},"BUILD_PLAN.json":{"bytes":2770,"git_blob":"e9dcf97f5dbd713e0cadcc4a7c485077fc1cda6e","sha256":"a36137bd8090c10977fbfeda243779c3343ccf6a36b3e9e1ac086e2d829171c4"},"BUILD_WHOLE_INVERSE.json":{"bytes":32696,"git_blob":"91ea3f91cc4d77047b16d5ebc1a342e3d885acab","sha256":"2f28d512d2a90472415c2637ca2662cc67a99336a06eb29a49a08662744347d4"},"CANDIDATE_SOURCE.hepta":{"bytes":309879,"git_blob":"2838a85d6c8c1e252664bb21349cb894f3bb15f7","sha256":"0e90decbccf6cdb4497b585a2aa465e93cc6a94cf4a8d21219d5c5d2ce583cf0"},"ORIGINAL_BUILD.py":{"bytes":10665,"git_blob":"2f65ab21aaca3910ad96fef103e20afd4fb8036c","sha256":"dba1d43785da7b8a923b743e100958618a4b5dceb410a9f43f0cced842e8d5d9"},"PAGE_STACK_WHOLE_INVERSE.json":{"bytes":668113,"git_blob":"d5067f2c6d8fa0ccafe402f08748b90c75a561cf","sha256":"df9e4102201bdeb80916b9d014865b763a62681860fdc88168bbcb219c415b72"},"PARENT_SOURCE.hepta":{"bytes":307129,"git_blob":"bcd4670df2d8f0ba82e4b60140349fb5f3fade51","sha256":"cf0678cdd1799aeb9d4cbd79814b654dc77b911228ce119067df33c698e2870c"},"audit.py":{"bytes":6906,"git_blob":"fd3900fc5cb720813a6a9cb440664720c7629c0d","sha256":"348d654ea3b728f4e741a75a01d699178264db26eacda6b0de1da4177c5ef694"},"bootstrap.py":{"bytes":3585,"git_blob":"62f64dfe5965df40f4c2d21fc7744bc3721a8bcc","sha256":"8624652b36f60ebd9bcdcccf490af3a8c6520fcf3c78a39aeba08d0aa9d0dac6"},"bootstrap.tar.xz":{"bytes":292156,"git_blob":"2dad468bacb1c5c0c0dc38303e30fd105ef9b4bc","sha256":"9a8b8c92b1745ac5e27272cb711ff08f79595f79d37873e99c79764fd5014641"},"entropy.hepta":{"bytes":307121,"git_blob":"6dd4d1c790aacdf1f4aff8244c1a1d82913f4bd0","sha256":"7bba866ece4f33fb6b1973e33475d868376f2b804d5ce81116cf206cfff31c34"},"image16_source.py":{"bytes":4069,"git_blob":"e2dd816ac224acbaa8cbf087d02c6c7fdf3bfa3a","sha256":"399657c88437e56e56785134c3a11c0db166d0f153846253e15e5b29d9c67598"},"page_stack_source.py":{"bytes":7824,"git_blob":"c32fa216b6c4d51fefe3bd8851431f41476e6474","sha256":"d523e6247aabd41b1ff2855df0bcd137abbaee685a979f62f4bbf507bfc38e4c"}}')
resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(256<<20,256<<20))
def alarm(signum,frame):raise TimeoutError('bounded exact probe input installation')
signal.signal(signal.SIGALRM,alarm);signal.alarm(30)
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())


def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()


def read(p,e=None):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents)),str(p);ph={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert ph=={k:str(getattr(p.lstat(),k))for k in F}
 if isinstance(e,str):assert pin(b)["sha256"]==e,str(p)
 elif e:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 v=dict(**pin(b),physical=ph);assert str(p)not in watch or watch[str(p)]==v,str(p);watch[str(p)]=v;return b


def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))


def tree(root,pins):
 root=Path(root);assert {p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(pins),str(root)
 return {n:read(root/n,e)for n,e in pins.items()}


def finish_watch():
 for p,v in list(watch.items()):read(p,v)

def allowed_path(value):
 p=pathlib.Path(os.fsdecode(value));need(p.is_absolute() and '..' not in p.parts and p.resolve(strict=False).is_relative_to(out),'write remains in independent binding output')


def audit(event,args):
 if event=='subprocess.Popen' or event in ('os.system','os.fork','os.forkpty') or event.startswith(('os.exec','os.spawn','socket.connect')):
  raise ValueError('pure binding forbids process and network: '+event)
 if event=='import' and (args[0]=='torch' or str(args[0]).startswith('torch.')):raise ValueError('pure binding does not import Torch')
 if event=='open':
  p,mode,flags=args;writing=isinstance(mode,str) and any(c in mode for c in 'wax+') or isinstance(flags,int) and flags&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND)
  if writing:
   need(phase=='publish' and not isinstance(p,int),'only complete create-only publication');allowed_path(p)
 if event in ('os.mkdir','os.chmod','os.remove','os.rmdir','os.rename','os.link','os.symlink'):
  need(phase=='publish' and event in ('os.mkdir','os.chmod'),'only exact fresh output creation');allowed_path(args[0])

def inverse_whole(inv):
 before=inv['before']['whole_utf8'].encode();after=inv['after']['whole_utf8'].encode()
 need(pin(before)=={k:inv['before'][k]for k in('bytes','sha256')}and pin(after)=={k:inv['after'][k]for k in('bytes','sha256')},'whole inverse endpoints')
 value=before
 for e in inv['steps']:
  at,old,new=e['offset'],e['removed'].encode(),e['inserted'].encode()
  need(pin(value)==e['before']and value[at:at+len(old)]==old,'exact original inverse before and range')
  value=value[:at]+new+value[at+len(old):];need(pin(value)==e['after'],'complete inverse intermediate')
 need(value==after,'complete forward result')
 for e in reversed(inv['steps']):
  at,old,new=e['offset'],e['removed'].encode(),e['inserted'].encode()
  need(value[at:at+len(new)]==new,'complete reverse replacement range');value=value[:at]+old+value[at+len(new):]
 need(value==before,'whole original source restored')
 return before,after

def payload(q):
 need(set(q)=={'schema','root','package','resources'},'closed linker installation request')
 need(q['schema']=='r54.page-stack.linker-create-only-installation.v1'and q['root']==OUTPUT_ROOT,'fixed create-only linker root')
 need(q['resources']==dict(cpu_seconds=15,alarm_seconds=30,outer_seconds=35,memory_max_bytes=256<<20,nice=19),'original pure installation resources')
 envelope=q['package'];need(set(envelope)=={'compressed','decoded','data_base64'},'closed compressed input')
 compressed=base64.b64decode(envelope['data_base64'],validate=True)
 need(base64.b64encode(compressed).decode()==envelope['data_base64']and pin(compressed)==envelope['compressed']and len(compressed)<=1048576,'whole bounded canonical compressed payload')
 z=zlib.decompressobj();raw=z.decompress(compressed,16<<20)
 need(not z.unconsumed_tail,'decoded payload within original16MiB');raw+=z.flush()
 need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(raw)==envelope['decoded'],'one complete zlib stream, no trailing bytes')
 need(raw.decode('utf-8').encode('utf-8')==raw,'complete UTF8 payload')
 data=json.loads(raw);need(enc(data)==raw,'canonical complete JSON without duplicate keys or trailing text')
 need(set(data)=={'schema','files'}and data['schema']=='r54.page-stack.linker-control-payload.v1','closed exact control payload')
 need(set(data['files'])==set(EXACT_FILES)and len(data['files'])==14,'all14 fixed file identities')
 files={}
 for name,entry in data['files'].items():
  need(name==pathlib.PurePosixPath(name).name and name not in('','.','..')and '/'not in name and '\\'not in name,'fixed flat filename')
  need(set(entry)=={'bytes','sha256','encoding','content'},'whole declared content record')
  if name=='bootstrap.tar.xz':
   need(entry['encoding']=='base64','only exact capsule is binary')
   b=base64.b64decode(entry['content'],validate=True);need(base64.b64encode(b).decode()==entry['content'],'canonical full capsule base64')
  else:
   need(entry['encoding']=='utf-8','all other whole files are UTF8');b=entry['content'].encode()
  need(pin(b)=={k:entry[k]for k in('bytes','sha256')}=={k:EXACT_FILES[name][k]for k in('bytes','sha256')},'complete fixed file '+name)
  need(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==EXACT_FILES[name]['git_blob'],'full Git blob identity '+name)
  files[name]=b
 before,after=inverse_whole(json.loads(files['BUILD_WHOLE_INVERSE.json']))
 need(before==files['ORIGINAL_BUILD.py']and after==files['BUILD.py'],'whole14-step builder forward/reverse binds installed source')
 inv=json.loads(files['BUILD_WHOLE_INVERSE.json']);need(len(inv['steps'])==14,'all14 exact builder edits')
 block=inv['entire_original_four_process_block'];b=block['whole_utf8'].encode()
 need(pin(b)=={k:block[k]for k in('bytes','sha256')}and before.count(b)==after.count(b)==1,'whole original4-process build block unchanged')
 def module(name,b):
  scope={'__name__':'_exact_'+name,'__file__':OUTPUT_ROOT+'/'+name+'.py'}
  exec(compile(b,scope['__file__'],'exec',dont_inherit=True,optimize=0),scope);return scope
 bs=module('bootstrap',files['bootstrap.py'])
 bootstrap_files,bootstrap_manifest=bs['admit'](files['bootstrap.tar.xz'])
 need(len(bootstrap_files)==12 and bootstrap_manifest['compiler_rebuilt']is False and bootstrap_manifest['bridge_rebuilt']is False,'all12 original retained bootstrap files')
 image=module('image16_source',files['image16_source.py'])
 parent,parent_proof=image['transform'](files['entropy.hepta'])
 need(parent==files['PARENT_SOURCE.hepta'],'entire original Image16 source rederived')
 page=module('page_stack_source',files['page_stack_source.py'])
 candidate,proof=page['derive'](parent)
 need(candidate==files['CANDIDATE_SOURCE.hepta']and enc(proof)==files['PAGE_STACK_WHOLE_INVERSE.json'],'complete current source and all2 source inverses')
 need(proof['unchanged_complete_functions']==42 and len(proof['functions'])==44,'all44 definitions and42 whole unchanged bodies')
 need(proof['maximum_stack_bytes']==8388608 and proof['maximum_path_bytes']==8384512 and proof['reserve_bytes']==proof['guard_bytes_each']==4096,'original stack upper bound and exact guards')
 syntax={}
 for name,b in files.items():
  if name.endswith('.py'):ast.parse(b,filename=name);compile(b,name,'exec');syntax[name]=pin(b)
 launch=json.loads(files['BUILD_LAUNCH.ready.json']);plan=json.loads(files['BUILD_PLAN.json'])
 need(plan['control_root']==OUTPUT_ROOT and plan['build_resources']==dict(outer_seconds=600,memory_max_bytes=4<<30,nice=19,new_explicit_outer_envelope=True,original_per_tool_seconds=120,native_children=4),'explicit new4-tool envelope and original child120')
 need(launch['args']==['-I','-S','-B',OUTPUT_ROOT+'/BUILD.py','--repo',OUTPUT_ROOT,'--bootstrap-capsule',OUTPUT_ROOT+'/bootstrap.tar.xz','--output',plan['actual_root']],'exact four-process build invocation')
 need(launch['host']=='ai395'and launch['executable']=='/usr/bin/python3'and launch['stdin']==''and launch['env']=={}and launch['timeout_seconds']==600 and launch['memory_max_bytes']==4<<30 and launch['nice']==19,'exact tool envelope')
 need('cpu_quota_percent'not in launch and 'cpu_quota'not in launch,'no quota added')
 need(plan['phases'][2]['ready']is False and plan['phases'][3]['ready']is False and plan['numerical_qualification']is None and plan['SOURCE_qualification']is None,'application/native acceptance remain unbound')
 return files,syntax,bootstrap_manifest,proof

need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,'original isolated assertion-enabled installation')
qraw=sys.stdin.buffer.read(1048577);need(pin(qraw)==REQUEST_PIN,'entire frozen linker installation request')
q=json.loads(qraw);need(enc(q)==qraw,'whole canonical request')
out=Path(OUTPUT_ROOT);phase='prepare';sys.addaudithook(audit)
need(out.is_absolute()and out.parent.is_dir()and out.parent.resolve(strict=True)==out.parent and not os.path.lexists(out),'new exact control directory only')
files,syntax,bootstrap_manifest,source_proof=payload(q)
phase='publish';out.mkdir(mode=0o700)
written={n:put(out/n,b)for n,b in sorted(files.items())}
for n,row in written.items():need(read(row['path'],row)==files[n],'complete installed file readback')
tree(out,{n:pin(b)for n,b in files.items()});finish_watch()
argv=Path('/proc/self/cmdline').read_bytes().split(b'\0');need(argv[-1]==b''and len(argv)==7 and argv[1:5]==[b'-I',b'-S',b'-B',b'-c'],'actual frozen Python installation invocation')
put(out/'INSTALLER.py',argv[5]);put(out/'INSTALL_REQUEST.json',qraw)
report=dict(schema='r54.page-stack.linker-control-installation.actual.v1',status='PASS_EXACT_LINKER_SOURCE_AND_BOOTSTRAP_CONTROLS_ONLY',files=written,
 python_AST_and_compile=syntax,builder_inverse_steps=14,source_inverse_steps=2,unchanged_complete_functions=42,total_linker_functions=44,
 all12_bootstrap_members=bootstrap_manifest,all_original_helper_bodies_unchanged=True,complete_inputs=watch,
 native_executed=False,compiler_executed=False,linker_executed=False,application_executed=False,
 resources=q['resources'],new_tool_identity=None,new_application_identity=None,numerical_qualification=None,SOURCE_qualification=None)
rp=put(out/'REPORT.json',enc(report));hp=put(out/'HANDOFF.json',enc(dict(status=report['status'],report=rp,
 ready_build_launch=written['BUILD_LAUNCH.ready.json'],application65_ready=False,numerical_qualification=None,SOURCE_qualification=None)))
need({p.name for p in out.iterdir()}==set(files)|{'INSTALLER.py','INSTALL_REQUEST.json','REPORT.json','HANDOFF.json'},'closed18 physical output files')
finish_watch()
for p in (out,out.parent):
 fd=os.open(str(p),os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(fd)
 finally:os.close(fd)
signal.alarm(0)
print(json.dumps(dict(status=report['status'],report=rp,handoff=hp,files=len(written),python_AST=len(syntax)),sort_keys=True),flush=True)
