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


def retained_plan():
    rows = list(plan())
    for opname, opcode in (("Add", 1), ("Sub", 2), ("Mul", 3)):
        for number, shape in enumerate(SHAPES):
            for graph_name in GRAPHS:
                rows.append(dict(id=opname + "-retained-%02d-%s" % (number, graph_name),
                                 kind="retained-lifecycle", operation=opname, opcode=opcode,
                                 graph=graph_name, shape=shape))
    for opname, opcode in (("Add", 1), ("Sub", 2), ("Mul", 3)):
        for kind in ("retained-saved-earlier-left", "retained-saved-batch-rollback"):
            rows.append(dict(id=opname + "-" + kind, kind=kind, operation=opname,
                             opcode=opcode, graph="shared-leaf-diamond", shape=[2]))
    return rows


def retained_expectations(state, kind):
    """Independent root and intermediate VJPs; no observed gradient is an oracle."""
    count = math.prod(state["shape"])
    seed = [1.0] if not state["shape"] else [(i % 3 + 1) / 2 for i in range(count)]
    x, y, z = (state["values"][name] for name in ("x", "y", "z"))
    p = [a * b for a, b in zip(x, y)]
    q = [a * c for a, c in zip(x, z)]
    opcode = state["opcode"]
    targets = {"root": state["root"], "p": state["p"]}
    expected = {"root": list(seed)}
    if kind == "shared-intermediate":
        C.need(state["q"] is None, "same intermediate occurs on both incoming root edges")
        if opcode == 1:
            expected["p"] = [2 * s for s in seed]
        elif opcode == 2:
            expected["p"] = [0.0] * count
        else:
            expected["p"] = [2 * value * s for value, s in zip(p, seed)]
    elif kind == "flat-mul-parent":
        C.need(state["q"] is None, "one flat Mul intermediate and one leaf parent")
        expected["p"] = ([value * s for value, s in zip(z, seed)]
                         if opcode == 3 else list(seed))
    else:
        C.need(kind == "shared-leaf-diamond" and state["q"] is not None,
               "two original flat Mul intermediates in the diamond")
        targets["q"] = state["q"]
        if opcode == 1:
            expected["p"], expected["q"] = list(seed), list(seed)
        elif opcode == 2:
            expected["p"], expected["q"] = list(seed), [-s for s in seed]
        else:
            expected["p"] = [value * s for value, s in zip(q, seed)]
            expected["q"] = [value * s for value, s in zip(p, seed)]
    C.need(opcode in (1, 2, 3) and set(targets) == set(expected)
           and len(set(targets.values())) == len(targets)
           and all(len(values) == count for values in expected.values()),
           "all and only independently derived unique retained targets")
    return targets, expected


def retained_value(run, command, expected, label, readonly=False):
    row = run.call([command], label, readonly=readonly)[0]
    C.need(row["value"] == expected and not row["payload"],
           "complete original public retained control acknowledgement " + label)
    return dict(opcode=row["opcode"], value=row["value"], payload_hex=row["payload"].hex())


def retained_protected(fact):
    """Binding/strong-reference counters in descriptor_words are intentionally excluded."""
    keys = ("token", "node", "dtype", "rank", "shape", "strides", "numel", "offset", "width",
            "logical_hex", "physical_hex", "storage", "storage_bytes", "storage_row",
            "version_handle", "version", "version_row", "requires_grad",
            "operation_kind", "history_word", "is_view")
    return {key: fact[key] for key in keys}


