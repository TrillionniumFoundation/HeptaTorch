import hashlib,importlib.util,json,os,stat,subprocess,sys,time
from pathlib import Path
W=Path("/tmp/HeptaTorch-canonical3056-reference-v2-source-v1");R=W/"repository";H=R/"tests/unified_training3056_canonical_v1"
OUT=W/"source-check";OUT.mkdir(mode=0o700)
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),"complete source")
 b=p.read_bytes();z=p.lstat();need(all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable complete source");return b
def save(p,v):
 with p.open("x") as f:json.dump(v,f,sort_keys=True,indent=2);f.write("\n")
sources=sorted(p for p in R.rglob("*") if p.is_file())
before={str(p.relative_to(R)):pin(read(p)) for p in sources}
proof=json.loads(read(H/"reference-v2-derivation.json"));old=read(H/"run_reference.py");effective=old
need(pin(old)==proof["original"],"entire original reference coordinator")
for edit in proof["edits"]:
 a,b=edit["before"].encode(),edit["after"].encode();need(effective.count(a)==edit["occurrences"] and b not in effective,"complete forward");effective=effective.replace(a,b)
need(effective==read(H/"run_reference_v2.py") and pin(effective)==proof["effective"],"all new coordinator bytes")
inverse=effective
for edit in reversed(proof["edits"]):
 a,b=edit["before"].encode(),edit["after"].encode();need(inverse.count(b)==edit["occurrences"],"complete inverse occurrences");inverse=inverse.replace(b,a)
need(inverse==old and pin(read(H/"oracle_env.py"))==proof["environment_launcher"],"whole inverse and explicit launcher")
for p in sources:
 if p.suffix==".py":compile(read(p),str(p),"exec",dont_inherit=True,optimize=0)
r=subprocess.run([sys.executable,"-I","-S","-B",str(H/"run_reference_v2.py"),"--help"],capture_output=True,timeout=20)
need(r.returncode==0 and r.stderr==b"","actual v2 complete CLI help")
save(OUT/"help.json",dict(exit_code=r.returncode,stdout=r.stdout.decode(),stderr=r.stderr.decode(),stdout_pin=pin(r.stdout),stderr_pin=pin(r.stderr),stdout_EOF=True,stderr_EOF=True))
resource_path=R/"tools/ci/common2699_original_groups_v1/resource.py"
need(pin(read(resource_path))==dict(bytes=7709,sha256="20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3"),"complete original resource")
need(pin(read(R/"tests/current_runtime_process.py"))==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"complete original supervisor")
s=importlib.util.spec_from_file_location("v2_env_original_resource",resource_path);resource=importlib.util.module_from_spec(s);s.loader.exec_module(resource)
limits=dict(schema="heptatorch.canonical3056.exec-env-source-control-budget.v1",startup_disk_bytes=512<<20,disk_reserve_bytes=256<<20,startup_memory_bytes=512<<20,memory_reserve_bytes=256<<20,group_output_cap_bytes=32<<20,stop_before_group_bytes=24<<20,sample_interval_seconds=1,timeout_seconds=20,native_and_Torch_executed=False)
need(resource.violation(resource.observation(OUT,OUT),limits,startup=True) is None,"bounded source control admission")
probe=OUT/"read_environment.py"
probe.write_text('import json,os,sys\nfrom pathlib import Path\nPath(sys.argv[1]).write_text(json.dumps({"capability":os.environ.get("ATEN_CPU_CAPABILITY"),"orig_argv":sys.orig_argv,"isolated":sys.flags.isolated,"no_site":sys.flags.no_site,"dont_write_bytecode":sys.dont_write_bytecode,"torch_imported":"torch" in sys.modules},sort_keys=True)+"\\n")\n')
processes={};observed={}
for phase,argv in (
 ("original-reset",[sys.executable,"-I","-B",str(probe),str(OUT/"original-reset.json")]),
 ("explicit-exec",[sys.executable,"-I","-S","-B",str(H/"oracle_env.py"),sys.executable,str(probe),str(OUT/"explicit-exec.json")])):
 os.environ["ATEN_CPU_CAPABILITY"]="deliberately-not-inherited"
 p=resource.execute(argv,OUT/phase,20,OUT,OUT,limits);processes[phase]=p
 need(p["exit_code"]==0 and p["stdout_EOF"] and p["stderr_EOF"] and p["stdout_bytes"]==p["stderr_bytes"]==0 and not p.get("resource_violation") and not p.get("timed_out") and not p["forced_cleanup"] and not p["cleanup_errors"] and not p["running_descendants_after_cleanup"],"whole original supervisor "+phase)
 v=json.loads(read(OUT/(phase+".json")));observed[phase]=v
 need(v["capability"]==(None if phase=="original-reset" else "avx2"),"actual environment propagation")
 need(v["isolated"]==1 and v["no_site"]==0 and v["dont_write_bytecode"] is True and v["torch_imported"] is False,"unchanged original isolated producer Python flags")
 need(v["orig_argv"]==[sys.executable,"-I","-B",str(probe),str(OUT/(phase+".json"))],"real interpreter argv from exec, never rewritten")
after={str(p.relative_to(R)):pin(read(p)) for p in sources};need(after==before,"all complete source bytes unchanged")
save(OUT/"report.json",dict(schema="heptatorch.canonical3056.reference-env-v2.source-check.v1",status="PASS_COMPLETE_SOURCE_INVERSE_AND_ACTUAL_EXEC_ENV_PROPAGATION",inputs_before=before,inputs_after=after,whole_original_coordinator_inverse=True,actual_environment_observations=observed,complete_original_process_receipts=processes,actual_cli_help=True,all_complete_source_inputs_unchanged=True,Torch_executed=False,native_executed=False,physical_P8_execution=False))
print(json.dumps(dict(status="PASS_COMPLETE_SOURCE_INVERSE_AND_ACTUAL_EXEC_ENV_PROPAGATION",source_files=len(sources),actual_processes=2,whole_original_inverse=True)),flush=True)
