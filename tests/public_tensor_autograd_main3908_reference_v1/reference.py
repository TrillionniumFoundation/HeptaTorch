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

HERE = Path(__file__).resolve().parent
_path = HERE / "common.py"
_raw = _path.read_bytes()
if hashlib.sha256(_raw).hexdigest() != "c849c181bc1274161a8c56f3977071f67dfedd0072861f03032d2b1a3e93ba07":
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
            elif op == "relu":
                value = objects[action["input"]].relu()
                objects[action["id"]] = value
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
                value = objects[action["target"]].grad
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
        C.need(len(report["cases"]) == 40 and sum(len(row["actions"]) for row in report["cases"]) == 508
               and len(report["captures"]) == 277 and len(exceptions) == 6
               and all(row["type"] == "RuntimeError" for row in exceptions),
               "entire finite original autograd population")
        helper.finish_reference(state)
        C.recheck(observed)
        report.update(status="PASS_FINITE_PUBLIC_AUTOGRAD_PINNED_REFERENCE",
            complete_official_wheel_after_numerical_program=True,
            complete_source_inputs=observed, complete_raw_inputs=reads.unchanged(),
            complete_cases=40, complete_actions=508, complete_captures=277,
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
