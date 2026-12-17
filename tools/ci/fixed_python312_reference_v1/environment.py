#!/usr/bin/env python3
"""Run the byte-exact reference installer from a compatible system Python base."""
import argparse
import hashlib
import json
import lzma
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "typed_leaf_hole2894_v1/environment.py"
ORIGINAL_ID = dict(bytes=8779, sha256="257c8c0517b1c1565c365358e28da1de1ffe8f2c3d9dab02bf926eb6dd2b196f")
BOOTSTRAP = Path("/usr/bin/python3.12")
PYTHON = dict(bytes=8020928, sha256="e50d468e8b0adfb05733f5b87b3cff34829c4a8c1aea50c865aa8bdfe4bb150f")
PYTHON_XZ = dict(bytes=2117544, sha256="fe6f3a9e2d7692aaa69265a46417794c6eb5c1f5b61d6ae35e02a541b2b5b9f0")
WHEEL = dict(bytes=209530490, sha256="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3")
DEPENDENCIES = "e30f36a815b25bf96c54fee4b5cde19fc9151aa129c2b2c47388433471ba1e6c"
MEMBERS = {
    "torch/__init__.py": (133486, "7ed81103f3d256de131b886e67be458b3205784e3b4af9c495041282391e19db"),
    "torch/_C.cpython-312-x86_64-linux-gnu.so": (10721, "b09d26e7781dffdf26001f7f89d85fc1e7866c9d241cde7ecc5277e11950d6e0"),
    "torch/lib/libtorch_cpu.so": (440280512, "afe839bc112b41f97b82776675a0fc44425f7d755c58db700fe75efee0a36170"),
}
BUDGET = 7500
PROBE = r'''import ctypes, _ctypes, hashlib, json, sys, sysconfig
from pathlib import Path
def pin(path):
    path = Path(path).resolve(strict=True)
    before = path.stat()
    with path.open("rb") as handle:
        digest = hashlib.file_digest(handle, "sha256").hexdigest()
    after = path.stat()
    assert (before.st_dev, before.st_ino, before.st_size, before.st_mode, before.st_mtime_ns) == (after.st_dev, after.st_ino, after.st_size, after.st_mode, after.st_mtime_ns)
    return dict(path=str(path), bytes=before.st_size, sha256=digest)
result = dict(python=list(sys.version_info[:3]), implementation=sys.implementation.name,
    executable=pin(sys.executable), prefix=sys.prefix, base_prefix=sys.base_prefix,
    base_executable=sys._base_executable, stdlib=sysconfig.get_path("stdlib"),
    ctypes=pin(ctypes.__file__), ctypes_extension=pin(_ctypes.__file__),
    sizeof_pointer=ctypes.sizeof(ctypes.c_void_p), mode=sys.argv[1])
if sys.argv[1] == "torch":
    import torch
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    root = Path(torch.__file__).resolve(strict=True).parent.parent
    result["torch"] = dict(version=str(torch.__version__), git=torch.version.git_version,
        cpu_capability=torch.backends.cpu.get_cpu_capability(), threads=torch.get_num_threads(),
        interop_threads=torch.get_num_interop_threads(),
        loaded={name:pin(root / name) for name in (
            "torch/__init__.py", "torch/_C.cpython-312-x86_64-linux-gnu.so", "torch/lib/libtorch_cpu.so")},
        value=torch.tensor([1.0, 2.0], dtype=torch.float64).sum().item())
else:
    assert sys.argv[1] == "ctypes"
print(json.dumps(result, sort_keys=True, allow_nan=False))
'''

def need(value, message):
    if not value:
        raise AssertionError(message)

def pin(path):
    path = Path(path)
    before = path.stat()
    need(path.is_file(), "regular input file: " + str(path))
    with path.open("rb") as handle:
        digest = hashlib.file_digest(handle, "sha256").hexdigest()
    after = path.stat()
    need((before.st_dev, before.st_ino, before.st_size, before.st_mode, before.st_mtime_ns) ==
         (after.st_dev, after.st_ino, after.st_size, after.st_mode, after.st_mtime_ns),
         "entire unchanged input read: " + str(path))
    return dict(bytes=before.st_size, sha256=digest)

def save(path, value):
    with Path(path).open("x") as handle:
        json.dump(value, handle, indent=2, sort_keys=True, allow_nan=False)
        handle.write("\n")

