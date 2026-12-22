"""Typed no-AD permute cases for a newly built native image and pinned Torch.

Every value and alias is obtained from actual Tensor calls. Raw dtype words are
checked against the observed root storage and compared across real executions.
The native-only closed-handle controls do not invent Torch close semantics.
"""
import math
import struct
import traceback

PLAN_SCHEMA = "heptatorch.typed-permute-noad.actual-cases.v1"
SUITE_SCHEMA = "heptatorch.typed-permute-noad.actual-suite.v1"
KINDS = {"forward": 60, "mutation": 10}
DTYPES = ["float32", "float64", "float16", "bfloat16", "int64"]
ORDERS = ["root-first", "view-first", "intermediate-first"]
WIDTHS = {"float32": 4, "float64": 8, "float16": 2, "bfloat16": 2,
          "int64": 8, "bool": 1}


def need(ok, message):
    if not ok:
        raise AssertionError("actual typed permute suite: " + message)


def decode_values(case, key="values"):
    dtype, source = case["dtype"], case[key]
    need(dtype in WIDTHS and type(source) is list, "fixed typed input values")
    if dtype == "int64":
        need(all(type(value) is int or (type(value) is str
                 and value.lstrip("-").isdigit()) for value in source),
             "int64 inputs are exact decimal integers, never floating point")
        result = [int(value) for value in source]
        need(all(-(1 << 63) <= value < (1 << 63) for value in result),
             "every exact int64 input is representable")
    elif dtype == "bool":
        need(all(type(value) is bool for value in source), "explicit bool input")
        result = list(source)
    else:
        need(all(type(value) in (int, float) or value in ("nan", "inf", "-inf", "-0.0")
                 for value in source), "fixed finite or named special floating input")
        result = [float(value) for value in source]
    need(len(result) == math.prod(case["shape"]), "complete fixed input population")
    return result


def flatten(value):
    if type(value) is list:
        return [element for child in value for element in flatten(child)]
    need(type(value) in (bool, int, float), "actual scalar returned by Tensor.tolist")
    return [value]


def floating_word(value):
    need(type(value) is float, "the already observed floating value remains floating")
    return "nan" if math.isnan(value) else "binary64le:" + struct.pack("<d", value).hex()


def decode_original_bytes(data, dtype):
    width = WIDTHS[dtype]
    need(len(data) % width == 0, "complete original logical dtype words")
    words = [data[index:index + width] for index in range(0, len(data), width)]
    if dtype == "bfloat16":
        return [struct.unpack("<f", b"\x00\x00" + word)[0] for word in words]
    code = {"float32": "f", "float64": "d", "float16": "e", "int64": "q", "bool": "?"}[dtype]
    return [struct.unpack("<" + code, word)[0] for word in words]


