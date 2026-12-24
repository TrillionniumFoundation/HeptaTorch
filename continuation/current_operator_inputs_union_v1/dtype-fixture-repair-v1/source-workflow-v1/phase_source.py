#!/usr/bin/env python3
"""Execute the unchanged SOURCE producer with three separate original600s bounds."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import signal
import sys
import time
import traceback
import types

PREFIX = "continuation/current_operator_inputs_union_v1/dtype-fixture-repair-v1/source-workflow-v1/"
CORE_INPUT = {"path":"continuation/current_operator_inputs_union_v1/dtype-fixture-repair-v1/input.json","blob_sha":"d2925703e37fc230ce068758d0195cc4fd26f6b7","bytes":87868,"sha256":"f32c15c2b6f300ef188741a0e2a8f7c83a94b9c4df1f938fc2e5694902a6d7ad"}
CORE_PROGRAM = {"path":"continuation/current_operator_inputs_union_v1/dtype-fixture-repair-v1/apply_composition.py","blob_sha":"34d241cd6522a40eebeb78a60a0fc2476dd284c4","bytes":48323,"sha256":"2decccf88f0d0c93be7bda9f777cfcca573b277f777914a57a777fd351c8d795"}
STAGES = ("operator-baseline", "inputs-baseline", "final-composition")
STAGE_SECONDS = 600
STAGE_NS = 600_000_000_000

def require(ok, message):
    if not ok:
        raise ValueError(message)

def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def complete(path, pin):
    path = Path(path)
    require(path.is_absolute() and path.resolve(strict=True) == path
            and not any(part.is_symlink() for part in (path, *path.parents)), "canonical complete source")
    raw = path.read_bytes()
    require(identity(raw) == {key: pin[key] for key in ("blob_sha", "bytes", "sha256")},
            "entire fixed source identity")
    return raw

class SourceStageTimeout(TimeoutError):
    pass

class StageClock:
    def __init__(self, now, arm):
        self.now, self.arm = now, arm
        self.rows, self.active, self.started, self.expired = [], None, None, False

    def switch(self, name):
        require(not self.expired, "a stage timeout is permanently fatal")
        require(name in STAGES, "one declared SOURCE stage")
        if self.active == name:
            return
        if self.active is not None:
            self.close("PASS")
        require(len(self.rows) < len(STAGES) and name == STAGES[len(self.rows)],
                "each complete stage starts once in the fixed order")
        self.active, self.started = name, self.now()
        self.arm(STAGE_SECONDS)

    def alarm(self, signum, frame):
        self.expired = True
        raise SourceStageTimeout("complete SOURCE stage exceeded600s: " + str(self.active))

    def close(self, status):
        require(self.active is not None and self.started is not None, "active complete SOURCE stage")
        self.arm(0)
        end = self.now()
        elapsed = end - self.started
        require(type(elapsed) is int and elapsed >= 0, "complete monotonic stage interval")
        row = dict(name=self.active, started_monotonic_ns=self.started, ended_monotonic_ns=end,
                   elapsed_ns=elapsed, deadline_seconds=STAGE_SECONDS,
                   timeout_observed=self.expired or elapsed > STAGE_NS, status=status)
        if row["timeout_observed"]:
            self.expired = True
            row["status"] = "FAIL_TIMEOUT"
        self.rows.append(row)
        self.active, self.started = None, None
        if status == "PASS":
            require(not self.expired, "complete stage remains within its unchanged600s bound")

    def finish(self):
        self.close("PASS")
        require([row["name"] for row in self.rows] == list(STAGES)
                and all(row["status"] == "PASS" and row["elapsed_ns"] <= STAGE_NS for row in self.rows)
                and not self.expired, "all three complete SOURCE stages passed their separate600s bounds")
        return self.rows

def guarded_source(clock, invoke, after_success=None):
    """Keep the original failure and make every observed deadline permanently fatal."""
    outcome = dict(exit_code=1, status="FAIL_COMPLETE_SOURCE_STAGE_PRESERVED")
    try:
        clock.switch(STAGES[0])
        result = invoke()
        require(type(result) is int and result == 0, "original producer returned success")
        clock.finish()
        if after_success is not None:
            after_success()
        outcome.update(exit_code=0, status="PASS_COMPLETE_THREE_SOURCE_STAGES_ONLY")
    except BaseException as error:
        outcome["primary"] = dict(type=type(error).__name__, message=str(error),
                                  traceback=traceback.format_exc())
    finally:
        if clock.active is not None:
            try:
                clock.close("FAIL")
            except BaseException as error:
                outcome["stage_retention_error"] = dict(type=type(error).__name__, message=str(error))
        deadline_failed = clock.expired or any(row["timeout_observed"]
            or row["elapsed_ns"] > STAGE_NS for row in clock.rows)
        all_complete = ([row["name"] for row in clock.rows] == list(STAGES)
                        and all(row["status"] == "PASS" for row in clock.rows))
        if deadline_failed or not all_complete:
            outcome.update(exit_code=1, status="FAIL_COMPLETE_SOURCE_STAGE_PRESERVED")
        outcome["permanent_deadline_failure"] = deadline_failed
        outcome["all_stages_complete"] = all_complete
    return outcome

def run_controls():
    """Small deterministic SOURCE checks of the exact production stage state machine."""
    rows = []
    class Adapter:
        def __init__(self):
            self.value, self.arms = 0, []
        def now(self):
            return self.value
        def arm(self, seconds):
            self.arms.append(seconds)
    def execute(name, action, failure):
        adapter = Adapter()
        clock = StageClock(adapter.now, adapter.arm)
        rejected = False
        detail = None
        try:
            detail = action(clock, adapter)
        except (ValueError, SourceStageTimeout) as error:
            rejected = True
            detail = dict(type=type(error).__name__, message=str(error))
        require(rejected is failure, "stage SOURCE control " + name)
        rows.append(dict(name=name, expected_rejection=failure, rejected=rejected,
                         complete_detail=detail, complete_timer_calls=adapter.arms))
    def normal(clock, adapter):
        for name in STAGES:
            clock.switch(name)
            adapter.value += STAGE_NS
        return clock.finish()
    def duplicate(clock, adapter):
        clock.switch(STAGES[0])
        adapter.value = 321
        clock.switch(STAGES[0])
        require(clock.started == 0 and adapter.arms == [600], "repeat call never renews a stage deadline")
        clock.switch(STAGES[1])
        clock.switch(STAGES[2])
        return clock.finish()
    def too_late(clock, adapter):
        clock.switch(STAGES[0])
        adapter.value = STAGE_NS + 1
        clock.switch(STAGES[1])
    def alarm_fatal(clock, adapter):
        clock.switch(STAGES[0])
        try:
            clock.alarm(signal.SIGALRM, None)
        except SourceStageTimeout:
            pass
        clock.switch(STAGES[1])
    def reverse(clock, adapter):
        clock.switch(STAGES[0])
        clock.switch(STAGES[1])
        clock.switch(STAGES[0])
    def early_finish(clock, adapter):
        clock.switch(STAGES[0])
        return clock.finish()
    execute("three_complete_stages_exact600s_each", normal, False)
    execute("repeated_calculate_keeps_original_start", duplicate, False)
    execute("strict600s_plus_one_ns", too_late, True)
    execute("first_stage_cannot_be_skipped", lambda c,a:c.switch(STAGES[1]), True)
    execute("unknown_stage_rejected", lambda c,a:c.switch("replacement"), True)
    execute("reverse_stage_order_rejected", reverse, True)
    execute("caught_timeout_still_fatal", alarm_fatal, True)
    execute("missing_final_stages_rejected", early_finish, True)
    execute("finish_before_start_rejected", lambda c,a:c.finish(), True)
    def normal_return(clock, adapter):
        def invoke():
            clock.switch(STAGES[1])
            clock.switch(STAGES[2])
            return 0
        observed = guarded_source(clock, invoke)
        require(observed["exit_code"] == 0 and observed["all_stages_complete"] is True
                and observed["permanent_deadline_failure"] is False,
                "same guarded caller accepts a complete normal return")
        return observed
    def caught_deadline(clock, adapter):
        def invoke():
            try:
                clock.alarm(signal.SIGALRM, None)
            except SourceStageTimeout:
                pass
            return 0
        observed = guarded_source(clock, invoke)
        require(observed["exit_code"] == 1 and observed["permanent_deadline_failure"] is True
                and observed["status"] == "FAIL_COMPLETE_SOURCE_STAGE_PRESERVED",
                "a callee catches timeout and returns zero; final admission still fails")
        return observed
    def original_failure(clock, adapter):
        def invoke():
            adapter.value = STAGE_NS + 1
            raise RuntimeError("original-callee-sentinel")
        observed = guarded_source(clock, invoke)
        require(observed["exit_code"] == 1 and observed["permanent_deadline_failure"] is True
                and observed["primary"]["type"] == "RuntimeError"
                and observed["primary"]["message"] == "original-callee-sentinel"
                and "original-callee-sentinel" in observed["primary"]["traceback"],
                "original exception survives the final elapsed deadline rejection")
        return observed
    execute("guarded_normal_return", normal_return, False)
    execute("guarded_callee_catches_deadline_then_returns_zero", caught_deadline, False)
    execute("guarded_original_exception_preserved_past_deadline", original_failure, False)
    require(len(rows) == 12 and sum(row["rejected"] for row in rows) == 7,
            "all12 finite SOURCE state and real-caller error-path controls")
    return dict(schema="heptatorch.operator-inputs-union.stage-clock-source.v1",
                status="PASS_STAGE_CLOCK_SOURCE_ONLY", total=12, positive=5, negative=7,
                controls=rows, actual_wall_clock_deadline_test=False,
                actual_HIA=False, actual_Torch=False, numeric_qualification=False)

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("mode", choices=("run", "read"))
    for name in ("repository", "input", "input-sha256", "source", "client", "output"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    require(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
            and __debug__ and sys.flags.isolated == sys.flags.no_site == sys.flags.dont_write_bytecode == 1
            and sys.flags.optimize == 0, "unchanged isolated actual CPython3.12")
    root = Path(args.repository).absolute()
    require(root.resolve(strict=True) == root and Path.cwd() == root
            and Path(__file__).absolute() == root / PREFIX / "phase_source.py",
            "fixed canonical staged SOURCE driver")
    require(Path(args.input) == root / CORE_INPUT["path"] and args.input_sha256 == CORE_INPUT["sha256"],
            "entire exact current composition contract")
    input_raw = complete(Path(args.input), CORE_INPUT)
    I = json.loads(input_raw)
    require(I["programs"]["apply"] == CORE_PROGRAM, "fixed unmodified complete producer")
    program_raw = complete(root / CORE_PROGRAM["path"], CORE_PROGRAM)
    A = types.ModuleType("complete_original_operator_inputs_composition")
    A.__file__ = str(root / CORE_PROGRAM["path"])
    exec(compile(program_raw, A.__file__, "exec", dont_inherit=True, optimize=0), A.__dict__)
    output = Path(args.output).absolute()
    stage_path = output.parent / ("source-phase-" + args.mode + ".json")
    require(output.parent.resolve(strict=True) == output.parent and not stage_path.exists()
            and not stage_path.is_symlink(), "fresh separate stopped stage evidence")
    previous_timer = signal.getitimer(signal.ITIMER_REAL)
    require(previous_timer == (0.0, 0.0)
            and signal.getsignal(signal.SIGALRM) is signal.SIG_DFL,
            "no preexisting stage timer or handler")
    controls = run_controls()
    clock = StageClock(time.monotonic_ns,
                       lambda seconds: signal.setitimer(signal.ITIMER_REAL, seconds))
    previous_handler = signal.getsignal(signal.SIGALRM)
    original_module, original_compose = A.module, A.compose
    counters = dict(inputs_module_instances=0, inputs_calculate_calls=0, final_compose_calls=0)
    report = dict(schema="heptatorch.operator-inputs-union.supervised-source-stages.v1",
        status="RUNNING", mode=args.mode, argv=list(sys.argv), pid=os.getpid(), ppid=os.getppid(),
        source=str(Path(args.source).absolute()), client=str(Path(args.client).absolute()),
        output=str(output), core_input=CORE_INPUT, core_program=CORE_PROGRAM,
        parent_envelope_seconds=2040, each_stage_seconds=600, declared_stage_sum_seconds=1800,
        complete_stage_clock_SOURCE=controls, original_function_bodies_changed=False,
        subprocesses_created_by_driver=0, actual_CPython_SOURCE=True,
        actual_HIA=False, actual_Torch=False, numeric_qualification=False)
    def timed_module(custody, repository, pin, name):
        value = original_module(custody, repository, pin, name)
        if pin == I["parents"]["inputs"]["program"]:
            counters["inputs_module_instances"] += 1
            require(counters["inputs_module_instances"] == 1, "one fixed original inputs producer instance")
            original_calculate = value.calculate
            def calculate(*args, **kwargs):
                clock.switch("inputs-baseline")
                counters["inputs_calculate_calls"] += 1
                return original_calculate(*args, **kwargs)
            value.calculate = calculate
        return value
    def timed_compose(*args, **kwargs):
        clock.switch("final-composition")
        counters["final_compose_calls"] += 1
        require(counters["final_compose_calls"] == 1, "one whole final composition")
        return original_compose(*args, **kwargs)
    A.module, A.compose = timed_module, timed_compose
    def final_counter_check():
        require(counters == dict(inputs_module_instances=1, inputs_calculate_calls=2, final_compose_calls=1),
                "original direct and verify inputs calculations plus one final composition")
    signal.signal(signal.SIGALRM, clock.alarm)
    try:
        outcome = guarded_source(clock, A.main, final_counter_check)
        report.update(outcome)
    finally:
        try:
            signal.setitimer(signal.ITIMER_REAL, 0)
            signal.signal(signal.SIGALRM, previous_handler)
            signal.setitimer(signal.ITIMER_REAL, *previous_timer)
        except BaseException as error:
            report["signal_restoration_error"] = dict(type=type(error).__name__, message=str(error),
                                                       traceback=traceback.format_exc())
            report.update(exit_code=1, status="FAIL_COMPLETE_SOURCE_STAGE_PRESERVED")
        A.module, A.compose = original_module, original_compose
    report["complete_original_timer_and_handler_restored"] = (
        signal.getsignal(signal.SIGALRM) is previous_handler
        and signal.getitimer(signal.ITIMER_REAL) == previous_timer)
    if not report["complete_original_timer_and_handler_restored"]:
        report.update(exit_code=1, status="FAIL_COMPLETE_SOURCE_STAGE_PRESERVED")
    report["complete_stage_intervals"] = clock.rows
    report["complete_call_counters"] = counters
    report["timeout_observed"] = clock.expired
    # This independent final check cannot turn an original failure into success.
    if clock.expired or any(row["timeout_observed"] or row["elapsed_ns"] > STAGE_NS for row in clock.rows):
        report.update(exit_code=1, status="FAIL_COMPLETE_SOURCE_STAGE_PRESERVED",
                      permanent_deadline_failure=True)
    A.put_complete_report(stage_path, A.encode(report))
    return report["exit_code"]

if __name__ == "__main__":
    raise SystemExit(main())
