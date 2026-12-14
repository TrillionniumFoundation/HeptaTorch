#!/usr/bin/env python3
"""Execute the entire frozen four-family float suite on combined1877.

The original case, reference, layout, Owner, rollback and replay predicates are
loaded byte-for-byte. Only their explicit cold-build reader dependency selects
the separately pinned combined image. Outer reports identify the new image;
legacy inner status labels are retained as original checker output.
"""
import argparse
import hashlib
import json
from pathlib import Path
import stat
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / "tests/rankn_float_arithmetic_v1"
FROZEN_SHA256 = "34477da753bfc57f64331e7697184ac20c264bf7b7e7e5a1f83b7a0292504a01"


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path, expected=None):
    path = Path(path).absolute()
    before = path.lstat()
    need(path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode),
         "ordinary canonical retained source: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    identity = lambda value: (value.st_dev, value.st_ino, value.st_mode, value.st_size,
                              value.st_mtime_ns, value.st_ctime_ns)
    need(identity(before) == identity(after) and len(raw) == before.st_size,
         "entire stable source bytes: " + str(path))
    need(expected is None or sha(raw) == expected, "complete fixed source bytes: " + str(path))
    return raw


def document(raw):
    def unique(items):
        value = {}
        for key, item in items:
            need(key not in value, "unique JSON key: " + key)
            value[key] = item
        return value
    def nonfinite(value):
        raise AssertionError("nonfinite JSON number: " + value)
    return json.loads(raw, object_pairs_hook=unique, parse_constant=nonfinite)


def save(path, value):
    with path.open("x") as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")


def load(path, name, expected):
    raw = read(path, expected)
    value = types.ModuleType(name)
    value.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), value.__dict__)
    return value


def frozen():
    value = document(read(HERE / "frozen.json", FROZEN_SHA256))
    need(value["schema"] == "heptatorch.rankn-combined-float.frozen-sources.v1"
         and value["functions"] == 1877 and value["units"] == 34,
         "fixed combined float adapter contract")
    need({str(path.relative_to(ROOT)) for path in ORIGINAL.glob("*.py")}
         == set(value["original_suite_files"]), "entire original arithmetic suite file inventory")
    for relative, digest in value["complete_source_inventory"].items():
        read(ROOT / relative, digest)
    return value


def binding(fixed):
    path = ROOT / fixed["production_reader"]
    production = load(path, "combined_float_production_reader", fixed["production_reader_sha256"])
    need(production.PROFILE_SHA256 == fixed["profile_sha256"],
         "explicit fixed combined profile identity")
    reader = production.reader(ROOT)
    need(reader.PRODUCTION == path.parent and reader.PROFILE_SHA256 == fixed["profile_sha256"]
         and reader.LIMITS["link_bytes"] == 33554432,
         "original complete byte predicates with explicit combined image and linker")
    return reader


def suite(name, reader, fixed):
    need(name in ("qualify", "controls", "compare_reference"), "closed original suite entry points")
    path = ORIGINAL / (name + ".py")
    value = load(path, "combined_float_original_" + name,
                 fixed["original_suite_files"][str(path.relative_to(ROOT))])
    original_loader = value.module

    def routed(path, module_name):
        path = Path(path).resolve(strict=True)
        if path == ORIGINAL / "check_build.py":
            read(path, fixed["original_suite_files"][str(path.relative_to(ROOT))])
            return reader
        if path == ORIGINAL / "qualify.py":
            return suite("qualify", reader, fixed)
        return original_loader(path, module_name)

    value.module = routed
    if name == "controls":
        value.q = suite("qualify", reader, fixed)
    if name == "qualify":
        need(value.PROFILES == fixed["families"], "entire four-family original recipe census")
    return value


def evidence_paths(fixed):
    paths = {HERE / "suite.py", HERE / "frozen.json"}
    paths.update(ROOT / relative for relative in fixed["original_suite_files"])
    production = ROOT / "tools/current_runtime/rankn_combined_v1"
    profile = document(read(production / "profile.json", fixed["profile_sha256"]))
    paths.update(production / name for name in ("check_build.py", "profile.json", "compose.py"))
    paths.update(production / relative for relative in profile["hia_sources"])
    paths.update(ROOT / relative for relative in (
        "tools/current_runtime/linker_input32_v1/portable.py",
        "tools/stack_budget/inspect_stack.py"))
    return sorted(paths)


def retain_sources(output, fixed):
    inventory = {}
    for path in evidence_paths(fixed):
        raw = read(path)
        relative = str(path.relative_to(ROOT))
        target = output / "producer" / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.open("xb").write(raw)
        inventory[relative] = dict(bytes=len(raw), sha256=sha(raw))
    return inventory


def verify_sources(output, inventory, fixed):
    need(set(inventory) == {str(path.relative_to(ROOT)) for path in evidence_paths(fixed)},
         "entire adapter, original suite and combined profile source inventory")
    for relative, identity in inventory.items():
        current = read(ROOT / relative, identity["sha256"])
        retained = read(output / "producer" / relative, identity["sha256"])
        need(current == retained and len(current) == identity["bytes"],
             "complete unchanged adapter/source originals")


def check_bound(bound, fixed):
    need(bound["functions"] == 1877 and bound["objects"] == 34
         and bound["source_sha256"] == fixed["source_sha256"]
         and bound["native_sha256"] == fixed["native_sha256"]
         and bound["profile_sha256"] == fixed["profile_sha256"],
         "only the complete fixed combined1877 native build")
    return bound


