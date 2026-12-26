"""Strict binding and observation for the unchanged original next_functions method."""
import hashlib
import json
import os
from pathlib import Path
import stat
SCHEMA="heptatorch.fixed-upstream-next-functions.r46.v1"
METHOD="test_next_functions"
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
    require(q.get("schema")==SCHEMA,"exact original graph request")
    missing=[k for k in ACTUAL_FIELDS if q.get(k) is None]
    require(not missing,"execution unbound: "+", ".join(missing))
    require(all(real_pin(q[k]) for k in ACTUAL_FIELDS),"complete actual identities")
    require(q.get("device")=="cpu" and q.get("dtype")=="torch.float32"
        and q.get("requires_grad") is True and q.get("method")==METHOD
        and q.get("reference_timeout_seconds")==300 and q.get("native_timeout_seconds")==300
        and q.get("native_exchange_timeout_seconds")==10,"original selection and process budgets")
    require(q.get("allow_unverified_local") is False,"strict original reference custody")
    require(isinstance(q.get("client_root"),str) and Path(q["client_root"]).is_absolute(),"actual client directory")
    require(q.get("general_graph_structure_test") is True and q.get("mean_graph_qualification") is False
        and q.get("node_lifetime_qualification") is False,"only the original general Add graph method")

def _check_source_inputs(q,repository,suite):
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
    require(content_identity(q["reference_python"]) == fixed["reference_python_content"],
            "fixed original reference interpreter content")
    require(os.access(q["reference_python"]["path"],os.X_OK),"actual reference interpreter")
    return fixed,files,S,K


IDENTITY_ASSERTIONS = ("assertIsNotNone", "assertIsInstance", "assertIs")
EXPECTED_ASSERTIONS = ("assertIsNotNone", "assertEqual", "assertIsInstance",
                       "assertEqual", "assertIsInstance", "assertEqual",
                       "assertEqual", "assertIs", "assertIs")

def typename(value):
    return None if value is None else type(value).__name__

def assertion_projection(name, values):
    """Only primitive observations; retain no Tensor, Node, frame, or class reference."""
    require(values.get("msg") is None, "original assertion has no custom message")
    if name == "assertEqual":
        require(type(values["x"]) is int and type(values["y"]) is int, "original length/output-index integers")
        return {"kind": name, "x": values["x"], "y": values["y"],
                "options": {k: pack(values[k]) for k in ASSERT_DEFAULTS}}
    if name == "assertIsNotNone":
        value = values["obj"]
        return {"kind": name, "actual_type": typename(value), "relation": value is not None, "msg": None}
    if name == "assertIsInstance":
        value, cls = values["obj"], values["cls"]
        require(isinstance(cls, type) and cls.__name__ == "AccumulateGrad", "actual backend accumulator class")
        return {"kind": name, "actual_type": typename(value), "expected_type": cls.__name__,
                "relation": isinstance(value, cls), "msg": None}
    if name == "assertIs":
        a, b = values["expr1"], values["expr2"]
        return {"kind": name, "left_type": typename(a), "right_type": typename(b),
                "relation": a is b, "msg": None}
    raise ValueError("unselected original assertion")

def check_trace(events, expected_lines):
    require(len(events) == 9 and tuple(row["kind"] for row in events) == EXPECTED_ASSERTIONS,
            "all nine original assertions in order")
    require([row["line"] for row in events] == expected_lines, "actual original assertion source locations")
    for row in events:
        if row["kind"] == "assertEqual":
            require(type(row["x"]) is int and type(row["y"]) is int and row["options"] == ASSERT_DEFAULTS,
                    "original complete integer comparer arguments/defaults")
        else:
            require(type(row["relation"]) is bool and row["msg"] is None, "actual identity/type relation observation")

def check_samples(rows):
    require(len(rows) == 2, "both original randn calls")
    for index, row in enumerate(rows):
        require(row["index"] == index and row["args"] == {"tuple": [5, 5]}
                and row["kwargs"] == {"requires_grad": True}, "unchanged original random factory call")
        tensor = row["tensor"]
        require(tensor["shape"] == [5, 5] and tensor["stride"] == [5, 1]
                and tensor["storage_offset"] == 0 and tensor["dtype"] == "torch.float32"
                and tensor["device"] == "cpu" and tensor["requires_grad"] is True and tensor["is_leaf"] is True
                and len(bytes.fromhex(tensor["raw"])) == 100, "actual original default CPU F32 leaf bytes")
        require(row["rng_before"] != row["rng_after"], "original factory actually consumed its RNG stream")
    require(rows[0]["rng_after"] == rows[1]["rng_before"], "original consecutive random draws")


