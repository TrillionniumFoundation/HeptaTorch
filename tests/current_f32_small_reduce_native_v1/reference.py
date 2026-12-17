#!/usr/bin/env python3
"""Actual pinned AVX2 CPU Torch for the same thirteen original finite/boundary recipes."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
COMMON_SHA = "ba85b7dd3769b5b4ea1b6057149e5b41e248010646243a85d5c57a528e9c9873"
_common_path = HERE / "common.py"
assert hashlib.sha256(_common_path.read_bytes()).hexdigest() == COMMON_SHA
_spec = importlib.util.spec_from_file_location("smallreduce_application_common", _common_path)
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)

import argparse
import json
import runpy
import struct
import sys
import traceback
import warnings


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def tensor(torch, value):
    logical = bytes(value.detach().contiguous().reshape(-1).view(torch.uint8).tolist())
    physical = bytes(value.untyped_storage())
    return dict(dtype=str(value.dtype), device=str(value.device), element_size=value.element_size(),
                shape=list(value.shape), strides=list(value.stride()), numel=value.numel(),
                storage_bytes=value.untyped_storage().nbytes(),
                storage_offset_elements=value.storage_offset(),
                storage_offset_bytes=value.storage_offset() * value.element_size(),
                version=value._version, requires_grad=value.requires_grad, is_leaf=value.is_leaf,
                is_view=value._is_view(), grad_fn=None if value.grad_fn is None else type(value.grad_fn).__name__,
                grad_is_none=value.grad is None, retains_grad=value.retains_grad,
                logical_bytes=len(logical), logical_bytes_hex=logical.hex(), logical_sha256=sha(logical),
                storage_bytes_hex=physical.hex(), storage_sha256=sha(physical),
                tensor_identity=str(value._cdata), storage_identity=str(value.untyped_storage()._cdata),
                base_tensor_identity=None if value._base is None else str(value._base._cdata))



def trajectory(torch, item):
    recipe = item["recipe"]
    live = {}
    rows = []
    def mark(label):
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            observed = {name: tensor(torch, value) for name, value in live.items()}
            gradient = tensor(torch, live["base"].grad) if "base" in live and live["base"].grad is not None else None
        row = dict(label=label, tensors=observed, base_gradient=gradient,
                   warnings=[dict(type=type(value.message).__name__, message=str(value.message)) for value in caught])
        rows.append(row)
        return row
    mark("initialize")
    raw = b"".join(struct.pack("<I", int(word, 0)) for word in recipe["words"])
    values = struct.unpack("<" + "f" * len(recipe["words"]), raw)
    base = torch.tensor(values, dtype=torch.float32, device="cpu").reshape(recipe["shape"]).clone()
    base.requires_grad_(recipe["requires_grad"])
    live["base"] = live["input"] = base
    mark("create")
    if recipe.get("strided"):
        view = recipe["strided"]
        live["input"] = base.as_strided([view["count"]], [view["stride"]], view["offset"])
        mark("strided-view")
    if "refusal" in recipe:
        row = mark("refused")
        row["wire_protocol_refusal_not_translated_to_Torch"] = True
        row["original_expected_native_status"] = recipe["expected_status"]
    else:
        axis = recipe.get("axis", 0)
        live["sum"] = torch.sum(live["input"])
        mark("sum")
        mark("read-sum")
        live["mean"] = torch.mean(live["input"])
        mark("mean")
        mark("read-mean")
        live["axis-sum"] = torch.sum(live["input"], dim=axis, keepdim=False)
        mark("axis-sum")
        mark("read-axis-sum")
        live["axis-mean-keep"] = torch.mean(live["input"], dim=-1 if axis == 0 else axis, keepdim=True)
        mark("axis-mean-keep")
        mark("read-axis-mean")
        if recipe["requires_grad"] and not recipe.get("strided"):
            live["mean"].backward()
            mark("backward-mean")
            mark("read-mean-gradient")
            base.grad.zero_()
            mark("zero-gradient")
            live["axis-sum"].backward()
            mark("backward-axis-sum")
            mark("read-axis-sum-gradient")
    return dict(name=recipe["name"], recipe=recipe, selected=item["selected"], observations=rows,
                wire_refusal_translated=False)


def main():
    G.need(__debug__ and sys.flags.dont_write_bytecode and not sys.flags.isolated and not sys.flags.no_site
           and not sys.flags.ignore_environment and sys.implementation.name == "cpython"
           and sys.version_info[:2] == (3, 12), "exact original reference CPython3.12 -B invocation")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    reads = G.Reads()
    G.source_inventory(reads)
    helper, helper_code = G.original(G.REFERENCE_HELPER, "smallreduce_original_reference_custody")
    cases, cases_code = G.local("cases.py")
    state = None
    result = dict(schema="heptatorch.current-f32-small-reduce.reference.v1", status="FAIL_ACTUAL_REFERENCE",
                  Torch_executed=False, Torch_import_attempted=False, native_executed=False, allow_unverified_local=False,
                  runtime_qualified=False, qualification="HOLD", trajectories=[],
                  actual_process=None, oracle_provenance=None, reference_custody=None,
                  cpu_capability=None, c10_cpu_capability=None, actual_threads=None,
                  complete_actual_code=dict(helper=helper_code, cases=cases_code))
    try:
        state = helper.begin(G.ROOT, output, Path(__file__), False)
        original_argv = sys.argv
        support = G.ROOT / "tests/pytorch_oracle.py"
        lock = G.ROOT / "compatibility/pytorch-oracle-lock.json"
        sys.argv = [str(support), str(output / "NEVER_EXECUTE_NATIVE"), str(output / "original-oracle-failure.json"), str(lock)]
        result["Torch_import_attempted"] = True
        result["Torch_executed"] = None
        try:
            scope = runpy.run_path(str(support), run_name="smallreduce_original_pinned_oracle")
        finally:
            sys.argv = original_argv
        torch = scope["torch"]
        result["Torch_executed"] = True
        provenance = scope["PROVENANCE"]
        result["oracle_provenance"] = provenance
        result["reference_custody"] = helper.capture(G.ROOT, output, Path(__file__), torch, provenance, False, state)
        actual = state["context"]["initialized_process"]
        result["actual_process"] = dict(pid=actual["pid"], argv=actual["argv"], python=actual["python"])
        capability = torch.backends.cpu.get_cpu_capability()
        c10_capability = torch._C._get_cpu_capability()
        result.update(cpu_capability=capability, c10_cpu_capability=c10_capability,
                      actual_threads=torch.get_num_threads(),
                      actual_version=str(torch.__version__), actual_git_version=torch.version.git_version)
        G.need(capability == c10_capability == "AVX2" and torch.get_num_threads() == 1
               and str(torch.__version__) == "2.15.0+cpu"
               and torch.version.git_version == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
               and provenance["status"] == "PASS" and len(provenance["checks"]) == 11
               and all(type(value) is bool and value for value in provenance["checks"].values()),
               "actual fixed wheel/git/version/AVX2 dispatch and all eleven original strict predicates")
        fixture = cases.load()
        for item in fixture["cases"]:
            observed = trajectory(torch, item)
            G.need(len(observed["observations"]) == cases.command_count(item["recipe"]) + 1,
                   "complete original request-observation order")
            result["trajectories"].append(observed)
        G.need(len(result["trajectories"]) == 13
               and sum(len(row["observations"]) for row in result["trajectories"]) == 116,
               "all thirteen original recipes and all paired native-facing observation positions")
        helper.finish_reference(state)
        result.update(status="PASS_ALL_THIRTEEN_ACTUAL_PINNED_AVX2_REFERENCE_TRAJECTORIES",
                      complete_official_wheel_after_numerical_program=True,
                      input_custody=reads.unchanged(),
                      selected_finite_trajectories=5, unchanged_native_boundaries=5,
                      native_wire_refusals_retained_without_Torch_translation=3)
    except BaseException as error:
        result["failure"] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
        raise
    finally:
        if state is not None:
            helper.finish_capture(state)
        result["captured_inputs"] = dict(sorted(reads.rows.items()))
        G.dump(output / "report.json", result)
        print(json.dumps({key: result[key] for key in ("schema", "status", "Torch_executed", "native_executed", "qualification")}), flush=True)


if __name__ == "__main__":
    main()
