#!/usr/bin/env python3
"""Compile fixed sources and run finite measurement-protocol controls; never run a native pipeline."""
import argparse
import ast
import copy
import hashlib
from pathlib import Path
import sys
import tempfile
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
COMMON = ROOT / "tools/current_runtime/main3884_call_forwarders_native_v1/common.py"
raw = COMMON.read_bytes()
if len(raw) != 6306 or hashlib.sha256(raw).hexdigest() != "39ade6bcba4686e86e77b5c7f32d1608e564208114a3edde09b25e602da435a8":
    raise ValueError("complete unchanged original common")
C = types.ModuleType("main3908_performance_source_common")
C.__file__ = str(COMMON)
exec(compile(raw, C.__file__, "exec", dont_inherit=True, optimize=0), C.__dict__)
C.need(COMMON.read_bytes() == raw, "unchanged imported common bytes")


def controls(M, R, contract):
    passed = []
    def check(value, name):
        C.need(value, "measurement protocol control: " + name)
        passed.append(name)
    def refuse(action, name):
        try:
            action()
        except ValueError:
            passed.append(name)
        else:
            raise ValueError("required measurement refusal did not occur: " + name)
    def endpoint(clock, user, system, child_user, child_system):
        own = {key: 0 for key in M.RAW_FIELDS}
        children = dict(own)
        own.update(ru_utime=user, ru_stime=system, ru_maxrss=100)
        children.update(ru_utime=child_user, ru_stime=child_system, ru_maxrss=200)
        return dict(monotonic_ns=clock, self=own, waited_children=children, pid=17, thread_count=1)
    before = endpoint("9007199254740993000", 1.0, 2.0, 2.0, 3.0)
    after = endpoint("9007199254865993000", 1.25, 2.125, 2.5, 3.25)
    after["self"]["ru_maxrss"] = 110
    after["waited_children"]["ru_maxrss"] = 250
    d = M.delta(before, after)
    check(d["wall_nanoseconds"] == "125000000" and d["wall_seconds"] == 0.125,
          "lossless nanosecond endpoints beyond binary64 integer precision")
    check(d["self"]["cpu_seconds"] == 0.375 and d["waited_children"]["cpu_seconds"] == 0.75
          and d["observer_plus_waited_children_cpu_seconds"] == 1.125,
          "separate actual counter roles and explicit additive total")
    check(d["self"]["maxrss_before"] == 100 and d["self"]["maxrss_after"] == 110
          and "delta" not in d["self"]["maxrss_interpretation"].split(";")[0],
          "raw cumulative maxrss endpoints do not become a sample peak")
    cases = []
    x = copy.deepcopy(after); x["monotonic_ns"] = "9007199254740992999"
    cases.append((x, "negative wall duration"))
    x = copy.deepcopy(after); x["monotonic_ns"] = 9007199254865993000
    cases.append((x, "numeric clock instead of exact decimal string"))
    x = copy.deepcopy(after); x["monotonic_ns"] = "09007199254865993000"
    cases.append((x, "noncanonical decimal clock"))
    x = copy.deepcopy(after); x["self"]["ru_utime"] = float("nan")
    cases.append((x, "nonfinite CPU counter"))
    x = copy.deepcopy(after); x["self"]["ru_utime"] = 0.5
    cases.append((x, "decreasing own CPU counter"))
    x = copy.deepcopy(after); x["waited_children"]["ru_stime"] = 2.0
    cases.append((x, "decreasing waited-child CPU counter"))
    x = copy.deepcopy(after); x["self"]["ru_minflt"] = -1
    cases.append((x, "negative resource count"))
    x = copy.deepcopy(after); x["pid"] = 18
    cases.append((x, "different observer process"))
    x = copy.deepcopy(after); x["thread_count"] = 2
    cases.append((x, "concurrent measurement thread"))
    x = copy.deepcopy(after); del x["self"]["ru_nivcsw"]
    cases.append((x, "missing raw resource field"))
    for point, name in cases:
        refuse(lambda point=point: M.delta(before, point), name)
    host = dict(system={"system": "CONTROL_NOT_AN_ACTUAL_HOST"}, python="3.12",
                python_implementation="CPython", boot_id="CONTROL", cpu_affinity=[0],
                cpu_count=1, monotonic_clock={"monotonic": True}, load_average=[0, 0, 0])
    def sample(name, value):
        return dict(accepted=True, phase="CONTROL_ONLY", variant=name,
                    host_before=host, host_after=host, delta=value)
    dd = copy.deepcopy(d)
    dd["wall_seconds"] *= 2
    for who in ("self", "waited_children"):
        dd[who]["cpu_seconds"] *= 2
    dd["observer_plus_waited_children_cpu_seconds"] *= 2
    pair = M.describe_pair(sample("main3884", d), sample("main3908", dd))
    check(pair["comparisons"]["wall_seconds"]["candidate_over_baseline"] == 2
          and pair["faster_conclusion"] is False
          and pair["statistical_significance_assessed"] is False,
          "one observed ratio never declares statistical significance or faster qualification")
    zero = copy.deepcopy(d); zero["wall_seconds"] = 0.0
    check(M.describe_pair(sample("main3884", zero), sample("main3908", d))["comparisons"]
          ["wall_seconds"]["candidate_over_baseline"] is None,
          "undefined ratio has no invented finite value")
    other = sample("main3908", d); other["accepted"] = False
    refuse(lambda: M.describe_pair(sample("main3884", d), other), "failed original process has no comparison ratio")
    other = sample("main3908", d); other["host_after"] = dict(host, cpu_affinity=[1])
    refuse(lambda: M.describe_pair(sample("main3884", d), other), "changed CPU affinity")
    class NoRead:
        def read(self, *args):
            raise AssertionError("disabled prerequisite must not read a fabricated actual receipt")
    disabled = dict(contract, execution_enabled=False)
    refuse(lambda: R.activation(NoRead(), disabled), "disabled profile refuses before receipt access")
    missing = dict(contract, execution_enabled=True, required_current_behavior_qualification=None)
    refuse(lambda: R.activation(NoRead(), missing), "missing actual original48 qualification refuses before native")
    with tempfile.TemporaryDirectory(prefix="main3908-performance-source-controls-") as temp:
        root = Path(temp); (root / "observations").mkdir()
        class FakeMetrics:
            def __init__(self, fail_after=False):
                self.events=[]; self.calls=0; self.fail_after=fail_after
            def host(self):
                self.events.append("host"); return host
            def snapshot(self):
                self.calls += 1; self.events.append("counter")
                if self.calls == 2 and self.fail_after:
                    raise ValueError("CONTROL_AFTER_COUNTER_FAILURE")
                return before if self.calls == 1 else after
            def same_machine(self, left, right):
                return M.same_machine(left, right)
            def delta(self, left, right):
                return M.delta(left, right)
        fake = FakeMetrics()
        def action():
            fake.events.append("action"); return 7
        def verify(value):
            fake.events.append("verify"); C.need(value == 7, "control returned value"); return {"control": True}
        row = R.observe(fake, "main3884", "control-success", root, action, verify)
        check(row["accepted"] is True and fake.events ==
              ["host", "counter", "action", "counter", "host", "verify"],
              "both real boundary callbacks surround the unchanged action exactly once")
        fake = FakeMetrics(fail_after=True)
        def fail_action():
            raise ValueError("CONTROL_PRIMARY_ACTION_FAILURE")
        row = R.observe(fake, "main3908", "control-double-failure", root, fail_action, verify)
        check(row["accepted"] is False and "CONTROL_PRIMARY_ACTION_FAILURE" in row["complete_failure"]
              and "CONTROL_AFTER_COUNTER_FAILURE" in row["measurement_failure"],
              "primary process failure survives a separate after-counter failure")
        fake = FakeMetrics()
        def fail_verify(value):
            raise ValueError("CONTROL_FULL_ORIGINAL_PREDICATE_FAILURE")
        row = R.observe(fake, "main3884", "control-verify-failure", root, lambda: 7, fail_verify)
        check(row["accepted"] is False and row["action_returned"] is True
              and "CONTROL_FULL_ORIGINAL_PREDICATE_FAILURE" in row["verification_failure"],
              "a returned process is not accepted before full functional verification")
    # These are actual OS-counter interface checks only, not native/application timing samples.
    first, second = M.snapshot(), M.snapshot()
    observed = M.delta(first, second)
    check(first["pid"] == second["pid"] and int(observed["wall_nanoseconds"]) >= 0,
          "CPython on the actual runner supplies the complete OS-counter API")
    return dict(control_count=len(passed), complete_controls=passed,
                controls_are_native_or_application_samples=False,
                synthetic_control_host_is_actual_evidence=False,
                actual_counter_interface_endpoints={"before":first, "after":second},
                original_native_executed=False, original_application_executed=False,
                Torch_executed=False, performance_measured=False)


