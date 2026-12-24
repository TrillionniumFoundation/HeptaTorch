"""Execute complete SGD.step bodies with explicit SOURCE-only collaborators.

The collaborators observe locks and update dispatch. They implement no Tensor
arithmetic. Passing here does not qualify a native numerical result.
"""
import argparse
import importlib.util
import json
from pathlib import Path
import sys
import threading
import types

P = Path(__file__).absolute().parent
spec = importlib.util.spec_from_file_location("sgd_closure_support", P / "case_support.py")
C = importlib.util.module_from_spec(spec)
spec.loader.exec_module(C)
need = C.need


class Marker(BaseException):
    pass


class Gate:
    def __init__(self):
        self.lock = threading.RLock()
        self.depth = 0
        self.entries = 0
        self.exits = 0

    def __enter__(self):
        self.lock.acquire()
        self.depth += 1
        self.entries += 1
        return self

    def __exit__(self, kind, error, traceback):
        self.depth -= 1
        self.exits += 1
        self.lock.release()

    def prove_released(self):
        result = []
        def other_thread():
            acquired = self.lock.acquire(timeout=2)
            result.append(acquired)
            if acquired:
                self.lock.release()
        worker = threading.Thread(target=other_thread)
        worker.start()
        worker.join(3)
        need(not worker.is_alive() and result == [True] and self.depth == 0,
             "another actual thread reacquires the optimizer lock")


def instance(SGD, gm, stateful=False):
    gate, events = Gate(), []
    value = SGD.__new__(SGD)
    value._session = types.SimpleNamespace(_gate=gate)
    def snapshot():
        need(gate.depth == 1, "original step holds its lock during snapshot")
        events.append(dict(event="snapshot", grad_enabled=gm.is_grad_enabled()))
        return [dict(momentum=0.5, weight_decay=0.0, maximize=False, lr=0.25, params=[])] if stateful else []
    def mutate(commands):
        need(gate.depth == 1 and commands == [], "original empty update branch")
        events.append(dict(event="mutate", grad_enabled=gm.is_grad_enabled()))
    def stateful_step(groups):
        need(gate.depth == 1 and len(groups) == 1, "original stateful dispatch branch")
        events.append(dict(event="stateful-update", grad_enabled=gm.is_grad_enabled()))
    value._snapshot, value._mutate, value._stateful_step = snapshot, mutate, stateful_step
    return value, gate, events


def one(SGD, gm, prior, action, stateful=False):
    optimizer, gate, events = instance(SGD, gm, stateful)
    returned = object()
    calls = []
    sentinel = Marker("exact SOURCE exception object")
    error = None
    def closure():
        calls.append(dict(grad_enabled=gm.is_grad_enabled(), lock_depth=gate.depth))
        need(gm.is_grad_enabled() is True and gate.depth == 1,
             "closure executes with gradients enabled inside original lock")
        if action == "nested-no-grad":
            with gm.no_grad():
                need(gm.is_grad_enabled() is False, "nested no_grad remains usable")
            need(gm.is_grad_enabled() is True, "nested no_grad restores closure mode")
        if action == "sets-disabled":
            gm.set_grad_enabled(False)
            need(gm.is_grad_enabled() is False, "closure may explicitly change its mode")
        if action == "raises":
            raise sentinel
        if action == "raises-exception":
            raise ValueError("original closure ValueError")
        return returned
    with gm.set_grad_enabled(prior):
        argument = None if action == "none" else 0 if action == "noncallable" else closure
        try:
            result = optimizer.step(argument)
        except BaseException as caught:
            error = caught
            result = None
        need(gm.is_grad_enabled() is prior, "original ambient mode restored on every exit")
        if action == "raises":
            need(error is sentinel, "exact BaseException object propagated")
        elif action == "raises-exception":
            need(type(error) is ValueError and str(error) == "original closure ValueError",
                 "ordinary closure exception propagated")
        elif action == "noncallable":
            need(type(error) is TypeError and str(error) == "closure must be callable",
                 "original invalid closure error retained")
        else:
            need(error is None and (result is None if action == "none" else result is returned),
                 "original None or exact arbitrary return object preserved")
        need(len(calls) == (0 if action in ("none", "noncallable") else 1), "exact closure call count")
        if error is not None:
            need(events == [], "closure error prevents snapshot and update")
        else:
            need([x["event"] for x in events] == ["snapshot", "stateful-update" if stateful else "mutate"],
                 "original snapshot/update order")
            need(all(x["grad_enabled"] is prior for x in events),
                 "closure scope ends before original update path")
    need(gm.is_grad_enabled() is True, "outer test context restored")
    gate.prove_released()
    need(gate.entries == gate.exits == (0 if action == "noncallable" else 1),
         "original lock entry/exit count")
    return dict(name=("stateful-" if stateful else "") + action + "-" + str(prior).lower(),
                status="PASS", prior=prior, closure_calls=calls, events=events,
                error=None if error is None else dict(type=type(error).__name__, message=str(error)),
                lock_entries=gate.entries, lock_exits=gate.exits, independent_thread_reacquired=True)


