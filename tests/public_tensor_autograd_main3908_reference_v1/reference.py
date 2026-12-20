#!/usr/bin/env python3
"""Execute the complete finite autograd fixture with the original pinned Torch."""
import argparse
import gc
import hashlib
import importlib.util
from pathlib import Path
import runpy
import struct
import sys
import traceback
import weakref
import warnings

HERE = Path(__file__).resolve().parent
_path = HERE / "common.py"
_raw = _path.read_bytes()
if hashlib.sha256(_raw).hexdigest() != "d4a425425e7c59c3550322bd709b57178cf59c75f23a5403af0d2494f77c001b":
    raise ValueError("complete source-owned reference helper")
_spec = importlib.util.spec_from_file_location("public_autograd_reference_common", _path)
C = importlib.util.module_from_spec(_spec)
exec(compile(_raw, str(_path), "exec", dont_inherit=True, optimize=0), C.__dict__)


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


GRADIENT_ACCESS_SCHEMA = "heptatorch.public.reference-local-gradient-access.v1"
GRADIENT_WARNING_MESSAGE = "The .grad attribute of a Tensor that is not a leaf Tensor is being accessed. Its .grad attribute won't be populated during autograd.backward(). If you indeed want the .grad field to be populated for a non-leaf Tensor, use .retain_grad() on the non-leaf Tensor. If you access the non-leaf Tensor by mistake, make sure you access the leaf Tensor instead. See github.com/pytorch/pytorch/pull/30531 for more information. (Triggered internally at /__w/pytorch/pytorch/build/aten/src/ATen/core/TensorBody.h:488.)"


GRADIENT_WARNING_POLICY = dict(
    schema="heptatorch.public.reference-local-gradient-warning-policy.v1",
    fixed_Torch_version="2.15.0+cpu",
    fixed_Torch_git_version="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e",
    original_failed_run=50575879141, original_failed_job=156058074818,
    complete_original_log=dict(bytes=2238281,
        sha256="09b9ed8d2b4699b7c28c020b8e3b31f47be88f192e32087ab0f6e4c13a422925"),
    original_default_filter_printed_warnings=1,
    original_failed_reference_qualification_preserved=True,
    actual_property="Tensor.grad", actual_property_read_preserved=True,
    expected_none_required=True,
    public_state=dict(is_leaf=False, requires_grad=True, retains_grad=False),
    warning_category="builtins.UserWarning", warning_message=GRADIENT_WARNING_MESSAGE,
    local_filter="always inside one catch_warnings(record=True) property read",
    warnings_per_intentional_read=1, warnings_outside_intentional_domain=0,
    exact_observer_filename_and_callsite=True, complete_warning_records_required=True,
    warning_filters_and_showwarning_restored=True,
    unexpected_warnings_refused=True, global_warning_suppression=False,
    original_strict_empty_stderr_unchanged=True, original_numeric_assertions_unchanged=True,
    original_Owner_and_lifecycle_assertions_unchanged=True,
    new_actual_Torch_execution_claimed=False)


