#!/usr/bin/env python3
"""Independent selected-output86 successor for explicit archive custody; source candidate only."""
import argparse,importlib.util,platform,sys,traceback,types
import hashlib,json,os,pathlib,stat,signal,time
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
watch={}
BUDGET=None
ACTIVE=False
CUSTODY=None
FILE_LIMIT=64<<20
TREE_LIMIT=1<<30
WORKER_SECONDS=900
PROFILE="main64-retained-archive-selected-output-v1"
INPUT_SCHEMA="heptatorch.retained-r46.archive-selected-output-input.v1"
REPORT_SCHEMA="heptatorch.retained-r46.archive-selected-output-report.v1"
SAVED_STATUS="PASS_ARCHIVE_SELECTED_OUTPUT_SAVED_REQUIRING_INDEPENDENT_READ"
READ_STATUS="PASS_COMPLETE_ARCHIVE_SELECTED_OUTPUT_READBACK"
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,expected=None):
 assert BUDGET is not None;BUDGET.check()
 p=pathlib.Path(p);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  s=os.fstat(f.fileno());assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and 0<=s.st_size<=FILE_LIMIT
  physical={k:str(getattr(s,k))for k in FIELDS};b=f.read()
  assert physical=={k:str(getattr(os.fstat(f.fileno()),k))for k in FIELDS}
 assert physical=={k:str(getattr(p.lstat(),k))for k in FIELDS}and len(b)==s.st_size
 if expected is not None:assert pin(b)=={k:expected[k]for k in("bytes","sha256")},str(p)
 BUDGET.check()
 row={**pin(b),"physical":physical};assert str(p)not in watch or watch[str(p)]==row;watch[str(p)]=row
 return b
def stable():
 for p,row in list(watch.items()):read(p,row)
def members(p):
 result=[]
 for d,ds,fs in os.walk(p,followlinks=False):
  assert all(not(pathlib.Path(d)/n).is_symlink()for n in ds)
  result.extend(str((pathlib.Path(d)/n).relative_to(p))for n in fs)
 return sorted(result)
def put(p,b,mode=0o644):
 assert len(b)<=FILE_LIMIT;BUDGET.check()
 p=pathlib.Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 os.chmod(p,mode);assert read(p)==b
 return {"path":str(p),**pin(b)}

PREFIX="continuation/main64_recovery_archive_selected_output_v1/"
def identity(raw):
 return dict(**pin(raw),blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())
def decode(raw):
 def pairs(items):
  result={}
  for key,value in items:
   assert key not in result,"duplicate JSON key";result[key]=value
  return result
 def constant(value):raise ValueError("non-finite JSON number: "+value)
 return json.loads(raw.decode("utf-8"),object_pairs_hook=pairs,parse_constant=constant)
def rel(value):
 assert type(value)is str and value and str(pathlib.PurePosixPath(value))==value
 p=pathlib.PurePosixPath(value);assert p.parts and not p.is_absolute()and".."not in p.parts and"."not in p.parts
 return value
def fact(path):
 path=pathlib.Path(path);raw=read(path)
 return dict(path=str(path),identity=identity(raw),physical=watch[str(path)]["physical"])
def fixed(path,expected):
 assert type(expected["bytes"])is int and expected["bytes"]>=0
 raw=read(path,expected)
 if"blob_sha"in expected:assert identity(raw)["blob_sha"]==expected["blob_sha"],str(path)
 return raw
def save(path,value):
 raw=enc(value);put(path,raw,0o600);assert decode(read(path))==value
 return fact(path)
def norm(value):return{k:value[k]for k in("bytes","sha256")}
def complete_roots(files,expected):
 assert type(files)is dict and type(expected)is dict and expected
 for name in files:rel(name)
 for name,e in expected.items():
  rel(name);assert type(e["bytes"])is int and e["bytes"]>=0 and type(e["sha256"])is str and len(e["sha256"])==64
 anchor=sorted(expected)[0];roots=[]
 for name,row in sorted(files.items()):
  if not name.endswith("/"+anchor)or norm(row)!=norm(expected[anchor]):continue
  prefix=name[:-len(anchor)]
  actual={key[len(prefix):]:norm(value)for key,value in files.items()if key.startswith(prefix)}
  if actual=={key:norm(value)for key,value in expected.items()}:roots.append(prefix.rstrip("/"))
 if not roots:raise ValueError("no complete exact retained source root")
 return sorted(set(roots))
