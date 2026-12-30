#!/usr/bin/env python3
"""Recreate the exact975 fixed plan using Python integers and original modules.

This is source/namespace verification only. No Torch or native process may run.
It does not bind or inherit any reference, machine, SOURCE, or native result.
"""
import argparse
import ast
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import resource
import signal
import stat
import sys
import time
import traceback

CONTROL_PINS = {
    "adapters.py": (8456, "0a0d2fa1481bcb1074c62a1b5e27fd59cdcbd12ef1c8759e18e100e2ef247b7e"),
    "fixtures.py": (5869, "d1d180040861cae2b71ed565c3d3da88d144c823513a54aea7bc20508df892b3"),
    "runtime_support.py": (4386, "f3102692ddafbb354f1fe7467270d8dba621e334ace0347a66a94ccd9b5f8d94"),
    "native_compare.py": (17640, "df74340680692ba3257a5242404f0aa484f2a0d844472a62984eb12b6c6a6db6"),
    "current_build.py": (5573, "6324378b9dbda73e8faa3b653cab59b0ee3b88e0852a9173b5afb45a6d93dfa0"),
    "NUMERIC_ACTUAL_ADMISSION.py": (19560, "8dedd359a83d51926dcaae4b12608d922cc1dbdb71c446444bb31ac02b810c65"),
    "CURRENT_NATIVE_AUTHORITY.py": (15940, "193e934146d775727adead00866503d836ff595768c609a56dd79811f035e168"),
    "additional_protocol_body.py": (3197, "f532ebf56e8fa07c879d2402dfb1d35084f9b0dc0c5cb5c93a094c70b24c1553"),
    "additional_resources_body.py": (2310, "8857d2b74801f0975753d41349215a7cd0769caca7b0f7c2db31485da49ad27b"),
    "COMPLETE_ROUTE_RELATIONS.json": (37023, "6efddba341ec3389f7bf1d18de1811c4690bd90d646a4005ab7b630b9b32d56d"),
    "PRODUCER_BINDING.json": (34043, "7014298eb5d31647d0f433240af16ae52718c51f1882ea330bf534300c0c390b"),
    "ORIGINAL_INPUTS.json": (13220, "e5593371a489b34135e630fdeb4a664a6fb1c9eb5fe889121b875421a08e4f9f"),
}
ORIGINAL_CASES = (2316706, "06ca765fff90375f3558c0c958a7431c2b43001814a51975eb48cb63a9ea924d")
ADDED_CASES = (355087, "c30c4ae736b942c55da74ae36fc6940394448fc8cc4135a93281a784d1b94af3")
LIMIT = 16777216

def need(value, message):
    if not value:
        raise ValueError(message)

def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def identity(s):
    return (s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns, s.st_uid, s.st_gid)

def read(path, expected=None):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path, "physical input path")
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC)
    try:
        before = os.fstat(fd)
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and before.st_size <= LIMIT,
             "bounded single-link regular file")
        chunks = []
        while True:
            block = os.read(fd, 65536)
            if not block:
                break
            chunks.append(block)
        raw = b"".join(chunks)
        need(identity(before) == identity(os.fstat(fd)) == identity(path.lstat())
             and len(raw) == before.st_size, "complete stable input")
        if expected is not None:
            need((len(raw), pin(raw)["sha256"]) == expected, "exact whole source or recipe input")
        return raw, identity(before)
    finally:
        os.close(fd)

def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value

def output(root, name, value):
    need("/" not in name and name not in ("", ".", ".."), "closed output filename")
    raw = value if isinstance(value, bytes) else enc(value)
    need(len(raw) <= LIMIT, "bounded complete output")
    path = root / name
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    need(read(path)[0] == raw, "whole output readback")
    return {"path": str(path), **pin(raw)}

