"""Freeze a new source-only capsule while preserving the first actual failure."""
import hashlib,json,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def encoded(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def raw(path):
    assert path.resolve(strict=True)==path and path.is_file() and not path.is_symlink()
    return path.read_bytes()
spec=json.loads(raw(HERE/"spec.json"))
assert spec["schema"]=="heptatorch.actual3398-original13-second-capsule.r153.v2"
previous=Path(spec["previous_root"]);out=Path(spec["output_root"])
assert previous==Path("/dev/shm/heptatorch-audit-dispatch3398-r153-v1")
assert out==Path("/dev/shm/heptatorch-audit-dispatch3398-r153-v2") and not out.exists()
freeze_raw=raw(previous/"freeze.json")
assert pin(freeze_raw)==spec["previous_freeze"]
freeze=json.loads(freeze_raw)
assert freeze["commit"]==spec["previous_commit"] and freeze["files"]==33 and freeze["whole_readback"] is True
files={}
for name,row in freeze["complete_inputs"].items():
    value=raw(previous/name)
    assert pin(value)=={"bytes":row["bytes"],"sha256":row["sha256"]}
    check=subprocess.run(["git","-C",str(previous),"show",freeze["commit"]+":"+name],check=True,capture_output=True).stdout
    assert check==value
    if name!="request.json":files[name]=value
assert len(files)==32
for name,identity in spec["payload_files"].items():
    value=raw(HERE/"payloads"/name);assert pin(value)==identity
    files[name]=value
files["basis-v1-request.json"]=raw(previous/"request.json")
files["basis-v1-freeze.json"]=freeze_raw
assert len(files)==41
out.mkdir()
for name,value in files.items():
    path=Path(name);assert not path.is_absolute() and ".." not in path.parts
    path=out/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(value)
request={"schema":"heptatorch.actual3398-original13-source-request.r153.v1",
         "source":spec["source"],"canonical":spec["canonical"],
         "inputs":{n:pin(v) for n,v in files.items()},"original_components":13,
         "original_argument_checks":480,"original_binary_controls":4,
         "original_operation_set":[1,2,3,4],"partition_budget_changed":False,
         "preserved_first_execution":{"main":spec["preserved_failure_main"],"exit":1,"pass":11,"fail":2},
         "source_only":True,"native_executed":False,"Torch_executed":False,
         "original33_qualified":False,"original35_qualified":False,
         "family_unconditional_source_gate_closed":False}
request_raw=encoded(request);(out/"request.json").write_bytes(request_raw);files["request.json"]=request_raw
assert len(files)==42
def git(*args):return subprocess.run(["git","-C",str(out),*args],check=True,capture_output=True).stdout
git("init","-b","source-freeze");git("add","--",*sorted(files))
git("-c","user.name=HeptaTorch source audit","-c","user.email=heptatorch-proof@localhost",
    "-c","commit.gpgsign=false","commit","-m","Freeze original13 exact-operation successor source proof")
commit=git("rev-parse","HEAD").decode().strip();readback={}
for name,value in files.items():
    assert raw(out/name)==value and git("show",commit+":"+name)==value
    readback[name]={**pin(value),"git_blob":git("rev-parse",commit+":"+name).decode().strip(),"whole_readback_equal":True}
report={"schema":"heptatorch.actual3398-original13-local-freeze.r153.v2","commit":commit,
        "files":len(files),"complete_inputs":readback,"whole_readback":True,
        "source_predicates_executed":False,"native_executed":False,"Torch_executed":False}
(out/"freeze.json").write_bytes(encoded(report))
summary={"schema":"heptatorch.actual3398-original13-preparation.r153.v2","output":str(out),
         "source":spec["source"],"request":pin(request_raw),"driver":pin(files["run.py"]),
         "files":len(files),"local_commit":commit,"whole_input_readback":True,
         "source_predicates_executed":False,"native_executed":False,"Torch_executed":False}
(HERE/"prepare-report.json").write_bytes(encoded(summary));print(json.dumps(summary,sort_keys=True),flush=True)
