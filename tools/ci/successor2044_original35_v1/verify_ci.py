#!/usr/bin/env python3
"""Retain the complete source/cold/input boundaries of one original35 lifecycle CI run.

No producer is executed here. The after phase rereads original frames, Owner
snapshots, full cold artifacts and the unchanged original35 result predicates.
"""
import argparse
import ast
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import sys
import traceback

PACKAGE = "tests/successor2044_original35_v1"
WORKFLOW = ".github/workflows/successor2044-original35.yml"
SELF = "tools/ci/successor2044_original35_v1/verify_ci.py"
EXTRA = {
    "tools/strict_private_reference_v1/capture.py": {
        "bytes": 3894, "sha256": "86b2246d7bdd2c80252f7530268485bd8a13473ddb1e5c00f74fc48c16dbb914",
        "git_blob_sha1": "68798fe9373591b55b13ee77861098f5b32eb59f"},
    "tests/check_stage_capture.py": {
        "bytes": 4658, "sha256": "db7358f99bd0eeedbac530b1e905125be73e20bc3aae87614f119cd2a73ee265",
        "git_blob_sha1": "d21f8cf5eef1da266d739b890b47e9edc1b5a7da"},
    "tools/archive_evidence.py": {
        "bytes": 10190, "sha256": "5c2228a96c9e8fb57cd5b73d983ef0b5b1c36da26293d165deac0049b8e5b796",
        "git_blob_sha1": "4419019b27ec187040e0252e89b864539e2b5a37"},
}


def need(ok, rule):
    if not ok:
        raise AssertionError(rule)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest())


def signature(value):
    return (value.st_dev, value.st_ino, value.st_mode, value.st_size,
            value.st_mtime_ns, value.st_ctime_ns, value.st_nlink)


def read(path, expected=None, *, single_link=True):
    path = Path(path)
    before = path.lstat()
    need(path.resolve(strict=True) == path and not path.is_symlink()
         and stat.S_ISREG(before.st_mode) and (not single_link or before.st_nlink == 1),
         "canonical ordinary whole source or result with declared link policy: " + str(path))
    with path.open("rb") as stream:
        need(signature(os.fstat(stream.fileno())) == signature(before), "same source file descriptor")
        raw = stream.read()
        need(stream.read(1) == b"" and signature(os.fstat(stream.fileno())) == signature(before),
             "complete unchanged opened bytes")
    need(signature(path.lstat()) == signature(before) and len(raw) == before.st_size,
         "unchanged pathname after complete read")
    result = pin(raw)
    if expected is not None:
        need(all(result[key] == value for key, value in expected.items() if key in result),
             "exact independently frozen source: " + str(path))
    return raw, dict(**result, mode=stat.S_IMODE(before.st_mode), physical=list(signature(before)))