def concurrent(SGD, gm):
    barrier = threading.Barrier(2, timeout=5)
    results, errors = [], []
    guard = threading.Lock()
    def run(prior):
        try:
            optimizer, gate, events = instance(SGD, gm)
            inside = []
            with gm.set_grad_enabled(prior):
                def closure():
                    inside.append(gm.is_grad_enabled())
                    barrier.wait()
                    inside.append(gm.is_grad_enabled())
                    return prior
                returned = optimizer.step(closure)
                need(returned is prior and gm.is_grad_enabled() is prior and inside == [True, True],
                     "simultaneous closure and ambient modes are thread-local")
            gate.prove_released()
            with guard:
                results.append(dict(prior=prior, inside=inside, events=events,
                                    ambient_after=True, lock_released=True))
        except BaseException as error:
            with guard:
                errors.append(dict(type=type(error).__name__, message=str(error)))
    workers = [threading.Thread(target=run, args=(prior,)) for prior in (False, True)]
    for worker in workers:
        worker.start()
    for worker in workers:
        worker.join(8)
    need(not any(worker.is_alive() for worker in workers) and not errors and len(results) == 2,
         "both actual SOURCE threads completed without suppressed failure")
    need(gm.is_grad_enabled() is True, "parent thread mode unchanged")
    return dict(name="two-simultaneous-thread-local-closures", status="PASS",
                observations=sorted(results, key=lambda x: x["prior"]), errors=errors)


def nested_optimizer(SGD, gm):
    outer, og, oe = instance(SGD, gm)
    inner, ig, ie = instance(SGD, gm)
    calls = []
    token = object()
    with gm.no_grad():
        def nested():
            calls.append(("outer", gm.is_grad_enabled()))
            def leaf():
                calls.append(("inner", gm.is_grad_enabled()))
                return token
            result = inner.step(leaf)
            need(result is token and gm.is_grad_enabled() is True, "inner restores outer closure mode")
            return result
        need(outer.step(nested) is token and gm.is_grad_enabled() is False, "outer restores disabled mode")
    need(calls == [("outer", True), ("inner", True)], "both actual step bodies invoked once")
    og.prove_released()
    ig.prove_released()
    return dict(name="nested-independent-optimizers", status="PASS",
                calls=[list(x) for x in calls], outer_events=oe, inner_events=ie)


def verify_derivation(inputs):
    value = json.loads(inputs.read(inputs.value["programs"]["derivation"]))
    need(value["schema"] == "heptatorch.sgd-closure-grad-mode.complete-source-derivation.v1",
         "complete derivation schema")
    for row in value["variants"]:
        before, after = inputs.read(row["before"]), inputs.read(row["after"])
        need(before.decode() == row["before_source"] and after.decode() == row["after_source"],
             "entire original and candidate optimizer bodies")
        text = before.decode()
        for edit in row["ordered_literal_edits"]:
            need(text.count(edit["old"]) == edit["count"] == 1, "forward literal cardinality")
            text = text.replace(edit["old"], edit["new"])
        need(text.encode() == after, "complete optimizer forward replay")
        for edit in reversed(row["ordered_literal_edits"]):
            need(text.count(edit["new"]) == edit["count"], "reverse literal cardinality")
            text = text.replace(edit["new"], edit["old"])
        need(text.encode() == before, "complete optimizer inverse")
    current = value["current_r46_reconstruction"]
    text = inputs.read(current["base"]).decode()
    for row in current["ordered_complete_function_edits"]:
        need(inputs.read(row["before"]).decode() == row["old"]
             and inputs.read(row["after"]).decode() == row["new"]
             and text.count(row["old"]) == 1, "original whole r46 function route")
        text = text.replace(row["old"], row["new"])
    need(text.encode() == inputs.read(current["after"]), "entire current r46 optimizer reconstructed")
    original = json.loads(inputs.read(current["current_contract"]))
    need({k: C.identity(text.encode())[k] for k in ("bytes", "sha256")}
         == original["expected_client14"]["heptatorch/optim.py"],
         "optimizer equals published complete r46 client contract")
    for row in reversed(current["ordered_complete_function_edits"]):
        need(text.count(row["new"]) == 1, "r46 reverse function cardinality")
        text = text.replace(row["new"], row["old"])
    need(text.encode() == inputs.read(current["base"]), "whole current r46 inverse")
    before = {p["path"].rsplit("/", 1)[-1]: p for p in value["original_client14"]}
    after = {p["path"].rsplit("/", 1)[-1]: p for p in value["candidate_client14"]}
    need(set(before) == set(after) and len(before) == 14, "exact fourteen main client modules")
    for name in before:
        if name != "optim.py":
            need(inputs.read(before[name]) == inputs.read(after[name]), "all thirteen other main modules unchanged")
    return dict(complete_optimizer_routes=2, closure_literal_edits=4,
                current_r46_complete_function_routes=3, unchanged_main_modules=13)


