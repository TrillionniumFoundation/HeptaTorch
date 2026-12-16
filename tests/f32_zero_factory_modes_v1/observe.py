#!/usr/bin/env python3
"""Actual fixed F32 public graphs under four zero-factory modes, with complete private custody."""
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
SUCCESS = "PASS_ACTUAL_TORCH_F32_ZERO_FACTORY_MODE_OBSERVATION32"
PATHS = (
    "tests/rankn_expand_v1/reference.py",
    "tests/current_runtime_process.py",
    "tests/pinned_reference_custody.py",
    "tests/rankn_triangle_autograd_v1/reference_rows.py",
    "compatibility/pytorch-oracle-lock.json",
    "compatibility/pytorch-official-wheel-members.json",
    "tools/strict_private_reference_v1/prepare.py",
    "tools/strict_private_reference_v1/dependencies.py",
    "tests/rankn_float_copysign_v1/reference_environment.py",
    "tests/typed_triangle60011_version_probe_v1/observe.py",
    "tests/f32_zero_factory_modes_v1/observe.py",
    "tests/f32_zero_factory_modes_v1/source-edits.json",
    "tests/acquire2440_f32_public_ad_lifecycle_v4/reference.py",
    "tests/acquire2440_f32_public_ad_lifecycle_v4/cases.py",
    "tests/acquire2440_f32_public_ad_lifecycle_v4/reference_rows.py",
    "tests/rankn_triangle_autograd_v1/cases.py",
    "tests/rankn_triangle_v1/cases.py",
)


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


def recipes():
    indices = (0, 12, 24, 36, 192, 204, 216, 228)
    return [dict(index=number, original720_index=index,
                 deterministic_algorithms=algorithms, fill_uninitialized_memory=fill)
            for number, (algorithms, fill, index) in enumerate(
                (algorithms, fill, index) for algorithms in (False, True)
                for fill in (False, True) for index in indices)]


def contiguous(shape):
    result, stride = [0] * len(shape), 1
    for index in range(len(shape) - 1, -1, -1):
        result[index] = stride
        stride *= shape[index]
    return result


def values(dtype, count, shift, ieee):
    finite = [0x3c00, 0xbc00, 0x7bff, 0xfbff, 1, 0x8001, 0, 0x8000] if dtype == 5 else \
             [0x3f80, 0xbf80, 0x7f7f, 0xff7f, 1, 0x8001, 0, 0x8000]
    special = [0x7c01, 0xfe02, 0x7e03, 0xfc00, 0x7c00, 0, 0x8000, 0x7bff] if dtype == 5 else \
              [0x7f81, 0xffc2, 0x7fc3, 0xff80, 0x7f80, 0, 0x8000, 0x7f7f]
    pool = special if ieee else finite
    return [pool[(index + shift) % len(pool)] for index in range(count)]


def descriptor(dtype, shape, words):
    return dict(dtype=dtype, width=2, shape=shape, strides=contiguous(shape),
                offset=0, storage_elements=len(words), physical_hex=struct.pack("<" + "H" * len(words), *words).hex())