def snapshot(api, tensor, dtype, report, label):
    entry = dict(name=label, kind="tensor-snapshot", status="READING", raw={})
    report["observations"].append(entry)
    raw = entry["raw"]
    try:
        need(dtype in WIDTHS, "explicit observed dtype")
        expected = (getattr(api.runtime.dtypes, dtype) if api.side == "native"
                    else getattr(api.torch, dtype))
        raw["actual_dtype"] = str(tensor.dtype)
        raw["dtype_matches_expected"] = bool(tensor.dtype == expected)
        raw["shape"] = list(tensor.shape)
        raw["stride"] = list(tensor.stride())
        raw["numel"] = tensor.numel()
        raw["requires_grad"] = bool(tensor.requires_grad)
        raw["is_leaf"] = bool(tensor.is_leaf)
        raw["version"] = tensor._version
        logical = tensor.tolist()
        raw["complete_logical_values_repr"] = repr(logical)
        flat = flatten(logical)
        if api.side == "native":
            data = tensor.to_bytes()
        else:
            data = bytes(tensor.detach().contiguous().reshape(-1).view(api.torch.uint8).tolist())
        need(type(data) is bytes, "complete original logical bytes")
        raw["complete_original_dtype_bytes_hex"] = data.hex()
        raw["byte_length"] = len(data)
        need(raw["dtype_matches_expected"], "actual dtype equals the fixed dtype")
        need(all(type(value) is int and value >= 0 for value in raw["shape"])
             and all(type(value) is int for value in raw["stride"])
             and len(raw["shape"]) == len(raw["stride"])
             and type(raw["numel"]) is int
             and raw["numel"] == math.prod(raw["shape"]) == len(flat)
             and len(data) == len(flat) * WIDTHS[dtype],
             "complete observed shape, stride, count and original bytes agree")
        need(type(raw["version"]) is int and raw["version"] >= 0,
             "actual original input or result Version")
        decoded = decode_original_bytes(data, dtype)
        if dtype == "int64":
            need(all(type(value) is int for value in flat) and flat == decoded,
                 "exact int64 logical values equal all original int64 words")
            encoded, encoding = flat, "signed-int64-exact"
        elif dtype == "bool":
            need(all(type(value) is bool for value in flat) and flat == decoded,
                 "exact bool values equal all original bool bytes")
            encoded, encoding = flat, "bool"
        else:
            encoded = [floating_word(value) for value in flat]
            need(encoded == [floating_word(value) for value in decoded],
                 "every logical floating value agrees with its original dtype word")
            encoding = "exact-binary64-expansion-or-nan-class"
        actual = dict(dtype=dtype, shape=raw["shape"], stride=raw["stride"],
                      numel=raw["numel"], requires_grad=raw["requires_grad"],
                      is_leaf=raw["is_leaf"], version=raw["version"],
                      logical_encoding=encoding, logical_values=encoded)
        actual["complete_original_dtype_bytes_hex"] = data.hex()
        entry["value"] = actual
        entry["status"] = "READ"
        return actual
    except BaseException:
        entry["status"] = "FAILED"
        entry["error"] = traceback.format_exc()
        raise


def checkpoint(api, report, label):
    receipt = api.checkpoint(label)
    report["checkpoints"].append(dict(name=label, receipt=receipt))
    return receipt


def owner_unchanged(api, before, after):
    if api.side == "native":
        left, right = before["owner"], after["owner"]
        need(left["identity"] == right["identity"]
             and left["length"] == right["length"]
             and left["live"] == right["live"] == 1,
             "complete original Owner bytes remain unchanged after a refused request")
    else:
        need(before is None and after is None, "Torch has no synthetic Owner receipt")


def close_all(api, tensors):
    seen = set()
    failures = []
    for tensor in reversed(tensors):
        if id(tensor) in seen:
            continue
        seen.add(id(tensor))
        try:
            api.close(tensor)
        except BaseException as error:
            failures.append(error)
    if failures:
        for error in failures[1:]:
            failures[0].add_note("another actual Tensor close failed: " + repr(error))
        raise failures[0]


def capture_refusal(api, case, report, label, call, held):
    before = checkpoint(api, report, label + "/before-refusal")
    caught = None
    try:
        unexpected = call()
    except BaseException as error:
        caught = error
        report["diagnostics"].append(dict(
            name=label, exception_type=type(error).__name__,
            message=str(error), traceback=traceback.format_exc(),
            native_status=getattr(error, "status", None)))
    else:
        if unexpected is not None:
            held.append(unexpected)
    after = checkpoint(api, report, label + "/after-refusal")
    need(caught is not None, "the declared invalid actual Tensor call refuses")
    if api.side == "native":
        if "expected_native_status" in case:
            need(type(caught).__name__ == "NativeError"
                 and getattr(caught, "status", None) == case["expected_native_status"],
                 "the original native refusal carries the fixed status")
        else:
            need(type(caught).__name__ == case["expected_native_error"],
                 "the front-end refusal has the declared actual exception class")
    else:
        need(isinstance(caught, (TypeError, ValueError, RuntimeError, IndexError, OverflowError)),
             "the actual Torch call raises a public argument or backward error")
    owner_unchanged(api, before, after)
    return True