def execute(argv, directory, environment, deadline, timeout, loader_policy, allow_stderr=False):
    directory.mkdir(parents=True, exist_ok=False)
    remaining = deadline - time.monotonic()
    need(remaining > 1, "remaining original total environment budget")
    timeout = min(float(timeout), remaining)
    request = dict(argv=argv, timeout_seconds=timeout,
        original_total_environment_budget_seconds=BUDGET, loader_policy=loader_policy,
        LD_LIBRARY_PATH_present="LD_LIBRARY_PATH" in environment,
        LD_LIBRARY_PATH=environment.get("LD_LIBRARY_PATH"),
        installation_stderr_permitted=allow_stderr)
    save(directory / "request.json", request)
    start = time.monotonic()
    process = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
        stderr=subprocess.PIPE, env=environment, start_new_session=True)
    timed_out = False
    try:
        stdout, stderr = process.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        timed_out = True
        os.killpg(process.pid, signal.SIGKILL)
        stdout, stderr = process.communicate(timeout=20)
    (directory / "stdout").write_bytes(stdout)
    (directory / "stderr").write_bytes(stderr)
    terminal = dict(argv=argv, pid=process.pid, exit_code=process.returncode,
        timed_out=timed_out, stdout_EOF=True, stderr_EOF=True,
        stdout=pin(directory / "stdout"), stderr=pin(directory / "stderr"),
        elapsed_seconds=time.monotonic() - start, installation_stderr_permitted=allow_stderr)
    save(directory / "terminal.json", terminal)
    need(process.returncode == 0 and not timed_out and (allow_stderr or not stderr),
         "complete actual process success: " + directory.name)
    return terminal, stdout

