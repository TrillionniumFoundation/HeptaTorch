"""Finite NON_NATIVE tests of actual scenario control flow and retention only.

All backend values below are declared tokens. No tensor arithmetic, HIA decoder,
native process, Owner implementation or Torch operation is represented as tested.
"""
import copy


def run(scenario, population):
    checks, captures = [], []
    def check(value, label):
        checks.append(dict(name=label, passed=bool(value)))
        if not value:
            raise AssertionError(label)
    check(len(scenario.check_population(population)) == 19, "complete original population accepted")
    changed = copy.deepcopy(population)
    changed["cases"][0]["input"]["words"][0] = "3ff0000000000001"
    try:
        scenario.check_population(changed)
    except ValueError as error:
        captures.append(dict(scope="NON_NATIVE_ONE_WORD_INPUT_CHANGE", error=scenario.error_record(error)))
    else:
        raise AssertionError("changed original word accepted")
    check(len(captures) == 1, "one exact original word alteration refuses")
    for cleanup_throws in (False, True):
        primary = TypeError("declared fake input failure")
        secondary = RuntimeError("declared fake cleanup failure")
        retained, calls = {}, []
        class Failing:
            def default(self):
                return "torch.float32"
            def tensor(self, spec):
                raise primary
            def close(self, observed_primary):
                calls.append(observed_primary is primary)
                self.cleanup_errors = [scenario.error_record(secondary)] if cleanup_throws else []
                if cleanup_throws:
                    raise secondary
                return []
        try:
            scenario.collect(Failing, population, {"NON_NATIVE": True}, retained, "native")
        except BaseException as error:
            check(error is primary, "original primary identity survives cleanup="+str(cleanup_throws))
            captures.append(dict(scope="NON_NATIVE_PRIMARY_AND_CLEANUP",
                                 cleanup_throws=cleanup_throws, retained=retained,
                                 original_primary=scenario.error_record(error)))
        else:
            raise AssertionError("declared fake primary did not escape")
        check(calls == [True], "cleanup attempted once with original primary="+str(cleanup_throws))
        check(retained["progress"]["phase"] == "BEFORE_INPUT"
              and retained["complete_observations"][0]["ordinal"] == 0
              and retained["primary_present"] is True,
              "first partial case retained before failure="+str(cleanup_throws))
        if cleanup_throws:
            check(bool(retained["secondary"]), "independent cleanup failure preserved")

    class Token:
        def __init__(self, name):
            self.name = name
            self.retained = False
        def retain_grad(self):
            self.retained = True

    class Backend:
        def __init__(self, fail):
            self.fail, self.step, self.committed = fail, 0, 0
            self.tensor_calls, self.linear_calls, self.parameters = 0, [], []
            self.original = RuntimeError("declared fake second-step boundary")
        def parameter(self, spec):
            value = Token("weight" if not self.parameters else "bias")
            self.parameters.append(value)
            return value
        def optimizer(self, weight, bias, case):
            backend = self
            class Optimizer:
                def zero_grad(self, set_to_none):
                    if set_to_none is not True:
                        raise AssertionError("wrong zero-grad semantics")
                    backend.step += 1
                def step(self):
                    backend.committed = backend.step
            return Optimizer()
        def tensor(self, spec):
            self.tensor_calls += 1
            return Token("tensor-"+str(self.tensor_calls))
        def observe(self, value):
            if value is None:
                return None
            if (self.fail == "after-second-step" and self.step == self.committed == 2
                    and value is self.parameters[0]):
                raise self.original
            return dict(declared_token=value.name, logical_step=self.step)
        def linear(self, value, weight, bias):
            self.linear_calls.append((value, weight, bias))
            if self.fail == "second-right-linear" and len(self.linear_calls) == 4:
                raise self.original
            return Token("linear-"+str(len(self.linear_calls)))
        def mse(self, left, right, reduction, entry, row):
            return Token("loss-"+str(self.step))
        def backward(self, root, seed, row):
            return None
        def grad(self, value):
            return dict(declared_gradient_token=value.name)
        def state(self, optimizer, parameter):
            return dict(step=dict(dtype="torch.float32", shape=[], declared_step=self.step),
                        exp_avg=dict(declared_token=parameter.name+"-first"),
                        exp_avg_sq=dict(declared_token=parameter.name+"-second"))

    case = population["cases"][15]
    for failure in ("second-right-linear", "after-second-step", None):
        backend, row, progress = Backend(failure), {"public_entry": "module"}, {}
        try:
            scenario._training(backend, case, row, progress)
        except BaseException as error:
            check(failure is not None and error is backend.original,
                  "training failure preserves original identity="+str(failure))
            check(len(row["complete_steps"]) == 1
                  and row["complete_steps"][0]["ordinal"] == 0
                  and set(row["complete_steps"][0]["optimizer_state_after"]) == {"weight", "bias"},
                  "complete first step survives second-step failure="+str(failure))
            check(row["current_step"]["ordinal"] == 1,
                  "current second-step partial row remains="+str(failure))
            check(row["current_step"]["optimizer_step_returned"] is (failure == "after-second-step"),
                  "step acknowledgement is separate from following readback="+str(failure))
            captures.append(dict(scope="NON_NATIVE_REAL_TRAINING_CONTROL_FLOW", boundary=failure,
                                 complete_row=row, complete_progress=progress,
                                 original_error=scenario.error_record(error)))
        else:
            check(failure is None and len(row["complete_steps"]) == 2 and row["current_step"] is None,
                  "both synthetic control steps complete independently")
            captures.append(dict(scope="NON_NATIVE_REAL_TRAINING_CONTROL_FLOW",
                                 boundary=None, complete_row=row, complete_progress=progress))
        check(all(call[1] is backend.parameters[0] and call[2] is backend.parameters[1]
                  for call in backend.linear_calls),
              "real scenario supplies identical two Parameter objects to both branches="+str(failure))
    return dict(schema="heptatorch.f64-mse.reductions19.control-flow-controls.v1",
                status="PASS_NON_NATIVE_CONTROL_FLOW_ONLY", checks=checks, captures=captures,
                original_cases_changed=False, native=False, Torch=False, HIA=False,
                tensor_arithmetic_tested=False, actual_Owner_tested=False)
