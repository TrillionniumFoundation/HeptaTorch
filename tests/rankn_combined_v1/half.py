#!/usr/bin/env python3
"""Run the unchanged Half arithmetic semantic and physical gates on combined1877.

Only the build-reader dependency is routed to the separately pinned combined
reader. Every original suite byte is fixed below. New executions retain the
adapter, production reader and original suite sources for physical replay.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import time
import traceback
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
STANDALONE = ROOT / "tests/rankn_half_arithmetic_v1"
SUITE_PINS = {
    "cases.py": "bcce9bac245173a4fd9a45f60256c499cd6dbeabc753d2b1f82a9c8945300e17",
    "check_build.py": "75f46bb8d7ee88c1df1dc4a5ab52921f059c4c696c5909c19286c8dcc955662b",
    "controls.py": "cbeb680d4e0aff4262065db2d3bf795fa0521082e3fc97912c140a4748171930",
    "native.py": "762a126ea345a40ab72d5e69e403897cc0f9a9604ac252fcffb97e7b177df5ac",
    "pin_reference.py": "fda07188760989456d3f323d2ff686c1f0da0dd13704ac77a10b55a86e43f10e",
    "private_inventory.py": "290d06277f4139a8da883596a1627ea4cc652517f3aba6978aa9dec431da0772",
    "private_inventory_controls.py": "e03f9d8e96df10f2030c139efc67ab1e82e5adb4b8b5506f2c49e3c201ebb8bf",
    "reference.py": "cabe8cfc9cc4138fa5c6f2141c7b9c0af976489ae8fe4119e7b562de04ebc108",
    "replay.py": "9c1fc2a9989d724c26b2ec0994aafef27c39981cd9a6457255df2faf2c152c91",
    "smoke.py": "cd23f43760c51d8977934a5a68025b74d025eaa536c1cc30c7e27c0e376cb5f7"
}
OPCODES = {5: 183, 6: 184}
ACTIONS = {1: "add", 2: "sub", 3: "mul", 4: "true_divide"}


def need(condition, message):
    if not condition:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path):
    path = Path(path).absolute()
    before = path.lstat()
    need(path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode),
         "ordinary canonical source or retained file")
    raw = path.read_bytes()
    after = path.lstat()
    identity = lambda value: (value.st_dev, value.st_ino, value.st_size,
                              value.st_mtime_ns, value.st_ctime_ns, value.st_mode)
    need(identity(before) == identity(after) and len(raw) == before.st_size,
         "complete stable file bytes")
    return raw


def document(path):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            need(key not in result, "unique retained JSON keys")
            result[key] = value
        return result
    def nonfinite(value):
        raise AssertionError("nonfinite retained JSON number: " + value)
    return json.loads(read(path), object_pairs_hook=unique, parse_constant=nonfinite)


def save(path, value):
    with path.open("x") as stream:
        stream.write(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def load(path, name, expected=None):
    raw = read(path)
    need(expected is None or sha(raw) == expected, "fixed complete loaded source")
    result = types.ModuleType(name)
    result.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), result.__dict__)
    return result


def frozen_suite():
    need({path.name for path in STANDALONE.glob("*.py")} == set(SUITE_PINS),
         "complete exact standalone Half arithmetic suite inventory")
    for name, digest in SUITE_PINS.items():
        need(sha(read(STANDALONE / name)) == digest,
             "unchanged original Half arithmetic suite: " + name)


def load_suite(name, binder):
    need(name in ("native", "controls", "replay"), "closed suite entry points")
    loaded = load(STANDALONE / (name + ".py"), "combined_half_" + name,
                  SUITE_PINS[name + ".py"])
    original_loader = loaded.module

    def routed(path, module_name):
        path = Path(path).resolve(strict=True)
        if path == STANDALONE / "check_build.py":
            need(sha(read(path)) == SUITE_PINS["check_build.py"],
                 "original standalone reader remains unchanged")
            return binder
        if path == STANDALONE / "native.py":
            return load_suite("native", binder)
        return original_loader(path, module_name)

    loaded.module = routed
    if name == "controls":
        loaded.native = load_suite("native", binder)
    if name == "native":
        need(loaded.fixtures.OPCODES == OPCODES and loaded.fixtures.ACTIONS == ACTIONS,
             "identical Half arithmetic routes and action domain on the combined image")
        loaded.s.pin_helpers()
    return loaded


def evidence_paths():
    paths = {HERE / "half.py", HERE / "check_build.py"}
    paths.update(STANDALONE / name for name in SUITE_PINS)
    paths.add(STANDALONE / "reference-manifest.json")
    production = ROOT / "tools/current_runtime/rankn_combined_v1"
    paths.update(production / name for name in ("check_build.py", "profile.json", "compose.py"))
    paths.update(ROOT / name for name in (
        "tests/rankn_float_arithmetic_v1/check_build.py",
        "tools/current_runtime/linker_input32_v1/portable.py"))
    return sorted(paths)


def retain_sources(output):
    inventory = {}
    for path in evidence_paths():
        raw = read(path)
        relative = str(path.relative_to(ROOT))
        target = output / "producer" / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.open("xb").write(raw)
        inventory[relative] = dict(bytes=len(raw), sha256=sha(raw))
    return inventory


def verify_sources(execution, inventory):
    need(set(inventory) == {str(path.relative_to(ROOT)) for path in evidence_paths()},
         "entire original adapter, suite and production reader source inventory")
    for relative, identity in inventory.items():
        current, retained = read(ROOT / relative), read(execution / "producer" / relative)
        need(current == retained and len(current) == identity["bytes"]
             and sha(current) == identity["sha256"],
             "unchanged complete adapter and original suite sources: " + relative)


def same_build(actual, original):
    need(set(actual) == set(original), "complete original combined build identity")
    need(all(actual[key] == value for key, value in original.items() if key != "report_path"),
         "same full combined source, profile, ELF and build receipt")


def native_main(native, args, output):
    arguments = [str(STANDALONE / "native.py"), "--binary", str(args.binary),
        "--build-report", str(args.build_report), "--reference", str(args.reference),
        "--output", str(output)]
    if args.limit is not None:
        arguments += ["--limit", str(args.limit)]
    previous = sys.argv
    try:
        sys.argv = arguments
        native.main()
    finally:
        sys.argv = previous


def execute(args, binder):
    bound = binder.bind_build(args.build_report, args.binary)
    frozen_suite()
    suite = load_suite("native" if args.command == "native" else "controls", binder)
    output = args.output
    output.mkdir(parents=True, exist_ok=False)
    inventory = retain_sources(output)
    inputs = dict(schema="heptatorch.rankn-combined.half-adapter-inputs.v1",
        kind=args.command, build=bound, sources=inventory, opcodes=OPCODES,
        actions=ACTIONS, original_standalone_suite_unchanged=True,
        producer_pid=os.getpid(), started_ns=time.time_ns(),
        limit=args.limit if args.command == "native" else None)
    save(output / "inputs.json", inputs)
    try:
        if args.command == "native":
            native_main(suite, args, output / "execution")
        else:
            suite.run(args.binary, args.build_report, output / "execution", args.reference)
        inner_raw = read(output / "execution/report.json")
        inner = document(output / "execution/report.json")
        need(inner["build"] == bound, "original full semantic gate used the combined build")
        verify_sources(output, inventory)
        need(binder.bind_build(args.build_report, args.binary) == bound,
             "entire combined build unchanged throughout semantic execution")
        status = "PASS_COMBINED_HALF_ARITHMETIC_CONTROLS"
        if args.command == "native":
            status = "PASS_COMBINED_HALF_ARITHMETIC_NATIVE" if args.limit is None else "PASS_COMBINED_HALF_ARITHMETIC_NATIVE_SMOKE"
        report = dict(schema="heptatorch.rankn-combined.half-adapter.v1", status=status,
            kind=args.command, build=bound, inner_report=dict(bytes=len(inner_raw), sha256=sha(inner_raw)),
            actual_torch_comparison=True, native_executed=True,
            torch_executed=False, full_pytorch_rewrite_complete=False,
            original_standalone_suite_unchanged=True, original_semantic_predicates_reused=True,
            original_results_inherited=False, adapter_inputs_sha256=sha(read(output / "inputs.json")),
            complete_fixed_population=args.command == "native" and args.limit is None)
        save(output / "report.json", report)
        return report
    except BaseException:
        save(output / "failure.json", dict(traceback=traceback.format_exc()))
        raise


def replay(args, binder):
    report = document(args.execution / "report.json")
    inputs = document(args.execution / "inputs.json")
    need(report["schema"] == "heptatorch.rankn-combined.half-adapter.v1"
         and report["kind"] == inputs["kind"] in ("native", "controls")
         and report["native_executed"] is True
         and report["original_results_inherited"] is False
         and report["original_semantic_predicates_reused"] is True
         and report["original_standalone_suite_unchanged"] is True
         and report["full_pytorch_rewrite_complete"] is False,
         "original finite combined-image execution")
    need(sha(read(args.execution / "inputs.json")) == report["adapter_inputs_sha256"],
         "entire original adapter input record")
    bound = binder.bind_build(args.build_report, args.build_report.parent / "heptatorch")
    need(report["build"] == inputs["build"], "one original selected combined build")
    same_build(bound, inputs["build"])
    frozen_suite()
    verify_sources(args.execution, inputs["sources"])
    inner_raw = read(args.execution / "execution/report.json")
    need(len(inner_raw) == report["inner_report"]["bytes"]
         and sha(inner_raw) == report["inner_report"]["sha256"], "entire original semantic report")
    if report["kind"] == "native":
        suite = load_suite("replay", binder)
        result = suite.verify(args.execution / "execution", args.build_report, args.reference)
        expected = "PASS_COMBINED_HALF_ARITHMETIC_NATIVE" if inputs["limit"] is None else "PASS_COMBINED_HALF_ARITHMETIC_NATIVE_SMOKE"
        need(report["actual_torch_comparison"] is True and report["status"] == expected,
             "original complete or smoke Torch comparison scope")
    else:
        suite = load_suite("controls", binder)
        result = suite.replay(args.execution / "execution", args.build_report, args.reference)
        need(report["status"] == "PASS_COMBINED_HALF_ARITHMETIC_CONTROLS"
             and report["actual_torch_comparison"] is True, "original complete control scope")
    verify_sources(args.execution, inputs["sources"])
    return dict(schema="heptatorch.rankn-combined.half-replay.v1",
        status="PASS_COMBINED_HALF_ARITHMETIC_PHYSICAL_REPLAY", kind=report["kind"], build=bound,
        original_replay=result, original_semantic_predicates_reused=True,
        original_standalone_suite_unchanged=True, native_executed=False, torch_executed=False,
        full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("native", "controls"):
        child = commands.add_parser(name)
        for argument in ("binary", "build-report", "output"):
            child.add_argument("--" + argument, type=Path, required=True)
        child.add_argument("--reference", type=Path, required=True)
        if name == "native":
            child.add_argument("--limit", type=int)
    child = commands.add_parser("replay")
    for argument in ("execution", "build-report", "output"):
        child.add_argument("--" + argument, type=Path, required=True)
    child.add_argument("--reference", type=Path)
    child = commands.add_parser("cold-pair")
    for argument in ("first", "second", "output"):
        child.add_argument("--" + argument, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode,
         "isolated Python with assertions and no bytecode writes")
    for key, value in vars(args).items():
        if isinstance(value, Path):
            setattr(args, key, value.resolve())
    binder = load(HERE / "check_build.py", "combined_half_explicit_build_binding")
    if args.command in ("native", "controls"):
        result = execute(args, binder)
    else:
        result = replay(args, binder) if args.command == "replay" else binder.check_cold_pair(args.first, args.second)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        save(args.output, result)
    print(json.dumps({key: result[key] for key in ("status", "native_executed", "torch_executed", "full_pytorch_rewrite_complete") if key in result}, sort_keys=True))


if __name__ == "__main__":
    main()
