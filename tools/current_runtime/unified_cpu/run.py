#!/usr/bin/env python3
"""Cold-build and exercise one explicit combined HIA CPU candidate.

Every selected suite executes the same new ELF. This coordinator grants no
canonical schema, derivative, subsystem, or whole-PyTorch completion credit.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import time
import types

HERE = Path(__file__).resolve().parent
BASE = "0b000b51288af20490162efd8e525b86359a32cdd6d2521df97ecd9cddbd7b43"
CURRENT = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKER = "761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e"

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def require(ok, message):
    if not ok:
        raise ValueError(message)

def json_bytes(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repository", type=Path, default=HERE.parents[2])
    p.add_argument("--base-source", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--compiler", type=Path)
    p.add_argument("--linker", type=Path)
    p.add_argument("--torch-python", type=Path)
    p.add_argument("--install-report", type=Path)
    p.add_argument("--expected-build", type=Path)
    p.add_argument("--f64-trunc-snan", choices=("quiet", "preserve"), default="quiet",
                   help="Explicit native MKL-compatibility policy; no automatic CPU dispatch is claimed")
    p.add_argument("--profile", choices=("core", "extended"), default="extended",
                   help="core: published CPU/axis130/131 plus current800; extended also requires abs/132/136/138")
    action = p.add_mutually_exclusive_group()
    action.add_argument("--source-only", action="store_true")
    action.add_argument("--build-only", action="store_true")
    a = p.parse_args()
    require(not sys.flags.optimize, "assertions must remain enabled")
    require(a.source_only or (a.compiler and a.linker), "native compiler and linker are required")
    require(a.source_only or a.build_only or (a.torch_python and a.install_report),
            "live qualification requires --torch-python and the real --install-report")
    repo = a.repository.resolve(strict=True)
    runtime = repo / "tools/current_runtime"
    base = a.base_source.resolve(strict=True)
    out = a.output.absolute()
    require(not out.exists() and not out.is_symlink(), "output must be a new directory")
    require(repo not in out.parents and out not in repo.parents, "output must be outside the source checkout")
    parent = out.parent
    parent.mkdir(parents=True, exist_ok=True)
    require(shutil.disk_usage(parent).free >= 128 * 1024 * 1024, "at least 128 MiB free disk is required")
    out.mkdir()
    (out / "logs").mkdir()
    (out / "stages").mkdir()
    inputs = {}
    report = dict(schema="heptatorch.unified-cpu-run.v2", status="RUNNING",
                  profile=a.profile, f64_trunc_snan=a.f64_trunc_snan,
                  steps=[], source_stages=[], suites=[],
                  canonical_credit=False, full_pytorch_rewrite_complete=False,
                  historical_qualification_transferred=False,
                  compiler_executed=False, runtime_executed=False, pytorch_executed=False,
                  host=dict(platform=platform.platform(), machine=platform.machine(),
                            libc=list(platform.libc_ver()), coordinator_python=sys.version,
                            coordinator_executable=sys.executable),
                  environment={name: os.environ.get(name) for name in (
                      "ATEN_CPU_CAPABILITY", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
                      "OPENBLAS_NUM_THREADS", "MKL_CBWR", "MKL_ENABLE_INSTRUCTIONS",
                      "MKL_DEBUG_CPU_TYPE")})
    cpuinfo = Path("/proc/cpuinfo")
    if cpuinfo.is_file():
        fields = dict(line.split(":", 1) for line in cpuinfo.read_text().split("\n\n", 1)[0].splitlines()
                      if ":" in line)
        fields = {key.strip(): value.strip() for key, value in fields.items()}
        report["host"]["cpu"] = {key: fields.get(key) for key in (
            "vendor_id", "cpu family", "model", "model name", "stepping", "flags")}

    def save():
        temp = out / "run.json.tmp"
        temp.write_bytes(json_bytes(report))
        temp.replace(out / "run.json")

    def bind(path, expected=None):
        path = Path(path).absolute()
        require(path.is_file(), "missing regular input: " + str(path))
        raw = path.read_bytes()
        digest = sha(raw)
        require(expected is None or digest == expected, "input SHA-256 mismatch: " + str(path))
        require(str(path) not in inputs or inputs[str(path)] == digest, "input changed: " + str(path))
        inputs[str(path)] = digest
        return raw

    def load(relative):
        path = runtime / relative
        raw = bind(path)
        module = types.ModuleType("unified_" + relative.replace("/", "_").replace(".", "_"))
        module.__file__ = str(path)
        exec(compile(raw, str(path), "exec"), module.__dict__)
        return module

    def unchanged():
        for path, digest in inputs.items():
            require(sha(Path(path).read_bytes()) == digest, "input changed during execution: " + path)

    def run(label, command, timeout=1200):
        record = dict(name=label, argv=[str(x) for x in command], started=False)
        report["steps"].append(record)
        save()
        start = time.monotonic()
        stdout_path = out / "logs" / (label + ".stdout")
        stderr_path = out / "logs" / (label + ".stderr")
        try:
            with stdout_path.open("xb") as stdout, stderr_path.open("xb") as stderr:
                record["started"] = True
                result = subprocess.run(record["argv"], cwd=repo, stdout=stdout, stderr=stderr,
                                        timeout=timeout, check=False)
            record.update(exit_code=result.returncode, stdout_EOF=True, stderr_EOF=True)
        except subprocess.TimeoutExpired:
            record["timed_out"] = True
            raise
        finally:
            record["elapsed_seconds"] = time.monotonic() - start
            for label2, path in (("stdout", stdout_path), ("stderr", stderr_path)):
                if path.exists():
                    raw = path.read_bytes()
                    record[label2 + "_bytes"] = len(raw)
                    record[label2 + "_sha256"] = sha(raw)
            save()
            if record.get("timed_out") or record.get("exit_code", 0) != 0:
                diagnostic = stderr_path.read_bytes() if stderr_path.is_file() else b""
                print(json.dumps(dict(status="FAILED_NATIVE_STEP", step=label,
                    exit_code=record.get("exit_code"), timed_out=record.get("timed_out", False),
                    stderr_bytes=len(diagnostic), stderr_sha256=sha(diagnostic),
                    stderr_tail=diagnostic[-16384:].decode("utf-8", "replace"),
                    stderr_tail_truncated=len(diagnostic) > 16384,
                    complete_stderr_retained=str(stderr_path)), sort_keys=True),
                    file=sys.stderr, flush=True)
        require(result.returncode == 0, label + " failed; retained logs: " + str(stderr_path))

    builder = None
    def stage(name, raw, details=None):
        parsed = builder.parse_source(raw)
        path = out / "stages" / (name + ".hepta")
        path.write_bytes(raw)
        report["source_stages"].append(dict(name=name, source_sha256=sha(raw),
            functions=parsed["functions"], path=str(path.relative_to(out)), details=details or {}))
        save()
        return raw

    try:
        bind(Path(__file__))
        # Preserve the complete local source surface used by projector imports.
        for root in (runtime, repo / "tools/stack_budget", repo / "tests"):
            for path in sorted(root.rglob("*")):
                if path.is_file() and path.suffix in {".py", ".hepta", ".json"}:
                    bind(path)
        bind(repo / "compatibility/pytorch-oracle-lock.json")
        bind(repo / "compatibility/upstream-lock.json")
        raw_base = bind(base, BASE)
        raw_current = bind(runtime / "source/runtime.hepta", CURRENT)
        if a.expected_build:
            bind(a.expected_build)
        if not a.source_only:
            bind(a.compiler, COMPILER)
            bind(a.linker, LINKER)
        if not a.source_only and not a.build_only:
            # Preserve the venv entry path. Resolving a symlink selects the
            # system interpreter and discards its actual installed Torch.
            python = a.torch_python.absolute()
            bind(python)
            bind(a.install_report)
            report["oracle_executable"] = str(python)
            report["install_report_sha256"] = inputs[str(a.install_report.absolute())]
        builder = load("build.py")
        py = [sys.executable, "-I", "-S", "-B"]
        run("rebuild-spatial-inputs", [*py, runtime / "unified_cpu/rebuild_spatial_inputs.py",
            "--base-source", base, "--runtime-tools", runtime, "--output", out / "spatial-inputs"])
        spatial = (out / "spatial-inputs/combined.hepta").read_bytes()
        pointwise, detail = load("unified_cpu/prepare.py").compose(raw_base, runtime, a.f64_trunc_snan)
        stage("pointwise", pointwise, detail)
        combined, detail = load("unified_cpu/compose_spatial.py").compose(
            raw_base, spatial, pointwise, sha(pointwise))
        combined = stage("spatial-pointwise", combined, detail)
        combined = stage("axis-product", load("opt_in_integral_prod_axis/project.py").project(combined))
        combined = stage("axis-extrema", load("opt_in_integral_extrema_axis/project.py").project(combined))
        if a.profile == "extended":
            combined = stage("axis-arg", load("opt_in_integral_arg_axis/project.py").project(combined))
            combined = stage("axis-scan", load("opt_in_integral_scan_axis/project.py").project(combined))
            combined = stage("floating-abs", load("opt_in_abs/project_common.py").project(combined))
        combined, detail = load("unified_cpu/compose_current800.py").compose(
            raw_base, raw_current, combined, sha(combined))
        combined = stage("current800", combined, detail)
        if a.profile == "extended":
            combined = stage("count-nonzero", load("opt_in_count_nonzero/project_recovered.py").project(combined))
        parent_f64 = out / "stages/before-f64.hepta"
        parent_f64.write_bytes(combined)
        combined = stage("f64-unary", load("opt_in_f64_unary/project.py").project(combined))
        aggregate = out / "aggregate.hepta"
        aggregate.write_bytes(combined)
        partition = [*py, runtime / "partition.py", "--runtime", aggregate,
            "--name", "unified-cpu-" + a.profile, "--prefix", "unifiedcpu", "--output", out / "source"]
        if a.expected_build:
            partition += ["--expected-build", a.expected_build.absolute()]
        run("partition", partition)
        manifest = json.loads((out / "source/manifest.json").read_bytes())
        report.update(source_sha256=sha(combined), functions=manifest["runtime"]["functions"],
                      units=len(manifest["units"]), manifest_sha256=sha((out / "source/manifest.json").read_bytes()))
        unchanged()
        if a.source_only:
            report["status"] = "SOURCE_CHECKED_NATIVE_NOT_RUN"
        else:
            run("native-build", [*py, runtime / "build.py", "--manifest", out / "source/manifest.json",
                "--source-root", out / "source", "--compiler", a.compiler.absolute(),
                "--linker", a.linker.absolute(), "--output", out / "native"])
            built = json.loads((out / "native/build.json").read_bytes())
            require(built["status"] == "PASS_NATIVE_BUILD_ONLY" and built["objects_reused"] is False,
                    "a successful fresh native build is required")
            require(built["source_sha256"] == sha(combined), "build source differs from this composition")
            image = out / "native/heptatorch"
            require(sha(image.read_bytes()) == built["native_sha256"], "new ELF differs from its build receipt")
            report.update(compiler_executed=True, native_sha256=built["native_sha256"],
                          build_report_sha256=sha((out / "native/build.json").read_bytes()))
            if a.build_only:
                report["status"] = "PASS_NATIVE_BUILD_ONLY"
            else:
                specs = [
                    ("axis-product", "opt_in_integral_prod_axis/qualify.py", "qualification.json", "candidate"),
                    ("axis-product-resources", "opt_in_integral_prod_axis/resources.py", "resources.json", "candidate"),
                    ("axis-extrema", "opt_in_integral_extrema_axis/qualify.py", "qualification.json", "candidate"),
                    ("common", "unified_cpu/qualify.py", "qualification.json", "common"),
                    ("f64-unary", "opt_in_f64_unary/qualify.py", "qualification.json", "f64"),
                    ("existing-logical", "verify_existing_logical/qualify.py", "qualification.json", "logical"),
                ]
                if a.profile == "extended":
                    specs += [
                        ("axis-arg", "opt_in_integral_arg_axis/qualify.py", "qualification.json", "logical"),
                        ("axis-arg-resources", "resources_integral_axis_recovery.py", "resources.json", "arg-resources"),
                        ("axis-scan", "opt_in_integral_scan_axis/qualify.py", "qualification.json", "logical"),
                        ("axis-scan-resources", "resources_integral_axis_recovery.py", "resources.json", "scan-resources"),
                        ("floating-abs", "opt_in_abs/qualify_current800_views.py", "qualification.json", "build"),
                        ("count-nonzero", "opt_in_count_nonzero/qualify_recovered.py", "qualification.json", "count"),
                        ("count-nonzero-resources", "opt_in_count_nonzero/resources.py", "resources.json", "candidate"),
                    ]
                report["selected_suites"] = [row[0] for row in specs]
                save()
                for name, relative, filename, interface in specs:
                    target = out / "qualification" / name
                    target.parent.mkdir(exist_ok=True)
                    command = [python, "-I", "-B", runtime / relative,
                        "--repository", repo, "--install-report", a.install_report.absolute(), "--output", target]
                    if interface in {"common", "f64", "build"}:
                        command += ["--build", out / "native"]
                    else:
                        command += ["--candidate", image]
                    if interface in {"logical", "arg-resources", "scan-resources", "count"}:
                        command += ["--runtime-source", out / "native/runtime.hepta",
                                    "--build-report", out / "native/build.json"]
                    if interface in {"arg-resources", "scan-resources"}:
                        command += ["--kind", interface.split("-")[0]]
                    if interface == "count":
                        command += ["--parent-source", out / "stages/current800.hepta", "--f64-after-count"]
                    if interface == "common":
                        command += ["--square-autograd"]
                    if interface == "f64":
                        command += ["--parent-source", parent_f64]
                    run("qualify-" + name, command)
                    receipt = json.loads((target / filename).read_bytes())
                    require(receipt["status"] == "SCOPED_PASS" and receipt["canonical_credit"] is False,
                            name + " did not pass its declared finite scope")
                    observed = receipt.get("native_sha256", receipt.get("candidate_sha256"))
                    require(observed == report["native_sha256"], name + " did not exercise this same ELF")
                    checks = receipt.get("oracle_checks")
                    require(isinstance(checks, dict) and len(checks) == 11 and all(v is True for v in checks.values()),
                            name + " did not pass the eleven original oracle checks")
                    report["suites"].append(dict(name=name, report=str((target / filename).relative_to(out)),
                        report_sha256=sha((target / filename).read_bytes()), cases=receipt.get("cases"),
                        frames=receipt.get("frames"), status=receipt["status"]))
                    report.update(runtime_executed=True, pytorch_executed=True)
                    unchanged()
                    save()
                report.update(status="SCOPED_PASS", runtime_executed=True, pytorch_executed=True)
        unchanged()
        report.update(input_sha256=inputs, all_inputs_unchanged=True)
        save()
        print(json.dumps({k: report[k] for k in ("status", "profile", "functions", "units",
            "source_sha256", "compiler_executed", "runtime_executed", "canonical_credit")}, sort_keys=True))
        return 0
    except BaseException as error:
        report.update(status="FAIL", error_type=type(error).__name__, error=str(error), input_sha256=inputs)
        save()
        raise

if __name__ == "__main__":
    raise SystemExit(main())
