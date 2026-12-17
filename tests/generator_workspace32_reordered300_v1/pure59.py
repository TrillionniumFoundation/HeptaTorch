#!/usr/bin/env python3
"""Replay all original59 assertions and complete captured Owner bytes without execution."""
import argparse
import contextlib
import json
from pathlib import Path
import struct
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import support as S
S.flags()
if __name__ == "__main__":
    sys.addaudithook(S.pure_audit)
import native59 as N
import stage as source_stage
import resource_budget as E
assert sys.path.pop(0) == str(HERE)


def full_inputs(rows, inputs):
    for name, wanted in rows.items():
        inputs.bind(name, wanted["sha256"])
        S.need(inputs.rows[str(Path(name).absolute())] == wanted,
               "complete original bytes, mode and physical input identity")


def full_links(args, group, modules, inputs):
    build = args.capsule / "native"
    manifest = json.loads(inputs.bind(build / "manifest.json", S.MANIFEST))
    objects = [inputs.bind(build / (row["name"] + ".o")) for row in manifest["units"]]
    S.need(len(objects) == 51, "all51 original common2662 objects")
    probe = inputs.bind(args.stage / "qualifier/probe.hia")
    rows = group["tool_and_probe_processes"]
    compiled = [r for r in rows if r["binary_sha256"] == S.COMPILER
                and r["input_sha256"] == S.sha(probe) and r["exit_code"] == 0]
    S.need(len(compiled) == 1, "single actual original probe compilation")
    probe_object = inputs.bind(Path(compiled[0]["directory"]) / "stdout.bin",
                               compiled[0]["stdout_sha256"])
    requests = (
        ("current51_object_probe_link", "actual_current51_probe_sha256", S.RUNTIME_LINKER,
         modules["processes"].link_request(b"HIASTKR1", objects + [probe_object], b"probe"),
         "step-probe"),
        ("current51_object_reordered_link", "actual_current51_reordered_image_sha256", S.LINKER,
         modules["processes"].link_request(b"HIACGS01", objects[::-1], b"step"),
         "reordered-service"),
    )
    for field, image_field, tool, request, filename in requests:
        matches = [row for row in rows if row[field]]
        S.need(len(matches) == 1, "single actual complete-object link")
        row = matches[0]
        S.need(row["binary_sha256"] == tool and row["exit_code"] == 0
               and inputs.bind(Path(row["directory"]) / "input.bin") == request,
               "whole ordered current-object request equals original captured request")
        produced = inputs.bind(Path(row["directory"]) / "stdout.bin", group[image_field])
        S.need(inputs.bind(args.records / "entry59/original" / filename) == produced,
               "actual executed image is the entire actual linker output")
    S.need(S.sha(requests[0][3]) == S.PROBE_REQUEST, "same original52-object request")


class ToolReplay:
    def __init__(self, rows, replay_original, inputs):
        self.rows, self.output, self.inputs = rows, Path(replay_original), inputs
        self.index = 0
        self.path_bindings = []

    def run(self, argv, **kwargs):
        S.need(type(argv) is list and len(argv) == 1 and
               set(kwargs) == {"input", "capture_output", "env", "timeout"} and
               kwargs["capture_output"] is True and kwargs["env"] == {"PATH": ""} and
               kwargs["timeout"] == 30, "entire original tool call contract")
        S.need(self.index < len(self.rows), "no additional replayed tool invocation")
        row = self.rows[self.index]
        requested = Path(argv[0]).resolve(strict=True)
        original = Path(row["argv"][0]).resolve(strict=True)
        if requested != original:
            S.need(row["kind"] == "qualification-owned-step-probe"
                   and requested == self.output / "step-probe",
                   "only the newly replayed identical probe has a different artifact path")
        S.need(S.sha(requested.read_bytes()) == row["binary_sha256"],
               "replayed executable is the complete original admitted ELF")
        actual_input = self.inputs.bind(Path(row["directory"]) / "input.bin", row["input_sha256"])
        S.need(type(kwargs["input"]) is bytes and kwargs["input"] == actual_input,
               "every original test-produced request equals its entire actual recorded request")
        values = {}
        for stream in ("stdout", "stderr"):
            raw = self.inputs.bind(Path(row["directory"]) / (stream + ".bin"), row[stream + "_sha256"])
            S.need(len(raw) == row[stream + "_bytes"], "whole actual replay stream")
            values[stream] = raw
        self.path_bindings.append(dict(index=self.index, actual_argv=row["argv"],
            replay_requested_argv=argv, complete_ELF_sha256=row["binary_sha256"],
            raw_input_sha256=S.sha(actual_input), actual_pid=row["pid"]))
        self.index += 1
        return types.SimpleNamespace(args=argv, returncode=row["exit_code"], **values)