def verify_gradient_access(need, access, expected_none, filename, lineno):
    """Admit only the one deliberate fixed-wheel warning from this exact read."""
    need(type(access) is dict and set(access) == {
        "schema", "target_identity", "public_state", "expected_none",
        "intentional_nonleaf_absence", "read_started", "read_returned", "returned_none",
        "callsite", "complete_warnings", "filters_restored", "filter_values_unchanged",
        "showwarning_restored", "policy_admitted"}, "complete local gradient access record")
    state = access["public_state"]
    need(access["schema"] == GRADIENT_ACCESS_SCHEMA
         and type(state) is dict and set(state) == {"is_leaf", "requires_grad", "retains_grad"}
         and all(type(value) is bool for value in state.values())
         and type(access["target_identity"]) is str and access["target_identity"].isdigit()
         and int(access["target_identity"]) > 0,
         "actual complete public target state and TensorImpl identity")
    intentional = expected_none and not state["is_leaf"] and state["requires_grad"] and not state["retains_grad"]
    need(type(expected_none) is bool and access["expected_none"] is expected_none
         and access["intentional_nonleaf_absence"] is intentional
         and access["read_started"] is True and access["read_returned"] is True
         and access["returned_none"] is expected_none
         and type(access["policy_admitted"]) is bool,
         "actual property return and deliberate non-leaf absence domain")
    need(type(lineno) is int and lineno > 0
         and access["callsite"] == dict(filename=filename, lineno=lineno)
         and access["filters_restored"] is True and access["filter_values_unchanged"] is True
         and access["showwarning_restored"] is True,
         "the exact read site and original warning machinery restored")
    captured = access["complete_warnings"]
    need(type(captured) is list and len(captured) == (1 if intentional else 0),
         "exact local warning population; unrelated or missing warnings are refused")
    for item in captured:
        need(item == dict(category="builtins.UserWarning", category_name="UserWarning",
                 message_type="builtins.UserWarning", message=GRADIENT_WARNING_MESSAGE,
                 filename=filename, lineno=lineno, line=None, file=None, source=None),
             "complete exact fixed-wheel non-leaf gradient warning")
    return access


def observed_gradient(tensor, event, action):
    """Read the real public property and retain every local warning as evidence."""
    state = dict(is_leaf=tensor.is_leaf, requires_grad=tensor.requires_grad, retains_grad=tensor.retains_grad)
    expected_none = action["expected"] is None
    access = dict(schema=GRADIENT_ACCESS_SCHEMA, target_identity=str(tensor._cdata),
        public_state=state, expected_none=expected_none,
        intentional_nonleaf_absence=(expected_none and not state["is_leaf"]
            and state["requires_grad"] and not state["retains_grad"]),
        read_started=True, read_returned=False, returned_none=None, callsite=None,
        complete_warnings=[], filters_restored=False, filter_values_unchanged=False,
        showwarning_restored=False, policy_admitted=False)
    event["gradient_access"] = access
    previous_filters = warnings.filters
    previous_filter_values = list(previous_filters)
    previous_showwarning = warnings.showwarning
    captured = []
    try:
        with warnings.catch_warnings(record=True) as captured:
            warnings.simplefilter("always")
            access["callsite"] = dict(filename=__file__, lineno=sys._getframe().f_lineno + 1)
            gradient = tensor.grad
        access["read_returned"] = True
        access["returned_none"] = gradient is None
    finally:
        def extra(value):
            return None if value is None else dict(
                type=type(value).__module__ + "." + type(value).__qualname__, representation=repr(value))
        access["complete_warnings"] = [dict(
            category=item.category.__module__ + "." + item.category.__qualname__,
            category_name=item._category_name,
            message_type=type(item.message).__module__ + "." + type(item.message).__qualname__,
            message=str(item.message), filename=item.filename, lineno=item.lineno,
            line=item.line, file=extra(item.file), source=extra(item.source)) for item in captured]
        access["filters_restored"] = warnings.filters is previous_filters
        access["filter_values_unchanged"] = warnings.filters == previous_filter_values
        access["showwarning_restored"] = warnings.showwarning is previous_showwarning
    verify_gradient_access(C.need, access, expected_none, __file__, access["callsite"]["lineno"])
    access["policy_admitted"] = True
    return gradient


def full_tensor(torch, value):
    logical = bytes(value.detach().contiguous().reshape(-1).view(torch.uint8).tolist())
    physical = bytes(value.untyped_storage())
    return dict(dtype=str(value.dtype), device=str(value.device), element_size=value.element_size(),
        shape=list(value.shape), strides=list(value.stride()), numel=value.numel(),
        requires_grad=value.requires_grad, is_leaf=value.is_leaf, is_view=value._is_view(),
        grad_fn=None if value.grad_fn is None else type(value.grad_fn).__name__,
        version=value._version, storage_bytes=value.untyped_storage().nbytes(),
        storage_offset_elements=value.storage_offset(), storage_offset_bytes=value.storage_offset() * value.element_size(),
        tensor_identity=str(value._cdata), storage_identity=str(value.untyped_storage()._cdata),
        base_tensor_identity=None if value._base is None else str(value._base._cdata),
        logical_values_hex=logical.hex(), logical_values_identity=C.identity(logical),
        physical_storage_hex=physical.hex(), physical_storage_identity=C.identity(physical))