def identity_assertion_contract(case_type):
    import inspect
    import unittest
    result = {"methods": {}}
    path = Path(inspect.getsourcefile(unittest.TestCase)).resolve()
    result["whole_unittest_case_file"] = pin(path.read_bytes())
    for name in IDENTITY_ASSERTIONS:
        original = getattr(unittest.TestCase, name)
        require(getattr(case_type, name) is original, "unchanged inherited stdlib identity assertion: " + name)
        raw = inspect.getsource(original).encode()
        result["methods"][name] = {"whole_utf8": raw.decode(), "content": pin(raw)}
    return result

def check_inputs(q, repository, suite):
    """Validate the original SOURCE client, then this separate client-only bridge."""
    require(q.get("client_only_bridge") is True, "explicit client-only regression")
    require(content_identity(q["client_bridge"]) == {
        "bytes": 12562,
        "sha256": "2fc1c2ac942cdf69c14da9f99c8c1729786d2afbe8b4979445b40291b97a1713"},
        "one complete reviewed bridge proposal")
    proposal = json.loads(read_pin(q["client_bridge"]))
    historical_source = json.loads(read_pin(q["source"]))
    original_q = dict(q)
    original_q["client_root"] = historical_source["client14"]
    fixed, files, source, cold = _check_source_inputs(original_q, repository, suite)
    require(source == historical_source, "original SOURCE report retained verbatim")
    require(proposal["status"] == "PASS_COMPLEX_FINALIZER_BRIDGE_STATIC"
            and proposal["source"] == q["source"] and proposal["native"] == q["native"]
            and proposal["HIA_source_changed"] is False
            and proposal["native_changed"] is False
            and proposal["behavior_qualified"] is False,
            "client-only proposal does not recreate SOURCE or native qualification")
    before, after = proposal["before"], proposal["after"]
    require(len(before) == len(after) == 14
            and set(before) == set(after) == set(source["client_after"]),
            "complete fourteen-file bridge")
    require({k: content_identity(v) for k, v in before.items()} == source["client_after"],
            "bridge starts at the genuine admitted SOURCE client")
    client = Path(q["client_root"]).resolve()
    require(client == Path(proposal["client_root"]).resolve()
            and client != Path(source["client14"]).resolve(),
            "separate exact candidate client directory")
    actual = {str(p.relative_to(client)) for p in client.rglob("*") if p.is_file()}
    require(actual == set(after) and not any(p.is_symlink() for p in client.rglob("*")),
            "complete ordinary candidate members")
    changed = []
    for relative in before:
        require(Path(before[relative]["path"]).resolve()
                == Path(source["client14"]).resolve() / relative,
                "original SOURCE member location")
        require(Path(after[relative]["path"]).resolve() == client / relative,
                "candidate member location")
        old, new = read_pin(before[relative]), read_pin(after[relative])
        files[str(client / relative)] = after[relative]
        if old != new:
            changed.append(relative)
            require(relative == "heptatorch/_tensor.py", "only reviewed tensor bridge changes")
            text = old.decode("utf-8")
            require(len(proposal["edits"]) == 3, "three complete reviewed edits")
            for edit in proposal["edits"]:
                require(text.count(edit["old"]) == 1, "unique whole original region")
                text = text.replace(edit["old"], edit["new"])
            require(text.encode("utf-8") == new, "whole forward composition")
            for edit in reversed(proposal["edits"]):
                require(text.count(edit["new"]) == 1, "unique whole inverse region")
                text = text.replace(edit["new"], edit["old"])
            require(text.encode("utf-8") == old, "complete original SOURCE client inverse")
    require(changed == ["heptatorch/_tensor.py"], "one changed member, thirteen identical")
    require(content_identity(after["heptatorch/_tensor.py"]) == {
        "bytes": 143885,
        "sha256": "cd02be525a14ed5ce0c423d46ad41ea8dba947d4ccb7a6791de267d877e76801"},
        "exact finalizer and item bridge")
    return fixed, files, source, cold