def replay_sessions(base, children, root, inputs):
    instances = []

    class Session(base):
        def __init__(self, executable, preexec_fn=None):
            S.need(preexec_fn is None and len(instances) < len(children),
                   "only both original persistent sessions")
            self.child = children[len(instances)]
            self.root = Path(root)
            self.executable = Path(executable).resolve(strict=True)
            S.need(S.sha(self.executable.read_bytes()) == self.child["proc_exe_sha256"],
                   "complete identical actual persistent image")
            self.frames, self.closed = 0, False
            self.pending_request, self.pending_response, self.read_offset = None, None, 0
            session = self

            class Pipe:
                def write(self, raw):
                    S.need(session.pending_request is not None and bytes(raw) == session.pending_request
                           and not getattr(session, "request_written", False),
                           "original complete frame write exactly equals captured wire")
                    session.request_written = True
                    return len(raw)

                def flush(self):
                    S.need(session.request_written, "flush follows original complete write")

                def close(self):
                    S.need(session.frames == len(session.child["frames"]), "all actual frames replayed before close")

            class Process:
                def __init__(self):
                    self.stdin, self.returncode = Pipe(), None

                def communicate(self, *args, **kwargs):
                    S.need(args == () and kwargs == {"timeout": 30} and self.stdin is None
                           and not session.closed and session.frames == len(session.child["frames"]),
                           "one original completed session close")
                    directory = session.root / session.child["directory"]
                    end = session.child["communications"][0]
                    out = inputs.bind(directory / "close-00.stdout", end["stdout_sha256"])
                    err = inputs.bind(directory / "close-00.stderr", end["stderr_sha256"])
                    S.need(end["stdout_EOF"] is True and end["stderr_EOF"] is True
                           and end["exit_code"] == 0 and out == err == b"",
                           "actual clean close is completely preserved")
                    self.returncode = end["exit_code"]
                    session.closed = True
                    return out, err

                def kill(self):
                    raise RuntimeError("original assertion failed during zero-process replay")

            self.process = Process()
            instances.append(self)

        def exact(self, size):
            S.need(type(size) is int and size >= 0 and self.pending_response is not None
                   and self.read_offset + size <= len(self.pending_response),
                   "original exact read stays within complete recorded frame")
            raw = self.pending_response[self.read_offset:self.read_offset + size]
            self.read_offset += size
            return raw

        def raw(self, body):
            S.need(not self.closed and self.frames < len(self.child["frames"]), "next original actual frame")
            frame = self.child["frames"][self.frames]
            directory = self.root / frame["directory"]
            self.pending_request = inputs.bind(directory / "request.bin", frame["request_sha256"])
            self.pending_response = inputs.bind(directory / "response.bin", frame["response_sha256"])
            S.need(self.pending_request == b"HTOWNR01" + struct.pack("<Q", len(body)) + bytes(body),
                   "original packet generation equals actual complete frame")
            self.read_offset, self.request_written = 0, False
            previous = self.frames
            result = base.raw(self, body)
            S.need(self.frames == previous + 1 and self.request_written
                   and self.read_offset == len(self.pending_response),
                   "unchanged original response parser consumed the whole actual response")
            self.pending_request = self.pending_response = None
            return result

    return Session, instances


def replay_original(args, group, modules, inputs, out):
    package = args.stage / "qualifier"
    base = S.module(package / "client.py", "client", inputs)
    native_root = args.records / "entry59/native"
    Session, instances = replay_sessions(base.Session, group["native_children"], native_root, inputs)
    base.Session = Session
    prior = sys.modules.get("client")
    sys.modules["client"] = base
    try:
        original = S.module(package / "test_entry.py", "original59_zero_process_reexecution", inputs)
        target = out / "original"
        transport = ToolReplay(group["tool_and_probe_processes"], target, inputs)
        original.subprocess = transport
        argv = [str(package / "test_entry.py"), "--build", str(args.capsule / "native"),
                "--stack-build", str(args.first), "--output", str(target)]
        with modules["run"].entry_output(out, argv):
            code = original.main()
        S.need(code is None and transport.index == 71 and len(instances) == 2
               and all(instance.closed for instance in instances)
               and sum(instance.frames for instance in instances) == 5,
               "all original59 assertions,71 tool calls and five persistent frames replayed")
        original_raw = inputs.bind(args.records / "entry59/original/report.json")
        replayed_raw = inputs.bind(target / "report.json")
        S.need(replayed_raw == original_raw, "entire original59 result reproduced byte for byte")
        return dict(original_report=S.pin(original_raw), replayed_report=S.pin(replayed_raw),
                    tool_calls=71, persistent_sessions=2, persistent_frames=5,
                    whole_original_expectation_source_unchanged=True,
                    exact_actual_requests_and_responses=True,
                    explicit_replay_path_bindings=transport.path_bindings,
                    native_executed=False, Torch_executed=False)
    finally:
        if prior is None:
            sys.modules.pop("client", None)
        else:
            sys.modules["client"] = prior


