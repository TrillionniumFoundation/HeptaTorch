#!/usr/bin/env python3
"""Run the actual F32 public step inside every unchanged training48 transition."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = HERE.parent / "legacy_autograd_session_training48_v1"
FRONTEND = ROOT / "tools/current_runtime/f32_owned_sgd_pytorch_v1/client.py"
PINS = {
    "native.py": "d39111827f067404e99bf4fc7e9c039dd38b0fa9f43579b9df9c1b78f98dd4f0",
    "replay.py": "acf6f1c56c8bc3d195afda25424ec1c0f8c8efc1fd0c7d3ad11b945f9e455104",
}


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(path):
    raw = Path(path).read_bytes()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(path, name, expected=None):
    raw = path.read_bytes()
    need(expected is None or hashlib.sha256(raw).hexdigest() == expected,
         "entire frozen original module: " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(path.read_bytes() == raw, "original module unchanged while loading")
    return module


def public_call(native, frontend, events, run, ordinary, raw_response, commands, label, status):
    if len(commands) != 1 or commands[0][0] != 72:
        return ordinary(commands, label, status)
    command = commands[0]
    need(len(command) >= 2 and all(word == 0 for word in command[2:]),
         "the original public population uses the unchanged kind-0 mode-0 command")
    expected_request = native.s.wire.packet(commands)
    exchanges = []
    records = None

    def exchange(raw):
        nonlocal records
        need(type(raw) is bytes and raw == expected_request and not exchanges,
             "the real public method sends exactly one complete original request")
        records = ordinary(commands, label, status)
        response = raw_response()
        actual_status, actual_records = native.s.wire.parse(response)
        need(actual_status == status and actual_records == records,
             "the public decoder receives the complete original native or replayed response")
        exchanges.append(dict(request=raw, response=response))
        return response

    api = frontend.OwnedSGDStep(exchange, command[1])
    returned_none, error = False, None
    try:
        result = api.step()
        need(result is None and status == 0, "successful actual public step returns Python None")
        returned_none = True
    except frontend.OptimizerTransportError as caught:
        need(status != 0 and caught.status == status,
             "a real failed native transaction raises its explicit transport error")
        error = dict(type=type(caught).__name__, status=caught.status, message=str(caught))
    need(len(exchanges) == 1 and returned_none == (status == 0),
         "one native exchange and one exact public outcome")
    captured = exchanges[0]
    events.append(dict(label=label, optimizer_handle=command[1], transport_status=status,
        returned_none=returned_none, error=error,
        request_sha256=hashlib.sha256(captured["request"]).hexdigest(),
        response_sha256=hashlib.sha256(captured["response"]).hexdigest()))
    return records


def native_runner(parent, frontend, events):
    class PublicRunner(parent.Runner):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            original_exchange = self.session.exchange

            def observe_exchange(raw):
                response = original_exchange(raw)
                self.public_original_response = response
                return response

            self.session.exchange = observe_exchange

        def call(self, commands, label, status=0):
            return public_call(parent, frontend, events, self, super().call,
                lambda: self.public_original_response, commands, label, status)

    return PublicRunner


def replay_runner(parent, frontend, events):
    class PublicReplay(parent.Replay):
        def frame(self, stream, magic):
            raw = super().frame(stream, magic)
            if magic == b"HTOWNS01":
                self.public_original_response = raw
            return raw

        def call(self, commands, label, status=0):
            return public_call(parent.native, frontend, events, self, super().call,
                lambda: self.public_original_response, commands, label, status)

    return PublicReplay


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("native", "replay"), required=True)
    for name in ("runtime", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--native", type=Path)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated original native/pure gate interpreter")
    need((args.native is not None) == (args.mode == "replay"), "replay requires its complete original native directory")
    need(not args.output.exists(), "fresh complete evidence directory")
    frontend = load(FRONTEND, "training48_public_f32_frontend")
    module_name = "native.py" if args.mode == "native" else "replay.py"
    parent = load(ORIGINAL / module_name, "training48_public_original_gate", PINS[module_name])
    native = parent if args.mode == "native" else parent.native
    for name, sha in PINS.items():
        need(identity(ORIGINAL / name)["sha256"] == sha, "both complete original numerical and raw gates")
    original_paths = native.producer_paths
    native.producer_paths = lambda: list(dict.fromkeys([*original_paths(), FRONTEND, Path(__file__).resolve()]))
    sources = {str(path): identity(path) for path in native.producer_paths()}
    rows, reference = native.reader.read(args.reference, native.cases.cases())
    need(len(rows) == 48 and all(row["outcome"]["initial_step_returned_none"] is True
         and all(step["step_returned_none"] is True and step["none_step_returned_none"] is True
                 for step in row["outcome"]["backward"]) for row in rows),
         "all 432 actual PyTorch optimizer calls returned None")
    events = []
    if args.mode == "native":
        parent.Runner = native_runner(parent, frontend, events)
        expected_events = None
    else:
        parent.Replay = replay_runner(parent, frontend, events)
        expected_events = [json.loads(line) for line in
            (args.native / "public-events.jsonl").read_text().splitlines()]
        previous_public = json.loads((args.native / "public-entry-report.json").read_text())
        need(previous_public["status"] == "PASS_NATIVE_PUBLIC_F32_OWNED_STEP48"
             and previous_public["reference"] == reference
             and previous_public["public_events"] == identity(args.native / "public-events.jsonl"),
             "the complete original successful public native entry and exact actual reference")
    argv = [str(ORIGINAL / module_name), "--runtime", str(args.runtime),
        "--build-report", str(args.build_report), "--reference", str(args.reference),
        "--output", str(args.output)]
    if args.mode == "replay":
        argv += ["--native", str(args.native)]
    saved_argv = sys.argv
    result = dict(schema="heptatorch.triangle-owned-training.public-step48.v1", status="RUNNING",
        mode=args.mode, reference=reference, source_inputs=sources,
        complete_original_native_execute_unchanged=True,
        complete_original_tensor_optimizer_owner_predicates_unchanged=True,
        all_native_requests_and_recorded_frames_unchanged=True,
        numerical_arithmetic_in_frontend=False, actual_torch_executed_here=False,
        native_executed_here=args.mode == "native", full_pytorch_rewrite_complete=False,
        transport_error_is_not_claimed_as_torch_optimizer_exception=True)
    try:
        sys.argv = argv
        parent.main()
        need(len(events) == 480 and len({event["label"] for event in events}) == 480,
             "all 432 public optimizer calls and 48 actual stale-handle controls")
        success = [event for event in events if event["returned_none"]]
        failed = [event for event in events if not event["returned_none"]]
        need(len(success) == 432 and all(event["transport_status"] == 0 and event["error"] is None for event in success)
             and len(failed) == 48 and all(event["label"].endswith(":stale-optimizer")
                 and event["transport_status"] == event["error"]["status"] == 1 for event in failed),
             "every real public None result and every separate native transaction error")
        if expected_events is not None:
            need(events == expected_events, "all actual public calls replay from complete original response bytes")
        primary = json.loads((args.output / "report.json").read_text())
        need(primary["cases"] == 48 and primary["actual_torch_tensor_state_comparison"] is True
             and primary["native_mode0_python_none_return_qualified"] is False
             and primary["gradient_injected_by_test"] is False,
             "unchanged complete primary Tensor/state gate retains its original low-level qualification scope")
        need(primary["status"] == ("PASS_NATIVE_TRIANGLE_OWNED_TRAINING_ACTUAL_DIFFERENTIAL" if args.mode == "native"
             else "PASS_COMPLETE_TRIANGLE_OWNED_TRAINING_ACTUAL_DIFFERENTIAL_READBACK"),
             "complete original actual numerical gate passed")
        need(all(identity(path) == expected for path, expected in sources.items()),
             "all complete original and public producer inputs unchanged")
        result.update(status="PASS_NATIVE_PUBLIC_F32_OWNED_STEP48" if args.mode == "native"
            else "PASS_COMPLETE_PUBLIC_F32_OWNED_STEP48_REPLAY", cases=48,
            public_successful_steps=432, public_none_results=432, actual_torch_none_results=432,
            native_stale_optimizer_errors=48, native_tensor_state_counts=primary["counts"],
            primary_report=identity(args.output / "report.json"), primary_status=primary["status"],
            original_native_mode0_return_flag_modified=False, python_none_return_qualified=True,
            public_reference_comparison_complete=True, all_original_inputs_unchanged=True)
    except BaseException as exc:
        result.update(status="FAIL_PUBLIC_F32_OWNED_STEP48", exception_type=type(exc).__name__,
            message=str(exc), traceback=traceback.format_exc())
        raise
    finally:
        sys.argv = saved_argv
        if args.output.is_dir():
            events_path = args.output / "public-events.jsonl"
            with events_path.open("x") as stream:
                for event in events:
                    stream.write(json.dumps(event, sort_keys=True, separators=(",", ":")) + "\n")
            result["public_events"] = identity(events_path)
            with (args.output / "public-entry-report.json").open("x") as stream:
                stream.write(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in
        ("status", "cases", "public_successful_steps", "public_none_results", "native_stale_optimizer_errors")}))


if __name__ == "__main__":
    main()