def restrict(root):
    def inside(value):
        if isinstance(value, int):
            value = os.readlink("/proc/self/fd/" + str(value))
        path = Path(os.path.abspath(os.fsdecode(value)))
        need(path == root or root in path.parents, "source check can write only its fresh result directory")
    def audit(event, args):
        if event == "import" and (args[0] == "torch" or str(args[0]).startswith("torch.")):
            raise RuntimeError("source replay does not import Torch")
        if (event in ("subprocess.Popen", "os.system", "os.posix_spawn", "os.posix_spawnp")
                or event.startswith("os.exec") or event.startswith("socket.connect")):
            raise RuntimeError("source replay cannot launch a process or network connection")
        if event == "open":
            name, mode, flags = args
            if flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND):
                inside(name)
            elif isinstance(mode, str) and any(c in mode for c in "wax+"):
                inside(name)
        elif event in ("os.mkdir", "os.remove", "os.rmdir", "os.chmod", "os.utime", "os.truncate"):
            inside(args[0])
        elif event in ("os.rename", "os.link"):
            inside(args[0])
            inside(args[1])
        elif event == "os.symlink":
            raise RuntimeError("source replay does not create symlinks")
    sys.addaudithook(audit)

def alarm(signum, frame):
    raise TimeoutError("bounded975 namespace replay")