def alias_fact(api, tensor, report, label):
    entry = dict(name=label, kind="actual-alias-metadata", status="READING")
    report["observations"].append(entry)
    try:
        if api.side == "native":
            fact = api.runtime._metadata(tensor)
            need(type(fact["storage"]) is int and fact["storage"] > 0
                 and type(fact["version_handle"]) is int and fact["version_handle"] > 0,
                 "original native Storage and Version capabilities")
            entry["raw"] = fact
            value = dict(storage=fact["storage"], version_handle=fact["version_handle"],
                         storage_offset=fact["storage_offset"], version=fact["version"],
                         requires_grad=bool(fact["requires_grad"]))
        else:
            storage = tensor.untyped_storage()
            value = dict(storage=storage._cdata, storage_offset=tensor.storage_offset(),
                         version=tensor._version, requires_grad=bool(tensor.requires_grad))
            need(type(value["storage"]) is int and value["storage"] > 0,
                 "actual Torch storage identity, including zero-length storages")
            entry["raw"] = dict(value, storage_bytes=storage.nbytes())
        entry["status"] = "READ"
        return value
    except BaseException:
        entry["status"] = "FAILED"
        entry["error"] = traceback.format_exc()
        raise


def alias_link(api, root, view, expected_offset, report, label):
    left = alias_fact(api, root, report, label + "/root")
    right = alias_fact(api, view, report, label + "/view")
    need(left["storage"] == right["storage"],
         "permute retains the actual original Storage")
    if api.side == "native":
        need(left["version_handle"] == right["version_handle"],
             "permute retains the exact original Version capability")
    need(right["storage_offset"] == expected_offset
         and right["version"] == left["version"]
         and not left["requires_grad"] and not right["requires_grad"],
         "actual alias keeps its planned offset, current Version and no-AD state")
    return dict(same_storage=True, version_matches=True,
                storage_offset=right["storage_offset"], requires_grad=False)


def check_indexed_bytes(value, root_value, expected, dtype, offset):
    width = WIDTHS[dtype]
    data = bytes.fromhex(root_value["complete_original_dtype_bytes_hex"])
    indexes = expected["root_offsets"]
    need(value["dtype"] == root_value["dtype"] == dtype
         and value["shape"] == expected["shape"] and value["stride"] == expected["stride"]
         and value["numel"] == len(indexes) == math.prod(expected["shape"])
         and all(type(index) is int and 0 <= index < root_value["numel"] for index in indexes),
         "every actual typed result has its complete planned layout and root index population")
    indexed = b"".join(data[index * width:(index + 1) * width] for index in indexes)
    need(value["complete_original_dtype_bytes_hex"] == indexed.hex(),
         "all original dtype bits, including signed zero and exact int64, follow the axis map")
    need(not value["requires_grad"] and value["is_leaf"]
         and value["version"] == root_value["version"]
         and type(offset) is int and offset >= 0,
         "no-AD permute remains a leaf and keeps the shared Version")


def cleanup_case(api, held, primary, report, row, name):
    cleanup = dict(name=name, status="ENTERED", held_references=len(held),
                   distinct_objects=len({id(value) for value in held}))
    report["cleanup"].append(cleanup)
    try:
        close_all(api, held)
        cleanup["closed_all"] = True
        cleanup["status"] = "PASS"
    except BaseException as error:
        row["status"] = "FAIL"
        cleanup["status"] = "FAIL"
        cleanup["error"] = traceback.format_exc()
        if primary is not None:
            primary.add_note("actual typed permute cleanup failed: " + repr(error))
        else:
            raise


