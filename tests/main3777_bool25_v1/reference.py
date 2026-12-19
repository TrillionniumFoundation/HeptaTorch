#!/usr/bin/env python3
"""Actual pinned AVX2 CPU Torch for the independent Bool/I64 public25 trajectory."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
COMMON_SHA = "73ec98140a33a5e67bd5abf6c9bd6cd226c0541b847011559145a5eb75bea10b"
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
    logical = (bytes(value.detach().view(torch.uint8).contiguous().reshape(-1).tolist())
               if value.dtype == torch.bool else
               bytes(value.detach().contiguous().reshape(-1).view(torch.uint8).tolist()))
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



def reproduce_original_observer(torch, item, adapter, original, diagnostic, attempt):
    """Retain the unmodified original observer verdict inside the same fixed Torch process."""
    attempt.update(status="IN_PROGRESS", complete_original_observation=None,
                   complete_partial_lifecycle=None, original_expected_values_changed=False)
    try:
        observed = adapter.trajectory(torch, item, original.tensor)
        attempt.update(status="UNEXPECTED_ORIGINAL_RETURN", complete_return=observed)
    except AssertionError as error:
        attempt.update(status="ORIGINAL_ASSERTION_REPRODUCED",
                       failure=dict(type=type(error).__name__, message=str(error),
                                    traceback=traceback.format_exc()))
    finally:
        partial = getattr(adapter, "CURRENT_PUBLICATION_LIFECYCLE", None)
        attempt["complete_partial_lifecycle"] = json.loads(json.dumps(partial, allow_nan=False))
    G.need(attempt["status"] == "ORIGINAL_ASSERTION_REPRODUCED"
           and attempt["failure"]["message"] == diagnostic["original_reference_failure"]["message"],
           "same original first-observation assertion; a different result is retained and rejected")
    partial = attempt["complete_partial_lifecycle"]
    G.need(partial["status"] == "IN_PROGRESS" and len(partial["observations"]) == 1
           and partial["negative_events"] == partial["complete_publication_release_roles"] == []
           and len(partial["complete_constructors"]) == 1,
           "original observer stopped before any bitwise-not operation")
    observation = partial["observations"][0]
    saved = diagnostic["complete_original_first_observation"]
    fields = ("dtype", "element_size", "shape", "strides", "numel", "storage_bytes",
              "storage_offset_elements", "version", "requires_grad", "is_leaf", "is_view",
              "logical_bytes", "logical_bytes_hex", "storage_bytes_hex")
    G.need(observation["label"] == saved["label"] == "bool-input-before"
           and all(observation["tensor"][key] == saved["tensor"][key] for key in fields)
           and observation["tensor"]["device"] == saved["tensor"]["device"] == "cpu",
           "all original fourteen actual fields reproduced; process-specific addresses retained separately")
    attempt.update(complete_original_observation=observation,
                   complete_archived_original_observation=saved,
                   original_fourteen_fields=list(fields),
                   original_fourteen_actual_fields_reproduced=True,
                   original_verdict_reclassified=False)


def trajectory(torch, item, adapter):
    return adapter.trajectory(torch, item, tensor)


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
    adapter, adapter_code = G.local("torch_case.py")
    original_observer, original_observer_code = G.local("original-reference.py")
    diagnostic_raw = reads.bind(HERE / "original-diagnostic.json",
                                G.contract()["local_inputs"]["original-diagnostic.json"])
    diagnostic = G.parse(diagnostic_raw)
    state = None
    result = dict(schema="heptatorch.main3777.bool25.reference.v1", status="FAIL_ACTUAL_REFERENCE",
                  Torch_executed=False, Torch_import_attempted=False, native_executed=False, allow_unverified_local=False,
                  runtime_qualified=False, qualification="HOLD", trajectories=[],
                  actual_process=None, oracle_provenance=None, reference_custody=None,
                  cpu_capability=None, c10_cpu_capability=None, actual_threads=None,
                  complete_actual_code=dict(helper=helper_code, cases=cases_code, adapter=adapter_code),
                  complete_original_observer_code=original_observer_code,
                  original_diagnostic_identity=G.identity(diagnostic_raw),
                  original_observer_reproductions=[])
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
            original_attempt = {}
            result["original_observer_reproductions"].append(original_attempt)
            reproduce_original_observer(torch, item, adapter, original_observer, diagnostic, original_attempt)
            observed = trajectory(torch, item, adapter)
            G.need([row["label"] for row in observed["observations"]] == item["plan"]["complete_tensor_observation_labels"],
                   "all5 complete normal25 tensor observation positions")
            result["trajectories"].append(observed)
        G.need(len(result["trajectories"]) == 1
               and sum(len(row["observations"]) for row in result["trajectories"]) == 5,
               "one complete normal25 recipe and all5 native-facing whole Tensor observations")
        actual_semantic = sum("actual_exception" in event for row in result["trajectories"] for event in row["negative_events"])
        actual_wire = sum(event.get("wire_protocol_refusal_not_translated_to_Torch") is True
                          for row in result["trajectories"] for event in row["negative_events"])
        # The two reserved/action wire refusals are not fabricated Torch exceptions.
        G.need(actual_semantic == 1 and actual_wire == 2,
               "complete actual semantic-exception and native-only boundary population")
        helper.finish_reference(state)
        result.update(status="PASS_BOOL_NOT25_ACTUAL_PINNED_AVX2_REFERENCE_TRAJECTORY",
                      complete_official_wheel_after_numerical_program=True,
                      input_custody=reads.unchanged(), complete_declared_recipes=1,
                      complete_tensor_observations=5, actual_semantic_reference_exceptions=actual_semantic,
                      native_wire_refusals_retained_without_Torch_translation=actual_wire)
    except BaseException as error:
        result["failure"] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
        raise
    finally:
        if state is not None:
            helper.finish_capture(state)
        result["complete_or_partial_publication_lifecycle"] = getattr(adapter, "CURRENT_PUBLICATION_LIFECYCLE", None)
        result["captured_inputs"] = dict(sorted(reads.rows.items()))
        G.dump(output / "report.json", result)
        print(json.dumps({key: result[key] for key in ("schema", "status", "Torch_executed", "native_executed", "qualification")}), flush=True)


if __name__ == "__main__":
    main()
