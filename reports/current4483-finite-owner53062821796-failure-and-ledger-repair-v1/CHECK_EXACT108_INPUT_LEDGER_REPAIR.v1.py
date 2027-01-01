#!/usr/bin/env python3
"""Pure whole-input recovery; never calls the finite model or its main."""
import ast,hashlib,json,os,resource,signal,sys,time,types
from pathlib import Path
TOP=Path("/tmp/heptatorch-source-finite53062821796-recovery-v1")
REPO=TOP/"repo"
START=time.monotonic()
CPU=time.process_time()
resource.setrlimit(resource.RLIMIT_CPU,(90,90))
resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
def timeout(s,f):raise TimeoutError("source input preflight 120 seconds")
signal.signal(signal.SIGALRM,timeout);signal.alarm(120)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
plan=json.loads((TOP/"EXACT108_INPUT_PLAN.json").read_bytes())
assert len(plan)==108 and len({x["path"] for x in plan})==108 and len({x["git_blob_sha"]for x in plan})==107
transport_adjustments=[]
for row in plan:
    p=REPO/row["path"];b=p.read_bytes()
    if pin(b)!={k:row[k]for k in("bytes","sha256")}:
        assert b.endswith(b"\n") and pin(b[:-1])=={k:row[k]for k in("bytes","sha256")}
        prior=pin(b);p.write_bytes(b[:-1]);b=p.read_bytes()
        transport_adjustments.append({"path":str(p),"representation":"apply_patch-added-one-terminal-LF","before":prior,"after":pin(b),"exact_fixed_original_readback":True})
    assert pin(b)=={k:row[k]for k in("bytes","sha256")}and git(b)==row["git_blob_sha"]
raw=(TOP/"original-controller.py").read_bytes()
assert pin(raw)=={"bytes":22142,"sha256":"4166dd1f04b82176b3bc97a5e26b4409ce0d8165b4520ab028c7bcee4dbbd2e6"}
assert git(raw)=="75289afb9e6701d0463df391af1c33b19e885355"
m=types.ModuleType("unchanged_source_only_controller");m.__file__=str(TOP/"original-controller.py")
exec(compile(raw,m.__file__,"exec"),m.__dict__)
origin,orows=m.bind_delivery(REPO,m.ORIGIN_PREFIX,m.PINS["origin_delivery"],93)
finite,frows=m.bind_delivery(REPO,m.FINITE_PREFIX,m.PINS["finite_delivery"],15)
inputs=TOP/"restored";inputs.mkdir(mode=0o700)
runtime,restoration=m.restore_exact_runtime(REPO,origin,inputs)
assert m.pin(runtime.read_bytes())==m.PINS["runtime"]
python_sources=[]
for row in plan:
    if row["path"].endswith(".py"):
        b=(REPO/row["path"]).read_bytes();tree=ast.parse(b,filename=row["path"]);compile(tree,row["path"],"exec")
        python_sources.append({"path":row["path"],**pin(b),"parsed_only_no_import":True})
for path,before in list(m.WATCH.items()):
    b=m.whole(Path(path),before)
    assert m.WATCH[path]==before
elapsed=time.monotonic()-START;cpu=time.process_time()-CPU;rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024
assert elapsed<120 and cpu<90 and rss<2147483648
report={"schema":"heptatorch.current4483.finite-owner.actual-input-repair-preflight.v1","status":"PASS_EXACT108_INPUTS_TWO_ORIGINAL_LEDGERS_AND_COMPLETE263_MEMBER_RUNTIME_RECOVERY","actual_fixed_historical_head":"b9a872a3533cccbbec79c74fc2f64aaba35e6681","controller":pin(raw),"controller_git":git(raw),"controller_changed":False,"whole_input_paths":108,"unique_input_blobs":107,"logical_input_bytes":sum(x["bytes"]for x in plan),"origin_rows":orows,"finite_rows":frows,"restoration":restoration,"runtime":{"path":str(runtime),**m.pin(runtime.read_bytes())},"complete_watched_entities":list(m.WATCH.values()),"all_entities_reread_same_nine_fields":True,"syntax_only":python_sources,"transport_line_endings_restored":transport_adjustments,"elapsed_seconds":elapsed,"CPU_seconds":cpu,"maxrss_bytes":rss,"resource_readbacks":{"CPU":list(resource.getrlimit(resource.RLIMIT_CPU)),"AS":list(resource.getrlimit(resource.RLIMIT_AS))},"measured_within_original_component_limits":True,"aggregate_cgroup_admission":False,"resource_enforcement_claimed_from_readback_alone":False,"model_main_called":False,"original_finite_model_executed":False,"native_executed":False,"Core_gate_grant_issued":False,"full_SOURCE_admission":None}
out=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
with(TOP/"INPUT_PREFLIGHT_REPORT.json").open("xb")as f:f.write(out)
signal.alarm(0)
print(json.dumps({"status":report["status"],"report":pin(out),"elapsed_seconds":elapsed,"CPU_seconds":cpu,"maxrss_bytes":rss,"model_executed":False},sort_keys=True))