def run_case(api, case, report, row):
    name, dtype = case["name"], case["dtype"]
    need(dtype in DTYPES and case["kind"] in KINDS, "fixed typed permute case")
    held, primary, observed = [], None, row["observed"]
    try:
        root = api.make(case["shape"], decode_values(case), dtype, False)
        held.append(root)
        root_before = snapshot(api, root, dtype, report, name + "/root-before")
        observed["root_before"] = root_before
        need(root_before["shape"] == case["shape"] and root_before["is_leaf"]
             and not root_before["requires_grad"], "actual untracked typed root")
        target = root
        if case["layout"] is not None:
            layout = case["layout"]
            target = root.as_strided(tuple(layout["shape"]), tuple(layout["stride"]),
                                     layout["offset"])
            held.append(target)
        observed["input"] = snapshot(api, target, dtype, report, name + "/input")
        check_indexed_bytes(observed["input"], root_before, case["input"], dtype,
                            case["storage_offset"])
        observed["input_alias"] = alias_link(
            api, root, target, case["storage_offset"], report, name + "/input-alias")
        stages, tensors = [], []
        observed["stages"] = stages
        for number, (axes, expected) in enumerate(zip(
                case["permutations"], case["expected_stages"], strict=True)):
            parent = root if case["kind"] == "mutation" else target
            value = parent.permute(*axes) if axes else parent.permute(axes)
            held.append(value)
            tensors.append(value)
            target = value
            result = snapshot(api, value, dtype, report, name + "/stage-" + str(number))
            check_indexed_bytes(result, root_before, expected, dtype, case["storage_offset"])
            stages.append(dict(value=result, alias=alias_link(
                api, root, value, case["storage_offset"], report,
                name + "/stage-" + str(number) + "/alias")))
        observed["root_after_permute"] = snapshot(
            api, root, dtype, report, name + "/root-after-permute")
        need(observed["root_after_permute"] == root_before,
             "all actual alias creations preserve the complete original root")

        if case["kind"] == "mutation":
            need(case["layout"] is None and case["mutation"] in
                 ("root-copy", "identity-alias-copy"), "fixed contiguous mutation targets")
            replacement = api.make(case["shape"], decode_values(case, "replacement_values"),
                                   dtype, False)
            held.append(replacement)
            replacement_before = snapshot(api, replacement, dtype, report, name + "/replacement")
            observed["replacement"] = replacement_before
            destination = root if case["mutation"] == "root-copy" else tensors[0]
            need(destination is root or case["permutations"][0] == [0, 1],
                 "an actual contiguous root or identity alias receives copy_")
            need(api.copy_into(destination, replacement) is destination,
                 "actual copy_ returns its destination")
            root_after = snapshot(api, root, dtype, report, name + "/root-after-copy")
            observed["root_after_copy"] = root_after
            expected_root = dict(root_before,
                version=root_before["version"] + 1,
                logical_values=replacement_before["logical_values"],
                complete_original_dtype_bytes_hex=
                    replacement_before["complete_original_dtype_bytes_hex"])
            need(root_after == expected_root,
                 "actual copy changes all root words and increments its shared Version once")
            observed["stages_after_copy"] = []
            for number, (value, expected) in enumerate(zip(
                    tensors, case["expected_stages"], strict=True)):
                after = snapshot(api, value, dtype, report, name + "/alias-after-copy-" + str(number))
                check_indexed_bytes(after, root_after, expected, dtype, case["storage_offset"])
                need(after["version"] == stages[number]["value"]["version"] + 1,
                     "every alias observes exactly one shared Version increment")
                observed["stages_after_copy"].append(dict(value=after, alias=alias_link(
                    api, root, value, case["storage_offset"], report,
                    name + "/alias-after-copy-" + str(number) + "/identity")))
            observed["replacement_after_copy"] = snapshot(
                api, replacement, dtype, report, name + "/replacement-after-copy")
            need(observed["replacement_after_copy"] == replacement_before,
                 "the complete independent replacement input remains unchanged")
    except BaseException as error:
        primary = error
        row["status"] = "FAIL"
        report["diagnostics"].append(dict(name=name, exception_type=type(error).__name__,
                                         message=str(error), traceback=traceback.format_exc()))
        raise
    finally:
        cleanup_case(api, held, primary, report, row, name)


