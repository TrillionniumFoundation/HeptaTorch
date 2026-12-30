import ast,base64,hashlib,json,os,pathlib,resource,signal,stat,sys,zlib
from pathlib import Path
F=('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns');watch={}
REQUEST_PIN={'bytes': 322112, 'sha256': 'ad544b1bb98c45d887f32cd19d2dd183d53a2f9c6258c6ab57d64dc3c3b943f1'}
OUTPUT_ROOT='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-copy-phase64-probe-controls-v1'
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
 need(set(q)=={'schema','root','package','external','controller_resources'},'closed installation request')
 need(q['schema']=='r54.copy-phase64.probe-installation.v1'and q['root']==OUTPUT_ROOT,'fixed create-only probe root')
 need(q['controller_resources']==dict(cpu_seconds=15,alarm_seconds=30,memory_bytes=256<<20,outer_seconds=35,nice=19),'original pure materialization limits')
 envelope=q['package'];need(set(envelope)=={'compressed','decoded','data_base64'},'closed compressed input')
 compressed=base64.b64decode(envelope['data_base64'],validate=True)
 need(pin(compressed)==envelope['compressed']and len(compressed)<=1048576,'complete bounded compressed payload')
 z=zlib.decompressobj();raw=z.decompress(compressed,16<<20)
 need(not z.unconsumed_tail,'decoded payload within fixed16MiB');raw+=z.flush()
 need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(raw)==envelope['decoded'],'complete single stream, no trailing bytes')
 need(raw.decode('utf-8').encode('utf-8')==raw,'whole UTF8 payload')
 data=json.loads(raw)
 need(enc(data)==raw,'canonical whole JSON has no duplicate keys or trailing text')
 need(set(data)=={'schema','files','manifest','runner_inverse','readme'}and data['schema']=='r54.copy-phase64.complete-probe-install-payload.v1','closed complete payload')
 files={}
 for name,entry in data['files'].items():
  p=pathlib.PurePosixPath(name)
  need(not p.is_absolute()and '..'not in p.parts and p.as_posix()==name and all(part not in('','.','..')for part in name.split('/')),'ordinary exact relative file')
  need(name not in files and name not in('REPORT.json','HANDOFF.json','INSTALLER.py','INSTALL_REQUEST.json'),'one declared input file')
  need(set(entry)=={'bytes','sha256','whole_utf8'},'closed whole UTF8 file record')
  value=entry['whole_utf8'].encode();need(pin(value)=={k:entry[k]for k in('bytes','sha256')},'complete file pin: '+name);files[name]=value
 manifest=data['manifest'];need(files['CONTROLS.json']==enc(manifest),'entire manifest exact canonical byte form')
 expected={name.removeprefix('payload/'):pin(b)for name,b in files.items()if name.startswith('payload/')}
 need(manifest['files']==expected and manifest['root']==OUTPUT_ROOT+'/payload'and manifest['families']=={'copy112':112,'fixed208':208},'all payload files exactly represented')
 before,after=inverse_whole(data['runner_inverse']);need(after==files['payload/RUN_PROBE.py'],'runner whole inverse binds actual staged file')
 def functions(raw):
  lines=raw.decode().splitlines(keepends=True)
  return{n.name:''.join(lines[n.lineno-1:n.end_lineno]).encode()for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
 old,new=functions(before),functions(after)
 need(all(old[n]==new[n]for n in('pin','enc','read','put','tree','finish_watch')),'all six original physical helpers byte-identical')
 inverse_count=1
 for name,b in files.items():
  if name.endswith('WHOLE_INVERSE.json'):
   inverse_whole(json.loads(b));inverse_count+=1
 plan=json.loads(files['payload/FIXED208_PLAN.json'])
 inv=json.loads(files['payload/FIXED208_PLAN_WHOLE_INVERSE.json']);original=json.loads(inv['before']['whole_utf8'])
 need(pin(inv['before']['whole_utf8'].encode())==manifest['original_fixed208_plan'],'original full208 plan pinned')
 original['owner_path']=OUTPUT_ROOT+'/payload/helpers/owner_observer.py';need(plan==original and len(plan['cases'])==208,'all original208 fields retained')
 copyplan=json.loads(files['payload/COPY112_PLAN.json']);need(len(copyplan['cases'])==copyplan['count']==112 and len({c['id']for c in copyplan['cases']})==112,'full new112 plan')
 syntax={}
 for name,b in files.items():
  if name.endswith('.py'):ast.parse(b,filename=name);compile(b,name,'exec');syntax[name]=pin(b)
 roles=('copy112-torch','copy112-legacy','copy112-current','fixed208-torch','fixed208-legacy','fixed208-current','copy112-matching')
 for role in roles:
  qn='requests/'+role+('.ready.json'if role.endswith('-torch')else'.unbound.json')
  ln='launches/'+role+('.ready.json'if role.endswith('-torch')else'.unbound.json')
  rq=json.loads(files[qn]);launch=json.loads(files[ln])
  need(rq['role']==role and rq['ready']is role.endswith('-torch')and rq['reference']is None,'native unbound until new actual reference')
  need(rq['controls']==dict(path=OUTPUT_ROOT+'/CONTROLS.json',**pin(files['CONTROLS.json'])),'request exactly binds entire control manifest')
  need(launch['stdin']==files[qn].decode()and launch['args']==['-I','-S','-B',OUTPUT_ROOT+'/payload/RUN_PROBE.py'],'complete new child request/entry')
  need(launch['timeout_seconds']==420 and launch['memory_max_bytes']==4<<30 and launch['nice']==19 and launch['env']=={},'explicit new outer420/4GiB/Nice19 wrapper')
  need('cpu_quota_percent'not in launch and 'cpu_quota'not in launch,'no CPU quota added')
 return files,manifest,syntax,inverse_count

qraw=sys.stdin.buffer.read();need(pin(qraw)==REQUEST_PIN,'entire frozen probe installation request')
q=json.loads(qraw);out=Path(OUTPUT_ROOT);phase='prepare';sys.addaudithook(audit)
need(out.is_absolute()and out.parent.is_dir()and out.parent.resolve(strict=True)==out.parent and not out.exists(),'new exact control directory only')
files,manifest,syntax,inverse_count=payload(q)
S=json.loads(read(q['external']['source_index']['path'],q['external']['source_index']))
CR=json.loads(read(q['external']['cold_report']['path'],q['external']['cold_report']))
M=json.loads(read(q['external']['machine_report']['path'],q['external']['machine_report']))
need(len(S['source82'])==82 and len(S['client14'])==len(S['canonical_client14'])==14 and len(S['limits'])==14,'complete current110 source metadata')
need(CR['status']=='PASS_FRESH_ORIGINAL65_DIAGNOSTIC_BUILD'and CR['source_index']==q['external']['source_index']
 and CR['all65_children_completed']is True and len(CR['children'])==65,'actual complete original65')
need(M['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY'and M['units_decoded']==64
 and M['source_index']==q['external']['source_index']and M['native']==CR['native']and M['original65']==CR['build'],'exact current machine source/native/build relationship')
need(CR['native']['bytes']<=S['limits']['image_bytes']==16777216,'unchanged original16MiB image cap')
finish_watch();phase='publish';out.mkdir(mode=0o700)
written={n:put(out/n,b)for n,b in sorted(files.items())}
for n,row in written.items():need(read(row['path'],row)==files[n],'complete installed file readback')
tree(out/'payload',manifest['files']);finish_watch()
argv=Path('/proc/self/cmdline').read_bytes().split(b'\0');need(argv[-1]==b''and len(argv)==7 and argv[1:5]==[b'-I',b'-S',b'-B',b'-c'],'actual frozen Python installation invocation')
put(out/'INSTALLER.py',argv[5]);put(out/'INSTALL_REQUEST.json',qraw)
report=dict(schema='r54.copy-phase64.probe-installation.actual.v1',status='PASS_COMPLETE_PROBE_CONTROLS_ONLY',files=written,
 python_AST_and_compile=syntax,complete_whole_inverses=inverse_count,original_fixed208=208,new_copy112=112,
 existing_source=q['external'],complete_inputs=watch,reference_executed=False,native_executed=False,
 all_five_native_requests_unbound=True,resources=q['controller_resources'],qualification=None)
rp=put(out/'REPORT.json',enc(report));hp=put(out/'HANDOFF.json',enc(dict(status=report['status'],report=rp,
 ready_reference_launches=[written['launches/'+n+'.ready.json']for n in('copy112-torch','fixed208-torch')],
 five_native_requests_unbound=True,qualification=None)))
print(json.dumps(dict(status=report['status'],report=rp,handoff=hp,files=len(written),python_AST=len(syntax)),sort_keys=True),flush=True)
