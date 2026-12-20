"""Cold build declared native function replacements under the original limits."""
from pathlib import Path
import argparse
import hashlib
import importlib.util
import json
import re
import struct
import subprocess
import time
import sys

COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"
PARSER = "ce3a497d236630c1d819158bba6bf8831afe14c84460ae5b31382018cbc0d21a"
INSPECTOR = "71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"
BASELINE_SOURCE = "c5f1ce5c1cc325f8e6731d042d0ee6644759f0655be3d7f04730aa6476b3ab72"
BASELINE_NATIVE = "c0d3543464a91c785d41c74d490796b789fc6febff9830335733d319ef7971bf"
BASELINE_CONTRACT = "9ecd0ab8b26dd5d7f7910bf1bd9bf5a470f7974eed946eb118f9e3b0a11c0b95"
BASELINE_MANIFEST = "14acbfccafd7ca7752bacf92062d81b03944f442875dd357778f306787644690"
LIMITS = dict(source_bytes=1048576, object_bytes=1048576, functions=256,
              blocks=2560, blocks_per_function=256, instructions=8192,
              parameters=16, results=3, objects=64, link_bytes=33554432,
              image_bytes=16777216, stack_bytes=8388608,
              stack_path_bytes=8384512, stack_reserve_bytes=4096)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def write(path, value):
    raw = value if isinstance(value, bytes) else (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()
    with path.open("xb") as stream:
        stream.write(raw)


def main():
    if not (__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):
        raise RuntimeError("use checked Python -I -S -B")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--basis", type=Path, required=True)
    parser.add_argument("--change", type=Path, required=True)
    parser.add_argument("--change-spec", type=Path, default=Path("source-change.json"))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--aggregate", type=Path)
    args = parser.parse_args()
    basis, change = args.basis.resolve(strict=True), args.change.resolve(strict=True)
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    source_dir = output / "sources"
    source_dir.mkdir()
    inputs = {}

    def read(path, expected=None):
        path = path.resolve(strict=True)
        raw = path.read_bytes()
        if expected is not None:
            assert pin(raw)["sha256"] == expected, str(path)
        assert path not in inputs or raw == inputs[path]
        inputs[path] = raw
        return raw

    def load(path, expected, name):
        raw = read(path, expected)
        module = importlib.util.module_from_spec(importlib.util.spec_from_file_location(name, path))
        exec(compile(raw, str(path), "exec"), module.__dict__)
        return module

    root = Path(__file__).resolve().parents[3]
    builder_source = read(Path(__file__))
    write(output / "build_candidate.executed.py", builder_source)
    P = load(root / "tools/current_runtime/linker_input32_v1/portable.py", PARSER, "fixed_source_parser")
    I = load(root / "tools/stack_budget/inspect_stack.py", INSPECTOR, "fixed_stack_inspector")
    contract_raw = read(Path(__file__).resolve().parent / "baseline-contract.json", BASELINE_CONTRACT)
    contract = json.loads(contract_raw)
    assert contract["schema"] == "heptatorch.native3924.stable-baseline-contract.v1"
    original = json.loads(read(basis / "build.json"))
    manifest_raw = read(basis / "manifest.json", BASELINE_MANIFEST)
    manifest = json.loads(manifest_raw)
    assert pin(manifest_raw) == contract["manifest"]
    assert original["limits"] == contract["limits"] == LIMITS
    assert original["source_sha256"] == manifest["runtime"]["sha256"] == contract["source"]["sha256"] == BASELINE_SOURCE
    assert original["native_sha256"] == contract["native"]["sha256"] == BASELINE_NATIVE
    assert original["native_bytes"] == contract["native"]["bytes"]
    assert original["compiler_sha256"] == COMPILER
    assert original["linker_sha256"] == LINKER
    assert original["manifest_sha256"] == contract["manifest"]["sha256"] == BASELINE_MANIFEST
    assert contract["toolchain"]["stack-module-compiler"]["sha256"] == COMPILER
    assert contract["toolchain"]["stack-linker-session"]["sha256"] == LINKER
    for key in ("functions", "blocks", "instructions"):
        assert original[key] == manifest["runtime"][key] == contract["source"][key]
    assert [row["name"] for row in original["units"]] == [row["name"] for row in contract["units"]]
    for row, wanted in zip(original["units"], contract["units"]):
        assert row["source_sha256"] == wanted["source"]["sha256"]
        assert dict(bytes=row["object_bytes"], sha256=row["object_sha256"]) == wanted["object"]
        for key in ("functions", "blocks", "instructions", "compiler_exit", "compiler_stderr_bytes"):
            assert row[key] == wanted[key]
    write(output / "baseline-contract.json", contract_raw)
    spec = json.loads(read(change / args.change_spec))
    assert spec["original_projected_runtime_sha256"] == BASELINE_SOURCE
    edits = spec.get("edits", [spec])
    assert isinstance(edits, list) and edits
    changes = []
    for entry in edits:
        name, unit_name = entry["function"], entry["unit"]
        old = read(change / entry.get("original_file", "original.hepta"), entry["original_sha256"])
        new = read(change / entry.get("replacement_file", "replacement.hepta"), entry["replacement_sha256"])
        assert old != new and old.splitlines()[0] == new.splitlines()[0]
        assert old.startswith(("fn " + name + "(").encode())
        changes.append(dict(function=name, unit=unit_name, old=old, new=new))
    names = [entry["function"] for entry in changes]
    assert len(set(names)) == len(names)
    units = {entry["unit"] for entry in changes}
    assert units <= {entry["name"] for entry in manifest["units"]}

    def replace_functions(raw, selected):
        changed = raw
        for entry in selected:
            assert changed.count(entry["old"]) == 1
            changed = changed.replace(entry["old"], entry["new"], 1)
        inverse = changed
        for entry in reversed(selected):
            assert inverse.count(entry["new"]) == 1
            inverse = inverse.replace(entry["new"], entry["old"], 1)
        assert inverse == raw
        return changed

    runtime = read(basis / "runtime.hepta", spec["original_projected_runtime_sha256"])
    assert pin(runtime) == {key: contract["source"][key] for key in ("bytes", "sha256")}
    changed_runtime = replace_functions(runtime, changes)
    assert pin(changed_runtime)["sha256"] == spec["replacement_projected_runtime_sha256"]
    parsed_original = P.parse_source(runtime)
    parsed_runtime = P.parse_source(changed_runtime)
    assert parsed_runtime["signatures"] == parsed_original["signatures"]
    assert {n for n in parsed_original["definitions"]
            if parsed_original["definitions"][n] != parsed_runtime["definitions"][n]} == set(names)
    full_record = None
    if args.aggregate is not None:
        full_source = read(args.aggregate, "64f3cdb5d211eb9e3f3b4fe9ebb543a0d2fdc05e50e674fdc906985bf37f75d5")
        full_original = P.parse_source(full_source)
        assert full_original["functions"] == 3924
        assert all(full_original["definitions"][fn] == body for fn, body in parsed_original["definitions"].items())
        changed_full_source = replace_functions(full_source, changes)
        full_current = P.parse_source(changed_full_source)
        assert full_current["signatures"] == full_original["signatures"]
        assert {fn for fn in full_original["definitions"] if full_original["definitions"][fn] != full_current["definitions"][fn]} == set(names)
        assert all(full_current["definitions"][fn] == body for fn, body in parsed_runtime["definitions"].items())
        write(source_dir / "full-aggregate.hepta", changed_full_source)
        full_record = dict(original=pin(full_source), current=pin(changed_full_source), functions=3924, changed_functions=names, whole_inverse=True, projection_bodies_equal=True)
        write(source_dir / "full-aggregate-manifest.json", full_record)
    write(source_dir / "runtime.hepta", changed_runtime)
    write(output / "source-change.json", spec)
    for index, entry in enumerate(changes):
        prefix = "" if len(changes) == 1 else str(index).zfill(2) + "-"
        write(output / (prefix + "original.hepta"), entry["old"])
        write(output / (prefix + "replacement.hepta"), entry["new"])
    expected = {row["name"]: row for row in original["units"]}
    assert len(expected) == len(manifest["units"]) == 31
    assert [row["name"] for row in original["units"]] == [row["name"] for row in manifest["units"]]
    assert all(entry["sha256"] == expected[entry["name"]]["source_sha256"] for entry in manifest["units"])
    source_rows = []
    source_limits = []
    external_calls = 0
    candidate_manifest = dict(manifest)
    candidate_manifest["name"] = "scan3924_declared_function_replacements"
    candidate_manifest["runtime"] = dict(manifest["runtime"], sha256=pin(changed_runtime)["sha256"],
                                         functions=parsed_runtime["functions"],
                                         blocks=parsed_runtime["blocks"],
                                         instructions=parsed_runtime["instructions"])
    candidate_manifest["units"] = []
    def check_unit_limits(raw, parsed):
        signatures = parsed["signatures"].values()
        blocks = [re.findall(rb"^block " + P.NAME + rb"\(([^\n]*)\)$", body, re.M)
                  for body in parsed["definitions"].values()]
        parameters = [len(signature[0]) for signature in signatures]
        parameters.extend(len(args.split(b",")) if args else 0 for group in blocks for args in group)
        measured = dict(source_bytes=len(raw), functions=len(parsed["signatures"]),
                        blocks=parsed["blocks"], instructions=parsed["instructions"],
                        blocks_per_function=max(map(len, blocks)), parameters=max(parameters),
                        results=max(len(signature[1]) for signature in parsed["signatures"].values()))
        assert all(actual <= LIMITS[key] for key, actual in measured.items()), measured
        return measured

    for entry, wanted in zip(manifest["units"], contract["units"]):
        unit = entry["name"]
        assert unit == wanted["name"]
        raw = read(basis / (unit + ".hepta"), entry["sha256"])
        assert pin(raw) == wanted["source"]
        assert pin(read(basis / (unit + ".o"), wanted["object"]["sha256"])) == wanted["object"]
        before = P.parse_source(raw, unit=True)
        check_unit_limits(raw, before)
        for key in ("functions", "blocks", "instructions"):
            assert before[key] == wanted[key]
        selected = [entry for entry in changes if entry["unit"] == unit]
        changed = replace_functions(raw, selected)
        assert all(entry["old"] not in raw for entry in changes if entry["unit"] != unit)
        after = P.parse_source(changed, unit=True)
        source_limits.append(dict(name=unit, measured=check_unit_limits(changed, after)))
        assert before["signatures"] == after["signatures"]
        assert before["exports"] == after["exports"]
        assert before["imports"] == after["imports"]
        different = [n for n in before["definitions"] if before["definitions"][n] != after["definitions"][n]]
        assert set(different) == {entry["function"] for entry in selected}
        if unit not in ("rng03", "owners"):
            for fn, body in after["definitions"].items():
                assert parsed_runtime["definitions"][fn] == body
        external_calls += sum(target.decode() in after["imports"] for target in P.CALL.findall(changed))
        write(source_dir / (unit + ".hepta"), changed)
        source_rows.append((unit, changed, after))
        candidate_manifest["units"].append(dict(entry, path=unit + ".hepta", sha256=pin(changed)["sha256"]))
    assert external_calls <= 32768
    assert len(source_rows) <= LIMITS["objects"]
    write(source_dir / "manifest.json", candidate_manifest)
    tool_dir = output / "toolchain"
    tool_dir.mkdir()
    for tool, expected_sha in (("stack-module-compiler", COMPILER), ("stack-linker-session", LINKER)):
        raw = read(basis / "toolchain" / tool, expected_sha)
        assert pin(raw) == contract["toolchain"][tool]
        write(tool_dir / tool, raw)
        (tool_dir / tool).chmod(0o500)
    records = []
    views = []
    objects = []
    started = time.monotonic()

    def run(label, tool, raw, suffix):
        begin = time.monotonic()
        result = subprocess.run([str(tool)], input=raw, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, cwd=output, env={"PATH": ""}, timeout=120)
        write(output / (label + suffix), result.stdout)
        write(output / (label + ".stderr"), result.stderr)
        record = dict(name=label, input=pin(raw), output=pin(result.stdout),
                      stderr=pin(result.stderr), exit_code=result.returncode,
                      elapsed_seconds=time.monotonic() - begin)
        records.append(record)
        assert result.returncode == 0 and result.stderr == b"", record
        assert result.stdout[:6] == b"\x7fELF\x02\x01"
        return result.stdout

    for unit, raw, parsed in source_rows:
        obj = run(unit, tool_dir / "stack-module-compiler", raw, ".o")
        assert len(obj) <= original["limits"]["object_bytes"]
        assert struct.unpack_from("<H", obj, 16)[0] == 1
        if unit not in units:
            assert pin(obj) == dict(bytes=expected[unit]["object_bytes"], sha256=expected[unit]["object_sha256"])
        views.append(I.inspect(raw, obj))
        objects.append(obj)
        print(json.dumps(dict(unit=unit, status="PASS_NATIVE_COMPILE", changed=unit in units)), flush=True)
    stack = I.longest(views)
    assert stack["maximum_path_bytes"] <= original["limits"]["stack_path_bytes"]
    assert stack["reserved_helper_and_startup_bytes"] == LIMITS["stack_reserve_bytes"]
    assert stack["required_stack_bytes"] <= LIMITS["stack_bytes"]
    request = b"HIACGS01" + struct.pack("<3Q", len(objects), 4, 0) + b"step"
    request += b"".join(struct.pack("<Q", len(obj)) + obj for obj in objects)
    assert len(request) <= original["limits"]["link_bytes"]
    write(output / "link.request.bin", request)
    image = run("heptatorch", tool_dir / "stack-linker-session", request, "")
    assert len(image) <= original["limits"]["image_bytes"]
    assert struct.unpack_from("<H", image, 16)[0] == 2
    (output / "heptatorch").chmod(0o500)
    for path, raw in inputs.items():
        assert path.read_bytes() == raw, "input changed during build"
    report = dict(status="PASS_DECLARED_FUNCTION_NATIVE_COLD_BUILD_ONLY", changed_functions=names,
                  changed_units=sorted(units), source=pin(changed_runtime), full_source=full_record,
                  projected_functions=parsed_runtime["functions"], native=pin(image),
                  original_native=dict(bytes=original["native_bytes"], sha256=original["native_sha256"]),
                  unchanged_objects=31-len(units), units=31, processes=records, external_calls=external_calls,
                  compiler_sha256=COMPILER, linker_sha256=LINKER, parser_sha256=PARSER,
                  inspector_sha256=INSPECTOR, limits=original["limits"],
                  baseline_contract=pin(contract_raw), unit_resource_measurements=source_limits,
                  stack={k: v for k, v in stack.items() if k != "per_function_path_bytes"},
                  complete_original_source_inverse=True, unchanged_signatures_exports_imports=True,
                  all_inputs_unchanged=True, inputs={str(p):pin(b) for p,b in inputs.items()},
                  elapsed_seconds=time.monotonic() - started, full_PyTorch_qualification=False,
                  numerical_qualification=False, old_physical_qualification_transferred=False)
    if len(changes) == 1:
        report.update(changed_function=names[0], changed_unit=changes[0]["unit"])
    write(output / "report.json", report)
    print(json.dumps({k:v for k,v in report.items() if k not in ("processes","inputs")}), flush=True)


if __name__ == "__main__":
    main()
