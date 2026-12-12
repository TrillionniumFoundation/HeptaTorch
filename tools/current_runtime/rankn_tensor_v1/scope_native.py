#!/usr/bin/env python3
"""Exercise rank-N legacy guards, mixed aliases and global reclamation natively.

Each refused legacy operation has a successful inline-rank control with the
same valid options. These are interface and ownership checks, not a numerical
PyTorch oracle. Native child memory is observed read-only by the independent
rank-N observer. Complete failed transactions must preserve every Owner byte.
"""

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import traceback


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MASK = (1 << 64) - 1


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def need(condition, message):
    if not condition:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def dump(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2) + "\n")


def geometry(dtype, shape, strides, storage, offset=0):
    words = (dtype, len(shape), offset, storage, *shape, *strides)
    return struct.pack("<" + "Q" * len(words), *words)


def create(wire, dtype, shape, strides, storage, raw, offset=0):
    geo = geometry(dtype, shape, strides, storage, offset)
    return (147, 1, 1, wire.Payload(geo), len(geo), wire.Payload(raw), len(raw), 0)


def alias(wire, handle, dtype, shape, strides, storage, offset=0):
    geo = geometry(dtype, shape, strides, storage, offset)
    return (147, 1, 6, handle, wire.Payload(geo), len(geo), 0, 0)


def layout(shape, strides, offset=0):
    need(len(shape) <= 4 and len(strides) == len(shape), "legacy layout rank")
    return struct.pack("<10Q", len(shape), *shape, *([0] * (4-len(shape))),
                       *strides, *([0] * (4-len(strides))), offset)


def shape_payload(shape):
    return struct.pack("<5Q", len(shape), *shape, *([0] * (4-len(shape))))


def physical(test, observer, handle, label):
    state = test.owner(label)
    memory = observer.Memory(state["bytes"])
    result = memory.tensor(handle)
    memory.geometry_holds()
    return result


def guard_command(name, handle, wire, generator):
    if name in ("concat", "stack"):
        return (34 if name == "concat" else 35, 0,
                wire.Payload(struct.pack("<2Q", 1, handle)))
    if name == "dropout":
        return (99, handle, generator, 0, 0)
    if name == "fill":
        return (100, handle, 0x3f800000, 0)
    if name == "detach-inplace":
        return (101, handle)
    if name == "logical-not-inplace":
        return (102, handle)
    if name == "to":
        return (108, handle, 0, 0, 0)
    if name == "to-copy":
        return (109, handle, 0, 0)
    if name == "as-strided":
        return (111, handle, wire.Payload(layout([2], [1])), 80)
    if name in ("view", "reshape"):
        return (112 if name == "view" else 113, handle,
                wire.Payload(shape_payload([2])), 40)
    if name == "wrapped-mul":
        return (114, handle, 0x3ff0000000000000)
    if name in ("all", "any"):
        return (118 if name == "all" else 119, handle, MASK, 0, 0, 1)
    raise ValueError(name)


GUARDS = ("concat", "stack", "dropout", "fill", "detach-inplace",
          "logical-not-inplace", "to", "to-copy", "as-strided", "view",
          "reshape", "wrapped-mul", "all", "any")


def guard_case(test, wire, observer, rank, name):
    dtype = 1 if name == "logical-not-inplace" else 0
    raw = b"\x00\x01" if dtype == 1 else struct.pack("<2f", 1.0, 2.0)
    shape = [1] * (rank-1) + [2]
    strides = [2] * (rank-1) + [1]
    extended = test.one(create(wire, dtype, shape, strides, 2, raw),
                        label="extended-create")["value"]
    inline = test.one(create(wire, dtype, [2], [1], 2, raw),
                      label="inline-create")["value"]
    generator = test.one((60, 1729), label="generator-create")["value"]
    before = physical(test, observer, extended, "extended-before-controls")

    # The accepted control proves options and payloads reach a real legacy
    # operation. The guard result cannot be credited to malformed options.
    test.one(guard_command(name, inline, wire, generator), label="inline-positive-control")
    after_control = physical(test, observer, extended, "extended-after-inline-operation")
    need(after_control == before, "unrelated legacy operation preserves complete observed rank-N Tensor")
    test.one(guard_command(name, extended, wire, generator), error=7,
             label="extended-rank-refusal")
    after_refusal = physical(test, observer, extended, "extended-after-refusal")
    need(after_refusal == before, "rank refusal preserves Tensor and private geometry ownership")
    test.one((147, 1, 2, extended), label="extended-query-after-refusal", readonly=True)
    data = test.one((147, 1, 3, extended), label="extended-read-after-refusal", readonly=True)
    need(data["payload"] == raw, "rank-N data remains readable after legacy refusal")

    # This also checks global graph collection traversing unrelated legacy
    # outputs and extended descriptors, including the as_strided view branch.
    test.one((33, 0), label="global-reset-all")
    test.one((66, generator), label="generator-release")
    memory = observer.Memory(test.owner("all-reclaimed")["bytes"])
    need(memory.live_tensor_count() == 0 and not memory.geometry_holds(),
         "global reset reclaims extended geometry and legacy Tensor outputs")
    return dict(kind="legacy-guard", name=name, rank=rank, dtype=dtype,
                positive_status=0, refused_status=7)