def selection_controls():
 one=dict(bytes=1,sha256="a"*64);two=dict(bytes=2,sha256="b"*64);expected={"a":one,"nested/b":two};base={"public/one/a":one,"public/one/nested/b":two}
 cases=[
 ("complete-set",base,["public/one"]),
 ("complete-identical-aliases",{**base,"public/two/a":one,"public/two/nested/b":two},["public/one","public/two"]),
 ("changed-body",{**base,"public/one/nested/b":one},None),
 ("missing-leaf",{"public/one/a":one},None),
 ("unknown-extra-leaf",{**base,"public/one/unbound":one},None),
 ("partial-suffix-is-not-a-root",{"public/one/a":one,"public/elsewhere/nested/b":two},None)]
 result=[]
 for name,files,wanted in cases:
  try:observed=complete_roots(files,expected)
  except ValueError as error:
   assert wanted is None;result.append(dict(name=name,status="REJECTED",error=dict(type=type(error).__name__,message=str(error))))
  else:assert wanted==observed;result.append(dict(name=name,status="ACCEPTED",roots=observed))
 return result
def load(raw,path,name):
 module=types.ModuleType(name);module.__file__=str(path)
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
 return module
def stopped(supervisor,directory,receipt,command,timeout):
 saved=decode(read(directory/"runner.json"))
 assert saved==receipt and saved["argv"]==command and saved["timeout_seconds"]==timeout
 assert saved["started"]is True and type(saved["exit_code"])is int and saved["exit_code"]==0
 assert saved["stdout_EOF"]is True and saved["stderr_EOF"]is True and saved["forced_cleanup"]is False
 assert not saved.get("timed_out")and"execution_error"not in saved
 assert saved["cleanup_errors"]==[]and saved["running_descendants_after_cleanup"]==[]and saved["terminated_process_groups"]==[]
 assert saved["termination_method"]=="exact-PID-starttime-and-pidfd-signals"
 streams={}
 for name in("stdout","stderr"):
  raw=read(directory/("runner."+name),dict(bytes=saved[name+"_bytes"],sha256=saved[name+"_sha256"]))
  streams[name]=fact(directory/("runner."+name))
  if name=="stderr":assert raw==b""
 table=supervisor.process_table()
 for row in saved["tracked_processes"]:
  now=table.get(row["pid"])
  assert now is None or now["start_ticks"]!=row["start_ticks"]or now["state"]in("Z","X")
 return dict(fact=fact(directory/"runner.json"),value=saved,streams=streams,stopped_exact_PID_incarnations=True)
def select_group(M,current,restored,expected,destination,role,writing):
 roots=complete_roots(M["files"],expected);chosen=roots[0];root=restored/chosen
 assert members(root)==sorted(expected);rows=[]
 for name,e in sorted(expected.items()):
  key=chosen+"/"+name;original=M["files"][key];assert norm(original)==norm(e)
  raw=fixed(restored/key,e);before=fact(restored/key)
  assert current[key]["physical"]==before["physical"]and norm(current[key])==norm(e)
  mode=int(original["physical"]["st_mode"])&0o777
  if writing:put(destination/name,raw,mode)
  else:assert fixed(destination/name,e)==raw
  assert int(fact(destination/name)["physical"]["st_mode"])&0o777==mode
  rows.append(dict(role=role,relative_path=name,complete_retained_roots=roots,chosen_original_member=key,original_manifest_entry=original,retained_source_fact=before,current_source_fact=fact(destination/name)))
 assert members(destination)==sorted(expected)
 return rows,dict(role=role,source_roots=roots,selected_root=chosen,output=str(destination))

CUSTODY_PROGRAM={"path":"continuation/main64_recovery_archive_custody_v1/archive_custody.py","blob_sha":"09699a21309518a93072a4fa57166c6c0e001c18","bytes":44197,"sha256":"7dbdd49f4d510ea29d51ce0b966ee5c3775722b318917b96dbcb9b60668dd178"}
CUSTODY_INPUT={"path":"continuation/main64_recovery_archive_custody_v1/input.json","blob_sha":"0085efc1a066d89b2fa3957923b7ceca5c36f745","bytes":48144,"sha256":"ea66bcfb2dd875a42a58f429f83d2f74674b2f7d582ad29e3eb2609fc5939e0e"}
ORIGINAL_INPUT={"blob_sha":"fb88c198b157e29f4fb35192c63645e95b31cae3","bytes":38984,"path":"continuation/retained_r46_hardsigmoid_source_v1/recovery-input.json","sha256":"389dd353a2f8abf675005356958030a6fcfb942d46f7aa4205cb2c8be3d5782d"}

