#!/usr/bin/env python3
"""Audit the unchanged deployment inputs required by the final3485 original35 chain.

This program reads fixed source contracts and fixture archives. It does not
execute a compiler, a native tensor program, or Torch, and grants no source-gate,
cold-pair, reference, or numerical qualification.
"""
import argparse
import ast
import base64
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import tarfile
import traceback
import types

HERE = Path(__file__).resolve().parent
INPUTS = "8d7b8267f0dae53011696a28586faf85695ad3147685d7146496dbb246912c7c"
SOURCE = "8c029f6c60b42868399a68e35f25742d3d593ad6635427e83d4c4cb6b65bb84f"
BASIS_COMMIT = "0eed51343a919fdf15775ef25a3b4135dfda0519"
VALIDATION_COMMIT = "a626a7d368b6ffc3440fbeb1bffc5db7ffc6df5a"
ADMISSION = "tools/current_runtime/successor_admission/"
GENERATOR_ROOTS = (
    "validation/current-generator-original26",
    "validation/current-generator-candidate",
    "validation/current-generator131-source",
)
REFERENCE_SOURCES = (
    "tests/pinned_reference_custody.py",
    "tests/pytorch_oracle.py",
    "compatibility/pytorch-oracle-lock.json",
    "compatibility/upstream-lock.json",
    "compatibility/pytorch-reference-requirements.txt",
    "compatibility/pytorch-official-wheel-members.json",
    "tests/current_runtime_process.py",
)
FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")


def need(value, message):
    if not value:
        raise ValueError("original35 deployment inventory: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def git_blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def relative(name):
    path = PurePosixPath(name)
    need(isinstance(name, str) and name and path.as_posix() == name
         and not path.is_absolute() and ".." not in path.parts and "\\" not in name,
         "canonical relative member")
    return name


class Inputs:
    def __init__(self):
        self.records = {}

    def bind(self, path, expected=None):
        path = Path(path).absolute()
        need(path.resolve(strict=True) == path, "physical canonical path: " + str(path))
        before = path.lstat()
        record = {key: getattr(before, key) for key in FIELDS}
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "one ordinary file")
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC)
        with os.fdopen(fd, "rb") as stream:
            need({k: getattr(os.fstat(stream.fileno()), k) for k in FIELDS} == record,
                 "same opened input entity")
            raw = stream.read()
            need({k: getattr(os.fstat(stream.fileno()), k) for k in FIELDS} == record,
                 "unchanged opened input")
        need({k: getattr(path.lstat(), k) for k in FIELDS} == record
             and len(raw) == before.st_size, "full stable input")
        digest = sha(raw)
        need(expected is None or digest == expected, "whole input SHA256: " + str(path))
        row = dict(bytes=len(raw), sha256=digest, physical=record)
        key = str(path)
        need(key not in self.records or self.records[key] == row, "unchanged bound input")
        self.records[key] = row
        return raw

    def recheck(self):
        for path, record in list(self.records.items()):
            self.bind(path, record["sha256"])


def source_paths():
    return [HERE / "deployment.py", HERE / "inputs.json",
            HERE / "basis.tar.xz.part-000.b64", HERE / "basis.tar.xz.part-001.b64"]


def read_basis(bind):
    lock_raw = bind(HERE / "inputs.json", INPUTS)
    lock = json.loads(lock_raw)
    need(lock["schema"] == "heptatorch.final3485.original35-deployment-basis.v1"
         and lock["repository"] == "TrillionniumFoundation/HeptaTorch"
         and lock["file_count"] == len(lock["files"]) == 40
         and lock["source_only"] is True
         and lock["native_execution_performed"] is False and lock["Torch_executed"] is False
         and lock["qualification_transferred"] is False, "complete fixed source-only basis")
    parts = lock["archive"]["parts"]
    need([row["path"] for row in parts] ==
         ["basis.tar.xz.part-000.b64", "basis.tar.xz.part-001.b64"], "every archive part in order")
    blocks = []
    for row in parts:
        raw = bind(HERE / row["path"], row["sha256"])
        need(len(raw) == row["bytes"], "whole encoded part")
        block = base64.b64decode(raw.strip(), validate=True)
        need(base64.b64encode(block) + b"\n" == raw
             and len(block) == row["decoded_bytes"] and sha(block) == row["decoded_sha256"],
             "canonical complete decoded part")
        blocks.append(block)
    packed = b"".join(blocks)
    need(len(packed) == lock["archive"]["bytes"]
         and sha(packed) == lock["archive"]["sha256"], "complete original archive")
    files = {}
    with tarfile.open(fileobj=io.BytesIO(packed), mode="r:xz") as archive:
        for member in archive:
            name = relative(member.name)
            need(member.isfile() and name not in files and name in lock["files"]
                 and member.mode == 0o644, "only complete declared basis files")
            raw = archive.extractfile(member).read()
            pin = lock["files"][name]
            need(len(raw) == member.size == pin["bytes"] and sha(raw) == pin["sha256"]
                 and git_blob(raw) == pin["git_blob_sha1"], "whole fixed Git input: " + name)
            need(pin["git_ref"] == (VALIDATION_COMMIT if name.startswith("validation/current-generator")
                                  else BASIS_COMMIT), "fixed original Git source")
            files[name] = raw
    need(set(files) == set(lock["files"]), "entire fixed basis census")
    return files, lock