def alias_case(test, wire, observer, direction, empty):
    high_shape = [1, 1, 1, 1, 0 if empty else 6]
    high_strides = [6, 6, 6, 6, 1]
    low_shape = [0 if empty else 6]
    low_strides = [1]
    storage = 0 if empty else 6
    raw = b"" if empty else struct.pack("<6f", *range(6))
    if direction == "extended-to-inline":
        source_shape, source_strides = high_shape, high_strides
        target_shape, target_strides = low_shape, low_strides
    else:
        source_shape, source_strides = low_shape, low_strides
        target_shape, target_strides = high_shape, high_strides
    # Empty beyond-storage offsets use the ordinary, bounded byte-offset ABI.
    source_offset = (1 << 28) if empty else 0
    source = test.one(create(wire, 0, source_shape, source_strides, storage, raw,
                             source_offset), label="source-create")["value"]
    target = test.one(alias(wire, source, 0, target_shape, target_strides, storage),
                      label="cross-representation-alias")["value"]
    a = physical(test, observer, source, "source-physical")
    b = physical(test, observer, target, "alias-physical")
    need(a["storage"] == b["storage"] and a["version_handle"] == b["version_handle"],
         "cross-representation alias shares data Storage and Version")
    need(a["geometry_hold"] != b["geometry_hold"] and
         bool(a["geometry_hold"]) != bool(b["geometry_hold"]),
         "exactly the extended descriptor owns geometry")
    test.release(source, "release-source-first")
    test.one((147, 1, 2, source), error=1, label="stale-source-after-release")
    survivor = physical(test, observer, target, "surviving-alias")
    expected_survivor = dict(b, storage_references=b["storage_references"]-1)
    need(survivor == expected_survivor,
         "alias geometry and data survive source-first release; one data owner is released")
    values = test.one((147, 1, 3, target), label="alias-read", readonly=True)
    need(values["payload"] == raw, "cross-representation alias logical bytes")
    copied = test.one((147, 1, 4, target), label="copy-surviving-alias")["value"]
    c = physical(test, observer, copied, "copied-alias")
    need(c["storage"] != b["storage"] and c["version_handle"] != b["version_handle"]
         and c["logical_hex"] == raw.hex(), "fresh copy after parent reclamation")
    test.release(target, "release-alias")
    test.release(copied, "release-copy")
    memory = observer.Memory(test.owner("all-reclaimed")["bytes"])
    need(memory.live_tensor_count() == 0 and not memory.geometry_holds(),
         "all mixed-representation ownership reclaimed")
    return dict(kind="cross-representation-alias", direction=direction, empty=empty)


