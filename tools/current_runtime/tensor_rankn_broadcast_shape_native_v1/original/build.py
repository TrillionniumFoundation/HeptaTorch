#!/usr/bin/env python3
"""Compile the unchanged checked iterator and its real HIA memory helpers."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import stat
import struct
import subprocess
import sys
import time
import types


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT = Path("/home/qq/heptatorch-work/20261210-96be4b2d/is-set-to1317-draft-v1/source-v1/aggregate.hepta")
PARENT_SHA = "f7a9153ac3b0be12eae8c1b540a4ec02581ed69cbba4e7b66ccca32fd6c39a79"
ITERATOR_SHA = "04047061b832daac0ba0f048d0204bc2e14b5da23ed850de8acef011926b2aaa"
HARNESS_SHA = "aa32d7fac8f555d1521e217aa85d4550653f4a33866bb17b28d4b9e147bcc20b"
COMPILER_SHA = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKER_SHA = "761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e"
INSPECTOR_SHA = "71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"
SUPPORT = ("so_data_base", "so_uget", "object_address", "getw", "getr", "putw")


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "regular single-link input required: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns", "st_mode", "st_nlink")
    need(all(getattr(before, key) == getattr(after, key) for key in fields),
         "input changed: " + str(path))
    need(expected is None or sha(raw) == expected, "input digest differs: " + str(path))
    return raw


def json_bytes(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def compose(parent, iterator, harness):
    need(sha(parent) == PARENT_SHA, "exact complete 1317 parent required")
    need(sha(iterator) == ITERATOR_SHA, "exact checked iterator required")
    definitions = {match[1].decode(): match[0]
                   for match in re.finditer(rb"^fn (\w+)\(.*?^end\n", parent, re.M | re.S)}
    need(len(definitions) == 1317, "complete 1317 parent definitions required")
    bodies = {name: definitions[name] for name in SUPPORT}
    bodies["rankn_checked_broadcast_offset"] = iterator
    harness_bodies = list(re.finditer(rb"^fn (\w+)\(.*?^end\n", harness, re.M | re.S))
    need([match[1] for match in harness_bodies] == [b"step", b"close"]
         and b"".join(match[0] for match in harness_bodies) == harness,
         "complete native step and close required")
    bodies.update({match[1].decode(): match[0] for match in harness_bodies})
    for name, body in bodies.items():
        need(re.match(rb"fn " + name.encode() + rb"\(", body) is not None
             and body.endswith(b"\nend\n"), "complete named HIA body required: " + name)
        declarations = []
        for match in re.finditer(rb"^block \w+\((.*?)\)", body, re.M):
            declarations.extend(part.split(b":", 1)[0] for part in match[1].split(b",") if part)
        declarations.extend(re.findall(rb"^  (\w+):\w+ = ", body, re.M))
        need(len(declarations) == len(set(declarations)),
             "duplicate function-wide SSA declaration: " + name)
        calls = {value.decode() for value in re.findall(rb'\{"function":"(\w+)"\}', body)}
        need(calls <= bodies.keys(), "missing transitive HIA helper: " + name)
    source = (b"hia-asm.v1 hepta.hia.program.v8 rankn_broadcast_offset_native\nexports("
              + b",".join(name.encode() for name in bodies) + b")\n"
              + b"".join(bodies.values()))
    return source, {name: {"bytes": len(body), "sha256": sha(body)}
                    for name, body in bodies.items()}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compiler", type=Path)
    parser.add_argument("--linker", type=Path)
    parser.add_argument("--inspector", type=Path,
                        default=ROOT / "tools/stack_budget/inspect_stack.py")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args(argv)
    need(not sys.flags.optimize, "Python assertions must remain enabled")
    need(args.check_only or (args.compiler and args.linker), "native compiler and linker required")
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    bound = {}
    report = dict(schema="heptatorch.rankn-broadcast-offset-native-build.v1", status="STARTED",
                  processes=[], native_executed=False, Tensor_ABI_integrated=False,
                  full_pytorch_rewrite_complete=False)

    def bind(path, pin=None):
        path = Path(path).resolve()
        raw = read(path, pin)
        need(path not in bound or bound[path] == raw, "changed bound input")
        bound[path] = raw
        return raw

    def save():
        (out / "build.json").write_bytes(json_bytes(report))

    def run(tool, payload, label):
        (out / (label + ".input.bin")).write_bytes(payload)
        record = dict(name=label, input_bytes=len(payload), input_sha256=sha(payload),
                      stdout_EOF=False, stderr_EOF=False)
        report["processes"].append(record)
        save()
        started = time.monotonic()
        try:
            result = subprocess.run([str(tool)], input=payload, capture_output=True,
                                    cwd=out, env={"PATH": ""}, timeout=120)
        except subprocess.TimeoutExpired as error:
            (out / (label + ".stdout")).write_bytes(error.stdout or b"")
            (out / (label + ".stderr")).write_bytes(error.stderr or b"")
            record.update(timed_out=True, seconds=time.monotonic() - started)
            raise
        (out / (label + ".stdout")).write_bytes(result.stdout)
        (out / (label + ".stderr")).write_bytes(result.stderr)
        record.update(exit_code=result.returncode, stdout_EOF=True, stderr_EOF=True,
                      stdout_bytes=len(result.stdout), stdout_sha256=sha(result.stdout),
                      stderr_bytes=len(result.stderr), stderr_sha256=sha(result.stderr),
                      seconds=time.monotonic() - started)
        save()
        need(result.returncode == 0 and not result.stderr, "native tool refused: " + label)
        need(result.stdout[:6] == b"\x7fELF\x02\x01" and len(result.stdout) >= 64
             and struct.unpack_from("<H", result.stdout, 18)[0] == 62,
             "native tool did not emit x86-64 ELF: " + label)
        return result.stdout

    try:
        bind(Path(__file__).resolve())
        parent = bind(PARENT, PARENT_SHA)
        iterator = bind(HERE / "iterator.hepta", ITERATOR_SHA)
        harness = bind(HERE / "harness.hepta", HARNESS_SHA)
        source, bodies = compose(parent, iterator, harness)
        (out / "module.hepta").write_bytes(source)
        report.update(source_sha256=sha(source), source_bytes=len(source), bodies=bodies,
                      parent_source_sha256=PARENT_SHA, iterator_sha256=ITERATOR_SHA,
                      compiler_sha256=COMPILER_SHA, linker_sha256=LINKER_SHA)
        if args.check_only:
            report["status"] = "SOURCE_CHECKED_NATIVE_NOT_RUN"
        else:
            inspector_raw = bind(args.inspector, INSPECTOR_SHA)
            inspector = types.ModuleType("rankn_pinned_stack_inspector")
            exec(compile(inspector_raw, str(args.inspector), "exec"), inspector.__dict__)
            tool_dir = out / "toolchain"
            tool_dir.mkdir()
            snapshots = []
            for path, name, pin in ((args.compiler, "compiler", COMPILER_SHA),
                                    (args.linker, "linker", LINKER_SHA)):
                raw = bind(path, pin)
                destination = tool_dir / name
                destination.write_bytes(raw)
                destination.chmod(0o500)
                snapshots.append((destination, raw))
            obj = run(snapshots[0][0], source, "compile")
            need(len(obj) <= 1048576 and struct.unpack_from("<H", obj, 16)[0] == 1,
                 "invalid or oversized HIA relocatable object")
            (out / "iterator.o").write_bytes(obj)
            view = inspector.inspect(source, obj)
            budget = inspector.longest([view])
            need(budget["maximum_path_bytes"] <= 8384512, "native stack path exceeds reserve")
            report["stack"] = budget
            report["object_sha256"] = sha(obj)
            request = (b"HIACGS01" + struct.pack("<3Q", 1, 4, 0) + b"step"
                       + struct.pack("<Q", len(obj)) + obj)
            image = run(snapshots[1][0], request, "link")
            need(struct.unpack_from("<H", image, 16)[0] == 2 and len(image) <= 8388608,
                 "invalid or oversized HIA executable")
            executable = out / "rankn-broadcast-offset"
            executable.write_bytes(image)
            executable.chmod(0o500)
            for path, raw in snapshots:
                need(read(path) == raw, "native tool snapshot changed")
            report.update(status="PASS_NATIVE_BUILD_ONLY", native_sha256=sha(image),
                          native_bytes=len(image), native_basename=executable.name,
                          stack_inspector_sha256=INSPECTOR_SHA)
        for path, raw in bound.items():
            need(read(path) == raw, "bound input changed during build")
        report["inputs"] = {str(path): dict(bytes=len(raw), sha256=sha(raw))
                            for path, raw in bound.items()}
        report["all_inputs_unchanged"] = True
        save()
        print(json.dumps({key: report[key] for key in ("status", "source_sha256")}))
        return 0
    except Exception as error:
        report.update(status="FAIL", error_type=type(error).__name__, error=str(error))
        save()
        print(json.dumps(dict(status="FAIL", error=str(error))), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