def main():
    C.need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
           and sys.dont_write_bytecode and not sys.flags.isolated and not sys.flags.no_site
           and not sys.flags.ignore_environment and not sys.flags.optimize,
           "original actual CPython3.12 -B reference process")
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.absolute()
    C.need(output == output.resolve() and not output.exists(), "fresh complete reference output")
    output.mkdir(parents=True)
    contract, fixture, observed = C.sources()
    C.need(contract["local_gradient_warning_observation"] == GRADIENT_WARNING_POLICY,
           "complete fixed local gradient warning policy")
    reads = C.Reads()
    helper_path = C.ROOT / "tests/pinned_reference_custody.py"
    helper = C.module(helper_path, "public_autograd_original_custody",
                      contract["complete_original_sources"]["tests/pinned_reference_custody.py"])
    state = None
    report = dict(schema="heptatorch.public.tensor-autograd-pinned-reference.v1",
        status="FAIL_INCOMPLETE_PUBLIC_AUTOGRAD_REFERENCE", fixture_identity=contract["fixture"],
        Torch_import_attempted=False, Torch_executed=False, native_executed=False,
        allow_unverified_local=False, actual_process=None, oracle_provenance=None,
        reference_custody=None, cases=[], captures=[], returned_lifetime=None,
        host_only_rejections_not_translated_to_Torch=fixture["host_rejections"],
        public_native_ownership_not_Python_reference_counts=True,
        full_frontend_qualified=False, canonical_default_changed=False, global_coverage_counts_changed=False)

    def save():
        C.dump(output / "report.json", report)

    def capture(value, label, expected):
        tensor = full_tensor(torch, value)
        logical = bytes.fromhex(tensor["logical_values_hex"])
        C.need(tensor["dtype"] == "torch.float32" and tensor["device"] == "cpu"
               and tensor["element_size"] == 4 and tensor["shape"] == expected["shape"]
               and tensor["numel"] == len(expected["values"])
               and tensor["requires_grad"] is expected["requires_grad"]
               and logical == expected_binary(expected), "complete actual reference observation: " + label)
        if expected["strides"] is not None:
            C.need(tensor["strides"] == expected["strides"], "reference nonempty strides: " + label)
        if tensor["numel"] == 1:
            C.need(binary([value.item()]) == logical, "reference scalar item")
        path = output / "observations" / (label + ".f32")
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(logical)
        row = dict(label=label, complete_tensor=tensor, complete_values=C.whole(path, C.identity(logical))[1])
        report["captures"].append(row)
        save()
        return row

    def leaf_bindings(objects):
        return {name: None if value.grad is None else full_tensor(torch, value.grad)
                for name, value in objects.items() if value.is_leaf and value.requires_grad}

    def trajectory(case):
        row = dict(name=case["name"], actions=[], all_local_roles_released=False)
        report["cases"].append(row)
        objects = {}
        for ordinal, action in enumerate(case["actions"]):
            event = dict(ordinal=ordinal, operation=action["op"], complete_fixture_action=action)
            row["actions"].append(event)
            value = None
            op = action["op"]
            if op == "create":
                value = torch.tensor(action["values"], dtype=torch.float32, device="cpu").reshape(action["shape"])
                value.requires_grad_(action["requires_grad"])
                objects[action["id"]] = value
            elif op == "add":
                value = objects[action["left"]] + objects[action["right"]]
                objects[action["id"]] = value
            elif op == "sub":
                C.need(action["method"] in ("operator", "method"), "fixed reference sub interface")
                value = (objects[action["left"]] - objects[action["right"]]
                         if action["method"] == "operator"
                         else objects[action["left"]].sub(objects[action["right"]]))
                objects[action["id"]] = value
            elif op == "div":
                C.need(action["method"] in ("operator", "method"), "fixed reference div interface")
                value = (objects[action["left"]] / objects[action["right"]]
                         if action["method"] == "operator"
                         else objects[action["left"]].div(objects[action["right"]]))
                objects[action["id"]] = value
            elif op == "mul":
                C.need(action["method"] in ("operator", "method"), "fixed reference mul interface")
                value = (objects[action["left"]] * objects[action["right"]]
                         if action["method"] == "operator"
                         else objects[action["left"]].mul(objects[action["right"]]))
                objects[action["id"]] = value
            elif op == "neg":
                C.need(action["method"] in ("operator", "method"), "fixed reference neg interface")
                value = (-objects[action["input"]] if action["method"] == "operator"
                         else objects[action["input"]].neg())
                objects[action["id"]] = value
            elif op == "abs":
                C.need(action["method"] in ("operator", "method"), "fixed reference abs interface")
                value = (abs(objects[action["input"]]) if action["method"] == "operator"
                         else objects[action["input"]].abs())
                objects[action["id"]] = value
            elif op == "square":
                value = objects[action["input"]].square()
                objects[action["id"]] = value
            elif op == "sqrt":
                value = objects[action["input"]].sqrt()
                objects[action["id"]] = value
            elif op == "exp":
                value = objects[action["input"]].exp()
                objects[action["id"]] = value
            elif op == "relu":
                value = objects[action["input"]].relu()
                objects[action["id"]] = value
            elif op == "sub_refusal":
                C.need(action["torch_exception"] == "RuntimeError" and action["native_status"] == 2,
                       "the fixed subtract shape boundary")
                before = leaf_bindings(objects)
                try:
                    objects[action["left"]].sub(objects[action["right"]])
                except BaseException as error:
                    C.need(type(error).__name__ == "RuntimeError", "original Torch shape refusal class")
                    event["actual_exception"] = dict(type=type(error).__name__, message=str(error))
                else:
                    raise ValueError("incompatible reference subtraction unexpectedly succeeded")
                after = leaf_bindings(objects)
                C.need(before == after, "shape refusal preserves every complete reference leaf binding")
                event.update(complete_leaf_bindings_before=before, complete_leaf_bindings_after=after,
                             complete_leaf_bindings_equal=True)
            elif op == "div_refusal":
                C.need(action["torch_exception"] == "RuntimeError" and action["native_status"] == 2,
                       "the fixed divide shape boundary")
                before = leaf_bindings(objects)
                try:
                    objects[action["left"]].div(objects[action["right"]])
                except BaseException as error:
                    C.need(type(error).__name__ == "RuntimeError", "original Torch shape refusal class")
                    event["actual_exception"] = dict(type=type(error).__name__, message=str(error))
                else:
                    raise ValueError("incompatible reference division unexpectedly succeeded")
                after = leaf_bindings(objects)
                C.need(before == after, "shape refusal preserves every complete reference leaf binding")
                event.update(complete_leaf_bindings_before=before, complete_leaf_bindings_after=after,
                             complete_leaf_bindings_equal=True)
            elif op == "mul_refusal":
                C.need(action["torch_exception"] == "RuntimeError" and action["native_status"] == 2,
                       "the fixed multiply shape boundary")
                before = leaf_bindings(objects)
                try:
                    objects[action["left"]].mul(objects[action["right"]])
                except BaseException as error:
                    C.need(type(error).__name__ == "RuntimeError", "original Torch shape refusal class")
                    event["actual_exception"] = dict(type=type(error).__name__, message=str(error))
                else:
                    raise ValueError("incompatible reference multiplication unexpectedly succeeded")
                after = leaf_bindings(objects)
                C.need(before == after, "shape refusal preserves every complete reference leaf binding")
                event.update(complete_leaf_bindings_before=before, complete_leaf_bindings_after=after,
                             complete_leaf_bindings_equal=True)
            elif op == "matmul":
                value = objects[action["left"]] @ objects[action["right"]]
                objects[action["id"]] = value
            elif op == "retain_grad":
                C.need(objects[action["target"]].retain_grad() is None,
                       "actual reference retained-gradient hook")
                event["retain_grad_returned_None"] = True
            elif op == "sum":
                value = objects[action["input"]].sum()
                objects[action["id"]] = value
            elif op == "backward":
                root = objects[action["root"]]
                seed = None if action["seed"] is None else objects[action["seed"]]
                before = leaf_bindings(objects)
                try:
                    outcome = root.backward(gradient=seed, retain_graph=action["retain_graph"])
                except BaseException as error:
                    event["actual_exception"] = dict(type=type(error).__name__, message=str(error))
                    C.need(action.get("torch_exception") == type(error).__name__,
                           "exact finite reference exception class")
                else:
                    C.need("torch_exception" not in action and outcome is None,
                           "actual successful reference backward")
                    event["backward_returned_None"] = True
                after = leaf_bindings(objects)
                event.update(complete_leaf_bindings_before=before, complete_leaf_bindings_after=after)
                if "torch_exception" in action:
                    C.need(before == after, "these fixed validation or root-freed refusals preserve complete leaf gradients")
                    event["complete_leaf_bindings_equal"] = True
                del root, seed
            elif op == "grad":
                value = observed_gradient(objects[action["target"]], event, action)
                if action["expected"] is None:
                    C.need(value is None, "actual absent reference gradient")
                    event["gradient_is_none"] = True
                else:
                    C.need(value is not None, "actual reference gradient")
                    if "distinct_gradient_from" in action:
                        old = objects[action["distinct_gradient_from"]]
                        C.need(value is not old and value._cdata != old._cdata,
                               "actual retained replacement has a new TensorImpl while old remains held")
                        event["prior_held_tensor_identity"] = str(old._cdata)
                        event["new_binding_tensor_identity"] = str(value._cdata)
                        del old
                    objects[action["id"]] = value
                    if "native_new_generation_from" in action:
                        event["native_generation_not_translated_to_Python_identity"] = True
            elif op == "same_grad":
                C.need(objects[action["target"]].grad is objects[action["existing"]],
                       "repeated reference .grad preserves the held Python wrapper")
                event["same_live_wrapper"] = True
            elif op == "clear":
                C.need(action["method"] in ("assignment", "zero_grad"), "finite clear method")
                objects[action["target"]].grad = None
                event.update(binding_clear_returned=True, reference_operation="Tensor.grad = None",
                             public_requested_method=action["method"])
            elif op == "capture":
                value = objects[action["target"]]
            elif op == "close":
                for target in action["targets"]:
                    C.need(target in objects, "known reference release role")
                    del objects[target]
                event["released_python_roles"] = list(action["targets"])
                event["native_public_drop_not_translated_to_Python_refcount"] = True
            elif op == "forget":
                value_ref = weakref.ref(objects[action["target"]])
                del objects[action["target"]]
                gc.collect()
                event["local_python_wrapper_collected"] = value_ref() is None
                event["native_private_Tape_not_inferred_from_Python_gc"] = True
            elif op == "collect":
                gc.collect()
                event["Python_collection_only"] = True
            else:
                raise ValueError("unknown complete fixture operation")
            if value is not None and action.get("expected") is not None:
                event["capture"] = capture(value, case["name"] + "-" + str(ordinal), action["expected"])
            del value
            save()
        C.need(not objects, "all reference local aliases released")
        row["all_local_roles_released"] = True
        gc.collect()
        save()

    save()
    try:
        state = helper.begin(C.ROOT, output, Path(__file__), False)
        original_argv = sys.argv
        support = C.ROOT / "tests/pytorch_oracle.py"
        lock = C.ROOT / "compatibility/pytorch-oracle-lock.json"
        sys.argv = [str(support), str(output / "NEVER_EXECUTE_NATIVE"),
                    str(output / "original-oracle-failure.json"), str(lock)]
        report.update(Torch_import_attempted=True, Torch_executed=None)
        try:
            scope = runpy.run_path(str(support), run_name="public_autograd_original_pinned_oracle")
        finally:
            sys.argv = original_argv
        torch = scope["torch"]
        provenance = scope["PROVENANCE"]
        report.update(Torch_executed=True, oracle_provenance=provenance)
        report["reference_custody"] = helper.capture(
            C.ROOT, output, Path(__file__), torch, provenance, False, state)
        actual = state["context"]["initialized_process"]
        report["actual_process"] = dict(pid=actual["pid"], argv=actual["argv"], python=actual["python"])
        report.update(cpu_capability=torch.backends.cpu.get_cpu_capability(),
            c10_cpu_capability=torch._C._get_cpu_capability(), actual_threads=torch.get_num_threads(),
            actual_version=str(torch.__version__), actual_git_version=torch.version.git_version)
        C.need(report["cpu_capability"] == report["c10_cpu_capability"] == "AVX2"
               and report["actual_threads"] == 1 and report["actual_version"] == "2.15.0+cpu"
               and report["actual_git_version"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
               and provenance["status"] == "PASS" and len(provenance["checks"]) == 11
               and all(type(value) is bool and value for value in provenance["checks"].values()),
               "fixed wheel/git/version/dispatch and every original strict reference predicate")
        for case in fixture["cases"]:
            trajectory(case)
        life = fixture["lifetime"]
        def returned():
            leaf = torch.tensor(life["returned_leaf_values"], dtype=torch.float32, requires_grad=True)
            middle = leaf + leaf
            loss = middle.sum()
            weak_middle = weakref.ref(middle)
            del middle
            gc.collect()
            loss.backward()
            grad = leaf.grad
            C.need(grad is not None and leaf.grad is grad, "returned reference gradient binding")
            return leaf, loss, grad, weak_middle() is None
        leaf, loss, grad, collected = returned()
        expected = dict(shape=[2], strides=[1], values=life["gradient_expected"], requires_grad=False)
        before = capture(grad, "returned-gradient-before-parent-release", expected)
        del leaf, loss
        gc.collect()
        after = capture(grad, "returned-gradient-after-parent-release", expected)
        C.need(before["complete_tensor"] == after["complete_tensor"],
               "held reference gradient survives parent local-reference release")
        del grad
        gc.collect()
        report["returned_lifetime"] = dict(
            captures=[before, after], local_intermediate_collected=collected,
            held_gradient_survives_parent_release=True, native_Owner_lifetime_not_inferred=True)
        exceptions = [event["actual_exception"] for row in report["cases"] for event in row["actions"]
                      if "actual_exception" in event]
        C.need(len(report["cases"]) == 88 and sum(len(row["actions"]) for row in report["cases"]) == 1127
               and len(report["captures"]) == 604 and len(exceptions) == 8
               and all(row["type"] == "RuntimeError" for row in exceptions),
               "entire finite original autograd population")
        helper.finish_reference(state)
        C.recheck(observed)
        report.update(status="PASS_FINITE_PUBLIC_AUTOGRAD_PINNED_REFERENCE",
            complete_official_wheel_after_numerical_program=True,
            complete_source_inputs=observed, complete_raw_inputs=reads.unchanged(),
            complete_cases=88, complete_actions=1127, complete_captures=604,
            actual_semantic_refusals=exceptions)
    except BaseException as error:
        report["failure"] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
        raise
    finally:
        if state is not None:
            helper.finish_capture(state)
        save()
        print(report["status"], flush=True)


if __name__ == "__main__":
    main()
