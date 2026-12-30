import ast,base64,hashlib,json,os,pathlib,resource,signal,stat,sys,zlib
from pathlib import Path
F=('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns');watch={}
REQUEST_PIN={'bytes': 63540, 'sha256': '0de6d5d91ab58957ae1195977abf478d78dd7f967851365f1bd1fe7c315a058e'}
OUTPUT_ROOT='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-page-stack-supervised65-controls-v1'
EXACT_FILES=json.loads('{"BUILDER_WHOLE_INVERSE.json":{"bytes":40526,"git_blob":"33816721b2844b51240686e797d6d65f85026c4b","sha256":"fe0ce6e3b20fcf850897e63a8d759cefde5d815297717132e75789648f2f57da"},"COMPLETE_CONTROLLER_INVERSE.json":{"bytes":38499,"git_blob":"e8917ce869457620cb9cba6d1bbcc36a328fffe0","sha256":"8342326eaa2f3d035950e16c9f65e79915c81130d337aa30823dc28d81657bec"},"H_LINKER_START.raw.json":{"bytes":1631,"git_blob":"102b685f466b4ae9f3ec6677fb5bb329f77dacc6","sha256":"5daa3aa2d16c06561c47660a06e8616b9967c4d8bc27cd33511e82a4f763050f"},"H_LINKER_STATUS.raw.json":{"bytes":730,"git_blob":"1d04c496955ab6299632cbd60de90bea6809bafb","sha256":"a93060d14c3e181c66b9b751a73bbc6aebcd3678a94f088fe20958eecb207ff8"},"H_LINKER_STREAMS.raw.json":{"bytes":2315,"git_blob":"9498e9279d2391d192700a1289e722743d823173","sha256":"c171ae6d25a50c979d92fa9785b755615b7173c5604b3381554af48f40ffc95d"},"LAUNCH.ready.json":{"bytes":9913,"git_blob":"f151476037a2bc23832682530d43796a8633a3a5","sha256":"968fb61b91db6c150fb9f357d0e525ea433f0284bc9e3fab8909ecea14ce3e9a"},"ORIGINAL_PAGE_CURSOR_SUPERVISED65.py":{"bytes":19396,"git_blob":"1850459ed7a75bdda217f2930d40d0e46ca8741a","sha256":"fc4bedc5644a18fab5feedf04312a7b95394a1cac380302c832db7c2a6da610b"},"REQUEST.ready.json":{"bytes":8829,"git_blob":"b93ced4757aee2011819c07327ed21c66e841968","sha256":"ede1cc6b7c8065d5d2bff03ac37becf38af2b00ce290ad329f928b532bc26f1f"},"SMALLINT_SOURCE_BINDING.py":{"bytes":10216,"git_blob":"56598833b0f2e155a2e45544209774c0ad193854","sha256":"6eb55fa28e6784667bd40b35cf80b3c8a979a45829e1e23934a749d8a377fe2a"},"SUPERVISED_ORIGINAL65.py":{"bytes":13096,"git_blob":"4e1874ff54482ad5855a00add65af307d89a4008","sha256":"a81d8a097ac8ff2a813cc18872af33b68647640c5ae72887e26ac0bb3eb0dbf9"},"TOOL_AUTHORITY.py":{"bytes":20481,"git_blob":"867012d2f21465e6c54f2b4785eb1ad73d93d16c","sha256":"1971fbc54ae766746193185804252348595e5598c5c066f96250361e63b88148"},"tools/current_runtime/build.py":{"bytes":18797,"git_blob":"38b77ef16562feffe6a15101eddd538c783c66a7","sha256":"1c3f8d451bd862dc852b48d68e7bce8694ab462c5eb9e4209f5e1fff9395d717"},"tools/stack_budget/inspect_stack.py":{"bytes":4962,"git_blob":"1212da145674c3dd3f2afcd319d02a38b5cf9bc6","sha256":"71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"}}')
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
 need(set(q)=={'schema','root','package','resources'},'closed65 installation request')
 need(q['schema']=='r54.page-stack.supervised65-create-only-installation.v1'and q['root']==OUTPUT_ROOT,'fixed new65 control root')
 need(q['resources']==dict(cpu_seconds=15,alarm_seconds=30,outer_seconds=35,memory_max_bytes=256<<20,nice=19),'original pure installation resources')
 envelope=q['package'];need(set(envelope)=={'compressed','decoded','data_base64'},'closed complete payload')
 compressed=base64.b64decode(envelope['data_base64'],validate=True)
 need(base64.b64encode(compressed).decode()==envelope['data_base64']and pin(compressed)==envelope['compressed']and len(compressed)<=1048576,'full bounded canonical compressed payload')
 z=zlib.decompressobj();raw=z.decompress(compressed,16<<20);need(not z.unconsumed_tail,'original16MiB decoded bound');raw+=z.flush()
 need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(raw)==envelope['decoded'],'one complete zlib stream and exact EOF')
 need(raw.decode().encode()==raw,'full UTF8 payload');data=json.loads(raw);need(enc(data)==raw,'canonical complete JSON without duplicate keys')
 need(set(data)=={'schema','files'}and data['schema']=='r54.page-stack.supervised65-exact-controls.v1'and set(data['files'])==set(EXACT_FILES)and len(data['files'])==13,'all13 closed control files')
 files={}
 for name,entry in data['files'].items():
  n=pathlib.PurePosixPath(name);need(str(n)==name and not n.is_absolute()and '..'not in n.parts and '\\'not in name,'canonical relative member')
  need(set(entry)=={'bytes','sha256','whole_utf8'},'complete control record');b=entry['whole_utf8'].encode()
  need(pin(b)=={k:entry[k]for k in('bytes','sha256')}=={k:EXACT_FILES[name][k]for k in('bytes','sha256')},'whole exact control '+name)
  need(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==EXACT_FILES[name]['git_blob'],'complete Git blob '+name);files[name]=b
 request=json.loads(files['REQUEST.ready.json']);launch=json.loads(files['LAUNCH.ready.json'])
 need(request['ready']is True and request['schema']=='r54.page-stack.complete110.supervised-original65-request.v1'and request['resource']==dict(timeout_seconds=600,memory_max_bytes=4<<30),'actual original65 ready and resources')
 need(request['output']==str(Path(OUTPUT_ROOT).with_name(Path(OUTPUT_ROOT).name.replace('-controls-','-actual-',1)))and request['qualification']is None and request['full_SOURCE_admission']is None,'fresh separate65 output and no inherited qualification')
 need(launch['args']==['-I','-S','-B',OUTPUT_ROOT+'/SUPERVISED_ORIGINAL65.py']and launch['stdin'].encode()==files['REQUEST.ready.json']and launch['timeout_seconds']==600 and launch['memory_max_bytes']==4<<30 and launch['nice']==0 and launch['env']=={}and launch['host']=='ai395'and launch['executable']=='/usr/bin/python3','whole exact original65 launch')
 need('cpu_quota_percent'not in launch and 'cpu_quota'not in launch,'original no-quota declaration')
 original=files['ORIGINAL_PAGE_CURSOR_SUPERVISED65.py'];current=files['SUPERVISED_ORIGINAL65.py'];inv=json.loads(files['COMPLETE_CONTROLLER_INVERSE.json'])
 need(pin(original)==dict(bytes=19396,sha256='fc4bedc5644a18fab5feedf04312a7b95394a1cac380302c832db7c2a6da610b')and inv['before']==pin(original)and inv['after']==pin(current)and len(inv['edits'])==26,'entire original26-step controller derivation')
 value=original
 for e in inv['edits']:
  a,b=e['before_utf8'].encode(),e['after_utf8'].encode();at=e['offset'];need(pin(value)==e['input']and value.count(a)==1 and value[at:at+len(a)]==a,'whole original controller edit');value=value[:at]+b+value[at+len(a):];need(pin(value)==e['output'],'complete controller intermediate')
 need(value==current,'entire derived controller')
 for e in reversed(inv['edits']):
  a,b=e['before_utf8'].encode(),e['after_utf8'].encode();at=e['offset'];need(value[at:at+len(b)]==b,'exact reverse controller range');value=value[:at]+a+value[at+len(b):]
 need(value==original,'whole original19396 restored')
 need(len(inv['preserved_blocks'])==3,'all3 original computational blocks')
 for block in inv['preserved_blocks']:
  b=block['whole_utf8'].encode();need(original.count(b)==current.count(b)==1 and pin(b)==block['identity'],'complete original block unchanged')
 def take(row):
  prefix=OUTPUT_ROOT+'/'
  if row['path'].startswith(prefix):
   name=row['path'][len(prefix):];need(name in files and pin(files[name])=={k:row[k]for k in('bytes','sha256')},'exact pending installed row');return files[name]
  return read(row['path'],row)
 syntax={}
 for name,b in files.items():
  if name.endswith('.py'):ast.parse(b,filename=name);compile(b,name,'exec');syntax[name]=pin(b)
 scope={'__name__':'_complete_new_tool_authority','__file__':OUTPUT_ROOT+'/TOOL_AUTHORITY.py'}
 exec(compile(files['TOOL_AUTHORITY.py'],scope['__file__'],'exec',dont_inherit=True,optimize=0),scope)
 authority=scope['verify'](take,request['tool_authority']);need(request['linker']==authority['candidate'],'real candidate path and identity')
 index=json.loads(take(request['source_index']));source=index['source82']
 original_builder=take(source['tools/current_runtime/build.py']);original_inspector=take(source['tools/stack_budget/inspect_stack.py'])
 derived,builder_relation=scope['builder_relation'](take,request,original_builder,original_inspector)
 need(derived==files['tools/current_runtime/build.py'],'physical executed builder same full bytes')
 return files,syntax,authority,builder_relation

