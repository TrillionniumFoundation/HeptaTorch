#!/usr/bin/env python3
"""All declared22 finite matmul cases on both exact3424 cold images, with whole Owner custody."""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
COMMON_SHA = "48134495f79d2e4c40b616616de06949de91334aee4179423fdd6ffddf1ab89d"
_common_path = HERE / "common.py"
assert hashlib.sha256(_common_path.read_bytes()).hexdigest() == COMMON_SHA
_spec = importlib.util.spec_from_file_location("smallreduce_application_common", _common_path)
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)

import argparse
import json
import os
import sys
import traceback

_prefix_path = Path(__file__).resolve().with_name("prefix-policy.py")
_prefix_raw = _prefix_path.read_bytes()
assert hashlib.sha256(_prefix_raw).hexdigest() == "15edf918a2b1c462303c647d397b8989ca7f4b52c6ab877b6de539643949154f"
_prefix_spec = importlib.util.spec_from_file_location("saved6_fixed_prefix_policy", _prefix_path)
P = importlib.util.module_from_spec(_prefix_spec)
_prefix_spec.loader.exec_module(P)
assert _prefix_path.read_bytes() == _prefix_raw


def tracked_runner_type(original):
    class TrackedRunner(original.Runner):
        def owner(self, label):
            state = original.Runner.owner(self, label)
            self.live_witnesses.write(json.dumps(dict(label=label, frame=self.calls, live=state["live"],
                pointer=state["pointer"], length=state["length"], sha256=G.identity(state["bytes"])["sha256"],
                pid=self.session.pid), sort_keys=True) + "\n")
            self.live_witnesses.flush()
            return state
    return TrackedRunner


def process_snapshot(session, runtime, output, label, expected):
    prefix = Path("/proc") / str(session.pid)
    name = os.readlink(prefix / "exe")
    G.need(name == str(runtime) and session.poll() is None, "actual original child executes the selected complete ELF")
    raw = (prefix / "exe").read_bytes()
    G.need(G.identity(raw) == expected and os.readlink(prefix / "exe") == name
           and G.identity(G.C.read(runtime)[0]) == expected, "whole mapped executable agrees with complete selected input")
    records = {}
    for field in ("stat", "maps", "cmdline", "environ", "limits", "status"):
        value = (prefix / field).read_bytes()
        path = output / (label + "." + field + ".bin")
        with path.open("xb") as stream:
            stream.write(value)
        G.need(G.C.read(path)[0] == value, "complete actual process record")
        records[field] = dict(path=path.name, **G.identity(value))
    fields = (output / (label + ".stat.bin")).read_text().rsplit(")", 1)[1].split()
    G.need(int(fields[1]) == os.getpid()
           and (output / (label + ".cmdline.bin")).read_bytes() == os.fsencode(runtime) + b"\0"
           and (output / (label + ".environ.bin")).read_bytes() == b"PATH=\0",
           "exact freshly forked direct child argv and original execve environment")
    return dict(pid=session.pid, ppid=os.getpid(), start_ticks=int(fields[19]),
                executable=str(runtime), executable_identity=expected, records=records)


class Native:
    def __init__(self, runtime, output, original, wire, cas, memory, failure, record):
        self.output, self.wire, self.memory = output, wire, memory
        self.original, self.failure, self.record = original, failure, record
        self.saved6_commits = 0
        tracked = tracked_runner_type(original)
        self.run = tracked.__new__(tracked)
        self.run.live_witnesses = (output / "owner-live.jsonl").open("x")
        record["launch_attempted"] = True
        try:
            original.Runner.__init__(self.run, runtime, output, owner_cas=True)
            record["native_executed"] = True
            record["complete_response_observed"] = True
            G.verify_writer(self.run.cas, cas)
            record["initial_process"] = process_snapshot(self.run.session, runtime, output, "initial-process",
                                                        record["runtime_identity"])
        except BaseException as error:
            session = failure.locate_session(self.run, error, wire.Session)
            if session is not None:
                self.run.session = session
            record.update(failure.launch_facts(session))
            raise

    def call(self, commands, label, status=0):
        return self.original.Runner.call(self.run, commands, label, status)


    def call_saved6(self, commands, label, policy):
        """One explicitly declared status6 commit; original call remains unchanged."""
        P.request(commands, label, policy)
        G.need(getattr(self, "case_policy", None) == policy, "exact current fixed case and Saved6 policy")
        before = self.run.owner(label + ":before")
        request = self.wire.packet(commands)
        response = self.run.session.exchange(request)
        actual, replies = self.wire.parse(response)
        self.run.calls += 1
        after = self.run.owner(label + ":after")
        record = dict(label=label, frame=self.run.calls, expected_status=6, actual_status=actual,
                      request_sha256=G.identity(request)["sha256"], response_sha256=G.identity(response)["sha256"],
                      owner_unchanged=before == after, error_prefix_policy=policy["policy"],
                      case_index=policy["case_index"])
        self.run.frames.write(json.dumps(record, sort_keys=True) + "\n")
        self.run.frames.flush()
        G.need(actual == 6 and replies == [] and before["bytes"] != after["bytes"]
               and before["live"] == after["live"] == 1, "real error6, empty response and changed live Owner")
        self.saved6_commits += 1
        return replies

    def owner(self, label):
        return self.run.owner(label)

    def observe(self, label, handles):
        owner = self.run.owner(label + ":committed")
        return G.observe(owner, self.run.calls, label, handles, self.memory.Memory)

    def finish(self, runtime):
        self.record["final_process"] = process_snapshot(self.run.session, runtime, self.output, "final-process",
                                                       self.record["runtime_identity"])
        G.need(self.record["initial_process"]["start_ticks"] == self.record["final_process"]["start_ticks"],
               "same exact child incarnation throughout all public frames")
        self.original.Runner.finish(self.run)
        self.run.live_witnesses.close()
        G.need(self.run.session.exit_code == 0 and self.run.session.input is None
               and self.run.session.output is None and self.run.session.stderr is None,
               "unchanged original finish completed with both EOF and normal exit")
        self.record.update(original_finish_returned=True, exit_code=0, stdout_EOF=True, stderr_EOF=True,
                           stdout_after_final_complete_response_bytes=0, stderr_bytes=0,
                           cleanup_changed_success=False, frames=self.run.calls, owner_observations=self.run.owners,
                           rollback_frames=self.run.rollbacks, saved6_prefix_commits=self.saved6_commits,
                           status_error_frames=self.run.rollbacks + self.saved6_commits,
                           complete_owner_storage=self.run.cas.report())


