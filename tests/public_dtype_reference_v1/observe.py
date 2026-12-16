#!/usr/bin/env python3
"""Fresh actual Torch observation of the complete public dtype call domain; no native execution."""
import argparse
import fcntl
import hashlib
import importlib.util
import itertools
import json
import os
from pathlib import Path
import platform
import stat
import struct
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SELF = Path(__file__).resolve()
HELPER = ROOT / "tests/rankn_expand_v1/reference.py"
HELPER_SHA = "37946d1ecd281a439c4e7cba8a5ad14beb0af687fb708b9416851ca28417dccd"
PROCESS = ROOT / "tests/current_runtime_process.py"
PROCESS_SHA = "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
WHEEL = dict(bytes=209530490, sha256="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3")
ANCHOR = "0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0"
VERSION = "2.15.0+cpu"
GIT = "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
SUCCESS = "PASS_ACTUAL_TORCH_PUBLIC_DTYPE_OBSERVATION30186"
PATHS = ("tests/rankn_expand_v1/reference.py", "tests/current_runtime_process.py",
         "tests/pinned_reference_custody.py", "tests/rankn_triangle_autograd_v1/reference_rows.py",
         "compatibility/pytorch-oracle-lock.json",
         "compatibility/pytorch-official-wheel-members.json",
         "tools/strict_private_reference_v1/prepare.py", "tools/strict_private_reference_v1/dependencies.py",
         "tests/rankn_float_copysign_v1/reference_environment.py",
         "tests/public_dtype_reference_v1/observe.py", "tests/public_dtype_reference_v1/cases.py",
         "tools/current_runtime/public_dtype_rules_v1/domain.json",
         "tests/public_dtype_reference_v1/upstream.py",
         "tests/public_dtype_reference_v1/upstream-source-agreement.json")


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "complete ordinary non-symlink input")
    size, state = 0, hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            size += len(block)
            state.update(block)
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    need(size == before.st_size and all(getattr(before, key) == getattr(after, key) for key in fields),
         "entire file identity stable through read")
    return dict(bytes=size, sha256=state.hexdigest())


def dump(path, value):
    with Path(path).open("x") as stream:
        stream.write(canonical(value) + "\n")