def save(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    with path.open("xb") as stream:
        os.fchmod(stream.fileno(), 0o600)
        stream.write(raw)
    reread, receipt = read(path)
    need(reread == raw, "complete exclusive result readback")
    return receipt


def source_inputs(repository, contract_sha256, own_sha256):
    table_raw, contract_record = read(repository / PACKAGE / "source-contract.json",
                                      {"sha256": contract_sha256})
    table = json.loads(table_raw)
    need(table["schema"] == "heptatorch.successor2044.inherited-original35-source.v1"
         and len(table["runtime_files"]) == 12 and len(table["repository_inputs"]) == 55,
         "fixed complete original35 lifecycle source contract")
    expected = dict(table["repository_inputs"])
    expected.update({PACKAGE + "/" + name: row for name, row in table["runtime_files"].items()})
    expected[PACKAGE + "/source-contract.json"] = pin(table_raw)
    need(not (set(expected) & set(EXTRA)), "independent utility source additions")
    expected.update(EXTRA)
    expected[SELF] = {"sha256": own_sha256}
    expected[WORKFLOW] = {}
    need(len(expected) == 73, "complete73 declared CI and original35 lifecycle inputs")
    records, Python_files = {}, []
    for relative, wanted in sorted(expected.items()):
        path = Path(relative)
        need(not path.is_absolute() and ".." not in path.parts and str(path) == relative,
             "normalized declared input")
        raw, records[relative] = read(repository / path, wanted)
        if path.suffix == ".py":
            ast.parse(raw, filename=str(repository / path))
            compile(raw, str(repository / path), "exec", dont_inherit=True, optimize=0)
            Python_files.append(relative)
    actual = set()
    for path in (repository / PACKAGE).iterdir():
        if path.suffix not in (".py", ".json"):
            continue
        value = path.lstat()
        need(stat.S_ISREG(value.st_mode) and not path.is_symlink() and value.st_nlink == 1,
             "no aliased or special file in the declared source package")
        actual.add(path.name)
    need(actual == set(table["runtime_files"]) | {"source-contract.json"},
         "exact complete local executable-source population")
    interpreter = Path(sys.executable).resolve(strict=True)
    _, interpreter_record = read(interpreter, single_link=False)
    return dict(schema="heptatorch.successor2044.original35-ci-source-inputs.v1",
                source_contract=contract_record, sources=records, source_count=len(records),
                Python_AST_and_compile_only=Python_files,
                interpreter=dict(path=str(interpreter), **interpreter_record),
                contract_sha256=contract_sha256, own_sha256=own_sha256)


def load(path, name):
    raw, _ = read(path)
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[name] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--expected-contract-sha256", required=True)
    parser.add_argument("--expected-self-sha256", required=True)
    parser.add_argument("--phase", choices=("before", "after"), required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and sys.version_info[:2] == (3, 12), "unchanged isolated CPython3.12 source/record reader")
    repository = args.repository.absolute()
    need(repository.resolve(strict=True) == repository, "canonical repository")
    output = args.root.absolute()
    need(output.parent.resolve(strict=True) == output.parent and not output.is_relative_to(repository),
         "independent canonical CI evidence parent")
    inputs = source_inputs(repository, args.expected_contract_sha256, args.expected_self_sha256)
    if args.phase == "before":
        need(not output.exists() and not output.is_symlink(), "fresh original35 evidence root")
        output.mkdir()
        save(output / "source-inputs-before.json", inputs)
        print(json.dumps(dict(status="PASS73_SOURCE_INPUTS_AND_PYTHON_PARSE_ONLY",
                              source_count=73, python_count=len(inputs["Python_AST_and_compile_only"]),
                              native_executed=False, Torch_executed=False), sort_keys=True))
        return 0
    before_raw, _ = read(output / "source-inputs-before.json")
    before = json.loads(before_raw)
    source_equal = inputs == before
    errors, result = [], dict(
        schema="heptatorch.successor2044.original35-ci-after.v1",
        status="RUNNING", source_inputs_unchanged=source_equal,
        source_count=73, native_groups=["current35"], all35_groups_qualified=False,
        separate_F64_view1124_qualified=False, default_runtime_changed=False,
        old_numeric_qualification_transferred=False,
        expected=dict(cases=35, frames=6344, compared_values=2590274, positive_controls=4,
                      negative_controls=18, preserved_state_version_differences=283,
                      oracle_provenance_checks=11))
    if not source_equal:
        errors.append(dict(stage="source-inputs", error="complete content, mode or physical identity changed"))
    sys.path.insert(0, str(repository / PACKAGE))
    try:
        gate = load(repository / PACKAGE / "qualify35.py", "original35_final_physical_reader")
        bound = gate.Inputs()
        directory = output / "cold/native"
        build_raw = bound.bind(directory / "build.json")
        build_sha = hashlib.sha256(build_raw).hexdigest()
        built, bodies = gate.bind_build(directory, build_sha, bound)
        need(len(bodies) == 2044 and built["functions"] == 2044 and built["units_planned"] == 37,
             "same complete actual37-object successor")
        result["cold"] = dict(source_sha256=built["source_sha256"], native_sha256=built["native_sha256"],
                              build_sha256=build_sha, objects=37, tool_processes=38, full_artifacts=117)
        qualifier_raw = bound.bind(output / "qualification/qualification.json")
        qualifier = json.loads(qualifier_raw)
        need(qualifier["status"] == "PASS_SUCCESSOR_ORIGINAL35_ONLY"
             and qualifier["admission_before"] == built and qualifier["groups"] == ["current35"]
             and qualifier["cases"] == 35 and qualifier["frames"] == 6344
             and qualifier["compared_values"] == 2590274
             and qualifier["positive_controls"] == 4 and qualifier["negative_controls"] == 18
             and qualifier["preserved_explicit_state_version_differences"] == 283
             and qualifier["oracle_provenance_checks"] == 11 and qualifier["changed_inputs"] == []
             and qualifier["error"] is None and qualifier["all_bound_inputs_unchanged"] is True
             and qualifier["all35_groups_qualified"] is False
             and qualifier["f64_view1124_qualified"] is False
             and qualifier["default_runtime_changed"] is False,
             "exact separately scoped35 actual result with every original condition")
        command = qualifier["command"]
        need(command == [sys.executable, "-I", "-S", "-B", str(repository / PACKAGE / "run.py"),
                         "--build-directory", str(directory), "--expected-build-sha256", build_sha,
                         "--torch-python", str(output / "oracle/bin/python3"),
                         "--output", str(output / "qualification/original35")],
             "actual original35 coordinator and explicitly selected private reference interpreter")
        gate.read_runner(output / "qualification/execution", qualifier["runner"], command, bound)
        result["complete_original_record_replay"] = gate.physical35.read_group(
            output / "qualification/original35", directory, built, bodies, build_sha, bound,
            output / "oracle/bin/python3", sys.executable, repository / PACKAGE)
        need(result["complete_original_record_replay"] == qualifier["physical_readback"],
             "independently repeated full6344 wire and all original35 Owner journals")
        _, _, relation = gate.source_bridge.source_domain(built, bodies, bound)
        need(relation == qualifier["source_domain_before"], "same exact current/ancestral source relation")
        need(bound.recheck() == [], "all post-execution cold/source/native/reference records unchanged")
        result["physical_inputs"] = bound.records
        result["qualification_sha256"] = hashlib.sha256(qualifier_raw).hexdigest()
    except BaseException as caught:
        traceback.print_exc(file=sys.stderr)
        errors.append(dict(stage="whole-current-cold-and-original35-replay",
                           type=type(caught).__name__, error=str(caught), traceback=traceback.format_exc()))
    final_inputs = source_inputs(repository, args.expected_contract_sha256, args.expected_self_sha256)
    if final_inputs != inputs:
        errors.append(dict(stage="final-source-inputs", error="input changed during complete physical replay"))
    result["errors"] = errors
    result["status"] = "PASS_ORIGINAL35_SAME_SUCCESSOR_ONLY" if not errors else "FAIL_ORIGINAL35_POSTCHECK"
    save(output / "postcheck.json", result)
    print(json.dumps({key: value for key, value in result.items()
                      if key not in ("physical_inputs", "complete_original_record_replay")},
                     sort_keys=True))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