def actual(torch, helper, recipe):
    original_path = ROOT / "tests/acquire2440_f32_public_ad_lifecycle_v4/reference.py"
    original = load(original_path, "unchanged_actual720_mode_probe",
                    "e5eba8309d693cb30be9b66e86938e780cba8609547c30488e8864bcb7769067")
    frozen_codes = {name: value.__code__ for name, value in vars(original).items()
                    if callable(value) and getattr(value, "__module__", None) == original.__name__
                    and hasattr(value, "__code__")}
    original_rows = original.fixtures.cases()
    need(len(original_rows) == 720 and original.fixtures.digest(original_rows) ==
         "c79abf651b88edb92b3e933a306d248c951d768000d0894db57fcdc69c048d8b",
         "entire fixed original720 population")
    selected = original_rows[recipe["original720_index"]]
    need(selected["rank"] == 2 and selected["layout"] in ("contiguous", "empty")
         and selected["lifetime"] == "public_grad_first" and selected["entry_order"] == [57, 217, 221],
         "eight unchanged complete original public graphs")
    before = dict(deterministic_algorithms=torch.are_deterministic_algorithms_enabled(),
                  fill_uninitialized_memory=torch.utils.deterministic.fill_uninitialized_memory,
                  warn_only=torch.is_deterministic_algorithms_warn_only_enabled())
    requested = dict(deterministic_algorithms=recipe["deterministic_algorithms"],
                     fill_uninitialized_memory=recipe["fill_uninitialized_memory"], warn_only=False)
    result = dict(recipe=recipe, original720_recipe=selected,
                  actual_torch_executed=True, native_executed=False,
                  mode_before=before, requested_mode=requested, original_public_graph_unchanged=True)
    try:
        torch.use_deterministic_algorithms(requested["deterministic_algorithms"], warn_only=False)
        torch.utils.deterministic.fill_uninitialized_memory = requested["fill_uninitialized_memory"]
        selected_mode = dict(deterministic_algorithms=torch.are_deterministic_algorithms_enabled(),
                            fill_uninitialized_memory=torch.utils.deterministic.fill_uninitialized_memory,
                            warn_only=torch.is_deterministic_algorithms_warn_only_enabled())
        need(selected_mode == requested, "literal actual mode after real public setters")
        result["mode_during"] = selected_mode
        empty = torch.empty((4, 6), dtype=torch.float32, device="cpu")
        empty_version = empty._version
        empty.zero_()
        zeros = torch.zeros((4, 6), dtype=torch.float32, device="cpu")
        result["factory_observations"] = dict(empty_initial_version=empty_version,
            empty_then_zero=original.tensor_state(empty, empty),
            zeros=original.tensor_state(zeros, zeros),
            uninitialized_non_deterministic_bytes_read=False)
        observed = original.observe(torch, selected)
        need(observed["outcome"]["status"] == "success"
             and len(observed["outcome"]["backward"]) == 6
             and len(observed["outcome"]["phases"]) == 18,
             "entire original successful public graph and every original lifecycle phase")
        result["original_observation"] = observed
        result["backwards"] = [dict(index=index, gradient=step["gradients"]["root"],
             original_step=step) for index, step in enumerate(observed["outcome"]["backward"])]
        versions = [step["gradient"]["version"] for step in result["backwards"]]
        result.update(gradient_versions=versions, first_gradient_version=versions[0],
                      rebound_gradient_version=versions[3])
        result["mode_after_graph"] = dict(
            deterministic_algorithms=torch.are_deterministic_algorithms_enabled(),
            fill_uninitialized_memory=torch.utils.deterministic.fill_uninitialized_memory,
            warn_only=torch.is_deterministic_algorithms_warn_only_enabled())
        need(result["mode_after_graph"] == selected_mode, "entire original graph leaves the selected real mode unchanged")
        need(all(getattr(original, name).__code__ is code for name, code in frozen_codes.items())
             and identity(original_path)["sha256"] ==
                 "e5eba8309d693cb30be9b66e86938e780cba8609547c30488e8864bcb7769067",
             "every complete actual original callable CodeType and source unchanged")
    finally:
        torch.use_deterministic_algorithms(before["deterministic_algorithms"], warn_only=before["warn_only"])
        torch.utils.deterministic.fill_uninitialized_memory = before["fill_uninitialized_memory"]
    restored = dict(deterministic_algorithms=torch.are_deterministic_algorithms_enabled(),
                    fill_uninitialized_memory=torch.utils.deterministic.fill_uninitialized_memory,
                    warn_only=torch.is_deterministic_algorithms_warn_only_enabled())
    need(restored == before, "exact actual previous mode restored by public setters")
    result["mode_restored"] = restored
    return result


