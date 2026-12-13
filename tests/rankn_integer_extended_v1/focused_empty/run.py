#!/usr/bin/env python3
"""Rebind the original six-case1396 native gate and original physical replay to1646."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
ADAPTER = HERE.parent / "adapters.py"
ROOT = HERE.parents[2]
_spec = importlib.util.spec_from_file_location("focused_empty_complete_binding", ADAPTER)
a = importlib.util.module_from_spec(_spec)
raw = ADAPTER.read_bytes()
import hashlib
if hashlib.sha256(raw).hexdigest() != "7a4ba402a114962e7477bb0e7084a42e7bcb2ff68000b01280278dcaa4118265":
    raise AssertionError("exact fixed complete-build and original-reference custodian")
exec(compile(raw, str(ADAPTER), "exec"), a.__dict__)
FROZEN_ORIGINALS = {
    "tools/current_runtime/rankn_i64_empty_layout_v1/qualify.py": {
        "bytes": 11233,
        "sha256": "dcaad153ed101fbb226b80c54bcf918a68f5e63e9436a0787e41b16bae2e6446"
    },
    "tools/current_runtime/rankn_i64_empty_layout_v1/replay.py": {
        "bytes": 9621,
        "sha256": "f0f87aa79bb3171e7dea8496325de83fd8da59b835f045f3cdfe9875007a0302"
    },
    "tools/current_runtime/rankn_i64_empty_layout_v1/build_binding.py": {
        "bytes": 4798,
        "sha256": "f2cac7f014c9989c47dd20a2315bd8f012a9315e667234ca1920549e123e42a9"
    },
    "tools/current_runtime/rankn_i64_default_binary_v1/geometry_control.py": {
        "bytes": 11534,
        "sha256": "47ef1d8858d6e2aa4836224aa0e3ea2ac629793e2468c688f9708121c7526440"
    },
    "tests/wrapped_scalar_resource_review/portable07b/protocol.py": {
        "bytes": 4215,
        "sha256": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9"
    },
    "tests/wrapped_scalar_resource_review/portable07b/owner_client.py": {
        "bytes": 9780,
        "sha256": "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"
    }
}


def write(path, value):
    with path.open("x") as stream:
        stream.write(json.dumps(value, indent=2, sort_keys=True) + "\n")


def sources():
    result = a.capture()
    for name, record in FROZEN_ORIGINALS.items():
        value = a.read(ROOT / name, record["sha256"])
        a.need(len(value) == record["bytes"], "entire fixed original focused-gate source")
        result[name] = record["sha256"]
    for path in HERE.iterdir():
        if path.is_file() and path.suffix in (".py", ".json"):
            result[str(path.relative_to(ROOT))] = a.sha(a.read(path))
    return result


def prepare(replay, binder):
    path = ROOT / "tools/current_runtime/rankn_i64_empty_layout_v1" / ("replay.py" if replay else "qualify.py")
    original = a.read(path, FROZEN_ORIGINALS[str(path.relative_to(ROOT))]["sha256"])
    if replay:
        changes = [
            (b"ace80b9cf3a390d0486a6092cbb149a6e8c9b946cca00eb163e13e2ccc08ddf8", a.SOURCE.encode()),
            (b"480b1967b8710dbe2d17f1a7ffb2b597be4b4b909a6a0fe1db022320066dce0b", a.IMAGE.encode()),
        ]
    else:
        changes = [
            (b'modules["binder"].bind_build(args.build_report.resolve(), args.binary.resolve(), args.parent_control)',
             b'SUCCESSOR_BINDER.bind_build(args.build_report.resolve(), args.binary.resolve())'),
        ]
    prepared = original
    for before, after in changes:
        a.need(prepared.count(before) == 1 and after not in prepared, "one explicit complete-image admission substitution")
        prepared = prepared.replace(before, after, 1)
    inverse = prepared
    for before, after in reversed(changes):
        a.need(inverse.count(after) == 1, "one explicit inverse")
        inverse = inverse.replace(after, before, 1)
    a.need(inverse == original and a.bodies(prepared) == a.bodies(original),
           "whole original focused program and every non-main function body restored")
    namespace = dict(__name__="fixed_focused_empty_original", __file__=str(path), SUCCESSOR_BINDER=binder)
    exec(compile(prepared, str(path), "exec"), namespace)
    return path, namespace, original, prepared, changes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", required=True)
    parser.add_argument("--replay", type=Path)
    for name in ("binary", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    a.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "use Python -I -S -B")
    for name in ("binary", "build_report", "reference"):
        setattr(args, name, getattr(args, name).resolve(strict=True))
    args.output = args.output.resolve()
    a.need(not args.output.exists(), "fresh native or replay output")
    captured = sources()
    reference = a.fixed_reference("default_binary_huge_empty", args.reference)
    for name in ("huge_empty_reference.py", "collect_huge_empty_reference.py"):
        source = a.ROOT / "tests/rankn_i64_default_binary" / name
        a.need(a.read(args.reference.parent / name) == a.read(source), "original copied huge-empty producer bytes")
    binder = a.binding(args.profile)
    build = binder.bind_build(args.build_report, args.binary)
    replay = args.replay is not None
    path, namespace, original, prepared, changes = prepare(replay, binder)
    if replay:
        args.replay = args.replay.resolve(strict=True)
        prior_raw = a.read(args.replay / "report.json")
        prior = json.loads(prior_raw)
        receipt = json.loads(a.read(args.replay / "adapter.json"))
        a.need(prior["status"] == "PASS_NATIVE_HUGE_EMPTY_CORRECTION" and prior["parent_control"] is False
               and prior["build"] == build and receipt["build"] == build
               and receipt["status"] == "PASS_FOCUSED_HUGE_EMPTY_NATIVE_ON1646",
               "this exact actual successor native result, never historical parent acceptance")
        a.need(receipt["source_files"] == captured and receipt["reference"] == reference
               and receipt["result_sha256"] == a.sha(prior_raw), "unchanged complete source/reference/native report custody")
        _, _, old_original, old_prepared, _ = prepare(False, binder)
        a.need(a.read(args.replay / "controller.original.py") == old_original
               and a.read(args.replay / "controller.executed.py") == old_prepared, "whole original native producer admission")
    receipt = dict(schema="heptatorch.integer-extended.focused-huge-empty.v1",
        status="PREPARED_NOT_EXECUTED", build=build, reference=reference, source_files=captured,
        original_source_sha256=a.sha(original), executed_source_sha256=a.sha(prepared),
        complete_original_source_inverse=True, unchanged_function_bodies=a.bodies(original),
        substitutions=[dict(before=x.decode(), after=y.decode()) for x,y in changes],
        original_numeric_lifetime_rollback_and_physical_predicates_unchanged=True,
        original_parent_control_executed_here=False, parent_native_acceptance_inherited=False,
        full_pytorch_rewrite_complete=False)
    argv = [str(path), "--reference", str(args.reference), "--output", str(args.output)]
    argv += ["--native", str(args.replay)] if replay else ["--binary", str(args.binary), "--build-report", str(args.build_report)]
    old_argv = sys.argv
    sys.argv = argv
    try:
        namespace["main"]()
        result_path = args.output if replay else args.output / "report.json"
        result = json.loads(a.read(result_path))
        a.need(result["status"] == ("PASS_COMPLETE_HUGE_EMPTY_NATIVE_REPLAY" if replay else "PASS_NATIVE_HUGE_EMPTY_CORRECTION")
               and result["parent_control"] is False and result["frames"] == 111, "all exact original successor frames passed")
        if replay:
            a.need(result["operations"] == 15 and result["rejected_transactions"] == 3
                   and result["all_frames_and_owners_replayed"] is True, "all original physical observations independently replayed")
        else:
            a.need(len(result["cases"]) == 6 and result["matching_operations"] == 12
                   and result["both_reject_operations"] == 3 and result["narrower_domain_operations"] == 0
                   and result["constructor_domain_differences"] == 1 and result["output_owners_reclaimed"] == 15,
                   "full original twelve matches, three paired rejections and one explicit constructor difference")
        a.need(binder.bind_build(args.build_report, args.binary) == build and sources() == captured,
               "entire build and original/adapter source population unchanged")
        a.need(a.fixed_reference("default_binary_huge_empty", args.reference) == reference, "whole original captured reference stable")
        receipt.update(status="PASS_FOCUSED_HUGE_EMPTY_REPLAY_ON1646" if replay else "PASS_FOCUSED_HUGE_EMPTY_NATIVE_ON1646",
                       native_executed_here=not replay, torch_executed_here=False, frames=111,
                       result_sha256=a.sha(a.read(result_path)))
    except BaseException:
        receipt.update(status="FAIL_FOCUSED_HUGE_EMPTY_ON1646", traceback=traceback.format_exc())
        raise
    finally:
        sys.argv = old_argv
        if not replay and args.output.is_dir():
            for name, value in (("controller.original.py", original), ("controller.executed.py", prepared)):
                with (args.output / name).open("xb") as stream:
                    stream.write(value)
            write(args.output / "adapter.json", receipt)
        else:
            write(args.output.with_name(args.output.name + ".adapter.json"), receipt)
    print(json.dumps(dict(status=receipt["status"],frames=111)), flush=True)


if __name__ == "__main__":
    main()
