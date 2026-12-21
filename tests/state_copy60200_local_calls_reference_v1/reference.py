#!/usr/bin/env python3
"""Actual fixed-wheel reference for the shared state-copy semantic subset."""
import argparse
import json
import runpy
import struct
import sys
import traceback
import hashlib
from pathlib import Path
import types
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PACKAGE = ROOT / "tools/current_runtime/main3908_state_copy_local_calls_v1"
_common = (PACKAGE / "common.py").read_bytes()
if hashlib.sha256(_common).hexdigest() != "dcff7e28654b1005d2cda1c123bc49b717063b7e09e3140ad838c032698383c0":
    raise ValueError("complete state-copy common source")
C = types.ModuleType("state_copy_reference_common")
C.__file__ = str(PACKAGE / "common.py")
exec(compile(_common, C.__file__, "exec", dont_inherit=True, optimize=0), C.__dict__)


def snapshot(tensor):
    storage = tensor.untyped_storage()
    return {"shape": list(tensor.shape), "strides": list(tensor.stride()),
            "numel": tensor.numel(), "offset": tensor.storage_offset(),
            "requires_grad": tensor.requires_grad, "is_leaf": tensor.is_leaf,
            "version": tensor._version, "tensor_identity": str(tensor._cdata),
            "storage_identity": str(storage._cdata), "physical_hex": bytes(storage).hex()}