def verify(args, destination):
    repository = args.repository.resolve(strict=True)
    checkpoint = args.checkpoint.resolve(strict=True)
    need(repository.is_dir() and checkpoint.is_dir()
         and repository not in destination.parents and checkpoint not in destination.parents,
         "fresh outputs separate from both immutable input roots")
    watched = {}
    def take(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw, version = read(path, expected)
        watched[str(path)] = {"pin": pin(raw), "version": list(version)}
        return raw
    for name, expected in CONTROL_PINS.items():
        raw = take(checkpoint / name, expected)
        if name.endswith(".py"):
            tree = ast.parse(raw.decode("utf-8", "strict"), filename=str(checkpoint / name))
            compile(tree, str(checkpoint / name), "exec")
    manifest = json.loads(take(checkpoint / "ORIGINAL_INPUTS.json", CONTROL_PINS["ORIGINAL_INPUTS.json"]))
    need(type(manifest) is dict and len(manifest) == 85, "all85 complete source members")
    for name, expected in sorted(manifest.items()):
        rel = Path(name)
        need(not rel.is_absolute() and ".." not in rel.parts and rel.as_posix() == name,
             "closed original repository member")
        take(repository / rel, (expected["bytes"], expected["sha256"]))
    original_raw = take(args.original_cases, ORIGINAL_CASES)
    added_raw = take(args.additional_cases, ADDED_CASES)
    original_values = json.loads(original_raw)
    added_values = json.loads(added_raw)
    need(type(original_values) is list and len(original_values) == 731
         and type(added_values) is list and len(added_values) == 244,
         "complete fixed731 and244 input arrays")
    fixtures = module(checkpoint / "fixtures.py", "independent975_original_fixtures")
    strict = module(checkpoint / "adapters.py", "independent975_original_adapters")
    cases = fixtures.prepare(repository)
    need(cases.legacy == original_values and cases.added == added_values,
         "every frozen recipe, integer word, identity and order is equal")
    need(enc(cases.legacy) == original_raw and enc(cases.added) == added_raw,
         "complete original serialized case bytes are preserved with Python integers")
    combined = cases.cases()
    need(len(combined) == len({row["id"] for row in combined}) == 975
         and combined[:731] == original_values and combined[731:] == added_values,
         "no sampled, omitted, reordered, or duplicated case")
    scopes = strict.prepare(repository, cases, manifest)
    need(len(scopes.relations) == 4 and
         all(row["all_function_and_class_bodies_equal"] is True for row in scopes.relations),
         "every original numerical/Owner function body remains unchanged")
    aggregate = module(checkpoint / "native_compare.py", "independent975_original_aggregate")
    controls, control_proof = aggregate.derived_controls(scopes.original_controls, scopes, cases, strict)
    need(set(controls) == {"controls", "resources"} and
         set(control_proof) == {"additive_integer_protocol", "additive_allocation_failures"}
         and all(row["complete_inverse"] is True for row in control_proof.values()),
         "both full additional control functions restore their original bodies")
    def integer_counts(value):
        if type(value) is int:
            return (1, int(abs(value) > (1 << 53) - 1))
        if type(value) is list:
            items = value
        elif type(value) is dict:
            items = value.values()
        else:
            return (0, 0)
        total = large = 0
        for item in items:
            a, b = integer_counts(item)
            total += a
            large += b
        return total, large
    counts = integer_counts(combined)
    need(counts == integer_counts(original_values + added_values), "lossless full integer census")
    plan_row = output(destination, "FIXED_PLAN.json", cases.plan)
    relation_row = output(destination, "COMPLETE_NAMESPACE_RELATIONS.json", scopes.relations)
    controls_row = output(destination, "COMPLETE_CONTROL_REPLAY.json", control_proof)
    final_reads = []
    for name, before in sorted(watched.items()):
        current, version = read(Path(name), (before["pin"]["bytes"], before["pin"]["sha256"]))
        need(list(version) == before["version"], "complete input physical identity unchanged")
        final_reads.append({"path": name, **pin(current), "version": list(version)})
    need("torch" not in sys.modules, "Torch was not imported by source validation")
    return {"status": "PASS_COMPLETE975_SOURCE_AND_NAMESPACE_REPLAY_ONLY",
            "all_original_inputs": watched, "all_final_reads": final_reads,
            "source_files": 85, "checkpoint_files": len(CONTROL_PINS),
            "original_cases": 731, "original_calls": 731, "original_gradient_cases": 93,
            "additional_cases": 244, "additional_calls": 244, "total_cases": 975,
            "all_recipe_integer_values": counts[0], "integer_values_above_2pow53_minus1": counts[1],
            "fixed_plan": plan_row, "namespace_relations": relation_row,
            "complete_control_replay": controls_row,
            "all_whole_original_case_bytes_equal": True,
            "all_original_native_and_Owner_function_bodies_equal": True,
            "all_before_after_input_identities_equal": True,
            "Torch_executed": False, "native_executed": False,
            "reference_qualification": None, "native_qualification": None}

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--original-cases", type=Path, required=True)
    parser.add_argument("--additional-cases", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "isolated nonoptimized standard-library execution")
    destination = Path(os.path.abspath(args.output))
    need(destination.parent.resolve(strict=True) == destination.parent
         and not destination.exists() and not destination.is_symlink(),
         "fresh physical output, never overwrite an earlier result")
    resource.setrlimit(resource.RLIMIT_CPU, (15, 15))
    resource.setrlimit(resource.RLIMIT_AS, (268435456, 268435456))
    resource.setrlimit(resource.RLIMIT_FSIZE, (LIMIT, LIMIT))
    signal.signal(signal.SIGALRM, alarm)
    signal.alarm(30)
    destination.mkdir(mode=0o700, exist_ok=False)
    restrict(destination)
    started = time.monotonic()
    report = {"schema": "r54.logical-not.independent975-source-replay.v1",
              "status": "FAIL", "actual_argv": list(sys.orig_argv),
              "Python_version": sys.version, "actual_executable": sys.executable,
              "cpu_seconds": 15, "alarm_seconds": 30, "address_space_bytes": 268435456,
              "Torch_executed": False, "native_executed": False,
              "reference_qualification": None, "native_qualification": None}
    output(destination, "START.json", report)
    failure = None
    try:
        report.update(verify(args, destination))
    except BaseException:
        failure = traceback.format_exc()
        report["status"] = "FAIL"
        report["error"] = failure
    report["elapsed_seconds"] = time.monotonic() - started
    row = output(destination, "REPORT.json", report)
    print(json.dumps({"status": report["status"], "report": row,
                      "Torch_executed": False, "native_executed": False,
                      "reference_qualification": None, "native_qualification": None}, sort_keys=True),
          flush=True)
    if failure:
        print(failure, file=sys.stderr)
    return 1 if failure else 0

if __name__ == "__main__":
    raise SystemExit(main())
