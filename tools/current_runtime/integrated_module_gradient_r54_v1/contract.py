#!/usr/bin/env python3
"""Execute the pinned upstream Python method with nonnumeric control-flow probes."""
import ast
import hashlib
import json
from pathlib import Path
import warnings

HERE = Path(__file__).resolve().parent
EXPECTED_SOURCE = "6e1d498b3b1997725aae48fcda347149d2fa093f4f5854490268bb4af75b1b81"


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def main():
    source = HERE / "upstream/pytorch/torch/nn/modules/module.py"
    raw = source.read_bytes()
    assert pin(raw)["sha256"] == EXPECTED_SOURCE
    module = next(node for node in ast.parse(raw).body if isinstance(node, ast.ClassDef) and node.name == "Module")
    method = next(node for node in module.body if isinstance(node, ast.FunctionDef) and node.name == "zero_grad")
    namespace = {"warnings": warnings}
    exec(compile(ast.Module(body=[method], type_ignores=[]), str(source), "exec"), namespace)
    upstream = namespace["zero_grad"]
    complete_method = b"".join(raw.splitlines(keepends=True)[method.lineno - 1:method.end_lineno])
    (HERE / "upstream/Module.zero_grad.py").write_bytes(complete_method)
    rows = []
    values = [("false", False), ("true", True), ("zero", 0), ("one", 1), ("none", None),
              ("empty_list", []), ("list", [1]), ("empty_string", ""), ("string", "x"),
              ("zero_float", 0.0), ("one_float", 1.0)]

    class Gradient:
        def __init__(self, nonleaf, trace):
            self.grad_fn = object() if nonleaf else None
            self.trace = trace

        def detach_(self):
            self.trace.append(["detach_"])
            self.grad_fn = None

        def requires_grad_(self, flag):
            self.trace.append(["requires_grad_", flag])

        def zero_(self):
            self.trace.append(["zero_"])

    class Parameter:
        pass

    class Module:
        def parameters(self):
            return iter(self.values)

    for name, value in values:
        for nonleaf in (False, True):
            trace, p, m = [], Parameter(), Module()
            original = p.grad = Gradient(nonleaf, trace)
            m.values = [p]
            result = upstream(m, value)
            assert result is None
            none = bool(value)
            expected = [] if none else ([["detach_"]] if nonleaf else [["requires_grad_", False]]) + [["zero_"]]
            assert trace == expected and ((p.grad is None) if none else p.grad is original)
            rows.append(dict(argument=name, original_nonleaf=nonleaf, result=None,
                             set_to_none=none, calls=trace, same_gradient=p.grad is original))
    for bound in (False, True):
        trace, p, m = [], Parameter(), Module()
        p.grad = Gradient(False, trace) if bound else None
        m.values = [p]
        sentinel = RuntimeError("caller truth conversion failed")

        class Raising:
            def __bool__(self):
                trace.append(["bool"])
                raise sentinel

        error = None
        try:
            upstream(m, Raising())
        except RuntimeError as caught:
            assert caught is sentinel and bound
            error = str(caught)
        assert trace == ([["bool"]] if bound else [])
        rows.append(dict(argument="raising", bound=bound, calls=trace, error=error))
    for flag in (False, True):
        for bound in (False, True):
            trace, p, m = [], Parameter(), Module()
            p.grad = Gradient(False, trace) if bound else None
            m.values, m._is_replica = [p], flag
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always")
                assert upstream(m) is None
            assert len(caught) == int(flag) and p.grad is None
            rows.append(dict(replica=flag, bound=bound,
                             warnings=[dict(category=w.category.__name__, message=str(w.message),
                                            caller_stacklevel=w.filename == __file__) for w in caught]))
    trace, p, m = [], Parameter(), Module()
    original = p.grad = Gradient(False, trace)
    m.values, m._is_replica = [p], True
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        try:
            upstream(m)
        except UserWarning as error:
            assert p.grad is original and not trace
            rows.append(dict(replica=True, warnings_as_errors=True, unchanged=True, message=str(error)))
        else:
            raise AssertionError("missing upstream warning")
    result = dict(schema="heptatorch.module-gradient.upstream-control.r54.v1", status="PASS",
                  upstream_commit="31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457",
                  source=pin(raw), complete_method=pin(complete_method), controls=rows,
                  executed="exact upstream zero_grad AST with nonnumeric control-flow probes",
                  native_tensor_arithmetic_in_this_probe=False, pytorch_215_wheel_executed=False,
                  full_tensor_contract_proved=False,
                  installed_nonoracle_versions=[dict(version="2.10.0+cpu",
                      git_commit="449b1768410104d3ed79d3bcfe4ba1d65c7f22c0", used_as_oracle=False)],
                  numerical_checks="separate exact dyadic assertions in real HIA native cases")
    (HERE / "UPSTREAM_CONTRACT.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(dict(status=result["status"], control_count=len(rows), method=pin(complete_method))))


if __name__ == "__main__":
    main()
