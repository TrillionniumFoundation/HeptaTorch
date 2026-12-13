#!/usr/bin/env python3
"""Qualify the frozen finite F32-1525 and F64-1539 rank-N candidates.

The default path performs fresh cold builds and actual native/Torch execution.
--source-only checks composition and reader controls without a native claim.
Neither mode qualifies original35, promotes the canonical runtime, or closes
the full PyTorch rewrite. Every failed child keeps its original process bytes.
"""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import signal
import stat
import subprocess
import sys
import time
import traceback


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PROFILES = {
    "f32": dict(directory="rankn_f32_binary_v1", tests="rankn_f32_binary", cases=496,
                functions=1525, source="d4288cae9147bc80a25cb0329390e742210a410690ae0d8baf9c588d4f1bc593",
                image="eb641af04e5249e0816d5ff6fca2f3558613e0ff8864ba0b414e3b307386413d",
                manifest="cec0f8c61a9748a91e96b95660b7a2d17738a1ad5ec2f155f9b728952ca4c3ae"),
    "f64": dict(directory="rankn_f64_binary_v1", tests="rankn_f64_binary_v1", cases=512,
                functions=1539, source="0b0b425326662c7b559e8c252a75629490ed045bf35917b94b32847b2e4ad62a",
                image="7a9138bf1f70de997143d7e43975be56c8cc614e3d925c15d710cdd1cd2f5ecd",
                manifest="6cb6c1285aaf4e8dbf837e268cc4be196bfc7bd0719eb5f605042371118bc47b"),
}
TOOL_PINS = {
    "compiler": "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f",
    "linker": "761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e",
}
ORACLE_PINS = {
    "tests/pytorch_oracle.py": "ef8fe89aa7dbff4ee03f9d5762d2736a3648d9e48e97ad5df7bec615676f04ae",
    "compatibility/pytorch-oracle-lock.json": "ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944",
    "compatibility/upstream-lock.json": "d204c5a8268a0d0f0a1dd162b5e0ab184beee83310bcad643b084deb691f3f49",
}
OUTPUT_FIELDS = {"dtype", "shape", "strides", "offset", "numel", "width", "storage_bytes",
                 "physical_hex", "logical_hex", "version", "is_view"}


def need(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "regular retained file required: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    identity = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    need(identity(before) == identity(after) and len(raw) == before.st_size,
         "file changed while reading: " + str(path))
    return raw


def file_identity(path):
    raw = read(path)
    return dict(sha256=sha(raw), bytes=len(raw), mode=stat.S_IMODE(Path(path).stat().st_mode))


def document(path):
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, "duplicate JSON key: " + key)
            result[key] = value
        return result
    def bad(value):
        raise ValueError("nonfinite JSON constant: " + value)
    return json.loads(read(path), object_pairs_hook=pairs, parse_constant=bad)


def save(path, value):
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")
    temporary.replace(path)


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(read(path), str(path), "exec"), value.__dict__)
    return value


def source_inventory():
    paths = set()
    for name in ("rankn_f32_binary", "rankn_f64_binary_v1", "rankn_index_views", "rankn_shape_views",
                 "rankn_views", "rankn_tensor", "differentiable_view_native_review"):
        paths.update((ROOT / "tests" / name).rglob("*.py"))
    for directory in (HERE, *(ROOT / "tools/current_runtime" / p["directory"] for p in PROFILES.values())):
        paths.update(p for p in directory.rglob("*") if p.is_file()
                     and "evidence" not in p.relative_to(directory).parts
                     and p.suffix in (".py", ".json", ".hepta"))
    paths.update(ROOT / name for name in ORACLE_PINS)
    paths.add(ROOT / "compatibility/pytorch-reference-requirements.txt")
    return {str(p.relative_to(ROOT)): file_identity(p) for p in sorted(paths)}


def no_cached_checkers():
    for directory in (ROOT / "tests", ROOT / "tools/current_runtime"):
        cached = next(directory.rglob("*.pyc"), None)
        need(cached is None, "cached code must not substitute for retained source bytes: " + str(cached))


