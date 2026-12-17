#!/usr/bin/env python3
"""Create a finite literal numeric population; no reference runtime is imported."""
import json
from pathlib import Path


def main():
    tiny = float.fromhex("0x0.0000000000001p-1022")
    normal = float.fromhex("0x1.0000000000000p-1022")
    values = {
        12: [-3.0, -0.25, 0.125, 0.5, 1.0, 3.0, -20.0, 20.0,
             -700.0, 700.0, -0.0, 0.0, normal, -normal, tiny, -tiny],
        13: [0.125, 0.5, 1.5, 2.0, 3.0, 10.0,
             float.fromhex("0x1.fffffffffffffp-1"), float.fromhex("0x1.0000000000001p+0"),
             1e-250, 1e100, 1e250, float.fromhex("0x1.fffffffffffffp+1023"),
             normal, normal / 2.0, tiny, 1.0],
        14: [-3.0, -0.25, 0.125, 0.5, 1.0, 3.0, -20.0, 20.0,
             -1000.0, 1000.0, -0.0, 0.0, normal, -normal, tiny, -tiny],
        15: [-3.0, -0.25, 0.125, 0.5, 1.0, 3.0, -20.0, 20.0,
             -40.0, 40.0, -0.0, 0.0, normal, -normal, tiny, -tiny],
    }
    cases = []
    for operation, population in values.items():
        for size in (1, 4, 8, 16):
            for start in range(0, len(population), size):
                vector = population[start:start + size]
                cases.append(dict(
                    name=f"op{operation}-n{size:02d}-offset{start:02d}",
                    inputs=[dict(id="a", shape=[1, size], values=vector, requires=True),
                            dict(id="b", shape=[size, size],
                                 values=[float(i == j) for i in range(size) for j in range(size)],
                                 requires=False)],
                    nodes=[dict(id="u", operation=operation, input="a")],
                    left="u", right="b", clear=["a", "u"], guard=None))
    assert len(cases) == 92
    result = dict(schema="heptatorch.f64-unary-numeric.cases.v1", cases=cases,
                  sizes=[1, 4, 8, 16], finite_input_and_unary_forward_only=True,
                  log_input_strictly_positive=True,
                  note="The smallest positive log input has an infinite derivative; forward values remain finite.")
    path = Path(__file__).resolve().parent / "cases.json"
    path.write_text(json.dumps(result, allow_nan=False, indent=2) + "\n")
    print(json.dumps(dict(cases=len(cases), path=str(path))))


if __name__ == "__main__":
    main()
