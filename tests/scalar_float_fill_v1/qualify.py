#!/usr/bin/env python3
"""Execute native scalar204 against fresh Torch records, including full-Owner mutation checks."""
import argparse
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WIRE_SHA = "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9"


def need(condition, message):
    if not condition:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def source_inventory():
    paths = [HERE / "cases.py", HERE / "reference.py", HERE / "qualify.py",
             ROOT / "tests/differentiable_view_native_review/protocol.py",
             ROOT / "tests/differentiable_view_native_review/owner_client.py",
             ROOT / "tests/rankn_clone_fill_v1/physical.py",
             ROOT / "tests/rankn_views/observer.py", ROOT / "tests/rankn_tensor/observer.py"]
    result = {}
    for path in paths:
        raw = path.read_bytes()
        result[str(path.relative_to(ROOT))] = {"bytes": len(raw), "sha256": sha(raw)}
    return result


def load(path, name, expected=None):
    raw = path.read_bytes()
    if expected is not None:
        need(sha(raw) == expected, "complete fixed helper: " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


cases = load(HERE / "cases.py", "scalar204_input_recipes")


def create(wire, recipe):
    dtype = recipe["dtype"]
    if "shape" in recipe:
        shape, strides, offset = recipe["shape"], recipe["strides"], recipe["offset"]
        storage = recipe["storage_elements"]
        raw = bytes.fromhex(recipe["physical_hex"])
    else:
        shape, strides, offset = [recipe["numel"]], [1], 0
        storage = recipe["numel"]
        raw = bytes(storage * cases.WIDTH[dtype])
    geometry = struct.pack("<" + "Q" * (4 + 2 * len(shape)),
                           dtype, len(shape), offset, storage, *shape, *strides)
    return (147, 1, 1, wire.Payload(geometry), len(geometry), wire.Payload(raw), len(raw), 0)


def scalar_command(recipe, action, target, option):
    source = recipe["scalar"]
    return (204, 1, action, target, source["kind"], int(source["word_hex"], 16), option, 0)


class Run:
    def __init__(self, binary, output, wire, observer):
        self.wire, self.observer = wire, observer
        self.session = wire.Session(binary, directory=output / "transport")
        self.log = (output / "checks.jsonl").open("x")
        self.counts = dict(frames=0, owner_reads=0, readonly_checks=0,
                           rollback_checks=0, mutation_checks=0, metadata_checks=0)

    def owner(self, label):
        state = self.session.owner()
        self.counts["owner_reads"] += 1
        self.log.write(json.dumps(dict(kind="owner", label=label, frame=self.session.frames,
                                      bytes=state["length"], sha256=sha(state["bytes"])),
                                  sort_keys=True) + "\n")
        return state

    def memory(self, label):
        state = self.owner(label)
        return self.observer.Memory(state["bytes"])

    def call(self, commands, label, expected=0, readonly=False):
        before = self.owner(label + "/before") if expected or readonly else None
        packet = self.wire.packet(commands)
        raw = self.session.exchange(packet)
        status, records = self.wire.parse(raw)
        self.counts["frames"] += 1
        need(status == expected, (label, "status", status, expected))
        if expected or readonly:
            after = self.owner(label + "/after")
            need(before["bytes"] == after["bytes"] and before["length"] == after["length"],
                 (label, "complete Owner byte rollback/read-only"))
            if expected:
                need(before == after, (label, "refusal retains actual Owner identity"))
                self.counts["rollback_checks"] += 1
            else:
                self.counts["readonly_checks"] += 1
        if status:
            need(not records, (label, "no partial responses on failed transaction"))
        else:
            need(len(records) == len(commands) and
                 [r["opcode"] for r in records] == [c[0] for c in commands],
                 (label, "every successful response and opcode"))
        self.log.write(json.dumps(dict(kind="frame", label=label, frame=self.session.frames,
            expected_status=expected, observed_status=status, commands=len(commands),
            request_sha256=sha(packet), response_sha256=sha(raw)), sort_keys=True) + "\n")
        return records

    def observe(self, handle, label, opcode=147):
        before = self.owner(label + "/pre-query")
        query, read = self.call([(opcode, 1, 2, handle), (opcode, 1, 3, handle)], label + "/query")
        after = self.owner(label + "/post-query")
        need(before["bytes"] == after["bytes"], (label, "query preserves every Owner byte"))
        self.counts["readonly_checks"] += 1
        memory = self.observer.Memory(after["bytes"])
        tensor = memory.tensor(handle)
        expected = [1, tensor["dtype"], tensor["rank"], tensor["numel"], tensor["offset"],
                    tensor["storage_bytes"] // tensor["width"], tensor["storage"],
                    tensor["version_handle"], tensor["version"], int(tensor["requires_grad"]),
                    int(tensor["is_view"]), tensor["base_handle"], tensor["geometry_hold"],
                    tensor["geometry_bytes"], *tensor["shape"], *tensor["strides"]]
        need(query["value"] == read["value"] == handle and
             query["payload"] == struct.pack("<" + "Q" * len(expected), *expected) and
             read["payload"].hex() == tensor["logical_hex"],
             (label, "complete public metadata and logical bytes bind physical Tensor"))
        self.counts["metadata_checks"] += 1
        return memory, tensor

    def mutate(self, before, after, handle, expected_physical, label):
        tensor = before.tensor(handle)
        record, previous_data = before.storage(tensor["storage"])
        expected_data = bytes.fromhex(expected_physical)
        need(len(previous_data) == len(expected_data) == record[3], (label, "whole Storage extent"))
        expected = bytearray(before.raw)
        data_at = before.start + record[2]
        expected[data_at:data_at + len(expected_data)] = expected_data
        version_at = self.observer.base.BASE + 128 + (2 * before.slots +
                      (tensor["version_handle"] & 0xFFFFFF) - 1) * 64 + 16
        struct.pack_into("<Q", expected, version_at, tensor["version"] + 1)
        need(bytes(expected) == after.raw,
             (label, "only exact independently observed Storage bytes and one shared Version may change"))
        self.counts["mutation_checks"] += 1

    def release(self, handle, label, opcode=147):
        result, = self.call([(opcode, 1, 4 if opcode == 202 else 5, handle)], label + "/release")
        need(result["value"] == 1 and result["payload"] == b"", (label, "exact release acknowledgment"))
        memory = self.memory(label + "/released")
        memory.population([], [])
        self.call([(204, 1, 2, handle, 1, 1, 0, 0)], label + "/stale-fill", expected=1)

    def finish(self):
        self.session.finish()
        self.log.close()


def load_reference(directory):
    report = json.loads((directory / "report.json").read_text())
    raw = (directory / "observations.jsonl").read_bytes()
    need(report["status"] == "PASS_ACTUAL_TORCH_COLLECTION" and
         report["torch_version"] == "2.15.0+cpu" and report["threads"] == 1 and
         report["cpu_capability"] == "AVX2" and report["observations_sha256"] == sha(raw),
         "complete exact-version fresh actual CPU Torch reference")
    need(report["source_files"] == {name: sha((HERE / name).read_bytes())
                                    for name in ("cases.py", "reference.py")},
         "entire immutable oracle producer inputs")
    rows = [json.loads(line) for line in raw.splitlines()]
    expected = [(group, index, recipe) for group, population in
                (("standard", cases.standard_cases()), ("layout", cases.layout_cases()))
                for index, recipe in enumerate(population)]
    need(len(rows) == len(expected), "full fixed reference population; no dropped cases")
    for row, (group, index, recipe) in zip(rows, expected):
        need(row["group"] == group and row["index"] == index and row["input"] == recipe,
             "every complete original input recipe and ordering")
        need(row["status"] in ("success", "refused") and row["version_delta"] ==
             (1 if row["status"] == "success" else 0), "reference status and Version contract")
    return report, rows


def controls(run, rows):
    counts = dict(malformed=0, strict_leaf_refusals=0, leaf_no_grad_successes=0,
                  leaf_overflow_refusals=0, late_error_rollbacks=0)
    controls = [
        (204, 0, 1, 0, 1, 1, 1, 0), (204, 1, 0, 0, 1, 1, 1, 0),
        (204, 1, 3, 0, 1, 1, 1, 0), (204, 1, 1, 3, 1, 1, 1, 0),
        (204, 1, 1, 7, 1, 1, 1, 0), (204, 1, 1, 0, 0, 1, 1, 0),
        (204, 1, 1, 0, 3, 1, 1, 0), (204, 1, 1, 0, 5, 1, 1, 0),
        (204, 1, 1, 0, 6, 1, 1, 0), (204, 1, 1, 0, 1, 2, 1, 0),
        (204, 1, 1, 0, 1, cases.MASK, 1, 0), (204, 1, 1, 0, 1, 1, 1, 1),
        (204, 1, 2, 0, 4, cases.bits(1.0), 2, 0),
    ]
    for index, command in enumerate(controls):
        run.call([command], f"malformed-{index}", expected=7)
        counts["malformed"] += 1
    recipe = dict(dtype=2, numel=3, scalar=dict(kind=4, word_hex=f"{cases.bits(7.0):016x}"))
    result, = run.call([create(run.wire, recipe)], "late-error-create")
    handle = result["value"]
    run.call([scalar_command(recipe, 2, handle, 0),
              (204, 1, 2, handle, 4, 0x43E0000000000000, 0, 0)],
             "valid-fill-then-overflow", expected=7)
    counts["late_error_rollbacks"] += 1
    run.release(handle, "late-error")
    for dtype in (0, 4, 5, 6):
        recipe = dict(dtype=dtype, numel=3, scalar=dict(kind=4, word_hex=f"{cases.bits(1.0):016x}"))
        result, = run.call([create(run.wire, recipe)], f"leaf-{dtype}/create")
        handle = result["value"]
        enabled, = run.call([(202, 1, 1, handle)], f"leaf-{dtype}/enable")
        need(enabled["value"] == handle, "strict leaf enable keeps handle")
        before, tensor = run.observe(handle, f"leaf-{dtype}/before", 202)
        need(tensor["requires_grad"] is True, "actual strict leaf flag")
        run.call([scalar_command(recipe, 2, handle, 0)], f"leaf-{dtype}/ordinary-refusal", expected=5)
        run.call([(204, 1, 2, handle, 4, cases.bits(1e100), 0, 0)],
                 f"leaf-{dtype}/autograd-before-conversion", expected=5)
        counts["strict_leaf_refusals"] += 2
        result, = run.call([scalar_command(recipe, 2, handle, 1)], f"leaf-{dtype}/no-grad-fill")
        need(result["value"] == 1 and result["payload"] == b"", "no new public handle on successful fill")
        after, changed = run.observe(handle, f"leaf-{dtype}/after", 202)
        reference = next(row for row in rows if row["group"] == "standard" and row["input"] == recipe)
        need(reference["status"] == "success" and changed["logical_hex"] == reference["logical_hex"],
             "strict leaf no-grad fill matches the actual Torch scalar conversion")
        run.mutate(before, after, handle, reference["physical_hex"], f"leaf-{dtype}")
        counts["leaf_no_grad_successes"] += 1
        if dtype != 4:
            run.call([(204, 1, 2, handle, 4, cases.bits(1e100), 1, 0)],
                     f"leaf-{dtype}/no-grad-overflow", expected=7)
            counts["leaf_overflow_refusals"] += 1
        run.release(handle, f"leaf-{dtype}", 202)
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    test_sources = source_inventory()
    reference, rows = load_reference(args.reference.resolve(strict=True))
    build = json.loads(args.build_report.read_text())
    binary_sha = sha(args.binary.read_bytes())
    need(build["status"] == "PASS_NATIVE_BUILD_ONLY" and
         build["native_sha256"] == binary_sha and build["functions"] >= 1899 and
         not build["objects_reused"] and build["all_inputs_unchanged"],
         "fresh actual native successor build and exact executable identity")
    wire = load(ROOT / "tests/differentiable_view_native_review/protocol.py",
                "scalar204_frozen_wire", WIRE_SHA)
    observer = load(ROOT / "tests/rankn_clone_fill_v1/physical.py", "scalar204_physical_reader").reader()
    run = Run(args.binary.resolve(strict=True), output, wire, observer)
    counts = dict(standard_cases=0, layout_cases=0, conversion_calls=0,
                  conversion_successes=0, conversion_refusals=0, fill_calls=0,
                  fill_successes=0, fill_refusals=0)
    active = None
    active_group = None
    try:
        run.call([], "initialize")
        for row in rows:
            recipe = row["input"]
            group = row["group"]
            label = f'{group}-{row["index"]}'
            if group == "standard":
                current_group = (recipe["dtype"], recipe["numel"])
                if active is not None and current_group != active_group:
                    run.release(active, label + "/previous-standard")
                    active = None
                if active is None:
                    result, = run.call([create(wire, recipe)], label + "/create")
                    active = result["value"]
                    active_group = current_group
                expected = 0 if row["status"] == "success" else 7
                replies = run.call([scalar_command(recipe, 1, recipe["dtype"], recipe["numel"])],
                                   label + "/convert", expected=expected, readonly=not expected)
                counts["conversion_calls"] += 1
                counts["conversion_successes" if expected == 0 else "conversion_refusals"] += 1
                if replies and recipe["numel"]:
                    word = bytes.fromhex(row["logical_hex"])[:cases.WIDTH[recipe["dtype"]]]
                    need(replies[0]["value"] == int.from_bytes(word, "little") and
                         replies[0]["payload"] == b"", (label, "actual independent Torch conversion word"))
                counts["standard_cases"] += 1
            else:
                if active is not None:
                    run.release(active, label + "/previous")
                result, = run.call([create(wire, recipe)], label + "/create")
                active = result["value"]
                active_group = None
                counts["layout_cases"] += 1
            before, original = run.observe(active, label + "/before")
            before.population([active], [active])
            expected = 0 if row["status"] == "success" else 7
            replies = run.call([scalar_command(recipe, 2, active, 0)], label + "/fill", expected=expected)
            counts["fill_calls"] += 1
            counts["fill_successes" if expected == 0 else "fill_refusals"] += 1
            after, result_tensor = run.observe(active, label + "/after")
            after.population([active], [active])
            need(result_tensor["version"] == original["version"] + row["version_delta"],
                 (label, "exact actual shared Version increment"))
            if expected:
                need(before.raw == after.raw, (label, "complete refused mutation rollback"))
            else:
                need(replies[0]["value"] == 1 and replies[0]["payload"] == b"",
                     (label, "scalar acknowledgment, no new public Tensor reference"))
                need(result_tensor["logical_hex"] == row["logical_hex"] and
                     result_tensor["physical_hex"] == row["physical_hex"],
                     (label, "all actual Torch output bytes including gaps/overlap"))
                run.mutate(before, after, active, row["physical_hex"], label)
        if active is not None:
            run.release(active, "last-case")
            active = None
        additional = controls(run, rows)
        run.finish()
        need(sha(args.binary.read_bytes()) == binary_sha, "executable unchanged after every native call")
        need(source_inventory() == test_sources, "all test producers and physical readers unchanged")
        need("torch" not in sys.modules, "native gate must not import Torch")
        report = {
            "schema": "heptatorch.scalar-float-fill.native.v1", "status": "PASS_NATIVE_SCALAR_CONVERSION_AND_FILL",
            "binary_sha256": binary_sha, "source_sha256": build["source_sha256"],
            "build_report_sha256": sha(args.build_report.read_bytes()), "counts": counts,
            "controls": additional, "physical_checks": run.counts,
            "reference_report_sha256": sha((args.reference / "report.json").read_bytes()),
            "reference_observations_sha256": reference["observations_sha256"],
            "reference_version": reference["torch_version"], "physical_reader": observer.admission,
            "test_source_files": test_sources, "all_test_inputs_unchanged": True,
            "wire_requests_responses_retained": True,
            "complete_owner_bytes_checked_during_execution": True,
            "complete_owner_bytes_archive_replayed": False,
            "native_executed": True, "torch_imported_by_native_gate": False,
            "new_frontend_host_conversion_required": False, "full_autograd": False,
            "original_fill_autograd_view_holds": [36, 37, 38, 39],
            "full_pytorch_rewrite_complete": False,
        }
        (output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
        print(json.dumps(report, sort_keys=True))
    except BaseException:
        (output / "failure.json").write_text(json.dumps(dict(status="FAIL_NATIVE_SCALAR_FLOAT_FILL",
            counts=counts, physical_checks=run.counts, traceback=traceback.format_exc()), indent=2) + "\n")
        try:
            run.finish()
        except BaseException:
            pass
        raise


if __name__ == "__main__":
    main()