def observe(args):
    need(__debug__ and sys.flags.isolated and sys.dont_write_bytecode and not sys.flags.no_site,
         "actual private Python -I -B without optimization")
    need(sys.version_info[:2] == (3, 12) and platform.python_implementation() == "CPython"
         and sys.platform == "linux" and platform.machine() == "x86_64", "fixed actual CPython profile")
    output = args.output.absolute()
    need(output == output.resolve(), "canonical new actual output")
    output.mkdir(parents=True, exist_ok=False)
    result = dict(schema="heptatorch.f32-empty-view.factory-modes-observation.v1", status="RUNNING",
                  native_executed=False, actual_torch_executed=False, planned_cases=32,
                  complete_source_inverse=source_proof())
    lock = None
    try:
        helper = load(HELPER, "typed_triangle_actual_storage_helper", HELPER_SHA)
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
        rows = []
        with torch.enable_grad():
            for recipe in recipes():
                result["current_case"] = recipe
                row = actual(torch, helper, recipe)
                rows.append(row)
                print(canonical(dict(actual_case=recipe, gradient_versions=row["gradient_versions"],
                    first_gradient_version=row["first_gradient_version"],
                    rebound_gradient_version=row["rebound_gradient_version"],
                    raw_F32_gradients=[value["gradient"]["logical_hex"] for value in row["backwards"]],
                    actual_modes=row["mode_during"],
                    original_public_graph_unchanged=row["original_public_graph_unchanged"])), flush=True)
        dump(output / "observations.json", rows)
        after = helper.installed_members(torch, anchor)
        need(before == after, "all immutable installed members unchanged")
        dump(output / "installed-after.json", after)
        maps = Path("/proc/self/maps").read_text()
        need(library in maps, "same actual libtorch_cpu remains mapped")
        (output / "maps-after.txt").write_text(maps)
        result["sources_after"] = {path: identity(ROOT / path) for path in PATHS}
        result["wheel_after"] = identity(args.wheel)
        need(result["sources_before"] == result["sources_after"]
             and result["wheel_before"] == result["wheel_after"], "all complete sources and wheel unchanged")
        need(len(rows) == 32 and all(len(row["backwards"]) == 6 for row in rows),
             "entire32 unchanged actual graphs and192 successive backwards")
        result.update(status=SUCCESS, cases=32, backwards=192, phases=576, immutable_installed_members=12567,
            observations=identity(output / "observations.json"),
            artifacts={name: identity(output / name) for name in
                       ("installed-before.json", "installed-after.json", "maps-before.txt", "maps-after.txt")},
            first_gradient_versions=[dict(recipe=row["recipe"], first=row["first_gradient_version"],
                 after_clear=row["rebound_gradient_version"], all_versions=row["gradient_versions"]) for row in rows],
            no_expected_gradient_Version_was_assumed=True, native_qualified=False,
            original720_public_graphs_not_rewritten=True)
        result.pop("current_case", None)
    except BaseException:
        result.update(status="FAIL_ACTUAL_TORCH_F32_ZERO_FACTORY_MODE_OBSERVATION",
                      traceback=traceback.format_exc())
        raise
    finally:
        dump(output / "report.json", result)
        if lock is not None:
            lock.close()
    print(canonical({key: result[key] for key in ("status", "cases", "backwards", "first_gradient_versions")}), flush=True)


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
    argv = [str(python), "-I", "-B", str(SELF), "observe", "--wheel", str(wheel),
            "--lock", str(lock), "--output", str(output / "observed")]
    receipt = supervisor.execute(argv, execution, 900, cwd=ROOT)
    process_identity = completed(receipt, execution, inputs)
    report = inputs.json(output / "observed/report.json")
    need(report["status"] == SUCCESS and report["cases"] == 32 and report["backwards"] == 192
         and report["process"]["pid"] == receipt["pid"]
         and report["process"]["argv"] == receipt["argv"] == argv
         and report["process"]["executable"] == str(python)
         and report["process"]["prefix"] == str(prefix)
         and report["process"]["python"] == python_identity, "complete actual observation belongs to fresh supervised process")
    info = lock.stat()
    need(report["lock"] == dict(path=str(lock), device=info.st_dev, inode=info.st_ino,
        operation="LOCK_EX|LOCK_NB", held_before_torch_import=True), "actual producer held private lock before Torch import")
    rows = inputs.json(output / "observed/observations.json")
    need([row["recipe"] for row in rows] == recipes(), "all actual fixed recipes in exact order")
    result = dict(status="PASS_FRESH_SUPERVISED_F32_ZERO_FACTORY_MODE_OBSERVATION32",
        process=process_identity, report=identity(output / "observed/report.json"),
        observations=identity(output / "observed/observations.json"), pid=receipt["pid"], argv=argv,
        complete_inputs=inputs.recheck(), actual_torch_executed_by_child=True,
        actual_torch_executed_by_collector=False, native_executed=False, native_qualified=False)
    dump(output / "report.json", result)
    print(canonical(dict(status=result["status"], cases=32, backwards=192,
                         first_gradient_versions=report["first_gradient_versions"])), flush=True)