class WorkerBudget:
 def __init__(self):self.end=time.monotonic()+WORKER_SECONDS
 def check(self):assert time.monotonic()<=self.end,"original900-second selected worker limit"

def worker_bind(repository,retained_root,count_root,input_path,input_sha256):
 global CUSTODY
 R,T,S=(pathlib.Path(x).absolute()for x in(repository,retained_root,count_root))
 assert all(p.is_dir()and str(p)==os.path.abspath(p)and not any(x.is_symlink()for x in(p,*p.parents))for p in(R,T,S))
 assert len({R,T,S})==3 and all(a not in b.parents for a in(R,T,S)for b in(R,T,S)if a!=b)
 assert pathlib.Path.cwd()==R
 ip=pathlib.Path(input_path).absolute();assert ip==R/PREFIX/"input.json"
 ir=read(ip);assert identity(ir)["sha256"]==input_sha256;I=decode(ir);assert ir==enc(I)
 assert I["schema"]==INPUT_SCHEMA and I["profile"]==PROFILE
 assert I["original_recovery_input"]==ORIGINAL_INPUT and I["custody_program"]==CUSTODY_PROGRAM and I["custody_input"]==CUSTODY_INPUT
 assert I["limits"]==dict(worker_seconds=900,custody_seconds=600,outer_retained_seconds=2040,file_bytes=FILE_LIMIT,tree_bytes=TREE_LIMIT,console_bytes=2<<20)
 assert I["actual_native_execution_requested"]is False
 original=decode(fixed(R/ORIGINAL_INPUT["path"],ORIGINAL_INPUT))
 assert original["schema"]=="heptatorch.retained-r46.source-recovery-input.v1"and original["actual_native_execution_requested"]is False
 assert original["source_output_directory"]=="source70"and original["client_output_directory"]=="hardsigmoid-client14"and original["toolchain_output_directory"]=="toolchain"
 assert original["source_recovery_parent_timeout_seconds"]==900 and original["retained_restore_timeout_seconds"]==600
 expected_files={e["path"]:e for e in original["files"]}
 for row in(ORIGINAL_INPUT,CUSTODY_PROGRAM,CUSTODY_INPUT,I["program"]):
  assert row["path"]not in expected_files or expected_files[row["path"]]==row
  expected_files[row["path"]]=row
 assert I["files"]==[expected_files[k]for k in sorted(expected_files)]
 assert I["program"]["path"]==PREFIX+"recover_selected.py"and pathlib.Path(__file__).absolute()==R/I["program"]["path"]
 own={}
 for e in I["files"]:
  name=rel(e["path"]);assert name not in own;raw=fixed(R/name,e);own[name]=raw
  if name.endswith(".py"):compile(raw,str(R/name),"exec",dont_inherit=True,optimize=0)
 assert identity(own[I["program"]["path"]])=={k:I["program"][k]for k in("bytes","sha256","blob_sha")}
 ci=decode(own[CUSTODY_INPUT["path"]]);assert ci["program"]==CUSTODY_PROGRAM and ci["original_recovery_input"]==ORIGINAL_INPUT
 assert ci["retained_files"]==original["retained_files"]and ci["retained_commit"]==original["retained_commit"]
 CUSTODY=load(own[CUSTODY_PROGRAM["path"]],R/CUSTODY_PROGRAM["path"],"_fixed_archive_custody_selected_worker")
 assert CUSTODY.PROFILE=="main64-retained-archive-custody-v1"and CUSTODY.CAP_SECONDS==600
 assert CUSTODY.FILE_LIMIT==FILE_LIMIT and CUSTODY.TREE_LIMIT==TREE_LIMIT and CUSTODY.RECOVERY_WORKER_SECONDS==900 and CUSTODY.OUTER_RETAINED_SECONDS==2040
 assert CUSTODY.OUTPUT_RELATIVE=="recovery/recovered/original-restore"
 O=S/"recovery/recovered";assert all(O!=p and O not in p.parents and p not in O.parents for p in(R,T))
 return dict(repository=R,retained=T,count_root=S,output=O,input=I,input_path=ip,original=original,custody_input=ci,own=own)