def oracle_provenance_child(output):
    """Execute the unchanged eleven predicates, without invoking its numeric main."""
    need(__debug__ and not output.exists(), "fresh oracle provenance output and assertions required")
    for relative, expected in ORACLE_PINS.items():
        need(sha(read(ROOT / relative)) == expected, "frozen oracle binding source: " + relative)
    script = ROOT / "tests/pytorch_oracle.py"
    before = source_inventory()
    sys.argv = [str(script), "unused-native-image", str(output), str(ROOT / "compatibility/pytorch-oracle-lock.json")]
    scope = {"__name__": "rankn_original_oracle_provenance", "__file__": str(script)}
    exec(compile(read(script), str(script), "exec"), scope)
    provenance = scope["PROVENANCE"]
    need(provenance["status"] == "PASS" and len(provenance["checks"]) == 11
         and all(value is True for value in provenance["checks"].values()), "all eleven original provenance predicates")
    need(source_inventory() == before, "oracle provenance inputs changed")
    result = dict(status="PASS_ORIGINAL11_ORACLE_PROVENANCE_ONLY", provenance=provenance,
                  original35_executed=False, original35_qualified=False, native_executed=False,
                  full_pytorch_rewrite_complete=False)
    save(output, result)
    print(json.dumps(result, sort_keys=True), flush=True)


class Run:
    def __init__(self, output, phase_timeout, source_only):
        self.output, self.phase_timeout = output, phase_timeout
        output.mkdir(parents=True, exist_ok=False)
        (output / "processes").mkdir()
        self.report = dict(schema="heptatorch.rankn-finite-runtime-qualification.v1",
                           status="FAIL_RANKN_FINITE_QUALIFICATION", source_only=source_only,
                           processes=[], candidates={}, all_inputs_unchanged=False,
                           native_executed=False, torch_reference_executed=False,
                           canonical_promoted=False, original35_qualified=False,
                           full_pytorch_rewrite_complete=False,
                           scope="CPU finite F32/F64 add/sub/mul; alpha=1; frozen populations; no AD",
                           limitations=["No original35 or canonical runtime qualification",
                                        "No mixed-dtype promotion, general alpha, GPU, or autograd claim",
                                        "F32 retained reference has initial input snapshots only",
                                        "F64 OOM recovery uses later requests, not the refused request"])
        self.save()

    def save(self):
        save(self.output / "report.json", self.report)

    def run(self, label, argv, *, env=None, timeout=None):
        need(label not in {p["label"] for p in self.report["processes"]}, "unique process label")
        row = dict(label=label, argv=list(map(str, argv)), cwd=str(ROOT), started=False,
                   stdout_EOF=False, stderr_EOF=False, exit_code=None, timed_out=False,
                   timeout_seconds=timeout or self.phase_timeout, environment_overrides=env or {})
        start = time.monotonic_ns()
        stdout = stderr = b""
        process = None
        try:
            child_env = dict(os.environ, **(env or {}))
            process = subprocess.Popen(row["argv"], cwd=ROOT, stdin=subprocess.DEVNULL,
                                       stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                       env=child_env, start_new_session=True)
            row.update(started=True, pid=process.pid)
            try:
                stdout, stderr = process.communicate(timeout=row["timeout_seconds"])
            except subprocess.TimeoutExpired:
                row["timed_out"] = True
                os.killpg(process.pid, signal.SIGKILL)
                stdout, stderr = process.communicate()
            row.update(exit_code=process.returncode, stdout_EOF=True, stderr_EOF=True)
        except BaseException:
            row["exception"] = traceback.format_exc()
            if process is not None and process.poll() is None:
                os.killpg(process.pid, signal.SIGKILL)
                stdout, stderr = process.communicate()
                row.update(exit_code=process.returncode, stdout_EOF=True, stderr_EOF=True)
            raise
        finally:
            row.update(elapsed_ns=time.monotonic_ns() - start, stdout_sha256=sha(stdout),
                       stderr_sha256=sha(stderr), stdout_bytes=len(stdout), stderr_bytes=len(stderr))
            logs = self.output / "processes"
            (logs / (label + ".stdout.bin")).write_bytes(stdout)
            (logs / (label + ".stderr.bin")).write_bytes(stderr)
            save(logs / (label + ".json"), row)
            self.report["processes"].append(row)
            self.save()
        need(row["started"] and row["exit_code"] == 0 and not row["timed_out"]
             and row["stdout_EOF"] and row["stderr_EOF"], label + " failed; complete process evidence retained")
        print("rankn-runtime: " + label + " PASS", flush=True)
        return row

    def python(self, label, relative, *arguments, interpreter=None, site=False, env=None):
        flags = ["-I", "-B"] if site else ["-I", "-S", "-B"]
        return self.run(label, [interpreter or sys.executable, *flags, ROOT / relative, *arguments], env=env)