def load(path, name, expected):
    raw = Path(path).read_bytes()
    need(sha(raw) == expected, "complete pinned source: " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    need(Path(path).read_bytes() == raw, "complete source unchanged during import")
    return value


class Inputs:
    def __init__(self):
        self.rows = {}

    def read(self, path, expected=None):
        path = Path(path).resolve(strict=True)
        fact = identity(path)
        need(expected is None or all(fact[key] == value for key, value in expected.items()),
             "complete required identity: " + str(path))
        need(str(path) not in self.rows or self.rows[str(path)] == fact, "repeated input unchanged")
        raw = path.read_bytes()
        need(len(raw) == fact["bytes"] and sha(raw) == fact["sha256"] and identity(path) == fact,
             "full returned bytes match complete identity")
        self.rows[str(path)] = fact
        return raw

    def json(self, path):
        return json.loads(self.read(path))

    def recheck(self):
        need(all(identity(path) == fact for path, fact in self.rows.items()), "all complete inputs unchanged")
        return dict(self.rows)


def completed(receipt, directory, inputs):
    directory = Path(directory).resolve(strict=True)
    need(receipt["started"] is True and receipt["exit_code"] == 0
         and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
         and receipt["forced_cleanup"] is False and not receipt.get("timed_out")
         and not receipt.get("execution_error")
         and not receipt["cleanup_errors"] and not receipt["running_descendants_after_cleanup"]
         and not receipt["terminated_process_groups"],
         "actual supervised process completed with both EOFs and no cleanup")
    for channel in ("stdout", "stderr"):
        inputs.read(directory / ("runner." + channel),
                    dict(bytes=receipt[channel + "_bytes"], sha256=receipt[channel + "_sha256"]))
    need(inputs.read(directory / "runner.stderr") == b"", "empty successful process stderr")
    need(inputs.json(directory / "runner.json") == receipt, "entire actual supervisor receipt")
    return dict(bytes=len(inputs.read(directory / "runner.json")), sha256=sha(inputs.read(directory / "runner.json")))


def case_module():
    return load(HERE / "cases.py", "public_dtype_observation_cases", "b0ef84cc68f1a32cdf3cdb70f81759591d931d8d6195718f22aa3c70dc83bf40")


def recipes():
    return case_module().recipes()


def source_module():
    return load(HERE / "upstream.py", "public_dtype_source_custody", "1dcb136071d274b961c6cde66707fbd9fea72e40b1c65d425749dd1deba65ece")


def observe(args):
    need(__debug__ and sys.flags.isolated and sys.dont_write_bytecode and not sys.flags.no_site,
         "actual private Python -I -B without optimization")
    need(sys.version_info[:2] == (3, 12) and platform.python_implementation() == "CPython"
         and sys.platform == "linux" and platform.machine() == "x86_64", "fixed actual CPython profile")
    output = args.output.absolute()
    need(output == output.resolve(), "canonical new actual output")
    output.mkdir(parents=True, exist_ok=False)
    result = dict(schema="heptatorch.public-dtype.observation.v1", status="RUNNING",
                  native_executed=False, actual_torch_executed=False, planned_cases=len(recipes()))
    lock = None
    try:
        helper = load(HELPER, "typed_triangle_actual_storage_helper", HELPER_SHA)
        cases = case_module()
        source_reader = source_module()
        source_directory = args.source_evidence.resolve(strict=True)
        source_versions = source_reader.verify(source_directory)
        need(source_versions["wheel_git_commit"] == GIT, "actual wheel Git matches separately captured source version")
        result["source_evidence_directory"] = str(source_directory)
        result["source_versions_before"] = source_versions
        selected = args.lock.resolve(strict=True)
        lock = selected.open("rb")
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        info = os.fstat(lock.fileno())
        result["lock"] = dict(path=str(selected), device=info.st_dev, inode=info.st_ino,
                            operation="LOCK_EX|LOCK_NB", held_before_torch_import=True)
        result["sources_before"] = {path: identity(ROOT / path) for path in PATHS}
        result["wheel_before"] = identity(args.wheel)
        need(result["wheel_before"] == WHEEL, "entire fixed official wheel")
        anchor_path = ROOT / "compatibility/pytorch-official-wheel-members.json"
        need(identity(anchor_path)["sha256"] == ANCHOR, "complete independent official wheel anchor")
        anchor = json.loads(anchor_path.read_bytes())
        need(len(anchor["members"]) == 13337 and anchor["wheel"]["sha256"] == WHEEL["sha256"],
             "all original official wheel members")
        for name in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
            os.environ[name] = "1"
        os.environ["ATEN_CPU_CAPABILITY"] = "avx2"
        need("torch" not in sys.modules, "actual import follows input admission and private lock")
        import torch
        need(str(torch.__version__) == VERSION and torch.version.git_version == GIT
             and all(getattr(torch.version, name, None) is None for name in ("cuda", "hip", "xpu")),
             "exact original CPU reference build")
        torch.set_num_threads(1)
        torch.set_num_interop_threads(1)
        need(torch.backends.cpu.get_cpu_capability() == "AVX2", "actual fixed AVX2 dispatch")
        before = helper.installed_members(torch, anchor)
        dump(output / "installed-before.json", before)
        library = str(Path(before["root"]) / "torch/lib/libtorch_cpu.so")
        maps = Path("/proc/self/maps").read_text()
        need(library in maps, "verified original libtorch_cpu actually mapped")
        (output / "maps-before.txt").write_text(maps)
        result["process"] = dict(pid=os.getpid(), executable=str(Path(sys.executable).resolve()),
            python=identity(sys.executable), python_version=sys.version, argv=sys.orig_argv,
            prefix=sys.prefix, base_prefix=sys.base_prefix, sys_path=list(sys.path),
            torch_version=str(torch.__version__), torch_git=torch.version.git_version,
            cpu_capability=torch.backends.cpu.get_cpu_capability(),
            threads=torch.get_num_threads(), interop_threads=torch.get_num_interop_threads(),
            flags={name: getattr(sys.flags, name) for name in
                   ("isolated", "ignore_environment", "no_user_site", "dont_write_bytecode", "optimize")})
        result["actual_torch_executed"] = True
        census = cases.dtype_census(torch)
        dump(output / "dtype-census-before.json", census)
        rows = []
        planned = cases.recipes()
        with (output / "observations.jsonl").open("x") as durable:
            for recipe in planned:
                result["current_case"] = recipe
                row = cases.actual(torch, recipe)
                rows.append(row)
                durable.write(canonical(row) + "\n")
                durable.flush()
                if len(rows) % 256 == 0 or len(rows) == len(planned):
                    print(canonical(dict(observed_cases=len(rows), last_recipe=recipe)), flush=True)
        dump(output / "observations.json", rows)
        census_after = cases.dtype_census(torch)
        need(census == census_after, "all actual dtype objects/properties/methods unchanged")
        dump(output / "dtype-census-after.json", census_after)
        summary = cases.validate_rows(rows, census)
        after = helper.installed_members(torch, anchor)
        need(before == after, "all immutable installed members unchanged")
        dump(output / "installed-after.json", after)
        maps = Path("/proc/self/maps").read_text()
        need(library in maps, "same actual libtorch_cpu remains mapped")
        (output / "maps-after.txt").write_text(maps)
        result["sources_after"] = {path: identity(ROOT / path) for path in PATHS}
        result["wheel_after"] = identity(args.wheel)
        result["source_versions_after"] = source_reader.verify(source_directory)
        need(result["source_versions_before"] == result["source_versions_after"],
             "both complete upstream versions remain unchanged through actual calls")
        need(result["sources_before"] == result["sources_after"]
             and result["wheel_before"] == result["wheel_after"], "all complete sources and wheel unchanged")
        need(len(rows) == 30186 and summary["complete_pair_calls"] == 29768,
             "every complete public dtype pair/form and parser/override/mode case")
        result.update(status=SUCCESS, cases=len(rows), plain_mode_restoration_calls=2 * len(rows),
            immutable_installed_members=12567, population=summary,
            observations=identity(output / "observations.json"),
            artifacts={name: identity(output / name) for name in
                       ("installed-before.json", "installed-after.json", "maps-before.txt", "maps-after.txt",
                        "dtype-census-before.json", "dtype-census-after.json", "observations.jsonl")},
            no_expected_numeric_or_error_values_assumed=True, native_qualified=False,
            public_frontend_qualified=False, complete_dtype_Tensor_arithmetic_qualified=False)
        result.pop("current_case", None)
    except BaseException:
        result.update(status="FAIL_ACTUAL_TORCH_PUBLIC_DTYPE_OBSERVATION",
                      traceback=traceback.format_exc())
        raise
    finally:
        dump(output / "report.json", result)
        if lock is not None:
            lock.close()
    print(canonical({key: result[key] for key in ("status", "cases", "population", "plain_mode_restoration_calls")}), flush=True)


def collect(args):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "unoptimized host Python -I -S -B")
    output = args.output.absolute()
    need(output == output.resolve(), "canonical new collection output")
    output.mkdir(parents=True, exist_ok=False)
    execution = output / "execution"
    execution.mkdir()
    python, wheel = args.python.resolve(strict=True), args.wheel.resolve(strict=True)
    prefix = python.parent.parent
    need(python == prefix / "bin/python3.12" and wheel == prefix / "pytorch-reference-wheel.whl",
         "actual copied private interpreter and original wheel")
    lock = prefix / "strict-oracle.lock"
    inputs = Inputs()
    for path in PATHS:
        inputs.read(ROOT / path)
    python_identity = dict(bytes=len(inputs.read(python)), sha256=sha(inputs.read(python)))
    inputs.read(wheel, WHEEL)
    inputs.read(lock)
    supervisor = load(PROCESS, "typed_triangle_version_supervisor", PROCESS_SHA)
    source_directory = (output.parent / "upstream-source").resolve(strict=True)
    source_proof = source_module().verify(source_directory, inputs)
    argv = [str(python), "-I", "-B", str(SELF), "observe", "--wheel", str(wheel),
            "--lock", str(lock), "--source-evidence", str(source_directory),
            "--output", str(output / "observed")]
    receipt = supervisor.execute(argv, execution, 900, cwd=ROOT)
    process_identity = completed(receipt, execution, inputs)
    report = inputs.json(output / "observed/report.json")
    need(report["status"] == SUCCESS and report["cases"] == 30186
         and report["plain_mode_restoration_calls"] == 60372
         and report["process"]["pid"] == receipt["pid"]
         and report["process"]["argv"] == receipt["argv"] == argv
         and report["process"]["executable"] == str(python)
         and report["process"]["prefix"] == str(prefix)
         and report["process"]["python"] == python_identity, "complete actual observation belongs to fresh supervised process")
    info = lock.stat()
    need(report["lock"] == dict(path=str(lock), device=info.st_dev, inode=info.st_ino,
        operation="LOCK_EX|LOCK_NB", held_before_torch_import=True), "actual producer held private lock before Torch import")
    need(report["source_versions_before"] == report["source_versions_after"] == source_proof
         and report["source_evidence_directory"] == str(source_directory),
         "actual private observer used the same complete dual-source evidence")
    rows = inputs.json(output / "observed/observations.json")
    need([row["recipe"] for row in rows] == recipes(), "all actual fixed recipes in exact order")
    result = dict(status="PASS_FRESH_SUPERVISED_PUBLIC_DTYPE_OBSERVATION30186",
        process=process_identity, report=identity(output / "observed/report.json"),
        observations=identity(output / "observed/observations.json"), pid=receipt["pid"], argv=argv,
        complete_inputs=inputs.recheck(), actual_torch_executed_by_child=True,
        actual_torch_executed_by_collector=False, native_executed=False, native_qualified=False)
    dump(output / "report.json", result)
    print(canonical(dict(status=result["status"], cases=30186,
                         population=report["population"])), flush=True)


