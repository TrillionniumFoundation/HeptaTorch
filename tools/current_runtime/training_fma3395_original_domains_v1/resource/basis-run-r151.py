"""Run only the frozen normal-domain source proof; no native or reference calls."""
import argparse
import base64
import gzip
import hashlib
import json
from pathlib import Path
import sys
import time
import traceback
import types

HERE = Path(__file__).resolve().parent


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path, expected):
    raw = Path(path).read_bytes()
    if pin(raw) != expected:
        raise ValueError("complete fixed input mismatch: " + str(path))
    return raw


def load(name, path, expected):
    raw = read(path, expected)
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0), module.__dict__)
    read(path,expected)
    return module


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--request", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    request_raw = args.request.read_bytes()
    request = json.loads(request_raw)
    out = args.output
    out.mkdir(parents=True,exist_ok=False)
    before = {name:pin(read(HERE/name, value)) for name,value in request["inputs"].items()}
    source = read(request["actual_path"], request["actual"])
    compressed = b"".join(base64.b64decode(read(Path(request["pair_root"])/part["path"],part["text"]),validate=False)
                           for part in request["pair_parts"])
    if pin(compressed) != request["pair_gzip"]:
        raise ValueError("whole compressed source pair")
    paired = gzip.decompress(compressed)
    if pin(paired) != request["pair_raw"]:
        raise ValueError("whole uncompressed source pair")
    canonical = paired[10930800:13595017]
    if pin(canonical) != request["canonical"]:
        raise ValueError("complete canonical800 byte slice")
    base = load("_resource_original", HERE/"resource_audit_domain.py", request["inputs"]["resource_audit_domain.py"])
    partition = load("_resource_partition", HERE/"fe_partition.py", request["inputs"]["fe_partition.py"])
    f64 = load("_resource_f64", HERE/"f64_clone_guard.py", request["inputs"]["f64_clone_guard.py"])
    successor = load("_resource_successor", HERE/"resource_audit_successor.py", request["inputs"]["resource_audit_successor.py"])
    actual, old = base.functions(source), base.functions(canonical)
    if len(actual) != 3397 or len(old) != 800:
        raise ValueError("complete source census")
    start = time.monotonic()
    report = dict(schema="heptatorch.original3397.resource-audit-successor-execution.r151.v2",
                  request=pin(request_raw), source=pin(source), canonical=pin(canonical),
                  input_before=before, native_executed=False,Torch_executed=False)
    try:
        guard = partition.load_guard(HERE/"bounded_guard.py")
        scalar_basis = getattr(base,"_r151_basis_scalar_dispatch",base.scalar_dispatch)
        if request.get("full_original_resource_audit"):
            proof = base.prove(actual,old,read(HERE/"audit.hepta",request["inputs"]["audit.hepta"]))
        else:
            proof = successor.prove(actual,guard,partition,f64,scalar_basis)
        raw = (json.dumps(proof,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
        (out/"proof.json").write_bytes(raw)
        (out/"proof.json.gz").write_bytes(gzip.compress(raw,mtime=0))
        if request.get("negative_controls"):
            controls = load("_resource_controls",HERE/"controls.py",request["inputs"]["controls.py"])
            control_result = controls.run(actual,successor,guard,partition,f64,scalar_basis)
            control_raw = (json.dumps(control_result,indent=2,sort_keys=True)+"\n").encode()
            (out/"controls.json").write_bytes(control_raw)
            report["controls"] = pin(control_raw)
        report.update(status="PASS_CONDITIONAL_RESOURCE_AUDIT_SUCCESSOR",proof=pin(raw),
                      full_original_resource_audit=request.get("full_original_resource_audit",False))
        exit_code = 0
    except Exception as exc:
        report.update(status="FAIL_RESOURCE_AUDIT_SUCCESSOR",error=str(exc),traceback=traceback.format_exc())
        exit_code = 1
    after = {name:pin(read(HERE/name,value)) for name,value in request["inputs"].items()}
    read(request["actual_path"],request["actual"])
    if before != after:
        raise ValueError("all frozen inputs must remain unchanged")
    report.update(input_after=after,elapsed_seconds=time.monotonic()-start,
                  original35_qualified=False,full_resource7_qualified=False)
    (out/"report.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print(json.dumps({k:report[k] for k in ("status","elapsed_seconds")},sort_keys=True),flush=True)
    if exit_code:
        print(report["traceback"],file=sys.stderr,flush=True)
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