def original_contract(B):
 R,T,I=B["repository"],B["retained"],B["original"]
 contract=decode(fixed(T/I["fixed"]["contract"]["path"],I["fixed"]["contract"]))
 index=decode(fixed(T/I["fixed"]["index"]["path"],I["fixed"]["index"]))
 assert contract["after_source70"]==I["source70"]and len(I["source70"])==70
 assert contract["after_client14"]==I["hardsigmoid_client14"]and len(I["hardsigmoid_client14"])==14
 for role,e in I["toolchain"].items():assert norm(e)==contract[role]
 assert index["archive"]==I["archive"]and index["manifest"]==I["manifest"]and len(index["parts"])==65
 assert index["files"]==I["complete_original_files"]==5771 and index["raw_bytes"]==I["complete_original_file_bytes"]==213102862
 assert index["unique_contents"]==I["complete_unique_contents"]==2708 and index["unique_bytes"]==I["complete_unique_content_bytes"]==136045862
 assert index["restore_entry"]==norm(I["fixed"]["restore"])
 assert read(T/".git/HEAD")==(I["retained_commit"]+"\n").encode()
 return contract,index

def custody_readback(B,writing):
 R,T,S,O=B["repository"],B["retained"],B["count_root"],B["output"]
 original=B["original"];sp=original["programs"]["supervisor"]
 supervisor=load(B["own"][sp["path"]],R/sp["path"],"_archive_selected_original_supervisor")
 python=pathlib.Path(sys.executable).resolve()
 args=(str(R),str(T),str(S),str(R/CUSTODY_INPUT["path"]),CUSTODY_INPUT["sha256"])
 command=[str(python),"-I","-S","-B",str(R/CUSTODY_PROGRAM["path"]),"run","--repository",str(R),"--retained-root",str(T),"--count-root",str(S),"--input",str(R/CUSTODY_INPUT["path"]),"--input-sha256",CUSTODY_INPUT["sha256"]]
 runner=O/"custody-process"
 if writing:
  assert not runner.exists();runner.mkdir(mode=0o700)
  receipt=supervisor.execute(command,runner,600,cwd=R,mirror_stderr=False)
 else:
  assert runner.is_dir()
  receipt=decode(read(runner/"runner.json"))
 complete_receipt=stopped(supervisor,runner,receipt,command,600)
 BUDGET.check()
 observed=CUSTODY.read(*args)
 BUDGET.check()
 assert observed["status"]==CUSTODY.READ_STATUS and observed["profile"]==CUSTODY.PROFILE
 assert observed["independent_read_completed"]is True and observed["independent_read_required"]is False
 packet=dict(status=CUSTODY.SAVED_STATUS,profile=CUSTODY.PROFILE,report=observed["report"]["fact"],independent_read_completed=False,independent_read_required=True,selected_output86_created_or_verified=False,output_tree_bytes=observed["output_tree_bytes"])
 assert read(runner/"runner.stdout")==CUSTODY.encode(packet)
 value=observed["report"]["value"];rp=observed["report"]["fact"]
 assert rp["path"]==str(O/"original-restore/REPORT.json")and fixed(pathlib.Path(rp["path"]),rp["identity"])==CUSTODY.encode(value)
 assert value["schema"]==CUSTODY.REPORT_SCHEMA and value["status"]==CUSTODY.REPORT_STATUS
 assert value["logical_files"]==5771 and value["logical_bytes"]==213102862 and value["unique_payloads"]==2708 and value["unique_payload_bytes"]==136045862
 assert value["selected_original_files_count"]==86 and value["selected_original_bytes"]==31367337
 for name in("all_archive_payloads_fully_decoded","all_logical_aliases_hashed_from_actual_payload","complete_original_manifest_raw_preserved","complete_member_order_and_alias_mapping_retained","selected_original_bytes_modes_and_nine_physical_fields_verified"):
  assert value[name]is True,name
 for name in("original_5771_independent_physical_contract_satisfied","old_restore_report_status_reused","selected_output86_created_or_verified","future_selected_output_worker_connected","source_recovery_driver_connected","Q_provider_connected","HIA_executed","native_execution","cold_build_executed","numerical_qualification","previous_qualification_transferred"):
  assert value[name]is False,name
 retained=value["authority"]["retained_files"]
 assert set(retained)=={e["path"]for e in original["retained_files"]}and len(retained)==68
 for e in original["retained_files"]:
  item=retained[e["path"]]
  assert item["path"]==str(T/e["path"])and item["identity"]=={k:e[k]for k in("bytes","sha256","blob_sha")}
 assert value["authority"]["retained_checkout_head"]["path"]==str(T/".git/HEAD")
 assert value["authority"]["count_root"]==str(S)and value["authority"]["custody_output"]==str(O/"original-restore")
 manifest=decode(fixed(O/"original-restore/ORIGINAL_FILES.json",original["manifest"]))
 selection_pin=value["selected_original_files"]
 assert selection_pin["path"]==str(O/"original-restore/SELECTED_ORIGINAL_FILES.json")
 selected_value=decode(fixed(pathlib.Path(selection_pin["path"]),selection_pin["identity"]))
 assert selected_value["schema"]=="heptatorch.retained-r46.selected-original-files.v1"and selected_value["current_physical_count"]==86
 assert selected_value["selected_output_entities_created_or_verified"]is False
 selected_facts=selected_value["files"];plan=B["custody_input"]["fixed_selected_original"]
 assert set(selected_facts)==set(plan)and len(selected_facts)==86
 current={}
 for name,row in selected_facts.items():
  assert row["path"]==str(O/"original-restore/restored"/rel(name))
  assert norm(row["identity"])==norm(manifest["files"][name])==norm(plan[name])
  fixed(pathlib.Path(row["path"]),row["identity"]);assert fact(pathlib.Path(row["path"]))["physical"]==row["physical"]
  current[name]=dict(**norm(row["identity"]),physical=row["physical"])
 assert len(manifest["files"])==5771 and sum(e["bytes"]for e in manifest["files"].values())==213102862
 return observed,complete_receipt,manifest,current