def check_source_build(path, profile):
    report = document(path / "native/build.json")
    admission = document(path / "composed/source-admission.json")
    need(report["status"] == "SOURCE_CHECKED_NATIVE_NOT_RUN" and report["all_inputs_unchanged"] is True
         and report["objects_reused"] is False, "complete source-only admission")
    need(report["source_sha256"] == admission["source_sha256"] == profile["source"]
         and report["manifest_sha256"] == profile["manifest"]
         and report["functions"] == admission["functions"] == profile["functions"]
         and report["units_planned"] == 29 and admission["complete_parent_inverse"] is True,
         "exact complete source composition and inverse")
    return dict(source_sha256=profile["source"], manifest_sha256=profile["manifest"],
                functions=profile["functions"], objects_planned=29,
                build_report_sha256=sha(read(path / "native/build.json")), native_executed=False)


def compare_cold_builds(first, second, profile):
    binder = module(ROOT / "tests" / profile["tests"] / "build_binding.py", "rankn_cold_build_binding")
    bindings = [binder.bind_build(path / "native/build.json", path / "native/heptatorch") for path in (first, second)]
    common = {key: value for key, value in bindings[0].items() if key not in ("report_path", "report_sha256")}
    need(common == {key: value for key, value in bindings[1].items() if key not in ("report_path", "report_sha256")},
         "both complete fresh cold bindings agree")
    need(common["source_sha256"] == profile["source"] and common["native_sha256"] == profile["image"]
         and common["manifest_sha256"] == profile["manifest"] and common["functions"] == profile["functions"],
         "both cold images are the selected candidate")
    manifest = document(first / "native/manifest.json")
    names = ["runtime.hepta", "manifest.json", "heptatorch", "link.request.bin",
             "toolchain/stack-module-compiler", "toolchain/stack-linker-session"]
    for unit in manifest["units"]:
        names.extend((unit["name"] + ".hepta", unit["name"] + ".o"))
    equal = {}
    for name in names:
        a, b = read(first / "native" / name), read(second / "native" / name)
        need(a == b, "fresh cold artifacts differ: " + name)
        equal[name] = dict(sha256=sha(a), bytes=len(a))
    return dict(status="PASS_TWO_COMPLETE_COLD_BUILDS", builds=bindings, identical_artifacts=equal,
                all29_objects_compiled_twice=True, native_runtime_executed=False)


def check_comparison(path, profile):
    result = document(path)
    kind = "F32" if profile["functions"] == 1525 else "F64"
    need(result["status"] == "PASS_DIRECT_RANKN_" + kind + "_BINARY_NATIVE_TORCH_COMPARISON"
         and result["cases"] == profile["cases"] and result["calls"] == 3 * profile["cases"]
         and result["actual_torch_comparison"] is True and result["independent_integer_oracle"] is True
         and set(result["complete_output_fields"]) == OUTPUT_FIELDS
         and result["original35_qualified"] is False and result["full_pytorch_rewrite_complete"] is False,
         "entire exact native/Torch comparison and scoped claims")
    return dict(status=result["status"], cases=result["cases"], calls=result["calls"],
                logical_words=result["logical_words"], report_sha256=sha(read(path)),
                all11_snapshot_fields_equal=True, independent_integer_oracle=True,
                original_physical_replay=result["native"]["original_replay"])


