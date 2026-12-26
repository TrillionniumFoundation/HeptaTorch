"""Fixed input binding and lossless observations for two upstream CPU F32 mean tests."""
import hashlib
import json
import os
from pathlib import Path
import stat

SCHEMA = "heptatorch.fixed-upstream-mean-cpu-two-methods.r46.v1"
METHODS = ("test_ref_small_input", "test_empty_tensor_empty_slice")
EXPECTED_CALLS = {
    "test_ref_small_input": ({}, {"dim": 0}, {"dim": 1}, {"dim": 3}, {"dim": [0, 2]}, {"dim": [1, 3]}),
    "test_empty_tensor_empty_slice": ({"dim": 0}, {"dim": [0, 2]}),
}
ACTUAL_FIELDS = ("source", "cold", "native", "reference_python")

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

def check_ready(q):
    require(q.get("schema") == SCHEMA, "exact original-test request")
    missing = [k for k in ACTUAL_FIELDS if q.get(k) is None]
    require(not missing, "execution unbound: " + ", ".join(missing))
    require(all(real_pin(q[k]) for k in ACTUAL_FIELDS), "all actual identities are complete")
    require(q.get("device") == "cpu" and q.get("dtype") == "torch.float32"
            and q.get("requires_grad") is False
            and q.get("methods") == list(METHODS)
            and q.get("reference_timeout_seconds") == 300
            and q.get("native_timeout_seconds") == 300
            and q.get("native_exchange_timeout_seconds") == 10,
            "fixed selected CPU F32 methods and original process budgets")
    require(q.get("allow_unverified_local") is False, "strict original Torch custody only")

def _check_source_inputs(q, repository, suite):
    check_ready(q)
    repository, suite = Path(repository).resolve(), Path(suite).resolve()
    require(Path(q["entry_manifest"]["path"]).resolve() == suite / "PACKAGE_FILES.json",
            "this exact prepared test entry")
    manifest = json.loads(read_pin(q["entry_manifest"]))
    files = {}
    actual_members = {str(p.relative_to(suite)) for p in suite.rglob("*") if p.is_file()}
    require(actual_members == set(manifest["files"]) | {"PACKAGE_FILES.json"}
            and not any(p.is_symlink() for p in suite.rglob("*")),
            "complete prepared test/dependency member set")
    for relative, expected in manifest["files"].items():
        p = suite / relative
        require(not Path(relative).is_absolute() and ".." not in Path(relative).parts,
                "canonical local test member")
        raw = p.read_bytes()
        require(pin(raw) == expected and p.is_file() and not p.is_symlink(),
                "fixed test/dependency source: " + relative)
        files[str(p)] = {"path": str(p), **pin(raw)}
    fixed = json.loads((suite / "FIXED_INPUTS.json").read_bytes())
    for relative, expected in fixed["framework"].items():
        p = repository / relative
        raw = p.read_bytes()
        require(pin(raw) == expected and not p.is_symlink(), "unchanged original framework: " + relative)
        files[str(p)] = {"path": str(p), **pin(raw)}
    source = json.loads(read_pin(q["source"]))
    cold = json.loads(read_pin(q["cold"]))
    require(source["status"] == "PASS_SOURCE_ONLY"
            and source["source_files"] == 82 and source["client_files"] == 14
            and source["unit_count"] == 64 and source["limits"] == fixed["limits"],
            "actual bounded complete source, not the static proposal")
    require(cold["status"] == "PASS_NATIVE_BUILD_ONLY" and cold["source"] == q["source"]
            and cold["units"] == 64 and cold["processes"] == 65
            and cold["limits"] == source["limits"]
            and cold["all65_child_processes_reread"] is True
            and cold["all65_ELF_products_reread"] is True,
            "same actual source and complete original cold65")
    require(cold["native"]["path"] == q["native"]["path"]
            and content_identity(cold["native"]) == content_identity(q["native"]),
            "same single compiled image")
    native = read_pin(q["native"])
    require(native[:4] == b"\x7fELF" and len(native) <= fixed["limits"]["image_bytes"],
            "bounded actual native ELF")
    candidate = Path(source["candidate"])
    for relative, expected in fixed["mean_units"].items():
        require(source["after"][relative] == expected, "actual proposed mean unit")
        require(pin((candidate / relative).read_bytes()) == expected, "complete actual mean unit bytes")
    require(source["client_after"] == fixed["client14"], "exact proposed complete public client")
    client = Path(q["client_root"]).resolve()
    for relative, expected in fixed["client14"].items():
        p = client / relative
        require(pin(p.read_bytes()) == expected and not p.is_symlink(), "all fourteen public client files")
    read_pin(q["reference_python"])
    require(os.access(q["reference_python"]["path"], os.X_OK), "actual bound reference interpreter")
    return fixed, files, source, cold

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

def verify_call(method, index, args, kwargs):
    require(method in EXPECTED_CALLS and 0 <= index < len(EXPECTED_CALLS[method])
            and args == () and kwargs == EXPECTED_CALLS[method][index],
            "actual call must be generated by the unchanged selected original method")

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