def select_tools(M,current,restored,expected,contract,destination,writing):
 selected=[]
 for role,e in sorted(expected.items()):
  assert norm(e)==contract[role]
  aliases=sorted(name for name,row in M["files"].items()if norm(row)==norm(e));assert aliases,"complete fixed retained toolchain body"
  chosen=aliases[0];assert chosen in current
  body=fixed(restored/chosen,e);before=fact(restored/chosen);assert before["physical"]==current[chosen]["physical"]
  target=destination/rel(e["file"])
  if writing:put(target,body,0o755)
  else:assert fixed(target,e)==body
  assert int(fact(target)["physical"]["st_mode"])&0o777==0o755
  selected.append(dict(role=role,relative_path=e["file"],complete_original_aliases=aliases,chosen_original_member=chosen,original_manifest_entry=M["files"][chosen],retained_source_fact=before,current_source_fact=fact(target)))
 assert members(destination)==sorted(e["file"]for e in expected.values())
 return selected

def invocation_record(B,writing):
 R,T,O,I=B["repository"],B["retained"],B["output"],B["original"]
 python=pathlib.Path(sys.executable).resolve();read(python)
 actual=dict(cwd=str(R),interpreter=fact(python),python_version=sys.version,architecture=platform.machine(),isolated=True,no_site=True,no_bytecode=True,retained_checkout_head=fact(T/".git/HEAD"),input=fact(B["input_path"]),old_development_interpreter=I["original_native_interpreter"],historical_interpreter_identity_is_not_claimed=True)
 path=O/"invocation.json"
 if writing:
  value=dict(actual,argv=list(sys.argv),api="run",api_arguments=dict(repository=str(R),retained_root=str(T),count_root=str(B["count_root"]),input=str(B["input_path"]),input_sha256=identity(read(B["input_path"]))["sha256"]))
  save(path,value)
 else:
  value=decode(read(path))
  assert all(value[k]==v for k,v in actual.items())
  assert value["api"]=="run"and type(value["argv"])is list and all(type(v)is str and"\0"not in v for v in value["argv"])
  assert value["api_arguments"]==dict(repository=str(R),retained_root=str(T),count_root=str(B["count_root"]),input=str(B["input_path"]),input_sha256=identity(read(B["input_path"]))["sha256"])
 return value

