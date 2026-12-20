"""Pure full-reference readback; the original custodian retains all eleven gates."""
import hashlib
import importlib.util
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent


def helper():
    path = HERE / "common.py"
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != "66f28c4abba0fc4749a05865605cced4e3e21b7496c3fa15abcf4786009f6ecc":
        raise ValueError("complete reference helper")
    spec = importlib.util.spec_from_file_location("public_autograd_reference_read_support", path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def binary(values):
    return struct.pack("<" + str(len(values)) + "f", *values)


def expected_binary(expected):
    numeric = struct.pack("<" + "f" * len(expected["values"]), *expected["values"])
    if "values_binary32_hex" not in expected:
        return numeric
    encoded = expected["values_binary32_hex"]
    if type(encoded) is not str:
        raise ValueError("expected binary32 hex must be a string")
    explicit = bytes.fromhex(encoded)
    if explicit.hex() != encoded or len(explicit) != len(numeric):
        raise ValueError("expected binary32 hex must be canonical and complete")
    for offset in range(0, len(numeric), 4):
        numeric_word, = struct.unpack_from("<I", numeric, offset)
        explicit_word, = struct.unpack_from("<I", explicit, offset)
        if numeric_word != explicit_word and (
                numeric_word & 0x7fffffff or explicit_word & 0x7fffffff):
            raise ValueError("explicit expected bits may only specify the sign of zero")
    return explicit


def observation(c, output, row, label, expected, reads):
    c.need(row["label"] == label, "complete reference capture order")
    data = row["complete_tensor"]
    raw = reads.bind(output / "observations" / (label + ".f32"))
    c.need(c.whole(row["complete_values"]["path"], c.identity(raw))[1] == row["complete_values"]
           and row["complete_values"]["path"] == str(output / "observations" / (label + ".f32"))
           and raw == expected_binary(expected) == bytes.fromhex(data["logical_values_hex"])
           and c.identity(raw) == data["logical_values_identity"],
           "every complete reference raw value and original path")
    shape, strides = expected["shape"], data["strides"]
    c.need(data["shape"] == shape and len(strides) == len(shape)
           and data["dtype"] == "torch.float32" and data["device"] == "cpu" and data["element_size"] == 4
           and data["numel"] == len(expected["values"]) and data["requires_grad"] is expected["requires_grad"]
           and all(type(x) is int and x >= 0 for x in strides)
           and type(data["version"]) is int and data["version"] >= 0
           and type(data["is_leaf"]) is bool and type(data["is_view"]) is bool,
           "all finite reference public fields and complete metadata types")
    if expected["strides"] is not None:
        c.need(strides == expected["strides"], "fixed nonempty reference strides")
    count = 1
    for dimension in shape:
        c.need(type(dimension) is int and dimension >= 0, "reference shape domain")
        count *= dimension
    c.need(count == data["numel"], "complete reference shape product")
    physical = bytes.fromhex(data["physical_storage_hex"])
    c.need(len(physical) == data["storage_bytes"]
           and c.identity(physical) == data["physical_storage_identity"]
           and type(data["storage_offset_elements"]) is int and data["storage_offset_elements"] >= 0
           and data["storage_offset_bytes"] == 4 * data["storage_offset_elements"]
           and len(physical) % 4 == 0, "whole physical reference Storage and byte units")
    logical = bytearray()
    for ordinal in range(count):
        remaining, index = ordinal, data["storage_offset_elements"]
        for dimension, stride in zip(reversed(shape), reversed(strides)):
            index += (remaining % dimension) * stride
            remaining //= dimension
        c.need(4 * index + 4 <= len(physical), "reference view span fits complete physical Storage")
        logical.extend(physical[4 * index:4 * index + 4])
    c.need(bytes(logical) == raw, "independent logical traversal of entire captured physical Storage")
    for key in ("tensor_identity", "storage_identity"):
        c.need(type(data[key]) is str and data[key].isdigit() and int(data[key]) > 0,
               "original opaque reference identity")
    c.need(data["base_tensor_identity"] is None or type(data["base_tensor_identity"]) is str
           and data["base_tensor_identity"].isdigit(), "original complete base identity")
    return dict(label=label, shape=shape, strides=strides, numel=count,
        requires_grad=data["requires_grad"], float32_dtype=True, complete_values=c.identity(raw),
        complete_original_metadata=data)


def read(reference, execution):
    c = helper()
    reference, execution = Path(reference).resolve(strict=True), Path(execution).resolve(strict=True)
    contract, fixture, observed = c.sources()
    reads = c.Reads()
    report_raw = reads.bind(reference / "report.json")
    report = c.decode(report_raw)
    c.need(report["schema"] == "heptatorch.public.tensor-autograd-pinned-reference.v1"
           and report["status"] == "PASS_FINITE_PUBLIC_AUTOGRAD_PINNED_REFERENCE"
           and report["fixture_identity"] == contract["fixture"]
           and report["Torch_import_attempted"] is True and report["Torch_executed"] is True
           and report["native_executed"] is False and report["allow_unverified_local"] is False
           and report["full_frontend_qualified"] is False and report["canonical_default_changed"] is False
           and report["global_coverage_counts_changed"] is False
           and report["public_native_ownership_not_Python_reference_counts"] is True
           and report["complete_official_wheel_after_numerical_program"] is True,
           "actual finite reference status and unchanged scope")
    c.need(report["cpu_capability"] == report["c10_cpu_capability"] == "AVX2"
           and report["actual_threads"] == 1 and report["actual_version"] == "2.15.0+cpu"
           and report["actual_git_version"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
           and report["host_only_rejections_not_translated_to_Torch"] == fixture["host_rejections"],
           "original dispatch and separate native-only host boundaries")
    custodian = c.module(c.ROOT / "tests/pinned_reference_custody.py", "public_autograd_whole_reference_reader",
        contract["complete_original_sources"]["tests/pinned_reference_custody.py"])
    qualification = custodian.read(c.ROOT, reference, execution, report, reads.bind,
        "tests/public_tensor_autograd_main3908_reference_v1/reference.py", False)
    c.need(len(qualification["original_checks"]) == 11
           and all(type(x) is bool and x for x in qualification["original_checks"].values()),
           "all eleven original predicates independently recomputed")
    captures, exceptions = [], []
    c.need(len(report["cases"]) == len(fixture["cases"]) == 32, "complete case population")
    for case, wanted in zip(report["cases"], fixture["cases"]):
        c.need(case["name"] == wanted["name"] and case["all_local_roles_released"] is True
               and len(case["actions"]) == len(wanted["actions"]), "complete case actions and release")
        for ordinal, (event, action) in enumerate(zip(case["actions"], wanted["actions"])):
            c.need(event["ordinal"] == ordinal and event["operation"] == action["op"]
                   and event["complete_fixture_action"] == action, "entire immutable source action")
            if action.get("expected") is not None:
                captures.append(observation(c, reference, event["capture"],
                    case["name"] + "-" + str(ordinal), action["expected"], reads))
            else:
                c.need("capture" not in event, "no fabricated reference capture")
            if action["op"] == "backward":
                if "torch_exception" in action:
                    error = event["actual_exception"]
                    c.need(error["type"] == action["torch_exception"] == "RuntimeError"
                           and type(error["message"]) is str and error["message"]
                           and event["complete_leaf_bindings_equal"] is True
                           and event["complete_leaf_bindings_before"] == event["complete_leaf_bindings_after"]
                           and "backward_returned_None" not in event, "actual full finite validation refusal")
                    exceptions.append(error)
                else:
                    c.need(event["backward_returned_None"] is True and "actual_exception" not in event,
                           "actual successful reference backward")
            elif action["op"] == "mul_refusal":
                error = event["actual_exception"]
                c.need(action["native_status"] == 2 and error["type"] == action["torch_exception"] == "RuntimeError"
                       and type(error["message"]) is str and error["message"]
                       and event["complete_leaf_bindings_equal"] is True
                       and event["complete_leaf_bindings_before"] == event["complete_leaf_bindings_after"],
                       "complete original reference multiplication shape refusal")
                exceptions.append(error)
            elif action["op"] == "retain_grad":
                c.need(event["retain_grad_returned_None"] is True, "actual original retained hook result")
            elif action["op"] == "grad" and "distinct_gradient_from" in action:
                preceding = [item["capture"]["complete_tensor"]["tensor_identity"]
                    for item in case["actions"][:ordinal]
                    if item["complete_fixture_action"].get("id") == action["distinct_gradient_from"]]
                c.need(len(preceding) == 1 and event["prior_held_tensor_identity"] == preceding[0]
                       and event["new_binding_tensor_identity"] == event["capture"]["complete_tensor"]["tensor_identity"]
                       and event["prior_held_tensor_identity"] != event["new_binding_tensor_identity"],
                       "complete actual held and replacement TensorImpl identities")
            elif action["op"] == "grad" and action["expected"] is None:
                c.need(event["gradient_is_none"] is True, "actual absent gradient")
            elif action["op"] == "same_grad":
                c.need(event["same_live_wrapper"] is True, "actual held reference wrapper identity")
            elif action["op"] == "clear":
                c.need(event["binding_clear_returned"] is True
                       and event["reference_operation"] == "Tensor.grad = None"
                       and event["public_requested_method"] == action["method"], "actual reference clear")
            elif action["op"] == "close":
                c.need(event["released_python_roles"] == action["targets"]
                       and event["native_public_drop_not_translated_to_Python_refcount"] is True,
                       "complete reference local releases and separate native ownership")
            elif action["op"] == "collect":
                c.need(event["Python_collection_only"] is True, "separate collection semantics")
    life = report["returned_lifetime"]
    c.need(life["held_gradient_survives_parent_release"] is True
           and life["native_Owner_lifetime_not_inferred"] is True and len(life["captures"]) == 2,
           "returned gradient retained independently of parents")
    expected = dict(shape=[2], strides=[1], values=fixture["lifetime"]["gradient_expected"], requires_grad=False)
    for row, label in zip(life["captures"],
            ("returned-gradient-before-parent-release", "returned-gradient-after-parent-release")):
        captures.append(observation(c, reference, row, label, expected, reads))
    c.need(life["captures"][0]["complete_tensor"] == life["captures"][1]["complete_tensor"],
           "complete returned gradient metadata and values unchanged")
    original_captures = [event["capture"] for case in report["cases"] for event in case["actions"]
                         if "capture" in event] + life["captures"]
    c.need(report["captures"] == original_captures and len(captures) == report["complete_captures"] == 220
           and report["complete_cases"] == 32 and report["complete_actions"] == 408
           and sum(len(row["actions"]) for row in report["cases"]) == 408
           and report["actual_semantic_refusals"] == exceptions and len(exceptions) == 6,
           "entire case/capture/action/refusal census")
    c.need(report["complete_source_inputs"] == observed, "unchanged same-workspace complete reference sources")
    c.recheck(observed)
    result = dict(schema="heptatorch.public.tensor-autograd-reference-readback.v1",
        status="PASS_COMPLETE_FINITE_PUBLIC_AUTOGRAD_REFERENCE_READBACK",
        original_reference_qualification=qualification, complete_original_reference=report,
        source_fixture=contract["fixture"], captures=captures, cases=32, actions=408,
        actual_semantic_refusals=exceptions, actual_reference_report=reads.rows[str(reference / "report.json")],
        input_custody=reads.unchanged(), native_executed_by_reader=False,
        Torch_executed_by_reader=False, full_frontend_qualified=False,
        canonical_default_changed=False, global_coverage_counts_changed=False)
    return result
