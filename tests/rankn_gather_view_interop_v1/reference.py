#!/usr/bin/env python3
"""Run the full genuine-view population on the complete fixed private Torch."""
import argparse
import fcntl
import gzip
import importlib.util
import json
import os
from pathlib import Path
import platform
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gather_view_reference_common", HERE / "common.py")
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    c.need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode, "-I -B without -O")
    c.need(Path(sys.executable).resolve() == c.PYTHON and sys.version_info[:2] == (3, 12)
           and platform.python_implementation() == "CPython" and sys.platform == "linux"
           and platform.machine() == "x86_64", "exact private reference interpreter")
    args.output.mkdir(parents=True, exist_ok=False)
    lock, progress, completed = None, {}, 0
    start = time.monotonic()
    try:
        lock = c.LOCK.open("rb")
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        st = os.fstat(lock.fileno())
        lock_identity = dict(path=str(c.LOCK), device=st.st_dev, inode=st.st_ino, mode=st.st_mode,
                             flock="LOCK_EX|LOCK_NB", held_before_torch_import=True)
        sources = c.inventory()
        c.retain_sources(args.output / "producer", sources)
        c.save(args.output / "inputs.json", dict(sources=sources, argv=sys.argv, executable=sys.executable,
                                               lock=lock_identity, copied_manifest=c.file_identity(c.COPY_MANIFEST)))
        fixtures = c.load_path(HERE / "cases.py", "gather_view_reference_cases")
        collector = c.load_path(HERE / "reference_case.py", "gather_view_reference_calls")
        samples = fixtures.population()
        census = fixtures.census(samples)
        before = c.environment()
        c.save(args.output / "environment-before.json", before)
        for key in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
            os.environ[key] = "1"
        os.environ["ATEN_CPU_CAPABILITY"] = "avx2"
        import torch
        torch.set_num_threads(1)
        torch.set_num_interop_threads(1)
        c.need(str(torch.__version__) == "2.15.0+cpu" and
               torch.version.git_version == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e", "fixed upstream Torch build")
        init = c.PREFIX / "lib/python3.12/site-packages/torch/__init__.py"
        c.need(Path(torch.__file__).resolve() == init, "actual imported package inside fully verified private installation")
        lib = c.PREFIX / "lib/python3.12/site-packages/torch/lib/libtorch_cpu.so"
        before_maps = Path("/proc/self/maps").read_bytes()
        c.need(str(lib).encode() in before_maps, "actual fixed native Torch library mapping")
        (args.output / "maps-before.txt").write_bytes(before_maps)
        observations = args.output / "observations.jsonl.gz"
        with observations.open("xb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as stream:
            for number, sample in enumerate(samples):
                record = collector.collect_case(torch, c, fixtures, sample, progress)
                stream.write((json.dumps(record, sort_keys=True, separators=(",", ":")) + "\n").encode())
                completed = number + 1
                if completed % 32 == 0:
                    print(json.dumps(dict(stage="actual-Torch-view-gather", cases=completed)), flush=True)
        after = c.environment()
        c.save(args.output / "environment-after.json", after)
        c.need(before == after and sources == c.inventory(), "entire fixed installation and sources unchanged")
        end_lock = os.fstat(lock.fileno())
        c.need((st.st_dev, st.st_ino, st.st_mode) == (end_lock.st_dev, end_lock.st_ino, end_lock.st_mode),
               "same held private lock throughout collection")
        after_maps = Path("/proc/self/maps").read_bytes()
        c.need(str(lib).encode() in after_maps, "same actual Torch mapping remains")
        (args.output / "maps-after.txt").write_bytes(after_maps)
        report = dict(status="PASS_GENUINE_VIEW_GATHER_FIXED_TORCH", schema="heptatorch.gather-view-reference.v1",
                      census=census, cases=completed, gather_calls=4 * completed, fill_calls=6 * completed,
                      observations=c.file_identity(observations), source_files=sources, lock=lock_identity,
                      environment_before=c.file_identity(args.output / "environment-before.json"),
                      environment_after=c.file_identity(args.output / "environment-after.json"),
                      maps_before=c.file_identity(args.output / "maps-before.txt"),
                      maps_after=c.file_identity(args.output / "maps-after.txt"),
                      torch_version=str(torch.__version__), torch_git=torch.version.git_version,
                      executable=sys.executable, argv=sys.argv, process_id=os.getpid(), python_version=sys.version,
                      threads=torch.get_num_threads(), interop_threads=torch.get_num_interop_threads(),
                      cpu_capability=torch.backends.cpu.get_cpu_capability(), complete_fixed_population=True,
                      full_input_output_lifetime_observed=True, native_executed=False, torch_executed=True,
                      sharing_only_no_autograd=True, full_pytorch_rewrite_complete=False,
                      elapsed_seconds=time.monotonic() - start)
        c.need(completed == 1312 and report["threads"] == report["interop_threads"] == 1, "whole selected population")
        c.save(args.output / "report.json", report)
        print(json.dumps(dict(status=report["status"], cases=completed, gather_calls=report["gather_calls"],
                              fill_calls=report["fill_calls"], observations_sha256=report["observations"]["sha256"])), flush=True)
    except BaseException:
        c.save(args.output / "failure.json", dict(status="FAIL_GENUINE_VIEW_GATHER_REFERENCE", completed=completed,
                    progress=progress, traceback=traceback.format_exc()))
        raise
    finally:
        if lock is not None:
            lock.close()


if __name__ == "__main__":
    main()