def exact_output_members(B,complete):
 I,O=B["original"],B["output"]
 wanted={"original-restore/"+name for name in(CUSTODY.ARCHIVE,CUSTODY.MANIFEST,CUSTODY.LEDGER,CUSTODY.SELECTION,CUSTODY.REPORT)}
 wanted.update("original-restore/restored/"+name for name in B["custody_input"]["fixed_selected_original"])
 for group,key in((I["source_output_directory"],"source70"),(I["client_output_directory"],"hardsigmoid_client14")):
  wanted.update(group+"/"+name for name in I[key])
 wanted.update(I["toolchain_output_directory"]+"/"+row["file"]for row in I["toolchain"].values())
 wanted.update(("invocation.json","complete-current-readback.json"))
 wanted.update("custody-process/"+name for name in("runner.json","runner.stdout","runner.stderr"))
 if complete:wanted.update(("report.json","summary.json"))
 names,total=CUSTODY.inventory(O,BUDGET)
 assert names==sorted(wanted)
 assert len(names)==(184 if complete else 182)
 return total

def calculate_selected(B,writing):
 R,T,O,I=B["repository"],B["retained"],B["output"],B["original"]
 contract,index=original_contract(B)
 invocation=invocation_record(B,writing)
 controls=selection_controls()
 custody,custody_process,M,current=custody_readback(B,writing)
 restored=O/"original-restore/restored";selected=[];groups=[]
 for role,expected,directory in(("source70",I["source70"],I["source_output_directory"]),("hardsigmoid-client14",I["hardsigmoid_client14"],I["client_output_directory"])):
  rows,group=select_group(M,current,restored,expected,O/rel(directory),role,writing);selected.extend(rows);groups.append(group)
 selected.extend(select_tools(M,current,restored,I["toolchain"],contract,O/rel(I["toolchain_output_directory"]),writing))
 assert len(selected)==86 and {r["chosen_original_member"]for r in selected}==set(current)
 compiled=[]
 for row in selected:
  if row["relative_path"].endswith(".py"):
   path=pathlib.Path(row["current_source_fact"]["path"]);body=fixed(path,row["current_source_fact"]["identity"])
   compile(body,str(path),"exec",dont_inherit=True,optimize=0);compiled.append(fact(path))
 priority=[]
 for name in I["priority_source_paths"]:
  path=O/rel(I["source_output_directory"])/rel(name);fixed(path,I["source70"][name])
  priority.append(dict(relative_path=name,complete_original_source=fact(path)))
 stable()
 snapshot=dict(schema="heptatorch.retained-r46.archive-selected-current-readback.v1",files=dict(watch),scope="Selected originals/current outputs and bound worker files. Archive logical5771 is separately proven by complete fresh custody readback; this is not a5771 physical-file table.")
 readback_path=O/"complete-current-readback.json"
 if writing:readback=save(readback_path,snapshot)
 else:
  assert read(readback_path)==enc(snapshot)
  readback=fact(readback_path)
 report=dict(schema=REPORT_SCHEMA,status="PASS_COMPLETE_ARCHIVE_SELECTED_CURRENT_SOURCE_ONLY",profile=PROFILE,
  input=fact(B["input_path"]),invocation=invocation,archive_custody_readback=custody,archive_custody_process=custody_process,
  original_manifest=fact(O/"original-restore/ORIGINAL_FILES.json"),fixed_retained_git_inputs=custody["report"]["value"]["authority"]["retained_files"],
  selected_file_count=86,selected_original_file_count=86,current_output_file_count=86,source70_count=70,hardsigmoid_client14_count=14,retained_toolchain_count=2,
  selected_rows=selected,complete_source_groups=groups,complete_current_readback=readback,complete_compiled_source_files=compiled,
  selector_controls=controls,selector_control_count=len(controls),priority_source_readback=priority,
  all_selected_bytes_and_physical_facts_rechecked=True,selected_original_and_current_outputs_complete=True,
  actual_original_restore_executed=False,old5771_physical_contract_claimed=False,original_restore_PASS_reused=False,
  actual_HIA_compilation=False,actual_HIA_execution=False,retained_HIA_image_executed=False,historical_numerical_qualification_transferred=False,full_PyTorch_complete=False,
  original_limits=dict(worker_seconds=900,custody_seconds=600,outer_retained_seconds=2040,file_bytes=FILE_LIMIT,tree_bytes=TREE_LIMIT),
  same_count_root=str(B["count_root"]),future_driver_provider_Q_connected=False,old_process_receipt_claimed=False)
 if writing:
  exact_output_members(B,False)
  rp=save(O/"report.json",report)
 else:
  assert read(O/"report.json")==enc(report)
  rp=fact(O/"report.json")
 summary=dict(schema="heptatorch.retained-r46.archive-selected-source-summary.v1",status=report["status"],profile=PROFILE,report=rp,source70_count=70,hardsigmoid_client14_count=14,retained_toolchain_count=2,selector_control_count=len(controls),actual_HIA_compilation=False,actual_HIA_execution=False,historical_numerical_qualification_transferred=False,old5771_physical_contract_claimed=False,driver_provider_Q_connected=False)
 if writing:sp=save(O/"summary.json",summary)
 else:
  assert read(O/"summary.json")==enc(summary)
  sp=fact(O/"summary.json")
 total=exact_output_members(B,True);stable();assert exact_output_members(B,True)==total;BUDGET.check()
 return dict(status=SAVED_STATUS if writing else READ_STATUS,profile=PROFILE,report=dict(fact=rp,value=report),summary=dict(fact=sp,value=summary),independent_read_completed=not writing,independent_read_required=writing,output=str(O),output_tree_bytes=total,actual_HIA_or_native_qualification=False)

