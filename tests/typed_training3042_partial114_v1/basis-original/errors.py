#!/usr/bin/env python3
"""Compare native HIA unary-input matmul with the frozen actual PyTorch observations."""
import argparse
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent
SOURCE = "641993b6bb66c198814ef2cd96a6dccf76be2cf0ebff7339a82c89d6133dc786"
NATIVE = "504f9b2a48c9215ee9e933752b80c3bb9b619fbecf71a450f865f73e4e27fdbf"


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def dump(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2) + "\n")


def module(directory, name):
    spec = importlib.util.spec_from_file_location("f64_unary_matmul_" + name, directory / (name + ".py"))
    result = importlib.util.module_from_spec(spec); spec.loader.exec_module(result)
    return result


def execute(binary, output, spec, reference, modules):
    wire, memory, lifetime, probe = modules
    n = probe.Observer(binary, output, wire, memory, lifetime)
    row = dict(name=spec["name"], status="FAIL", differences=[], error=None, cycles=[])
    tensors, handles, held, previous = {}, [], [], {}

    def add(handle):
        if handle and handle not in handles:
            handles.append(handle)
        return handle

    def compare(actual, expected, context):
        if isinstance(actual, dict) and "node_words" in actual:
            actual = {key: value for key, value in actual.items() if key != "node_words"}
        if actual != expected:
            if isinstance(actual, dict) and isinstance(expected, dict):
                for key in sorted(set(actual) | set(expected)):
                    if actual.get(key) != expected.get(key):
                        row["differences"].append(dict(context=context, field=key, actual=actual.get(key), expected=expected.get(key)))
            else:
                row["differences"].append(dict(context=context, actual=actual, expected=expected))

    def tensor(shape, values, requires):
        handle, _ = n.create(dict(dtype=4, shape=shape, values=values, requires=int(requires)))
        return add(handle)

    def seed_for(handle):
        snapshot = n.tensor(handle)
        return tensor(snapshot["shape"], [1.0] * snapshot["numel"], False)

    try:
        for item in spec["inputs"]:
            tensors[item["id"]] = tensor(item["shape"], item["values"], item["requires"])
        before = lifetime.capture(memory, n.after["bytes"])
        for item in spec["nodes"]:
            parent = tensors[item["input"]]; op = item["operation"]
            command = (18, parent) if op == 17 else (3, op, parent)
            handle = add(n.one(command)["value"]); tensors[item["id"]] = handle
            snapshot = n.tensor(handle)
            if snapshot["requires_grad"]:
                need(n.one((93, handle))["value"] == 1 and n.one((94, handle))["value"] == 1, "retained input node")
        guard = spec["guard"]
        if guard and guard["kind"] == "freed":
            target = tensors[guard["target"]]; seed = seed_for(target)
            need(n.one((57, target, seed, 0))["value"] == 1, "consume original input graph before matmul")
        y = add(n.one((32, tensors[spec["left"]], tensors[spec["right"]]))["value"])
        need(n.one((93, y))["value"] == 1, "retain matmul output")
        tensors["y"] = y
        if guard and guard["kind"] in ("saved", "unsaved"):
            alias = add(n.one((19, tensors[guard["target"]]))["value"])
            word = struct.unpack("<Q", struct.pack("<d", guard["value"]))[0]
            need(n.one((201, 1, 1, alias, word, 0))["value"] == 1, "public fill returns its protocol success boolean")
        row["forward"] = {name: n.tensor(handle) for name, handle in tensors.items()}
        for name, snapshot in row["forward"].items():
            compare(snapshot, reference["forward"][name], "forward/" + name)
        if guard and guard["status"]:
            row["gradients_before_rejection"] = {}
            for name, target in tensors.items():
                gradient = add(n.one((91, target))["value"])
                snapshot = n.tensor(gradient) if gradient else None
                row["gradients_before_rejection"][name] = snapshot
                compare(snapshot, reference["gradients_before_backward"][name], "before-rejection/" + name)
        seed = seed_for(y)
        for cycle in range(spec["attempts"]):
            header, records = n.issue(wire.packet([(58, y, seed, int(spec["retain"]))]), "partial-unary-matmul-backward")
            need(header == 0 and len(records) == 1 and records[0]["opcode"] == 58, "existing command58 successful envelope")
            status = records[0]["value"]
            payload = struct.unpack("<4Q", records[0]["payload"])
            need(payload[0] == status, "runtime error equals payload error")
            # A root that failed its own Saved check has not completed and has
            # not released Saved roles. Its retry repeats the Version failure.
            # A completed root was released before a later input failed.
            expected_payload = spec["expected_payload"] if cycle == 0 or spec["expected_payload"][1] == 0 else [10, 0, 0, 25]
            compare(list(payload), expected_payload, "partial-execution-payload")
            expected_status = expected_payload[0]
            compare(status, expected_status, "backward/status")
            expected = reference["cycles"][cycle]
            compare(bool(status), bool(expected["exception"]), "actual-reference/exception")
            message = expected["exception"]["message"]
            need((expected_status == 6 and "version" in message)
                 or (expected_status == 10 and "backward through the graph a second time" in message),
                 "payload error kind agrees with the fixed actual exception")
            group = dict(status=status, payload=list(payload), gradients={})
            for name, target in tensors.items():
                gradient = add(n.one((91, target))["value"])
                if not gradient:
                    group["gradients"][name] = None
                    compare(None, expected["gradients"][name], f"cycle{cycle}/{name}")
                    continue
                snapshot = n.tensor(gradient)
                same = None if name not in previous else previous[name] == gradient
                group["gradients"][name] = dict(snapshot=snapshot, same_as_previous=same)
                wanted = expected["gradients"][name]
                if wanted is None:
                    compare("present", "absent", f"cycle{cycle}/{name}")
                else:
                    compare(snapshot, wanted["snapshot"], f"cycle{cycle}/{name}/snapshot")
                    compare(same, wanted["same_as_previous"], f"cycle{cycle}/{name}/gradient-identity")
                previous[name] = gradient
            row["cycles"].append(group)
            if cycle == 0:
                for name in spec["clear"]:
                    if name in tensors and name in previous:
                        held.append((name, previous[name]))
                        need(n.one((92, tensors[name], 0))["value"] == 1 and n.one((91, tensors[name]))["value"] == 0,
                             "clear gradient binding while keeping the previous public object")
        row["held"] = [dict(name=name, snapshot=n.tensor(handle)) for name, handle in held]
        compare(len(row["held"]), len(reference["held"]), "held-count")
        for actual, expected in zip(row["held"], reference["held"]):
            compare(actual["name"], expected["name"], "held-name")
            compare(actual["snapshot"], expected["snapshot"], "held/" + actual["name"])
        if not (guard and guard["status"]):
            header, records = n.issue(wire.packet([(58, y, seed, 0)]), "partial-backward-after-free")
            need(header == 0 and len(records) == 1, "partial after-free envelope commits output retain hook")
            status = records[0]["value"]
            compare(status, 10, "backward-after-free/status")
            need(struct.unpack("<4Q", records[0]["payload"]) == (10, 0, 0, 25), "root failed before any successful application")
            compare(bool(reference["after_free_exception"]), True, "reference-after-free")
        while handles:
            n.one((41, handles.pop()))
        need(n.one((53,))["value"] == 1, "original whole-Owner audit")
        final = lifetime.finish(memory, n.after["bytes"], before)
        row["complete_owner_lifetime"] = dict(counts=final["counts"], owner_sha256=final["owner_sha256"],
                                               allocated_descriptors=final["allocated_descriptor_count"])
        row["status"] = "PASS" if not row["differences"] else "FAIL"
    except BaseException:
        row["error"] = traceback.format_exc()
    finally:
        if handles:
            for handle in reversed(handles):
                try:
                    n.one((41, handle))
                except BaseException:
                    row.setdefault("cleanup_errors", []).append(traceback.format_exc()); break
        try:
            n.finish()
        except BaseException:
            row["finish_error"] = traceback.format_exc(); row["status"] = "FAIL"
        row.update(frames=len(n.frames), owners=2 * len(n.frames), actual_native_pid=n.s.pid,
                   native_exit_code=n.s.exit_code)
        dump(output / "result.json", row)
    return row


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--build", type=Path, required=True)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--support", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--only-errors", action="store_true")
    options = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "native transport executes in isolated Python with no Torch import")
    source = (options.build / "runtime.hepta").read_bytes()
    binary = (options.build / "heptatorch").read_bytes()
    build_raw = (options.build / "build.json").read_bytes(); build = json.loads(build_raw)
    need(pin(source)["sha256"] == SOURCE and pin(binary)["sha256"] == NATIVE
         and build["status"] == "PASS_NATIVE_BUILD_ONLY" and build["functions"] == 2859
         and build["source_sha256"] == SOURCE and build["native_sha256"] == NATIVE,
         "exact actual native source and image")
    reference_raw = options.reference.read_bytes(); reference = json.loads(reference_raw)
    cases_raw = (HERE / "error-cases.json").read_bytes(); cases = json.loads(cases_raw)["cases"]
    need(reference["status"] == "PASS" and reference["cases"] == len(cases)
         and reference["case_source"] == pin(cases_raw) and all(reference["oracle_provenance"]["checks"].values())
         and len(reference["oracle_provenance"]["checks"]) == 11, "full fixed actual reference and case population")
    names = ("protocol", "memory", "lifetime", "probe")
    support_pins = {path.name: pin(path.read_bytes()) for path in sorted(options.support.glob("*.py"))}
    modules = [module(options.support, name) for name in names]
    options.output.mkdir(parents=True, exist_ok=False)
    rows = []
    selected = [(spec, actual) for spec, actual in zip(cases, reference["rows"])
                if not options.only_errors or (spec["guard"] and spec["guard"]["status"])]
    count = len(selected) if options.limit is None else options.limit
    need(1 <= count <= len(selected), "explicit diagnostic scope")
    for index, (spec, actual) in enumerate(selected[:count]):
        row = execute((options.build / "heptatorch").resolve(), options.output / f"{index:02d}", spec, actual, modules)
        rows.append(row)
        print(json.dumps(dict(index=index, name=row["name"], status=row["status"], differences=len(row["differences"]), error=row["error"])), flush=True)
    need(options.reference.read_bytes() == reference_raw and (HERE / "error-cases.json").read_bytes() == cases_raw,
         "complete fixed reference and plan unchanged")
    need((options.build / "runtime.hepta").read_bytes() == source and (options.build / "heptatorch").read_bytes() == binary,
         "actual native source and executable unchanged")
    need({path.name: pin(path.read_bytes()) for path in sorted(options.support.glob("*.py"))} == support_pins,
         "all original support modules unchanged")
    failures = [row["name"] for row in rows if row["status"] != "PASS"]
    result = dict(schema="heptatorch.f64-partial-matmul.error-native.v1", status="PASS" if not failures else "FAIL",
                  cases=len(rows), full_scope=len(cases), diagnostic_prefix=count != len(cases), failed=failures,
                  rows=rows, source=pin(source), native=pin(binary), build=pin(build_raw), reference=pin(reference_raw),
                  support=support_pins, frames=sum(row["frames"] for row in rows),
                  complete_owner_endpoints=sum(row["owners"] for row in rows),
                  exact_logical_and_storage_bits=True, exact_layout_and_versions=True,
                  native_executed=True, original_complete_owner_lifetime=True,
                  initial_pytorch_error_gradient_effects_matched=not failures,
                  atomic_opcode57_unchanged=True, runtime_error_opcode58=True,
                  full_pytorch_rewrite_complete=False)
    dump(options.output / "report.json", result)
    print(json.dumps({key: result[key] for key in ("status", "cases", "failed", "frames", "complete_owner_endpoints")}), flush=True)
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())
