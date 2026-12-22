#!/usr/bin/env python3
"""Apply the exact rank<=4 gradient-layout event delta to the pinned F32-fill basis."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import types

CONTRACT_SHA256 = "96736d3d49e3345b5f6ef3d18ed4e68020ef82875288e1fb6fbb3953ba029239"
PHYSICAL = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
            "st_size", "st_mtime_ns", "st_ctime_ns")
BUILDER = "tools/current_runtime/build.py"
INSPECTOR = "tools/stack_budget/inspect_stack.py"
SOURCE = "tools/current_runtime/source/"
CHANGED = tuple(["cloneoverlap_accumulate_extended","command","gradient_accumulate","history_accumulate_source","ranknmmad3128_accumulate","retainedlayout_accumulate","retainedlayout_previous_strided60015_accumulate","scanad3845_accumulate_leaf","typed_autograd217_accumulate"])
ADDED = tuple(["native_gradient_layout_copy_v1","native_gradient_layout_previous_gradient_accumulate_v1","native_gradient_layout_previous_history_accumulate_source_v1","native_gradient_layout_record_v1","runtime_gradient_layout_event_command_v1"])
MOVED_UNCHANGED = tuple(["leaflayout2849_previous_identity_gradient","mse3608_backward","ranknmmad3128_layout_obeys"])
ASSIGNMENT = {"leaflayout2849_previous_identity_gradient":"scan3920v1_09","mse3608_backward":"resize_inplace_storage_v1","native_gradient_layout_copy_v1":"scan3920v1_07","native_gradient_layout_previous_gradient_accumulate_v1":"scan3920v1_15","native_gradient_layout_previous_history_accumulate_source_v1":"scan3920v1_15","native_gradient_layout_record_v1":"scan3920v1_07","ranknmmad3128_layout_obeys":"scan3920v1_07","runtime_gradient_layout_event_command_v1":"scan3920v1_28"}
CHANGED_UNITS = set(["units/scan3920v1_07.hepta","units/scan3920v1_08.hepta","units/scan3920v1_09.hepta","units/scan3920v1_15.hepta","units/scan3920v1_21.hepta","units/scan3920v1_28.hepta","units/resize_inplace_storage_v1.hepta"])
LIMITS = {"blocks": 2560, "blocks_per_function": 256, "functions": 256,
          "image_bytes": 16777216, "instructions": 8192, "link_bytes": 33554432,
          "object_bytes": 1048576, "objects": 64, "parameters": 16, "results": 3,
          "source_bytes": 1048576, "stack_bytes": 8388608,
          "stack_path_bytes": 8384512, "stack_reserve_bytes": 4096}

def require(condition, message):
    if not condition:
        raise ValueError(message)

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def relative(name):
    path = PurePosixPath(name)
    require(name and not path.is_absolute() and str(path) == name
            and ".." not in path.parts and "\\" not in name, "invalid relative path")
    return name

def no_links(path):
    for part in (path, *path.parents):
        require(not part.is_symlink(), "symlink path: " + str(part))

def read(path, expected=None):
    path = Path(os.path.abspath(path))
    no_links(path)
    fd = os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
    with os.fdopen(fd, "rb") as stream:
        info = os.fstat(stream.fileno())
        require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1,
                "single-link regular file required: " + str(path))
        physical = {key: str(getattr(info, key)) for key in PHYSICAL}
        raw = stream.read()
        require(physical == {key: str(getattr(os.fstat(stream.fileno()), key))
                             for key in PHYSICAL}, "open file changed")
    no_links(path)
    require(physical == {key: str(getattr(path.lstat(), key)) for key in PHYSICAL},
            "input replaced: " + str(path))
    identity = pin(raw)
    if expected is not None:
        require(identity == {key: expected[key] for key in ("bytes", "sha256")},
                "input pin differs: " + str(path))
    return raw, {**identity, "physical": physical}

def write(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        require(stream.write(raw) == len(raw), "short write")
        stream.flush()
        os.fsync(stream.fileno())
    require(read(path)[0] == raw, "saved bytes differ: " + str(path))

def main():
    if not __debug__:
        raise SystemExit("optimized Python is unsupported; omit -O and -OO")
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--basis", type=Path, required=True,
                        help="exact F32 no-grad-fill 617b/8e8a source root")
    parser.add_argument("--output", type=Path, required=True,
                        help="absent directory for complete new source and inverse")
    args = parser.parse_args()
    home = Path(os.path.abspath(__file__)).parent
    basis = Path(os.path.abspath(args.basis))
    output = Path(os.path.abspath(args.output))
    for path in (home, basis, output):
        no_links(path)
    require(basis.is_dir(), "basis must exist")
    require(not output.exists() and output.parent.is_dir(), "output must be absent with existing parent")
    require(output != basis and basis not in output.parents, "output must be outside basis")
    require(output != home and home not in output.parents, "output must be outside package")
    inputs = {}
    def bind_input(path, expected=None):
        raw, state = read(path, expected)
        key = str(Path(os.path.abspath(path)))
        require(key not in inputs or inputs[key] == state, "input changed between reads")
        inputs[key] = state
        return raw
    bind_input(home / "apply.py")
    contract_raw = bind_input(home / "contract.json")
    require(pin(contract_raw)["sha256"] == CONTRACT_SHA256, "contract differs")
    contract = json.loads(contract_raw)
    require(contract["schema"] == "heptatorch.gradient-layout-event.source-contract.r39.v1",
            "wrong source contract")
    require(contract["assignment"] == ASSIGNMENT and contract["limits"] == LIMITS,
            "placement or capacities differ")
    require(tuple(contract["changed"]) == CHANGED and tuple(contract["added"]) == ADDED
            and tuple(contract["moved_unchanged"]) == MOVED_UNCHANGED, "function inventory differs")
    payloads = {name: bind_input(home / relative(name), expected)
                for name, expected in contract["payloads"].items()}
    before_manifest_raw = payloads["before-manifest.json"]
    after_manifest_raw = payloads["candidate-manifest.json"]
    require(pin(before_manifest_raw)["sha256"] ==
            "8e8a08d344621728c24bdbe23307f229f1e1e2efcf17e1604ba101b25e71b6e4", "wrong predecessor manifest")
    require(pin(after_manifest_raw)["sha256"] ==
            "35746baa1598ffb148da3daecb8f04d9d8311ea1979a2593af0fa937874819ef", "wrong candidate manifest")
    before_manifest = json.loads(before_manifest_raw)
    after_manifest = json.loads(after_manifest_raw)
    paths = {BUILDER, INSPECTOR, SOURCE + "manifest.json", SOURCE + before_manifest["runtime"]["path"]}
    paths.update(SOURCE + row["path"] for row in before_manifest["units"])
    require(len(paths) == 38 and len(before_manifest["units"]) == 34, "complete 38-file/34-unit basis required")
    require(set(contract["basis_files"]) == paths == set(contract["candidate_files"]), "source inventory differs")
    originals = {name: bind_input(basis / relative(name), expected)
                 for name, expected in contract["basis_files"].items()}
    require(originals[SOURCE + "manifest.json"] == before_manifest_raw, "basis manifest carrier differs")
    module = types.ModuleType("pinned_gradient_layout_source_builder")
    module.__file__ = str(basis / BUILDER)
    sys.modules[module.__name__] = module
    exec(compile(originals[BUILDER], module.__file__, "exec"), module.__dict__)
    B = module
    require(B.LIMITS == LIMITS and len(B.LIMITS) == 14, "original 14 capacities differ")
    require(set(B.SUPPORT) == {"rng03", "owners"}, "support names differ")
    def bind_source(path, expected_sha=None):
        key = str(Path(os.path.abspath(path)).relative_to(basis))
        require(key in contract["basis_files"], "unlisted basis source")
        raw = bind_input(path, contract["basis_files"][key])
        require(expected_sha is None or pin(raw)["sha256"] == expected_sha, "builder source pin differs")
        return raw
    runtime, units, before_check = B.check_sources(before_manifest, basis / SOURCE, bind_source)
    require(pin(runtime)["sha256"] ==
            "617b4c0a56c7cbd1df62012cfc18db1329f0eaf59db3115bfd8b2b730ffbeb4a", "wrong predecessor runtime")
    prior = B.parse_source(runtime)
    require(prior["functions"] == 3879 and before_check["complete_core_bodies_matched"] == 3879,
            "complete parent function count differs")
    old = {name: payloads["old/" + name + ".hepta"] for name in CHANGED}
    new = {name: payloads["new/" + name + ".hepta"] for name in CHANGED}
    added = {name: payloads["added/" + name + ".hepta"] for name in ADDED}
    for name in CHANGED:
        require(prior["definitions"][name] == old[name] and runtime.count(old[name]) == 1,
                "wrong complete old function: " + name)
    for name in MOVED_UNCHANGED:
        require(prior["definitions"][name] == payloads["moved/" + name + ".hepta"],
                "moved complete function differs: " + name)
    record_call = b'  layout_event:u64 = call(s_ok7,leaf_ok7,g_ok7) {"function":"native_gradient_layout_record_v1"}\n'
    for name in CHANGED:
        if name not in {"command", "gradient_accumulate", "history_accumulate_source"}:
            require(new[name].count(record_call) == 1 and new[name].replace(record_call, b"") == old[name],
                    "accumulation success hook inverse differs: " + name)
    for name in ("gradient_accumulate", "history_accumulate_source"):
        renamed = "native_gradient_layout_previous_" + name + "_v1"
        require(added[renamed] == old[name].replace(("fn " + name + "(").encode(),
                ("fn " + renamed + "(").encode(), 1), "legacy body rename differs")
    require(set(contract["added_order"]) == set(ADDED) and len(contract["added_order"]) == len(ADDED),
            "added body order inventory differs")
    new_runtime = runtime
    for name in CHANGED:
        new_runtime = new_runtime.replace(old[name], new[name])
    new_runtime += b"".join(added[name] for name in contract["added_order"])
    require(pin(new_runtime)["sha256"] ==
            "04ec01b52323a926099945184e20ecd4f8d20455b006c83996b9ed1aabdaef57", "complete target runtime differs")
    parsed = B.parse_source(new_runtime)
    definitions = parsed["definitions"]
    require(parsed["functions"] == 3884 and set(definitions) == set(prior["definitions"]) | set(ADDED),
            "function population differs")
    require({name for name in prior["definitions"] if prior["definitions"][name] != definitions[name]}
            == set(CHANGED), "unrelated body changed")
    for name in CHANGED:
        require(definitions[name] == new[name], "complete changed function differs")
    for name in ADDED:
        require(definitions[name] == added[name], "complete added function differs")
    for name in MOVED_UNCHANGED:
        require(definitions[name] == prior["definitions"][name], "moved body was changed")
    require(pin(definitions["ranknmmad3128_previous_gradient_get_public"])["sha256"] ==
            "d46815347e5695bcbe33ffae531d24a3071ff37f5f65c4767e8a321d0ef95590", "owned gradient changed")
    locations, bodies = {}, {}
    for entry, raw, parsed_unit in units:
        for name, body in parsed_unit["definitions"].items():
            if entry["name"] not in B.SUPPORT or name in parsed_unit["exports"]:
                locations[name] = entry["name"]
                bodies[name] = body
    require({name: locations[name] for name in MOVED_UNCHANGED} == contract["moved_from"],
            "move parent unit differs")
    locations.update(ASSIGNMENT)
    bodies.update(definitions)
    outputs = {BUILDER: originals[BUILDER], INSPECTOR: originals[INSPECTOR],
               SOURCE + before_manifest["runtime"]["path"]: new_runtime}
    inverse = {BUILDER: originals[BUILDER], INSPECTOR: originals[INSPECTOR],
               SOURCE + "manifest.json": before_manifest_raw}
    restored_runtime = new_runtime
    for name in reversed(contract["added_order"]):
        require(restored_runtime.endswith(added[name]), "added helper suffix differs")
        restored_runtime = restored_runtime[:-len(added[name])]
    for name in reversed(CHANGED):
        require(restored_runtime.count(new[name]) == 1, "inverse function occurrence differs")
        restored_runtime = restored_runtime.replace(new[name], old[name])
    require(restored_runtime == runtime, "complete runtime inverse differs")
    inverse[SOURCE + before_manifest["runtime"]["path"]] = restored_runtime
    unit_proof, changed_units = [], []
    def declaration(name):
        match = B.HEADER.match(bodies[name])
        require(match is not None, "missing complete function header: " + name)
        return (b"fn " + match[1] + b"(" + match[2] + b") -> (" + match[3]
                + b") effects(" + match[4] + b") external()\n")
    for entry, raw, parsed_unit in units:
        unit_name, rel = entry["name"], entry["path"]
        old_order = list(parsed_unit["definitions"])
        first = raw.index(parsed_unit["definitions"][old_order[0]])
        prefix = raw[:first]
        require(raw == prefix + b"".join(parsed_unit["definitions"][name] for name in old_order),
                "complete original unit framing differs")
        if unit_name in B.SUPPORT:
            candidate = raw
            order = old_order
            recovered = raw
        else:
            members = {name for name in definitions if locations[name] == unit_name}
            order = [name for name in old_order if name in members] + sorted(members - set(old_order))
            if order == old_order and all(bodies[name] == parsed_unit["definitions"][name] for name in order):
                candidate = raw
            else:
                imports = {target.decode() for name in order for target in B.CALL.findall(bodies[name])} - set(order)
                candidate = (raw[:raw.index(b"\n") + 1] + b"exports("
                             + ",".join(order).encode() + b")\n"
                             + b"".join(declaration(name) for name in sorted(imports))
                             + b"".join(bodies[name] for name in order))
            recovered = prefix + b"".join(old[name] if name in old else bodies[name] for name in old_order)
        require(recovered == raw, "complete unit inverse differs: " + unit_name)
        if candidate != raw:
            changed_units.append(rel)
        outputs[SOURCE + rel] = candidate
        inverse[SOURCE + rel] = recovered
        parsed_candidate = B.parse_source(candidate, unit=True)
        unit_proof.append({"name": unit_name, "path": rel, "before": pin(raw), "after": pin(candidate),
                           "inverse": pin(recovered), "complete_inverse_exact": True,
                           "support_full_bytes_preserved": unit_name in B.SUPPORT and candidate == raw,
                           "old_order": old_order, "new_order": order,
                           "imports_removed": sorted(set(parsed_unit["imports"]) - set(parsed_candidate["imports"])),
                           "imports_added": sorted(set(parsed_candidate["imports"]) - set(parsed_unit["imports"]))})
    require(set(changed_units) == CHANGED_UNITS, "changed unit set differs")
    expected_manifest = json.loads(before_manifest_raw)
    expected_manifest["name"] += "-gradient-layout-warning-event-v1"
    expected_manifest["runtime"]["sha256"] = pin(new_runtime)["sha256"]
    for key in ("functions", "blocks", "instructions"):
        expected_manifest["runtime"][key] = parsed[key]
    for entry in expected_manifest["units"]:
        entry["sha256"] = pin(outputs[SOURCE + entry["path"]])["sha256"]
        if entry["path"] in changed_units:
            entry.pop("expected_object_sha256", None)
    expected_manifest.pop("expected_native_sha256", None)
    require(encode(expected_manifest) == after_manifest_raw, "complete target manifest differs")
    outputs[SOURCE + "manifest.json"] = after_manifest_raw
    require(set(outputs) == set(inverse) == paths, "incomplete source or inverse")
    for name in paths:
        require(pin(outputs[name]) == contract["candidate_files"][name], "target source differs: " + name)
        require(inverse[name] == originals[name], "complete old source inverse differs: " + name)
    require({path: read(Path(path))[1] for path in inputs} == inputs, "inputs changed before writing")
    output.mkdir(mode=0o700)
    for name in sorted(paths):
        write(output / name, outputs[name])
        write(output / "inverse/basis" / name, inverse[name])
    def generated(path, expected_sha=None):
        name = str(Path(os.path.abspath(path)).relative_to(output))
        require(name in contract["candidate_files"], "unlisted generated source")
        raw, _ = read(path, contract["candidate_files"][name])
        require(expected_sha is None or pin(raw)["sha256"] == expected_sha, "generated source pin differs")
        return raw
    _, verified_units, after_check = B.check_sources(after_manifest, output / SOURCE, generated)
    require(after_check["complete_core_bodies_matched"] == 3884, "complete target body validation differs")
    source_calls = sum(1 for _, _, parsed_unit in verified_units
                       for body in parsed_unit["definitions"].values()
                       for target in B.CALL.findall(body) if target.decode() in parsed_unit["imports"])
    require(source_calls == contract["source_external_calls"] == 32711 and source_calls <= 32768,
            "external-call count differs")
    after = {path: read(Path(path))[1] for path in inputs}
    require(after == inputs, "original bytes or nine physical fields changed")
    for name in sorted(paths):
        read(output / name, contract["candidate_files"][name])
        require(read(output / "inverse/basis" / name)[0] == originals[name], "saved inverse differs")
    write(output / "inputs-before.json", encode(inputs))
    write(output / "inputs-after.json", encode(after))
    write(output / "inverse/proof.json", encode({"complete_old_source_files": 38,
          "complete_runtime_inverse_exact": True, "complete_manifest_inverse_exact": True,
          "support_private_bodies_never_rewritten": True, "units": unit_proof}))
    report = {"schema": "heptatorch.gradient-layout-event.public-source-replay.r39.v1",
              "status": "PASS_EXACT_WARNING_SOURCE_AND_FULL_INVERSE",
              "basis": str(basis), "output": str(output), "source_files": 38, "units": 34,
              "functions_before": 3879, "functions_after": 3884,
              "unchanged_existing_functions": 3870, "changed_existing_functions": list(CHANGED),
              "added_functions": list(ADDED), "moved_complete_functions": list(MOVED_UNCHANGED),
              "changed_units": changed_units, "source_external_calls": source_calls,
              "source_external_call_cap": 32768, "actual_elf_relocations_measured": False,
              "basis_manifest": pin(before_manifest_raw), "candidate_manifest": pin(after_manifest_raw),
              "basis_runtime": pin(runtime), "candidate_runtime": pin(new_runtime),
              "all38_target_files_exact": True, "all38_complete_preimages_recovered": True,
              "support_units_full_bytes_preserved": True, "original14_capacities": LIMITS,
              "all_input_bytes_and_nine_physical_fields_unchanged": True,
              "native_compiled": False, "native_executed": False, "Torch_executed": False,
              "numerical_qualification_transferred": False, "default_changed": False,
              "diagnostic_rank_limit": 4, "snapshot_opcode": 60133,
              "snapshot_payload_bytes": 144, "snapshot_owns_tensor_reference": False,
              "snapshot_reset_before_backward_opcodes": [57, 58],
              "warning_always_override_qualified": False, "production_oracle_qualified": False,
              "all17_global_gates": "HOLD/open", "full_pytorch_rewrite_complete": False}
    write(output / "report.json", encode(report))
    print(json.dumps({key: report[key] for key in ("status", "output", "source_files", "units",
          "functions_after", "source_external_calls", "candidate_runtime", "candidate_manifest")}, sort_keys=True))

if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(json.dumps({"status": "FAIL", "error": str(error)}), file=sys.stderr)
        raise SystemExit(1)