def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    output = a.output.resolve(strict=True)
    inputs = C.Inputs()
    spec = C.decode(inputs.bind(PACKAGE / "contract.json"))
    C.need(spec["native_execution_enabled"] is True and spec["actual_source_qualification"] is not None,
           "new source admission required before the actual reference")
    fixture = C.decode(inputs.bind(PACKAGE / "cases.json", spec["local_inputs"]["cases.json"]))
    for pin in spec["reference_inputs"].values():
        inputs.bind(C.relative(ROOT, pin["path"]), pin)
    helper_pin = spec["dependencies"]["reference_custody"]
    helper = inputs.module(C.relative(ROOT, helper_pin["path"]), helper_pin, "state_copy_reference_custody")
    report = {"schema": "heptatorch.state-copy60200.fixed-reference.v1", "status": "FAIL",
              "allow_unverified_local": False, "cases": [], "actual_process": None,
              "oracle_provenance": None, "reference_custody": None,
              "native_executed": False, "full_copy_or_load_state_dict": False,
              "primitive_specific_refusal_codes_compared_to_Torch": False}
    state = None
    try:
        state = helper.begin(ROOT, output, Path(__file__), False)
        original_argv = sys.argv
        support = ROOT / "tests/pytorch_oracle.py"
        inputs.bind(support, spec["dependencies"]["reference_oracle"])
        sys.argv = [str(support), str(output / "NEVER_EXECUTE_NATIVE"),
                    str(output / "original-oracle-failure.json"),
                    str(ROOT / "compatibility/pytorch-oracle-lock.json")]
        try:
            scope = runpy.run_path(str(support), run_name="state_copy_original_fixed_oracle")
        finally:
            sys.argv = original_argv
        torch, provenance = scope["torch"], scope["PROVENANCE"]
        report["oracle_provenance"] = provenance
        report["reference_custody"] = helper.capture(ROOT, output, Path(__file__), torch, provenance, False, state)
        process = state["context"]["initialized_process"]
        report["actual_process"] = dict(pid=process["pid"], argv=process["argv"], python=process["python"])
        C.need(provenance["status"] == "PASS" and len(provenance["checks"]) == 11
               and all(type(value) is bool and value for value in provenance["checks"].values())
               and str(torch.__version__) == "2.15.0+cpu"
               and torch.version.git_version == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
               and torch.backends.cpu.get_cpu_capability() == torch._C._get_cpu_capability() == "AVX2"
               and torch.get_num_threads() == 1, "complete original pinned Torch provenance and dispatch")
        dtypes = {0: torch.float32, 1: torch.bool, 2: torch.int64, 4: torch.float64,
                  5: torch.float16, 6: torch.bfloat16}

        def create(row):
            raw = bytes.fromhex(row["physical_hex"])
            base = (torch.frombuffer(bytearray(raw), dtype=dtypes[row["dtype"]]).clone()
                    if raw else torch.empty(0, dtype=dtypes[row["dtype"]]))
            tensor = base.as_strided(row["shape"], row["strides"], row["offset"])
            tensor.requires_grad_(row["requires_grad"])
            C.need(bytes(tensor.untyped_storage()) == raw, "literal complete reference physical storage")
            return tensor

        def copy(destination, source, expected, label):
            before = snapshot(destination)
            with torch.no_grad():
                result = destination.copy_(source)
            after = snapshot(destination)
            C.need(result is destination and after["tensor_identity"] == before["tensor_identity"]
                   and after["storage_identity"] == before["storage_identity"]
                   and after["requires_grad"] == before["requires_grad"]
                   and after["is_leaf"] == before["is_leaf"]
                   and after["version"] == before["version"] + 1
                   and after["physical_hex"] == expected,
                   "actual no-grad copy preserves destination and increments Version, including self/empty")
            for name in ("shape", "strides", "numel", "offset"):
                C.need(after[name] == before[name], "reference layout unchanged: " + name)
            return {"id": label, "before": before, "after": after}

        for case in fixture["state_copy_cases"]:
            if case["status"]:
                continue
            objects = {name: create(row) for name, row in case["roots"].items()}
            for view in case.get("views", []):
                objects[view["name"]] = objects[view["parent"]].narrow(
                    view["dimension"], view["start"], view["length"])
            destination, source = objects[case["destination"]], objects[case["source"]]
            row = copy(destination, source, case["expected"]["destination_physical_hex"], case["id"])
            row.update(kind=case["kind"],
                       all_named_tensors={name: snapshot(value) for name, value in objects.items()})
            report["cases"].append(row)

        for case in fixture["AD_lifetime_cases"]:
            def scalar(word, requires=False):
                value = torch.frombuffer(bytearray(bytes.fromhex(word)[::-1]), dtype=torch.float32).clone()
                return value.reshape(()).requires_grad_(requires)
            source = scalar(case["source_word"])
            leaf = scalar(case.get("leaf_word", case.get("destination_word")), True)
            destination, gradient = leaf, None
            kind = case["kind"]
            if kind in ("existing_gradient", "held_gradient"):
                leaf.backward()
                gradient = leaf.grad
                C.need(gradient is not None and leaf.grad is gradient, "canonical reference gradient")
            elif kind == "nonleaf":
                destination = -leaf
            elif kind == "parameter_alias":
                destination = torch.nn.Parameter(leaf.detach(), requires_grad=True)
            elif kind == "saved_version":
                result = leaf * leaf
            old_gradient = snapshot(gradient) if gradient is not None else None
            old_leaf = snapshot(leaf)
            row = copy(destination, source, bytes.fromhex(case["source_word"])[::-1].hex(), case["id"])
            row["kind"] = kind
            if gradient is not None:
                C.need(snapshot(gradient) == old_gradient, "reference existing gradient unchanged")
                C.need(old_gradient["physical_hex"] == bytes.fromhex(case["gradient_word"])[::-1].hex(),
                       "exact reference gradient words")
            if kind == "nonleaf":
                destination.backward()
                C.need(leaf.grad is not None
                       and bytes(leaf.grad.untyped_storage()).hex()
                       == bytes.fromhex(case["expected_leaf_gradient"])[::-1].hex(),
                       "original reference neg history persists")
            elif kind == "parameter_alias":
                after_leaf = snapshot(leaf)
                C.need(after_leaf["storage_identity"] == row["after"]["storage_identity"]
                       == old_leaf["storage_identity"]
                       and after_leaf["version"] == old_leaf["version"] + 1
                       and row["after"]["requires_grad"] and row["after"]["is_leaf"],
                       "actual Parameter leaf retains grad and shared version")
                row["shared_leaf_before"], row["shared_leaf_after"] = old_leaf, after_leaf
            elif kind == "saved_version":
                failure = None
                try:
                    result.backward()
                except RuntimeError as error:
                    failure = {"type": type(error).__name__, "message": str(error),
                               "traceback": traceback.format_exc()}
                row["actual_saved_refusal"] = failure
                C.need(failure is not None
                       and "one of the variables needed for gradient computation has been modified by an inplace operation" in failure["message"]
                       and leaf.grad is None, "real fixed-wheel Saved version refusal")
            elif kind == "held_gradient":
                leaf.grad = None
                C.need(snapshot(gradient) == old_gradient, "returned reference gradient survives clear")
            C.need(source.grad is None, "no differentiable reference edge to copy source")
            report["cases"].append(row)
        C.need(len(report["cases"]) == 41 and len(fixture["state_copy_cases"]) == 50,
               "36 common successful copies plus five actual AD/lifetime references")
        helper.finish_reference(state)
        report.update(status="PASS_STATE_COPY_FIXED_REFERENCE41_ONLY",
                      Torch_executed=True, complete_inputs_after=inputs.recheck())
    except BaseException:
        report["error"] = traceback.format_exc()
        raise
    finally:
        if state is not None:
            helper.finish_capture(state)
        report["complete_inputs"] = inputs.rows
        C.write(output / "report.json", report)
        print(report["status"], flush=True)


if __name__ == "__main__":
    main()
