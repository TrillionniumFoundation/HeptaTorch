"""Reproducible local/Git-only construction from complete pinned genuine records."""
import ast
import hashlib
import json
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "smallint-machine-v1"
H = "/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1"
MC = H + "/r54-smallint-machine-readback-controls-v1"
MA = H + "/r54-smallint-machine-readback-actual-v1"
RC = H + "/r54-smallint-readonly-machine-controls-v1"
RA = H + "/r54-smallint-readonly-machine-actual-v1"

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def load_module(raw, path):
    ast.parse(raw)
    obj = types.ModuleType("_readonly_build")
    obj.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), obj.__dict__)
    return obj

def create(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    assert path.read_bytes() == raw

def prepare():
    output = HERE / "prepared"
    output.mkdir(exist_ok=False)
    proof = json.loads((HERE / "inputs/COMPLETE64_MACHINE_STACK_PROOF.decoded.json").read_bytes())
    report = json.loads((HERE / "inputs/MACHINE_REPORT.actual.json").read_bytes())
    specs = {
        "machine_factory": (BASE / "prepared-final/MACHINE_BINDING_FACTORY.py", MC + "/MACHINE_BINDING_FACTORY.py"),
        "readonly_original": (BASE / "inputs/CURRENT_READONLY_MACHINE_BINDING.original.py", MC + "/PREVIOUS_READONLY_MACHINE_BINDING.py"),
        "readonly_unbound": (BASE / "bound-final/CURRENT_READONLY_MACHINE_BINDING.unbound.py", MC + "/CURRENT_READONLY_MACHINE_BINDING.unbound.py"),
        "readonly_inverse": (BASE / "bound-final/READONLY_WHOLE_INVERSE.unbound.json", MC + "/READONLY_WHOLE_INVERSE.unbound.json"),
        "readonly_request": (BASE / "bound-final/READONLY_REQUEST.unbound.json", MC + "/READONLY_REQUEST.unbound.json"),
        "machine_controller": (BASE / "bound-final/CURRENT_MACHINE_READBACK.py", MC + "/CURRENT_MACHINE_READBACK.py"),
        "machine_request": (BASE / "bound-final/REQUEST.ready.json", MC + "/REQUEST.ready.json"),
        "machine_adaptation": (BASE / "bound-final/MACHINE_ADAPTATION.json", MC + "/MACHINE_ADAPTATION.json"),
        "machine_original": (BASE / "inputs/ORIGINAL_MACHINE_READBACK.py", MC + "/ORIGINAL_MACHINE_READBACK.py"),
        "machine_launch": (BASE / "bound-final/LAUNCH.ready.json", MC + "/LAUNCH.ready.json"),
        "original_build": (BASE / "inputs/ACTUAL_BUILD.json", proof["original_build"]["path"]),
        "original_inspector": (BASE / "inputs/ORIGINAL_INSPECTOR.py", proof["original_inspector"]["path"]),
    }
    raw_by_path, local_by_path, locks = {}, {}, {}
    for key, (local, remote) in specs.items():
        raw = local.read_bytes()
        locks[key] = dict(path=remote, **pin(raw))
        raw_by_path[remote] = raw
        local_by_path[remote] = str(local)
    text = (HERE / "READONLY_BINDING_FACTORY.template.py").read_text()
    for marker, value in (("__LOCKS__", locks), ("__H__", H), ("__MCONTROL__", MC),
                          ("__MACTUAL__", MA), ("__OUTPUT_ROOT__", RC)):
        assert text.count(marker) == 1
        text = text.replace(marker, repr(value), 1)
    factory_raw = text.encode()
    create(output / "READONLY_BINDING_FACTORY.py", factory_raw)
    factory = load_module(factory_raw, RC + "/READONLY_BINDING_FACTORY.py")
    rows = dict(locks)
    for key, name, remote in [
        ("actual_report", "MACHINE_REPORT.actual.json", MA + "/REPORT.json"),
        ("actual_handoff", "MACHINE_HANDOFF.actual.json", MA + "/HANDOFF.json"),
        ("actual_start", "START.actual.raw.json", RC + "/MACHINE_START.raw.json"),
        ("actual_status", "STATUS.actual.raw.json", RC + "/MACHINE_STATUS.raw.json"),
        ("actual_streams", "STREAMS.actual.raw.json", RC + "/MACHINE_STREAMS.raw.json"),
    ]:
        local = HERE / "inputs" / name
        raw = local.read_bytes()
        rows[key] = dict(path=remote, **pin(raw))
        raw_by_path[remote] = raw
        local_by_path[remote] = str(local)
    proof_row = report["complete_machine_proof"]
    local_proof = HERE / "inputs/COMPLETE64_MACHINE_STACK_PROOF.json.zlib"
    raw_by_path[proof_row["compressed"]["path"]] = local_proof.read_bytes()
    local_by_path[proof_row["compressed"]["path"]] = str(local_proof)
    request = dict(schema=factory.SCHEMA, ready=True, inputs=rows, complete_machine_proof=proof_row,
                   job_id=factory.JOB_ID, output_root=RC, full_SOURCE_admission=None, numerical_qualification=None)
    create(output / "FACTORY_REQUEST.ready.json", enc(request))
    unbound_request = dict(request, ready=False)
    unbound_request["inputs"] = dict(rows)
    for key in ("actual_report", "actual_handoff", "actual_start", "actual_status", "actual_streams"):
        unbound_request["inputs"][key] = None
    unbound_request["complete_machine_proof"] = None
    create(output / "FACTORY_REQUEST.unbound.json", enc(unbound_request))
    create(output / "LOCAL_INPUT_LOCATORS.json", enc(local_by_path))
    reads = []
    def read(row):
        raw = raw_by_path[row["path"]]
        assert pin(raw) == {key: row[key] for key in ("bytes", "sha256")}
        reads.append(row)
        return raw
    outputs = factory.bind(read, request)
    for name, raw in outputs.items():
        create(output / name, raw)
    previous = load_module(raw_by_path[locks["machine_factory"]["path"]], locks["machine_factory"]["path"])
    request_inverse = previous.metadata_inverse(enc(unbound_request), enc(request),
        "r54.smallint-classify.readonly-factory-request.genuine-actual.v1")
    create(output / "FACTORY_REQUEST_WHOLE_INVERSE.json", enc(request_inverse))
    ast_count = 0
    for path in output.glob("*.py"):
        ast.parse(path.read_bytes()); ast_count += 1
    check = dict(schema="r54.smallint-classify.readonly-factory.actual-local-preparation.v1",
                 status="PASS_COMPLETE_GENUINE_BINDING_WITHOUT_PHYSICAL_REPLAY", machine_job=factory.JOB_ID,
                 output_files={name: pin(raw) for name, raw in outputs.items()},
                 actual_inputs=len(raw_by_path), read_count=len(reads), factory=pin(factory_raw),
                 python_AST=ast_count, H_calls=0, native_executed=False, readonly_replay_executed=False,
                 full_SOURCE_admission=None, numerical_qualification=None)
    create(output / "LOCAL_GENUINE_BINDING.json", enc(check))
    print(json.dumps({key: check[key] for key in ("status", "actual_inputs", "read_count", "python_AST")}, sort_keys=True))

if __name__ == "__main__":
    prepare()
