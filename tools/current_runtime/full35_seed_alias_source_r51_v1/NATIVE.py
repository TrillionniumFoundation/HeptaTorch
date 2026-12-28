#!/usr/bin/env python3
"""Run one unchanged, pinned controller against one explicitly pinned native image."""
import argparse
import hashlib
import json
import os
import platform
import resource
import signal
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).absolute().parent
REPO = HERE.parents[2]
COUNTS = dict(numeric160=160, live160=160, alias40=40, real24=24,
              copy53=53, guards39=39, owner104=104)
CONTROLLERS = {
    "numeric160": ("run.py", 10310, "9d20b58e763487d6aac34410f436a5f607a166fe19c4a809f4f80fa49a9fe979"),
    "live160": ("run_live.py", 11217, "32950b8fb58dd838d8612b4f0027e12faed31976a80e50114901791674635bd6"),
    "alias40": ("alias_live.py", 3136, "f9efb47b64a14ab8fc5a705f6d9e4165740b3ce3f6873400e15b8e2d96347329"),
    "real24": ("real_live.py", 3549, "95ff56ff558638e9fbd164afa9159a78065e324d1b54846fa6c17f571cbc79e6"),
    "copy53": ("tests/gradient_copy_r50/run.py", 10178, "d151717a984e773f1c9dde936a191a014ea01e03d03d25433a70299a6ac65d09"),
    "guards39": ("tools/current_runtime/canonical_copy_r50/guards.py", 11538, "addb8168fc3e2b4fa7ee3d14992b9942cbdacef7ac5b8350b582263a4ab48857"),
    "owner104": ("tools/current_runtime/cast_live_owner_r51_v1/probe_native.py", 9859, "89d5f98b4fd8eb8d1eccd9a9b8a3b9109a827a2ae5840743d50a29773fcf49f2"),
}
REFERENCES = {
    "numeric160": (488466, "1ad2b7c3a559be5be4a8a4358d0ef56894456fa2a9770f3ea2ff246b23aa1709"),
    "live160": (488466, "6659e51e3f6d6eb780361c44ab55443fd4b5980eaabca45758b0e1d39970eabf"),
    "alias40": (158885, "de43f1cc0b493642611e50d7db8d27774ed5ee67fc14461abc91d9b58885e2ac"),
    "real24": (83551, "c4bad5e8cf3725b12bca5e4e5317ac7734b385ce2cea12ebf989d386befbdfe4"),
}


def pin(path):
    raw = path.read_bytes()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def limits():
    resource.setrlimit(resource.RLIMIT_AS, (2147483648, 2147483648))