def retained_enable_controls(run, state, targets, label):
    result = dict(nonleaves={}, leaves={})
    for name, handle in targets.items():
        row = {}
        row["initial_query"] = retained_value(run, (94, handle), 0, label + "/" + name + "/initial94", True)
        row["initial_gradient"] = retained_value(run, (91, handle), 0, label + "/" + name + "/initial91", True)
        row["enable"] = retained_value(run, (93, handle), 1, label + "/" + name + "/enable93")
        row["idempotent_enable"] = retained_value(run, (93, handle), 1, label + "/" + name + "/repeat93", True)
        row["enabled_query"] = retained_value(run, (94, handle), 1, label + "/" + name + "/enabled94", True)
        result["nonleaves"][name] = row
    for name, handle in state["leaves"].items():
        result["leaves"][name] = dict(
            initial_gradient=retained_value(run, (91, handle), 0, label + "/leaf-" + name + "/initial91", True),
            enable_noop=retained_value(run, (93, handle), 1, label + "/leaf-" + name + "/noop93", True),
            query_zero=retained_value(run, (94, handle), 0, label + "/leaf-" + name + "/query94", True))
    plain_values = [0.25] * math.prod(state["shape"])
    plain = run.create(tensor_row(state["shape"], plain_values, False), label + "/noAD")
    before = run.values(plain, encoded(plain_values), label + "/noAD-before")
    run.call([(93, plain)], label + "/noAD-retain-refused", error=5)
    refusal = dict(run.events[-1])
    after = run.values(plain, encoded(plain_values), label + "/noAD-after")
    C.need(before == after, "requires_grad false retain refusal preserves complete original Tensor")
    result["noAD"] = dict(handle=plain, complete_before=before, complete_after=after,
                         expected_status=5, complete_refusal_event=refusal,
                         query=retained_value(run, (94, plain), 0, label + "/noAD94", True))
    return result


def retained_gradients(run, state, targets, expected, label, factor=1, observed=None):
    observed = {} if observed is None else observed
    for name, target in targets.items():
        row = dict(target=target, expected_hex=encoded([value * factor for value in expected[name]]))
        observed[name] = row
        first = run.call([(91, target)], label + "/" + name + "/publish91")[0]
        C.need(first["value"] and not first["payload"], "retained gradient exists including empty and zero cancellation")
        handle = run.own(first)
        row["gradient"] = handle
        second = run.call([(91, target)], label + "/" + name + "/repeat91", readonly=True)[0]
        C.need(second["value"] == handle and not second["payload"] and run.own(second) == handle,
               "same still-public gradient has one canonical handle and no extra public reference")
        fact = run.values(handle, row["expected_hex"], label + "/" + name + "/whole-gradient")
        C.need(fact["dtype"] == 4 and fact["shape"] == state["shape"]
               and fact["requires_grad"] is False and fact["operation_kind"] == fact["history_word"] == 0,
               "whole first-order noAD F64 retained gradient")
        target_fact = run.memory(label + "/" + name + "/binding-memory").tensor(target)
        words = target_fact["descriptor_words"]
        C.need(words[45] == 1 and words[48] == fact["node"]
               and words[49] == fact["descriptor_words"][40]
               and target_fact["public_row"][7] == 1,
               "actual source retained flag and full private gradient incarnation bind the public gradient")
        row.update(complete_descriptor=fact, complete_target_descriptor=target_fact,
                   protected_snapshot=retained_protected(fact), canonical_repeat_handle=second["value"],
                   one_public_holding=True)
    return observed


def retained_old_gradients(run, phases, label):
    result = {}
    for phase_name, observations in phases:
        rows = {}
        result[phase_name] = rows
        for name, before in observations.items():
            fact = run.values(before["gradient"], before["expected_hex"],
                              label + "/" + phase_name + "/" + name)
            C.need(retained_protected(fact) == before["protected_snapshot"],
                   "held old nonleaf gradient data, Storage and Version remain unchanged after rebind/clear")
            rows[name] = dict(gradient=before["gradient"], complete_descriptor=fact,
                              protected_snapshot_unchanged=True)
    return result


def retained_leaf_gradients(run, state, label, existing=None, factor=1, before=None):
    handles, observed = gradients(run, state, label, existing=existing, factor=factor)
    for name, leaf in state["leaves"].items():
        row = run.call([(91, leaf)], label + "/" + name + "/canonical91", readonly=True)[0]
        C.need(row["value"] == handles[name] and not row["payload"] and run.own(row) == handles[name],
               "leaf binding keeps its one held public gradient")
        if before is not None:
            old, fact = before[name]["complete_descriptor"], observed[name]["complete_descriptor"]
            C.need(fact["token"] == old["token"] and fact["storage"] == old["storage"]
                   and fact["version_handle"] == old["version_handle"],
                   "leaf accumulation keeps the original gradient and Storage/Version identities")
    return handles, observed


