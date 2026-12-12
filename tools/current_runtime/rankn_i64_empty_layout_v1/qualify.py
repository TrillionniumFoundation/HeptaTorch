#!/usr/bin/env python3
"""Execute six original huge-empty fixtures on parent or corrected native HIA."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REFERENCE_SHA = "e0c0dd3308384e244ba799e69bfe247ce59e767ea965ec45428d15e5482b395a"


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise AssertionError(message)


def reference(path):
    raw = (path / "observations.jsonl").read_bytes()
    report = json.loads((path / "report.json").read_bytes())
    process = json.loads((path / "process.json").read_bytes())
    stdout, stderr = (path / "process.stdout").read_bytes(), (path / "process.stderr").read_bytes()
    need(sha(raw) == report["observations_sha256"] == REFERENCE_SHA, "exact original full Torch observations")
    need(report["status"] == "PASS_RANKN_HUGE_EMPTY_ORIGINAL_TORCH_CAPTURE"
         and report["torch_version"] == "2.15.0+cpu"
         and report["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and report["layout_conversion_used"] is False, "actual original pinned Torch process")
    need(process["exit_code"] == 0 and process["command"][1:3] == ["-I", "-B"]
         and process["stdout_bytes"] == len(stdout) and process["stderr_bytes"] == len(stderr) == 0
         and json.loads(stdout) == report, "original clean process and output")
    need(sha((path.parent / "huge_empty_reference.py").read_bytes()) ==
         report["sources"]["huge_empty_reference.py"] ==
         "cc7cfe69a68c34bae10bbe3caabee79112ccf0c87f88dec85d32ab950357dbc8", "original reference producer")
    need(sha((path.parent / "collect_huge_empty_reference.py").read_bytes()) == process["collector_sha256"],
         "original capture controller")
    rows = [json.loads(line) for line in raw.splitlines()]
    need(len(rows) == 6 and report["cases"] == 6, "all six original fixtures")
    return rows, dict(observations_sha256=sha(raw), report_sha256=sha((path / "report.json").read_bytes()),
                     process_sha256=sha((path / "process.json").read_bytes()),
                     torch_version=report["torch_version"], torch_git=report["torch_git"])


def expected(original):
    result = dict(original)
    result["logical_hex"] = original["physical_hex"]
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--build-report", type=Path, required=True)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--parent-control", action="store_true")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    active = None
    report = dict(status="FAIL", cases=[], native_executed=False, torch_executed_here=False,
                  full_pytorch_rewrite_complete=False, parent_control=args.parent_control)
    try:
        rows, report["reference"] = reference(args.reference.resolve())
        paths = dict(qualify=ROOT / "tests/rankn_tensor/qualify.py",
                     observer=ROOT / "tests/rankn_tensor/observer.py",
                     wire=ROOT / "tests/wrapped_scalar_resource_review/portable07b/protocol.py",
                     control=HERE.parent / "rankn_i64_default_binary_v1/geometry_control.py",
                     binder=HERE / "build_binding.py")
        modules = {key: module(path, "empty_layout_" + key) for key, path in paths.items()}
        report["inputs"] = {str(p.resolve()): sha(p.read_bytes()) for p in
                            [Path(__file__).resolve(), *paths.values(), paths["wire"].with_name("owner_client.py")]}
        report["build"] = modules["binder"].bind_build(args.build_report.resolve(), args.binary.resolve(), args.parent_control)
        active = modules["qualify"].Test(modules["wire"], args.binary.resolve(), args.output / "native")
        report["native_executed"] = True
        observer, controls = modules["observer"], modules["control"]
        matched = rejected = narrower = owner_reclaimed = 0
        for row in rows:
            name = row["id"]
            left_recipe = row["input"]
            right_recipe = dict(dtype=2, shape=[], strides=[], offset=0, storage_elements=1,
                                physical_hex=struct.pack("<q", 3).hex())
            handles = [active.one(active.create_command(recipe), label=name + "-create-" + side)["value"]
                       for side, recipe in (("left", left_recipe), ("right", right_recipe))]
            tensors = [active.check_tensor(handle, controls.expected(recipe), name + "-" + side, readonly=True)
                       for side, handle, recipe in zip(("left", "right"), handles, (left_recipe, right_recipe))]
            before = observer.Memory(active.owner(name + "-inputs-before")["bytes"])
            originals = [controls.regions(before, handle) for handle in handles]
            holds = controls.live_holds(before)
            case = dict(id=name, input=left_recipe, actions=[], input_constructor_status=0,
                        torch_input_construction_status=row["construction_status"])
            outcomes = row["results"]
            if row["construction_status"] == "error":
                need(name == "F-trailing-zero-reverse", "one retained constructor-domain difference")
                case["classification"] = "input_construction_domain_difference_preserved"
                case["torch_error"] = dict(type=row["exception_type"], message=row["message"])
                original = dict(shape=left_recipe["shape"], strides=[2**54, 2**36, 2**18, 1, 1], offset=0,
                                numel=0, width=8, physical_hex="", storage_bytes=0, version=0,
                                requires_grad=False, is_view=False)
                outcomes = [dict(action=action, status="success", original=original) for action in (1, 2, 3)]
            for outcome in outcomes:
                action = outcome["action"]
                parent_gap = args.parent_control and name in ("B-byte-2pow63", "C-byte-2pow64")
                status = 2 if outcome["status"] == "error" or parent_gap else 0
                response = active.one((150, 1, action, *handles, 0, 0, 0), error=status,
                                      label=name + "-action-" + str(action))
                observed = dict(action=action, native_status=status, torch_status=outcome["status"],
                                comparable_with_torch=row["construction_status"] == "success")
                if status:
                    observed["complete_owner_rollback"] = True
                    if parent_gap:
                        narrower += 1
                        observed["classification"] = "original_narrower_domain"
                    else:
                        rejected += 1
                        observed["classification"] = "both_reject"
                else:
                    output = response["value"]
                    actual = active.check_tensor(output, expected(outcome["original"]),
                                                 name + "-result-" + str(action), readonly=True)
                    need(all(output != handle and actual["storage"] != tensor["storage"]
                             and actual["version_handle"] != tensor["version_handle"]
                             and actual["geometry_hold"] != tensor["geometry_hold"]
                             for handle, tensor in zip(handles, tensors)), "independent result ownership")
                    after = observer.Memory(active.owner(name + "-after-" + str(action))["bytes"])
                    need([controls.regions(after, h) for h in handles] == originals, "whole operand regions unchanged")
                    need(controls.live_holds(after) == holds | {actual["geometry_hold"]}, "no temporary geometry hold leak")
                    geometry_storage = after.row(6, actual["geometry_hold"])[2]
                    active.release(output, name + "-release-result-" + str(action))
                    released = observer.Memory(active.owner(name + "-released-" + str(action))["bytes"])
                    need(all(controls.dead(released, kind, token) for kind, token in
                         ((1, output), (2, actual["storage"]), (3, actual["version_handle"]),
                          (6, actual["geometry_hold"]), (2, geometry_storage))), "every result owner reclaimed")
                    need([controls.regions(released, h) for h in handles] == originals
                         and controls.live_holds(released) == holds, "result release preserves complete operands")
                    observed.update(output=actual, input_regions_unchanged=True,
                                    all_result_owners_reclaimed=True, temporary_geometry_hold_released=True)
                    owner_reclaimed += 1
                    if row["construction_status"] == "success":
                        matched += 1
                        observed["classification"] = "exact_original_torch_empty_result"
                case["actions"].append(observed)
            for handle in handles:
                active.release(handle, name + "-release-input")
            end = observer.Memory(active.owner(name + "-all-released")["bytes"])
            need(end.live_tensor_count() == 0 and not end.geometry_holds(), "no surviving Tensor or geometry owners")
            report["cases"].append(case)
        active.finish()
        need((matched, rejected, narrower) == ((6, 3, 6) if args.parent_control else (12, 3, 0)),
             "complete original comparable classification")
        report.update(status="PASS_PARENT_HUGE_EMPTY_CONTROL" if args.parent_control else "PASS_NATIVE_HUGE_EMPTY_CORRECTION",
                      frames=active.session.frames, readonly_bytes=active.readonly_bytes,
                      rollback_bytes=active.rollback_bytes, matching_operations=matched,
                      both_reject_operations=rejected, narrower_domain_operations=narrower,
                      constructor_domain_differences=1, output_owners_reclaimed=owner_reclaimed)
        active = None
        for path, digest in report["inputs"].items():
            need(sha(Path(path).read_bytes()) == digest, "executed inputs unchanged")
        report["inputs_unchanged"] = True
    except BaseException as error:
        if active is not None:
            report["child_exit_after_failure"] = active.failure()
        report["error"] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
    (args.output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: v for k, v in report.items() if k not in ("cases", "inputs")}, sort_keys=True))
    if report["status"] == "FAIL":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
