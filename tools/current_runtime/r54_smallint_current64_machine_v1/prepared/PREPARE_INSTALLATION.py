"""Prepare one create-only installation and the exact original64 reader launch."""
import ast,hashlib,json,pathlib,types
R=pathlib.Path(__file__).resolve().parent;P=R/'prepared-final';B=R/'bound-final';I=R/'inputs';D=R/'installation'
D.mkdir(exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def blob(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(n,v):
 b=v if type(v)is bytes else enc(v)
 with(D/n).open('xb')as f:f.write(b)
 assert(D/n).read_bytes()==b
 return dict(name=n,**pin(b),git_blob=blob(b))
F=types.ModuleType('smallint_factory');exec(compile((P/'MACHINE_BINDING_FACTORY.py').read_bytes(),str(P/'MACHINE_BINDING_FACTORY.py'),'exec'),F.__dict__)
bundle=F.parse((P/'COMPLETE_PREPARED_CONTROL_BUNDLE.json').read_bytes());files={x['name']:x['whole_utf8'].encode()for x in bundle['files']}
for name in ['SUPERVISED65_START.raw.json','SUPERVISED65_STATUS.raw.json','SUPERVISED65_STREAMS.raw.json','CURRENT_MACHINE_READBACK.py','MACHINE_ADAPTATION.json','WHOLE_TARGET_INVERSE.json','REQUEST.ready.json','REQUEST_WHOLE_INVERSE.json','LAUNCH.ready.json','LAUNCH_WHOLE_INVERSE.json','CURRENT_READONLY_MACHINE_BINDING.unbound.py','READONLY_REQUEST.unbound.json','READONLY_WHOLE_INVERSE.unbound.json','FACTORY_REQUEST.ready.json','FACTORY_ACTUAL.json']:
 assert name not in files;files[name]=(B/name).read_bytes()
assert len(files)==25
q=F.parse(files['REQUEST.ready.json']);launch=F.parse(files['LAUNCH.ready.json']);actual=F.parse(files['FACTORY_ACTUAL.json'])
assert launch['stdin'].encode()==files['REQUEST.ready.json']and launch['args']==['-I','-S','-B','-c',files['CURRENT_MACHINE_READBACK.py'].decode()]
assert actual['native']==q['native']and actual['machine_executed']is False
rows=[dict(name=n,path=F.CONTROL+'/'+n,**pin(b),git_blob=blob(b),whole_utf8=b.decode())for n,b in sorted(files.items())]
payload=dict(schema='r54.smallint-classify.machine-readback.installation-bundle.v1',files=rows,file_count=len(rows),total_bytes=sum(len(b)for b in files.values()),actual_original65_job=actual['actual_cold']['job_id'],machine_executed=False)
payload_raw=enc(payload);put('BUNDLE.json',payload_raw)
fixed=dict(root=F.CONTROL,bundle=pin(payload_raw),files={n:dict(**pin(b),git_blob=blob(b))for n,b in sorted(files.items())},native=q['native'],source_index=q['source_index'],limits=q['limits'],machine_request=pin(files['REQUEST.ready.json']),machine_launch=pin(files['LAUNCH.ready.json']),python_count=7)
old=(I/'INSTALL.original.py').read_bytes();current=old;edits=[]
def replace(a,b,label):
 global current
 current,e=F.replacement(current,a,b,label);edits.append(e)
replace(b'"""Install exactly six frozen original65 controls and parse complete syntax."""',b'"""Install25 complete frozen smallint machine controls; execute no verifier."""','explicit current installation scope')
line=next(x for x in current.splitlines(keepends=True)if x.startswith(b'FIXED='))
replace(line,('FIXED=json.loads('+repr(json.dumps(fixed,separators=(',',':')))+')\n').encode(),'complete25 fixed original bytes and actual65 endpoints')
replace(b'raw=sys.stdin.buffer.read(1048577);need(pin(raw)==FIXED["bundle"],"entire frozen bundle")',('raw=sys.stdin.buffer.read('+str(len(payload_raw)+1)+');need(pin(raw)==FIXED["bundle"],"entire frozen bundle")').encode(),'exact bounded current payload length')
replace(b'q=parse(raw);need(len(q["files"])==3,"all six")',b'q=parse(raw);need(q["schema"]=="r54.smallint-classify.machine-readback.installation-bundle.v1"and len(q["files"])==q["file_count"]==25 and q["machine_executed"]is False,"all25 exact unexecuted controls")','exact current25 population')
replace(b'need(set(files)==set(FIXED["files"]),"closed six files")',b'need(set(files)==set(FIXED["files"])and sum(map(len,files.values()))==q["total_bytes"]and len(syntax)==FIXED["python_count"]==7,"closed25 complete controls and7 syntax checks")','complete25 closed files and seven original or new code files')
start=current.index(b'req=parse(files["REQUEST.ready.json"]);launch=parse(files["LAUNCH.ready.json"])\n')
end=current.index(b'root=ordinary(FIXED["root"]);',start)
after=b'''req=parse(files["REQUEST.ready.json"]);launch=parse(files["LAUNCH.ready.json"])
need(pin(files["REQUEST.ready.json"])==FIXED["machine_request"]and pin(files["LAUNCH.ready.json"])==FIXED["machine_launch"],"whole current machine request and launch")
need(launch["stdin"].encode()==files["REQUEST.ready.json"]and launch["args"]==["-I","-S","-B","-c",files["CURRENT_MACHINE_READBACK.py"].decode()],"exact whole-source machine launch")
need(req["ready"]is True and req["native"]==FIXED["native"]and req["source_index"]==FIXED["source_index"]and req["limits"]==FIXED["limits"]and len(req["limits"])==14,"all14 original bounds and genuine source/native endpoint")
need(req["native"]["bytes"]==req["limits"]["image_bytes"]==16777216 and req["execution"]==dict(cwd=str(Path(FIXED["root"]).parent),environment=dict(LC_ALL="C",PATH=""),wall_limit_seconds=600),"exact16MiB image and original reader execution profile")
need(launch["timeout_seconds"]==600 and launch["memory_max_bytes"]==4294967296 and launch["nice"]==19 and launch["env"]=={}and launch["cwd"]==str(Path(FIXED["root"]).parent)and "cpu_quota_percent"not in launch,"unchanged600s4GiB machine launch")
need(req["full_SOURCE_admission"]is None and req["numerical_qualification"]is None,"machine-only scope")
for key,name in(("readback_controller","CURRENT_MACHINE_READBACK.py"),("controller_adaptation","MACHINE_ADAPTATION.json"),("original_readback_controller","ORIGINAL_MACHINE_READBACK.py")):
 need(req[key]==dict(path=FIXED["root"]+"/"+name,**pin(files[name])),"complete installed machine dependency")
for key in("start","status","streams"):
 name="SUPERVISED65_"+key.upper()+".raw.json";need(req["cold_execution"][key]==dict(path=FIXED["root"]+"/"+name,**pin(files[name])),"complete original actual65 receipt")
factory=parse(files["FACTORY_REQUEST.ready.json"]);fact=parse(files["FACTORY_ACTUAL.json"])
need(factory["ready"]is True and fact["status"]=="PASS_GENUINE_ORIGINAL65_METADATA_BOUND_MACHINE_NOT_EXECUTED"and fact["machine_executed"]is False and fact["actual_cold"]==factory["actual_cold"]and fact["native"]==req["native"],"actual65-only factory fact")
for row in fact["input_rows"]:
 if row["path"].startswith(FIXED["root"]+"/"):
  name=row["path"][len(FIXED["root"])+1:];need(name in files and row==dict(path=FIXED["root"]+"/"+name,**pin(files[name])),"factory installed input closure")
readonly=parse(files["READONLY_REQUEST.unbound.json"])
need(readonly["actual_report"]is None and readonly["actual_proof"]is None and readonly["native"]==req["native"]and readonly["machine_request"]==dict(path=FIXED["root"]+"/REQUEST.ready.json",**pin(files["REQUEST.ready.json"])),"readonly qualification remains unbound")
'''
replace(current[start:end],after,'exact current machine and factory dependency checks without executing either')
line=next(x for x in current.splitlines(keepends=True)if x.startswith(b'report=dict('))
replace(line,b'report=dict(schema="r54.smallint-classify.machine-control-materialization.v1",status="PASS_EXACT25_CONTROLS_AND7_SYNTAX_ONLY",files=written,original_bundle=bundle,python_AST_and_compile=syntax,machine_resource=dict(cpu_seconds=600,outer_timeout_seconds=600,memory_max_bytes=4294967296,nice=19),materialization_resource=dict(cpu_seconds=15,alarm_seconds=30,outer_timeout_seconds=35,memory_max_bytes=268435456),compiler_executed=False,linker_executed=False,native_executed=False,source_binding_executed=False,machine_readback_executed=False,readonly_machine_replay_executed=False)\n','exact syntax-only report with separate unchanged machine resource')
replace(b'"closed eight-file root"',b'"closed25 controls plus original bundle and materialization report"','exact final directory description')
assert len(edits)==8
ast.parse(current);compile(current,'INSTALL.py','exec')
inv=F.source_inverse(old,current,edits,'r54.smallint-classify.machine-installation.complete-eight-edit-inverse.v1')
helper_start=old.index(b'def need(x,m):\n');helper_end=old.index(b'resource.setrlimit(')
assert current[current.index(b'def need(x,m):\n'):current.index(b'resource.setrlimit(')]==old[helper_start:helper_end]
assert b'resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)'in current
put('INSTALL.py',current);put('WHOLE_INSTALLER_INVERSE.json',inv)
install=dict(host='ai395',executable='/usr/bin/python3',args=['-I','-S','-B','-c',current.decode()],cwd=F.H,env={},stdin=payload_raw.decode(),timeout_seconds=35,memory_max_bytes=268435456,nice=19,idempotency_key='r54-smallint-original64-machine-controls-install-v1')
put('LAUNCH.json',install)
authority_start=files['CURRENT_MACHINE_READBACK.py'].index(b'CURRENT_NATIVE = ')
authority_end=files['CURRENT_MACHINE_READBACK.py'].index(b'need(sys.flags.isolated and sys.flags.no_site')
put('COMPLETE_SMALLINT_AUTHORITY.py.txt',files['CURRENT_MACHINE_READBACK.py'][authority_start:authority_end])
summary=dict(schema='r54.smallint-classify.machine-installation.prepared-review.v1',file_count=len(files),file_bytes=payload['total_bytes'],bundle=pin(payload_raw),installer=pin(current),installer_inverse=pin(enc(inv)),edits=len(edits),python_AST_count=7,original_safe_helper_region=pin(old[helper_start:helper_end]),original_helper_bytes_unchanged=True,create_only=True,all_final_files_read_back=True,H_execution_started=False,machine_execution_started=False)
put('PREPARED_REVIEW.json',summary)
print(json.dumps(summary,sort_keys=True))
