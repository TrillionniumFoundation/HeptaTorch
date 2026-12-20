# This supplements the unchanged510-source gate with the complete original cold-input contract.
# It does not execute any HIA compiler, linker, application, or reference.
from pathlib import PurePosixPath
def cold_unique(pairs):
    out = {}
    for key, value in pairs:
        assert key not in out, "duplicate cold-source JSON key: " + key
        out[key] = value
    return out
def cold_json(raw):
    def invalid(value):
        raise ValueError("nonfinite cold-source JSON token: " + value)
    return json.loads(raw, object_pairs_hook=cold_unique, parse_constant=invalid)
def cold_path(base, name):
    assert type(name) is str and name and "\\" not in name, name
    part = PurePosixPath(name)
    assert not part.is_absolute() and str(part) == name and all(x not in ("", ".", "..") for x in part.parts), name
    path = base.joinpath(*part.parts)
    assert base.is_absolute() and base.resolve(strict=True) == base, str(base)
    assert path.resolve(strict=True) == path and not path.is_symlink(), name
    return path
def cold_read(base, name, pin):
    assert type(pin) is dict and set(pin) == {"bytes", "sha256"}, name
    assert type(pin["bytes"]) is int and pin["bytes"] >= 0, name
    assert type(pin["sha256"]) is str and len(pin["sha256"]) == 64 and all(x in "0123456789abcdef" for x in pin["sha256"]), name
    path = cold_path(base, name)
    before = path.lstat()
    assert stat.S_ISREG(before.st_mode) and before.st_nlink == 1, name
    keys = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    def physical(row):
        return tuple(getattr(row, key) for key in keys)
    with path.open("rb") as handle:
        assert physical(os.fstat(handle.fileno())) == physical(before), name
        raw = handle.read()
        assert physical(os.fstat(handle.fileno())) == physical(before), name
    assert physical(path.lstat()) == physical(before) and len(raw) == before.st_size, name
    assert {"bytes":len(raw), "sha256":hashlib.sha256(raw).hexdigest()} == pin, name
    return raw
def cold_add(target, rows):
    assert type(rows) is dict
    for name, pin in rows.items():
        if name in target:
            assert target[name] == pin, "conflicting complete cold-source pin: " + name
        target[name] = pin
assert len(pins) == 510 and sum(row["bytes"] for row in pins.values()) == 85787987
catalog_path = "tools/runtime_cli/current-profiles.json"
catalog = cold_json(cold_read(root, catalog_path, pins[catalog_path]))
assert catalog["schema"] == "heptatorch.public-current-native.profiles.v1"
profile = catalog["profiles"]["main3908"]
native_name = "tools/current_runtime/main3884_call_forwarders_native_v1/contract.json"
assert profile["contract"] == native_name and profile["name"] == "main3908"
native = cold_json(cold_read(root, native_name, pins[native_name]))
assert native["schema"] == "heptatorch.main3884.call-forwarders.complete-native-build-contract.v1"
assert native["candidate"] == profile["source"] and native["functions"] == profile["functions"] == 3908
assert native["units"] == profile["units"] == 64 and native["cold_builds"] == 2
assert native["limits"] == profile["limits"] and native["expected_application_compiler_linker_children"] == 130
assert native["baseline_commit"] == profile["baseline_commit"] == "6c31c2b753f923276a2e9138709f6cb3974bcfda"
assert native["upstream_commit"] == profile["upstream_commit"] == "f33d8da316de8fdf27b504371f1a5310997ff548"
assert len(native["base_inputs"]) == 215 and len(native["local_inputs"]) == 18 and len(native["repository_inputs"]) == 284
current_cold = {}
cold_add(current_cold, profile["fixed_controller_inputs"])
cold_add(current_cold, native["repository_inputs"])
cold_add(current_cold, {profile["producer_namespace"] + "/" + name:pin for name,pin in native["local_inputs"].items()})
cold_add(current_cold, {native_name:pins[native_name], native["workflow_path"]:pins[native["workflow_path"]]})
assert len(current_cold) == 304 and sum(pin["bytes"] for pin in current_cold.values()) == 116786640
for name, pin in current_cold.items():
    if name in pins:
        assert pins[name] == pin, "old510/cold complete identity conflict: " + name
    else:
        cold_read(root, name, pin)
current_extra = {name:pin for name,pin in current_cold.items() if name not in pins}
assert len(current_extra) == 212 and sum(pin["bytes"] for pin in current_extra.values()) == 87359896
baseline = root.parent / "baseline"
for name, pin in native["base_inputs"].items():
    cold_read(baseline, name, pin)
assert sum(pin["bytes"] for pin in native["base_inputs"].values()) == 77789692
stream_name = native["streamed_gate_namespace"] + "/contract.json"
stream = cold_json(cold_read(root, stream_name, current_cold[stream_name]))
assert stream["schema"] == "heptatorch.linker-image16.object-stream-native-contract.v1"
assert stream["baseline_commit"] == native["baseline_commit"] and stream["upstream_commit"] == native["upstream_commit"]
assert stream["baseline_inputs"] == native["base_inputs"] and len(stream["current_inputs"]) == 12
assert stream["workflow_path"] in current_cold
for name, pin in stream["current_inputs"].items():
    assert current_cold.get(name) == pin, "complete streamed-source subset: " + name
manifest_name = native["source_preflight_manifest_path"]
source_inputs = cold_json(cold_read(root, manifest_name, current_cold[manifest_name]))
assert source_inputs["schema"] == "heptatorch.main3884-call-forwarders.source-preflight.inputs.v1"
assert source_inputs["complete_inputs"] == len(source_inputs["inputs"]) == 207
assert source_inputs["source"] == native["candidate"] and source_inputs["source_units"] == 64
for name, pin in source_inputs["inputs"].items():
    assert current_cold.get(name) == pin, "complete207-source subset: " + name
parent_name = native["source_namespace"] + "/parent-inputs.json"
parent_inputs = cold_json(cold_read(root, parent_name, current_cold[parent_name]))
assert parent_inputs["schema"] == "heptatorch.main3884-call-forwarders.exact-parent-inputs.v1" and len(parent_inputs["files"]) == 118
for name, pin in parent_inputs["files"].items():
    assert source_inputs["inputs"].get(name) == current_cold.get(name) == pin, "complete118-parent subset: " + name
cold_read(root.parent / "hepta", "docs/HIA_SELFHOST_CORE_SUPPORT.json", stream["upstream_contract"])
print(json.dumps({"status":"PASS_COMPLETE_DECLARED_COLD_SOURCE_INPUT_CLOSURE_ONLY",
    "original_fixed_inputs":510, "original_fixed_input_bytes":85787987,
    "current_native_inputs":304, "additional_current_inputs":212,
    "current_union_inputs":722, "current_union_input_bytes":173147883,
    "baseline_inputs":215, "baseline_input_bytes":77789692, "upstream_contract_inputs":1,
    "original207_source_inputs":207, "original118_parent_inputs":118,
    "all_original_inner_gates_required":True, "native_executed":False, "Torch_executed":False}),flush=True)
