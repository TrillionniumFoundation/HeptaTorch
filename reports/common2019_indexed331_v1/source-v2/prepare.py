"""Stage the complete original indexed331 gate against the admitted current2019 source."""
import ast,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
PARENT=Path("/home/qian-qi/heptatorch-1b03-index866-current2019-src-v3")
ROOT=Path("/home/qian-qi/heptatorch-1b03-indexed331-current2019-src-v2")
REPO=ROOT/"repository"
BUILD=Path("/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/native")
OBSERVATION=Path("/home/qian-qi/heptatorch-1b03-invalid-suffix-protocol-observation-v1/complete-observation-readback.json")
os.umask(0o077)
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p,expected=None):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink(),str(p)
 raw=p.read_bytes();z=p.lstat()
 assert all(getattr(a,k)==getattr(z,k)for k in("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),str(p)
 assert expected is None or sha(raw)==expected,str(p)
 return raw
def pin(p):
 b=read(p);return dict(bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(Path(p).stat().st_mode))
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
def put(p,b,mode=0o600):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 p.chmod(mode)
def defs(raw):
 lines=raw.splitlines(keepends=True)
 return {n.name:b"".join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def checks(raw):
 return [ast.dump(n,include_attributes=False)for n in ast.walk(ast.parse(raw))if isinstance(n,ast.Call)and
 ((isinstance(n.func,ast.Attribute)and n.func.attr=="check")or(isinstance(n.func,ast.Name)and n.func.id in("require","need")))]
def module(path,name):
 raw=read(path);spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
payload_raw=sys.stdin.buffer.read();payload=json.loads(payload_raw)
assert set(payload)=={"helper","runner","native","fixed_files","authority","previous_preparation"}
space=os.statvfs(ROOT.parent);assert space.f_bavail*space.f_frsize>=5*(1<<30)
ROOT.mkdir(exist_ok=False);REPO.mkdir()
put(ROOT/"preparation.py",sys.argv[1].encode())
put(ROOT/"preparation-input.json",payload_raw)
prior=payload["previous_preparation"];prior_status=json.loads(prior["status"]);prior_streams=json.loads(prior["streams"])
assert prior_status["state"]=="failed"and prior_status["exit_code"]==1 and prior_status["output_complete"]and prior_status["output_durable"]
assert prior_streams["stdout"]["eof"]and prior_streams["stderr"]["eof"]and "FileNotFoundError" in prior_streams["stderr"]["text"]
dump(ROOT/"previous-source-preparation-failure.json",prior)
for key in("core","protocol"):
 state=json.loads(payload["authority"][key+"_status"]);streams=json.loads(payload["authority"][key+"_streams"])
 assert state["state"]=="succeeded"and state["exit_code"]==0 and state["output_complete"]and state["output_durable"]and state["terminal_publication_confirmed"]
 assert streams["stdout"]["eof"]and streams["stderr"]["eof"]and streams["stderr"]["bytes_hex"]==""
parent_raw=read(PARENT/"derivation.json","f574f848caab0981bf2e47422b44e2698072038e031175c1da24e570a270e715")
parent=json.loads(parent_raw);assert len(parent["files"])==parent["source_files"]==502
put(ROOT/"parent-derivation.json",parent_raw)
for name,row in parent["files"].items():
 p=PARENT/"repository"/name;assert pin(p)==row
 put(REPO/name,read(p,row["sha256"]),row["mode"])
 assert pin(REPO/name)==row
added_original_files=[]
for name,expected in payload["fixed_files"].items():
 p=REPO/"tests/indexed_f32"/name
 if not p.exists():
  put(p,expected["text"].encode(),0o644);added_original_files.append(p.relative_to(REPO).as_posix())
 raw=read(p)
 assert raw==expected["text"].encode(),("original file differs from fixed Git commit",name)
 assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==expected["blob"],name
runner_before=payload["runner"]["before"].encode();native_before=payload["native"]["before"].encode()
put(ROOT/"original-run.py",runner_before,0o644);put(ROOT/"original-native.py",native_before,0o644)
edits_record={}
for name,relative,only in (("runner","tests/indexed_f32/run.py",["profile"]),("native","tests/indexed_f32/native.py",["transaction","controls"])):
 change=payload[name];before=change["before"].encode();after=change["after"].encode();forward=before;inverse=after
 assert read(REPO/relative)==before
 for edit in change["edits"]:
  old,new=edit["before"].encode(),edit["after"].encode();assert forward.count(old)==1;forward=forward.replace(old,new,1)
 for edit in reversed(change["edits"]):
  old,new=edit["before"].encode(),edit["after"].encode();assert inverse.count(new)==1;inverse=inverse.replace(new,old,1)
 assert forward==after and inverse==before
 bdefs,adefs=defs(before),defs(after);assert set(bdefs)==set(adefs)
 changed=[n for n in bdefs if bdefs[n]!=adefs[n]];assert changed==only,(name,changed)
 assert all(bdefs.get(n)==adefs.get(n)for n in("main","qualify","reference","Observer"))
 if name=="native":assert checks(before)==checks(after)
 p=REPO/relative;mode=stat.S_IMODE(p.stat().st_mode);p.write_bytes(after);p.chmod(mode)
 edits_record[name]=dict(path=relative,original_filename="original-"+("run"if name=="runner"else"native")+".py",
  before=pin(ROOT/("original-"+("run"if name=="runner"else"native")+".py")),after=pin(p),
  edits=change["edits"],whole_forward_and_inverse_exact=True,changed_definitions=changed,
  main_qualify_reference_and_Observer_unchanged=True)
put(REPO/"tests/common2019_indexed331_v1/source_binding.py",payload["helper"].encode(),0o644)
observed_raw=read(OBSERVATION,"2f05fe4dfbe50a279e676102c6b663993c1a30f7dd121e48ed0f1fc6fca8f30b")
observed=json.loads(observed_raw)
assert observed["status"]=="PASS_COMPLETE_BOUNDED_OPCODE_OBSERVATION_REPLAY"
assert observed["actual_statuses"]=={"125":1,"127":10,"65534":4,"65535":4}
assert observed["complete_failed_packet_owner_rollback"]and observed["original_probe_remains_failed"]
put(ROOT/"protocol-observation.json",observed_raw)
sys.path.insert(0,str(REPO/"tests"))
runner=module(REPO/"tests/indexed_f32/run.py","indexed331_complete_original_preflight")
inputs=runner.Inputs()
built=runner.profile(REPO,BUILD,"1d921763bdf6b848bfb155420547b9466716cfdf7dadbab2a726f1d9b5f9dbae",inputs)
relation=module(REPO/"tests/common2019_indexed331_v1/source_binding.py","indexed331_complete_source_relation")
source=inputs.bind(BUILD/"runtime.hepta","0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6")
restored,proof=relation.restore(source,inputs.bind)
assert sha(restored)=="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
assert len(runner.CASES)==331
inputs.finish()
dump(ROOT/"source-proof.json",proof);dump(ROOT/"preflight-inputs.json",inputs.files)
files={p.relative_to(REPO).as_posix():pin(p)for p in sorted(REPO.rglob("*"))if p.is_file()}
assert set(files)==set(parent["files"])|{"tests/indexed_f32/"+n for n in payload["fixed_files"]}|{"tests/common2019_indexed331_v1/source_binding.py"}
assert len(files)==len(parent["files"])+len(added_original_files)+1
changed_files=sorted(n for n in parent["files"]if files[n]!=parent["files"][n])
assert changed_files==[n for n in ["tests/indexed_f32/native.py","tests/indexed_f32/run.py"]if n in parent["files"]]
for name,row in parent["files"].items():assert pin(PARENT/"repository"/name)==row
assert read(PARENT/"derivation.json")==parent_raw
report=dict(status="PREPARED_COMPLETE_INDEXED331_SOURCE_NOT_RUN",schema="heptatorch.indexed331.actual2019.derivation.v1",
 fixed_original_source_commit="3bc597535a2ae28accddfaa514e4490d0933196a",fixed_original_files=payload["fixed_files"],
 parent_source_root=str(PARENT),parent_derivation=pin(ROOT/"parent-derivation.json"),source_files=len(files),files=files,
 added_original_files=added_original_files,previous_preparation_failure_retained=pin(ROOT/"previous-source-preparation-failure.json"),
 original331_numerical_cases_unchanged=True,original_reference_unchanged=True,
 original_main_and_qualify_bodies_unchanged=True,all56_control_assertions_and_full_rollback_predicates_unchanged=True,
 original193_actual_autograd_cases_unchanged=True,original3_real_allocation_recovery_cases_unchanged=True,
 original_300_second_reference_budget_unchanged=True,original_334_session_census_unchanged=True,
 runner_adaptation=edits_record["runner"],protocol_control_adaptation=edits_record["native"],
 source_proof=pin(ROOT/"source-proof.json"),protocol_observation=pin(ROOT/"protocol-observation.json"),
 helper=pin(REPO/"tests/common2019_indexed331_v1/source_binding.py"),
 actual_complete_original_profile_preflight=True,build_sha256="1d921763bdf6b848bfb155420547b9466716cfdf7dadbab2a726f1d9b5f9dbae",
 actual_source_sha256=built["source_sha256"],actual_native_sha256=built["native_sha256"],
 protocol_negative_operands_changed={"125":65535},unknown_error_code_unchanged=4,
 all_original_native_check_AST_unchanged=True,source_only=True,Torch_executed=False,native_executed=False,
 runtime_qualified=False,full_pytorch_rewrite_complete=False)
dump(ROOT/"derivation.json",report)
print(json.dumps(dict(status=report["status"],source_files=len(files),derivation=pin(ROOT/"derivation.json"),
 source_proof=report["source_proof"],runner=edits_record["runner"]["after"],native=edits_record["native"]["after"],
 helper=report["helper"],added_original_files=added_original_files,original_cases=331,required_native_sessions=334,changed_parent_files=changed_files),sort_keys=True),flush=True)
