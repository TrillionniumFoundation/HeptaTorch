import ast,hashlib,json,os,shutil,stat,sys,types
from pathlib import Path
OLD=Path("/home/qian-qi/heptatorch-1b03-public2541-current2019-src-v3")
TARGET=Path("/home/qian-qi/heptatorch-1b03-public2541-current2019-src-v4")
V1="tests/common2019_public_f64_arithmetic2541_v1"
V2="tests/common2019_public_f64_arithmetic2541_jsonproof_v2"
def need(x,m):
 if not x:raise ValueError(m)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path):
 a=path.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"ordinary single-link input")
 b=path.read_bytes();z=path.lstat()
 need((a.st_dev,a.st_ino,a.st_size,a.st_mode,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mode,z.st_mtime_ns,z.st_ctime_ns),"complete unchanged source")
 return b
def pin(path):
 b=read(path);return dict(bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(path.stat().st_mode))
def dump(path,obj):
 with path.open("x")as f:f.write(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+"\n")
need(shutil.disk_usage(TARGET.parent).free>=2*1024**3,"complete independent source-stage budget")
oldraw=read(OLD/"derivation.json");need(sha(oldraw)=="76755bc756df9bbc74a3a8a5f8f03b3e5b450dc0feec669268902ef5587b79be","entire exact previous507-file stage")
old=json.loads(oldraw);need(len(old["files"])==507 and old["repository"]==str(OLD/"repository"),"original source population")
diagnostic=Path("/home/qian-qi/heptatorch-1b03-public2541-proof-serialization-diagnostic-v1/report.json")
diagraw=read(diagnostic);diag=json.loads(diagraw)
need(diag["status"]=="PASS_IDENTIFIED_ONLY_PROVENANCE_TUPLE_LIST_MISMATCH"and diag["tuple_to_list_count"]==112
 and diag["original_report_sha256"]=="b4cefa24c6e839078bcfffb2c0a79729b44cf39ae397a2ec2c59cd62abc55e78"
 and diag["regenerated_whole_source_proof_json_equals_actual_before_native_after"]
 and diag["all_other_source_proof_values_unchanged"]and all(diag["all_other_original_complete_report_admission_predicates"].values()),"complete actual mismatch diagnosis")
TARGET.mkdir(exist_ok=False);repo=TARGET/"repository";repo.mkdir()
(TARGET/"prepare.py").write_text(sys.orig_argv[-1]);(TARGET/"previous-derivation.json").write_bytes(oldraw)
for name,wanted in old["files"].items():
 source=OLD/"repository"/name;need(pin(source)==wanted,"every original507 source file")
 dest=repo/name;dest.parent.mkdir(parents=True,exist_ok=True)
 with dest.open("xb")as f:f.write(read(source))
 dest.chmod(wanted["mode"]);need(pin(dest)==wanted,"complete independent copy")
for name in("original-run.py","run-inverse.json"):
 (TARGET/("previous-"+name)).write_bytes(read(OLD/name))
original=read(OLD/"original-run.py");need(sha(original)=="3a3b94a106af23972dc18177bfb4ab996e0d87351a3f49412ca85ed4a53b0e3b","whole frozen original2541 runner")
(TARGET/"original-run.py").write_bytes(original)
edits={}
def derive(name,replacements):
 oldbody=read(repo/V1/name);text=oldbody.decode();rows=[]
 for before,after in replacements:
  need(before!=after and text.count(before)==1 and after not in text,"one complete explicit source replacement "+name)
  text=text.replace(before,after,1);rows.append(dict(before=before,after=after))
 raw=text.encode();reverse=text
 for edit in reversed(rows):
  need(reverse.count(edit["after"])==1,"whole inverse multiplicity")
  reverse=reverse.replace(edit["after"],edit["before"],1)
 need(reverse.encode()==oldbody,"complete original helper restored")
 ast.parse(raw);compile(raw,str(repo/V2/name),"exec",dont_inherit=True,optimize=0)
 path=repo/V2/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw);path.chmod(0o644)
 edits[name]=dict(original=pin(repo/V1/name),current=pin(path),edits=rows,whole_original_source_inverse_exact=True)
 return raw
binding=derive("source_binding.py",[("arguments=operands,path=path))","arguments=json.loads(json.dumps(operands,allow_nan=False)),path=path))")])
need(edits["source_binding.py"]["original"]["sha256"]=="5ab4e6299e8acbce5d40214022d7837cc50383e0147b497a8ecb1b8a8eb6bdd0","exact actually failed provenance producer")
derivation=derive("derive.py",[(V1+"/source_binding.py",V2+"/source_binding.py")])
m=types.ModuleType("public2541_jsonproof_exact_runner_derivation");m.__file__=str(repo/V2/"derive.py")
exec(compile(derivation,m.__file__,"exec",dont_inherit=True,optimize=0),m.__dict__)
runner,run_inverse=m.derive_run(original)
oldrunner=read(repo/"tests/public_f64_arithmetic/run.py")
need(oldrunner.count((V1+"/source_binding.py").encode())==1 and
 oldrunner.replace((V1+"/source_binding.py").encode(),(V2+"/source_binding.py").encode(),1)==runner,"only source-proof module route differs in complete original runner")