def literal(raw, name):
    nodes = [n for n in ast.parse(raw).body if isinstance(n, ast.Assign)
             and any(isinstance(t, ast.Name) and t.id == name for t in n.targets)]
    need(len(nodes) == 1, "one complete original constant: " + name)
    return ast.literal_eval(nodes[0].value)


def original(files, name, tag):
    path = HERE / "virtual-originals" / name
    module = types.ModuleType(tag)
    module.__file__ = str(path)
    exec(compile(files[name], str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def fixed_bind(files):
    root = HERE / "virtual-originals"

    def bind(path, expected=None):
        name = Path(path).relative_to(root).as_posix()
        raw = files[name]
        need(expected is None or sha(raw) == expected, "whole original dependency: " + name)
        return raw
    return bind


def stage_inventory(raw):
    tree = ast.parse(raw)
    mains = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "main"]
    need(len(mains) == 1, "one full original source-gate coordinator")
    rows = []

    def value(node, names):
        if isinstance(node, ast.Constant):
            return node.value
        if isinstance(node, (ast.Tuple, ast.List)):
            return [value(n, names) for n in node.elts]
        if isinstance(node, ast.Name) and node.id in names:
            return names[node.id]
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
            return value(node.left, names) + value(node.right, names)
        raise ValueError("nonliteral original stage selector: " + ast.dump(node))

    def body(nodes, names):
        for node in nodes:
            if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call):
                call = node.value
                if isinstance(call.func, ast.Name) and call.func.id == "stage":
                    rows.append(dict(name=value(call.args[0], names), line=node.lineno,
                                     original_action=ast.unparse(call.args[1])))
            elif isinstance(node, ast.For):
                need(isinstance(node.target, ast.Name) and not node.orelse, "literal original stage loop")
                for selected in value(node.iter, names):
                    body(node.body, dict(names, **{node.target.id: selected}))
    body(mains[0].body, {})
    need(len(rows) == len({r["name"] for r in rows}) == 33, "all original 33 distinct source stages")
    return rows


def inspect_generator_archive(files, root):
    manifest_raw = files[root + "/manifest.json"]
    manifest = json.loads(manifest_raw)
    raw = files[root + "/complete.tar.xz"]
    pins = dict(manifest["files"])
    count = manifest.get("file_count", manifest.get("files_count", manifest.get("payload_files")))
    need(count == len(pins) and sum(r["bytes"] for r in pins.values()) == manifest["payload_bytes"],
         "full original Generator archive denominator")
    if "archive" in manifest:
        need(manifest["archive"] == dict(path="complete.tar.xz", bytes=len(raw), sha256=sha(raw)),
             "entire declared Generator archive")
    if root.endswith("current-generator131-source"):
        pins["package-manifest.json"] = dict(bytes=len(manifest_raw), sha256=sha(manifest_raw), mode=0o644)
    seen = {}
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:xz") as archive:
        for member in archive:
            name = relative(member.name)
            need(member.isfile() and name not in seen and name in pins, "whole Generator member census")
            payload = archive.extractfile(member).read()
            pin = pins[name]
            need(len(payload) == member.size == pin["bytes"] and sha(payload) == pin["sha256"]
                 and member.mode == pin["mode"], "complete Generator member bytes and mode")
            seen[name] = pin
    need(set(seen) == set(pins), "no Generator member omitted")
    return dict(archive_bytes=len(raw), archive_sha256=sha(raw),
                manifest_sha256=sha(manifest_raw), schema=manifest["schema"],
                archive_members=len(seen), archive_payload_bytes=sum(p["bytes"] for p in seen.values()),
                files=seen, source_archive_only=True, native_or_reference_result_transferred=False)


