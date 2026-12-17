#!/usr/bin/env python3
"""Observe actual leaf AD graph availability; never grants full runtime qualification."""
import argparse
import gzip
import hashlib
import importlib.util
import itertools
import json
import math
import os
from pathlib import Path
import shutil
import struct
import sys
import time
import traceback

ROOT = Path("/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch")
SOURCE_SHA = "e135fa0aa01a23ee6cd68352cbaae0ce773286c11445150db190b869ecd8a2a9"
RAW_SHA = "2e627d2e54b8ce77a19ef480c0ea0fbacf7f6e30fac82c3637ffa5f79032fa12"
REPORT_SHA = "06cd4b2d660d44959da096cc74a6fc5966bb2450dd4ba2513d470ff297d64214"
PINS = {
    "tests/rankn_inplace_not_v1/common.py": "792b7aa3e04952ef4082d1ca3babc028a41dc0ebec6a7046b600d0914f327806",
    "tests/rankn_tensor/observer.py": "59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547",
    "tests/differentiable_view_native_review/protocol.py": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9",
}
DTYPE = {0: "torch.float32", 4: "torch.float64", 5: "torch.float16", 6: "torch.bfloat16"}
WIDTH = {0: 4, 4: 8, 5: 2, 6: 2}


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def identity(path):
    path = Path(path)
    first = path.lstat()
    need(path.is_file() and not path.is_symlink() and first.st_nlink == 1, "ordinary input " + str(path))
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    last = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(first, k) == getattr(last, k) for k in fields), "stable whole input " + str(path))
    return dict(bytes=last.st_size, sha256=digest)


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def save(path, value):
    with Path(path).open("x") as stream:
        json.dump(value, stream, sort_keys=True, indent=2)
        stream.write("\n")