def defs(raw):
 lines=raw.splitlines(keepends=True)
 return {n.name:b"".join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
a,b=defs(oldrunner),defs(runner)
need({n for n in a if a[n]!=b[n]}=={"source_inverse"},"all numeric Owner resource main qualifier and reference function bodies unchanged")
(repo/"tests/public_f64_arithmetic/run.py").write_bytes(runner)
dump(TARGET/"run-inverse.json",run_inverse)
derive("support.py",[('RUNNER_SHA="4914261657795747042c152a8dec06c3abf3ed8a7df20aa0013b09b9b237cd37"','RUNNER_SHA="'+sha(runner)+'"'),
 (V1+"/derive.py",V2+"/derive.py")])
derive("driver.py",[(V1+"/support.py",V2+"/support.py"),("fcntl.flock(lock,fcntl.LOCK_EX)","fcntl.flock(lock,fcntl.LOCK_SH)")])
for name in("domain.py","context.json"):
 p=repo/V2/name;p.write_bytes(read(repo/V1/name));p.chmod(stat.S_IMODE((repo/V1/name).stat().st_mode))
 need(read(p)==read(repo/V1/name),"complete frozen supplemental observer and explicit context preserved")
files={}
for path in sorted(repo.rglob("*")):
 if path.is_file():files[path.relative_to(repo).as_posix()]=pin(path)
need(len(files)==513,"complete507 inherited plus six new adapter files")
for name,wanted in old["files"].items():
 need(pin(OLD/"repository"/name)==wanted,"complete previous507-file source remains unchanged")
 if name!="tests/public_f64_arithmetic/run.py":need(files[name]==wanted,"every other inherited source file unchanged")
proof=dict(schema="heptatorch.public2541.json-proof-source-successor.v2",original_stage_sha256=sha(oldraw),
 actual_diagnostic_sha256=sha(diagraw),diagnosed_tuple_list_paths=112,source_edits=edits,
 complete_original_source_helpers_recoverable_by_explicit_inverse=True,run_module_route_only_changed=True,
 original_main_qualify_reference_Observer_and_allocation_function_bodies_unchanged=True,
 numerical_predicates_modified=False,original_Owner_predicates_modified=False,production_HIA_modified=False,
 private_lock_same_existing_inode_new_reader_mode="LOCK_SH",original_sanitized_reference_environment_unchanged=True,
 external_Torch_cache_environment_not_claimed=True,original_failed_attempt_preserved=True)
dump(TARGET/"json-proof-source-inverse.json",proof)
# This only executes the complete source relation. The fresh driver must still
# perform the full117 physical build reader before and after every actual run.
path=repo/"tests/public_f64_arithmetic/run.py";r=types.ModuleType("public2541_jsonproof_source_only");r.__file__=str(path);sys.modules[r.__name__]=r
exec(compile(read(path),str(path),"exec",dont_inherit=True,optimize=0),r.__dict__)
inputs=r.Inputs();current=json.loads(read(Path("/home/qian-qi/heptatorch-1b03-public2541-current2019-run-v1/complete-current2019-before.json")))
built=dict(source_sha256="0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6",
 native_sha256="babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c",functions=2019,common2019_complete_binding=current)
relation=r.source_inverse(built,inputs)
need(relation==json.loads(json.dumps(relation,sort_keys=True,allow_nan=False)),"entire new source proof is exactly JSON stable")
previous_relation=json.loads(read(Path("/home/qian-qi/heptatorch-1b03-public2541-current2019-run-v1/complete-source-before.json")))
need(relation==previous_relation,"every previous source-witness value retained after exact tuple-list serialization correction")
inputs.recheck();dump(TARGET/"complete-source-proof.json",relation)
report=dict(schema="heptatorch.public2541.current2019.staged-source.v2",status="PREPARED_ORIGINAL2541_COMMON2019_NOT_RUN",
 repository=str(repo),files=files,source_files=len(files),inherited_source_files=507,new_adapter_files=6,
 original_sha256=sha(original),runner_sha256=sha(runner),run_inverse_sha256=sha(read(TARGET/"run-inverse.json")),
 source_helper_inverse_sha256=sha(read(TARGET/"json-proof-source-inverse.json")),
 complete_actual_source_relation_sha256=sha(read(TARGET/"complete-source-proof.json")),
 previous_native_attempt_not_relabelled=True,source_proof_exactly_JSON_stable=True,
 complete_previous_observed_source_witness_values_unchanged=True,
 complete_original_main_and_qualify_unchanged=True,
 original_cases=2541,original_protocol_controls=82,original_genuine_allocation_recoveries=4,
 reference_timeout_seconds=600,native_timeout_seconds=3600,
 original_numerical_and_Owner_predicates_unchanged=True,
 source_relation_uses_retained_parent_build_report_only=True,full117_actual_binding_pending_in_fresh_driver=True,
 native_executed=False,Torch_executed=False)
dump(TARGET/"derivation.json",report)
for name,wanted in old["files"].items():need(pin(OLD/"repository"/name)==wanted,"all previous source bytes and modes remain exact after full new source relation")
for name,wanted in files.items():need(pin(repo/name)==wanted,"complete new source census remains stable after source relation")
print(json.dumps(dict(status=report["status"],repository=str(repo),source_files=len(files),stage_sha256=sha(read(TARGET/"derivation.json")),
 source_relation_sha256=report["complete_actual_source_relation_sha256"],runner_sha256=sha(runner),
 source_binding_sha256=files[V2+"/source_binding.py"]["sha256"],driver_sha256=files[V2+"/driver.py"]["sha256"],
 source_witness_JSON_stable=True,all_original_numeric_and_Owner_predicates_unchanged=True,native_executed=False),sort_keys=True))
