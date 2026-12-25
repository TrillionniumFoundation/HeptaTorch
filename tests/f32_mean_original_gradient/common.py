"""Strict execution binding for the original CPU F32 mean-gradient method."""
import hashlib
import json
import os
from pathlib import Path
import stat
SCHEMA="heptatorch.fixed-upstream-mean-variant-gradient.r46.v1"
METHOD="test_variant_consistency_eager"
ACTUAL_FIELDS=("source","cold","native","reference_python")
ASSERT_DEFAULTS={"msg":None,"atol":None,"rtol":None,"equal_nan":True,"exact_dtype":True,
 "exact_device":False,"exact_layout":False,"exact_stride":False,"exact_is_coalesced":False}

def require(ok, message):
    if not ok:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def pin(raw):
    return {"bytes": len(raw), "sha256": sha(raw)}

def content_identity(row):
    return {k: row[k] for k in ("bytes", "sha256")}

def real_pin(row):
    return (isinstance(row, dict) and isinstance(row.get("path"), str)
            and Path(row["path"]).is_absolute() and type(row.get("bytes")) is int
            and row["bytes"] >= 0 and isinstance(row.get("sha256"), str)
            and len(row["sha256"]) == 64
            and all(c in "0123456789abcdef" for c in row["sha256"]))

def read_pin(row):
    require(real_pin(row), "complete physical file identity")
    p = Path(row["path"])
    require(p.is_file() and not p.is_symlink(), "ordinary bound input")
    raw = p.read_bytes()
    require(pin(raw) == content_identity(row), "whole bound bytes: " + str(p))
    return raw