def main():
    C.environment()
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--contract-sha256", required=True)
    args = parser.parse_args()
    output = args.output.absolute()
    C.need(not output.exists() and output.parent.resolve(strict=True) == output.parent,
           "fresh canonical finite-source-control report")
    output.mkdir()
    inputs = C.Inputs()
    report = dict(schema="heptatorch.main3908.performance-source-check.v1",
                  status="FAIL_OR_INCOMPLETE", performance_measured=False,
                  native_executed=False, application_executed=False, Torch_executed=False)
    try:
        raw = inputs.read(HERE / "contract.json")
        C.need(C.identity(raw)["sha256"] == args.contract_sha256,
               "complete source-control contract pin")
        contract = C.decode(raw)
        C.need(contract["schema"] == "heptatorch.main3908.same-host-performance-contract.v1"
               and contract["original_components_modified"] is False
               and contract["sampling"]["samples_per_variant"] == 1
               and contract["sampling"]["warmup_runs"] == 0,
               "explicit bounded source-only performance preparation")
        trees = {}
        for name, pin in contract["local_inputs"].items():
            path = C.relative(HERE, name); body = inputs.read(path, pin)
            if path.suffix == ".py":
                compile(body, str(path), "exec", dont_inherit=True, optimize=0)
                trees[str(path)] = ast.parse(body, filename=str(path))
        for name, pin in contract["repository_inputs"].items():
            path = C.relative(ROOT, name); body = inputs.read(path, pin)
            if path.suffix == ".py":
                compile(body, str(path), "exec", dont_inherit=True, optimize=0)
                trees[str(path)] = ast.parse(body, filename=str(path))
        for name, item in contract["variants"].items():
            native_path = C.relative(ROOT, item["native_namespace"])
            app_path = C.relative(ROOT, item["application_namespace"])
            native = C.decode(inputs.read(native_path / "contract.json", item["native_contract"]))
            app = C.decode(inputs.read(app_path / "contract.json", item["application_contract"]))
            C.need(native["candidate"] == app["source"] == item["source"]
                   and native["compiler"] == contract["compiler"]
                   and native["linker"] == contract["linker"]
                   and native["Owner_source"] == app["Owner_source"] == contract["Owner_source"]
                   and native["limits"] == contract["native_limits"]
                   and native["source_partition_limits"] == contract["source_partition_limits"]
                   and app["original_resource_limits"] == contract["application_resource_limits"]
                   and app["combined_expected_populations"]["both_images"] == contract["expected_populations"],
                   "complete whole original component contracts and unchanged budgets")
            functions = {node.name:node for node in trees[str(native_path/"run.py")].body
                         if isinstance(node, ast.FunctionDef)}
            C.need([a.arg for a in functions["execute"].args.args] ==
                   ["phase", "root", "base", "upstream", "contract"],
                   "actual complete original native execute API")
            original = {node.name:node for node in trees[str(app_path/"controller.py")].body
                        if isinstance(node, ast.FunctionDef)}
            C.need(original["main"].args.args == [], "actual original application main API")
        left = C.relative(ROOT, contract["variants"]["main3884"]["application_namespace"])
        right = C.relative(ROOT, contract["variants"]["main3908"]["application_namespace"])
        for name in contract["shared_fixture_paths"]:
            C.need(inputs.read(left / name) == inputs.read(right / name),
                   "complete byte-identical original fixture: " + name)
        M = inputs.module(HERE / "metrics.py", "main3908_performance_source_metrics",
                          contract["local_inputs"]["metrics.py"])
        R = inputs.module(HERE / "run.py", "main3908_performance_source_driver",
                          contract["local_inputs"]["run.py"])
        report["finite_controls"] = controls(M, R, contract)
        report["complete_bound_inputs"] = inputs.finish()
        report["compiled_complete_python_sources"] = sorted(trees)
        report["contract"] = C.identity(raw)
        report["execution_enabled"] = contract["execution_enabled"]
        report.update(status="PASS_COMPLETE_PERFORMANCE_SOURCE_AND_FINITE_PROTOCOL_CONTROLS_ONLY",
                      qualification="SOURCE_ONLY_NOT_NATIVE_OR_PERFORMANCE")
    except BaseException:
        import traceback
        report["complete_failure"] = traceback.format_exc()
        raise
    finally:
        C.save(output / "report.json", report)
        print(C.canonical({key:report.get(key) for key in
              ("status","qualification","performance_measured","complete_failure")}), flush=True)


if __name__ == "__main__":
    main()
