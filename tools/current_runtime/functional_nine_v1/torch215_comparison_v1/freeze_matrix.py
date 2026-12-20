"""Independent frozen mathematical expectations; no Torch or HeptaTorch import."""
from decimal import Decimal, localcontext
from fractions import Fraction
import argparse
import json
from pathlib import Path
D = Decimal
FUNCTIONS = ["neg", "relu", "sqrt", "exp", "log", "sigmoid", "tanh", "clone", "matmul"]


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def unary(operation, x):
    if operation == "neg": return -x, D(-1)
    if operation == "relu": return max(x, D(0)), D(int(x > 0))
    if operation == "sqrt":
        y = x.sqrt()
        return y, D(1) / (D(2) * y)
    if operation == "exp":
        y = x.exp()
        return y, y
    if operation == "log": return x.ln(), D(1) / x
    if operation == "sigmoid":
        y = D(1) / (D(1) + (-x).exp())
        return y, y * (D(1) - y)
    if operation == "tanh":
        z = (D(2) * x).exp()
        y = (z - D(1)) / (z + D(1))
        return y, D(1) - y * y
    raise ValueError(operation)


def matrix():
    specifications = [
        ("neg", ["-2", "-0.5", "0", "0.25", "3"], ["1", "2", "3", "-4", "5"]),
        ("relu", ["-2", "-0.5", "0", "0.5", "3"], ["1", "2", "3", "-4", "5"]),
        ("sqrt", ["0.25", "1", "4", "9"], ["1", "2", "3", "4"]),
        ("exp", ["-1", "0", "0.5", "1"], ["2", "-3", "4", "5"]),
        ("log", ["0.5", "1", "2", "4"], ["1", "-2", "3", "4"]),
        ("sigmoid", ["-2", "-0.5", "0", "1", "2"], ["1", "2", "3", "-4", "5"]),
        ("tanh", ["-2", "-0.5", "0", "1", "2"], ["1", "2", "3", "-4", "5"]),
    ]
    cases = []
    with localcontext() as context:
        context.prec = 80
        for operation, values, seed in specifications:
            forward, gradient = [], []
            for value, incoming in zip(values, seed, strict=True):
                y, derivative = unary(operation, D(value))
                forward.append(str(y))
                gradient.append(str(D(incoming) * derivative))
            cases.append(dict(name=operation + "-f32", operation=operation, dtype="float32",
                inputs=[dict(values=values, shape=[len(values)])], output_shape=[len(values)],
                seed=seed, expected_forward=forward, expected_input_gradients=[gradient],
                expected_retained_output_gradient=seed,
                tolerance=dict(relative="0.000004", absolute="0.0000002"),
                analytic_domain="finite chosen values; positive sqrt/log; ReLU derivative 0 at zero"))
    for dtype in ("float32", "float64"):
        seed = ["2", "3", "5", "7", "11", "13"]
        cases.append(dict(name="clone-transpose-" + dtype, operation="clone", dtype=dtype,
            inputs=[dict(values=["1", "2", "3", "4", "5", "6"], shape=[2, 3], transpose=[0, 1])],
            output_shape=[3, 2], output_strides=[1, 3], seed=seed,
            expected_forward=["1", "4", "2", "5", "3", "6"],
            expected_input_gradients=[["2", "5", "11", "3", "7", "13"]],
            expected_retained_output_gradient=seed, require_distinct_storage=True,
            tolerance=dict(relative="0", absolute="0"),
            analytic_domain="dense non-overlapping transposed copy and inverse-permutation VJP"))
    a = list(map(Fraction, ["-1", "2", "3", "4", "-2", "1"]))
    b = list(map(Fraction, ["2", "-1", "0", "3", "5", "4"]))
    g = list(map(Fraction, ["1", "2", "-3", "4"]))
    forward = [sum(a[i*3+k] * b[k*2+j] for k in range(3)) for i in range(2) for j in range(2)]
    ga = [sum(g[i*2+j] * b[k*2+j] for j in range(2)) for i in range(2) for k in range(3)]
    gb = [sum(a[i*3+k] * g[i*2+j] for i in range(2)) for k in range(3) for j in range(2)]
    for dtype in ("float32", "float64"):
        cases.append(dict(name="matmul-2x3-3x2-" + dtype, operation="matmul", dtype=dtype,
            inputs=[dict(values=list(map(str,a)), shape=[2,3]), dict(values=list(map(str,b)), shape=[3,2])],
            output_shape=[2,2], seed=list(map(str,g)), expected_forward=list(map(str,forward)),
            expected_input_gradients=[list(map(str,ga)), list(map(str,gb))],
            expected_retained_output_gradient=list(map(str,g)), tolerance=dict(relative="0",absolute="0"),
            analytic_domain="exact small-integer product; input VJPs G B^T and A^T G"))
    assert len(cases) == 11 and {row["operation"] for row in cases} == set(FUNCTIONS)
    return dict(schema="heptatorch.functional-nine.analytic-matrix.v1", functions=FUNCTIONS, cases=cases,
        reference="Independent Decimal precision 80 and exact rational differentiation; not a Torch execution",
        torch_executed=False, native_executed=False, prepared_only=True,
        minimum_relu_subgradient="At zero choose 0, the documented minimum-norm convex subgradient.",
        common_checks=["top-level export and signature", "forward dtype and shape", "tracked non-leaf output",
            "original input bytes unchanged", "explicit seed bytes and metadata unchanged", "seed.grad is None",
            "input gradient", "retained output gradient equals original seed", "native audit and clean EOF"],
        frontend_rejections=[dict(function=name,input="non-Tensor",exception="TypeError") for name in FUNCTIONS],
        unsupported_signatures=["dtype","out","clone memory_format","automatic Python scalar/array conversion"],
        qualification=dict(source33=False,default=False,global_ownership=False,full_pytorch_rewrite=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--output",type=Path,required=True)
    a = p.parse_args()
    with a.output.open("xb") as stream: stream.write(encoded(matrix()))
