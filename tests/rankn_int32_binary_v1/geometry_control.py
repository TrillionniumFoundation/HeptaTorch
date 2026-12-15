#!/usr/bin/env python3
"""Execute opcode-150 element-count and empty C-stride boundary controls."""
import argparse
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import struct
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PROFILE_FUNCTIONS = 2375


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(condition, message):
    if not condition:
        raise AssertionError(message)


def row(shape, word, strides=None):
    count = math.prod(shape)
    physical = struct.pack("<i", word) if count else b""
    return dict(dtype=7, shape=shape, strides=[0]*len(shape) if strides is None else strides, offset=0,
                storage_elements=int(bool(count)), physical_hex=physical.hex())


def expected(recipe):
    count = math.prod(recipe["shape"])
    return dict(shape=recipe["shape"], strides=recipe["strides"], offset=0, numel=count,
                width=4, logical_hex=recipe["physical_hex"]*count,
                storage_bytes=4*recipe["storage_elements"], version=0,
                requires_grad=False, is_view=False)


def regions(memory, handle):
    """Capture every operand-owned descriptor/row/data byte, excluding global arena headers."""
    public = memory.row(1, handle)
    descriptor = memory.node(public[6])
    storage, data = memory.storage(descriptor[27])
    version = memory.row(3, descriptor[28])
    captured = {"public": struct.pack("<8Q", *public),
                "descriptor": struct.pack("<84Q", *descriptor),
                "storage": struct.pack("<8Q", *storage), "data": data,
                "version": struct.pack("<8Q", *version)}
    if descriptor[0] > 4:
        hold = memory.row(6, descriptor[13])
        geometry_storage, geometry = memory.storage(hold[2])
        captured.update(geometry_hold=struct.pack("<8Q", *hold),
                        geometry_storage=struct.pack("<8Q", *geometry_storage), geometry=geometry)
    return captured


def dead(memory, kind, token):
    slot = token & 0xffffff
    at = 139264 + 128 + ((kind-1)*memory.slots + slot-1)*64
    return memory.q(at) != token >> 32 or memory.q(at+8) != 1