def native_lifetime(api, control, plan, report, row):
    name, dtype, order = control["name"], control["dtype"], control["order"]
    need(api.side == "native" and dtype in DTYPES and order in ORDERS,
         "explicit original native handle lifetime control")
    case_name = dtype + ("/rank3-two-aliases" if order == "intermediate-first"
                         else "/rank2-transpose")
    matches = [case for case in plan["paired_cases"] if case["name"] == case_name]
    need(len(matches) == 1, "exact lifetime input case")
    case = matches[0]
    held, primary = [], None
    try:
        root = api.make(case["shape"], decode_values(case), dtype, False)
        held.append(root)
        root_before = snapshot(api, root, dtype, report, name + "/original-root")
        first = root.permute(*case["permutations"][0])
        held.append(first)
        first_before = snapshot(api, first, dtype, report, name + "/original-first-view")
        check_indexed_bytes(first_before, root_before, case["expected_stages"][0], dtype, 0)
        row["root_before"], row["first_before"] = root_before, first_before
        row["initial_alias"] = alias_link(api, root, first, 0, report, name + "/initial-alias")
        checkpoint(api, report, name + "/before-close")
        if order == "root-first":
            api.close(root)
            row["closed_call_refused"] = capture_refusal(
                api, {"expected_native_error": "RuntimeError"}, report, name,
                lambda: root.permute(*case["permutations"][0]), held)
            row["survivor"] = snapshot(api, first, dtype, report, name + "/survivor")
            need(row["survivor"] == first_before,
                 "original permuted alias survives closing its root wrapper")
            recovery = first.permute(1, 0)
            held.append(recovery)
            row["recovery"] = snapshot(api, recovery, dtype, report, name + "/recovery")
            need(row["recovery"] == root_before,
                 "the surviving alias creates an inverse view with all original bits")
            row["survivor_alias"] = alias_link(api, first, recovery, 0, report, name + "/recovery-alias")
        elif order == "view-first":
            api.close(first)
            row["closed_call_refused"] = capture_refusal(
                api, {"expected_native_error": "RuntimeError"}, report, name,
                lambda: first.permute(1, 0), held)
            row["survivor"] = snapshot(api, root, dtype, report, name + "/survivor")
            need(row["survivor"] == root_before,
                 "original root survives closing its permuted alias wrapper")
            recovery = root.permute(*case["permutations"][0])
            held.append(recovery)
            row["recovery"] = snapshot(api, recovery, dtype, report, name + "/recovery")
            need(row["recovery"] == first_before,
                 "the surviving root creates an identical fresh alias")
            row["survivor_alias"] = alias_link(api, root, recovery, 0, report, name + "/recovery-alias")
        else:
            second = first.permute(*case["permutations"][1])
            held.append(second)
            second_before = snapshot(api, second, dtype, report, name + "/original-second-view")
            check_indexed_bytes(second_before, root_before, case["expected_stages"][1], dtype, 0)
            row["second_before"] = second_before
            row["second_alias"] = alias_link(api, root, second, 0, report, name + "/second-alias")
            api.close(first)
            api.close(root)
            row["closed_call_refused"] = capture_refusal(
                api, {"expected_native_error": "RuntimeError"}, report, name,
                lambda: first.permute(*case["permutations"][1]), held)
            row["survivor"] = snapshot(api, second, dtype, report, name + "/survivor")
            need(row["survivor"] == second_before == root_before,
                 "a transitive alias preserves original typed storage after both ancestors close")
            recovery = second.permute(*case["permutations"][0])
            held.append(recovery)
            row["recovery"] = snapshot(api, recovery, dtype, report, name + "/recovery")
            need(row["recovery"] == first_before,
                 "a transitive survivor creates a new actual view after ancestor wrapper closure")
            row["survivor_alias"] = alias_link(api, second, recovery, 0, report, name + "/recovery-alias")
        checkpoint(api, report, name + "/after-survivor-operations")
    except BaseException as error:
        primary = error
        row["status"] = "FAIL"
        report["diagnostics"].append(dict(name=name, exception_type=type(error).__name__,
                                         message=str(error), traceback=traceback.format_exc()))
        raise
    finally:
        cleanup_case(api, held, primary, report, row, name)
    row["actual_original_empty_Owner"] = api.assert_empty(name + "/complete-empty-Owner")
    row["Torch_close_equivalence_claimed"] = False


