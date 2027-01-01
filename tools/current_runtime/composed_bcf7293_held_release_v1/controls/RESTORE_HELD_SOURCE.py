#!/usr/bin/env python3
"""Restore exact unified held-release complete113 and unchanged14 client; execute no archived program."""
import argparse
import hashlib
import json
import os
import resource
import signal
import stat
import time
from pathlib import Path, PurePosixPath

EXPECTED_DELTA = {"bytes":2481268,"sha256":"44ce85dabf542c33bc83184b816f4079caf2787613921d7eeed1cc03a9c803cc"}
WATCH = {}


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
            "git_blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()}


def dump(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def parse(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, "duplicate JSON key")
            result[key] = value
        return result
    def constant(value):
        raise ValueError("nonfinite JSON constant")
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=constant)


def identity(s):
    return (s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns)


def clean(path):
    path = Path(os.path.abspath(path))
    need(all(not p.is_symlink() for p in (path, *path.parents)), "ordinary input/output path")
    return path


def relative(root, name):
    need(isinstance(name, str) and name and "\\" not in name, "relative member name")
    p = PurePosixPath(name)
    need(not p.is_absolute() and str(p) == name and all(x not in (".", "..") for x in p.parts),
         "canonical relative member")
    return root.joinpath(*p.parts)


def read(path, expected, watch=True):
    path = clean(path)
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as stream:
        before = os.fstat(stream.fileno())
        need(stat.S_ISREG(before.st_mode) and before.st_size == expected["bytes"], "complete ordinary fixed input")
        raw = stream.read(expected["bytes"] + 1)
        need(len(raw) == expected["bytes"] and stream.read(1) == b"", "complete input EOF")
        need(identity(before) == identity(os.fstat(stream.fileno())) == identity(path.lstat()),
             "same input throughout whole read")
    observed = pin(raw)
    need(all(observed[k] == expected[k] for k in ("bytes", "sha256", "git_blob_sha") if k in expected),
         "complete input content identity")
    if watch:
        item = {"pin": observed, "physical": identity(before)}
        need(str(path) not in WATCH or WATCH[str(path)] == item, "unchanged repeated original input")
        WATCH[str(path)] = item
    return raw, stat.S_IMODE(before.st_mode)