def live_holds(memory):
    found = set()
    for slot in range(1, memory.slots + 1):
        at = 139264 + 128 + (5 * memory.slots + slot - 1) * 64
        if memory.q(at + 8) == 1:
            found.add(memory.q(at) << 32 | 6 << 24 | slot)
    return found


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--build-report", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    report = dict(schema="heptatorch.rankn-int32-default-binary.geometry-control.v1", status="FAIL",
                  native_executed=False, torch_executed=False, cases=[],
                  oracle="Explicit opcode-150 count/stride bounds and exact empty-output geometry")
    active = None
    try:
        test_root = ROOT / "tests/rankn_tensor"
        protocol = ROOT / "tests/wrapped_scalar_resource_review/portable07b/protocol.py"
        paths = [Path(__file__).resolve(), HERE / "build_binding.py", protocol, protocol.with_name("owner_client.py")]
        paths += [test_root / name for name in ("qualify.py", "cases.py", "observer.py")]
        paths.append(ROOT / "tests/rankn_int32_logical_v1/observer.py")
        report["inputs"] = {str(p): sha(p.read_bytes()) for p in paths}
        qualify = module(test_root / "qualify.py", "rankn_default_geometry_support")
        wire = module(protocol, "rankn_default_geometry_wire")
        observer = module(ROOT / "tests/rankn_int32_logical_v1/observer.py", "rankn_default_geometry_observer")
        qualify.observe = observer
        binding = module(HERE / "build_binding.py", "rankn_default_geometry_binding")
        build = binding.bind_build(args.build_report.resolve(), args.binary.resolve())
        need(build["functions"] == PROFILE_FUNCTIONS and build["cold_build"],
             "complete2375 source and both cold images admitted by the full receiving reader")
        report["build"] = build
        active = qualify.Test(wire, args.binary.resolve(), args.output / "native")
        report["native_executed"] = True
        fixtures = [
            ("broadcast-count-over-limit", row([4096, 1], -2), row([1, 4097], 3),
             [4096, 4097], [4097, 1], 2),
            ("leading-zero-unrepresentable-C-stride", row([0, 262144, 262144, 262144, 262144], -2),
             row([], 3), [0, 262144, 262144, 262144, 262144], [2**72, 2**54, 2**36, 2**18, 1], 2),
            ("trailing-zero-representable-C-strides", row([262144, 262144, 262144, 262144, 0], -2),
             row([], 3), [262144, 262144, 262144, 262144, 0], [2**54, 2**36, 2**18, 1, 1], 0),
            ("generic-positive-byte-domain", row([0, 262144, 262144, 32768, 256], -2, [5, 1, 2, 3, 4]),
             row([], 3), [0, 262144, 262144, 32768, 256], [2**59, 1, 2**18, 2**36, 2**51], 0),
            ("generic-needed-byte-2pow63", row([0, 262144, 262144, 65536, 256], -2, [5, 1, 2, 3, 4]),
             row([], 3), [0, 262144, 262144, 65536, 256], [2**60, 1, 2**18, 2**36, 2**52], 0),
            ("generic-needed-byte-2pow64", row([0, 262144, 262144, 131072, 256], -2, [5, 1, 2, 3, 4]),
             row([], 3), [0, 262144, 262144, 131072, 256], [2**61, 1, 2**18, 2**36, 2**53], 2),
            ("generic-actual-zero-product", row([0, 262144, 262144, 262144, 262144], -2, [1, 2, 3, 4, 5]),
             row([], 3), [0, 262144, 262144, 262144, 262144], [1, 0, 0, 0, 0], 0),
        ]
        for label, left_row, right_row, out_shape, out_strides, status in fixtures:
            handles = []
            tensors = []
            for side, recipe in (("left", left_row), ("right", right_row)):
                handle = active.one(active.create_command(recipe), label=label+"-create-"+side)["value"]
                handles.append(handle)
                tensors.append(active.check_tensor(handle, expected(recipe), label+"-"+side, readonly=True))
            before = observer.Memory(active.owner(label+"-inputs-before")["bytes"])
            originals = [regions(before, handle) for handle in handles]
            original_holds = live_holds(before)
            result = dict(id=label, status="PASS", left=left_row, right=right_row,
                          output_shape=out_shape, mathematical_count=math.prod(out_shape),
                          mathematical_output_strides=out_strides, expected_status=status, actions=[])
            for action in (1, 2, 3):
                result_row = active.one((150, 1, action, *handles, 0, 0, 0), error=status,
                                        label=label+"-action-"+str(action))
                action_result = dict(action=action, actual_status=status)
                if status:
                    action_result["complete_owner_rollback"] = True
                else:
                    output = result_row["value"]
                    output_expected = dict(shape=out_shape, strides=out_strides, offset=0, numel=0,
                                           width=4, logical_hex="", storage_bytes=0, version=0,
                                           requires_grad=False, is_view=False)
                    actual = active.check_tensor(output, output_expected, label+"-empty-result-"+str(action), readonly=True)
                    need(output not in handles and all(actual["storage"] != t["storage"] and
                         actual["version_handle"] != t["version_handle"] and
                         actual["geometry_hold"] != t["geometry_hold"] for t in tensors),
                         "empty output has independent Tensor/Storage/Version/geometry hold")
                    after = observer.Memory(active.owner(label+"-inputs-after-"+str(action))["bytes"])
                    need(all(regions(after, h) == old for h, old in zip(handles, originals)),
                         "every input ownership region is byte-identical after output allocation")
                    need(live_holds(after) == original_holds | {actual["geometry_hold"]},
                         "temporary permutation hold released before result publication")
                    geometry_storage = after.row(6, actual["geometry_hold"])[2]
                    need(geometry_storage != actual["storage"] and all(geometry_storage != t["storage"]
                         for t in tensors), "output geometry is separately owned")
                    action_result.update(output=actual, input_regions_unchanged=True,
                        input_region_sha256=[{k: sha(v) for k, v in old.items()} for old in originals])
                    active.release(output, label+"-release-result-"+str(action))
                    released = observer.Memory(active.owner(label+"-result-released-"+str(action))["bytes"])
                    need(all(dead(released, kind, token) for kind, token in
                         ((1, output), (2, actual["storage"]), (3, actual["version_handle"]),
                          (6, actual["geometry_hold"]), (2, geometry_storage))),
                         "empty output and all its owners are reclaimed")
                    need(all(regions(released, h) == old for h, old in zip(handles, originals)),
                         "releasing output keeps both inputs byte-identical")
                    need(live_holds(released) == original_holds, "only original holds survive result release")
                    action_result["output_owners_reclaimed"] = True
                    action_result["temporary_permutation_hold_released"] = True
                result["actions"].append(action_result)
            for side, handle in zip(("left", "right"), handles):
                active.release(handle, label+"-release-"+side)
            final = observer.Memory(active.owner(label+"-all-released")["bytes"])
            need(final.live_tensor_count() == 0 and final.geometry_holds() == {},
                 "all boundary-case Tensor and geometry owners released")
            report["cases"].append(result)
        active.finish()
        report.update(status="PASS_GEOMETRY_BOUNDARIES", frames=active.session.frames,
                      rollback_bytes=active.rollback_bytes, readonly_bytes=active.readonly_bytes,
                      input_immutability_successes=12, complete_rollback_refusals=9,
                      empty_result_owner_reclamations=12, temporary_permutation_hold_checks=12)
        active = None
        for path, digest in report["inputs"].items():
            need(sha(Path(path).read_bytes()) == digest, "executed inputs unchanged")
        report["inputs_unchanged"] = True
    except BaseException as error:
        if active is not None:
            report["child_exit_after_failure"] = active.failure()
        report["error"] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
    (args.output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2)+"\n")
    print(json.dumps({k: v for k, v in report.items() if k not in ("inputs", "build", "cases")}, sort_keys=True))
    if report["status"] != "PASS_GEOMETRY_BOUNDARIES":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
