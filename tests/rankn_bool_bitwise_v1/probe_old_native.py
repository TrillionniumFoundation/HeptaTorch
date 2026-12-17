#!/usr/bin/env python3
"""Retain the concrete old opcode158 Bool refusals with entire Owner rollback."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = "0521a8013d721af4965831331d06ad29433d5fd67c9c75b06fadd6a827745503"
NATIVE = "021c12e443ff88a63fcd1e683ededc72d94353053539ffc48dc280d4d33a92a5"


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def identity(path):
    raw = Path(path).read_bytes()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    assert identity(args.binary)["sha256"] == NATIVE and identity(args.source)["sha256"] == SOURCE
    args.output.mkdir(parents=True, exist_ok=False)
    s = load(ROOT / "tests/rankn_index_views/support.py", "bool_bitwise_old_native_support")
    s.pin_helpers()
    wire = s.load("tests/differentiable_view_native_review/protocol.py", "bool_bitwise_old_wire")
    observer = s.load("tests/rankn_views/observer.py", "bool_bitwise_old_owner")
    storage = s.load("tests/rankn_views/owner_cas.py", "bool_bitwise_old_cas")
    cas = storage.Writer(args.output / "owner-cas")
    run = s.Run(args.binary.resolve(), args.output / "native", cas, wire, observer)
    rows = []
    inputs = dict(source=identity(args.source), binary=identity(args.binary),
        producers={str(p.relative_to(ROOT)): identity(p) for p in [Path(__file__), ROOT / "tests/rankn_index_views/support.py",
            *[ROOT / p for p in s.PINS]]})
    s.save(args.output / "inputs.json", inputs)
    for relative, pin in inputs["producers"].items():
        path = args.output / "producer" / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes((ROOT / relative).read_bytes())
        assert identity(path) == pin
    try:
        run.call([], label="initialize")
        integers = [0, -1, -2, 1, -(1 << 63), (1 << 63) - 1, -3, 2]
        recipes = [dict(dtype=1, physical_hex="0001027f80ff0002"),
                   dict(dtype=2, physical_hex=struct.pack("<8q", *integers).hex())]
        handles = []
        for index, row in enumerate(recipes):
            row.update(shape=[1, 1, 1, 1, 8], strides=[8, 8, 8, 8, 1], offset=0, storage_elements=8)
            result = run.call([s.create(wire, row)], label="input-" + str(index))
            handles.append(result[0]["value"])
            observer.Memory(run.owner("after-input-" + str(index))["bytes"]).population(handles, handles)
        for pair in ((0, 0), (0, 1), (1, 0)):
            for action in (1, 2, 3):
                run.call([(158, 1, action, handles[pair[0]], handles[pair[1]], 0, 0, 0)],
                         label="retained-refusal-%d-%d-action%d" % (*pair, action), error=7)
                rows.append(dict(dtypes=[recipes[pair[0]]["dtype"], recipes[pair[1]]["dtype"]],
                    action=action, native_status=7, actual_Torch_expected_success=True,
                    complete_Owner_rollback_checked=True))
        run.call([(147, 1, 5, handle) for handle in handles], label="release-inputs")
        observer.Memory(run.owner("reclaimed")["bytes"]).population([], [])
        finished = run.finish()
        assert identity(args.binary) == inputs["binary"] and identity(args.source) == inputs["source"]
        report = dict(status="RETAINED_NINE_REAL_OLD_BOOL_BITWISE_REFUSALS", source_sha256=SOURCE,
            native_sha256=NATIVE, cases=rows, original_input_recipes=recipes, session=finished,
            owner_cas=cas.report(), full_contract_qualified=False, new_native_executed=False)
        s.save(args.output / "report.json", report)
        print(json.dumps(dict(status=report["status"], refused=len(rows), frames=finished["frames"])))
    except BaseException:
        run.failure()
        s.save(args.output / "failure.json", dict(traceback=traceback.format_exc(), observations=rows))
        raise


if __name__ == "__main__":
    main()
