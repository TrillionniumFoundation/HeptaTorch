import hashlib,json,os,sys,types
from pathlib import Path
root=Path.cwd().resolve(strict=True)
scope=Path(os.environ["HIA_CANONICAL_NATIVE_SOURCE_DIR"]).resolve(strict=True)
def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest(),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def module(pin,name):
    raw=(root/pin["path"]).read_bytes()
    assert identity(raw)=={key:pin[key] for key in ("blob_sha","bytes","sha256")}
    value=types.ModuleType(name)
    value.__file__=str(root/pin["path"])
    exec(compile(raw,value.__file__,"exec",dont_inherit=True,optimize=0),value.__dict__)
    return value
outer_pin=json.loads(r'''{"path":"continuation/current_job_supervised_context_v1/outer-supervision-v1/outer_supervision.py","blob_sha":"99399d5dee45eb1ad3a43d809a8276797077c43b","bytes":13003,"sha256":"c8ebafd67335f323c963089ff53aa1805033b3395959ecded339a7cd55724df6"}''')
source_pin=json.loads(r'''{"path":"continuation/current_job_supervised_context_v1/outer-supervision-v1/signal-json-v1/source_controls.py","blob_sha":"f1dfb7b34ee10cadd92141c58eafd946ad8b3dd3","bytes":81041,"sha256":"6755da8a85bf75b02cdd50c5373dda7a5358c3f9c8fdd9b3442b6be5257e19dd"}''')
input_pin=json.loads(r'''{"path":"continuation/current_job_supervised_context_v1/outer-supervision-v1/signal-json-v1/source-input.json","blob_sha":"65dd70d76663f9bf628d30bdf8548b45f8d26402","bytes":5850,"sha256":"6796d01733c736eaae2421e05ef21009b70912124307d4dd7ecffc31379d7803"}''')
boundary_pin=json.loads(r'''{"path":"continuation/current_job_supervised_context_v1/outer-supervision-v1/signal-json-v1/verify_json_boundary.py","blob_sha":"04c1bb7401f8e825df2c521556c3f09697f82449","bytes":14258,"sha256":"a69c81055679bb60480960ef0681742d31eba449e93b45bc801dacd5dd39f1a6"}''')
workflow_input_path="continuation/outer_process_source_focus_v1/signal-json-v1/workflow-input.json"
A=module(source_pin,"whole_fixed_signal_json_source")
workflow_raw,workflow_fact=A.whole(root/workflow_input_path)
W=A.decode(workflow_raw)
A.need(W["schema"]=="heptatorch.outer13-signal-json.workflow-input.v1"
       and W["status"]=="PENDING_ACTUAL_THIRTEEN_PROCESS_SOURCE"
       and W["job"]==os.environ["GITHUB_JOB"]=="native"
       and W["repository"]==os.environ["GITHUB_REPOSITORY"]
       and W["branch"]==os.environ["GITHUB_REF"]
       and W["workflow_path"]==".github/workflows/hia-outer-process-source-signal-json.yml"
       and type(W["file_count"]) is int and W["file_count"]==13
       and type(W["python_count"]) is int and W["python_count"]==10
       and W["original_control_count"]==13 and W["boundary_control_count"]==6
       and A.exact_value(W["programs"]["source"],source_pin)
       and A.exact_value(W["programs"]["outer"],outer_pin)
       and A.exact_value(W["programs"]["boundary"],boundary_pin)
       and A.exact_value(W["source_input"],input_pin),
       "closed whole caller declaration and actual job")
A.need(len(W["files"])==W["file_count"]
       and [p["path"] for p in W["files"]]==sorted({p["path"] for p in W["files"]}),
       "all exact ordered runtime inputs")
runtime=[]
compiled=[]
for pin in W["files"]:
    body,fact=A.whole(root/A.checked_pin(pin)["path"],pin)
    runtime.append(dict(pin=pin,fact=fact))
    if pin["path"].endswith(".py"):
        compile(body,str(root/pin["path"]),"exec",dont_inherit=True,optimize=0)
        compiled.append(pin)
