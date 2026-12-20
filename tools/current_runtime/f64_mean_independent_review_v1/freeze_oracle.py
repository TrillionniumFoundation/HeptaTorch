"""Construct fixed exact rational expectations before executing a native candidate."""
from fractions import Fraction
from pathlib import Path
import hashlib
import json

def rational(value):
    return str(Fraction(value))

def graph(values, shape=None, operation="mean", **options):
    values = [rational(x) for x in values]
    shape = [len(values)] if shape is None else shape
    result = dict(values=values, shape=shape, operation=operation, **options)
    indices = result.setdefault("logical_indices", list(range(len(values))))
    logical = [Fraction(values[index]) for index in indices]
    total = sum(logical, Fraction(0))
    result["expected_forward"] = ("nan" if operation == "mean" and not logical
                                  else [rational(total / len(logical) if operation == "mean" else total)])
    return result

def case(name, seed, graphs, steps, rationale):
    seed = rational(seed)
    initial_inputs = [list(map(Fraction, g["prebind_input"])) if "prebind_input" in g else None
                      for g in graphs]
    initial_outputs = [Fraction(g["prebind_output"]) if "prebind_output" in g else None
                       for g in graphs]
    results = []
    for index, retain in steps:
        g = graphs[index]
        if initial_inputs[index] is None:
            initial_inputs[index] = [Fraction(0)] * len(g["values"])
        count = len(g["logical_indices"])
        contribution = Fraction(seed) / count if g["operation"] == "mean" and count else Fraction(seed)
        for position in g["logical_indices"]:
            initial_inputs[index][position] += contribution
        initial_outputs[index] = (initial_outputs[index] or Fraction(0)) + Fraction(seed)
        results.append(dict(graph=index, retain_graph=retain, expected_graphs=[
            dict(input_gradient=None if x is None else list(map(rational, x)),
                 output_gradient=None if y is None else [rational(y)])
            for x,y in zip(initial_inputs, initial_outputs)]))
    return dict(name=name, seed=seed, graphs=graphs, steps=results, rationale=rationale)

prebound = ["1/4", "-2", "7/2", "8", "-1/2"]
cases = [
    case("mean-n3-same-seed-repeat", 6, [graph([1,2,4])], [(0,True),(0,False)],
         "Non-power-of-two count, output retention and the same explicit seed object: seed bytes and metadata are invariant on every backward."),
    case("mean-n5-prebound-both-repeat", 7,
         [graph([-7,-1,2,6,10], prebind_input=prebound, prebind_output="5")],
         [(0,True),(0,False)],
         "Nonuniform existing input gradient and existing output gradient accumulate independently; the output retains seed7, not seed7/5."),
    case("mean-empty-prebound-output-repeat", 6,
         [graph([], shape=[2,0,3], prebind_output="5")], [(0,True),(0,False)],
         "Empty result is NaN; every input gradient has the original empty shape; retained output increases by seed6 and seed remains finite."),
    case("mean-released-strided-parent", 3,
         [graph([1,10,3,20,5], view=dict(shape=[3], strides=[2], offset=0),
                logical_indices=[0,2,4], release_parent=True)], [(0,False)],
         "Public release of the selected view must preserve the result's graph dependency and scatter into the live base."),
    case("mean-released-overlap-parent", 8,
         [graph([2,4,8], view=dict(shape=[2,2], strides=[1,1], offset=0),
                logical_indices=[0,1,1,2], release_parent=True)], [(0,False)],
         "Released overlapping view still accumulates the repeated logical coordinate twice into its live base."),
    case("mean-nested-released-parent", 6,
         [graph([1,2,4], nested=True, release_parent=True)], [(0,False)],
         "x.mean().mean() must retain the first mean's native graph row after its public handle is released."),
    case("mean-same-seed-two-graphs", 15,
         [graph([1,2,4]), graph([-7,-1,2,6,10])], [(0,False),(1,False)],
         "One unchanged explicit seed is reusable across count3 and count5 independent graphs; no cross-graph gradient contamination."),
    case("sum-control-prebound-both-repeat", 7,
         [graph([-7,-1,2,6,10], operation="sum", prebind_input=prebound, prebind_output="5")],
         [(0,True),(0,False)],
         "Existing F64 sum must retain the same original seed and accumulate the same prebound gradient layouts.")
]
matrix = dict(schema="heptatorch.mean.f64.independent.rational-matrix.v1",
    torch_executed=False, reference_kind="independent exact rational mathematics",
    finite_scope=dict(dtype="F64", rank_at_most=4, logical_elements_at_most=256,
        operation="whole tensor mean, dim=None, keepdim=False",
        derivatives="first-order explicit vector-Jacobian product",
        lifecycle="HeptaTorch public-handle release with internally retained graph dependencies"),
    conventions=dict(empty_mean="NaN and shape-preserving empty input gradient",
        output_retain="Original incoming scalar seed accumulates independently of division by input count.",
        graph_reuse="First backward uses retain_graph=True when the same result is reused.",
        comparator=dict(relative_tolerance=2e-15, absolute_tolerance=0.0,
                        nan="classification only", signed_zero="numerical equality, no sign claim")),
    assertions_not_made=["actual Torch comparison", "all rounding modes", "higher-order AD",
        "dim/dtype overloads", "source33", "original35", "global ownership", "full PyTorch rewrite"],
    cases=cases)
raw=(json.dumps(matrix, indent=2, sort_keys=True, allow_nan=False)+"\n").encode()
p=Path(__file__).with_name("matrix.json")
with p.open("xb") as stream:
    stream.write(raw)
print(json.dumps(dict(path=str(p), bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(), cases=len(cases))))