def write(path, raw, mode):
    path = clean(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        need(stream.write(raw) == len(raw), "complete create-only file")
        stream.flush()
        os.fsync(stream.fileno())
    path.chmod(mode)
    need(read(path, pin(raw), watch=False) == (raw, mode), "complete output byte and mode inverse")


def census(root, expected):
    actual = set()
    for directory, dirs, names in os.walk(root, followlinks=False):
        need(all(not (Path(directory) / n).is_symlink() for n in dirs), "ordinary source directories")
        for name in names:
            p = Path(directory) / name
            need(stat.S_ISREG(p.lstat().st_mode), "ordinary source member")
            actual.add(p.relative_to(root).as_posix())
    need(actual == expected, "complete original member census")


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--parent", type=Path, required=True, help="complete fixed bcf7293 source result directory")
    parser.add_argument("--client-parent", type=Path, required=True, help="separately fixed unchanged public client context")
    parser.add_argument("--delta", type=Path, default=Path(__file__).with_name("COMPLETE113_DELTA.json"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    os.nice(max(0, 19 - os.getpriority(os.PRIO_PROCESS, 0)))
    resource.setrlimit(resource.RLIMIT_CPU, (60, 60))
    resource.setrlimit(resource.RLIMIT_AS, (536870912, 536870912))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    signal.signal(signal.SIGALRM, lambda *_: (_ for _ in ()).throw(TimeoutError("original90wall")))
    signal.alarm(90)
    cpu0, start = time.process_time(), time.monotonic()
    parent, output = clean(args.parent), clean(args.output)
    client_parent = clean(args.client_parent)
    need(client_parent.is_dir() and client_parent != output and client_parent not in output.parents
         and output not in client_parent.parents, "separate ordinary fixed client context")
    need(parent.is_dir() and not output.exists() and parent != output and parent not in output.parents
         and output not in parent.parents, "fresh disjoint source output")
    delta_raw, _ = read(args.delta, EXPECTED_DELTA)
    delta = parse(delta_raw)
    need(delta["schema"] == "heptatorch.composed-bcf7293-held-release.complete113.delta.v1",
         "exact complete113 delta schema")
    before = {x["path"]: x for x in delta["source_before"]}
    after = {x["path"]: x for x in delta["source_after"]}
    changes = {x["path"]: x for x in delta["changes"]}
    need(len(before) == len(after) == len(delta["source_before"]) == len(delta["source_after"]) == 113
         and before.keys() == after.keys() and len(changes) == len(delta["changes"]) == 5,
         "all113 before/after roles and five unique complete changes")
    client = {x["path"]: x for x in delta["unchanged_public_client"]}
    need(len(client) == len(delta["unchanged_public_client"]) == 15
         and "client/FILES.json" in client, "all14 public client files and full census")
    census(parent / "package", set(before))
    census(client_parent / "client", {p.removeprefix("client/") for p in client})
    output.mkdir(parents=True, exist_ok=False)
    report = {"schema": "heptatorch.composed-bcf7293-held-release.complete113.restore.v1",
              "status": "FAIL", "Python_source_gate_executed": False, "native_executed": False,
              "HIA_VM_executed": False, "Torch_executed": False,
              "original_physical_identity_inherited": False, "runtime_qualified": False,
              "client_context_execution_qualification_inherited": False,
              "full_pytorch_rewrite_complete": False}
    try:
        output_rows = []
        for name, old_pin in sorted(before.items()):
            raw, mode = read(relative(parent / "package", name), old_pin)
            original = raw
            if name in changes:
                change = changes[name]
                need(pin(raw) == change["before"], "whole change input")
                if change["kind"] == "replace_complete_function":
                    old_body, new_body = change["old_body"].encode(), change["new_body"].encode()
                    need(raw.count(old_body) == 1, "one full old function")
                    raw = raw.replace(old_body, new_body, 1)
                    need(raw.count(new_body) == 1 and raw.replace(new_body, old_body, 1) == original,
                         "whole function forward/inverse")
                else:
                    need(change["kind"] == "replace_complete_file" and original == change["before_text"].encode(),
                         "entire old file")
                    raw = change["after_text"].encode()
                need(pin(raw) == change["after"], "whole new source identity")
            else:
                need(old_pin == after[name], "all108 unchanged source identities")
            need(all(pin(raw)[k] == after[name][k] for k in ("bytes", "sha256", "git_blob_sha")), "complete output profile")
            write(relative(output / "package", name), raw, mode)
            output_rows.append({"path": "package/" + name, **pin(raw), "mode": mode})
        for name, expected in sorted(client.items()):
            raw, mode = read(relative(client_parent, name), expected)
            write(relative(output, name), raw, mode)
            output_rows.append({"path": name, **pin(raw), "mode": mode})
        entry = delta["entry"]
        old_entry, mode = read(parent / "ENTRY.py", entry["before"])
        need(old_entry == entry["before_text"].encode(), "entire parent entry")
        new_entry = entry["after_text"].encode()
        need(pin(new_entry) == entry["after"], "entire new entry identity")
        write(output / "ENTRY.py", new_entry, mode)
        output_rows.append({"path": "ENTRY.py", **pin(new_entry), "mode": mode})
        census(output / "package", set(after))
        census(output / "client", {p.removeprefix("client/") for p in client})
        for path, old in list(WATCH.items()):
            read(Path(path), old["pin"])
        for item in output_rows:
            raw, mode = read(relative(output, item["path"]), item, watch=False)
            need(mode == item["mode"], "final complete output mode")
        elapsed, cpu = time.monotonic() - start, time.process_time() - cpu0
        need(elapsed <= 90 and cpu <= 60, "original60CPU90wall restore budget")
        report.update(status="PASS_COMPLETE113_AND14_CLIENT_HELD_SOURCE_INVERSE",
                      delta=pin(delta_raw), source_files=113, unchanged_source_files=108,
                      changed_source_files=sorted(changes), public_client_files=14,
                      runtime=after["source82/tools/current_runtime/source/runtime.hepta"],
                      profile=after["PROFILE.json"], entry=entry["after"],
                      all_original_inputs_unchanged=True, complete_before_and_after_census=True,
                      all_output_bytes_and_modes_read=True, outputs=output_rows,
                      inputs=[{"path": name, **row} for name, row in WATCH.items()],
                      limits={"CPU_seconds": 60, "wall_seconds": 90, "AS_bytes": 536870912, "nice": 19},
                      child_CPU_seconds=cpu, wall_seconds=elapsed)
    except BaseException as error:
        report.update(error_type=type(error).__name__, error=str(error),
                      child_CPU_seconds=time.process_time() - cpu0, wall_seconds=time.monotonic() - start)
    finally:
        write(output / "RESTORE_REPORT.json", dump(report), 0o644)
        signal.alarm(0)
        print(json.dumps({"status": report["status"], "report": pin(dump(report))}, sort_keys=True), flush=True)
    return 0 if report["status"].startswith("PASS_") else 1


if __name__ == "__main__":
    raise SystemExit(main())
