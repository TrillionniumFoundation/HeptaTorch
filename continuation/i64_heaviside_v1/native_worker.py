"""Real protocol-150 native comparison against one complete fixed Torch reference.
This module never imports Torch and never uses the SOURCE integer model as an oracle.
The common caller must bind the supplied binary to its two actual cold builds.
"""
import json
import math
from pathlib import Path
import sys
import traceback

REFERENCE_SCHEMA = "heptatorch.i64-heaviside.actual-torch-reference.v1"
REFERENCE_STATUS = "PASS_FIXED_TORCH_I64_HEAVISIDE52_REFERENCE"
REPORT_SCHEMA = "heptatorch.i64-heaviside.native-comparison.v1"
REPORT_STATUS = "PASS_I64_HEAVISIDE_52_CASES_52_ACTIONS_EXACT_NATIVE_TORCH"
SNAPSHOT_KEYS = {"dtype", "width", "shape", "strides", "offset", "storage_bytes",
                 "numel", "logical_hex", "physical_hex"}
SOURCE_COMMIT = "31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"
WHEEL_COMMIT = "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"


def snapshot(A, value):
    A.need(type(value) is dict and set(value) == SNAPSHOT_KEYS, "complete9 Torch snapshot fields")
    for key in ("dtype", "width", "offset", "storage_bytes", "numel"):
        A.need(type(value[key]) is int, "exact integer Torch snapshot field")
    A.need(value["dtype"] == 2 and value["width"] == 8 and value["offset"] >= 0 and
           value["storage_bytes"] >= 0 and value["storage_bytes"] % 8 == 0, "exact I64 Torch snapshot")
    A.need(type(value["shape"]) is list and type(value["strides"]) is list and
           len(value["shape"]) == len(value["strides"]) <= 64 and
           all(type(item) is int and item >= 0 for item in value["shape"] + value["strides"]) and
           math.prod(value["shape"]) == value["numel"], "complete current shape/strides/count")
    for field, length in (("logical_hex", value["numel"] * 8), ("physical_hex", value["storage_bytes"])):
        A.need(type(value[field]) is str and len(value[field]) == length * 2 and
               bytes.fromhex(value[field]).hex() == value[field], "whole canonical Torch byte string")
    return value


def bind_reference(A, custody, I, repository, reference_path, reference_pin):
    raw = custody.read(reference_path, reference_pin, 16 << 20)
    report = A.decode(raw)
    A.need(report["schema"] == REFERENCE_SCHEMA and report["status"] == REFERENCE_STATUS and
           report["source_semantics_commit"] == SOURCE_COMMIT and
           report["actual_oracle_build_commit"] == WHEEL_COMMIT and
           report["Torch_executed"] is True and report["native_HIA_executed"] is False,
           "actual fixed Torch family reference, with source/build identities separated")
    cpin = I["programs"]["cases"]
    A.need(A.same(report["cases_source"], cpin), "complete current cases program pin")
    c = A.load_module(custody.read(repository / cpin["path"], cpin, 1 << 20),
                      repository / cpin["path"], "fixed_i64_divrem_native_cases")
    original_pin = I["heaviside_fixed"]["original_cases"]
    A.need(A.same(report["original_cases_source"], original_pin), "complete unchanged original50 case source")
    original = A.load_module(custody.read(repository / original_pin["path"], original_pin, 1 << 20),
                             repository / original_pin["path"], "heaviside_original_divrem_cases")
    expected_rows, rows = c.cases(original), report["cases"]
    A.need(type(rows) is list and len(rows) == len(expected_rows) == 52, "complete ordered52 actual reference cases")
    for expected, row in zip(expected_rows, rows):
        A.need(type(row) is dict and set(row) == {"input", "left", "right", "results"} and
               A.same(row["input"], expected), "exact full recipe/order bound to real reference")
        for side in ("left", "right"):
            value, descriptor = snapshot(A, row[side]), expected[side]
            A.need(all(A.same(value[key], descriptor[key]) for key in
                       ("dtype", "width", "shape", "strides", "offset", "physical_hex")) and
                   value["storage_bytes"] == descriptor["storage_elements"] * 8,
                   "actual Torch complete input matches original physical recipe")
        A.need(type(row["results"]) is list and len(row["results"]) == len(expected["actions"]),
               "all actual reference actions")
        for action, result in zip(expected["actions"], row["results"]):
            A.need(type(result) is dict and type(result["action"]) is int and result["action"] == action and
                   result["name"] == c.ACTIONS[action], "actual action identity and order")
            if expected["expected_error"] is None:
                A.need(set(result) == {"action", "name", "status", "default"} and
                       result["status"] == "success", "successful actual Torch operation")
                value = snapshot(A, result["default"])
                A.need(value["offset"] == 0 and value["storage_bytes"] == value["numel"] * 8,
                       "fresh exact default output allocation")
            else:
                A.need(set(result) == {"action", "name", "status", "error_type", "error_message"} and
                       result["status"] == "error" and result["error_type"] == "RuntimeError" and
                       type(result["error_message"]) is str and result["error_message"],
                       "actual whole Torch RuntimeError observation")
                if expected["expected_error"] == "zero_division":
                    A.need("ZeroDivisionError" in result["error_message"], "actual integral divide-zero exception")
                else:
                    A.need(expected["expected_error"] == "shape", "fixed other refusal domain")
    A.need(sum(len(row["results"]) for row in rows) == 52 and
           sum(row["input"]["expected_error"] == "shape" for row in rows) == 2 and
           all(row["input"]["actions"] == [7] and row["input"]["expected_error"] in (None, "shape") for row in rows),
           "complete52 actual heaviside observations:50 successes and2 shape refusals")
    return report, rows, c, raw