need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,'original isolated assertion-enabled installation')
qraw=sys.stdin.buffer.read(1048577);need(pin(qraw)==REQUEST_PIN,'whole frozen65 installation request');q=json.loads(qraw);need(enc(q)==qraw,'entire canonical request')
out=Path(OUTPUT_ROOT);phase='prepare';sys.addaudithook(audit)
need(out.is_absolute()and out.parent.is_dir()and out.parent.resolve(strict=True)==out.parent and not os.path.lexists(out),'new exact control directory only')
files,syntax,authority,builder_relation=payload(q)
phase='publish';out.mkdir(mode=0o700);written={n:put(out/n,b)for n,b in sorted(files.items())}
for n,r in written.items():need(read(r['path'],r)==files[n],'whole13 installed output readback')
tree(out,{n:pin(b)for n,b in files.items()});finish_watch()
argv=Path('/proc/self/cmdline').read_bytes().split(b'\0');need(argv[-1]==b''and len(argv)==7 and argv[1:5]==[b'-I',b'-S',b'-B',b'-c'],'actual isolated installer invocation')
put(out/'INSTALLER.py',argv[5]);put(out/'INSTALL_REQUEST.json',qraw)
ap=put(out/'PRE_EXECUTION_TOOL_AUTHORITY.json',enc(authority))
report=dict(schema='r54.page-stack.supervised65-installation.actual.v1',status='PASS_ACTUAL_LINKER_BOUND_ORIGINAL65_CONTROLS_ONLY',files=written,python_AST_and_compile=syntax,controller_inverse_steps=26,builder_inverse_steps=1,whole_original_core_blocks=3,whole53_tool_outputs=True,all15_tool_inputs=True,actual_tool_authority=ap,executed_builder_relation=builder_relation,complete_inputs=watch,resources=q['resources'],native_processes_started=0,new_application_identity=None,numerical_qualification=None,SOURCE_qualification=None)
rp=put(out/'REPORT.json',enc(report));hp=put(out/'HANDOFF.json',enc(dict(status=report['status'],report=rp,ready_native_launch=written['LAUNCH.ready.json'],new_application_identity=None,numerical_qualification=None,SOURCE_qualification=None)))
need({p.relative_to(out).as_posix()for p in out.rglob('*')if p.is_file()}==set(files)|{'INSTALLER.py','INSTALL_REQUEST.json','PRE_EXECUTION_TOOL_AUTHORITY.json','REPORT.json','HANDOFF.json'},'closed18 physical output files')
finish_watch()
for p in(out,out.parent):
 fd=os.open(str(p),os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(fd)
 finally:os.close(fd)
signal.alarm(0)
print(json.dumps(dict(status=report['status'],report=rp,handoff=hp,files=len(written),python_AST=len(syntax),actual_tool_job=authority['job_id']),sort_keys=True),flush=True)