def main():
    assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite", required=True, choices=tuple(COUNTS))
    parser.add_argument("--role", required=True, choices=("matching", "canonical"))
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--binary-sha256", required=True)
    parser.add_argument("--assembly", type=Path, required=True)
    parser.add_argument("--assembly-index-sha256", required=True)
    parser.add_argument("--controller-root", type=Path)
    parser.add_argument("--reference", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    assert not args.output.exists()
    binary_pin = pin(args.binary)
    assert binary_pin["sha256"] == args.binary_sha256
    index_path = args.assembly / "ASSEMBLY_INDEX.json"
    index_pin = pin(index_path)
    assert index_pin["sha256"] == args.assembly_index_sha256
    expected_files = json.loads(index_path.read_bytes())["files"]
    assert len(expected_files) == 110

    def actual_files():
        observed = {}
        for name in expected_files:
            assert not Path(name).is_absolute() and ".." not in Path(name).parts
            observed[name] = pin(args.assembly / name)
        return observed

    assert actual_files() == expected_files
    client = args.assembly / ("client14" if args.role == "matching" else "canonical-client14")
    name, size, digest = CONTROLLERS[args.suite]
    is_torch_reference = args.suite in REFERENCES
    assert args.controller_root is not None or not is_torch_reference
    entry = (args.controller_root if is_torch_reference else REPO) / name
    controller_pin = pin(entry)
    assert controller_pin == dict(bytes=size, sha256=digest)
    if args.suite in ("alias40", "real24"):
        shared = pin(args.controller_root / "run_live.py")
        assert shared == dict(bytes=CONTROLLERS["live160"][1], sha256=CONTROLLERS["live160"][2])
        controller_pin["shared_runner"] = shared
    reference_pin = None
    if is_torch_reference:
        assert args.reference is not None
        reference_pin = pin(args.reference)
        assert reference_pin == dict(zip(("bytes", "sha256"), REFERENCES[args.suite]))
        reference = json.loads(args.reference.read_bytes())
        assert reference["controller"] == controller_pin
        assert reference["engine"] == "torch" and reference["failed"] == 0
        assert reference["passed"] == COUNTS[args.suite]
    elif args.suite == "guards39" and args.role == "canonical":
        assert args.reference is not None
        reference_pin = pin(args.reference)
        reference = json.loads(args.reference.read_bytes())
        assert reference["controller"] == controller_pin and reference["binary"] == binary_pin
        assert reference["passed"] == 39 and reference["failed"] == 0
    else:
        assert args.reference is None
    args.output.mkdir(parents=True)
    observed = args.output / "observed"
    command = [sys.executable, "-I", "-S", "-B", str(entry),
               "--client", str(client), "--output", str(observed)]
    if args.suite == "owner104":
        command += ["--native", str(args.binary), "--native-sha256", args.binary_sha256]
    else:
        command += ["--binary", str(args.binary)]
    if is_torch_reference:
        command += ["--engine", "native", "--compare", str(args.reference)]
    elif args.reference is not None:
        command += ["--reference", str(args.reference)]
    stdout, stderr = args.output / "stdout", args.output / "stderr"
    started_ns, started_mono = time.time_ns(), time.monotonic()
    timed_out = False
    with stdout.open("xb") as out, stderr.open("xb") as err:
        child = subprocess.Popen(command, cwd=REPO, stdout=out, stderr=err,
                                 preexec_fn=limits, start_new_session=True)
        try:
            code = child.wait(timeout=180)
        except subprocess.TimeoutExpired:
            timed_out = True
            os.killpg(child.pid, signal.SIGKILL)
            code = child.wait()
    finished_ns, elapsed = time.time_ns(), time.monotonic() - started_mono
    result_path = observed / ("REPORT.json" if args.suite == "owner104" else "RESULT.json")
    result = json.loads(result_path.read_bytes()) if result_path.exists() else None
    summary = None
    if result is not None:
        passed = result.get("passed", result.get("counts", {}).get("passed"))
        failed = result.get("failed", COUNTS[args.suite] - passed)
        reported_identity = result.get("binary", result.get("native_identity"))
        identity = {key: reported_identity[key] for key in ("bytes", "sha256")}
        if "path" in reported_identity:
            assert Path(reported_identity["path"]).resolve() == args.binary.resolve()
        summary = dict(status=result["status"], passed=passed, failed=failed,
                       cases=len(result["cases"]), report=pin(result_path), native=identity,
                       reported_native=reported_identity,
                       live_audits=sum(len(row.get("native_live_audits", row.get("checkpoints", row.get("audits", []))))
                                       for row in result["cases"]),
                       all_case_status_pass=all(row["status"] == "PASS" for row in result["cases"]),
                       no_differences=all(not row.get("differences") for row in result["cases"]))
    unchanged = actual_files() == expected_files and pin(args.binary) == binary_pin
    if args.reference is not None:
        unchanged = unchanged and pin(args.reference) == reference_pin
    controller_after = pin(entry)
    unchanged = unchanged and controller_after == dict(bytes=size, sha256=digest)
    if args.suite in ("alias40", "real24"):
        unchanged = unchanged and pin(args.controller_root / "run_live.py") == controller_pin["shared_runner"]
    passed = (code == 0 and not timed_out and unchanged and summary is not None and
              summary["passed"] == summary["cases"] == COUNTS[args.suite] and
              summary["failed"] == 0 and summary["native"] == binary_pin and
              summary["all_case_status_pass"] and summary["no_differences"])
    report = dict(schema="heptatorch.full35-seed-alias.native-process.v1",
                  status="PASS" if passed else "FAIL", suite=args.suite, role=args.role,
                  command=command, hostname=platform.node(), runner=pin(Path(__file__)),
                  binary=binary_pin, assembly_index=index_pin, controller=controller_pin,
                  reference=reference_pin, inputs_unchanged_after=unchanged,
                  started_time_ns=started_ns, finished_time_ns=finished_ns, elapsed_seconds=elapsed,
                  exit_code=code, timed_out=timed_out, wall_limit_seconds=180,
                  rlimit_as_bytes=2147483648, stdout=pin(stdout), stderr=pin(stderr), result=summary,
                  native_executed=True, fresh_torch_executed=False,
                  host_identity_inherited=False, cgroup_identity_inherited=False,
                  full_PyTorch_qualified=False)
    (args.output / "PROCESS.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps(dict(status=report["status"], suite=args.suite, role=args.role,
                          exit_code=code, elapsed_seconds=elapsed, result=summary), sort_keys=True))
    raise SystemExit(0 if passed else 1)


if __name__ == "__main__":
    main()
