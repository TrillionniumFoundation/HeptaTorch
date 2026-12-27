"""Validate the immutable CI17 v2 package and all changed parent bindings."""
import ast,hashlib,json,os,pathlib,resource,signal,sys,time,types
P=pathlib.Path;q=json.loads("".join(sys.argv[1:]));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(60);t=time.monotonic();root=P(q["root"]);root.mkdir(parents=True);repo=root/"repository"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
fixed={}
for n,s in q["files"].items():
 p=P(n);assert not p.is_absolute()and ".."not in p.parts
 b=s.encode()
 if n.endswith(".py"):ast.parse(b,filename=n);compile(b,n,"exec")
 fixed[n]=put(repo/p,b)
oldroot=P(q["original_root"]);reader=(oldroot/"controls/ORIGINAL_CI15.py").read_bytes();assert pin(reader)==q["parent_reader"]
U=types.ModuleType("_ci17_v2_frozen_package_reader");U.__file__=str(oldroot/"controls/ORIGINAL_CI15.py");exec(compile(reader,U.__file__,"exec"),U.__dict__)
pkg,files=U.verify_package(repo,q["declaration"]);cfg=U.parse(files["INPUTS.json"]);prior=q["old_cfg"]
parent=P(q["parent_root"])/"repository"
for name,expected in cfg["original_ci16"]["files"].items():
 path=P(cfg["original_ci16"]["namespace"])/name;raw=U.read(parent/path,expected);fixed[str(path)]=put(repo/path,raw)
p16,p16files=U.verify_package(repo,cfg["original_ci16"]);cfg16=U.parse(p16files["INPUTS.json"]);pres=U.parse(files["PRESERVED_ORIGINAL16.json"])
assert files["RUN_CI17.py"]==q["old_runner"].encode()
for k in prior:
 if k not in("namespace","workflow","original_ci16","preserved_workflows"):assert cfg[k]==prior[k],k
assert set(cfg)==set(prior)|{"parent_reader_repair"}
assert pres["whole_run_utf8"].encode()==p16files["RUN_CI16.py"]and pres["whole_inputs_utf8"].encode()==p16files["INPUTS.json"]
assert pres["whole_workflow_utf8"].encode()==U.read(repo/cfg16["workflow"]["path"],cfg16["workflow"])
assert pres["all_original_files"]==cfg["original_ci16"]["files"]and pres["old_file_edits"]==[]and pres["added_stage"]==cfg["stages"][0]
assert cfg["stage_count"]==17 and cfg["stage_budget_sum_seconds"]==3360 and cfg["workflow_timeout_minutes"]==cfg16["workflow_timeout_minutes"]==60
assert cfg16["stage_count"]==16 and cfg16["stage_budget_sum_seconds"]==3180
assert cfg["limits"]==cfg16["limits"] and cfg["supervisor"]==cfg16["supervisor"]and cfg["observer"]==cfg16["observer"]
for row in cfg["preserved_workflows"]+[cfg["workflow"]]:U.read(repo/row["path"],row)
assert cfg["parent_reader_repair"]["original_job_status"]=="FAIL_UNCHANGED"
R=dict(schema="r47.ci17.canonical-parent-package-preflight.v2",status="PASS_PACKAGE_AND_FROZEN_PARENT_BINDINGS",files=fixed,new_package_manifest_and_lock=True,parent_manifest_and_lock=True,all17_original_stage_commands_and_resources_unchanged=True,CI17_runner_byte_identical=True,source_package_pins_byte_identical=True,corrected_CI16_parent=cfg["original_ci16"],original_failed_run_status="FAIL_UNCHANGED",source_executed=False,compiler_executed=False,native_executed=False,new_GitHub_execution=False,elapsed_seconds=time.monotonic()-t)
b=(json.dumps(R,sort_keys=True,indent=2)+"\n").encode();r=put(root/"REPORT.json",b);print(json.dumps(dict(status=R["status"],report=r,elapsed_seconds=R["elapsed_seconds"]),sort_keys=True))