def qualify(args):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "unoptimized host Python -I -S -B")
    evidence = args.evidence.resolve(strict=True)
    collection_dir = evidence / "mode-observation"
    observed = collection_dir / "observed"
    inputs = Inputs()
    report = inputs.json(observed / "report.json")
    collection = inputs.json(collection_dir / "report.json")
    need(report["complete_source_inverse"] == source_proof(), "entire actual current source and original inverse")
    receipt = inputs.json(collection_dir / "execution/runner.json")
    process_identity = completed(receipt, collection_dir / "execution", inputs)
    need(collection["status"] == "PASS_FRESH_SUPERVISED_F32_ZERO_FACTORY_MODE_OBSERVATION32"
         and collection["process"] == process_identity
         and collection["report"] == identity(observed / "report.json")
         and collection["observations"] == report["observations"] == identity(observed / "observations.json")
         and collection["pid"] == report["process"]["pid"] == receipt["pid"]
         and collection["argv"] == report["process"]["argv"] == receipt["argv"],
         "entire actual producer and complete process receipt agree")
    for path, expected in collection["complete_inputs"].items():
        inputs.read(path, expected)
    need(report["status"] == SUCCESS and report["cases"] == report["planned_cases"] == 32
         and report["backwards"] == 192 and report["actual_torch_executed"] is True
         and report["native_executed"] is False and report["native_qualified"] is False
         and report["no_expected_gradient_Version_was_assumed"] is True
         and report["original720_public_graphs_not_rewritten"] is True,
         "actual observation scope without invented native or Version qualification")
    need(set(report["sources_before"]) == set(PATHS)
         and report["sources_before"] == report["sources_after"]
         and report["wheel_before"] == report["wheel_after"] == WHEEL,
         "whole original source and wheel identities unchanged")
    for path, expected in report["sources_before"].items():
        inputs.read(ROOT / path, expected)
    need(set(report["artifacts"]) == {"installed-before.json", "installed-after.json", "maps-before.txt", "maps-after.txt"},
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
    process = report["process"]
    need(process["torch_version"] == VERSION and process["torch_git"] == GIT
         and process["cpu_capability"] == "AVX2" and process["threads"] == process["interop_threads"] == 1
         and all(process["flags"][name] == 1 for name in
                 ("isolated", "ignore_environment", "no_user_site", "dont_write_bytecode"))
         and process["flags"]["optimize"] == 0, "actual fixed isolated CPU dispatch profile")
    reader = load(ROOT / "tests/rankn_triangle_autograd_v1/reference_rows.py",
                  "full_F32_mode_snapshot_reader", "ac102a3659ea180deae055c9a93837ec98fb52024cf144d04eb4004b893bc1df")
    original = load(ROOT / "tests/acquire2440_f32_public_ad_lifecycle_v4/reference.py",
                    "unchanged_original720_pure_mode_fixture",
                    "e5eba8309d693cb30be9b66e86938e780cba8609547c30488e8864bcb7769067")
    original_rows = original.fixtures.cases()
    need(len(original_rows) == 720 and original.fixtures.digest(original_rows) ==
         "c79abf651b88edb92b3e933a306d248c951d768000d0894db57fcdc69c048d8b",
         "whole unchanged720 public-graph population")
    rows = inputs.json(observed / "observations.json")
    need([row["recipe"] for row in rows] == recipes() and len(rows) == 32,
         "all32 actual mode/unchanged-public-graph recipes")
    summaries = []
    for recipe, row in zip(recipes(), rows):
        selected = original_rows[recipe["original720_index"]]
        actual = row["original_observation"]
        expected_mode = dict(deterministic_algorithms=recipe["deterministic_algorithms"],
                             fill_uninitialized_memory=recipe["fill_uninitialized_memory"], warn_only=False)
        need(row["actual_torch_executed"] is True and row["native_executed"] is False
             and row["original_public_graph_unchanged"] is True
             and row["original720_recipe"] == actual["recipe"] == selected
             and actual["recipe_sha256"] == original.fixtures.digest(selected)
             and actual["id"] == selected["id"] and actual["outcome"]["status"] == "success",
             "actual original graph, all raw inputs and recipe identity preserved")
        need(row["mode_during"] == row["requested_mode"] == row["mode_after_graph"] == expected_mode
             and row["mode_before"] == row["mode_restored"]
             and all(type(value) is bool for value in row["mode_before"].values()),
             "literal actual public mode setters, unchanged mode during graph and complete restoration")
        observation = actual["outcome"]
        need(set(observation["initial_tensors"]) == set(original.fixtures.graph_names(selected))
             and [phase["label"] for phase in observation["phases"]] == original.fixtures.phase_names(selected)
             and len(observation["backward"]) == len(row["backwards"]) == 6,
             "all original public graph roles, eighteen phases and six actual backwards")
        snapshots = list(observation["initial_tensors"].values()) + [actual["input_before"], actual["seed_before"]]
        for phase in observation["phases"]:
            snapshots.extend(phase["public_forward"].values())
            snapshots.extend(value for value in phase["gradients"].values() if value is not None)
            snapshots.extend(phase[key] for key in ("seed", "old_public_gradient", "new_public_gradient")
                             if phase[key] is not None)
            need(phase["source_external_hex"] == selected["input"]["physical_hex"]
                 and phase["seed_external_hex"] == selected["seed"]["physical_hex"],
                 "complete source and seed backing bytes unchanged in all phases")
        for value in snapshots:
            reader.validate_snapshot(value)
            need(value["dtype"] == 0 and value["width"] == 4, "full actual F32 snapshot")
        need(all(actual["input_before"][key] == selected["input"][key]
                 and actual["seed_before"][key] == selected["seed"][key]
                 for key in ("dtype", "shape", "strides", "offset", "physical_hex")),
             "all actual input and seed values, geometry and physical bytes")
        versions = []
        for index, (step, bound) in enumerate(zip(observation["backward"], row["backwards"])):
            need(step["index"] == bound["index"] == index and step["status"] == "success"
                 and step["retain_graph"] is selected["keeps"][index]
                 and bound["original_step"] == step and bound["gradient"] == step["gradients"]["root"],
                 "literal original backward order, retention and complete actual gradient")
            reader.validate_snapshot(bound["gradient"])
            need(bound["gradient"]["shape"] == selected["input"]["shape"]
                 and bound["gradient"]["dtype"] == 0, "actual root-gradient geometry")
            versions.append(bound["gradient"]["version"])
        need(versions == row["gradient_versions"]
             and versions[0] == row["first_gradient_version"] and versions[3] == row["rebound_gradient_version"],
             "all recorded first/accumulated/rebound Versions are literal original observations")
        factories = row["factory_observations"]
        need(type(factories["empty_initial_version"]) is int and factories["empty_initial_version"] >= 0
             and factories["uninitialized_non_deterministic_bytes_read"] is False,
             "factory initial Version observed without reading uninitialized nondeterministic bytes")
        for key in ("empty_then_zero", "zeros"):
            value = factories[key]
            reader.validate_snapshot(value)
            need(value["dtype"] == 0 and value["shape"] == [4, 6] and value["strides"] == [6, 1]
                 and value["offset"] == 0 and value["numel"] == 24 and value["storage_bytes"] == 96
                 and value["physical_hex"] == value["logical_hex"] == "00" * 96,
                 "complete actual zero factory data and geometry under the recorded actual mode")
        summaries.append(dict(recipe=recipe, first=versions[0], after_clear=versions[3], all_versions=versions))
    need(summaries == report["first_gradient_versions"],
         "all complete actual mode-specific Version observations independently read back")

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
    result = dict(status="PASS_COMPLETE_PRIVATE_ACTUAL_F32_ZERO_FACTORY_MODE_OBSERVATION32",
        cases=32, backwards=192, phases=576, actual_observations=summaries,
        source_report=identity(observed / "report.json"), observations=identity(observed / "observations.json"),
        process_receipt=process_identity, actual_process=process,
        no_expected_Version_assumed=True, actual_torch_executed_by_reader=False,
        native_executed=False, native_qualified=False, full_pytorch_rewrite_complete=False,
        all_complete_inputs_unchanged=True, inputs=inputs.recheck())
    dump(args.output, result)
    print(canonical({key: result[key] for key in ("status", "cases", "backwards", "actual_observations")}), flush=True)


def source_proof():
    ledger_path = HERE / "source-edits.json"
    ledger_raw = ledger_path.read_bytes()
    ledger = json.loads(ledger_raw)
    parent_path = ROOT / "tests/typed_triangle60011_version_probe_v1/observe.py"
    parent = parent_path.read_text()
    need(identity(parent_path) == ledger["parent"] ==
         dict(bytes=31798, sha256="fec1cb33909d14a93e43ba28d3f672b2a386d629bb9063c5bc5e3bf8d022de63"),
         "complete fixed private-reference probe mother")
    derived = parent
    for edit in ledger["edits"]:
        need(derived.count(edit["before"]) == edit["occurrences"], "exact full-source edit occurrence")
        derived = derived.replace(edit["before"], edit["after"])
    current = SELF.read_text()
    need(derived == current and identity(SELF) == ledger["current"],
         "complete actual current observation/collector/reader source")
    for edit in reversed(ledger["edits"]):
        need(derived.count(edit["after"]) == edit["occurrences"], "exact full-source inverse occurrence")
        derived = derived.replace(edit["after"], edit["before"])
    need(derived == parent and ledger_path.read_bytes() == ledger_raw,
         "whole31798 original source restored without dropping private custody predicates")
    return dict(parent=ledger["parent"], current=ledger["current"], ledger=identity(ledger_path),
                complete_parent_inverse=True, unchanged_private_custody_and_process_requirements=True)


def main():
    source_proof()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("observe", "collect", "qualify"))
    for name in ("python", "wheel", "lock", "evidence"):
        parser.add_argument("--" + name, type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    {"observe": observe, "collect": collect, "qualify": qualify}[args.mode](args)


if __name__ == "__main__":
    main()