def enc(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()

def put(path, value):
    raw = enc(value)
    with Path(path).open("xb") as stream:
        stream.write(raw)
    require(Path(path).read_bytes() == raw, "complete output readback")
    return {"path": str(Path(path).resolve()), **pin(raw)}

def pack(value):
    if value is None or type(value) in (bool, int, str):
        return value
    if isinstance(value, tuple):
        return {"tuple": [pack(x) for x in value]}
    if isinstance(value, list):
        return [pack(x) for x in value]
    if isinstance(value, dict):
        require(all(type(k) is str for k in value), "string keyword names")
        return {k: pack(v) for k, v in value.items()}
    raise TypeError("unexpected original call argument type: " + type(value).__name__)

def unpack(value):
    if isinstance(value, dict):
        if set(value) == {"tuple"}:
            return tuple(unpack(x) for x in value["tuple"])
        return {k: unpack(v) for k, v in value.items()}
    if isinstance(value, list):
        return [unpack(x) for x in value]
    require(value is None or type(value) in (bool, int, str), "lossless argument domain")
    return value

def error_record(error):
    import traceback
    return {"type": type(error).__name__, "message": str(error), "traceback": traceback.format_exc()}

def process_complete(directory, process, *, require_success=True):
    directory = Path(directory)
    require(process["started"] is True and process["stdout_EOF"] is True
            and process["stderr_EOF"] is True and not process["forced_cleanup"]
            and not process.get("timed_out") and not process.get("execution_error")
            and process["cleanup_errors"] == []
            and process["running_descendants_after_cleanup"] == []
            and process["terminated_process_groups"] == [],
            "complete original supervised process and cleanup")
    if require_success:
        require(process["exit_code"] == 0, "successful original supervised child")
    for name in ("stdout", "stderr"):
        raw = (directory / ("runner." + name)).read_bytes()
        require(pin(raw) == {"bytes": process[name + "_bytes"], "sha256": process[name + "_sha256"]},
                "both entire supervised raw streams")
    return process


def check_ready(q):
    require(q.get("schema")==SCHEMA,"exact original gradient request")
    missing=[k for k in ACTUAL_FIELDS if q.get(k) is None]
    require(not missing,"execution unbound: "+", ".join(missing))
    require(all(real_pin(q[k]) for k in ACTUAL_FIELDS),"complete actual identities")
    require(q.get("device")=="cpu" and q.get("dtype")=="torch.float32"
        and q.get("requires_grad") is True and q.get("method")==METHOD
        and q.get("reference_timeout_seconds")==300 and q.get("native_timeout_seconds")==300
        and q.get("native_exchange_timeout_seconds")==10,"original selection and process budgets")
    require(q.get("allow_unverified_local") is False,"strict original reference custody")
    require(isinstance(q.get("client_root"),str) and Path(q["client_root"]).is_absolute(),"actual client directory")
    require(q.get("graph_identity_qualification") is False,"this original method has no graph-name qualification")

def check_inputs(q,repository,suite):
    check_ready(q)
    repository,suite=Path(repository).resolve(),Path(suite).resolve()
    require(Path(q["entry_manifest"]["path"]).resolve()==suite/"PACKAGE_FILES.json","this exact entry")
    manifest=json.loads(read_pin(q["entry_manifest"]));files={}
    actual={str(p.relative_to(suite)) for p in suite.rglob("*") if p.is_file()}
    require(actual==set(manifest["files"])|{"PACKAGE_FILES.json"}
        and not any(p.is_symlink() for p in suite.rglob("*")),"complete isolated package")
    for rel,expected in manifest["files"].items():
        require(not Path(rel).is_absolute() and ".." not in Path(rel).parts,"canonical entry member")
        p=suite/rel;raw=p.read_bytes()
        require(pin(raw)==expected and not p.is_symlink(),"unchanged entry: "+rel)
        files[str(p)]={"path":str(p),**expected}
    fixed=json.loads((suite/"FIXED_INPUTS.json").read_bytes())
    for rel,expected in fixed["framework"].items():
        p=repository/rel
        require(pin(p.read_bytes())==expected and not p.is_symlink(),"original framework: "+rel)
        files[str(p)]={"path":str(p),**expected}
    S=json.loads(read_pin(q["source"]));K=json.loads(read_pin(q["cold"]))
    require(S["status"]=="PASS_SOURCE_ONLY" and S["source_files"]==82 and S["client_files"]==14
        and S["unit_count"]==64 and S["limits"]==fixed["limits"],"actual complete bounded source")
    require(K["status"]=="PASS_NATIVE_BUILD_ONLY" and K["source"]==q["source"]
        and K["units"]==64 and K["processes"]==65 and K["limits"]==S["limits"]
        and K["all65_child_processes_reread"] is True and K["all65_ELF_products_reread"] is True,
        "same source and complete original cold65")
    require(K["native"]["path"]==q["native"]["path"]
        and content_identity(K["native"])==content_identity(q["native"]),"one actual image")
    raw=read_pin(q["native"])
    require(raw[:4]==b"\x7fELF" and len(raw)<=fixed["limits"]["image_bytes"],"bounded actual ELF")
    candidate=Path(S["candidate"])
    require(candidate.is_absolute() and len(S["after"])==82,"complete actual source map")
    for rel,expected in S["after"].items():
        require(not Path(rel).is_absolute() and ".." not in Path(rel).parts,"canonical source")
        p=candidate/rel
        require(pin(p.read_bytes())==expected and not p.is_symlink(),"actual whole source: "+rel)
    require(set(S["client_after"])==set(fixed["public_client_members"]),"all fourteen client roles")
    for rel,expected in S["client_after"].items():
        p=Path(q["client_root"])/rel
        require(pin(p.read_bytes())==expected and not p.is_symlink(),"actual source-bound client: "+rel)
        files[str(p)]={"path":str(p),**expected}
    read_pin(q["reference_python"])
    require(os.access(q["reference_python"]["path"],os.X_OK),"actual reference interpreter")
    return fixed,files,S,K

def verify_sample_specs(rows,fixed):
    require(len(rows)==20==len(fixed["sample_specifications"]),"all twenty original sample specifications")
    for row,spec in zip(rows,fixed["sample_specifications"]):
        require(row["index"]==spec["index"] and row["input"]["shape"]==spec["shape"]
            and row["args"]==spec["args"] and row["kwargs"]==spec["kwargs"]
            and row["input"]["dtype"]=="torch.float32" and row["input"]["requires_grad"] is True
            and row["output_process_fn_grad_is_none"] is True and row["broadcasts_input"] is False,
            "unchanged original generated sample")
    require(sorted(set(x["storage_group"] for x in rows))==list(range(4)),"four original storage groups")
    for group in range(4):
        values=[r["input"] for r in rows if r["storage_group"]==group]
        require(all(v==values[0] for v in values),"original detached leaves share unchanged input")

def validate_variant_contract(row):
    require(row["name"]=="mean" and row["function"]=="torch.mean" and row["method"]=="Tensor.mean"
        and row["inplace"] is None and row["operator"] is None and row["inplace_operator"] is None
        and row["aliases"]==[] and row["selected_backward_supported"] is True
        and row["selected_dtype"]=="torch.float32" and row["device"]=="cpu",
        "actual original mean variant metadata")

def semantic_projection(events):
    out=[]
    for r in events:
        x={k:r[k] for k in ("kind","phase","line","sample")}
        if r["kind"]=="forward":x.update(role=r["role"],args=r["args"],kwargs=r["kwargs"])
        elif r["kind"]=="backward":x.update(role=r["role"],gradient_is_none=r["gradient_is_none"],
            retain_graph=r["retain_graph"],create_graph=r["create_graph"])
        elif r["kind"]=="assertEqual":x["options"]=r["options"]
        else:raise ValueError("unknown original event")
        out.append(x)
    return out

def check_complete_trace(events):
    fs=[x for x in events if x["kind"]=="forward"];bs=[x for x in events if x["kind"]=="backward"]
    asserts=[x for x in events if x["kind"]=="assertEqual"]
    require(len(fs)==60 and len(bs)==40 and len(asserts)==40,"complete original two traversals/backwards/assertions")
    first=[x for x in fs if x["phase"]=="_test_consistency_helper"]
    second=[x for x in fs if x["phase"]=="_test_inplace_preserve_storage"]
    expected=[(i,role) for i in range(20) for role in ("function","method")]
    require([(x["sample"],x["role"]) for x in first]==expected
        and [(x["sample"],x["role"]) for x in second]==[(i,"function") for i in range(20)],
        "both original forward loops")
    require([(x["sample"],x["role"]) for x in bs]==expected
        and all(x["phase"]=="_test_consistency_helper" and x["gradient_is_none"]
            and x["retain_graph"] is None and x["create_graph"] is False for x in bs),
        "all original implicit-seed backwards")
    require(all(x["options"]==ASSERT_DEFAULTS for x in asserts),"unchanged original comparer defaults")
