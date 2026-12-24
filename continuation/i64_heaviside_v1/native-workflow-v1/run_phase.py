#!/usr/bin/env python3
"""Supervised complete execution SOURCE or the exact original183 plus Heaviside52 native pair."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types

SUPPORT = {"path":"continuation/i64_heaviside_v1/native-workflow-v1/workflow_support.py","blob_sha":"cdd244e411cb888b4aa29cd035923672141ad44d","bytes":48505,"sha256":"baa6f0be2cfcb457c1913dc6c3ba6fea0400c6f071574dee246eefe6a8fb7ce2"}


def load_support(root):
    path = root / SUPPORT["path"]
    raw = path.read_bytes()
    actual = dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                  bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
    if actual != {key: SUPPORT[key] for key in actual}:
        raise ValueError("whole fixed workflow support")
    value = types.ModuleType("heaviside_complete_workflow_support")
    value.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("mode", choices=("source", "pair"))
    for name in ("repository", "input", "input-sha256", "output"):
        parser.add_argument("--" + name, required=True)
    for name in ("scope", "retained-root", "request", "request-sha256"):
        parser.add_argument("--" + name)
    args = parser.parse_args()
    root, output = Path(args.repository).absolute(), Path(args.output).absolute()
    B = load_support(root)
    A, custody, S, R, root, W, I, E, compiled = B.load_inputs(root, args.input, args.input_sha256)
    B.require(Path(__file__).absolute() == root / W["programs"]["phase"]["path"],
              "fixed actual finite phase program")
    try:
        if args.mode == "source":
            B.require(output.name == "source-gates" and not output.is_relative_to(root),
                      "fixed external execution SOURCE destination")
            returned = A.decode(A.encode(B.run_execution_source(A, custody, R, root, E, output)))
            reread = B.read_execution_source(A, custody, R, root, E, output)
            B.require(A.same(returned, reread), "entire returned execution SOURCE and stopped whole readback")
            pin = reread["complete_report"]["fact"]
            print(json.dumps(dict(status=reread["complete_report"]["value"]["status"], report=pin),
                             sort_keys=True), flush=True)
            return 0
        B.require(all(getattr(args, key) for key in ("scope", "retained_root", "request", "request_sha256")),
                  "explicit same-job native scope and complete original admission request")
        scope, retained = Path(args.scope).absolute(), Path(args.retained_root).absolute()
        context, executable = B.context(A, custody, S, root, retained, scope, W, "native", fresh=False)
        B.require(output == scope / "native-pair", "fixed paired native output")
        admitted = A.decode(A.encode(B.native_admission(
            A, custody, R, root, scope, W, args.request, args.request_sha256)))
        request = admitted["request"]
        B.require(A.same(request["actual_context"], context), "actual child job equals original parent admission")
        binary, references = request["binary"], request["references"]
        N = B.load_fixed(A, custody, root, E["programs"]["native_pair"], "original_complete_native_pair")
        returned = A.decode(A.encode(N.run_native_pair(
            A, custody, root, Path(binary["path"]), binary, references, output,
            execution_input_pin=W["execution_input"])))
        reread = A.decode(A.encode(N.read_native_pair(
            A, custody, root, Path(binary["path"]), binary, references, output,
            execution_input_pin=W["execution_input"])))
        B.require(A.same(returned, reread["complete_report"]["value"])
                  and returned["original_divrem_comparisons"] == 183
                  and returned["new_heaviside_comparisons"] == 52
                  and returned["stopped_native_processes"] == 11
                  and returned["same_binary_complete_original_and_new_comparisons"] is True,
                  "entire original returned pair, both whole stopped family readers and exact populations")
        B.require(A.same(admitted, B.native_admission(
            A, custody, R, root, scope, W, args.request, args.request_sha256)),
            "every original parent admission, both full image bytes and both references unchanged")
        custody.stable()
        report = dict(schema="heptatorch.i64-heaviside.native-phase.v1",
            status="PASS_COMPLETE_HEAVISIDE_NATIVE_PHASE", actual_context=context,
            binary=binary, references=references, parent_admission=admitted,
            pair_readback_identity=A.identity(A.encode(reread)),
            complete_pair_report=reread["complete_report"]["fact"],
            whole_parent_SOURCE_and_two_cold_admission_consumed=True,
            complete_SOURCE_controls_rerun_inside_native_phase=False,
            actual_HIA=True, finite_native_comparison=True,
            actual_Torch_executed_in_this_phase=False,
            bool_clone_numeric_qualification=False, full_PyTorch_qualification=False)
        pin = B.put_report(A, scope / "native-phase.json", A.encode(report))
        print(json.dumps(dict(status=report["status"], report=pin), sort_keys=True), flush=True)
        return 0
    except BaseException as error:
        failure = dict(schema="heptatorch.i64-heaviside.phase-failure.v1", mode=args.mode,
            status="FAIL_HEAVISIDE_PHASE_PRESERVED",
            error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()),
            native_numeric_qualification=False, full_PyTorch_qualification=False,
            all_preexisting_complete_outputs_retained=True)
        failure_root = output if args.mode == "source" else (Path(args.scope) if args.scope else output.parent)
        target = failure_root / ("source-failure.json" if args.mode == "source" else "native-phase-failure.json")
        try:
            target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            B.put_report(A, target, A.encode(failure))
        except BaseException:
            traceback.print_exc()
        raise


if __name__ == "__main__":
    raise SystemExit(main())