def qualify(args):
    run = Run(args.output, args.phase_timeout, args.source_only)
    try:
        need(__debug__ and sys.implementation.name == "cpython", "unoptimized CPython required")
        need(sys.platform == "linux" and platform.machine() == "x86_64", "Linux x86-64 required")
        no_cached_checkers()
        before = source_inventory()
        run.report["source_files"] = before
        for relative, identity in before.items():
            target = args.output / "checked-sources" / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            raw = read(ROOT / relative)
            need(sha(raw) == identity["sha256"], "source changed during retention: " + relative)
            target.write_bytes(raw)
        for relative, expected in ORACLE_PINS.items():
            need(before[relative]["sha256"] == expected, "original oracle binding changed: " + relative)
        run.save()
        for kind, profile in PROFILES.items():
            path = args.output / kind
            path.mkdir()
            builder = "tools/current_runtime/" + profile["directory"] + "/build.py"
            if args.source_only:
                run.python(kind + "-source", builder, "--check-only", "--output", path / "source")
                run.report["candidates"][kind] = check_source_build(path / "source", profile)
        run.python("coordinator-failure-controls", str(HERE.relative_to(ROOT) / "test_qualify.py"), "-v")
        run.python("f32-reader-controls", "tests/rankn_f32_binary/test_independent_reader.py", "-v")
        run.python("f64-rounding-controls", "tests/rankn_f64_binary_v1/test_oracle.py", "-v")
        if not args.source_only:
            for role, expected in TOOL_PINS.items():
                candidate = getattr(args, role)
                need(candidate is not None and sha(read(candidate)) == expected and os.access(candidate, os.X_OK),
                     "exact executable native " + role + " required")
            need(args.oracle_python is not None and args.wheel is not None, "pinned oracle Python and complete wheel required")
            lock_document = document(ROOT / "compatibility/pytorch-oracle-lock.json")
            need(sha(read(args.wheel)) == lock_document["oracle"]["wheel"]["sha256"], "complete official wheel digest")
            oracle_env = dict(ATEN_CPU_CAPABILITY="avx2", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1",
                              OPENBLAS_NUM_THREADS="1")
            run.python("original11-oracle-provenance", str(HERE.relative_to(ROOT) / "qualify.py"),
                       "--oracle-provenance-child", "--output", args.output / "oracle-provenance.json",
                       interpreter=args.oracle_python, site=True, env=oracle_env)
            lock = ROOT / "build/strict-oracle.lock"
            lock.parent.mkdir(parents=True, exist_ok=True)
            try:
                with lock.open("xb"):
                    pass
            except FileExistsError:
                pass
            need(stat.S_ISREG(lock.lstat().st_mode), "regular shared oracle lock required")
            for kind, profile in PROFILES.items():
                path = args.output / kind
                builder = "tools/current_runtime/" + profile["directory"] + "/build.py"
                tests = "tests/" + profile["tests"] + "/"
                for cold in ("cold-a", "cold-b"):
                    run.python(kind + "-" + cold, builder, "--compiler", args.compiler,
                               "--linker", args.linker, "--output", path / cold)
                cold_result = compare_cold_builds(path / "cold-a", path / "cold-b", profile)
                save(path / "cold-comparison.json", cold_result)
                candidate = path / "cold-a/native"
                run.python(kind + "-native", tests + "native.py", "--binary", candidate / "heptatorch",
                           "--build-report", candidate / "build.json", "--output", path / "native")
                run.report["native_executed"] = True
                collector = "collect_reference_local.py" if kind == "f32" else "collect_reference.py"
                run.python(kind + "-reference", tests + collector, "--python", args.oracle_python,
                           "--wheel", args.wheel, "--lock", lock, "--output", path / "reference", env=oracle_env)
                run.report["torch_reference_executed"] = True
                run.python(kind + "-comparison", tests + "compare_reference.py", "--execution", path / "native",
                           "--build-report", candidate / "build.json", "--reference", path / "reference",
                           "--wheel", args.wheel, "--output", path / "comparison.json")
                compared = check_comparison(path / "comparison.json", profile)
                run.report["candidates"][kind] = dict(cold_builds=cold_result, comparison=compared)
                if kind == "f32":
                    run.python("f32-retained-record-controls", tests + "test_independent_reader.py",
                               "--reference", path / "reference", "-v")
                else:
                    run.python("f64-retained-record-controls", tests + "test_reference_reader.py",
                               "--reference", path / "reference", "--output", path / "reader-controls.json")
                    reader_controls = document(path / "reader-controls.json")
                    need(reader_controls["status"] == "PASS_F64_INDEPENDENT_READER_MUTATION_CONTROLS"
                         and reader_controls["controls"] == 16, "all F64 independent reader mutations rejected")
                    run.python("f64-protocol-view-resource-native", tests + "controls.py", "--binary", candidate / "heptatorch",
                               "--build-report", candidate / "build.json", "--output", path / "controls")
                    run.python("f64-protocol-view-resource-replay", tests + "controls_replay.py",
                               "--execution", path / "controls", "--build-report", candidate / "build.json",
                               "--output", path / "controls-replay.json")
                    controls = document(path / "controls-replay.json")
                    need(controls["status"] == "PASS_F64_CONTROLS_COMPLETE_PHYSICAL_REPLAY"
                         and controls["refusal_transactions"] == 53 and controls["retained_view_binary_calls"] == 15
                         and controls["real_oom_refusals"] == controls["small_recovery_binary_calls"] == 3
                         and controls["resource_recovery_is_same_request"] is False, "all scoped F64 controls")
                    run.python("f32-parent-on1539-native", tests + "parent_f32_regression.py",
                               "--binary", candidate / "heptatorch", "--build-report", candidate / "build.json",
                               "--output", path / "parent-f32")
                    run.python("f32-parent-on1539-replay", tests + "parent_f32_regression.py",
                               "--replay", path / "parent-f32", "--build-report", candidate / "build.json",
                               "--output", path / "parent-f32-replay.json")
                    parent = document(path / "parent-f32-replay.json")
                    need(parent["status"] == "PASS_ALL496_PARENT_F32_ON_F64_PHYSICAL_REPLAY"
                         and parent["cases"] == 496 and parent["calls"] == 1488
                         and parent["all_original_parent_predicates_preserved"] is True
                         and parent["all_original_bytes_consumed"] is True, "entire unchanged parent F32 regression")
                    run.report["f64_controls"] = controls
                    run.report["parent_f32_on1539"] = parent
                run.save()
        no_cached_checkers()
        need(source_inventory() == before, "qualification inputs changed during execution")
        run.report.update(all_inputs_unchanged=True,
                          status="PASS_RANKN_FINITE_SOURCE_ONLY" if args.source_only else "PASS_RANKN_FINITE_NATIVE_TORCH")
        run.save()
        print(json.dumps({key: value for key, value in run.report.items()
                          if key not in ("processes", "source_files", "candidates", "f64_controls", "parent_f32_on1539")}, sort_keys=True))
        return 0
    except BaseException:
        run.report["failure"] = traceback.format_exc()
        run.save()
        print(run.report["failure"], file=sys.stderr)
        print("rankn-runtime: incomplete original evidence retained at " + str(args.output), file=sys.stderr)
        return 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--compiler", type=Path)
    parser.add_argument("--linker", type=Path)
    parser.add_argument("--oracle-python", type=Path)
    parser.add_argument("--wheel", type=Path)
    parser.add_argument("--phase-timeout", type=int, default=1800)
    parser.add_argument("--source-only", action="store_true")
    parser.add_argument("--oracle-provenance-child", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    args.output = args.output.absolute()
    need(args.phase_timeout > 0, "positive finite phase timeout required")
    for name in ("compiler", "linker", "wheel"):
        if getattr(args, name) is not None:
            setattr(args, name, getattr(args, name).resolve(strict=True))
    if args.oracle_python is not None:
        # Keep the virtualenv entry point: resolving its symlink loses its site.
        args.oracle_python = args.oracle_python.absolute()
    if args.oracle_provenance_child:
        oracle_provenance_child(args.output)
        return 0
    return qualify(args)


if __name__ == "__main__":
    raise SystemExit(main())