def retained_clear(run, targets, label):
    result = {}
    for name, handle in targets.items():
        result[name] = dict(
            clear=retained_value(run, (92, handle, 0), 1, label + "/" + name + "/clear92"),
            no_gradient=retained_value(run, (91, handle), 0, label + "/" + name + "/empty91", True),
            still_retained=retained_value(run, (94, handle), 1, label + "/" + name + "/retained94", True))
    return result


def retained_lifecycle(run, case, R):
    name = case["id"]
    result = dict(name=name, kind=case["kind"], status="FAIL", active_stage="create",
                  complete_repetitions=[], error=None)
    try:
        state = graph(run, case["shape"], case["graph"], name, case["opcode"])
        targets, expected = retained_expectations(state, case["graph"])
        result.update(root=state["root"], complete_root_descriptor=state["root_fact"],
                      complete_inputs=state["values"], leaf_handles=state["leaves"],
                      retained_targets=targets,
                      expected_forward_hex=encoded(state["forward"]),
                      complete_expected_nonleaf_hex={key: encoded(value) for key, value in expected.items()},
                      complete_expected_leaf_hex={key: encoded(value) for key, value in state["derivatives"].items()})
        result["active_stage"] = "enable-and-public-controls"
        result["complete_enable_controls"] = retained_enable_controls(run, state, targets, name + "/controls")
        leaf_handles, leaf_previous, held = None, None, []
        for factor in (1, 2):
            label = name + "/backward-%d" % factor
            phase = dict(multiplier=factor, retain_graph=1, status="FAIL", complete_nonleaf_gradients={})
            result["complete_repetitions"].append(phase)
            result["active_stage"] = label
            backward(run, state["root"], state["seed"], 1, label)
            leaf_handles, leaf_observed = retained_leaf_gradients(
                run, state, label + "/leaves", existing=leaf_handles, factor=factor, before=leaf_previous)
            phase["complete_leaf_gradients"] = leaf_observed
            nonleaf = retained_gradients(run, state, targets, expected, label + "/nonleaves",
                                         factor=factor, observed=phase["complete_nonleaf_gradients"])
            if held:
                for target in targets:
                    C.need(all(nonleaf[target]["gradient"] != previous[target]["gradient"]
                               for unused, previous in held),
                           "each later retained sum replaces its binding with a new public gradient")
                phase["complete_older_held_gradients"] = retained_old_gradients(run, held, label + "/older")
            held.append(("pass%d" % factor, nonleaf))
            leaf_previous = leaf_observed
            phase["status"] = "PASS"
        result["active_stage"] = "clear-retained-bindings"
        result["complete_clear_controls"] = retained_clear(run, targets, name + "/clear")
        result["complete_old_gradients_after_clear"] = retained_old_gradients(
            run, held, name + "/held-after-clear")
        phase = dict(multiplier=1, leaf_multiplier=3, retain_graph=0, status="FAIL",
                     complete_nonleaf_gradients={})
        result["complete_repetitions"].append(phase)
        result["active_stage"] = "backward-3-after-clear"
        backward(run, state["root"], state["seed"], 0, name + "/backward-3-after-clear")
        leaf_handles, leaf_observed = retained_leaf_gradients(
            run, state, name + "/third-leaves", existing=leaf_handles, factor=3, before=leaf_previous)
        phase["complete_leaf_gradients"] = leaf_observed
        nonleaf = retained_gradients(run, state, targets, expected, name + "/third-nonleaves",
                                     observed=phase["complete_nonleaf_gradients"])
        for target in targets:
            C.need(all(nonleaf[target]["gradient"] != previous[target]["gradient"]
                       for unused, previous in held),
                   "cleared retained binding is rebuilt independently of all old public gradients")
        phase["complete_older_held_gradients"] = retained_old_gradients(run, held, name + "/third-old-held")
        phase["complete_retained_queries"] = {
            key: retained_value(run, (94, handle), 1, name + "/third94/" + key, True)
            for key, handle in targets.items()}
        held.append(("pass3", nonleaf))
        phase["status"] = "PASS"
        result["active_stage"] = "released-graph-refusal"
        run.call([(57, state["root"], state["seed"], 0)], name + "/released-again", error=5)
        result["complete_released_refusal_event"] = dict(run.events[-1])
        unused, final_leaves = retained_leaf_gradients(
            run, state, name + "/after-refusal-leaves", existing=leaf_handles, factor=3, before=leaf_observed)
        result["complete_leaf_gradients_after_refusal"] = final_leaves
        result["complete_all_held_gradients_after_refusal"] = retained_old_gradients(
            run, held, name + "/after-refusal-all-held")
        result.update(status="PASS", active_stage="complete", expected_released_status=5,
                      all_old_public_gradients_held_once_until_original_finish=True,
                      private_binding_counts_intentionally_not_compared=True)
        return result
    except BaseException as error:
        result["error"] = traceback.format_exc()
        error.complete_retained_case = result
        raise