def probe_admission(raw, prefix, torch=False):
    row = json.loads(raw)
    need(row["python"] == [3, 12, 3] and row["implementation"] == "cpython",
         "actual fixed CPython 3.12.3")
    need({key: row["executable"][key] for key in ("bytes", "sha256")} == PYTHON,
         "actual full fixed ELF")
    need(Path(row["prefix"]).resolve(strict=True) == prefix.resolve(strict=True),
         "actual private prefix")
    need(Path(row["base_prefix"]).resolve(strict=True) == Path("/usr")
         and Path(row["stdlib"]).resolve(strict=True) == Path("/usr/lib/python3.12")
         and Path(row["base_executable"]).resolve(strict=True) == BOOTSTRAP.resolve(strict=True),
         "system standard-library base, separate from the hosted controller")
    need(Path(row["ctypes"]["path"]).is_relative_to("/usr/lib/python3.12")
         and Path(row["ctypes_extension"]["path"]).parent == Path("/usr/lib/python3.12/lib-dynload")
         and row["sizeof_pointer"] == 8, "actual matching standard-library ctypes extension")
    if torch:
        actual = row["torch"]
        need(actual["version"] == "2.15.0+cpu"
             and actual["git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
             and actual["cpu_capability"] == "AVX2"
             and actual["threads"] == actual["interop_threads"] == 1
             and actual["value"] == 3.0, "actual fixed CPU Torch import and small float64 smoke operation")
        site = prefix / "lib/python3.12/site-packages"
        for name, (size, digest) in MEMBERS.items():
            loaded = actual["loaded"][name]
            need(Path(loaded["path"]) == (site / name).resolve(strict=True)
                 and dict(bytes=loaded["bytes"], sha256=loaded["sha256"]) == dict(bytes=size, sha256=digest),
                 "whole actual fixed loaded member: " + name)
    return row

def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("repository", "prefix", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--preflight-only", action="store_true")
    args = parser.parse_args()
    start = time.monotonic()
    deadline = start + BUDGET - 20
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "assertion-enabled -I -S -B wrapper")
    need(sys.platform == "linux" and sys.version_info[:2] == (3, 12), "original Linux CPython3.12 controller")
    repository = args.repository.resolve(strict=True)
    prefix = args.prefix.absolute()
    output = args.output.absolute()
    admission = output.with_name(output.name + "-bootstrap-admission")
    need(prefix.resolve() == prefix and output.resolve() == output
         and admission.resolve() == admission, "canonical new output paths")
    need(not prefix.exists() and not output.exists() and not admission.exists(),
         "fresh prefix, original output and separate admission root")
    need(not prefix.is_relative_to(repository) and not output.is_relative_to(repository)
         and not admission.is_relative_to(repository), "outputs outside immutable reference source")
    admission.mkdir(parents=True, exist_ok=False)
    save(admission / "invocation.json", dict(argv=sys.argv, outer_python=str(Path(sys.executable).resolve()),
        original_installer=str(ORIGINAL), bootstrap=str(BOOTSTRAP), total_budget_seconds=BUDGET,
        preflight_only=args.preflight_only, global_parent_environment_modified=False))
    compressed = repository / "artifacts/current_runtime/typed_leaf_hole2894_v1/python3.12.xz"
    dependency = repository / "tools/strict_private_reference_v1/dependencies.py"
    paths = [Path(__file__).resolve(), ORIGINAL, compressed, dependency,
        repository / "compatibility/pytorch-oracle-lock.json",
        repository / "compatibility/pytorch-reference-requirements.txt", BOOTSTRAP.resolve(strict=True)]
    before = {str(path): pin(path) for path in paths}
    save(admission / "inputs-before.json", before)
    need(pin(ORIGINAL) == ORIGINAL_ID and pin(compressed) == PYTHON_XZ
         and pin(dependency)["sha256"] == DEPENDENCIES, "complete unchanged original producers and fixed capsule")
    prefix.parent.mkdir(parents=True, exist_ok=True)
    need(shutil.disk_usage(prefix.parent).free >= 6 * (1 << 30), "original six GiB reference installation floor")
    inherited = dict(os.environ)
    overrides = dict(PYTHONDONTWRITEBYTECODE="1", ATEN_CPU_CAPABILITY="avx2", OMP_NUM_THREADS="1",
        MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", PIP_NO_INPUT="1", PIP_DISABLE_PIP_VERSION_CHECK="1")
    inherited.update(overrides)
    sanitized = dict(inherited)
    removed_loader = sanitized.pop("LD_LIBRARY_PATH", None)
    save(admission / "child-environment-policy.json", dict(overrides=overrides,
        removed_variable="LD_LIBRARY_PATH", previous_value=removed_loader,
        applies_to_reference_bootstrap_and_installer_only=True,
        final_reference_import_uses_original_inherited_environment=True))
    report = dict(schema="heptatorch.fixed-python312.system-base.v1", status="RUNNING",
        original_installer=ORIGINAL_ID, reference_python=PYTHON, reference_wheel=WHEEL,
        processes=[], original_controller_executable_unchanged=True,
        original_environment_source_unchanged=True, original_installer_invoked=False,
        actual_ctypes_import_executed=False, actual_Torch_import_executed=False,
        numerical_population_qualified=False, full_private17467_environment_qualified=False,
        native_HIA_executed=False, full_pytorch_rewrite_complete=False)
    error = None
    try:
        probe_prefix = admission / "probe-prefix"
        row, _ = execute([str(BOOTSTRAP), "-I", "-B", "-m", "venv", "--copies", "--without-pip", str(probe_prefix)],
            admission / "processes/01-system-venv", sanitized, deadline, 300, "remove-child-LD_LIBRARY_PATH", True)
        report["processes"].append(row)
        python = probe_prefix / "bin/python3.12"
        need(python.is_file() and not python.is_symlink(), "fresh regular copied probe executable")
        decoder = lzma.LZMADecompressor()
        raw = decoder.decompress(compressed.read_bytes())
        need(decoder.eof and not decoder.unused_data
             and dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest()) == PYTHON,
             "complete fixed Python and XZ CRC/EOF")
        python.write_bytes(raw)
        python.chmod(0o755)
        need(pin(python) == PYTHON, "whole fixed probe executable")
        del raw
        cfg = probe_prefix / "pyvenv.cfg"
        save(admission / "probe-venv-config.json", dict(path=str(cfg), identity=pin(cfg), text=cfg.read_text()))
        probes = []
        for name, env, policy in (
            ("02-fixed-ctypes-sanitized", sanitized, "remove-child-LD_LIBRARY_PATH"),
            ("03-fixed-ctypes-inherited", inherited, "original-caller-loader-environment")):
            row, stdout = execute([str(python), "-I", "-B", "-c", PROBE, "ctypes"],
                admission / ("processes/" + name), env, deadline, 120, policy)
            report["processes"].append(row)
            probes.append(probe_admission(stdout, probe_prefix))
        need(probes[0] == probes[1], "same complete ctypes admission under both loader environments")
        report["actual_ctypes_import_executed"] = True
        save(admission / "ctypes-admission.json", probes[0])
        stdlib_inputs = {probes[0][name]["path"]: pin(probes[0][name]["path"])
                         for name in ("ctypes", "ctypes_extension")}
        save(admission / "stdlib-inputs-before.json", stdlib_inputs)
        if args.preflight_only:
            report["status"] = "PASS_ACTUAL_FIXED_PYTHON_CTYPES_PREFLIGHT_ONLY"
        else:
            report["original_installer_invoked"] = True
            row, _ = execute([str(BOOTSTRAP), "-I", "-S", "-B", str(ORIGINAL),
                "--repository", str(repository), "--prefix", str(prefix), "--output", str(output)],
                admission / "processes/04-complete-original-installer", sanitized,
                deadline, BUDGET, "remove-child-LD_LIBRARY_PATH")
            report["processes"].append(row)
            original_raw = (output / "report.json").read_bytes()
            original = json.loads(original_raw)
            need(original["status"] == "PASS_FRESH_FIXED_REFERENCE_ENVIRONMENT_AND_ACTUAL_IMPORT"
                 and original["actual_Torch_import_executed"] is True
                 and original["python_identity"] == PYTHON and original["wheel_identity"] == WHEEL
                 and Path(original["python"]) == prefix / "bin/python3.12",
                 "whole original fresh-environment acceptance and unchanged fixed identities")
            need(len(original["processes"]) == 7 and all(item["exit_code"] == 0
                 and item["stdout_EOF"] is True and item["stderr_EOF"] is True
                 and not item["timed_out"] for item in original["processes"]),
                 "all seven complete original installation processes")
            actual_python = prefix / "bin/python3.12"
            actual_cfg = prefix / "pyvenv.cfg"
            save(admission / "reference-venv-config.json",
                dict(path=str(actual_cfg), identity=pin(actual_cfg), text=actual_cfg.read_text()))
            row, stdout = execute([str(actual_python), "-I", "-B", "-c", PROBE, "torch"],
                admission / "processes/05-fixed-torch-inherited", inherited, deadline, 300,
                "original-caller-loader-environment")
            report["processes"].append(row)
            actual = probe_admission(stdout, prefix, torch=True)
            need(all(actual[name] == probes[0][name] for name in ("ctypes", "ctypes_extension")),
                 "the installed reference uses the actually preflighted complete standard-library bytes")
            save(admission / "final-reference-import.json", actual)
            need(pin(actual_python) == PYTHON and pin(Path(original["wheel"])) == WHEEL,
                 "entire actual installed fixed executable and original wheel after import")
            report.update(status="PASS_FRESH_FIXED_REFERENCE_FROM_SYSTEM_BASE_AND_INHERITED_IMPORT",
                actual_Torch_import_executed=True, actual_original_installation_processes=7,
                original_report=dict(path=str(output / "report.json"), bytes=len(original_raw),
                                     sha256=hashlib.sha256(original_raw).hexdigest()))
        need({name: pin(name) for name in stdlib_inputs} == stdlib_inputs,
             "whole actually loaded system standard-library inputs unchanged")
        save(admission / "stdlib-inputs-after.json", stdlib_inputs)
    except BaseException:
        error = traceback.format_exc()
        report.update(status="FAIL_FIXED_REFERENCE_SYSTEM_BASE_ATTEMPT_RETAINED", error=error)
    finally:
        after = {str(path): pin(path) for path in paths}
        save(admission / "inputs-after.json", after)
        if after != before:
            report.update(status="FAIL_FIXED_REFERENCE_INPUT_CHANGED", all_inputs_unchanged=False)
            error = error or "original inputs changed"
        else:
            report["all_inputs_unchanged"] = True
        report["elapsed_seconds"] = time.monotonic() - start
        report["preflight_only"] = args.preflight_only
        save(admission / "report.json", report)
        print(json.dumps({key: report[key] for key in ("status", "actual_ctypes_import_executed",
            "actual_Torch_import_executed", "native_HIA_executed", "numerical_population_qualified")}), flush=True)
    return 1 if error else 0

if __name__ == "__main__":
    raise SystemExit(main())
