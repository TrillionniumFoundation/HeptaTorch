"""Execute F64 self-multiplication without recording an autograd graph."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import types


PARENT_RUNTIME = "fcd93544a9186171ec42c83cb4919a312ce4f5a0932980e1c33877b3805cdf26"
PARENT_MANIFEST = "3644d53d7c08a293875d6f85170aa0061ad5a84db4fb97b4197c90d2fb959daf"
PARENT_FUNCTION = "2984a71693122c5ff0cf1fba6f2ee74d42fe16bf4cc74c92da17d343d8f40b4d"
BUILDER = "7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"
INSPECTOR = "71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"
FUNCTION = "r41_selfmul_forward"
CALLEE = "getw"
SOURCE = Path("tools/current_runtime/source")
IDENTITY_FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid",
                   "st_gid", "st_size", "st_mtime_ns", "st_ctime_ns")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def identity(info):
    return {field: str(getattr(info, field)) for field in IDENTITY_FIELDS}


def read(path):
    require(path.is_absolute() and not any(part.is_symlink() for part in (path, *path.parents)),
            "absolute non-symlink input required: " + str(path))
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        require(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "single regular input")
        raw = stream.read()
        after = os.fstat(stream.fileno())
    require(identity(before) == identity(after) == identity(path.lstat())
            and len(raw) == after.st_size, "input changed during complete read")
    return raw, identity(after)


def write(path, raw):
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    require(not any(part.is_symlink() for part in (path, *path.parents)), "non-symlink output")
    with path.open("xb") as stream:
        require(stream.write(raw) == len(raw), "complete output write")
        stream.flush()
        os.fsync(stream.fileno())
    path.chmod(0o600)
    observed, physical = read(path)
    require(observed == raw, "complete output readback")
    return {**pin(raw), "physical": physical}


def apply(basis, output):
    require(basis.is_absolute() and output.is_absolute() and not output.exists(),
            "absolute basis and absent output required")
    require(basis != output and basis not in output.parents and output not in basis.parents,
            "disjoint input and output roots required")
    package = Path(__file__).absolute().parent
    inputs = {}

    def checked(path, expected=None):
        raw, physical = read(path)
        require(expected is None or pin(raw)["sha256"] == expected, "input pin: " + str(path))
        require(path not in inputs or inputs[path] == (raw, physical), "stable repeated input")
        inputs[path] = (raw, physical)
        return raw

    checked(Path(__file__).absolute())
    builder_path = basis / "tools/current_runtime/build.py"
    builder_raw = checked(builder_path, BUILDER)
    inspector = checked(basis / "tools/stack_budget/inspect_stack.py", INSPECTOR)
    builder = types.ModuleType("heptatorch_r42_unchanged_source_builder")
    builder.__file__ = str(builder_path)
    exec(compile(builder_raw, str(builder_path), "exec"), builder.__dict__)
    manifest_raw = checked(basis / SOURCE / "manifest.json", PARENT_MANIFEST)
    manifest = json.loads(manifest_raw)
    runtime, units, original_check = builder.check_sources(manifest, basis / SOURCE, checked)
    require(pin(runtime)["sha256"] == PARENT_RUNTIME, "complete R42 retained-query runtime required")
    parsed = builder.parse_source(runtime)
    before = checked(package / "r41_selfmul_forward.before.hepta", PARENT_FUNCTION)
    after = checked(package / "r41_selfmul_forward.after.hepta")
    require(parsed["definitions"][FUNCTION] == before and runtime.count(before) == 1,
            "exact complete original self-multiplication forward function")
    transformed = runtime.replace(before, after, 1)
    candidate = builder.parse_source(transformed)
    require(candidate["signatures"] == parsed["signatures"], "unchanged public signatures/effects")
    require(candidate["definitions"].keys() == parsed["definitions"].keys(), "unchanged function order")
    require({name for name, body in candidate["definitions"].items()
             if body != parsed["definitions"][name]} == {FUNCTION}, "one complete function changes")
    require(transformed.replace(after, before, 1) == runtime, "complete runtime byte inverse")
    declaration = parsed["definitions"][CALLEE].split(b" entry(", 1)[0] + b" external()\n"
    output_files = {"tools/current_runtime/build.py": builder_raw,
                    "tools/stack_budget/inspect_stack.py": inspector,
                    str(SOURCE / "runtime.hepta"): transformed}
    changed_units = []
    inverse_files = {"tools/current_runtime/build.py": builder_raw,
                     "tools/stack_budget/inspect_stack.py": inspector,
                     str(SOURCE / "runtime.hepta"): transformed.replace(after, before, 1),
                     str(SOURCE / "manifest.json"): manifest_raw}
    for entry, raw, unit in units:
        replacement = raw
        if FUNCTION in unit["definitions"]:
            require(raw.count(before) == 1, "single complete unit function")
            replacement = raw.replace(before, after, 1)
            imported = CALLEE not in unit["signatures"]
            if imported:
                position = replacement.index(b"\nfn ") + 1
                replacement = replacement[:position] + declaration + replacement[position:]
            reversed_unit = replacement.replace(after, before, 1)
            if imported:
                require(reversed_unit.count(declaration) == 1, "single added import")
                reversed_unit = reversed_unit.replace(declaration, b"", 1)
            require(reversed_unit == raw, "complete unit byte inverse")
            entry.pop("expected_object_sha256", None)
            changed_units.append(entry["name"])
        entry["sha256"] = pin(replacement)["sha256"]
        relative = str(SOURCE / entry["path"])
        output_files[relative] = replacement
        inverse_files[relative] = raw
    require(len(changed_units) == 1, "one owner unit changes without a function move")
    manifest["name"] = "rankn-selfmul-nograd-r42-v1"
    manifest.pop("expected_native_sha256", None)
    manifest["runtime"].update(sha256=pin(transformed)["sha256"],
                               instructions=candidate["instructions"], blocks=candidate["blocks"])
    output_files[str(SOURCE / "manifest.json")] = encoded(manifest)

    def candidate_read(path, expected):
        raw = output_files[str(path.relative_to(basis))]
        require(pin(raw)["sha256"] == expected, "complete candidate input pin")
        return raw

    _, candidate_units, source_check = builder.check_sources(manifest, basis / SOURCE, candidate_read)
    external_calls = sum(sum(target.decode() in unit["imports"] for target in builder.CALL.findall(raw))
                         for entry, raw, unit in candidate_units)
    require(external_calls <= 32768, "original linker external-call limit")
    require(source_check["module_dependencies"] == original_check["module_dependencies"],
            "unchanged module dependency graph")
    require(len(output_files) == len(inverse_files) == 46, "complete 46-file source/tool population")
    for relative, original in inverse_files.items():
        require(checked(basis / relative) == original, "complete source inverse: " + relative)
    for path, accepted in inputs.items():
        require(read(path) == accepted, "all accepted input bytes and physical identities unchanged")
    output.mkdir(mode=0o700, parents=True, exist_ok=False)
    outputs = {relative: write(output / relative, raw) for relative, raw in output_files.items()}
    write(output / "SOURCE_INPUTS.json", encoded({"schema": "heptatorch.rankn-selfmul-nograd.source.r42.v1",
          "files": {relative: pin(raw) for relative, raw in output_files.items()}}))
    report = {"schema": "heptatorch.rankn-selfmul-nograd.apply.r42.v1", "status": "PASS_SOURCE_ONLY",
              "changed_functions": [FUNCTION], "unchanged_functions": candidate["functions"] - 1,
              "added_functions": [], "changed_units": changed_units,
              "complete_source_inverse_files": len(inverse_files), "complete_runtime_inverse": True,
              "module_dependencies_unchanged": True, "instruction_delta": candidate["instructions"] - parsed["instructions"],
              "external_calls": external_calls, "remaining_external_calls": 32768 - external_calls,
              "limits": builder.LIMITS, "source_check": source_check,
              "inputs": {str(path): {**pin(raw), "physical": physical}
                         for path, (raw, physical) in inputs.items()}, "outputs": outputs,
              "native_executions": 0, "runtime_qualified": False, "full_pytorch_rewrite_complete": False}
    for path, accepted in inputs.items():
        require(read(path) == accepted, "source identities unchanged after output publication")
    write(output / "apply-report.json", encoded(report))
    return report


def main():
    require(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
            "run with unoptimized python3 -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--basis", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = apply(args.basis, args.output)
    print(json.dumps({key: report[key] for key in ("status", "changed_functions", "changed_units",
                     "instruction_delta", "external_calls", "remaining_external_calls")}, sort_keys=True))


if __name__ == "__main__":
    main()
