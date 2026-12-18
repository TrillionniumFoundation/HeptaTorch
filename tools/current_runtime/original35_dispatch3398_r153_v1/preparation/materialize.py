"""Materialize and locally freeze an independent source-only dispatch capsule."""
import hashlib
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def whole(path, expected):
    assert path.resolve(strict=True) == path and path.is_file() and not path.is_symlink(), str(path)
    raw = path.read_bytes()
    assert pin(raw) == expected, str(path)
    return raw


spec = json.loads((HERE / "spec.json").read_bytes())
assert spec["schema"] == "heptatorch.actual3398-original13-materialization.r153.v1"
out = Path(spec["output_root"])
assert out == Path("/dev/shm/heptatorch-audit-dispatch3398-r153-v1") and not out.exists()
helper_root = Path(spec["original_helper_root"])
files = {}
for name, identity in spec["helper_files"].items():
    files["helpers/" + name] = whole(helper_root / name, identity)
for name, identity in spec["payload_files"].items():
    files[name] = whole(HERE / "payloads" / name, identity)
for name, row in spec["sources"].items():
    files[name] = whole(Path(row["path"]), row["pin"])
assert len(files) == 32
assert files["helpers/basis-command-dispatch-a38.py"] == whole(helper_root / "command_dispatch.py", spec["helper_files"]["command_dispatch.py"])
for name in files:
    p = Path(name)
    assert not p.is_absolute() and ".." not in p.parts
out.mkdir()
for name, raw in files.items():
    path = out / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(raw)
request = {"schema":"heptatorch.actual3398-original13-source-request.r153.v1",
           "source":spec["sources"]["actual3398.hepta"]["pin"],
           "canonical":spec["sources"]["canonical800.hepta"]["pin"],
           "inputs":{name:pin(raw) for name,raw in files.items()},
           "original_components":13, "original_argument_checks":480,
           "original_binary_controls":4,
           "all_original_source_predicates_retained":True,
           "new_native_execution":False, "new_Torch_execution":False,
           "source_only":True, "original33_qualified":False, "original35_qualified":False,
           "family_unconditional_source_gate_closed":False}
request_raw = encoded(request)
(out / "request.json").write_bytes(request_raw)
files["request.json"] = request_raw
assert len(files) == 33
def git(*args):
    return subprocess.run(["git","-C",str(out),*args], check=True, capture_output=True).stdout
git("init","-b","source-freeze")
git("add","--",*sorted(files))
git("-c","user.name=HeptaTorch source audit","-c","user.email=heptatorch-proof@localhost",
    "-c","commit.gpgsign=false","commit","-m","Freeze complete 8773 original13 source proof inputs")
commit = git("rev-parse","HEAD").decode().strip()
readback = {}
for name,raw in files.items():
    assert (out / name).read_bytes() == raw
    assert git("show",commit+":"+name) == raw
    readback[name] = {**pin(raw),"git_blob":git("rev-parse",commit+":"+name).decode().strip(),
                     "whole_readback_equal":True}
freeze = {"schema":"heptatorch.actual3398-original13-local-freeze.r153.v1",
          "commit":commit,"files":len(files),"complete_inputs":readback,
          "whole_readback":True,"source_predicates_executed":False,
          "native_executed":False,"Torch_executed":False}
(out / "freeze.json").write_bytes(encoded(freeze))
report = {"schema":"heptatorch.actual3398-original13-preparation.r153.v1",
          "output":str(out),"source":request["source"],"request":pin(request_raw),
          "driver":pin(files["run.py"]),"files":len(files),"local_commit":commit,
          "whole_input_readback":True,"source_predicates_executed":False,
          "native_executed":False,"Torch_executed":False}
(HERE / "prepare-report.json").write_bytes(encoded(report))
print(json.dumps(report,sort_keys=True),flush=True)