def run(inputs, output):
    complete_derivation = verify_derivation(inputs)
    original_root = inputs.root / inputs.value["original_client_directory"]
    rows, originals, compiled = [], [], []
    for pin in inputs.value["files"]:
        if pin["path"].endswith(".py"):
            compile(inputs.read(pin), str(inputs.root / pin["path"]), "exec")
            compiled.append(pin)
    for profile_name in ("main", "r46"):
        profile = inputs.value["profiles"][profile_name]
        package = C.load_package(original_root, "sgd_closure_" + profile_name)
        gm = sys.modules[package.__name__ + "._grad_mode"]
        before = C.load_optimizer(inputs.read(profile["before"]), package, "before_sgd", profile["before"]["path"])
        after = C.load_optimizer(inputs.read(profile["after"]), package, "after_sgd", profile["after"]["path"])
        old, gate, events = instance(before.SGD, gm)
        seen = []
        token = object()
        with gm.no_grad():
            need(old.step(lambda: (seen.append(gm.is_grad_enabled()), token)[1]) is token,
                 "original return behavior")
            need(seen == [False] and gm.is_grad_enabled() is False, "published closure inherits no_grad")
        gate.prove_released()
        originals.append(dict(profile=profile_name, observed_closure_enabled=False,
                              original_defect_observed=True, events=events))
        tests = [one(after.SGD, gm, prior, action)
                 for prior in (False, True)
                 for action in ("return", "nested-no-grad", "sets-disabled", "raises",
                                "raises-exception", "none", "noncallable")]
        tests.append(concurrent(after.SGD, gm))
        tests.append(nested_optimizer(after.SGD, gm))
        if profile_name == "r46":
            tests.extend(one(after.SGD, gm, prior, "return", stateful=True) for prior in (False, True))
        rows.append(dict(profile=profile_name, before=profile["before"], after=profile["after"], controls=tests))
    inputs.verify_unchanged()
    report = dict(schema="heptatorch.sgd-closure-grad-mode.actual-source-controls.v1",
                  status="PASS_ACTUAL_CPYTHON_CLOSURE_SOURCE_ONLY", profiles=rows,
                  original_defects=originals, complete_compiled_python=compiled,
                  complete_derivation=complete_derivation,
                  completed_source_controls=sum(len(x["controls"]) for x in rows),
                  actual_threads_used=True, actual_native_processes=0,
                  numerical_HIA_qualification=False, full_PyTorch_complete=False,
                  complete_bound_input_facts=inputs.watch)
    C.put_json(output / "source-report.json", report)
    return report


def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--repository", required=True, type=Path)
    ap.add_argument("--input", required=True, type=Path)
    ap.add_argument("--input-sha256", required=True)
    ap.add_argument("--output", required=True, type=Path)
    a = ap.parse_args()
    inputs = C.Inputs(a.repository, a.input, a.input_sha256)
    output = inputs.fresh(a.output)
    report = run(inputs, output)
    print(json.dumps(dict(status=report["status"], completed_source_controls=report["completed_source_controls"],
                          original_defects=len(report["original_defects"]), native_executed=False), sort_keys=True),
          flush=True)


if __name__ == "__main__":
    main()