def main():
    parser = N.arguments(argparse.ArgumentParser(description=__doc__))
    parser.add_argument("--records", type=Path, required=True)
    args = parser.parse_args()
    for name in ("support", "capsule", "stage", "first", "second", "upstream", "toolchain", "records", "project"):
        setattr(args, name, getattr(args, name).resolve(strict=True))
    out = args.output.absolute()
    S.need(not out.exists(), "fresh independent pure59 output")
    out.mkdir(parents=True)
    inputs = S.Inputs()
    result = dict(schema="heptatorch.common2662.workspace32.original59.pure.reordered300.v1", status="FAIL",
        error=None, native_executed=False, Torch_executed=False,
        original131_qualified=False, original35_qualified=False,
        historical_full20_source_lineage_replayed=False, full_pytorch_rewrite_complete=False)
    code = 1
    try:
        E.bind_sources(S, args, inputs)
        for name in ("pure59.py", "native59.py", "stage.py", "support.py"):
            inputs.bind(HERE / name)
        before = N.whole_pair(args, inputs)
        source = source_stage.verify_stage(args.stage, args.support, args.capsule, inputs)
        report_raw = inputs.bind(args.records / "report.json")
        report = json.loads(report_raw)
        S.need(report["status"] == "PASS_ORIGINAL59_NUMERICS_WITH_EXPLICIT_REORDERED300_BUDGET"
               and report["resource_budget_policy"] == E.POLICY
               and report["original_30_second_execution_qualified"] is False
               and report["cases"] == 59 and report["native_sha256"] == S.IMAGE
               and report["source_sha256"] == S.SOURCE and report["error"] is None
               and report["original131_qualified"] is False
               and report["historical_full20_source_lineage_replayed"] is False,
               "actual completed and bounded original59 native execution")
        full_inputs(report["inputs"], inputs)
        group = report["groups"]["entry59"]
        S.need(json.loads(inputs.bind(args.records / "entry59/report.json")) == group,
               "entire actual original subgroup report")
        with S.fixture_modules(args.support, inputs):
            reader = S.module(args.support / "tests/current_runtime_generator131.py",
                              "complete_original_generator_raw_reader", inputs, S.ORIGINAL_READER)
            with E.qualifier_modules(S, args.stage / "qualifier", inputs) as modules:
                tools = N.checked_tools(group, inputs)
                for row in group["tool_and_probe_processes"]:
                    reader.process_row(row, inputs)
                frames = reader.children(args.records / "entry59/native", group["native_children"],
                    modules["observe"], None, [S.IMAGE, group["actual_current51_reordered_image_sha256"]], inputs)
                S.need(frames == 5, "original complete pure Owner reader covers all five frames")
                full_links(args, group, modules, inputs)
                replay = replay_original(args, group, modules, inputs, out)
        S.need(N.native_inventory(args.records / "entry59", inputs) == report["native_inventory"],
               "every original native evidence file and original mode reread")
        after = N.whole_pair(args, inputs)
        S.need(before == after and
               source_stage.verify_stage(args.stage, args.support, args.capsule, inputs) == source,
               "all full pair, source and capsule inputs unchanged around independent replay")
        S.save(out / "complete-pair.json", after)
        result.update(status="PASS_ALL_ORIGINAL59_ASSERTIONS_AND_OWNER_REPLAY_REORDERED300",
            cases=59, native_report=S.pin(report_raw), tools=tools,
            persistent_frames=frames, complete_Owner_endpoints=10, replay=replay,
            original_complete_owner_reader_source_sha256=S.ORIGINAL_READER,
            full_original131_reader_invoked=False,
            all_complete_native_evidence_files=len(report["native_inventory"]),
            resource_budget_policy=E.POLICY, original_30_second_execution_qualified=False,
            inputs=inputs.finish())
        code = 0
    except BaseException:
        result["error"] = traceback.format_exc()
        result["inputs"] = dict(inputs.rows)
    S.save(out / "report.json", result)
    print(json.dumps({key: result[key] for key in
        ("status", "native_executed", "Torch_executed", "original131_qualified")}, sort_keys=True))
    if result["error"]:
        print(result["error"], file=sys.stderr)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