def failure_capture(run, failure, wire, error, directory, record):
    try:
        if run is not None:
            session = failure.locate_session(run, error, wire.Session)
            if session is not None:
                run.session = session
                record.update(failure.launch_facts(session))
                record["failure_only_pipe_custody"] = failure.capture(run, error, directory)
    except BaseException as capture_error:
        record.setdefault("cleanup_errors", []).append(dict(type=type(capture_error).__name__, message=str(capture_error)))
    finally:
        if run is not None:
            for field in ("frames", "witnesses", "live_witnesses"):
                stream = getattr(run, field, None)
                if stream is not None:
                    try:
                        stream.flush()
                        stream.close()
                    except BaseException as close_error:
                        record.setdefault("cleanup_errors", []).append(dict(field=field, error=repr(close_error)))


def main():
    G.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "unchanged isolated native observer flags")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--binding", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    reads = G.Reads()
    G.source_inventory(reads)
    binding = G.parse(reads.bind(args.binding.resolve(strict=True)))
    G.need(binding["status"] == "PASS_COMPLETE_ACTUAL_SOURCE_AND_COLD_BINDING"
           and binding["native_application_qualified"] is False
           and binding["Owner_source"] == G.contract()["required_Owner"]
           and len(binding["complete_actual_Owner_files"]) == 5, "complete separate cold source/image admission")
    cases, cases_code = G.local("cases.py")
    memory, memory_code = G.local("observer.py")
    source_binding, source_binding_code = G.local("source_binding.py")
    source_binding_raw = reads.bind(HERE / "source-binding.json", G.contract()["local_inputs"]["source-binding.json"])
    failure, failure_code = G.local("failure.py")
    original, wire, cas, original_code = G.runner_modules()
    fixture = cases.load()
    prefix_code = G.verify_actual(P, HERE / "prefix-policy.py", G.contract()["local_inputs"]["prefix-policy.py"])
    result = dict(schema="heptatorch.main3777.saved6-22.native.v1", status="FAIL_NATIVE_TRAJECTORIES",
                  binding_identity=G.identity(reads.bind(args.binding.resolve())),
                  native_executed=None, Torch_executed=False, numerical_qualified=False,
                  runtime_qualified=False, qualification="HOLD", cases=[],
                  complete_actual_code=dict(cases=cases_code, source_binding=source_binding_code, observer=memory_code, failure=failure_code,
                                            prefix_policy=prefix_code, **original_code))
    try:
        for variant in ("a", "b"):
            source = reads.bind(Path(binding["images"][variant]["source_path"]), binding["images"][variant]["source"])
            source_decoder = G.original_observer_source(source)
            G.need(source_decoder == binding["complete_original_decoder_bodies"], "same full HIA address functions")
            source_abi = memory.validate_source(source)
            historical_parent, current_source_binding = source_binding.bind_received(source, source_binding_raw, binding["complete_donor_source_files"], reads.bind)
            G.need(current_source_binding == binding["complete_current_source_binding"]
                   and source_binding_code == binding["complete_current_source_binding_code"],
                   "same whole Bool+ordinary57 ancestry and all original/new contract bodies on each actual native image")
            result.setdefault("complete_current_source_binding", {})[variant] = current_source_binding
            legacy_evidence = G.parse(reads.bind(HERE / "legacy-protocol-evidence.json",
                                                G.contract()["local_inputs"]["legacy-protocol-evidence.json"]))
            legacy_source = cases.validate_legacy_protocol_source(historical_parent, legacy_evidence)
            G.need(legacy_source == binding["complete_legacy_inline_contract_source"],
                   "same whole35 original protocol contract bodies for each actual native image")
            result.setdefault("complete_legacy_inline_contract_source", {})[variant] = legacy_source
            created_evidence = G.parse(reads.bind(HERE / "created-leaf-protocol-evidence.json",
                                                 G.contract()["local_inputs"]["created-leaf-protocol-evidence.json"]))
            created_source = cases.validate_created_leaf_protocol_source(historical_parent, created_evidence)
            G.need(created_source == binding["complete_original147_created_leaf_contract_source"],
                   "same complete original127 source bodies for this actual native cold image")
            result.setdefault("complete_original147_created_leaf_contract_source", {})[variant] = created_source
            result.setdefault("complete_owner_source_abi", {})[variant] = source_abi
            runtime = Path(binding["images"][variant]["runtime_path"])
            reads.bind(runtime, binding["images"][variant]["native"])
            for index, item in enumerate(fixture["cases"]):
                directory = output / variant / ("%02d" % index)
                directory.mkdir(parents=True, exist_ok=False)
                record = dict(index=index, variant=variant, name=item["recipe"]["name"],
                              status="FAIL_NATIVE_TRAJECTORY", launch_attempted=False,
                              native_executed=None, complete_response_observed=None,
                              runtime=str(runtime), runtime_identity=binding["images"][variant]["native"])
                adapter = None
                result["cases"].append(record)
                try:
                    adapter = Native.__new__(Native)
                    Native.__init__(adapter, runtime, directory, original, wire, cas, memory, failure, record)
                    adapter.case_policy = P.selected(item)
                    trajectory = cases.execute(adapter, item)
                    G.dump(directory / "trajectory.json", trajectory)
                    adapter.finish(runtime)
                    G.need(record["frames"] == trajectory["public_frames"]
                           and record["rollback_frames"] == trajectory["rollback_frames"]
                           and record["saved6_prefix_commits"] == trajectory["saved6_prefix_commits"]
                           and record["status_error_frames"] == trajectory["status_error_frames"]
                           and record["owner_observations"] == trajectory["public_frames"] + 2 * trajectory["status_error_frames"],
                           "all actual original requests and complete Owner observations")
                    record.update(status="PASS_NATIVE_TRAJECTORY", trajectory_identity=G.identity(G.C.read(directory / "trajectory.json")[0]))
                except BaseException as error:
                    record["failure"] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
                    failure_capture(getattr(adapter, "run", None), failure, wire, error, directory / "failure-custody", record)
                    raise
                finally:
                    G.dump(directory / "report.json", record)
        G.need(len(result["cases"]) == 44 and sum(row["frames"] for row in result["cases"]) == 4270
               and sum(row["owner_observations"] for row in result["cases"]) == 5418
               and sum(row["rollback_frames"] for row in result["cases"]) == 570
               and sum(row["saved6_prefix_commits"] for row in result["cases"]) == 4
               and sum(row["status_error_frames"] for row in result["cases"]) == 574,
               "all declared22 trajectories on both current3424 cold images; every initializer and rollback read")
        result.update(status="PASS_ALL_TWENTYTWO_SAVED6_3777_DOUBLE_COLD_NATIVE_TRAJECTORIES", native_executed=True,
                      public_frames=4270, complete_owner_observations=5418, original_protocol_refusals=574,
                      complete_atomic_refusals=570, saved6_prefix_commits=4,
                      original_finish_EOF_for_all_44=True, source_and_image_custody=reads.unchanged())
    except BaseException as error:
        result["failure"] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
        if any(row["native_executed"] is True for row in result["cases"]):
            result["native_executed"] = True
        raise
    finally:
        attempted = {(row["variant"], row["index"]): row for row in result["cases"]}
        result["complete_original_execution_population"] = [
            dict(variant=side, index=index, name=item["recipe"]["name"],
                 status=attempted[(side, index)]["status"] if (side, index) in attempted else "NOT_EXECUTED_AFTER_EARLIER_FAILURE",
                 launch_attempted=attempted[(side, index)]["launch_attempted"] if (side, index) in attempted else False)
            for side in ("a", "b") for index, item in enumerate(fixture["cases"])]
        result["completed_successful_processes"] = sum(row["status"] == "PASS_NATIVE_TRAJECTORY" for row in result["cases"])
        result["unattempted_original_cases"] = [row for row in result["complete_original_execution_population"]
                                               if row["status"] == "NOT_EXECUTED_AFTER_EARLIER_FAILURE"]
        result["captured_input_reads"] = dict(sorted(reads.rows.items()))
        G.dump(output / "report.json", result)
        print(json.dumps({key: result[key] for key in ("schema", "status", "native_executed", "Torch_executed", "qualification")}), flush=True)


if __name__ == "__main__":
    main()
