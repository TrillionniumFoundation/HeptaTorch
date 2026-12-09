#!/usr/bin/env python3
"""Replay the complete frozen Threshold tail using the real full33 worker receipt.

The old reader requires another executor's terminal-status format. This explicit
successor replaces only that process-evidence binding with the current complete
supervisor receipt and streams. Every tail frame and physical Owner predicate is
executed from the unchanged remainder of the frozen reader.
"""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ORIGINAL = HERE.parent / "empty_saved_view_lifetime/validation/threshold_tail_readback_v2.py"
ORIGINAL_SHA256 = "27ed2235939e27eb4d85a39a89f4c4c00ea6342e8599b633b8c073a67ac9f23d"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError(message)


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(), str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def derive():
    raw = ORIGINAL.read_bytes()
    need(sha(raw) == ORIGINAL_SHA256, "exact complete frozen physical-tail reader")
    start = raw.index(b'    terminal = lib.jsonfile(a.metadata / "terminal-status.json")\n')
    end = raw.index(b'    successor = lib.jsonfile(a.directory / "successor-report.json", a.expected_report_sha256)\n', start)
    before = raw[start:end]
    after = b"    _successor_process_admission(a)\n"
    need(raw.count(before) == 1 and after not in raw, "one original process-admission block")
    adapted = raw.replace(before, after, 1)
    need(adapted.count(after) == 1 and adapted.replace(after, before, 1) == raw,
         "whole original tail reader inverse")
    def functions(value):
        text = value.decode()
        return {node.name: ast.get_source_segment(text, node).encode() for node in ast.parse(value).body
                if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
    old, new = functions(raw), functions(adapted)
    need(old.keys() == new.keys() and {name for name in old if old[name] != new[name]} == {"run"},
         "all other original reader definitions are byte-identical")
    assertions = lambda value: [ast.dump(node, include_attributes=False) for node in ast.walk(ast.parse(value))
                                if isinstance(node, ast.Assert)]
    need(assertions(raw) == assertions(adapted), "all original explicit assertion ASTs unchanged")
    return adapted, dict(schema="heptatorch.successor-extensions.tail-reader-derivation.v1",
        original_sha256=sha(raw), adapted_sha256=sha(adapted), before=before.decode(), after=after.decode(),
        whole_file_inverse_exact=True, changed_definitions=["run"],
        unchanged_definition_sha256={name:sha(body) for name,body in old.items() if name != "run"},
        original_tail_physical_predicates_changed=False, original_executor_terminal_record_reused=False,
        current_successful_worker_receipt_and_streams_required=True,
        native_execution_performed=False, Torch_executed=False)


def run(args):
    need(sys.flags.isolated and not sys.flags.optimize, "isolated unoptimized complete physical readback")
    p = load(HERE / "project.py", "successor_full33_tail_project")
    watched = p.input_inventory()
    args.output.mkdir(parents=True, exist_ok=False)
    raw, proof = derive()
    executed = args.output / "executed-original-tail-reader.py"
    executed.write_bytes(raw)
    (args.output / "reader-derivation.json").write_text(json.dumps(proof, sort_keys=True, indent=2) + "\n")
    process_proof = {}

    def process_admission(received):
        need(received is args, "original reader receives the exact current invocation")
        receipt = args.stage_receipt.resolve(strict=True)
        need(receipt.name == "observe-parameterized-threshold-f32.process.json"
             and receipt.parent.name == "logs", "actual full33 Threshold stage receipt")
        original_raw = p.read(receipt, args.expected_stage_receipt_sha256)
        process = json.loads(original_raw)
        need(process["name"] == "observe-parameterized-threshold-f32"
             and process["exit_code"] == 0 and process["timed_out"] is False
             and process["stdout_EOF"] is process["stderr_EOF"] is True
             and process["oracle_lock_used"] is True and process["timeout_seconds"] == 5400,
             "real successful locked full-matrix worker with both complete output streams")
        argv = process["argv"]
        need(argv[1:3] == ["-I", "-B"] and argv[3] == str(HERE / "threshold_replay.py"),
             "exact original isolated full33 Threshold worker role")
        values = dict(zip(argv[4::2], argv[5::2], strict=True))
        need(len(values) == 7 and values["--repository"] == str(ROOT)
             and Path(values["--build"]).resolve(strict=True) == args.build_directory
             and Path(values["--output"]).resolve(strict=True) == args.directory,
             "worker actual repository/build/output arguments")
        streams = {}
        for channel in ("stdout", "stderr"):
            stream = receipt.with_name("observe-parameterized-threshold-f32." + channel)
            content = p.read(stream, process[channel + "_sha256"])
            streams[channel] = dict(bytes=len(content), sha256=sha(content), EOF=True)
        need(streams["stderr"]["bytes"] == 0, "original strict worker stderr remains empty")
        coordinator = json.loads(p.read(receipt.parent.parent / "run.json"))
        need(process in coordinator["processes"] and coordinator["source_sha256"] == p.SOURCE
             and coordinator["native_sha256"] == p.IMAGE and coordinator["functions"] == 1009,
             "same actual1009 image in the original full33 coordinator receipt")
        interpreter = Path(argv[0]).resolve(strict=True)
        need(coordinator["source_inputs"][str(interpreter)] == sha(p.read(interpreter)),
             "actual strict reference interpreter remains source-bound")
        p.read(args.build_directory / "runtime.hepta", p.SOURCE)
        p.read(args.build_directory / "heptatorch", p.IMAGE)
        process_proof.update(schema="heptatorch.successor-extensions.real-threshold-worker.v1",
            stage_receipt_sha256=sha(original_raw), worker_argv=argv, streams=streams,
            real_recorded_child_exit_verified=True, original_executor_terminal_record_reused=False,
            native_or_Torch_executed_by_reader=False, source_sha256=p.SOURCE, native_sha256=p.IMAGE)

    module = types.ModuleType("successor_full33_frozen_tail_reader")
    module.__dict__.update(__file__=str(ORIGINAL), _successor_process_admission=process_admission)
    sys.modules[module.__name__] = module
    exec(compile(raw, str(executed), "exec", dont_inherit=True, optimize=0), module.__dict__)
    module.run(args)
    need(process_proof and all(p.sha(p.read(Path(path))) == digest for path, digest in watched.items()),
         "current worker proof executed and all original/current source inputs unchanged")
    (args.output / "process-admission.json").write_text(json.dumps(process_proof, sort_keys=True, indent=2) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("directory", "build-directory", "stage-receipt", "output"):
        parser.add_argument("--" + name, type=lambda value: Path(value).resolve(), required=True)
    parser.add_argument("--expected-report-sha256", required=True)
    parser.add_argument("--expected-stage-receipt-sha256", required=True)
    run(parser.parse_args())


if __name__ == "__main__":
    main()
