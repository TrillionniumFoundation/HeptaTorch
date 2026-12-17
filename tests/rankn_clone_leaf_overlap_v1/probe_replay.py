#!/usr/bin/env python3
"""Replay every original clone predicate on complete recorded wire/Owner bytes."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def lines(path):
    raw = path.read_bytes()
    if raw and not raw.endswith(b"\n"):
        raise ValueError("complete final record newline")
    return [json.loads(line) for line in raw.splitlines()]


def census(root):
    result = {}
    for path in sorted(root.rglob("*")):
        if path.is_dir():
            continue
        if path.is_symlink() or not path.is_file():
            raise ValueError("only complete regular evidence files")
        raw = path.read_bytes()
        result[str(path.relative_to(root))] = dict(bytes=len(raw), sha256=sha(raw))
    return result


class ExactLines:
    def __init__(self, path):
        self.rows = path.read_bytes().splitlines(keepends=True)
        self.at = 0

    def write(self, text):
        if self.at >= len(self.rows) or text.encode() != self.rows[self.at]:
            raise ValueError("every byte of the original complete numerical/Owner state record")
        self.at += 1

    def flush(self):
        pass

    def close(self):
        if self.at != len(self.rows):
            raise ValueError("all original state records consumed exactly once")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("execution", "reference", "binary", "build-report", "parent-source", "parent-build-report",
                 "donor-parent-source", "typed-build-report", "common-build-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--native-report-sha256", required=True)
    args = parser.parse_args()
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    def audit(event, values):
        if event in ("subprocess.Popen", "os.fork", "os.posix_spawn", "os.exec", "os.execve"):
            raise RuntimeError("no native or subprocess execution during full raw replay")
        if event == "import" and str(values[0]).split(".")[0] in ("torch", "numpy"):
            raise RuntimeError("no Torch or NumPy in independent raw replay")
    sys.addaudithook(audit)
    started = time.monotonic()
    gate = load(HERE / "probe_successor.py", "overlap_complete_unchanged_eight_case_native_gate")
    need, base = gate.need, gate.base
    pure_path = ROOT / "tests/rankn_views/controls_replay.py"
    need(sha(pure_path.read_bytes()) == "e2f9001204d992fada37fbb257401c32b0ddeee2fc0b3142d471cf8d7cb033dd",
         "complete original independent raw request/response reader")
    pure = load(pure_path, "overlap_complete_original_independent_wire_reader")
    cas = load(ROOT / "tests/rankn_views/owner_cas.py", "overlap_complete_original_lossless_CAS_reader")
    report = dict(status="FAIL_OVERLAP_EIGHT_RAW_REPLAY_PRESERVED", native_executed=False, Torch_executed=False)
    try:
        raw = (args.execution / "report.json").read_bytes()
        need(sha(raw) == args.native_report_sha256, "explicit entire actual native report identity")
        native = json.loads(raw)
        need(native["status"] == "PASS_NEW_IMAGE_COMPLETE_EIGHT_OVERLAP_CLONE_DIFFERENTIALS"
             and native["cases"] == native["clone_calls"] == 8 and native["backward_calls"] == 32
             and len(native["results"]) == len(native["retained_controls"]) == 8
             and native["sessions"] == 16 and native["retained_overlap_refusals"] == 8,
             "entire completed actual native population")
        inputs_before = census(args.execution)
        reference_before = census(args.reference)
        sources = {str(path.relative_to(ROOT)): gate.identity(path) for path in gate.source_paths()}
        replay_paths = sorted(set(gate.source_paths() + [Path(__file__).resolve(), pure_path,
                                                        ROOT / "tests/rankn_views/owner_cas.py"]))
        replay_sources = {str(path.relative_to(ROOT)): gate.identity(path) for path in replay_paths}
        for path in replay_paths:
            target = output / "producer" / path.relative_to(ROOT)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(path.read_bytes())
        need(sources == native["source_files"], "all captured/current native producer identities")
        for name, pin in sources.items():
            need(gate.identity(args.execution / "producer" / name) == pin
                 and (args.execution / "producer" / name).read_bytes() == (ROOT / name).read_bytes(),
                 "every byte of each actually executed native source")
        bound = gate.binding.bind(args.build_report, args.binary, args.parent_source, args.parent_build_report,
                                  args.donor_parent_source, args.typed_build_report, args.common_build_report)
        need(bound == native["binding"], "entire freshly rechecked new/2699/2678/2671 build admission")
        rows, observed, unused = gate.read_reference(args.reference)

        class Replay:
            def __init__(self, directory, expected):
                self.output, self.expected = directory, expected
                self.requests = pure.frames(directory / "transport/requests.frames.bin", b"HTOWNR01")
                self.responses = pure.frames(directory / "transport/responses.frames.bin", b"HTOWNS01")
                self.frames = lines(directory / "frames.jsonl")
                self.witnesses = lines(directory / "owner-witnesses.jsonl")
                self.states = ExactLines(directory / "states.jsonl")
                self.transport = json.loads((directory / "transport/transport.json").read_bytes())
                self.terminal = json.loads((directory / "termination.json").read_bytes())
                need(set(self.terminal) == {"pid", "frames", "owner_observations", "exit_code", "stdin_EOF",
                     "stdout_EOF", "stderr_EOF", "stderr_bytes", "extra_stdout_bytes",
                     "owner_session_finish_returned", "transport_sha256", "owner_client_sha256"},
                     "complete actual terminal observer record")
                self.pid = self.transport["pid"]
                need(self.pid == self.terminal["pid"] and self.pid > 0
                     and self.transport["exit_code"] == self.terminal["exit_code"] == 0,
                     "actual child PID and complete clean exit")
                need(self.terminal["stdin_EOF"] is self.terminal["stdout_EOF"] is self.terminal["stderr_EOF"] is True
                     and self.terminal["stderr_bytes"] == self.terminal["extra_stdout_bytes"] == 0
                     and self.terminal["owner_session_finish_returned"] is True,
                     "whole original terminal observer returned after both empty EOF streams")
                need(self.terminal["transport_sha256"] == sha((directory / "transport/transport.json").read_bytes())
                     and self.terminal["owner_client_sha256"] == gate.identity(ROOT / "tests/differentiable_view_native_review/owner_client.py")["sha256"]
                     and self.transport["executable_sha256"] == bound["native_sha256"]
                     and self.transport["responses_before_stdin_eof"] is True, "complete actual transport/source/image binding")
                need(len(self.requests) == len(self.responses) == len(self.frames) == self.transport["frames"]
                     == len(self.transport["rows"]) == self.terminal["frames"] == expected["frames"],
                     "all original native frames and complete transport rows retained")
                need(len(self.witnesses) == self.terminal["owner_observations"] == expected["owner_observations"],
                     "all original committed Owner observations retained")
                self.cas = cas.Reader(directory / "owner-cas")
                self.calls = self.owners = self.logical_bytes = 0
                self.call([], "initialize")

            def owner(self, label):
                need(self.owners < len(self.witnesses), "missing complete Owner")
                row = self.witnesses[self.owners]
                self.owners += 1
                need(set(row) == {"label", "frame", "sha256", "length", "pointer", "pid"}
                     and row["label"] == label and row["frame"] == self.calls and row["pid"] == self.pid
                     and row["pointer"] > 0 and 0 < row["length"] <= 64*(1 << 20), "exact whole Owner witness")
                value = self.cas.get(row["sha256"], row["length"])
                self.logical_bytes += len(value)
                return dict(bytes=value, length=len(value), pointer=row["pointer"], live=1)

            def memory(self, label):
                return base.observer.Memory(self.owner(label)["bytes"])

            def call(self, commands, label, status=0):
                before = self.owner(label + ":before") if status else None
                need(self.calls < len(self.frames), "missing complete raw transaction")
                copied = [[pure.Payload(word.data, word.alignment) if isinstance(word, base.s.wire.Payload) else word
                           for word in command] for command in commands]
                request, response, frame = self.requests[self.calls], self.responses[self.calls], self.frames[self.calls]
                need(request == pure.packet(copied), "every request byte independently rebuilt from complete original gate")
                actual, replies = pure.decode(response)
                self.calls += 1
                expected = dict(label=label, frame=self.calls, expected_status=status, actual_status=actual,
                                request_sha256=sha(request), response_sha256=sha(response))
                if status:
                    after = self.owner(label + ":after")
                    need(before == after, "all committed Owner bytes, length and pointer rollback")
                    expected["owner_unchanged"] = True
                need(frame == expected and actual == status, "complete native event and exact status")
                need(self.transport["rows"][self.calls - 1] == dict(frame=self.calls, pid=self.pid,
                     response_bytes=len(response), stdin_open=True), "entire actual transport event")
                if status:
                    need(replies == [], "failed frame publishes no partial results")
                else:
                    need(len(replies) == len(commands) and [row["opcode"] for row in replies]
                         == [command[0] for command in commands], "all ordered complete public replies")
                return replies

            def finish(self):
                self.states.close()
                need(self.calls == len(self.frames) and self.owners == len(self.witnesses), "all frames and Owners consumed once")
                owner_names = {path.stem for path in (self.output / "owner-cas/owners").iterdir()}
                block_names = {path.name[:-3] for path in (self.output / "owner-cas/blocks").iterdir()}
                need(owner_names == self.cas.used_owners and block_names == self.cas.used_blocks, "entire physical CAS census consumed")
                expected = self.expected["owner_cas"]
                need(expected == dict(schema="heptatorch.whole-owner-cas.v1", block_bytes=65536,
                     unique_blocks=len(block_names), unique_owners=len(owner_names), actual_observations=self.owners,
                     cumulative_raw_bytes=self.logical_bytes, full_raw_owner_bytes_retained=True,
                     stored_compressed_block_bytes=sum(path.stat().st_size for path in
                         (self.output / "owner-cas/blocks").iterdir())), "complete original full-Owner CAS aggregate")

        totals = dict(frames=0, owners=0, logical_bytes=0, cases=0, clone_calls=0, backward_calls=0,
                      retained_overlap_refusals=0, sessions=0)
        for index, (row, actual, expected) in enumerate(zip(rows, observed, native["results"])):
            replay = Replay(args.execution / ("session-%02d" % index), expected)
            result = base.execute(replay, row, actual)
            need(all(expected[key] == value for key, value in result.items()), "entire original case result rerun unchanged")
            replay.finish()
            totals["frames"] += replay.calls
            totals["owners"] += replay.owners
            totals["logical_bytes"] += replay.logical_bytes
            totals["cases"] += 1
            totals["clone_calls"] += result["clone_calls"]
            totals["backward_calls"] += result["backward_calls"]
            totals["sessions"] += 1
        for index, (row, actual, expected) in enumerate(zip(rows, observed, native["retained_controls"])):
            replay = Replay(args.execution / ("retained-%02d" % index), expected)
            result = gate.retained_refusal(replay, row, actual)
            need(all(expected[key] == value for key, value in result.items()),
                 "entire retained-overlap refusal and release control rerun unchanged")
            replay.finish()
            totals["frames"] += replay.calls
            totals["owners"] += replay.owners
            totals["logical_bytes"] += replay.logical_bytes
            totals["retained_overlap_refusals"] += 1
            totals["sessions"] += 1
        need(totals["cases"] == totals["clone_calls"] == 8 and totals["backward_calls"] == 32
             and totals["sessions"] == 16 and totals["retained_overlap_refusals"] == 8
             and totals["frames"] == native["frames"] and totals["owners"] == native["owner_observations"],
             "complete original population and frame/Owner aggregate")
        need(inputs_before == census(args.execution) and reference_before == census(args.reference)
             and sources == {str(path.relative_to(ROOT)): gate.identity(path) for path in gate.source_paths()}
             and replay_sources == {str(path.relative_to(ROOT)): gate.identity(path) for path in replay_paths},
             "every original raw/reference/producer byte unchanged across full replay")
        report.update(status="PASS_COMPLETE_EIGHT_OVERLAP_RAW_REPLAY", **totals,
                      native_report_sha256=args.native_report_sha256, native_files=len(inputs_before),
                      reference_files=len(reference_before), native_producers=len(sources),
                      replay_producers=replay_sources,
                      complete_original_execute_and_all_Owner_predicates_reused=True,
                      independent_complete_wire_reader_reused=True, all_CAS_bytes_and_gzip_EOF_checked=True,
                      all_original_native_compatibility_failures_preserved=True)
    except BaseException:
        report["traceback"] = traceback.format_exc()
        raise
    finally:
        report["elapsed_seconds"] = time.monotonic() - started
        (output / "report.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
