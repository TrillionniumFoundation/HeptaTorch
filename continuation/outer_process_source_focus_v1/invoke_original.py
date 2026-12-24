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
source_pin=json.loads(r'''{"path":"continuation/current_job_supervised_context_v1/outer-supervision-v1/source_controls.py","blob_sha":"17eefa3738d3b0cb20b7b09eb54a506b1998b5d7","bytes":81021,"sha256":"62b67c8aade846c4cf51e61d9db83facf10ce775732b0883a3be4be1d7306234"}''')
input_pin=json.loads(r'''{"path":"continuation/current_job_supervised_context_v1/outer-supervision-v1/source-input.json","blob_sha":"1c91ceb7e1c09b5807d42f5aef7ae029f7594982","bytes":5805,"sha256":"277dc4fa5e6adc2ab84179d239393198fa89054ea7cdae7f10ed30e003a6e52a"}''')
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
print(json.dumps(dict(status=proof["status"],controls=13,original_outer_parents=11,original_inner_children=11,
    complete_readback=identity(raw),native_qualification_granted=False),sort_keys=True),flush=True)