def operation(repository,retained_root,count_root,input_path,input_sha256,writing):
 global BUDGET,ACTIVE,CUSTODY
 assert not ACTIVE,"one worker operation per module context"
 assert __debug__ and sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 ACTIVE=True;BUDGET=WorkerBudget();watch.clear()
 try:
  B=worker_bind(repository,retained_root,count_root,input_path,input_sha256)
  O=B["output"]
  if writing:
   assert not O.exists();O.mkdir(parents=True,mode=0o700)
  else:assert O.is_dir()
  return calculate_selected(B,writing)
 finally:
  watch.clear();CUSTODY=None;BUDGET=None;ACTIVE=False

def run(repository,retained_root,count_root,input_path,input_sha256):
 return operation(repository,retained_root,count_root,input_path,input_sha256,True)

def read_selected(repository,retained_root,count_root,input_path,input_sha256):
 return operation(repository,retained_root,count_root,input_path,input_sha256,False)

def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("mode",choices=("run","read"))
 for name in("repository","retained-root","count-root","input","input-sha256"):ap.add_argument("--"+name,required=True)
 a=ap.parse_args();assert signal.getitimer(signal.ITIMER_REAL)==(0.0,0.0)
 previous=signal.getsignal(signal.SIGALRM)
 def timeout(signum,frame):raise TimeoutError("original900-second selected worker budget")
 try:
  signal.signal(signal.SIGALRM,timeout);signal.setitimer(signal.ITIMER_REAL,WORKER_SECONDS)
  result=(run if a.mode=="run"else read_selected)(a.repository,a.retained_root,a.count_root,a.input,a.input_sha256)
  packet=dict(status=result["status"],profile=result["profile"],report=result["report"]["fact"],summary=result["summary"]["fact"],independent_read_completed=result["independent_read_completed"],independent_read_required=result["independent_read_required"],output_tree_bytes=result["output_tree_bytes"])
  raw=enc(packet);assert len(raw)<=2<<20;sys.stdout.buffer.write(raw);sys.stdout.buffer.flush();return 0
 except BaseException as error:
  packet=dict(status="FAIL_ARCHIVE_SELECTED_OUTPUT_PRESERVED",profile=PROFILE,error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()),no_INDEX_substitution=True,old5771_physical_contract_claimed=False)
  raw=enc(packet)
  if len(raw)>2<<20:raise
  sys.stderr.buffer.write(raw);sys.stderr.buffer.flush();return 1
 finally:
  signal.setitimer(signal.ITIMER_REAL,0);signal.signal(signal.SIGALRM,previous)

if __name__=="__main__":raise SystemExit(main())