def reset_case(test, wire, observer, dtype, keep):
    raw = struct.pack("<2f", 1.0, 2.0) if dtype == 0 else struct.pack("<2H", 0x3c00, 0x4000)
    shape = [1, 1, 1, 1, 2]
    strides = [2, 2, 2, 2, 1]
    root = test.one(create(wire, dtype, shape, strides, 2, raw), label="root-create")["value"]
    sibling = test.one(alias(wire, root, dtype, shape, strides, 2), label="alias-create")["value"]
    copied = test.one((147, 1, 4, root), label="copy-create")["value"]
    before = physical(test, observer, root, "root-before-reset")
    need(before["node"] == 1, "global retained-prefix test starts with descriptor one")
    test.one((33, keep), label="global-reset")
    memory = observer.Memory(test.owner("after-reset")["bytes"])
    need(memory.live_tensor_count() == keep and len(memory.geometry_holds()) == keep,
         "reset retains exactly the requested public prefix and geometry")
    for handle in (sibling, copied):
        test.one((147, 1, 2, handle), error=1, label="stale-transient-after-reset")
    if keep:
        after = physical(test, observer, root, "retained-root")
        expected_retained = dict(before, storage_references=before["storage_references"]-1)
        need(after == expected_retained,
             "retained geometry and data unchanged; transient alias releases one data owner")
        values = test.one((147, 1, 3, root), label="retained-root-read", readonly=True)
        need(values["payload"] == raw, "retained root remains readable")
        test.release(root, "release-retained-root")
    else:
        test.one((147, 1, 2, root), error=1, label="stale-root-after-reset")
    memory = observer.Memory(test.owner("released-all")["bytes"])
    need(memory.live_tensor_count() == 0 and not memory.geometry_holds(),
         "reset and final release leave no public Tensor or geometry hold")
    return dict(kind="global-reset", dtype=dtype, retained_prefix=keep)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--build-report", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--protocol", type=Path,
                        default=ROOT / "tests/wrapped_scalar_resource_review/portable07b/protocol.py")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    paths = [Path(__file__).resolve(), HERE / "compose.py", args.protocol,
             args.protocol.with_name("owner_client.py")]
    test_root = ROOT / "tests/rankn_tensor"
    paths += [test_root / name for name in ("qualify.py", "observer.py", "cases.py")]
    initial = {str(p.resolve()): sha(p.read_bytes()) for p in paths}
    report = dict(schema="heptatorch.rankn-tensor.native-scope.v1", status="FAIL",
                  native_executed=False, torch_executed=False, rows=[],
                  complete_upstream_contract_qualified=False, inputs=initial)
    active = None
    try:
        qualification = module(test_root / "qualify.py", "rankn_scope_qualification")
        wire = module(args.protocol, "rankn_scope_wire")
        observer = qualification.observe
        report["build"] = qualification.bind_build(args.build_report.resolve(), args.binary.resolve())
        composer = module(HERE / "compose.py", "rankn_scope_composer")
        candidate, admission = composer.compose(HERE.parent / "integrated_is_set_to1317_v1/aggregate.hepta")
        need(candidate == (args.build_report.parent / "runtime.hepta").read_bytes(),
             "executed image is built from this exact composed candidate")
        report["source_sha256"] = admission["source_sha256"]
        report["native_executed"] = True
        plans = []
        for rank in (5, 64):
            for name in GUARDS:
                plans.append((f"guard-rank{rank}-{name}", guard_case, (rank, name)))
        for direction in ("extended-to-inline", "inline-to-extended"):
            for empty in (False, True):
                plans.append((f"alias-{direction}-empty{int(empty)}", alias_case, (direction, empty)))
        for dtype in (0, 5):
            for keep in (0, 1):
                plans.append((f"reset-dtype{dtype}-keep{keep}", reset_case, (dtype, keep)))
        report["cases_planned"] = len(plans)
        for name, function, parameters in plans:
            active = qualification.Test(wire, args.binary.resolve(), args.output / name)
            row = function(active, wire, observer, *parameters)
            active.finish()
            row.update(id=name, status="PASS", frames=active.session.frames,
                       rollback_bytes=active.rollback_bytes, readonly_bytes=active.readonly_bytes)
            report["rows"].append(row)
            active = None
            dump(args.output / "progress.json", dict(cases_passed=len(report["rows"]),
                                                      cases_planned=len(plans), last=name))
        for path, digest in initial.items():
            need(sha(Path(path).read_bytes()) == digest, "source inputs stable throughout native run")
        report.update(status="PASS_NATIVE_SCOPE", cases_passed=len(report["rows"]),
                      frames=sum(r["frames"] for r in report["rows"]),
                      rollback_bytes=sum(r["rollback_bytes"] for r in report["rows"]),
                      readonly_bytes=sum(r["readonly_bytes"] for r in report["rows"]),
                      inputs_unchanged=True)
    except BaseException as error:
        if active is not None:
            report["failed_case"] = active.directory.name
            report["child_exit_after_failure"] = active.failure()
        report["error"] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
    dump(args.output / "report.json", report)
    print(json.dumps({k: v for k, v in report.items() if k not in ("rows", "inputs", "build")}, sort_keys=True))
    if report["status"] != "PASS_NATIVE_SCOPE":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
