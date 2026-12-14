#!/usr/bin/env python3
"""Finite native coexistence checks for the combined HIA image.

The expectations below are independent small integer/exact-binary mathematical
examples. They do not claim a pinned PyTorch reference or full operator coverage.
All request/response bytes and process termination are retained by the original
read-only Owner transport.
"""
import argparse
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import struct
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PROTOCOL = "tests/differentiable_view_native_review/protocol.py"
PROTOCOL_SHA = "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9"
OWNER_SHA = "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"
OBSERVER_SHA = "8af3e34c5612c7663446b378952912f98735b151099928ae8b0f373bbbec2881"
CHECKER_SHA = "73853edd35da46a331feafbabc88c375e15546caa380c620b03367a7043674ef"


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--build-report", type=Path, required=True)
    parser.add_argument("--source-admission", type=Path, required=True)
    parser.add_argument("--repo-root", type=Path, default=ROOT)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__, "assertions enabled")
    root = args.repo_root.resolve()
    protocol_path = root / PROTOCOL
    need(digest(protocol_path.read_bytes()) == PROTOCOL_SHA, "original wire helper")
    need(digest(protocol_path.with_name("owner_client.py").read_bytes()) == OWNER_SHA,
         "original read-only Owner client")
    need(digest((root / "tests/rankn_views/observer.py").read_bytes()) == OBSERVER_SHA,
         "complete original Owner observer")
    need(digest((HERE / "check_build.py").read_bytes()) == CHECKER_SHA,
         "complete fixed build reader adapter")
    checker = load(HERE / "check_build.py", "unified_complete_build_reader")
    bound_build = checker.bind_build(args.build_report, args.binary, root)
    wire = load(protocol_path, "unified_original_wire")
    observer = load(root / "tests/rankn_views/observer.py", "unified_original_observer")
    build_raw = args.build_report.read_bytes()
    source_raw = args.source_admission.read_bytes()
    build = json.loads(build_raw)
    admission = json.loads(source_raw)
    need(admission["status"] == "PASS_COMPLETE_SIX_SOURCE_BYTE_INVERSES"
         and admission["complete_parent_inverse"] is True
         and admission["functions"] == 1877
         and all(item["entire_byte_inverse"] is True for item in admission["standalone_inverses"].values()),
         "actual complete six-source admission")
    need(build["status"] == "PASS_NATIVE_BUILD_ONLY" and build["objects_reused"] is False
         and build["all_inputs_unchanged"] is True, "actual complete cold build")
    need(build["source_sha256"] == admission["source_sha256"], "same admitted and built source")
    need(build["native_sha256"] == digest(args.binary.read_bytes()), "actual native bytes")
    args.output.mkdir(parents=True, exist_ok=False)
    report = dict(
        schema="heptatorch.rankn-combined.coexistence-smoke.v1",
        status="RUNNING", source_sha256=admission["source_sha256"],
        native_sha256=build["native_sha256"], build_report_sha256=digest(build_raw),
        source_admission_sha256=digest(source_raw),
        complete_build_binding=bound_build,
        reference="independent exact small mathematical examples; no Torch execution",
        full_operator_qualification=False, full_pytorch_rewrite_complete=False,
        cases=[], sessions=[],
    )
    snapshots = 0
    operations = 0
    active = None

    def save():
        (args.output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")

    def values(dtype, items):
        if dtype == 1:
            return bytes(items)
        if dtype == 5:
            return struct.pack("<" + "e" * len(items), *items)
        if dtype == 6:
            words = [struct.unpack("<I", struct.pack("<f", item))[0] for item in items]
            need(all(word & 65535 == 0 for word in words), "finite smoke uses exact BF16-representable examples")
            return struct.pack("<" + "H" * len(items), *[word >> 16 for word in words])
        return struct.pack("<" + {0: "f", 2: "q", 4: "d"}[dtype] * len(items), *items)

    def create(session, dtype, shape, items):
        strides, step = [], 1
        for dimension in reversed(shape):
            strides.append(step)
            step *= dimension
        strides.reverse()
        geometry = (dtype, len(shape), 0, len(items), *shape, *strides)
        raw_geometry = struct.pack("<" + "Q" * len(geometry), *geometry)
        raw_values = values(dtype, items)
        result, = session.run([(147, 1, 1, wire.Payload(raw_geometry), len(raw_geometry),
                                wire.Payload(raw_values), len(raw_values), 0)])
        return result["value"]

    def snapshot(session, handle, dtype, shape, expected, opcode=147):
        nonlocal snapshots
        query, data = session.run([(opcode, 1, 2, handle), (opcode, 1, 3, handle)])
        need(query["value"] == data["value"] == handle, "same public result handle")
        need(len(query["payload"]) == 112 + 16 * len(shape), "complete query payload")
        words = struct.unpack("<" + "Q" * (len(query["payload"]) // 8), query["payload"])
        need(words[0] == 1 and words[1] == dtype and words[2] == len(shape)
             and words[3] == math.prod(shape) and list(words[14:14 + len(shape)]) == shape,
             "actual dtype, rank, shape and element count")
        need(data["payload"] == values(dtype, expected), "entire exact logical value bytes")
        snapshots += 1
        return dict(handle=handle, dtype=dtype, shape=shape, metadata=list(words),
                    logical_hex=data["payload"].hex())

    def output(session, command, dtype, shape, expected, label, live):
        nonlocal operations
        result, = session.run([command])
        need(result["value"] not in live and not result["payload"], "independent result handle")
        live.append(result["value"])
        actual = snapshot(session, result["value"], dtype, shape, expected)
        operations += 1
        return dict(operation=label, opcode=command[0], result=actual)

    try:
        for rank in (2, 6):
            case = dict(rank=rank, observations=[], status="RUNNING")
            report["cases"].append(case)
            shape = [1] * (rank - 2) + [2, 3]
            reduced = shape[:-1]
            axis = rank - 1
            path = args.output / ("rank" + str(rank))
            active = wire.Session(args.binary.resolve(), directory=path)
            active.run([])
            source = create(active, 2, shape, [-2, 0, 3, 4, 5, -6])
            mask = create(active, 1, shape, [1, 0, 1, 0, 1, 0])
            other = create(active, 2, [], [9])
            scattered = create(active, 2, [3], [11, 12, 13])
            floating = create(active, 0, shape, [1, -2, 3, 4, 0, -6])
            float_scalar = create(active, 0, [], [2])
            live = [source, mask, other, scattered, floating, float_scalar]
            obs = case["observations"]
            obs.append(output(active, (164, 1, 1, floating, float_scalar), 0, shape,
                              [3, 0, 5, 6, 2, -4], "float parent add", live))
            for action, result, label in ((1, [1, 3], "sum"), (3, [-2, -6], "amin"), (4, [3, 5], "amax")):
                obs.append(output(active, (190, 1, action, source, wire.Payload(struct.pack("<Q", axis)), 1, 0, 0),
                                  2, reduced, result, "closure dimension-list " + label, live))
            obs.append(output(active, (191, 1, 1, source, 1, axis, 0, 0), 2, reduced,
                              [0, 2], "closure argmin", live))
            obs.append(output(active, (192, 1, 1, source, 1, axis, 0, 0), 2, reduced,
                              [0, -120], "closure product", live))
            obs.append(output(active, (193, 1, 1, source, axis), 2, shape,
                              [-2, -2, 1, 4, 9, 3], "closure cumsum", live))
            obs.append(output(active, (194, 1, 1, source, axis), 2, shape,
                              [-2, 0, 0, 4, 20, -120], "closure cumprod", live))
            for action, val, indices in (
                (1, [-2, 0, 3, 4, 5, 5], [0, 1, 2, 0, 1, 1]),
                (2, [-2, -2, -2, 4, 4, -6], [0, 0, 0, 0, 0, 2]),
            ):
                pair, = active.run([(195, 1, action, source, axis)])
                need(len(pair["payload"]) == 16, "complete extrema handle pair")
                vh, ih = struct.unpack("<2Q", pair["payload"])
                need(pair["value"] == vh and vh != ih and vh not in live and ih not in live,
                     "independent values and indices")
                live.extend((vh, ih))
                obs.append(dict(operation="closure cumulative extrema", opcode=195,
                                values=snapshot(active, vh, 2, shape, val),
                                indices=snapshot(active, ih, 2, shape, indices)))
                operations += 1
            obs.append(output(active, (196, 1, 1, source, 0, 0, 0, 0), 2, [],
                              [5], "closure count_nonzero", live))
            positions = []
            for index, item in enumerate([-2, 0, 3, 4, 5, -6]):
                if item:
                    positions.extend([0] * (rank - 2) + [index // 3, index % 3])
            obs.append(output(active, (197, 1, 1, source), 2, [5, rank],
                              positions, "closure nonzero", live))
            obs.append(output(active, (198, 1, 1, source, mask), 2, [3],
                              [-2, 3, 5], "closure masked_select", live))
            obs.append(output(active, (199, 1, 1, source, mask, scattered), 2, shape,
                              [11, 0, 12, 4, 13, -6], "closure masked_scatter", live))
            obs.append(output(active, (200, 1, 1, mask, source, other), 2, shape,
                              [-2, 9, 3, 9, 5, 9], "closure where", live))
            where = output(active, (200, 1, 1, mask, floating, float_scalar), 0, shape,
                           [1, 2, 3, 2, 0, 2], "float roots through closure where", live)
            obs.append(where)
            obs.append(output(active, (164, 1, 3, where["result"]["handle"], float_scalar), 0, shape,
                              [2, 4, 6, 4, 0, 4], "closure result through float multiply", live))
            obs.append(output(active, (186, 1, 1, floating), 0, shape,
                              [1, 0, 3, 4, 0, 0], "F32 ReLU over float-parent root", live))
            double = create(active, 4, shape, [1, -2, 3, 4, 0, -6])
            live.append(double)
            obs.append(output(active, (187, 1, 1, double), 4, shape,
                              [1, 0, 3, 4, 0, 0], "F64 ReLU over float-parent root", live))
            for dtype, arithmetic, relu_opcode in ((5, 183, 188), (6, 184, 189)):
                reduced_source = create(active, dtype, shape, [-2, 0, 3, 4, 5, -6])
                reduced_scalar = create(active, dtype, [], [2])
                live.extend((reduced_source, reduced_scalar))
                reduced_sum = None
                for action, expected, label in (
                    (1, [0, 2, 5, 6, 7, -4], "add"),
                    (2, [-4, -2, 1, 2, 3, -8], "sub"),
                    (3, [-4, 0, 6, 8, 10, -12], "mul"),
                    (4, [-1, 0, 1.5, 2, 2.5, -3], "true_divide"),
                ):
                    item = output(active, (arithmetic, 1, action, reduced_source, reduced_scalar),
                                  dtype, shape, expected, "reduced-float " + label, live)
                    obs.append(item)
                    if action == 1:
                        reduced_sum = item["result"]["handle"]
                activated = output(active, (relu_opcode, 1, 1, reduced_sum), dtype, shape,
                                   [0, 2, 5, 6, 7, 0], "Half arithmetic result through ReLU", live)
                obs.append(activated)
                selected = output(active, (200, 1, 1, mask, activated["result"]["handle"], reduced_scalar),
                                  dtype, shape, [0, 2, 5, 2, 7, 2], "ReLU result through closure where", live)
                obs.append(selected)
                product = output(active, (arithmetic, 1, 3, selected["result"]["handle"], reduced_scalar),
                                 dtype, shape, [0, 4, 10, 4, 14, 4], "closure where result through Half multiplication", live)
                obs.append(product)
                obs.append(output(active, (relu_opcode, 1, 1, product["result"]["handle"]),
                                  dtype, shape, [0, 4, 10, 4, 14, 4], "cross-module result through ReLU again", live))
                active.error([(arithmetic, 1, 1, reduced_source, reduced_scalar, 1)], 7)
                active.error([(relu_opcode, 1, 1, reduced_source, 1)], 7)
                snapshot(active, reduced_source, dtype, shape, [-2, 0, 3, 4, 5, -6])
            snapshot(active, source, 2, shape, [-2, 0, 3, 4, 5, -6])
            active.error([(190, 99, 1, source, 0, 0, 0, 0)], 7)
            filled, = active.run([(201, 1, 1, source, 7, 0, 0, 0)])
            need(not filled["payload"], "fill publishes no tensor data payload")
            snapshot(active, source, 2, shape, [7] * 6)
            operations += 1
            enabled, = active.run([(202, 1, 1, floating)])
            need(enabled["value"] == floating and not enabled["payload"], "enable original strict leaf handle")
            snapshot(active, floating, 0, shape, [1, -2, 3, 4, 0, -6], opcode=202)
            active.error([(201, 1, 1, floating, wire.bits(0.5), 0, 0, 0)], 5)
            active.run([(201, 1, 1, floating, wire.bits(0.5), 1, 0, 0)])
            snapshot(active, floating, 0, shape, [0.5] * 6, opcode=202)
            operations += 2
            active.run([(202, 1, 4, floating)])
            live.remove(floating)
            active.run([(147, 1, 5, handle) for handle in live])
            owner = active.owner()
            observer.Memory(owner["bytes"]).population([], [])
            active.finish()
            case.update(status="PASS", all_owners_reclaimed=True, frames=active.frames,
                        process_exit=active.exit_code, terminal_owner_sha256=digest(owner["bytes"]))
            report["sessions"].append(dict(rank=rank, frames=active.frames, exit_code=active.exit_code,
                                           transport=str(path / "transport.json")))
            active = None
            save()
        report.update(status="PASS_FINITE_NATIVE_CROSS_MODULE_COEXISTENCE", operations=operations,
                      snapshots=snapshots, full_operator_qualification=False)
        save()
        print(json.dumps({k: report[k] for k in ("status", "operations", "snapshots", "source_sha256",
                                               "native_sha256", "full_operator_qualification")}, sort_keys=True))
    except BaseException:
        report.update(status="FAIL", failure=traceback.format_exc(), operations=operations, snapshots=snapshots)
        if active is not None:
            try:
                active.close_input()
            except BaseException:
                pass
        save()
        raise


if __name__ == "__main__":
    main()