def run_suite(api, plan):
    need(api.side in ("native", "torch"), "explicit actual execution backend")
    cases = plan["paired_cases"]
    observed_kinds = {kind: sum(case["kind"] == kind for case in cases) for kind in KINDS}
    controls = [dict(name=dtype + "/" + order, dtype=dtype, order=order)
                for dtype in DTYPES for order in ORDERS]
    need(plan["schema"] == PLAN_SCHEMA and plan["paired_case_count"] == 70
         and len(cases) == len({case["name"] for case in cases}) == 70
         and observed_kinds == KINDS and plan["kind_counts"] == KINDS
         and plan["dtypes"] == DTYPES
         and all(sum(case["dtype"] == dtype for case in cases) == 14 for dtype in DTYPES)
         and plan["native_only_controls"] == controls
         and plan["native_only_control_count"] == 15
         and plan["native_empty_owner_proofs_per_cold_execution"] == 16
         and plan["required_interface"] == "Tensor.permute(*dims) with requires_grad=False",
         "exact fixed typed permute population and public interface")
    report = dict(schema=SUITE_SCHEMA, status="ENTERED", backend=api.side,
                  paired_cases=[], native_only_controls=[], checkpoints=[], diagnostics=[],
                  observations=[], cleanup=[], error=None,
                  Tensor_methods_simulated=False, full_PyTorch_qualification=False)
    try:
        for case in cases:
            row = dict(name=case["name"], status="ENTERED", observed={})
            report["paired_cases"].append(row)
            run_case(api, case, report, row)
            row["status"] = "PASS"
            api.save_progress(report)
        need([row["name"] for row in report["paired_cases"]] == [case["name"] for case in cases]
             and all(row["status"] == "PASS" for row in report["paired_cases"]),
             "all 70 complete actual paired cases were observed")
        if api.side == "native":
            report["empty_after_all_paired_cases"] = api.assert_empty("paired70/complete-empty-Owner")
            for control in controls:
                row = dict(name=control["name"], status="ENTERED")
                report["native_only_controls"].append(row)
                native_lifetime(api, control, plan, report, row)
                row["status"] = "PASS"
                api.save_progress(report)
            need([row["name"] for row in report["native_only_controls"]] ==
                 [control["name"] for control in controls]
                 and all(row["status"] == "PASS" for row in report["native_only_controls"]),
                 "all 15 original closed-handle controls were observed")
        else:
            need(report["native_only_controls"] == [], "no invented Torch close or Owner semantics")
        report["status"] = "PASS_ACTUAL_TYPED_PERMUTE_NOAD_ONLY"
        api.save_progress(report)
        return report
    except BaseException as error:
        for row in report["paired_cases"] + report["native_only_controls"]:
            if row["status"] == "ENTERED":
                row["status"] = "FAIL"
        report["status"] = "FAIL_ACTUAL_TYPED_PERMUTE_NOAD"
        report["error"] = traceback.format_exc()
        error.complete_suite_report = report
        try:
            api.save_progress(report)
        except BaseException as retention:
            error.add_note("complete partial actual suite retention failed: " + repr(retention))
        raise
