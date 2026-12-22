"""Generate 16 bounded zero-axis source-branch controls without backend outputs."""
import hashlib
import importlib.util
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
ORIGINAL = HERE.parent


def pin(path):
    raw = path.read_bytes()
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def write(path, value):
    assert not path.exists(), str(path)
    path.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")


def main():
    original_freeze = json.loads((ORIGINAL / "freeze.json").read_text())
    for name in ("run.py", "cases.py"):
        assert pin(ORIGINAL / name) == original_freeze["source"][name]
    spec = importlib.util.spec_from_file_location("frozen_binary_cases", ORIGINAL / "cases.py")
    source = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(source)
    policy = json.loads(source.encoded_cases())["comparison_policy"]
    geometries = [
        (0, (16, 16), ("dense", "transpose")),
        (1, (16, 16), ("dense", "transpose")),
        (0, (64, 4), ("dense", "gap")),
        (1, (4, 64), ("transpose", "gap")),
    ]
    cases = []
    for axis, shape, layouts in geometries:
        base_shape = list(shape)
        base_shape[axis] = 1
        strides = list(source.contiguous_strides(base_shape))
        strides[axis] = 0
        for operation in ("add", "mul"):
            for seed_layout in layouts:
                other = source.spec(base_shape, source.VALUES)
                other["view"] = {"kind": "as_strided", "size": list(shape),
                                 "stride": strides, "offset": 0}
                cases.append({
                    "id": f"zero-axis-control/{operation}/axis{axis}/{shape[0]}x{shape[1]}/{seed_layout}",
                    "cohort": "zero_axis_control", "dtype": "float64",
                    "operation": operation, "scalar_side": "left",
                    "left": source.spec((), [-1.75]),
                    "right": other,
                    "seed": source.spec(shape, source.SEEDS, seed_layout),
                })
    assert len(cases) == 16 and len({r["id"] for r in cases}) == 16
    manifest = {
        "schema": "heptatorch.f64-zero-axis-controls.cases.v1",
        "upstream_commit": source.UPSTREAM,
        "comparison_policy": policy,
        "purpose": [
            "Both expanded zero-stride axes in rank two",
            "Sixteen non-reduced columns in vectorized_outer_sum",
            "Sixteen-step cascade in scalar_outer_sum with gapped incoming gradient",
        ],
        "case_outputs_in_generation": False,
        "original_976_unchanged": True,
        "cases": cases,
    }
    write(HERE / "cases.json", manifest)
    freeze = {
        "schema": "heptatorch.f64-zero-axis-controls.freeze.v1",
        "cases": 16,
        "matrix": pin(HERE / "cases.json"),
        "source": {n: pin(HERE / n) for n in ("generate.py", "run.py")},
        "original_observer": {n: pin(ORIGINAL / n) for n in ("run.py", "cases.py", "freeze.json")},
        "original_bindings": original_freeze["bindings"],
        "comparison_policy": policy,
        "outputs_observed": False,
    }
    write(HERE / "freeze.json", freeze)
    print(json.dumps({"cases": 16, "matrix": freeze["matrix"],
                      "freeze": pin(HERE / "freeze.json")}, sort_keys=True))


if __name__ == "__main__":
    main()