def owner_record(A, state):
    return dict(pointer=state["pointer"], length=state["length"], live=state["live"],
                identity=A.identity(state["bytes"]))


def input_pair(A, run, reference, label):
    row, wire = reference["input"], run.wire
    commands = [run.create(row["left"])]
    if row["relation"] == "independent":
        commands.append(run.create(row["right"]))
    elif row["relation"] == "shared-storage":
        commands.append(run.alias(wire.reference(1), row["right"]))
    else:
        A.need(row["relation"] == "same-handle", "fixed operand relation")
    right_index = len(commands)
    commands += [(147, 1, 2, wire.reference(1)), (147, 1, 3, wire.reference(1)),
                 (147, 1, 2, wire.reference(right_index)), (147, 1, 3, wire.reference(right_index))]
    records = run.call(commands, label=label + "-create")
    handles = [records[0]["value"], records[right_index - 1]["value"]]
    queries = [run.metadata(records[-4], records[-3], handles[0], reference["left"], label + "-left"),
               run.metadata(records[-2], records[-1], handles[1], reference["right"], label + "-right")]
    shared = row["relation"] != "independent"
    A.need((queries[0][6] == queries[1][6]) == shared and
           (queries[0][7] == queries[1][7]) == shared and
           (handles[0] == handles[1]) == (row["relation"] == "same-handle"), "actual complete alias relation")
    return handles, queries