self_pin=W["programs"]["wrapper"]
A.need(self_pin in W["files"] and Path(__file__).resolve(strict=True)==root/self_pin["path"]
       and A.whole(root/self_pin["path"],self_pin)[0]==Path(__file__).read_bytes()
       and len(compiled)==W["python_count"]
       and sum(p["bytes"] for p in W["files"])==W["file_bytes"],
       "complete executing caller, all Python modules and exact physical population")
A.save(scope/"caller-preflight.json",dict(
    schema="heptatorch.outer13-signal-json.caller-preflight.v1",
    status="PASS_COMPLETE_FIXED_SOURCE_INPUTS_ONLY",workflow_input=workflow_fact,
    runtime=runtime,compiled=compiled,actual_job=os.environ["GITHUB_JOB"],
    actual_head=os.environ["GITHUB_SHA"],actual_native=False,actual_Torch=False,
    numerical_qualification=False))
boundary=module(boundary_pin,"whole_actual_signal_json_boundary")
boundary_first=boundary.run_source_boundary(root,scope/"json-signal-boundary")
boundary_frozen=A.decode((json.dumps(boundary_first,sort_keys=True,allow_nan=False)+"\n").encode())
A.need(A.exact_value(boundary_frozen,boundary_first)
       and A.exact_value(boundary_frozen,boundary.read_source_boundary(root,scope/"json-signal-boundary")),
       "entire immediate stopped boundary result")
A.save(scope/"json-signal-boundary-readback.json",boundary_frozen)
outer=module(outer_pin,"whole_actual_outer_process_tree_supervisor")
command=["/usr/bin/python3.12","-I","-S","-B",str(root/source_pin["path"]),
    "--repository",str(root),"--input",str(root/input_pin["path"]),"--input-sha256",input_pin["sha256"],
    "--output",str(scope/"outer-supervision-source")]
receipt=outer.supervise_parent(command,scope/"outer-supervision-parent",600,cwd=root)
saved=(scope/"outer-supervision-parent/runner.json").read_bytes()
assert json.loads(saved)==receipt and receipt["argv"]==command and receipt["timeout_seconds"]==600
for name in ("stdout","stderr"):
    raw=(scope/"outer-supervision-parent"/("runner."+name)).read_bytes()
    assert len(raw)==receipt[name+"_bytes"] and hashlib.sha256(raw).hexdigest()==receipt[name+"_sha256"]
    target=scope/("outer-supervision."+name)
    with target.open("xb") as stream:
        assert stream.write(raw)==len(raw)
    assert target.read_bytes()==raw
assert receipt["started"] is True and receipt["exit_code"]==0
assert receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
assert receipt["forced_cleanup"] is False and not receipt.get("timed_out",False)
assert receipt.get("running_descendants_after_cleanup",[])==[] and receipt.get("cleanup_errors",[])==[]
reader=module(source_pin,"whole_thirteen_actual_outer_SOURCE_stopped_reader")
selected={name:os.environ[name] for name in outer.PUBLIC_CONTEXT_FIELDS}
proof=reader.read_stopped_source(root,scope/"outer-supervision-source",current_context=selected,source_input_pin=input_pin)
assert proof["status"]=="PASS_COMPLETE_ACTUAL_OUTER_SOURCE_STOPPED_READBACK_ONLY"
assert proof["all_original_incarnations_stopped"] is True
target=scope/"outer-supervision-complete-readback.json"
raw=(json.dumps(proof,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
with target.open("xb") as stream:
    assert stream.write(raw)==len(raw)
assert target.read_bytes()==raw and json.loads(raw)==proof
A.need(A.exact_value(boundary_frozen,boundary.read_source_boundary(root,scope/"json-signal-boundary")),
       "same six boundary controls after all original process controls")
for row in runtime:
    A.need(A.whole(root/row["pin"]["path"],row["pin"])[1]==row["fact"],
           "all whole caller inputs unchanged after stop")
A.need(A.whole(root/workflow_input_path)==(workflow_raw,workflow_fact),
       "complete caller declaration unchanged after stop")
print(json.dumps(dict(status=proof["status"],controls=13,original_outer_parents=11,original_inner_children=11,
    complete_readback=identity(raw),native_qualification_granted=False),sort_keys=True),flush=True)
