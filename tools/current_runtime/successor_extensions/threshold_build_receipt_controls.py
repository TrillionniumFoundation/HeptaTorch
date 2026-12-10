#!/usr/bin/env python3
"""Exercise the actual Threshold receipt-shadow failure and its strict repair."""
import argparse
import ast
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name):
    raw = path.read_bytes()
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def binding_flow(raw, *, changed_second_receipt=False):
    """Execute the real admission/selector/recheck AST with bounded fake build I/O."""
    tree = ast.parse(raw)
    qualify = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "qualify")
    guards = [n for n in qualify.body if isinstance(n, ast.If)
              and isinstance(n.test, ast.Name) and n.test.id == "second_build"]
    need(len(guards) == 2, "the original initial and final second-build guards are both present")
    loops = [n for n in ast.walk(qualify) if isinstance(n, ast.For)
             and isinstance(n.target, ast.Tuple)
             and [x.id for x in n.target.elts if isinstance(x, ast.Name)] == ["first", "second"]]
    need(len(loops) == 1, "the actual composition selector loop is unique")
    loop = copy.deepcopy(loops[0])
    # Tensor operations are outside this source-only dataflow control. The
    # actual selector target and iterable are used, so its binding still runs.
    loop.body, loop.orelse = [ast.Pass()], []
    statements = ast.parse("second_build = args.second_build").body
    program = ast.Module(body=statements + [copy.deepcopy(guards[0]), loop,
                                          copy.deepcopy(guards[1])], type_ignores=[])
    ast.fix_missing_locations(program)
    built = dict(source_sha256="a" * 64, native_sha256="b" * 64,
                 units=[dict(name="unit", object_sha256="c" * 64)], receipt_field="unchanged")
    calls = []

    def admit(repository, directory):
        calls.append((repository, directory))
        receipt = copy.deepcopy(built)
        if changed_second_receipt and len(calls) == 2:
            receipt["receipt_field"] = "changed-after-numerical-controls"
        return receipt, {}

    namespace = dict(args=types.SimpleNamespace(repository=Path("/bounded-source-control"),
                    second_build=Path("/bounded-source-control/second")),
                    common=types.SimpleNamespace(admit_build=admit), built=copy.deepcopy(built))
    rejected = False
    try:
        exec(compile(program, "<actual-threshold-build-binding-control>", "exec"), namespace)
    except AssertionError:
        rejected = True
    need(len(calls) == 2, "the final complete build reader must execute after both selector iterations")
    return dict(rejected=rejected, build_reads=len(calls), final_selector=namespace["second"],
                receipt_preserved=namespace.get("second_build_receipt") == built)


def run():
    need(sys.flags.isolated and not sys.flags.optimize, "isolated source controls with assertions enabled")
    adapter = load(HERE / "threshold_build_receipt.py", "threshold_receipt_control_adapter")
    bridge = load(HERE / "threshold_source_admission.py", "threshold_receipt_control_bridge")
    original_helper = load(bridge.ORIGINAL, "threshold_receipt_frozen_helper")
    original = original_helper.read(original_helper.ORIGINAL, adapter.ORIGINAL_SHA256)
    contract = json.loads(original_helper.read(original_helper.CONTRACT))
    tail, tail_report = original_helper.derive(original, contract)
    fixed, fixed_report = adapter.finish_derivation(original, tail, tail_report)
    adapted, bridge_proof = bridge.derive()
    successor = types.ModuleType("threshold_receipt_actual_source_successor")
    successor.__dict__.update(__file__=str(bridge.ORIGINAL),
                              _successor_alias_admission=bridge.alias_admission)
    exec(compile(adapted, str(bridge.ORIGINAL) + "::receipt-binding-successor", "exec",
                 dont_inherit=True, optimize=0), successor.__dict__)
    need(successor.derive(original, contract) == (fixed, fixed_report),
         "the actual production bridge executes this exact receipt derivative and proof")
    old_flow = binding_flow(tail)
    repaired_flow = binding_flow(fixed)
    changed_flow = binding_flow(fixed, changed_second_receipt=True)
    need(old_flow["rejected"] and old_flow["final_selector"] == 0,
         "reproduce the actual old receipt dictionary versus selector-zero failure")
    need(not repaired_flow["rejected"] and repaired_flow["receipt_preserved"],
         "both original composed selectors run without destroying the second-build receipt")
    need(changed_flow["rejected"], "changed whole build metadata must still fail the final equality")
    rejected = []

    def reject(label, action):
        try:
            action()
        except (ValueError, AssertionError, SyntaxError):
            rejected.append(label)
        else:
            raise AssertionError("invalid observer repair was admitted: " + label)

    reject("modified-frozen-observer", lambda:adapter.finish_derivation(original + b"\n", tail, tail_report))
    reject("modified-tail-observer", lambda:adapter.finish_derivation(original, tail + b"\n", tail_report))
    reject("removed-final-build-equality", lambda:adapter.verify_alpha_equivalence(
        tail, fixed.replace(adapter.EDITS[-1][2].encode(), b"        pass\n", 1)))
    reject("changed-numerical-assertion", lambda:adapter.verify_alpha_equivalence(
        tail, fixed.replace(b'assert got["value"] == 37', b'assert got["value"] == 38', 1)))
    reject("receipt-overwritten-by-case-selector", lambda:adapter.verify_alpha_equivalence(
        tail, fixed.replace(b"for first, second in ((0, 2), (2, 0)):",
                            b"for first, second_build_receipt in ((0, 2), (2, 0)):", 1)))
    reject("second-build-final-equality-weakened", lambda:adapter.verify_alpha_equivalence(
        tail, fixed.replace(adapter.EDITS[-1][2].encode(), b"        assert True\n", 1)))
    need(adapter.inverse(fixed, fixed_report["edits"]) == original,
         "physical complete inverse includes both original tail substitutions and receipt binding")
    need(len(rejected) == 6 and len(set(rejected)) == 6, "all six malformed source controls rejected")
    return dict(schema="heptatorch.threshold-second-build-receipt.controls.v1",
        status="PASS_RECEIPT_BINDING_SOURCE_CONTROLS_ONLY", original_observer_sha256=sha(original),
        executed_observer_sha256=sha(fixed), bridge_sha256=sha(adapted),
        bridge_proof=bridge_proof, receipt_proof=fixed_report["second_build_receipt_binding"],
        old_shadow_failure_reproduced=old_flow, repaired_binding=repaired_flow,
        changed_receipt_rejected=changed_flow, invalid_sources_rejected=rejected,
        original_matrix_cases=9680, original_control_positions=158,
        whole_frozen_observer_inverse_exact=True,
        native_execution_performed=False, Torch_executed=False,
        numerical_qualification_transferred=False, original_failure_reclassified=False,
        full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = run()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps(dict(status=result["status"],
        invalid_sources_rejected=len(result["invalid_sources_rejected"]),
        native_execution_performed=False)), flush=True)


if __name__ == "__main__":
    main()
