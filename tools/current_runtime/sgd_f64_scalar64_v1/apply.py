#!/usr/bin/env python3
"""Add the binary64 SGD command to the complete GELU/F64 HIA runtime."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import types

PARENT_SOURCE = "276d34126d6efbd30b24e9e61b7e0d5a9a92a64ae1c570f1889dfbe7fbedeb89"
PARENT_MANIFEST = "5b43cd47f889b52768984ec987fb8171f0421ebe8b95a6520e672e91414d8c69"
PARENT_BUILDER = "7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"
ADDED = ("f64sgd_scalar64_step_v1", "sgd_scalar64_command_v1")


def require(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    parent, output = args.parent.resolve(strict=True), args.output.absolute()
    require(not output.exists() and not output.is_symlink(), "output must be new")
    source = parent / "tools/current_runtime/source"
    snapshots = {}

    def bind(path, expected=None):
        path = Path(path)
        require(path.is_file() and not path.is_symlink(), "regular source required")
        raw = path.read_bytes()
        require(expected is None or sha(raw) == expected, "input differs: " + str(path))
        require(path not in snapshots or snapshots[path] == raw, "input changed during derivation")
        snapshots[path] = raw
        return raw

    builder_path = parent / "tools/current_runtime/build.py"
    builder_raw = bind(builder_path, PARENT_BUILDER)
    builder = types.ModuleType("fixed_parent_builder")
    builder.__file__ = str(builder_path)
    exec(compile(builder_raw, str(builder_path), "exec"), builder.__dict__)
    old_manifest = json.loads(bind(source / "manifest.json", PARENT_MANIFEST))
    old_runtime, unit_rows, old_summary = builder.check_sources(old_manifest, source, bind)
    require(sha(old_runtime) == PARENT_SOURCE and old_summary["functions"] == 3858,
            "the complete GELU/F64 parent is required")
    old_definitions = builder.parse_source(old_runtime)["definitions"]
    definitions = dict(old_definitions)
    functions = Path(__file__).resolve().parent / "functions"
    for name in ADDED:
        raw = bind(functions / (name + ".hepta"))
        parsed = builder.parse_source(b"hia-asm.v1 hepta.hia.program.v8 sgd_scalar64_delta\n" + raw)
        require(list(parsed["definitions"]) == [name], "unexpected delta function")
        require(name not in definitions, "function already exists")
        definitions[name] = raw

    # Preserve the previous SGD update exactly except for its scalar precision
    # and the leaf's requires_grad flag. An existing gradient remains eligible
    # after requires_grad_(False), as for the ordinary eager optimizer.
    expected_step = old_definitions["f64sgd2971_step"]
    substitutions = (
        (b"fn f64sgd2971_step(", b"fn f64sgd_scalar64_step_v1("),
        (b'const() {"value":2139095039}', b'const() {"value":9218868437227405311}'),
        (b'const() {"value":2147483648}', b'const() {"value":9223372036854775808}'),
        (b"v14:bool = compare.eq(v12,v13)", b"v14:bool = compare.le(v12,v13)"),
        (b'v39:u64 = call(begin_lr) {"function":"widen32"}', b"v39:u64 = bit.or(begin_lr,begin_lr)"),
    )
    for before, after in substitutions:
        require(expected_step.count(before) == 1, "SGD parent body changed")
        expected_step = expected_step.replace(before, after)
    require(expected_step == definitions[ADDED[0]], "SGD scalar64 delta exceeds its declared changes")

    old_command = old_definitions["command"]
    before = b"entry(session_mode_command)\n"
    require(old_command.count(before) == 1, "parent command entry changed")
    routing = b'''entry(scalar64_sgd_command)
block scalar64_sgd_command(sgd_r:readbuf,sgd_o:mutbuf,sgd_s:mutbuf,sgd_rec:u64,sgd_at:u64,sgd_floor:u64)
  sgd_opcode:u64 = call(sgd_r,sgd_rec) {"function":"getr"}
  sgd_scalar64_code:u64 = const() {"value":60130}
  sgd_selected:bool = compare.eq(sgd_opcode,sgd_scalar64_code)
  branch sgd_selected scalar64_sgd_selected(sgd_r,sgd_o,sgd_s,sgd_rec,sgd_at) session_mode_command(sgd_r,sgd_o,sgd_s,sgd_rec,sgd_at,sgd_floor)
block scalar64_sgd_selected(sgd_cr:readbuf,sgd_co:mutbuf,sgd_cs:mutbuf,sgd_cc:u64,sgd_ca:u64)
  sgd_reply:u64 = call(sgd_cr,sgd_co,sgd_cs,sgd_cc,sgd_ca) {"function":"sgd_scalar64_command_v1"}
  ret(sgd_reply)
'''
    old_header = old_command.split(b" entry(", 1)[0]
    new_header = old_header.replace(b"mode_", b"sgd_")
    definitions["command"] = old_command.replace(before, routing).replace(old_header, new_header, 1)
    require(definitions["command"].replace(routing, before).replace(new_header, old_header, 1)
            == old_command, "command inverse differs")
    runtime = old_runtime.split(b"\n", 1)[0] + b"\n" + b"".join(definitions.values())
    parsed_runtime = builder.parse_source(runtime)
    preserved = [name for name in old_definitions if definitions[name] == old_definitions[name]]
    require(len(preserved) == 3857 and len(definitions) == 3860, "unexpected whole-body change")
    by_unit = {entry["name"]: (entry, raw, parsed) for entry, raw, parsed in unit_rows}
    ownership = {name: unit for unit, (_, _, parsed) in by_unit.items()
                 for name in parsed["definitions"]}
    placements = {
        ADDED[0]: ownership["f64sgd2971_step"],
        ADDED[1]: ownership["command"],
    }
    bodies = {name: body for _, _, parsed in unit_rows for name, body in parsed["definitions"].items()}
    bodies.update(definitions)
    affected = set(placements.values())
    new_manifest = json.loads(encode(old_manifest))
    new_manifest.pop("expected_native_sha256", None)
    new_manifest["name"] += "-sgd-f64-scalar64-v1"
    new_manifest["runtime"] = {"path": "runtime.hepta", "sha256": sha(runtime),
                               **{key: parsed_runtime[key] for key in ("functions", "blocks", "instructions")}}
    generated = {}
    for entry in new_manifest["units"]:
        unit = entry["name"]
        if unit not in affected:
            continue
        _, old_raw, parsed = by_unit[unit]
        local = dict(parsed["definitions"])
        for name in local:
            local[name] = definitions.get(name, local[name])
        local.update({name: definitions[name] for name, destination in placements.items() if destination == unit})
        needed = {target.decode() for body in local.values() for target in builder.CALL.findall(body)} - set(local)
        headers = []
        for name in sorted(needed):
            match = builder.HEADER.match(bodies[name])
            require(match is not None, "missing function signature: " + name)
            headers.append(b"fn " + match[1] + b"(" + match[2] + b") -> (" + match[3]
                           + b") effects(" + match[4] + b") external()\n")
        exports = sorted(set(parsed["exports"]) | {name for name, destination in placements.items() if destination == unit})
        raw = old_raw.split(b"\n", 1)[0] + b"\nexports(" + ",".join(exports).encode() + b")\n"
        raw += b"".join(headers) + b"".join(local.values())
        builder.parse_source(raw, unit=True)
        generated[entry["path"]] = raw
        entry["sha256"] = sha(raw)
        entry.pop("expected_object_sha256", None)

    output.mkdir(parents=True)
    basis = output / "basis"
    shutil.copytree(parent, basis)
    destination = basis / "tools/current_runtime/source"
    (destination / "runtime.hepta").write_bytes(runtime)
    for path, raw in generated.items():
        (destination / path).write_bytes(raw)
    (destination / "manifest.json").write_bytes(encode(new_manifest))
    _, _, summary = builder.check_sources(new_manifest, destination, builder.read_file)
    require(summary["functions"] == 3860 and len(new_manifest["units"]) == 31,
            "complete runtime composition differs")
    for path, raw in snapshots.items():
        require(path.read_bytes() == raw, "input changed: " + str(path))
    report = {
        "schema": "heptatorch.sgd-f64-scalar64-source.v1",
        "status": "PASS_SOURCE_COMPOSITION",
        "parent_source_sha256": PARENT_SOURCE,
        "source_sha256": sha(runtime),
        "manifest_sha256": sha(encode(new_manifest)),
        "replaced_functions": ["command"],
        "added_functions": list(ADDED),
        "preserved_parent_functions": len(preserved),
        "placements": placements,
        "changed_units": sorted(affected),
        "limits": builder.LIMITS,
        "summary": summary,
        "native_build_executed": False,
        "native_numerical_validation_executed": False,
        "default_runtime_changed": False,
        "full_pytorch_rewrite_complete": False,
    }
    (output / "source-report.json").write_bytes(encode(report))
    print(json.dumps({key: report[key] for key in ("status", "source_sha256", "changed_units")}, sort_keys=True))


if __name__ == "__main__":
    main()
