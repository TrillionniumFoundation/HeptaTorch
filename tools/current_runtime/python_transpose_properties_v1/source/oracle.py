"""One fixed ordinary Torch reference; no native or historical qualification entry."""
import fcntl
import hashlib
import io
import json
import os
import pathlib
import platform
import stat
import sys
import tarfile
import time

K = pathlib.Path(__file__).resolve().parents[1]
OUT = K / "actual-v1"
EXPECTED = {
    "python": (32185208, "56806810ad6a207b93255214d1670999f117a6f1f402f1210f728c1093dc3574"),
    "torch_module": (133486, "7ed81103f3d256de131b886e67be458b3205784e3b4af9c495041282391e19db"),
    "torch_extension": (10721, "b09d26e7781dffdf26001f7f89d85fc1e7866c9d241cde7ecc5277e11950d6e0"),
}
def put(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")
def identity(path):
    path = pathlib.Path(path).resolve(strict=True)
    a = path.stat()
    raw = path.read_bytes()
    b = path.stat()
    def physical(s):
        return {name: getattr(s, name) for name in
                ("st_dev", "st_ino", "st_nlink", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")}
    assert physical(a) == physical(b)
    return {"path": str(path), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
            "physical": physical(b)}
def main():
    OUT.mkdir(parents=True, exist_ok=False)
    lock_path = "/var/tmp/HeptaTorch-torch215-finite-oracle-v1.lock"
    descriptor = os.open(lock_path, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600)
    fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
    assert stat.S_ISREG(os.fstat(descriptor).st_mode)
    started = time.monotonic()
    try:
        import torch
        torch.set_num_threads(1)
        paths = {"python": pathlib.Path(sys.executable).resolve(),
                 "torch_module": pathlib.Path(torch.__file__).resolve(),
                 "torch_extension": pathlib.Path(torch._C.__file__).resolve()}
        before = {name: identity(path) for name, path in paths.items()}
        for name, (size, sha) in EXPECTED.items():
            assert (before[name]["bytes"], before[name]["sha256"]) == (size, sha), name
        assert torch.__version__ == "2.15.0+cpu"
        assert torch.version.git_version == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
        environment = {"python_executable": sys.executable, "python_version": sys.version,
                       "sys_prefix": sys.prefix, "sys_base_prefix": sys.base_prefix,
                       "torch_version": torch.__version__, "torch_git": torch.version.git_version,
                       "torch_module_path": torch.__file__, "torch_extension_path": torch._C.__file__,
                       "torch_configuration": torch.__config__.show(),
                       "cpu_capability": torch.backends.cpu.get_cpu_capability(),
                       "torch_num_threads": torch.get_num_threads(), "platform": platform.platform(),
                       "uname": list(platform.uname()), "requested_environment": {key: os.environ.get(key) for key in ("PYTHONHASHSEED", "OMP_NUM_THREADS", "MKL_NUM_THREADS")},
                       "input_pins": before, "lock": lock_path, "exclusive_nonblocking": True}
        put(OUT / "environment.json", environment)
        inputs = sorted((K / "source").glob("*.py")) + [K / "source" / "frozen-plan.json"]
        source_before = {str(path.relative_to(K)): identity(path) for path in inputs}
        put(OUT / "inputs-before.json", source_before)
        plan = json.loads((K / "source" / "frozen-plan.json").read_text())
        assert len(plan["cases"]) == 84 and len({row["id"] for row in plan["cases"]}) == 84
        scope = {"__name__": "heptatorch_transpose_moves_frozen_observer"}
        exec(compile((K / "source" / "observer.py").read_bytes(), str(K / "source" / "observer.py"), "exec"), scope)
        results = []
        for case in plan["cases"]:
            observation = scope["observe"](torch, None, case)
            put(OUT / "cases" / case["id"] / "observation.json", observation)
            results.append(observation)
        after = {name: identity(path) for name, path in paths.items()}
        source_after = {str(path.relative_to(K)): identity(path) for path in inputs}
        assert after == before and source_after == source_before
        put(OUT / "inputs-after.json", source_after)
        put(OUT / "environment-after.json", after)
        put(OUT / "case-results.json", results)
        returned = sum(row["semantic"].get("operation", {}).get("status") == "RETURNED" for row in results)
        raised = sum(row["semantic"].get("operation", {}).get("status") == "RAISED" for row in results)
        failures = [row["case_id"] for row in results if "body_failure" in row["semantic"]]
        report = {"status": "CAPTURED_FIXED_ORDINARY_TRANSPOSE84", "cases": len(results),
                  "operation_returned": returned, "operation_raised": raised,
                  "body_failure_cases": failures, "elapsed_seconds": time.monotonic() - started,
                  "all_input_bytes_and_physical_unchanged": True, "native_executed": False,
                  "source33": False, "original35": False, "default_changed": False}
        put(OUT / "report.json", report)
    finally:
        fcntl.flock(descriptor, fcntl.LOCK_UN)
        os.close(descriptor)
    source_paths = sorted(path for path in K.rglob("*") if path.is_file())
    rows = [{"relative": str(path.relative_to(K)), **identity(path)} for path in source_paths]
    put(K / "archive-index.json", {"files": rows, "oracle_lock_released": True})
    source_paths.append(K / "archive-index.json")
    archive = K / "complete-originals.tar.xz"
    with tarfile.open(archive, "w:xz", preset=1) as target:
        for path in source_paths:
            target.add(path, arcname=str(path.relative_to(K)), recursive=False)
    with tarfile.open(archive, "r:xz") as source:
        members = source.getmembers()
        assert len(members) == len(source_paths)
        for member, path in zip(members, source_paths):
            raw = source.extractfile(member).read()
            assert raw == path.read_bytes()
            assert member.mode == stat.S_IMODE(path.stat().st_mode)
    for row in rows:
        assert identity(K / row["relative"]) == {k: v for k, v in row.items() if k != "relative"}
    print(json.dumps({"report": report, "archive": identity(archive),
                      "original_files": len(source_paths), "archive_full_readback": True,
                      "oracle_lock_released": True}, sort_keys=True))
if __name__ == "__main__":
    main()
