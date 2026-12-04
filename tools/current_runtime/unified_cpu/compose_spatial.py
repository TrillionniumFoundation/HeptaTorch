#!/usr/bin/env python3
"""Compose the pinned spatial/AD runtime with an explicitly bound CPU source.

The caller supplies the current pointwise source digest. This preserves the
fixed PR117 square implementation and all of its graph/adjoint functions;
only its unary and binary dispatchers receive the pointwise routes. An
optional, separately bound axis projector runs after that composition.
"""

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys
import types


HERE = Path(__file__).resolve().parent
BASE_SHA256 = "0b000b51288af20490162efd8e525b86359a32cdd6d2521df97ecd9cddbd7b43"
SPATIAL_SHA256 = "623ca42c070698c0d9271302e88d56bdd359e45765b02d315ecd145aef23a62d"
FUNCTION = re.compile(rb"^fn (\w+)\([^\n]*\n.*?^end\n", re.M | re.S)
POINTWISE_HELPERS = (
    b"opt_in_square_f32", b"opt_in_reciprocal_f32", b"opt_in_sign_f32",
    b"opt_in_round_f32", b"opt_in_round_f32_word", b"opt_in_round_f64",
    b"opt_in_round_f64_word", b"opt_in_round_or_frac_f32_word",
    b"opt_in_round_or_frac_f64_word", b"opt_in_copysign_f32",
    b"opt_in_copysign_f64", b"opt_in_copysign_mixed", b"opt_in_integral_prod",
    b"opt_in_integral_extremum", b"opt_in_integral_prod_last",
)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def functions(data):
    matches = list(FUNCTION.finditer(data))
    result = {m[1]: m[0] for m in matches}
    require(len(matches) == len(result), "duplicate HIA function name")
    require(bool(matches), "no HIA function definitions")
    require(data[matches[0].start():] == b"".join(result.values()),
            "unparsed bytes between or after HIA functions")
    return result


def replace_once(data, old, new):
    require(data.count(old) == 1, "absent or ambiguous function replacement")
    return data.replace(old, new, 1)


def compose(base, spatial, pointwise, pointwise_sha256):
    require(sha(base) == BASE_SHA256, "wrong frozen775 source")
    require(sha(spatial) == SPATIAL_SHA256, "wrong exact PR117 spatial source")
    require(sha(pointwise) == pointwise_sha256, "pointwise source digest mismatch")
    b, s, p = map(functions, (base, spatial, pointwise))
    require(len(b) == 775 and len(s) == 797, "unexpected fixed parent function count")
    require(set(b) <= set(p), "pointwise source removed base functions")
    require({k for k in b if b[k] != p[k]} == {b"unary", b"binary"},
            "pointwise source changed functions beyond unary and binary")
    require(set(p) - set(b) == set(POINTWISE_HELPERS),
            "unexpected pointwise helper inventory")
    require((set(p) & set(s)) - set(b) == {b"opt_in_square_f32"},
            "unexpected competing spatial helper")
    require(s[b"binary"] == b[b"binary"], "spatial binary is not the common base")
    marker = b"block failure()\n"
    require(p[b"unary"].count(marker) == s[b"unary"].count(marker) == 1,
            "unexpected unary fallback marker")
    require(p[b"unary"].split(marker, 1)[1] == s[b"unary"].split(marker, 1)[1],
            "pointwise and spatial unary fallback bodies differ")
    out = spatial
    for name in (b"unary", b"binary"):
        out = replace_once(out, s[name], p[name])
    added = [name for name in p if name not in s]
    out += b"".join(p[name] for name in added)
    f = functions(out)
    require(len(f) == 811, "unexpected composed function count")
    require({k for k in s if s[k] != f[k]} == {b"unary", b"binary"},
            "composition changed another spatial function")
    require(all(f[k] == p[k] for k in (b"unary", b"binary", *added)),
            "pointwise contribution was changed")
    require(f[b"opt_in_square_f32"] == s[b"opt_in_square_f32"],
            "spatial square AD implementation was replaced")
    return out, {
        "spatial_functions_retained_byte_identical_before_axis": 795,
        "changed_spatial_functions_before_axis": ["unary", "binary"],
        "added_pointwise_helpers": [k.decode("ascii") for k in added],
        "square_function_sha256": sha(f[b"opt_in_square_f32"]),
        "square_implementation": "Exact PR117 forward and first-order AD",
        "pointwise_source_sha256": pointwise_sha256,
        "source_sha256_before_optional_axis": sha(out),
    }