def numerical_case(A, run, reference, support):
    row, label = reference["input"], reference["input"]["id"]
    handles, original_queries = input_pair(A, run, reference, label)
    before_owner = run.owner(label + "-whole-inputs-before", True)
    memory = run.observe.Memory(before_owner["bytes"])
    before = [support.input_witness(memory, handle) for handle in handles]
    for side, handle in zip(("left", "right"), handles):
        A.need(memory.tensor(handle)["physical_hex"] == row[side]["physical_hex"], "whole original input Storage")
    outputs, action_results = [], []
    for result in reference["results"]:
        action, name = result["action"], result["name"]
        if result["status"] == "error":
            expected_error = 7 if row["expected_error"] == "zero_division" else 2
            error_before = run.owner(label + "-" + name + "-error-before", True)
            run.call([(150, 1, action, *handles)], label=label + "-" + name + "-refused", error=expected_error)
            error_after = run.owner(label + "-" + name + "-error-after", True)
            A.need(error_before == error_after, "refusal preserves pointer/length/live/every Owner byte")
            recovery_query, recovery_read = run.call(
                [(147, 1, 2, handles[0]), (147, 1, 3, handles[0])],
                label=label + "-" + name + "-next-success", readonly=True)
            recovery_metadata = run.metadata(recovery_query, recovery_read, handles[0],
                                             reference["left"], label + "-next-success")
            recovery_owner = run.owner(label + "-" + name + "-recovered-owner", True)
            A.need(recovery_metadata == original_queries[0] and recovery_owner == error_after,
                   "next successful packet clears error and preserves all Owner state")
            action_results.append(dict(action=action, name=name, status="PASS_EXACT_TRANSACTION_REFUSAL",
                                       native_status=expected_error, original_Torch_error=result,
                                       before=owner_record(A, error_before), after=owner_record(A, error_after),
                                       next_success_metadata=list(recovery_metadata),
                                       next_success_owner=owner_record(A, recovery_owner)))
            continue
        records = run.call([(150, 1, action, *handles), (147, 1, 2, run.wire.reference(1)),
                            (147, 1, 3, run.wire.reference(1))], label=label + "-" + name)
        native, query, read = records
        A.need(native["opcode"] == 150 and native["payload"] == b"", "unchanged150 response framing")
        expected = result["default"]
        q = run.metadata(query, read, native["value"], expected, label + "-" + name + "-default")
        A.need(q[4] == 0, "fresh output offset zero")
        outputs.append(dict(action=action, name=name, handle=native["value"], storage=q[6],
                            version=q[7], expected=expected))
        action_results.append(dict(action=action, name=name, status="PASS_EXACT_NATIVE_TORCH_BYTES_AND_LAYOUT",
                                   handle=native["value"], observed_logical_hex=read["payload"].hex(),
                                   complete_Torch_snapshot=expected))
    commands = []
    for handle in handles:
        commands += [(147, 1, 2, handle), (147, 1, 3, handle)]
    queried = run.call(commands, label=label + "-unchanged-inputs", readonly=True)
    for index, (side, handle) in enumerate(zip(("left", "right"), handles)):
        q = run.metadata(queried[2 * index], queried[2 * index + 1], handle, reference[side], label + "-" + side)
        A.need(q == original_queries[index], "all original input metadata words unchanged")
    after_owner = run.owner(label + "-whole-inputs-after", True)
    memory = run.observe.Memory(after_owner["bytes"])
    after = [support.input_witness(memory, handle) for handle in handles]
    A.need(before == after, "all original owned descriptor/Storage/Version/geometry bytes unchanged")
    for output in outputs:
        observed = memory.tensor(output["handle"])
        expected = output["expected"]
        A.need(observed["physical_hex"] == expected["physical_hex"] and
               observed["logical_hex"] == expected["logical_hex"] and
               observed["shape"] == expected["shape"] and observed["strides"] == expected["strides"] and
               observed["version"] == observed["offset"] == 0, "whole physical default-layout output")
    for field, input_values in (("handle", handles), ("storage", [q[6] for q in original_queries]),
                                ("version", [q[7] for q in original_queries])):
        values = [output[field] for output in outputs]
        A.need(len(set(values)) == len(values) and not set(values).intersection(input_values),
               "all outputs own fresh independent Tensor/Storage/Version")
    # Release both inputs first; every output must remain independently readable.
    run.call([(147, 1, 5, handle) for handle in dict.fromkeys(handles)], label=label + "-release-inputs")
    run.call([(150, 1, 7, *handles)], label=label + "-stale-inputs", error=1)
    for output in outputs:
        query, read = run.call([(147, 1, 2, output["handle"]), (147, 1, 3, output["handle"])],
                              label=label + "-" + output["name"] + "-survives", readonly=True)
        run.metadata(query, read, output["handle"], output["expected"], label + "-independent-output")
    if outputs:
        # An output alias owns storage after its original output handle has been released.
        first, expected = outputs[0], outputs[0]["expected"]
        descriptor = dict(dtype=2, shape=expected["shape"], strides=expected["strides"], offset=0,
                          storage_elements=expected["numel"])
        alias = run.call([run.alias(first["handle"], descriptor)], label=label + "-output-alias")[0]["value"]
        run.call([(147, 1, 5, first["handle"])], label=label + "-release-output-base")
        query, read = run.call([(147, 1, 2, alias), (147, 1, 3, alias)],
                              label=label + "-output-alias-survives", readonly=True)
        run.metadata(query, read, alias, expected, label + "-output-alias-survives")
        run.call([(147, 1, 5, output["handle"]) for output in outputs[1:]] + [(147, 1, 5, alias)],
                 label=label + "-release-outputs")
    final_owner = run.owner(label + "-released", True)
    final = run.observe.Memory(final_owner["bytes"])
    A.need(final.live_tensor_count() == 0 and not final.geometry_holds(), "no public or geometry ownership leak")
    return dict(id=label, status="PASS", actions=action_results,
                inputs_before=before, inputs_after=after, input_regions_exact_equal=True,
                before_owner=owner_record(A, before_owner), after_owner=owner_record(A, after_owner),
                released_owner=owner_record(A, final_owner), public_and_geometry_holds_released=True,
                native_frame_count=run.session.frames)