def qualify(args):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "unoptimized host Python -I -S -B")
    evidence = args.evidence.resolve(strict=True)
    collection_dir = evidence / "dtype-observation"
    observed = collection_dir / "observed"
    inputs = Inputs()
    report = inputs.json(observed / "report.json")
    collection = inputs.json(collection_dir / "report.json")
    receipt = inputs.json(collection_dir / "execution/runner.json")
    process_identity = completed(receipt, collection_dir / "execution", inputs)
    need(collection["status"] == "PASS_FRESH_SUPERVISED_PUBLIC_DTYPE_OBSERVATION30186"
         and collection["process"] == process_identity
         and collection["report"] == identity(observed / "report.json")
         and collection["observations"] == report["observations"] == identity(observed / "observations.json")
         and collection["pid"] == report["process"]["pid"] == receipt["pid"]
         and collection["argv"] == report["process"]["argv"] == receipt["argv"],
         "entire actual producer and complete process receipt agree")
    for path, expected in collection["complete_inputs"].items():
        inputs.read(path, expected)
    need(report["status"] == SUCCESS and report["cases"] == report["planned_cases"] == 30186
         and report["plain_mode_restoration_calls"] == 60372
         and report["actual_torch_executed"] is True
         and report["native_executed"] is False and report["native_qualified"] is False
         and report["no_expected_numeric_or_error_values_assumed"] is True
         and report["public_frontend_qualified"] is False
         and report["complete_dtype_Tensor_arithmetic_qualified"] is False,
         "actual public dtype observation without invented native/frontend qualification")
    need(set(report["sources_before"]) == set(PATHS)
         and report["sources_before"] == report["sources_after"]
         and report["wheel_before"] == report["wheel_after"] == WHEEL,
         "whole original source and wheel identities unchanged")
    for path, expected in report["sources_before"].items():
        inputs.read(ROOT / path, expected)
    need(set(report["artifacts"]) == {"installed-before.json", "installed-after.json", "maps-before.txt", "maps-after.txt",
                                      "dtype-census-before.json", "dtype-census-after.json", "observations.jsonl"},
         "complete retained original installation and actual map observations")
    for name, expected in report["artifacts"].items():
        inputs.read(observed / name, expected)
    installed = inputs.json(observed / "installed-before.json")
    need(installed == inputs.json(observed / "installed-after.json")
         and installed["count"] == report["immutable_installed_members"] == 12567,
         "all actual immutable installed members unchanged")
    anchor_path = ROOT / "compatibility/pytorch-official-wheel-members.json"
    inputs.read(anchor_path, dict(sha256=ANCHOR))
    anchor = inputs.json(anchor_path)
    rewritten = anchor["captured_core_members"]["original-wheel-RECORD"]
    expected = {name: {key: value[key] for key in ("bytes", "sha256")}
                for name, value in anchor["members"].items() if value["kind"] == "file" and name != rewritten}
    need(len(anchor["members"]) == 13337 and len(expected) == 12567
         and installed["members"] == expected and anchor["wheel"]["sha256"] == WHEEL["sha256"],
         "every original immutable member independently equals the official anchor")
    mapped = str(Path(installed["root"]) / "torch/lib/libtorch_cpu.so")
    need(all(mapped in inputs.read(observed / name).decode() for name in ("maps-before.txt", "maps-after.txt")),
         "same verified actual libtorch_cpu mapping before and after")
    source_directory = (evidence / "upstream-source").resolve(strict=True)
    source_proof = source_module().verify(source_directory, inputs)
    need(report["source_versions_before"] == report["source_versions_after"] == source_proof
         and report["source_evidence_directory"] == str(source_directory)
         and source_proof["wheel_git_commit"] == GIT,
         "all actual public results bind both complete source versions and exact wheel Git")
    process = report["process"]
    need(process["torch_version"] == VERSION and process["torch_git"] == GIT
         and process["cpu_capability"] == "AVX2" and process["threads"] == process["interop_threads"] == 1
         and all(process["flags"][name] == 1 for name in
                 ("isolated", "ignore_environment", "no_user_site", "dont_write_bytecode"))
         and process["flags"]["optimize"] == 0, "actual fixed isolated CPU dispatch profile")
    expected_argv = [process["executable"], "-I", "-B", str(SELF), "observe",
        "--wheel", str(Path(process["prefix"]) / "pytorch-reference-wheel.whl"),
        "--lock", str(Path(process["prefix"]) / "strict-oracle.lock"),
        "--source-evidence", str(source_directory), "--output", str(observed)]
    need(receipt["argv"] == process["argv"] == expected_argv,
         "exact actual private public-call entrypoint, source custody, lock and output argv")
    cases = case_module()
    rows = inputs.json(observed / "observations.json")
    census = inputs.json(observed / "dtype-census-before.json")
    need(census == inputs.json(observed / "dtype-census-after.json"),
         "all complete dtype objects/properties/methods unchanged")
    durable = inputs.read(observed / "observations.jsonl")
    need(durable.endswith(b"\n")
         and [json.loads(line) for line in durable.splitlines()] == rows,
         "every durable actual public-call row exactly equals the complete final population")
    summary = cases.validate_rows(rows, census)
    need(summary == report["population"], "complete actual public observation summary reproduced")

    before = inputs.json(evidence / "private-environment-before.json")
    after = inputs.json(evidence / "private-environment-after.json")
    need(before == after, "entire original private installation report unchanged")
    expected_private = dict(status="PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION",
        all_private_inodes_unique=True, all_regular_files=True, all_single_link=True,
        complete_wheel_member_bytes_and_modes_verified=True,
        original_immutable_member_and_installed_mode_predicates_used=True,
        public_installation_not_reused=True, wheel_members=12567,
        original_wheel_anchor_sha256=ANCHOR)
    need(all(after.get(key) == value for key, value in expected_private.items()),
         "complete private interpreter and original immutable wheel members")
    manifest_path = evidence / "private-copy-manifest.json"
    manifest = inputs.json(manifest_path)
    need(identity(manifest_path)["sha256"] == after["copied_manifest_sha256"], "complete copied installation manifest")
    dependencies_before = inputs.json(evidence / "private-dependencies-before.json")
    dependencies_after = inputs.json(evidence / "private-dependencies-after.json")
    need(dependencies_before == dependencies_after, "entire dependencies and actual import unchanged")
    expected_dependencies = dict(status="PASS_COMPLETE_REFERENCE_DEPENDENCIES_AND_ACTUAL_IMPORT",
        reference_import_executed=True, torch_git_commit=GIT, torch_version=VERSION,
        torch_numpy_interoperability=True, wheels=11)
    need(all(dependencies_after.get(key) == value for key, value in expected_dependencies.items()),
         "all original dependencies and actual private import")
    plan_path = evidence / "complete-reference-dependencies.json"
    inputs.read(plan_path, dict(sha256=dependencies_after["plan_sha256"]))
    need(process["executable"] == after["python"] == dependencies_after["python"]
         and process["prefix"] == after["prefix"] == dependencies_after["prefix"],
         "all actual observers and supervisors used the same full private interpreter")
    executable_relative = Path(process["executable"]).relative_to(process["prefix"]).as_posix()
    need(executable_relative == "bin/python3.12"
         and all(process["python"][key] == manifest[executable_relative][key] for key in ("bytes", "sha256")),
         "actual executable bytes equal the full private copy")
    need(all(after["wheel"][key] == report["wheel_before"][key] == report["wheel_after"][key]
             for key in ("bytes", "sha256")), "same complete original wheel")
    result = dict(status="PASS_COMPLETE_PRIVATE_ACTUAL_PUBLIC_DTYPE_OBSERVATION30186",
        cases=30186, plain_mode_restoration_calls=60372, population=summary,
        source_report=identity(observed / "report.json"), observations=identity(observed / "observations.json"),
        process_receipt=process_identity, actual_process=process,
        no_expected_numeric_or_error_values_assumed=True, actual_torch_executed_by_reader=False,
        public_frontend_qualified=False, complete_dtype_Tensor_arithmetic_qualified=False,
        native_executed=False, native_qualified=False, full_pytorch_rewrite_complete=False,
        all_complete_inputs_unchanged=True, inputs=inputs.recheck())
    dump(args.output, result)
    print(canonical({key: result[key] for key in ("status", "cases", "population")}), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("observe", "collect", "qualify"))
    for name in ("python", "wheel", "lock", "evidence", "source-evidence"):
        parser.add_argument("--" + name, type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    {"observe": observe, "collect": collect, "qualify": qualify}[args.mode](args)


if __name__ == "__main__":
    main()