def retained_saved(run, case, R):
    name = case["id"]
    batch = case["kind"] == "retained-saved-batch-rollback"
    C.need(batch or case["kind"] == "retained-saved-earlier-left", "fixed new retained Saved control")
    result = dict(name=name, kind=case["kind"], status="FAIL", active_stage="create",
                  complete_graphs={}, error=None)
    states, leaves, retained, targets, expected = {}, {}, {}, {}, {}
    try:
        for label in (("good", "bad") if batch else ("bad",)):
            state = graph(run, [2], "shared-leaf-diamond", name + "/" + label, case["opcode"])
            states[label] = state
            targets[label], expected[label] = retained_expectations(state, "shared-leaf-diamond")
            observed = dict(root=state["root"], complete_root_descriptor=state["root_fact"],
                            retained_targets=targets[label], complete_inputs=state["values"],
                            complete_expected_nonleaf_hex={key: encoded(value) for key, value in expected[label].items()},
                            complete_before_nonleaf_gradients={})
            result["complete_graphs"][label] = observed
            result["active_stage"] = label + "/enable"
            observed["complete_enable_controls"] = retained_enable_controls(
                run, state, targets[label], name + "/" + label + "/controls")
            result["active_stage"] = label + "/initial-backward"
            backward(run, state["root"], state["seed"], 1, name + "/" + label + "/initial")
            leaves[label], observed["complete_before_leaf_gradients"] = retained_leaf_gradients(
                run, state, name + "/" + label + "/initial-leaves")
            retained[label] = retained_gradients(
                run, state, targets[label], expected[label], name + "/" + label + "/initial-nonleaves",
                observed=observed["complete_before_nonleaf_gradients"])
        bad = states["bad"]
        values = [value + 1.0 for value in bad["values"]["y"]]
        replacement = run.create(tensor_row([2], values, False), name + "/replacement")
        result["active_stage"] = "stale-earlier-left-Mul"
        R.mutate(run, bad["leaves"]["y"], replacement, bytes.fromhex(encoded(values)),
                 name + "/actual-no-grad-mutation")
        commands = []
        if batch:
            good = states["good"]
            commands.append((57, good["root"], good["seed"], 1))
        commands.append((57, bad["root"], bad["seed"], 1))
        result["active_stage"] = "retained-Saved-refusal"
        result["complete_refused_commands"] = [list(command) for command in commands]
        run.call(commands, name + "/complete-refusal", error=6)
        result["complete_refusal_event"] = dict(run.events[-1])
        result["active_stage"] = "all-gradients-after-refusal"
        for label, state in states.items():
            observed = result["complete_graphs"][label]
            unused, leaf_after = retained_leaf_gradients(
                run, state, name + "/" + label + "/after-leaves",
                existing=leaves[label], before=observed["complete_before_leaf_gradients"])
            observed["complete_after_leaf_gradients"] = leaf_after
            after = {}
            observed["complete_after_nonleaf_gradients"] = after
            retained_gradients(run, state, targets[label], expected[label],
                               name + "/" + label + "/after-nonleaves", observed=after)
            for target in targets[label]:
                C.need(after[target]["gradient"] == retained[label][target]["gradient"]
                       and after[target]["complete_descriptor"] == retained[label][target]["complete_descriptor"]
                       and after[target]["complete_target_descriptor"] == retained[label][target]["complete_target_descriptor"],
                       "rejected retained backward keeps complete existing nonleaf binding and gradient")
            for leaf in state["leaves"]:
                C.need(leaf_after[leaf]["complete_descriptor"]
                       == observed["complete_before_leaf_gradients"][leaf]["complete_descriptor"],
                       "rejected retained backward keeps full leaf gradient data and Version")
            observed["complete_held_gradients_after_refusal"] = retained_old_gradients(
                run, [("initial", retained[label])], name + "/" + label + "/old-held")
            observed["complete_retained_queries_after_refusal"] = {
                key: retained_value(run, (94, handle), 1, name + "/" + label + "/after94/" + key, True)
                for key, handle in targets[label].items()}
        result.update(status="PASS", active_stage="complete", expected_status=6,
                      whole_original_Owner_unchanged=True,
                      successful_prefix_rolled_back=batch,
                      earlier_left_checked_after_valid_later_right=True,
                      original_semantic_error_commit_exceptions_not_applicable=True,
                      all_old_public_gradients_held_once_until_original_finish=True)
        return result
    except BaseException as error:
        result["error"] = traceback.format_exc()
        error.complete_retained_case = result
        raise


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
    C.need(I["schema"] == "heptatorch.f64.nested-retained-binary.native-fixture-input.v1"
           and I["status"] == "PENDING_ACTUAL_SOURCE_AND_NATIVE"
           and I["case_plan"] == retained_plan()
           and I["expected_case_names"] == [r["id"] for r in retained_plan()]
           and len(retained_plan()) == 150 and I["native_address_limit"] == 536870912,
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
    C.need(built["schema"] == "heptatorch.f64.nested-retained-binary.actual-build.v1"
           and built["status"] == "PASS_NESTED_RETAINED_BINARY_TWO_COLD_AND_ORIGINAL_OWNER_PREPARATION"
           and built["fixture_input"] == C.identity(fixture_raw)
           and built["candidate_source"] == expected["candidate_source"]
           and built["actual_cold_processes"] == 130 and len(built["cold"]) == 2
           and built["cold"][0]["image"] == built["cold"][1]["image"] == built["image"]
           and len(built["private_probe_preparation_processes"]) == 2
           and built["private_probe"]["actual_relocations"] == 31782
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
    report = dict(schema="heptatorch.f64.nested-retained-binary.actual-fixtures.v1", status="FAIL_NATIVE_FIXTURES",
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
        for case in retained_plan():
            active = R.Run(binary, out / "cases" / case["id"], wire, O, I["native_address_limit"])
            report["actual_native"] = True
            if case["kind"] == "retained-lifecycle":
                result = retained_lifecycle(active, case, R)
            elif case["kind"] in ("retained-saved-earlier-left", "retained-saved-batch-rollback"):
                result = retained_saved(active, case, R)
            elif case["kind"] == "batch-saved-rollback":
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
               and len(report["sessions"]) == 150 and len(report["private_processes"]) == 9
               and all(r["exit_code"] == 0 and r["stdout_EOF"] and r["stderr_EOF"]
                       for r in report["private_processes"]),
               "complete actual150 and nine original owned-entry controls")
        report.update(status="PASS_NESTED_RETAINED_BINARY_NATIVE_FIXTURES_ONLY",
                      complete_inputs_after=inputs.recheck())
    except BaseException as error:
        primary = error
        report["error"] = traceback.format_exc()
        if hasattr(error, "complete_retained_case"):
            report["complete_failed_retained_case"] = error.complete_retained_case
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
    print(json.dumps(dict(status=report["status"], side=a.side, cases=150,
                          actual_native=True, actual_Torch=False), sort_keys=True))


if __name__ == "__main__":
    main()