def execution_stages(raw):
    tree = ast.parse(raw)
    rows = []
    for node in ast.walk(tree):
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                and node.func.id == "stage"):
            need(len(node.args) == 3, "complete original execution stage arguments")
            name = ast.literal_eval(node.args[0])
            timeout = ast.literal_eval(node.args[2])
            need(type(name) is str and type(timeout) is int and timeout > 0,
                 "literal original execution stage and timeout")
            rows.append(dict(name=name, timeout_seconds=timeout, line=node.lineno,
                             original_argv_expression=ast.unparse(node.args[1])))
    rows.sort(key=lambda row: row["line"])
    need(len({row["name"] for row in rows}) == len(rows), "unique original execution stages")
    return rows


def reference_members(files):
    custody = original(files, "tests/pinned_reference_custody.py", "deployment_original_reference_custody")
    raw = files["compatibility/pytorch-official-wheel-members.json"]
    need(sha(raw) == custody.WHEEL_MEMBERS, "whole original independent wheel anchor")
    anchor = json.loads(raw)
    need(anchor["schema"] == "heptatorch.pinned-pytorch-wheel-members.v1"
         and anchor["member_count"] == len(anchor["members"]) == 13337
         and anchor["file_count"] == 12568 and anchor["directory_count"] == 769
         and anchor["wheel"]["sha256"] == custody.WHEEL_SHA256
         and anchor["wheel"]["bytes"] == custody.WHEEL_BYTES == 209530490
         and len(anchor["shared_libraries"]) == 12, "complete original official wheel census")
    need(sum(row["kind"] == "file" for row in anchor["members"].values()) == 12568
         and sum(row["kind"] == "directory" for row in anchor["members"].values()) == 769,
         "independently recount every official member kind")
    for name, row in anchor["members"].items():
        if row["kind"] == "directory":
            need(name.endswith("/"), "original ZIP directory spelling")
            relative(name[:-1])
        else:
            relative(name)
    members = custody.immutable_members(anchor)
    need(len(members) == 12567 and sum(row["bytes"] for row in members.values()) == 751277549,
         "all immutable installed bytes except the original wheel RECORD")
    need(literal(files[ADMISSION + "prepare_reference.py"], "CUSTODY") ==
         literal(files[ADMISSION + "prepare_reference_independent.py"], "CUSTODY") ==
         sha(files["tests/pinned_reference_custody.py"]), "unchanged reference custodian")
    return anchor, members, custody