def add_axis(parent, directory, project_sha256, inputs):
    directory = directory.resolve()
    files = {name: (directory / name).read_bytes()
             for name in ("project.py", "prod_axis.hepta", "command.hepta")}
    require(sha(files["project.py"]) == project_sha256, "axis projector digest mismatch")
    for name, raw in files.items():
        inputs[directory / name] = raw
    module = types.ModuleType("bound_integral_axis_project")
    module.__file__ = str(directory / "project.py")
    exec(compile(files["project.py"], module.__file__, "exec"), module.__dict__)
    result = module.project(parent)
    before, after = map(functions, (parent, result))
    added = {b"opt_in_integral_prod_axis", b"integral_axis_previous_command"}
    require(set(after) - set(before) == added and set(before) <= set(after),
            "axis projector changed the function inventory unexpectedly")
    require({k for k in before if before[k] != after[k]}
            == {b"entry", b"predicate_command"},
            "axis projector changed an unrelated function")
    previous = before[b"predicate_command"].replace(
        b"fn predicate_command(", b"fn integral_axis_previous_command(", 1)
    require(after[b"integral_axis_previous_command"] == previous,
            "axis projector changed the previous predicate dispatcher")
    require(after[b"opt_in_integral_prod_axis"] == files["prod_axis.hepta"]
            and after[b"predicate_command"] == files["command.hepta"],
            "axis source contributions were not copied exactly")
    require(all(path.read_bytes() == raw for path, raw in inputs.items()),
            "composition input changed during axis projection")
    return result, {name: sha(raw) for name, raw in files.items()}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("base-source", "spatial-source", "pointwise-source", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--pointwise-sha256", required=True)
    p.add_argument("--axis-directory", type=Path)
    p.add_argument("--axis-project-sha256")
    p.add_argument("--runtime-tools", type=Path, default=HERE.parent)
    p.add_argument("--expected-build", type=Path)
    a = p.parse_args()
    require(bool(a.axis_directory) == bool(a.axis_project_sha256),
            "axis directory and projector digest must be supplied together")
    require(re.fullmatch(r"[0-9a-f]{64}", a.pointwise_sha256) is not None,
            "pointwise digest must be a SHA-256 hexadecimal string")
    paths = [a.base_source.resolve(), a.spatial_source.resolve(), a.pointwise_source.resolve()]
    inputs = {path: path.read_bytes() for path in paths}
    raw, details = compose(*(inputs[path] for path in paths), a.pointwise_sha256)
    axis_pins = None
    if a.axis_directory:
        raw, axis_pins = add_axis(raw, a.axis_directory, a.axis_project_sha256, inputs)
    runtime = a.runtime_tools.resolve()
    for name in ("partition.py", "build.py"):
        path = runtime / name
        inputs[path] = path.read_bytes()
    spec = importlib.util.spec_from_file_location("spatial_composition_build", runtime / "build.py")
    build = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(build)
    parsed = build.parse_source(raw)
    require(parsed["functions"] == (813 if axis_pins else 811),
            "unexpected final function count")
    spatial_functions, final_functions = functions(inputs[paths[1]]), functions(raw)
    changed_spatial = [name.decode("ascii") for name in spatial_functions
                       if spatial_functions[name] != final_functions[name]]
    out = a.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    aggregate = out / "aggregate.hepta"
    aggregate.write_bytes(raw)
    command = [sys.executable, "-I", "-S", "-B", str(runtime / "partition.py"),
               "--runtime", str(aggregate), "--name", "unified-cpu-spatial-ad",
               "--prefix", "unifiedspatial", "--output", str(out / "source")]
    if a.expected_build:
        command += ["--expected-build", str(a.expected_build)]
    subprocess.run(command, check=True)
    require(all(path.read_bytes() == value for path, value in inputs.items()),
            "composition input changed during partitioning")
    report = {
        "schema": "heptatorch.unified-spatial-projection.v1",
        "status": "SOURCE_CHECKED_NATIVE_NOT_RUN",
        "base_source_sha256": BASE_SHA256, "spatial_source_sha256": SPATIAL_SHA256,
        **details, "source_sha256": sha(raw), "functions": parsed["functions"],
        "spatial_functions_retained_byte_identical": 797 - len(changed_spatial),
        "changed_spatial_functions": changed_spatial,
        "axis_source_sha256": axis_pins,
        "inputs": {str(path): sha(value) for path, value in inputs.items()},
        "compiler_executed": False, "runtime_executed": False,
        "historical_qualification_transferred": False, "canonical_credit": False,
    }
    (out / "projection.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: v for k, v in report.items() if k != "inputs"}, sort_keys=True))


if __name__ == "__main__":
    main()
