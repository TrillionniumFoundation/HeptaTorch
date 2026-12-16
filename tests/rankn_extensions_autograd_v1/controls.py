#!/usr/bin/env python3
"""Run the unchanged added chain protocol controls on exact integrated2431.

This is a separate native control run. It does not add cases to any actual
Torch population and does not rerun the other gate's 1032-case population.
"""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
GATE = ROOT / "tests/rankn_strided_chained_autograd_fix_v1/native.py"
GATE_SHA = "2cef6384ac467d3e7cc36fd3af0cc0b002c659c77a1edc08f7660b3e7de735c0"
ORIGINAL = ROOT / "tests/rankn_strided_chained_autograd_v1/native.py"
ORIGINAL_SHA = "c582ce247a8a8826f175bae31751e13665ef85f6d1418bc27c5a01f3b4a38343"
RAW_READER = ROOT / "tests/rankn_triangle_autograd_v1/replay.py"
RAW_READER_SHA = "8eced79baaec0f4c015d25d5d23446d8322d1ca89147117a75c90e2e96888945"
EXPECTED = dict(header_and_noAD_refusals=7, depth_limit_refusals=1, old60015_chain_refusals=1,
    nonleaf_grad_get_refusals=1, overlapping_intermediate_refusals=1, private_root_get_refusals=1,
    stale_refusals=9, hidden_backward_calls=1, hidden_backward_prefix_rollbacks=1,
    all_intermediate_public_handles_released=True, root_and_intermediate_lifetime_verified=True,
    all_owners_reclaimed=True, actual_torch_control_execution=False, native_out_of_memory_executed=False)


def need(condition, message):
    if not condition:
        raise ValueError(message)


def identity(path):
    raw = Path(path).read_bytes()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(path, name, expected=None):
    before = identity(path)
    need(expected is None or before["sha256"] == expected, "entire pinned control dependency: " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    need(identity(path) == before, "complete control dependency unchanged during import")
    return module


admission = load(HERE / "admission.py", "integrated2431_protocol_admission",
                 "82b3b5b5a7e65ac67710d7db71865c1fea1e8b9758711f0e30514ba9e99a0261")
native = load(GATE, "integrated2431_original_chain_protocol_gate", GATE_SHA)


def reader():
    raw = RAW_READER.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == RAW_READER_SHA, "entire unchanged raw Owner/CAS reader")
    source = raw.decode()
    definitions = {node.name: ast.get_source_segment(source, node) for node in ast.parse(source).body
                   if isinstance(node, (ast.FunctionDef, ast.ClassDef))
                   and node.name in ("Replay", "inventory", "json_lines")}
    need(set(definitions) == {"Replay", "inventory", "json_lines"}, "all complete original raw-reader definitions")
    cas = load(ROOT / "tests/rankn_views/owner_cas.py", "integrated2431_protocol_owner_cas")
    scope = dict(native=native, s=native.s, cas=cas, struct=struct, json=json, Path=Path)
    exec(compile("\n\n".join(definitions.values()) + "\n", str(RAW_READER) + ":unchanged-controls", "exec"), scope)
    need(RAW_READER.read_bytes() == raw, "complete raw reader unchanged during derivation")
    proof = dict(original=identity(RAW_READER), complete_original_definitions_unchanged=True,
                 definitions={name: hashlib.sha256(body.encode()).hexdigest() for name, body in definitions.items()})
    return scope["Replay"], scope["inventory"], proof


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("runtime", "build-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--source-sha256", required=True)
    parser.add_argument("--native-sha256", required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B with assertions enabled")
    binary, build_path = args.runtime.resolve(strict=True), args.build_report.resolve(strict=True)
    build = admission.bind(binary, build_path, args.source_sha256, args.native_sha256)
    need(identity(ORIGINAL)["sha256"] == ORIGINAL_SHA and native.DERIVATION["complete_original_inverse"]
         and "controls" in native.DERIVATION["complete_numerical_and_control_functions_unchanged"],
         "whole original control function is preserved without changing its expectations")
    original_text = ORIGINAL.read_text()
    control_body = next(ast.get_source_segment(original_text, node) for node in ast.parse(original_text).body
                        if isinstance(node, ast.FunctionDef) and node.name == "controls")
    paths = set(admission.source_paths()) | set(native.producer_paths()) | {Path(__file__).resolve(), ORIGINAL, RAW_READER}
    sources = {str(path.relative_to(ROOT)): identity(path) for path in sorted(paths)}
    args.output.mkdir(parents=True, exist_ok=False)
    for relative in sources:
        target = args.output / "producer" / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((ROOT / relative).read_bytes())
    directory = args.output / "native"
    directory.mkdir()
    run = native.Runner(binary, directory, owner_cas=True)
    session = None
    try:
        result = native.controls(run)
        need(result == EXPECTED, "all unchanged original protocol/lifetime control expectations")
        run.finish()
        session = dict(directory=directory.name, frames=run.calls, owner_observations=run.owners,
                       rollback_frames=run.rollbacks, exit_code=run.session.exit_code,
                       stdout_EOF=True, stderr_EOF=True, owner_storage=run.cas.report())
        need(session["exit_code"] == 0, "native controls exit successfully with complete terminal streams")
        Replay, inventory, transport_proof = reader()
        files = inventory(directory)
        replay = Replay(directory, build)
        recovered = native.controls(replay)
        need(recovered == result, "all original controls replay from complete native frames and Owner bytes")
        replay_session = replay.finish(session)
        need(inventory(directory) == files, "all original captured evidence remains unchanged after replay")
        post = admission.bind(binary, build_path, args.source_sha256, args.native_sha256)
        need(post == build and all(identity(ROOT / path) == pin for path, pin in sources.items()),
             "all original build inputs, control definitions and readers remain byte-identical")
        report = dict(schema="heptatorch.integrated2431.chain-protocol-controls.v1",
            status="PASS_INTEGRATED2431_UNCHANGED_PROTOCOL_AND_LIFETIME_CONTROLS", build=build,
            post_execution_build=post, controls=result, required_controls=EXPECTED,
            original_control_function_sha256=hashlib.sha256(control_body.encode()).hexdigest(),
            original_gate_derivation=native.DERIVATION, original_observer_derivation=native.observer.DERIVATION,
            raw_reader_derivation=transport_proof, sources=sources, session=session,
            complete_raw_replay=replay_session, complete_raw_files=len(files),
            native_executed=True, original_control_function_and_expectations_unchanged=True,
            raw_replay_executed_native=False, raw_replay_executed_torch=False,
            actual_torch_control_executed=False, original1032_population_reexecuted=False,
            counts_merged_into_original_populations=False, native_out_of_memory_executed=False,
            default_runtime_changed=False, full_pytorch_rewrite_complete=False)
        (args.output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
        print(json.dumps(dict(status=report["status"], controls=result, frames=session["frames"],
                             owner_observations=session["owner_observations"],
                             complete_owner_bytes_read=replay_session["complete_owner_bytes_read"])))
    except BaseException as error:
        cleanup = None
        if session is None:
            try:
                run.owner("unexpected-focused-control-failure-full-owner")
                run.finish()
            except BaseException as failure:
                cleanup = repr(failure)
        (args.output / "failure.json").write_text(json.dumps(dict(
            status="FAIL_INTEGRATED2431_FOCUSED_PROTOCOL_CONTROLS", error=repr(error),
            traceback=traceback.format_exc(), cleanup_error=cleanup, build=build,
            sources=sources, session=session), sort_keys=True, indent=2) + "\n")
        raise


if __name__ == "__main__":
    main()
