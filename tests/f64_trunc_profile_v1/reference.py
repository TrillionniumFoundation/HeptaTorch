#!/usr/bin/env python3
"""Run an unchanged actual Torch collector under an explicit trunc profile."""
import argparse
import ctypes
import importlib.util
import json
import os
from pathlib import Path
import platform
import sys
import traceback

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("trunc_profile_reference_common", HERE / "common.py")
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)

EXPECTED_ENV = {
    "MKL_CBWR": "COMPATIBLE",
    "ATEN_CPU_CAPABILITY": "avx2",
    "OMP_NUM_THREADS": "1",
    "MKL_NUM_THREADS": "1",
    "OPENBLAS_NUM_THREADS": "1",
}


def execution_environment():
    prefixes = ("ATEN_", "MKL_", "OMP_", "OPENBLAS_", "KMP_")
    return {key: value for key, value in sorted(os.environ.items()) if key.startswith(prefixes)}


def mkl_mode(torch):
    """The pinned wheel links MKL into libtorch_cpu without public CNR getters."""
    library = Path(torch.__file__).resolve().parent / "lib/libtorch_cpu.so"
    handle = ctypes.CDLL(str(library), mode=os.RTLD_LOCAL | os.RTLD_NOLOAD)
    symbols = {name: hasattr(handle, name) for name in ("mkl_cbwr_get", "MKL_CBWR_Get")}
    c.need(not any(symbols.values()),
           "pinned MKL getter availability changed; admit and query its public ABI before claiming a mode")
    return dict(value=None, queried=False, public_getters=symbols,
                reason="Neither public CNR getter is exported by the loaded pinned Torch CPU library.",
                library_path=str(library), library_sha256=c.file_hash(library),
                environment_is_mode_measurement=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite", choices=tuple(c.SUITES), required=True)
    parser.add_argument("--profile", choices=[c.PROFILE], required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    c.need(sys.flags.isolated and sys.flags.dont_write_bytecode and __debug__,
           "isolated Python -I -B with assertions enabled")
    c.need("torch" not in sys.modules and not args.output.exists(), "fresh process and reference destination")
    old_sources = c.locked_sources()
    own_paths = [HERE / name for name in ("reference.py", "collect_reference.py", "common.py", "inputs-lock.json")]
    sources = dict(old_sources, **c.identities(own_paths))
    before_env = execution_environment()
    for name, value in EXPECTED_ENV.items():
        os.environ[name] = value
    os.environ.pop("MKL_ENABLE_INSTRUCTIONS", None)
    selected_env = execution_environment()
    collector_path = HERE.parent / c.SUITES[args.suite] / "reference.py"
    collector = c.module(collector_path, "trunc_profile_unchanged_actual_collector")
    original_argv = list(sys.argv)
    sys.argv = [str(collector_path), "--output", str(args.output)]
    try:
        collector.main()
        import torch
        c.need(all(os.environ.get(name) == value for name, value in EXPECTED_ENV.items())
               and "MKL_ENABLE_INSTRUCTIONS" not in os.environ, "selected execution environment unchanged")
        report = json.loads((args.output / "report.json").read_bytes())
        c.need(report["status"] == "PASS_ACTUAL_PINNED_TORCH_REFERENCE"
               and report["process_id"] == os.getpid(), "unchanged collector ran in this process")
        originals = {p.name: dict(bytes=p.stat().st_size, sha256=c.file_hash(p))
                     for p in sorted(args.output.iterdir()) if p.is_file()}
        cpu = Path("/proc/cpuinfo").read_bytes()
        maps = Path("/proc/self/maps").read_bytes()
        (args.output / "profile-cpuinfo.txt").write_bytes(cpu)
        (args.output / "profile-maps.txt").write_bytes(maps)
        first_cpu = dict(line.split(":", 1) for line in cpu.decode().split("\n\n")[0].splitlines() if ":" in line)
        cpu_summary = {key.strip(): value.strip() for key, value in first_cpu.items()
                       if key.strip() in ("vendor_id", "cpu family", "model", "model name", "stepping", "microcode", "flags")}
        mode = mkl_mode(torch)
        c.need(old_sources == c.locked_sources() and sources == dict(old_sources, **c.identities(own_paths)),
               "all inherited and wrapper producers unchanged")
        c.need(originals == {name: dict(bytes=(args.output / name).stat().st_size,
                                       sha256=c.file_hash(args.output / name)) for name in originals},
               "every unchanged collector output retained exactly")
        profile = dict(schema="heptatorch.f64-trunc-profile.reference.v1",
            status="PASS_EXPLICIT_PROFILE_REFERENCE", profile=args.profile, suite=args.suite,
            environment_before_selection=before_env, environment_selected_before_torch_import=selected_env,
            environment_after_collection=execution_environment(), actual_mkl_mode=mode,
            platform=dict(uname=list(platform.uname()), libc=list(platform.libc_ver())),
            cpu=cpu_summary, cpuinfo_sha256=c.sha(cpu), maps_sha256=c.sha(maps),
            torch_configuration=torch.__config__.show(), source_files=sources,
            unchanged_collector=str(collector_path.relative_to(c.ROOT)),
            unchanged_collector_sha256=c.file_hash(collector_path), original_outputs=originals,
            torch_version=report["torch_version"], torch_git=report["torch_git"],
            loaded_members=report["loaded_members_after"], cpu_capability=report["cpu_capability"],
            process_id=os.getpid(), original_argv=original_argv, torch_executed=True,
            numerical_oracle_rewritten=False, original_output_bytes_rewritten=False,
            universal_nan_bit_guarantee=False, full_pytorch_rewrite_complete=False)
        c.save(args.output / "profile.json", profile)
    except BaseException:
        args.output.mkdir(parents=True, exist_ok=True)
        c.save(args.output / "profile-failure.json", dict(profile=args.profile, suite=args.suite,
            traceback=traceback.format_exc(), environment=execution_environment()))
        raise
    finally:
        sys.argv = original_argv


if __name__ == "__main__":
    main()