def contracts(files, lock):
    validation = original(files, ADMISSION + "validation_inputs.py", "deployment_original_validation")
    tree = json.loads(files[ADMISSION + "frozen-validation-tree.json"])
    validation_files = validation.verify_manifest(tree)
    execution = original(files, ADMISSION + "execution_inputs.py", "deployment_original_execution_inputs")
    execution_files = execution.collect(HERE / "virtual-originals", fixed_bind(files))
    need(len(execution_files) == 221, "all original 221 fixed execution contracts")
    inventory = json.loads(files["tools/current_runtime/canonical972_admission/metadata/original-inputs.json"])
    need(inventory["original_group_count"] == 35 and inventory["original_case_count"] == 16365
         and inventory["additional_f64_view_cases"] == 1124 and inventory["additional_f64_view_sessions"] == 1175
         and len(inventory["original_files"]) == 205, "all original observer and F64 denominators")
    observers = dict(inventory["original_files"])
    prepare = files[ADMISSION + "prepare_execution.py"]
    constructor_path = literal(prepare, "CONSTRUCTOR_OBSERVER")
    need(constructor_path not in observers, "separate original constructor observer")
    observers[constructor_path] = literal(prepare, "CONSTRUCTOR_SHA")
    groups = literal(files[ADMISSION + "run_original35_python312.py"], "GROUPS")
    need(len(groups) == 35 and sum(n for _, n in groups) == 16365, "complete actual original35 controller census")
    qualifier = files["tests/qualify_current_runtime.py"]
    need(tuple(n for n, _ in groups) == literal(qualifier, "GROUPS"), "same ordered original coordinator groups")
    timeouts = literal(qualifier, "SUITE_TIMEOUT_SECONDS")
    need(set(timeouts) == {n for n, _ in groups}, "every unchanged original suite deadline")
    original35_stages = execution_stages(files[ADMISSION + "run_original35_python312.py"])
    need([(r["name"], r["timeout_seconds"]) for r in original35_stages] == [
        ("strict-two-sqrt-control-reference", 600), ("strict-sixteen-semantic-reference", 600),
        ("strict-ten-typed-control-reference", 600), ("complete-original35", 43200)],
        "all original controller stages and budgets")
    f64_stages = execution_stages(files[ADMISSION + "run_f64.py"])
    need([(r["name"], r["timeout_seconds"]) for r in f64_stages] == [
        ("strict-two-control-reference", 600), ("native-process", 3600), ("physical-readback", 3600)],
        "all original F64 stages and budgets")
    stages = stage_inventory(files["tools/current_runtime/canonical972_admission/preflight972.py"])
    anchor, members, custody = reference_members(files)
    need(len(REFERENCE_SOURCES) == 7, "all seven source roles for strict reference custody")
    reference_sources = {name: lock["files"][name] for name in REFERENCE_SOURCES}
    for name, pin in (
        ("tests/pytorch_oracle.py", custody.SUPPORT),
        ("compatibility/pytorch-oracle-lock.json", custody.LOCK),
        ("compatibility/upstream-lock.json", custody.INVENTORY),
        ("compatibility/pytorch-reference-requirements.txt", custody.REQUIREMENTS),
        ("tests/current_runtime_process.py", custody.SUPERVISOR),
    ):
        need(sha(files[name]) == pin, "original strict reference dependency")
    generators = {root: inspect_generator_archive(files, root) for root in GENERATOR_ROOTS}
    for root in GENERATOR_ROOTS:
        for leaf in ("complete.tar.xz", "manifest.json"):
            name = root + "/" + leaf
            pin = validation_files[name.removeprefix("validation/")]
            need(len(files[name]) == pin["size"] and git_blob(files[name]) == pin["sha"],
                 "all six Generator input files remain within the full validation tree")
    return dict(
        schema="heptatorch.final3485.original35-deployment-contract.v1",
        status="PASS_FIXED_DEPLOYMENT_CONTRACT_ONLY",
        target_source_sha256=SOURCE, target_functions=3485, target_units=30,
        fixed_basis=lock,
        validation=dict(commit=validation.COMMIT, tree_sha1=validation.TREE, entries=len(tree["entries"]),
                        directories=603, files=len(validation_files),
                        bytes=sum(p["size"] for p in validation_files.values()),
                        all_original_Git_tree_objects_recomputed=True,
                        complete_payload_available=False),
        original_observers=dict(files=observers, count=206,
            prepared_observer_inverse_required=True, payload_availability_not_inferred_from_manifest=True),
        execution_inputs=dict(files=execution_files, count=221,
            complete_payload_available=False, original_reader_executed=True),
        source_gates=dict(count=33, original_stages=stages, actual_stages_executed=0,
                          actual_final_source_gate_pass=False),
        original35=dict(groups=dict(groups), group_order=[n for n, _ in groups], cases=16365,
                        per_group_timeout_seconds=timeouts, outer_timeout_seconds=43200,
                        strict_companion_timeout_seconds=600, mandatory_F64_cases=1124,
                        mandatory_F64_sessions=1175, actual_groups_executed=0,
                        complete_controller_stages=original35_stages, mandatory_F64_stages=f64_stages),
        reference=dict(source_inputs=reference_sources, source_input_count=7,
            wheel_bytes=209530490, wheel_sha256=custody.WHEEL_SHA256,
            official_members=13337, official_files=12568, official_directories=769,
            excluded_original_RECORD=anchor["captured_core_members"]["original-wheel-RECORD"],
            installed_files_per_copy=len(members), installed_bytes_per_copy=751277549,
            independent_source_and_candidate_copies_required=True,
            all_snapshot_files_single_link_required=True, all_corresponding_inodes_distinct_required=True,
            actual_installed_and_mapped_code_live_custody_still_required=True,
            reference_preparation_timeout_seconds=900, full_installed_snapshots_available=False,
            Torch_imported=False, strict_reference_qualified=False),
        generator_archives=dict(input_files=6, packages=generators,
            complete_original_candidate31_reconstruction_still_required=True,
            canonical22_source_mapping_still_required=True,
            actual_tool_build_and_all_original131_sessions_still_required=True),
        native_execution_performed=False, compiler_executed=False, Torch_executed=False,
        numerical_qualification_transferred=False, original35_qualified=False,
        full_pytorch_rewrite_complete=False)