def same_build(current, original):
    need(set(current) == set(original)
         and all(current[key] == value for key, value in original.items() if key != "report_path"),
         "same entire source/profile/ELF/toolchain/build receipt")


def execute(args, fixed, reader):
    bound = check_bound(reader.bind_build(args.build_report, args.binary), fixed)
    output = args.output
    output.mkdir(parents=True, exist_ok=False)
    sources = retain_sources(output, fixed)
    family = args.family if args.command == "native" else None
    inputs = dict(schema="heptatorch.rankn-combined-float.inputs.v1",
                  kind=args.command, family=family, build=bound, sources=sources,
                  full_frozen_family=True, original_results_inherited=False)
    save(output / "inputs.json", inputs)
    try:
        original = suite("qualify" if family else "controls", reader, fixed)
        inner = (original.run(family, args.binary, args.build_report, output / "execution")
                 if family else original.run(args.binary, args.build_report, output / "execution"))
        need(inner["build"] == bound, "original complete gate selected actual combined build")
        if family:
            p = fixed["families"][family]
            need(inner["cases"] == p["cases"] and inner["calls"] == p["cases"] * p["operations"]
                 and inner["frames"] == p["frames"] and inner["owner_observations"] == p["owners"],
                 "whole unchanged family, operation, frame and Owner census")
        verify_sources(output, sources, fixed)
        need(frozen() == fixed and reader.bind_build(args.build_report, args.binary) == bound,
             "complete original suite and actual combined build remain unchanged")
        inner_raw = read(output / "execution/report.json")
        report = dict(
            schema="heptatorch.rankn-combined-float.execution.v1",
            status="PASS_COMBINED1877_FLOAT_" + (family.upper() if family else "CONTROLS"),
            kind=args.command, family=family, build=bound,
            inputs_sha256=sha(read(output / "inputs.json")),
            original_report=dict(bytes=len(inner_raw), sha256=sha(inner_raw)),
            original_checker_status=inner["status"], legacy_inner_image_label_retained=True,
            original_semantic_predicates_reused=True, original_suite_source_unchanged=True,
            original_results_inherited=False, native_executed=True, torch_executed=False,
            actual_torch_comparison=False, full_pytorch_rewrite_complete=False,
        )
        for key in ("cases", "calls", "frames", "owner_observations", "results"):
            if key in inner:
                report[key] = inner[key]
        save(output / "report.json", report)
        return report
    except BaseException:
        save(output / "failure.json", dict(traceback=traceback.format_exc()))
        raise


def retained(args, fixed, reader):
    report = document(read(args.execution / "report.json"))
    inputs = document(read(args.execution / "inputs.json", report["inputs_sha256"]))
    need(report["schema"] == "heptatorch.rankn-combined-float.execution.v1"
         and inputs["schema"] == "heptatorch.rankn-combined-float.inputs.v1"
         and report["kind"] == inputs["kind"] in ("native", "controls")
         and report["family"] == inputs["family"]
         and report["original_results_inherited"] is False
         and report["original_suite_source_unchanged"] is True
         and report["original_semantic_predicates_reused"] is True
         and report["native_executed"] is True and report["torch_executed"] is False,
         "original actual bounded combined-image execution")
    verify_sources(args.execution, inputs["sources"], fixed)
    inner = read(args.execution / "execution/report.json", report["original_report"]["sha256"])
    need(len(inner) == report["original_report"]["bytes"], "entire original semantic receipt")
    bound = check_bound(reader.bind_build(args.build_report, args.build_report.parent / "heptatorch"), fixed)
    need(report["build"] == inputs["build"], "one original selected complete build")
    same_build(bound, inputs["build"])
    return report, inputs, bound


def replay(args, fixed, reader):
    report, inputs, bound = retained(args, fixed, reader)
    if report["kind"] == "native":
        result = suite("qualify", reader, fixed).replay(
            report["family"], args.execution / "execution", args.build_report)
    else:
        result = suite("controls", reader, fixed).replay(
            args.execution / "execution", args.build_report)
    verify_sources(args.execution, inputs["sources"], fixed)
    return dict(schema="heptatorch.rankn-combined-float.replay.v1",
                status="PASS_COMBINED1877_FLOAT_PHYSICAL_REPLAY", family=report["family"],
                kind=report["kind"], build=bound, original_replay=result,
                original_semantic_predicates_reused=True, original_results_inherited=False,
                native_executed=False, torch_executed=False, full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("native", "controls"):
        child = commands.add_parser(name)
        for arg in ("binary", "build-report", "output"):
            child.add_argument("--" + arg, type=Path, required=True)
        if name == "native":
            child.add_argument("--family", choices=("f32_binary", "f64_binary", "f32_div", "f64_div"), required=True)
    child = commands.add_parser("replay")
    for arg in ("execution", "build-report", "output"):
        child.add_argument("--" + arg, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode,
         "isolated Python, enabled assertions and source-only module loading")
    for key, value in vars(args).items():
        if isinstance(value, Path):
            setattr(args, key, value.resolve())
    fixed = frozen()
    reader = binding(fixed)
    if args.command in ("native", "controls"):
        result = execute(args, fixed, reader)
    else:
        result = replay(args, fixed, reader)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        save(args.output, result)
    print(json.dumps({key: result[key] for key in (
        "status", "kind", "family", "cases", "calls", "frames", "owner_observations",
        "native_executed", "torch_executed") if key in result}, sort_keys=True))


if __name__ == "__main__":
    main()

