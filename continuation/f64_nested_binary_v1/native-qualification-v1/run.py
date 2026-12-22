#!/usr/bin/env python3
"""Actual original-Owner qualification for the isolated nested F64 Add/Sub/Mul candidate."""
import argparse
import hashlib
import json
import math
import struct
import subprocess
import sys
import time
import traceback
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
NATIVE = ROOT / "tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1"
_common = (NATIVE / "common.py").read_bytes()
if len(_common) != 5155 or hashlib.sha256(_common).hexdigest() != "3f5c43d2c271a51059d29fd159d96da68ab0730be966a6c5efd3e0b68b560605":
    raise ValueError("complete original native custody module")
C = types.ModuleType("nested_fixture_custody")
C.__file__ = str(NATIVE / "common.py")
exec(compile(_common, C.__file__, "exec", dont_inherit=True, optimize=0), C.__dict__)

SHAPES = [[], [2], [2, 2], [2, 2, 2, 2], [0], [2, 0, 3], [16, 16]]
GRAPHS = ("shared-intermediate", "flat-mul-parent", "shared-leaf-diamond")


def whole(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def plan():
    rows = []
    for opname, opcode in (("Add", 1), ("Sub", 2), ("Mul", 3)):
        for number, shape in enumerate(SHAPES):
            for graph_name in GRAPHS:
                rows.append(dict(id=opname + "-numeric-%02d-%s" % (number, graph_name),
                                 kind="numeric", operation=opname, opcode=opcode,
                                 graph=graph_name, shape=shape))
        for name in ("retain-accumulate-release", "saved-earlier-left", "saved-later-right",
                     "seed-retain-depth-boundaries", "batch-saved-rollback",
                     "private-grad-version-exhaustion"):
            rows.append(dict(id=opname + "-" + name, kind=name,
                             operation=opname, opcode=opcode))
    return rows

def encoded(values):
    return struct.pack("<" + "d" * len(values), *values).hex()


def tensor_row(shape, values, tracked=True, dtype=4):
    count = math.prod(shape)
    C.need(len(shape) <= 4 and count == len(values), "complete bounded fixture geometry")
    strides, stride = [], 1
    for size in reversed(shape):
        strides.append(stride)
        stride *= size
    raw = struct.pack("<" + ("d" if dtype == 4 else "f") * count, *values)
    return dict(dtype=dtype, shape=list(shape), strides=list(reversed(strides)), offset=0,
                storage_elements=count, physical_hex=raw.hex(), requires_grad=tracked)


def backward(run, root, seed, retain, label):
    row = run.call([(57, root, seed, retain)], label)[0]
    C.need(row["value"] == 1 and not row["payload"], "original complete public57 result")


def binary(run, opcode, left, right, label):
    return run.own(run.call([(2, opcode, left, right)], label)[0])

def graph(run, shape, kind, label, opcode):
    C.need(type(opcode) is int and opcode in (1, 2, 3), "fixed Add/Sub/Mul root")
    opname = {1: "Add", 2: "Sub", 3: "Mul"}[opcode]
    count = math.prod(shape)
    x = [(i % 7 + 1) / 4 for i in range(count)]
    y = [(i % 5 + 2) / 2 for i in range(count)]
    z = [-(i % 3 + 1) / 4 for i in range(count)]
    seed_values = [1.0] if not shape else [(i % 3 + 1) / 2 for i in range(count)]
    leaves = {"x": run.create(tensor_row(shape, x), label + "/x"),
              "y": run.create(tensor_row(shape, y), label + "/y")}
    if kind != "shared-intermediate":
        leaves["z"] = run.create(tensor_row(shape, z), label + "/z")
    p = binary(run, 3, leaves["x"], leaves["y"], label + "/Mul-p")
    if kind == "shared-intermediate":
        root = binary(run, opcode, p, p, label + "/" + opname + "-identical-intermediate")
        q = None
        if opcode == 1:
            forward = [2 * a * b for a, b in zip(x, y)]
            derivatives = {"x": [2 * b * s for b, s in zip(y, seed_values)],
                           "y": [2 * a * s for a, s in zip(x, seed_values)]}
        elif opcode == 2:
            forward = [0.0] * count
            derivatives = {"x": [0.0] * count, "y": [0.0] * count}
        else:
            forward = [(a * b) * (a * b) for a, b in zip(x, y)]
            derivatives = {"x": [2 * a * b * b * s for a, b, s in zip(x, y, seed_values)],
                           "y": [2 * a * a * b * s for a, b, s in zip(x, y, seed_values)]}
    elif kind == "flat-mul-parent":
        root = binary(run, opcode, p, leaves["z"], label + "/" + opname + "-flat-Mul-parent")
        q = None
        if opcode == 1:
            forward = [a * b + c for a, b, c in zip(x, y, z)]
            derivatives = {"x": [b * s for b, s in zip(y, seed_values)],
                           "y": [a * s for a, s in zip(x, seed_values)],
                           "z": list(seed_values)}
        elif opcode == 2:
            forward = [a * b - c for a, b, c in zip(x, y, z)]
            derivatives = {"x": [b * s for b, s in zip(y, seed_values)],
                           "y": [a * s for a, s in zip(x, seed_values)],
                           "z": [-s for s in seed_values]}
        else:
            forward = [a * b * c for a, b, c in zip(x, y, z)]
            derivatives = {"x": [b * c * s for b, c, s in zip(y, z, seed_values)],
                           "y": [a * c * s for a, c, s in zip(x, z, seed_values)],
                           "z": [a * b * s for a, b, s in zip(x, y, seed_values)]}
    else:
        C.need(kind == "shared-leaf-diamond", "fixed analytical graph")
        q = binary(run, 3, leaves["x"], leaves["z"], label + "/Mul-q")
        root = binary(run, opcode, p, q, label + "/" + opname + "-diamond")
        if opcode == 1:
            forward = [a * b + a * c for a, b, c in zip(x, y, z)]
            derivatives = {"x": [(b + c) * s for b, c, s in zip(y, z, seed_values)],
                           "y": [a * s for a, s in zip(x, seed_values)],
                           "z": [a * s for a, s in zip(x, seed_values)]}
        elif opcode == 2:
            forward = [a * b - a * c for a, b, c in zip(x, y, z)]
            derivatives = {"x": [(b - c) * s for b, c, s in zip(y, z, seed_values)],
                           "y": [a * s for a, s in zip(x, seed_values)],
                           "z": [-a * s for a, s in zip(x, seed_values)]}
        else:
            forward = [(a * b) * (a * c) for a, b, c in zip(x, y, z)]
            derivatives = {"x": [2 * a * b * c * s for a, b, c, s in zip(x, y, z, seed_values)],
                           "y": [a * a * c * s for a, c, s in zip(x, z, seed_values)],
                           "z": [a * a * b * s for a, b, s in zip(x, y, seed_values)]}
    seed = 0 if not shape else run.create(tensor_row(shape, seed_values, False), label + "/explicit-seed")
    root_fact = run.values(root, encoded(forward), label + "/forward")
    C.need(root_fact["dtype"] == 4 and root_fact["shape"] == shape
           and root_fact["requires_grad"] is True and root_fact["operation_kind"] == 0
           and root_fact["history_word"] == opcode and root_fact["descriptor_words"][9:11] == [1, 1],
           "actual same-shape F64 both-tracked Add/Sub/Mul descriptor")
    return dict(root=root, seed=seed, leaves=leaves, p=p, q=q, shape=shape, opcode=opcode,
                values=dict(x=x, y=y, z=z), forward=forward, derivatives=derivatives,
                root_fact=root_fact)

def gradients(run, state, label, existing=None, factor=1):
    result = {} if existing is None else dict(existing)
    observed = {}
    for name, leaf in state["leaves"].items():
        if name not in result:
            row = run.call([(91, leaf)], label + "/" + name + "/publish-grad")[0]
            C.need(not row["payload"] and row["value"] != 0,
                   "each reachable leaf has an allocated gradient, including cancellation and empty")
            result[name] = run.own(row)
        expected = [value * factor for value in state["derivatives"][name]]
        fact = run.values(result[name], encoded(expected), label + "/" + name + "/whole-grad")
        C.need(fact["dtype"] == 4 and fact["shape"] == state["shape"]
               and fact["requires_grad"] is False, "complete first-order F64 leaf gradient")
        observed[name] = dict(leaf=leaf, gradient=result[name], complete_descriptor=fact,
                              expected_hex=encoded(expected))
    return result, observed

def ordinary(run, case, R):
    kind, name = case["kind"], case["id"]
    state = graph(run, case.get("shape", [2]), case.get("graph", "shared-leaf-diamond"), name, case["opcode"])
    result = dict(name=name, status="FAIL", kind=kind, root=state["root"],
                  complete_root_descriptor=state["root_fact"])
    if kind == "numeric":
        backward(run, state["root"], state["seed"], 0, name + "/backward")
        handles, observed = gradients(run, state, name + "/gradients")
        result.update(complete_gradients=observed, expected_forward_hex=encoded(state["forward"]))
    elif kind == "retain-accumulate-release":
        handles, repetitions = None, []
        for factor, retain in ((1, 1), (2, 1), (3, 0)):
            backward(run, state["root"], state["seed"], retain, name + "/backward-%d" % factor)
            handles, observed = gradients(run, state, name + "/gradients-%d" % factor,
                                          existing=handles, factor=factor)
            repetitions.append(dict(multiplier=factor, retain_graph=retain, complete_gradients=observed))
        run.call([(57, state["root"], state["seed"], 0)], name + "/released-again", error=5)
        gradients(run, state, name + "/after-released-refusal", existing=handles, factor=3)
        result["complete_repetitions"] = repetitions
    elif kind in ("saved-earlier-left", "saved-later-right"):
        backward(run, state["root"], state["seed"], 1, name + "/accumulate-first")
        handles, initial = gradients(run, state, name + "/nonzero-initial-gradients")
        leaf = "y" if kind == "saved-earlier-left" else "z"
        values = [value + 1.0 for value in state["values"][leaf]]
        replacement = run.create(tensor_row(state["shape"], values, False), name + "/replacement")
        R.mutate(run, state["leaves"][leaf], replacement, bytes.fromhex(encoded(values)),
                 name + "/actual-no-grad-mutation")
        run.call([(57, state["root"], state["seed"], 1)], name + "/stale-Saved-refusal", error=6)
        unused, final = gradients(run, state, name + "/all-gradients-unchanged", existing=handles)
        result.update(mutated_leaf=leaf, complete_before_gradients=initial,
                      complete_after_gradients=final, expected_status=6,
                      mark_order="descriptor IDs descend; earlier left Mul is checked after later right Mul")
    elif kind == "seed-retain-depth-boundaries":
        wrong_shape = run.create(tensor_row([], [1.0], False), name + "/wrong-seed-shape")
        wrong_dtype = run.create(tensor_row([2], [1.0, 1.0], False, 0), name + "/wrong-seed-dtype")
        for label, command, status in (
            ("seed-shape", (57, state["root"], wrong_shape, 1), 2),
            ("seed-dtype", (57, state["root"], wrong_dtype, 1), 2),
            ("retain-value", (57, state["root"], state["seed"], 2), 4),
            ("depth3", (2, case["opcode"], state["root"], state["leaves"]["z"]), 5),
            ("wrapped-depth3-at-wrapper", (116, state["root"], 1,
                                           run.wire.Payload(struct.pack("<q", 0))), 5)):
            run.call([command], name + "/" + label, error=status)
        backward(run, state["root"], state["seed"], 0, name + "/valid-after-all-refusals")
        unused, final = gradients(run, state, name + "/complete-valid-gradients")
        result.update(complete_gradients=final, boundary_statuses=[2, 2, 4, 5, 5],
                      wrapper_created=False,
                      wrapper_scope="legal axes cannot wrap a nested binary source; original116 refuses5")
    else:
        C.need(False, "fixed ordinary case")
    result["status"] = "PASS"
    return result

def batch_saved(run, case, R):
    name = case["id"]
    good = graph(run, [2], "shared-leaf-diamond", name + "/good", case["opcode"])
    bad = graph(run, [2], "shared-leaf-diamond", name + "/bad", case["opcode"])
    handles, before = {}, {}
    for label, state in (("good", good), ("bad", bad)):
        backward(run, state["root"], state["seed"], 1, name + "/" + label + "/initial")
        handles[label], before[label] = gradients(run, state, name + "/" + label + "/initial-gradients")
    values = [value + 1.0 for value in bad["values"]["y"]]
    replacement = run.create(tensor_row([2], values, False), name + "/replacement")
    R.mutate(run, bad["leaves"]["y"], replacement, bytes.fromhex(encoded(values)),
             name + "/stale-earlier-left-Mul")
    run.call([(57, good["root"], good["seed"], 1),
              (57, bad["root"], bad["seed"], 1)], name + "/whole-batch-refusal", error=6)
    after = {}
    for label, state in (("good", good), ("bad", bad)):
        unused, after[label] = gradients(run, state, name + "/" + label + "/after",
                                         existing=handles[label])
    return dict(name=name, kind=case["kind"], status="PASS", expected_status=6,
                complete_before_gradients=before, complete_after_gradients=after,
                all_successful_prefix_writes_rolled_back=True,
                original_nonzero_semantic_commit_exceptions_not_applicable=True)


def probe_process(probe, tool_identity, out, wire, state, commands, label, reports):
    capacity = 64
    request = wire.packet(commands)
    raw = struct.pack("<4Q", len(state), len(request), capacity, 0) + state + request
    C.need(len(raw) <= 33554432 and len(state) <= 16777216,
           "original bounded owned-entry request, sufficient reply capacity, no entropy")
    directory = out / "private-processes" / label
    directory.mkdir(parents=True, exist_ok=False)
    C.write_bytes(directory / "input.bin", raw)
    stdout = stderr = b""
    row = dict(label=label, input=C.identity(raw), capacity=capacity, tool=tool_identity,
               argv=[str(probe)], deadline_seconds=120, started=False,
               stdout_EOF=False, stderr_EOF=False, exit_code=None)
    started = time.monotonic()
    primary = None
    try:
        child = subprocess.run([str(probe)], input=raw, capture_output=True,
                               env={"PATH": ""}, cwd=out, timeout=120, check=False)
        stdout, stderr = child.stdout, child.stderr
        row.update(started=True, exit_code=child.returncode, stdout_EOF=True, stderr_EOF=True)
        C.need(child.returncode == 0 and not stderr and len(stdout) >= 24,
               "actual original owned-entry child clean exit and complete EOF")
        returned, size, actual_capacity = struct.unpack_from("<3Q", stdout)
        C.need(actual_capacity == capacity and returned <= capacity and size <= 16777216
               and len(stdout) == 24 + capacity + size, "complete original owned-entry extent")
        response = stdout[24:24 + returned]
        status, records = wire.parse(response)
        row.update(actual_status=status, returned_bytes=returned,
                   complete_records=[dict(opcode=r["opcode"], value=r["value"],
                                          payload_hex=r["payload"].hex()) for r in records])
        return returned, status, records, stdout[24 + capacity:]
    except BaseException as error:
        primary = error
        row["error"] = traceback.format_exc()
        if isinstance(error, subprocess.TimeoutExpired):
            stdout, stderr = error.stdout or b"", error.stderr or b""
            row.update(started=True, timed_out=True)
        raise
    finally:
        try:
            C.write_bytes(directory / "stdout.bin", stdout)
            C.write_bytes(directory / "stderr.bin", stderr)
            row.update(stdout=C.identity(stdout), stderr=C.identity(stderr),
                       elapsed_seconds=time.monotonic() - started)
            reports.append(row)
            C.write(directory / "terminal.json", row)
        except BaseException as error:
            if primary is not None:
                primary.add_note("complete private terminal retention also failed: " + repr(error))
            else:
                raise

def version_exhaustion(run, case, probe, probe_identity, out, process_rows):
    name = case["id"]
    state = graph(run, [2], "shared-leaf-diamond", name, case["opcode"])
    backward(run, state["root"], state["seed"], 1, name + "/initial")
    handles, first = gradients(run, state, name + "/initial-gradients")
    before = run.owner(name + "/genuine-input")
    memory = run.O.Memory(before["bytes"])
    command = (57, state["root"], state["seed"], 1)
    backward(run, state["root"], state["seed"], 1, name + "/genuine-second")
    unused, second = gradients(run, state, name + "/second-gradients", existing=handles, factor=2)
    expected = run.owner(name + "/genuine-second-complete")
    n, status, records, actual = probe_process(probe, probe_identity, out, run.wire,
        before["bytes"], [command], name + "-unmodified-input", process_rows)
    C.need(n == 64 and status == 0 and len(records) == 1 and records[0]["opcode"] == 57
           and records[0]["value"] == 1 and not records[0]["payload"]
           and actual == expected["bytes"],
           "same original input and57 reproduce the entire persistent-session successful Owner")
    controls = []
    for leaf in ("x", "z"):
        gradient = memory.tensor(handles[leaf])
        row_at = run.O.base.BASE + 128 + (2 * memory.slots
                 + (gradient["version_handle"] & 0xffffff) - 1) * 64
        C.need(list(struct.unpack_from("<8Q", before["bytes"], row_at)) == gradient["version_row"],
               "complete observed grad Version row before the sole private fault")
        damaged = bytearray(before["bytes"])
        at = row_at + 16
        C.need(struct.unpack_from("<Q", damaged, at)[0] == gradient["version"]
               and gradient["version"] < (1 << 64) - 1, "exact ordinary gradient Version word")
        struct.pack_into("<Q", damaged, at, (1 << 64) - 1)
        damaged = bytes(damaged)
        C.need(damaged[:at] == before["bytes"][:at]
               and damaged[at + 8:] == before["bytes"][at + 8:],
               "private Version qualification changes exactly one existing eight-byte word")
        n, status, records, after = probe_process(probe, probe_identity, out, run.wire,
            damaged, [command], name + "-max-" + leaf, process_rows)
        C.need(n == 32 and status == 8 and not records and after == damaged,
               "grad Version exhaustion8 preserves the complete damaged-input Owner")
        controls.append(dict(leaf=leaf, gradient=handles[leaf], version_offset=at,
                             old_version=gradient["version"], max_version=(1 << 64) - 1,
                             complete_version_row=gradient["version_row"],
                             original_owner=whole(before["bytes"]), faulted_owner=whole(damaged),
                             returned_owner=whole(after), status=8, full_owner_equal=True))
    return dict(name=name, kind=case["kind"], status="PASS",
                complete_initial_gradients=first, complete_second_gradients=second,
                whole_successful_private_entry_matches_session=True, complete_controls=controls,
                private_fault_never_written_into_live_session=True,
                allocation_exhaustion_claimed=False)

def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--fixture-sha256", required=True)
    ap.add_argument("--build", type=Path, required=True)
    ap.add_argument("--side", choices=("a", "b"), required=True)
    ap.add_argument("--output", type=Path, required=True)
    a = ap.parse_args()
    C.need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
           and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "isolated CPython3.12 -I -S -B with original assertions")
    inputs = C.Inputs()
    fixture_raw = inputs.bind(HERE / "fixture-input.json", a.fixture_sha256)
    I = C.decode(fixture_raw)
    C.need(I["schema"] == "heptatorch.f64.nested-binary.native-fixture-input.v1"
           and I["status"] == "PENDING_ACTUAL_SOURCE_AND_NATIVE"
           and I["case_plan"] == plan()
           and I["expected_case_names"] == [r["id"] for r in plan()]
           and len(plan()) == 81 and I["native_address_limit"] == 536870912,
           "fixed complete isolated candidate fixture and original native address bound")
    def bind(pin):
        raw = inputs.bind(C.relative(ROOT, pin["path"]), pin)
        C.need(whole(raw) == {k:pin[k] for k in ("blob_sha","bytes","sha256")},
               "complete fixed native fixture dependency")
        return raw
    def module(pin, name):
        bind(pin)
        return inputs.module(C.relative(ROOT, pin["path"]), pin, name)
    C.need(bind(I["programs"]["run"]) == Path(__file__).read_bytes(),
           "whole actually executed fixture source")
    expected = C.decode(bind(I["source_construction"]))
    build = a.build.resolve(strict=True)
    built_raw = inputs.bind(build / "result.json")
    built = C.decode(built_raw)
    C.need(built["schema"] == "heptatorch.f64.nested-binary.actual-build.v1"
           and built["status"] == "PASS_NESTED_BINARY_TWO_COLD_AND_ORIGINAL_OWNER_PREPARATION"
           and built["fixture_input"] == C.identity(fixture_raw)
           and built["candidate_source"] == expected["candidate_source"]
           and built["actual_cold_processes"] == 130 and len(built["cold"]) == 2
           and built["cold"][0]["image"] == built["cold"][1]["image"] == built["image"]
           and len(built["private_probe_preparation_processes"]) == 2
           and built["private_probe"]["actual_relocations"] == 31789
           and built["native_application_executed"] is False
           and built["historical_native_qualification_transferred"] is False
           and built["original_production_owners_unchanged"] is True
           and built["complete_inputs"] == built["complete_inputs_after"]
           and built["error"] is None, "complete actual candidate build admission, no inherited image")
    binary = (build / "cold" / a.side / "heptatorch").resolve(strict=True)
    probe = (build / "entry-probe").resolve(strict=True)
    inputs.bind(binary, built["image"])
    inputs.bind(probe, built["private_probe"]["image"])
    bind(I["dependencies"]["common"])
    bind(I["dependencies"]["owner_client"])
    wire = module(I["dependencies"]["wire"], "nested_original_wire")
    R = module(I["dependencies"]["original_native_run"], "nested_original_native_Run")
    O = module(I["dependencies"]["observer"], "nested_original_tracked_observer")
    O.initialize(inputs, {"dependencies": {"memory_observer": I["dependencies"]["memory_observer"]}})
    out = a.output.absolute()
    C.need(out.resolve() == out and not out.exists(), "fresh full candidate application output")
    out.mkdir(parents=True)
    report = dict(schema="heptatorch.f64.nested-binary.actual-fixtures.v1", status="FAIL_NATIVE_FIXTURES",
                  fixture_input=C.identity(fixture_raw), side=a.side, native=built["image"],
                  candidate_source=expected["candidate_source"], actual_native=False,
                  actual_Torch=False, historical_native_qualification_transferred=False,
                  Python_tensor_execution=False, expected_values="independent explicit dyadic derivatives",
                  complete_build_report=C.identity(built_raw), complete_cases=[], sessions=[],
                  private_processes=[], allocation_RLIMIT_qualification="PENDING_SEPARATE_ACTUAL_CONTROL",
                  error=None)
    active = None
    primary = None
    try:
        for case in plan():
            active = R.Run(binary, out / "cases" / case["id"], wire, O, I["native_address_limit"])
            report["actual_native"] = True
            if case["kind"] == "batch-saved-rollback":
                result = batch_saved(active, case, R)
            elif case["kind"] == "private-grad-version-exhaustion":
                result = version_exhaustion(active, case, probe, built["private_probe"]["image"],
                                            out, report["private_processes"])
            else:
                result = ordinary(active, case, R)
            report["complete_cases"].append(result)
            report["sessions"].append(active.finish())
            active = None
        C.need([r["name"] for r in report["complete_cases"]] == I["expected_case_names"]
               and all(r["status"] == "PASS" for r in report["complete_cases"])
               and len(report["sessions"]) == 81 and len(report["private_processes"]) == 9
               and all(r["exit_code"] == 0 and r["stdout_EOF"] and r["stderr_EOF"]
                       for r in report["private_processes"]),
               "complete actual81 and nine original owned-entry controls")
        report.update(status="PASS_NESTED_BINARY_NATIVE_FIXTURES_ONLY",
                      complete_inputs_after=inputs.recheck())
    except BaseException as error:
        primary = error
        report["error"] = traceback.format_exc()
        if active is not None:
            try:
                active.failure()
            except BaseException as cleanup:
                error.add_note("complete native fixture failure retention also failed: " + repr(cleanup))
        raise
    finally:
        report["complete_inputs"] = inputs.rows
        try:
            C.write(out / "report.json", report)
        except BaseException as error:
            if primary is not None:
                primary.add_note("complete fixture terminal persistence also failed: " + repr(error))
            else:
                raise
    print(json.dumps(dict(status=report["status"], side=a.side, cases=81,
                          actual_native=True, actual_Torch=False), sort_keys=True))


if __name__ == "__main__":
    main()