def original_fixture_replay(files, output, inputs):
    root = output / "fixture-inputs"
    for name in sorted(files):
        if not any(name == prefix + "/" + leaf for prefix in GENERATOR_ROOTS
                   for leaf in ("complete.tar.xz", "manifest.json")):
            continue
        target = root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as stream:
            stream.write(files[name])
        target.chmod(0o644)
    previous = sys.modules.get("current_runtime_fixtures")
    fixture = original(files, "tests/current_runtime_fixtures.py", "current_runtime_fixtures")
    sys.modules["current_runtime_fixtures"] = fixture
    try:
        generator = original(files, "tests/current_runtime_generator_fixtures.py", "deployment_original_generator")
        original26 = generator.restore_original26(root, output / "original26", inputs)
        candidate = fixture.restore(root, output / "candidate31-metadata",
            "validation/current-generator-candidate", generator.CANDIDATE_ARCHIVE,
            generator.CANDIDATE_MANIFEST,
            "heptatorch.current-runtime.generator712-candidate-metadata.v1", inputs)
        qualifier = generator.restore_qualifier740(root, output / "qualifier740", inputs)
        proof = generator.verify_qualifier740(qualifier, inputs)
        return dict(status="PASS_ORIGINAL_GENERATOR_ARCHIVE_READERS_ONLY",
            original26=str(original26), candidate_metadata=str(candidate), qualifier740=str(qualifier),
            qualifier_inverse=proof, original_source_implementations_unchanged=True,
            complete_candidate31_reconstructed=False, compiler_executed=False,
            native_execution_performed=False, Torch_executed=False,
            numerical_qualification_transferred=False)
    finally:
        if previous is None:
            sys.modules.pop("current_runtime_fixtures", None)
        else:
            sys.modules["current_runtime_fixtures"] = previous


def main():
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "CPython3.12 -I -S -B with all original assertions active")
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--validation-source", type=Path)
    args = parser.parse_args()
    output = args.output.absolute()
    need(output.resolve() == output and not output.exists(), "fresh explicit evidence directory")
    output.mkdir(parents=True)
    inputs = Inputs()
    report = dict(status="RUNNING", native_execution_performed=False, Torch_executed=False,
                  compiler_executed=False, numerical_qualification_transferred=False)
    failed = False
    try:
        inputs.bind(Path(__file__).resolve())
        files, lock = read_basis(inputs.bind)
        report = contracts(files, lock)
        report["original_fixture_replay"] = original_fixture_replay(files, output, inputs)
        if args.validation_source is not None:
            validation = original(files, ADMISSION + "validation_inputs.py", "deployment_full_validation")
            pins, matched, observed = validation.inventory(args.validation_source, fixed_bind(files))
            report["actual_validation_inventory"] = observed
            need(observed["missing"] == [] and observed["mismatched"] == []
                 and len(pins) == len(matched) == 2829,
                 "every original validation payload is present")
            root = args.validation_source.resolve(strict=True)
            for name, row in matched.items():
                path = root / name
                raw = inputs.bind(path, row["sha256"])
                record = inputs.records[str(path)]
                need(len(raw) == row["bytes"]
                     and tuple(record["physical"][k] for k in FIELDS) == tuple(row["source_identity"]),
                     "all original validation entities survive complete collection")
            inputs.recheck()
            report["actual_validation_inventory"]["complete_original_files"] = matched
            report["actual_validation_inventory"]["all_payloads_rebound_and_rechecked"] = True
            report["validation"]["complete_payload_available"] = True
        inputs.recheck()
        need(not any(n == "torch" or n.startswith("torch.") for n in sys.modules), "no Torch imported")
        report["all_bound_inputs_unchanged"] = True
        report["python_runtime"] = dict(executable=sys.executable, full_version=sys.version)
    except BaseException:
        failed = True
        report.update(status="FAIL_DEPLOYMENT_CONTRACT", error=traceback.format_exc())
    finally:
        report["inputs"] = inputs.records
        with (output / "report.json").open("xb") as stream:
            stream.write(encoded(report))
        print(json.dumps(dict(status=report["status"], original35_qualified=False,
                              native_execution_performed=False, Torch_executed=False)), flush=True)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())