def create(wire, dtype, shape, strides, offset, raw):
    need(len(raw) % WIDTH[dtype] == 0, "whole literal input elements")
    words = [dtype, len(shape), offset, len(raw) // WIDTH[dtype], *shape, *strides]
    geometry = struct.pack("<" + "Q" * len(words), *words)
    return (147, 1, 1, wire.Payload(geometry), len(geometry), wire.Payload(raw), len(raw), 0)


def observed_tensor(base, state, token):
    memory = base.Memory(state["bytes"])
    row = memory.row(1, token)
    node = memory.node(row[6])
    need(node[24] == token and node[25] > 0 and node[30] == node[38] == 1, "actual public descriptor")
    need(row[2:5] == node[27:30] and node[0] <= 2 and node[72] in WIDTH, "complete low-rank typed binding")
    shape = list(node[12:12 + node[0]])
    strides = list(node[16:16 + node[0]])
    width = WIDTH[node[72]]
    storage, physical = memory.storage(node[27])
    version = memory.row(3, node[28])
    need(math.prod(shape) == node[1] and node[29] % width == 0, "complete shape and aligned offset")
    need(storage[5] > 0 and storage[6] > 0 and storage[7] == 0 and version[3] > 0, "live actual resources")
    offset = node[29] // width
    logical = []
    for coordinates in itertools.product(*(range(n) for n in shape)):
        at = width * (offset + sum(i * step for i, step in zip(coordinates, strides)))
        need(0 <= at <= len(physical) - width, "every actual logical address")
        logical.append(physical[at:at + width].hex())
    value = dict(dtype=DTYPE[node[72]], element_bytes=width, shape=shape, strides=strides,
        numel=node[1], offset=offset, logical_words=logical, physical_hex=physical.hex(),
        version=version[2], requires_grad=bool(node[4]))
    return dict(snapshot=value, descriptor=list(node), tensor_row=list(row), storage_row=list(storage),
        version_row=list(version), descriptor_index=row[6], token=token,
        graph_present=node[5] != 0, public_count=node[25])


def comparison(observed, expected):
    actual = observed["snapshot"]
    # HIA operation identifiers and Python grad_fn class names have different representations.
    names = tuple(actual)
    mismatches = {name: dict(actual=actual[name], expected=expected[name])
                  for name in names if actual[name] != expected[name]}
    return dict(all_ten_snapshot_fields_match=not mismatches, compared_fields=list(names),
        mismatches=mismatches, Python_grad_fn_class_name_compared=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("binary", "source", "build_report", "reference", "reference_report", "output"):
        parser.add_argument("--" + name.replace("_", "-"), type=Path, required=True)
    parser.add_argument("--expected-native-sha256", required=True)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.dont_write_bytecode and __debug__, "isolated actual observation")
    need(not args.output.exists(), "fresh complete diagnostic output")
    need(shutil.disk_usage(args.output.parent).free >= 2 << 30, "explicit diagnostic disk floor")
    common_path = ROOT / "tests/rankn_inplace_not_v1/common.py"
    common = load(common_path, "actual_ad_probe_complete_common")
    modules = common.helpers()
    base = load(ROOT / "tests/rankn_tensor/observer.py", "actual_ad_probe_original_physical_primitives")
    for relative, pin in PINS.items():
        if pin is not None:
            need(identity(ROOT / relative)["sha256"] == pin, "whole original physical reader")
    source_paths = {Path(__file__), common_path, args.binary, args.source, args.build_report,
        args.reference, args.reference_report, *(ROOT / name for name in common.PINS)}
    inputs = {str(path): identity(path) for path in source_paths}
    need(inputs[str(args.source)]["sha256"] == SOURCE_SHA, "actual whole typed-training in-place candidate aggregate")
    need(inputs[str(args.binary)]["sha256"] == args.expected_native_sha256, "actual cold native ELF")
    need(inputs[str(args.reference)] == dict(bytes=129336, sha256=RAW_SHA), "complete original 48-row gzip")
    need(inputs[str(args.reference_report)] == dict(bytes=47031, sha256=REPORT_SHA), "complete actual reference report")
    reference_report = json.loads(args.reference_report.read_bytes())
    need(reference_report["cases"] == 48 and reference_report["outputs"]["observations.jsonl.gz"] ==
         inputs[str(args.reference)], "whole original report binds the exact original gzip")
    with gzip.open(args.reference, "rt", encoding="utf-8") as stream:
        rows = [json.loads(line) for line in stream]
    need(len(rows) == 48 and len({row["id"] for row in rows}) == 48, "all original rows through gzip EOF")
    planned = [row for row in rows if row["original_recipe"]["mode"] == "leaf"]
    need(len(planned) == 12 and {row["original_recipe"]["dtype"] for row in planned} == set(DTYPE), "explicit twelve-leaf probe")
    args.output.mkdir(mode=0o700)
    (args.output / "sessions").mkdir()
    cas = modules["cas"].Writer(args.output / "owner-cas")
    save(args.output / "inputs.json", inputs)
    save(args.output / "scope.json", dict(cases=12, literal_original_rows=48,
        mode="leaf", geometries=["scalar", "vector", "holes"], dtypes=list(DTYPE),
        native_executed=True, runtime_qualified=False, full_cold_ancestry_admission_executed=False,
        physical_H_Oracle_admission="COMPLETE_ACTUAL_H_CAPTURE_BOUND", original_reference_origin="FRESH_H_ACTUAL_CAPTURE",
        original_reference_file_hashes_checked=True, full_48_case_gate=False,
        complete_AD_owner_semantic_model=False))
    results = []
    started = time.monotonic()
    current = None
    try:
        for index, row in enumerate(planned):
            need(time.monotonic() - started < 480, "finite twelve-case probe deadline")
            need(shutil.disk_usage(args.output.parent).free >= 1 << 30, "diagnostic disk reserve")
            used = sum(p.stat().st_size for p in args.output.rglob("*") if p.is_file())
            need(used < 64 << 20, "finite retained diagnostic output cap")
            path = args.output / "sessions" / f"case-{index:02d}"
            path.mkdir()
            current = modules["wire"].Session(args.binary, directory=path / "transport")
            events, gaps, held, graphs = [], [], [], {}
            backward_results = []
            frames = (path / "frames.jsonl").open("x")
            def owner(label):
                state = current.owner()
                events.append(dict(label=label, owner_sha256=cas.put(state["bytes"]), pointer=state["pointer"],
                    length=state["length"], live=state["live"], frame=current.frames))
                return state
            def call(label, commands):
                before = owner(label + "-before")
                request = modules["wire"].packet(commands)
                response = current.exchange(request)
                status, records = modules["wire"].parse(response)
                after = owner(label + "-after")
                if status:
                    need(not records and before == after, "every actual refusal retains the complete committed Owner")
                else:
                    need(len(records) == len(commands) and [x["opcode"] for x in records] == [x[0] for x in commands],
                         "all actual successful response records")
                record = dict(label=label, status=status, frame=current.frames, request_sha256=hashlib.sha256(request).hexdigest(),
                    response_sha256=hashlib.sha256(response).hexdigest(), complete_refusal_rollback=(before == after) if status else None,
                    response_records=[dict(x, payload=x["payload"].hex()) for x in records])
                frames.write(json.dumps(record, sort_keys=True) + "\n");frames.flush()
                return status, records, before, after
            recipe = row["original_recipe"]
            status, records, _, _ = call("literal-root", [create(modules["wire"], recipe["dtype"], recipe["shape"],
                recipe["strides"], recipe["offset"], bytes.fromhex(recipe["physical_hex"]))])
            need(status == 0, "existing literal root constructor")
            leaf = records[0]["value"];held.append(leaf)
            status, _, _, after = call("enable-existing-leaf", [(202, 1, 1, leaf, 0, 0, 0, 0)])
            if status:
                gaps.append(dict(stage="leaf-enable", actual_status=status, actual_reference_status="success"))
            else:
                observed = observed_tensor(base, after, leaf)
                initial = comparison(observed, row["initial"]["value"])
                if not initial["all_ten_snapshot_fields_match"]:
                    gaps.append(dict(stage="initial", comparison=initial))
                seed_snap = row["initial"]["seed"]
                status, records, _, _ = call("literal-seed", [create(modules["wire"], recipe["dtype"],
                    seed_snap["shape"], seed_snap["strides"], seed_snap["offset"], bytes.fromhex(seed_snap["physical_hex"]))])
                need(status == 0, "literal explicit seed");seed = records[0]["value"];held.append(seed)
                for phase, coefficient in (("before", 3), ("after-first", 5), ("after-second", 7)):
                    for operation in ("constant", "saved"):
                        label = phase + "-" + operation
                        expected = next(x for x in row["graph_events"] if x["label"] == label)
                        if operation == "constant":
                            code = {0: {3:0x40400000,5:0x40a00000,7:0x40e00000},
                                    4: {3:0x4008000000000000,5:0x4014000000000000,7:0x401c000000000000},
                                    5: {3:0x4200,5:0x4500,7:0x4700},6:{3:0x4040,5:0x40a0,7:0x40e0}}[recipe["dtype"]][coefficient]
                            raw = code.to_bytes(WIDTH[recipe["dtype"]], "little")
                            status, records, _, _ = call(label + "-typed-constant", [create(modules["wire"], recipe["dtype"], [], [], 0, raw)])
                            need(status == 0, "literal same-dtype constant input")
                            constant = records[0]["value"];held.append(constant)
                            command = (2, 3, leaf, constant, 0, 0, 0, 0)
                        else:
                            command = (3, 16, leaf, 0, 0, 0, 0, 0)
                        status, records, _, after = call(label + "-graph", [command])
                        if status:
                            gaps.append(dict(stage=label, actual_status=status, actual_reference_status="success"))
                        else:
                            token = records[0]["value"];graphs[label] = token;held.append(token)
                            observed = observed_tensor(base, after, token)
                            check = comparison(observed, expected["target"])
                            if not check["all_ten_snapshot_fields_match"] or not observed["graph_present"]:
                                gaps.append(dict(stage=label, comparison=check, graph_present=observed["graph_present"]))
                    if phase != "after-second":
                        mutation = row["mutations"][0 if phase == "before" else 1]
                        status, records, before, after = call(phase + "-logical_not_", [(60028, 1, 1, leaf, 0, 0, 0, 0)])
                        if status:
                            gaps.append(dict(stage=phase + "-logical_not_", actual_status=status, actual_reference_status="success"))
                        else:
                            need(records == [dict(opcode=60028, value=leaf, payload=b"")], "same canonical public handle")
                            memory = base.Memory(before["bytes"]);node = memory.node(memory.row(1,leaf)[6])
                            storage = memory.row(2,node[27]);projected = bytearray(before["bytes"])
                            physical = bytes.fromhex(mutation["after"]["value"]["physical_hex"])
                            first = memory.start + storage[2]
                            need(len(physical) == storage[3] and before["length"] == after["length"], "same whole Storage and Owner")
                            projected[first:first + storage[3]] = physical
                            at = base.BASE + 128 + ((3 - 1) * memory.slots + (node[28] & 0xffffff) - 1) * 64 + 16
                            struct.pack_into("<Q", projected, at, mutation["after"]["value"]["version"])
                            need(bytes(projected) == after["bytes"], "all graph and other Owner bytes preserved except exact literal Storage and one Version word")
                            check = comparison(observed_tensor(base, after, leaf), mutation["after"]["value"])
                            if not check["all_ten_snapshot_fields_match"]:
                                gaps.append(dict(stage=phase + "-logical_not_-snapshot", comparison=check))
                backward_results = []
                for expected in row["backwards"]:
                    label = expected["label"]
                    if label != "direct-subject-accumulate":
                        status, _, _, _ = call(label + "-clear", [(92, leaf, 0)])
                        if status:
                            gaps.append(dict(stage=label + "-clear", actual_status=status))
                    target = leaf if label.startswith("direct-subject") else graphs.get(label)
                    if target is None:
                        backward_results.append(dict(label=label, status="BLOCKED_BY_UNAVAILABLE_GRAPH"))
                        continue
                    status, _, _, after = call(label + "-backward", [(57, target, seed, 1)])
                    record = dict(label=label, actual_status=status, reference_status=expected["status"],
                        native_error_classification_complete=False)
                    if (status == 0) != (expected["status"] == "success"):
                        gaps.append(dict(stage=label + "-backward", actual_status=status, reference_status=expected["status"]))
                    status_grad, records, _, after_grad = call(label + "-gradient", [(91, leaf)])
                    record["gradient_get_status"] = status_grad
                    if status_grad:
                        gaps.append(dict(stage=label + "-gradient-get", actual_status=status_grad))
                    else:
                        gradient = records[0]["value"]
                        wanted = expected["after"]["leaf_gradient"]
                        if bool(gradient) != (wanted is not None):
                            gaps.append(dict(stage=label + "-gradient-presence", actual=bool(gradient), expected=wanted is not None))
                        elif gradient:
                            record["gradient_snapshot"] = comparison(observed_tensor(base, after_grad, gradient), wanted["snapshot"])
                            if not record["gradient_snapshot"]["all_ten_snapshot_fields_match"]:
                                gaps.append(dict(stage=label + "-gradient-snapshot", comparison=record["gradient_snapshot"]))
                            status_release, _, _, _ = call(label + "-release-gradient", [(41, gradient)])
                            if status_release:
                                gaps.append(dict(stage=label + "-release-gradient", actual_status=status_release))
                    backward_results.append(record)
            for token in reversed(held):
                status, _, _, _ = call("release-" + str(token), [(41, token)])
                if status:
                    gaps.append(dict(stage="release", token=token, actual_status=status))
            final = owner("final-complete-owner")
            current.finish();frames.close()
            terminal = dict(exit_code=current.exit_code, stdin_EOF=True, stdout_EOF=True, stderr_EOF=True,
                complete_transport_finish_returned=True, frames=current.frames)
            current = None
            result = dict(id=row["id"], original_recipe=recipe, observations=events, gaps=gaps,
                backward=backward_results, terminal=terminal,
                final_owner_sha256=hashlib.sha256(final["bytes"]).hexdigest(), full_runtime_qualification=False)
            save(path / "result.json", result);results.append(result)
            print(json.dumps(dict(case=row["id"], completed=len(results), observed_gaps=len(gaps))), flush=True)
        need(all(identity(Path(path)) == pin for path,pin in inputs.items()), "all exact whole inputs unchanged")
        report = dict(schema="heptatorch.typed-training-inplace.actual-twelve-leaf-probe.v1",
            status="OBSERVED_ALL_TWELVE_LEAF_DIAGNOSTICS_WITHOUT_QUALIFICATION",
            cases=len(results), total_observed_gaps=sum(len(r["gaps"]) for r in results), results=results,
            inputs=inputs, all_complete_inputs_unchanged=True, owner_cas=cas.report(),
            actual_Torch_executed=False, full_48_case_native_gate=False, runtime_qualified=False,
            complete_AD_owner_semantic_model=False, full_pytorch_rewrite_complete=False)
        save(args.output / "report.json", report)
        print(json.dumps(dict(status=report["status"], cases=len(results), observed_gaps=report["total_observed_gaps"])), flush=True)
    except BaseException:
        if current is not None:
            current.close_input()
            until = time.monotonic() + 5
            while current.poll() is None and time.monotonic() < until:
                time.sleep(.005)
            if not frames.closed:
                frames.close()
        save(args.output / "failure.json", dict(status="FAIL_ACTUAL_LEAF_DIAGNOSTIC_RETAINED",
            completed_cases=len(results), traceback=traceback.format_exc(), runtime_qualified=False))
        raise


if __name__ == "__main__":
    main()
