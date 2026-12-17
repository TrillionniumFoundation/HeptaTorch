#!/usr/bin/env python3
"""Execute one exact main2817 application case in one fresh production process."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import signal
import stat
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent
_path = HERE / "common.py"
_raw = _path.read_bytes()
if hashlib.sha256(_raw).hexdigest() != "6ee44df1f504c408b2993cf02a5826aacbf8bcc6dff4ed7a0324687ebe5a6e01":
    raise AssertionError("complete main2817 application common source")
_spec = importlib.util.spec_from_file_location("main2817_native_common", _path)
common = importlib.util.module_from_spec(_spec)
exec(compile(_raw, str(_path), "exec", dont_inherit=True, optimize=0), common.__dict__)
need = common.need
s = common
ORIGINAL, WIRE, CAS, SUPERVISOR = common.framework()


class TrackedRunner(ORIGINAL.Runner):
    """The entire original Runner is inherited; each original Owner read adds live."""
    def __init__(self, runtime, output, execution_state):
        self.live_witnesses = (output / "owner-live-witnesses.jsonl").open("x")
        try:
            super().__init__(runtime, output, owner_cas=True)
        except BaseException:
            if hasattr(self, "session") and self.session.frames >= 1:
                execution_state["native_executed"] = True
                execution_state["failed_initialization_execution_evidence"] = dict(
                    complete_transport_responses=self.session.frames,
                    original_initialization_predicates_completed=False)
            try:
                if hasattr(self, "session"):
                    self.session.close_input()
                    try:
                        self.session.finish()
                    except BaseException:
                        if self.session.poll() is None:
                            os.kill(self.session.pid, signal.SIGKILL)
                            os.waitpid(self.session.pid, 0)
            except BaseException:
                execution_state.setdefault("cleanup_failures",[]).append(traceback.format_exc())
            for name in ("frames", "witnesses", "live_witnesses"):
                stream = getattr(self, name, None)
                if stream is not None:
                    try:
                        stream.close()
                    except BaseException:
                        execution_state.setdefault("cleanup_failures",[]).append(traceback.format_exc())
            raise

    def owner(self, label):
        state = super().owner(label)
        row = dict(label=label, frame=self.calls, sha256=common.identity(state["bytes"])["sha256"],
                   length=state["length"], pointer=state["pointer"], pid=self.session.pid,
                   live=state["live"])
        self.live_witnesses.write(json.dumps(row, sort_keys=True) + "\n")
        self.live_witnesses.flush()
        return state


class Native:
    def __init__(self, runtime, output, execution_state):
        self.output = output
        output.mkdir(parents=True, exist_ok=False)
        self.runner = TrackedRunner(runtime, output, execution_state)
        # The entire original initialization exchange and response predicates
        # have completed. Later custody failures never erase that execution.
        execution_state["native_executed"] = True
        self.session = self.runner.session
        self.frames, self.witnesses = self.runner.frames, self.runner.witnesses
        try:
            self.requests = (output / "transport/requests.frames.bin").open("rb")
            self.responses = (output / "transport/responses.frames.bin").open("rb")
            self.wire = WIRE
            self.initialized = False
            need(TrackedRunner.call is ORIGINAL.Runner.call
                 and TrackedRunner.finish is ORIGINAL.Runner.finish,
                 "entire original call, rollback, response and completion methods inherited")
            for name in ("put", "report"):
                need(common.code_value(getattr(type(self.runner.cas), name).__code__)
                     == common.code_value(getattr(CAS.Writer, name).__code__),
                     "complete actual original Owner CAS method CodeType")
        except BaseException:
            try:
                self.abort()
            except BaseException:
                execution_state.setdefault("cleanup_failures",[]).append(traceback.format_exc())
            for stream in (getattr(self,"requests",None),getattr(self,"responses",None),
                           self.runner.live_witnesses,self.frames,self.witnesses):
                if stream is not None:
                    try:
                        stream.close()
                    except BaseException:
                        execution_state.setdefault("cleanup_failures",[]).append(traceback.format_exc())
            raise

    @staticmethod
    def frame(stream, magic):
        head = stream.read(16)
        s.need(len(head) == 16, "complete outer transport header")
        got_magic, length = struct.unpack("<8sQ", head)
        s.need(got_magic == magic and 32 <= length <= 1 << 20,
               "exact outer transport framing")
        body = stream.read(length)
        s.need(len(body) == length, "complete framed transport body")
        return body

    def initialize(self):
        need(not self.initialized and self.runner.calls == 1,
             "one original Runner initialization request")
        request = self.frame(self.requests, b"HTOWNR01")
        response = self.frame(self.responses, b"HTOWNS01")
        status, replies = WIRE.parse(response)
        need(request == WIRE.packet([]) and status == 0 and replies == [],
             "whole original empty initialization frame")
        after = self.runner.owner("initialize:observed-after")
        self.initialized = True
        return dict(request=request, response=response, after=after)

    def call(self, commands, label, expected=0):
        need(self.initialized, "original public initialization precedes every case frame")
        before = self.runner.owner(label + ":observed-before")
        replies = self.runner.call(commands, label, expected)
        after = self.runner.owner(label + ":observed-after")
        request = self.frame(self.requests, b"HTOWNR01")
        response = self.frame(self.responses, b"HTOWNS01")
        need(request == WIRE.packet(commands) and WIRE.parse(response) == (expected, replies),
             "every complete actual native frame agrees with the unchanged original Runner")
        return dict(request=request, response=response, before=before, after=after, replies=replies)

    def finish(self):
        self.runner.finish()
        need(self.requests.read() == self.responses.read() == b"",
             "both full recorded frame streams end exactly at the consumed public frames")
        self.requests.close()
        self.responses.close()
        self.runner.live_witnesses.close()
        return dict(frames=self.runner.calls, owner_observations=self.runner.owners,
            rollback_frames=self.runner.rollbacks, owner_storage=self.runner.cas.report(),
            pid=self.session.pid, native_sha256=self.session.binary_sha256,
            exit_code=self.session.exit_code, stdout_EOF=True, stderr_EOF=True)

    def abort(self):
        self.session.close_input()
        try:
            self.session.finish()
        except BaseException:
            if self.session.poll() is None:
                os.kill(self.session.pid, signal.SIGKILL)
                os.waitpid(self.session.pid, 0)
        self.frames.close()
        self.witnesses.close()


def actual_process(run, binary, label):
    session = run.session
    need(session.poll() is None and session.input is not None, "actual native child alive before stdin EOF")
    executable = Path("/proc") / str(session.pid) / "exe"
    selected = os.readlink(executable)
    need(selected == str(binary), "actual executed child image is the selected complete2817 native file")
    state, count = hashlib.sha256(), 0
    with executable.open("rb") as stream:
        before = os.fstat(stream.fileno())
        need(stat.S_ISREG(before.st_mode), "actual process executable is an ordinary file")
        for block in iter(lambda: stream.read(1 << 20), b""):
            state.update(block)
            count += len(block)
        after = os.fstat(stream.fileno())
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    need(all(getattr(before, key) == getattr(after, key) for key in fields) and count == before.st_size,
         "entire actual process ELF identity stable throughout read")
    actual = dict(bytes=count, sha256=state.hexdigest())
    need(actual == common.identity(common.Inputs().read(binary)) and actual["sha256"] == session.binary_sha256,
         "every byte of the actual mapped executable equals the fully admitted cold image")
    maps = (Path("/proc") / str(session.pid) / "maps").read_bytes()
    limits = (Path("/proc") / str(session.pid) / "limits").read_bytes()
    need(str(binary).encode() in maps, "selected exact native file is mapped in this actual process")
    for name, raw in (("maps", maps), ("limits", limits)):
        (run.output / (label + "." + name)).write_bytes(raw)
    return dict(pid=session.pid, frame=run.calls, stdin_open=True, process_alive=True,
        selected_executable=selected, actual_proc_exe=actual,
        original_transport_executable_sha256=session.binary_sha256,
        actual_proc_file_stat={key:getattr(before,key) for key in fields},
        maps=common.identity(maps), limits=common.identity(limits))




def host_identity():
    executable = Path(sys.executable).resolve(strict=True)
    return dict(pid=os.getpid(), process=SUPERVISOR.process_row(os.getpid()),
        argv=list(sys.argv), cwd=str(Path.cwd().resolve(strict=True)),
        executable_path=str(executable), executable=common.identity(common.Inputs().read(executable)),
        isolated=sys.flags.isolated, no_site=sys.flags.no_site,
        dont_write_bytecode=sys.dont_write_bytecode, version=list(sys.version_info[:3]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("runtime", "preflight", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--case-index", type=int, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and sys.version_info[:2] == (3,12), "whole isolated fixed CPython3.12 host invocation")
    preflight_path = args.preflight.resolve(strict=True)
    preflight = common.preflight(preflight_path)
    runtime = args.runtime.resolve(strict=True)
    need(str(runtime) == preflight["runtime"], "exact selected complete cold-a production image")
    binary_inputs = common.Inputs()
    binary_inputs.read(runtime, preflight["runtime_identity"])
    need(binary_inputs.facts[str(runtime)]["stat"] == preflight["runtime_stat"],
         "complete currently admitted production inode")
    output = args.output.absolute()
    need(output == output.resolve() and not output.exists(), "fresh complete native case output")
    output.mkdir(parents=True, exist_ok=False)
    cases = common.application_module("cases", preflight, "main2817_native_cases")
    models = common.models()
    specifications = cases.population(models)
    need(0 <= args.case_index < len(specifications), "exact finite application case index")
    specification = specifications[args.case_index]
    active_modules = dict(common=common,cases=cases,native=sys.modules[__name__],
        original_runner=ORIGINAL,wire=WIRE,owner_transport=WIRE.transport,
        owner_cas=CAS,supervisor=SUPERVISOR)
    code_before = common.actual_modules(active_modules, preflight)
    source_before = common.source_inventory()
    host = host_identity()
    need(host["cwd"] == str(common.ROOT), "actual isolated case executes in the full source root")
    report = dict(schema="heptatorch.main2817.coexist225.native-case.v1", status="FAIL",
        specification=specification, preflight=common.identity(common.Inputs().read(preflight_path)),
        preflight_path=str(preflight_path), runtime=str(runtime),
        runtime_identity=preflight["runtime_identity"], application_sources=source_before,
        actual_code_before=code_before, host=host, native_executed=False,
        actual_PyTorch_executed=False, complete_3104_qualified=False,
        triangle_and_backward_qualified=False, public_qualification="HOLD")
    active = None
    try:
        active = Native(runtime, output / "observed", report)
        before = actual_process(active.runner, runtime, "before")
        incarnation_before = SUPERVISOR.process_row(active.session.pid)
        need(incarnation_before["ppid"] == os.getpid()
             and incarnation_before["start_ticks"] > 0,
             "observed production process is this exact worker's actual direct child")
        result = cases.execute_case(active, specification, models)
        after = actual_process(active.runner, runtime, "after")
        incarnation_after = SUPERVISOR.process_row(active.session.pid)
        need(all(incarnation_before[key] == incarnation_after[key]
                 for key in ("ppid", "start_ticks", "session", "process_group")),
             "same exact native process incarnation for every application frame")
        execution = active.finish()
        active = None
        need(before["pid"] == after["pid"] == execution["pid"]
             and before["actual_proc_exe"] == after["actual_proc_exe"] == preflight["runtime_identity"]
             and result["frames"] == execution["frames"],
             "all actual application frames belong to the same complete admitted ELF")
        report.update(result=result,execution=execution,
            actual_process_before=before,actual_process_after=after,
            native_incarnation_before=incarnation_before,native_incarnation_after=incarnation_after)
        report["actual_code_after"] = common.actual_modules(active_modules, preflight)
        need(report["actual_code_after"] == code_before
             and common.source_inventory() == source_before
             and common.preflight(preflight_path) == preflight,
             "every complete actual source/code/preflight remains unchanged after application")
        binary_inputs.finish()
        report["observed_inventory"] = common.inventory(output / "observed")
        report["status"] = "PASS_COMPLETE_SELECTED_MAIN2817_NATIVE_APPLICATION_CASE"
    except BaseException:
        report["traceback"] = traceback.format_exc()
        raise
    finally:
        try:
            if active is not None:
                try:
                    active.abort()
                except BaseException:
                    report.setdefault("cleanup_failures",[]).append(traceback.format_exc())
                for stream in (active.requests,active.responses,active.runner.live_witnesses,
                               active.frames,active.witnesses):
                    try:
                        stream.close()
                    except BaseException:
                        report.setdefault("cleanup_failures",[]).append(traceback.format_exc())
        finally:
            common.write_json(output / "report.json", report)
    print(common.canonical(dict(status=report["status"],index=args.case_index,
        kind=specification["kind"],frames=report["execution"]["frames"],
        owner_observations=report["execution"]["owner_observations"],
        rollback_frames=report["execution"]["rollback_frames"],
        native_pid=report["execution"]["pid"],public_qualification="HOLD")))


if __name__ == "__main__":
    main()