def run_native(A, custody, I, repository, binary, expected_binary_pin, reference_path, reference_pin, output):
    A.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
           "native observer is actual -I -S -B Python")
    repository, binary = Path(repository).absolute(), Path(binary).absolute()
    reference_path, output = Path(reference_path).absolute(), Path(output).absolute()
    A.no_links(repository)
    A.no_links(binary)
    A.no_links(reference_path)
    A.no_links(output.parent)
    A.need(not output.exists() and not output.is_symlink(), "fresh native output")
    for other in (repository, binary.parent, reference_path.parent):
        A.need(output != other and output not in other.parents and other not in output.parents,
               "separate native evidence output")
    custody.read(binary, expected_binary_pin, 16 << 20)
    for pin in I["fixed_dependencies"]:
        custody.read(repository / pin["path"], pin, 1 << 20)
    reference, rows, cases, reference_raw = bind_reference(A, custody, I, repository, reference_path, reference_pin)
    modules = {}
    for name in ("support", "wire", "observer"):
        pin = I["native_support"][name]
        modules[name] = A.load_module(custody.read(repository / pin["path"], pin, 1 << 20),
                                     repository / pin["path"], "fixed_divrem_native_" + name)
    output.mkdir(parents=True, mode=0o700)
    results, runs, active = [], [], None
    A.put(output / "bound-inputs.json", A.encode(dict(binary=expected_binary_pin, reference=reference_pin,
           cases=I["programs"]["cases"], native_support=I["native_support"], input_authority=I["authority"],
           HIA_source_and_two_cold_bound_by_common_caller=True)))
    try:
        for start in range(0, len(rows), 10):
            directory = output / ("batch-%02d" % (start // 10))
            active = modules["support"].Run(modules["wire"], modules["observer"], binary, directory)
            for row in rows[start:start + 10]:
                result = numerical_case(A, active, row, modules["support"])
                results.append(result)
                A.put(output / ("case-%02d.json" % (len(results) - 1)), A.encode(result))
            active.finish()
            runs.append(dict(path=str(directory), pid=active.session.pid, frames=active.session.frames,
                             exit_code=active.session.exit_code, rollback_bytes=active.rollback_bytes,
                             readonly_bytes=active.readonly_bytes, whole_owner_records=len(active.owners),
                             original_transport_source_unchanged=True))
            A.need(active.session.exit_code == 0, "actual native normal EOF/exit")
            active = None
        custody.read(binary, expected_binary_pin, 16 << 20)
        custody.read(reference_path, reference_pin, 16 << 20)
        custody.stable()
        A.need(len(results) == 52 and sum(len(row["actions"]) for row in results) == 52 and len(runs) == 6,
               "complete real52/52 result population and all6 stopped native processes")
        report = dict(schema=REPORT_SCHEMA, status=REPORT_STATUS,
                      actual_native_executed=True, actual_fixed_Torch_compared=True,
                      HIA_model_used_for_native_results=False, full_pytorch_rewrite_complete=False,
                      binary=expected_binary_pin, reference=reference_pin,
                      source_semantics_commit=SOURCE_COMMIT, actual_oracle_build_commit=WHEEL_COMMIT,
                      complete_cases_source=I["programs"]["cases"], cases=52, comparisons=52,
                      heaviside_comparisons=52, preserved_original_divrem_gate_required_separately=True,
                      all_complete_input_regions_equal=True, all_refusal_Owners_exact=True,
                      runtime_processes=runs, complete_results=results, source_after_functions=I["whole_function_routes"],
                      complete_input_custody=custody.files,
                      actual_SOURCE_and_two_cold_scope="common caller binds actual complete source and both cold build records")
        A.put(output / "report.json", A.encode(report))
        return report
    except BaseException:
        stopped = active.failure() if active is not None else None
        failure = dict(schema=REPORT_SCHEMA, status="FAIL_I64_HEAVISIDE_NATIVE",
                       completed_cases=len(results), active_child_exit_code=stopped, runs=runs,
                       traceback=traceback.format_exc(), binary=expected_binary_pin, reference=reference_pin,
                       qualification=False)
        A.put(output / "failure.json", A.encode(failure))
        raise
