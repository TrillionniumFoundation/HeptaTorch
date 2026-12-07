#!/usr/bin/env python3
"""Compose direct Half aliases and native activations over the exact 885-function image."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
RUNTIME = HERE.parent
PARENT = "6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
BASE885 = "00a39d579c4a25783065cce9ba1745910201cf27f17b8cac3c67093d27d97316"
STEPS = (
    ("direct-half-view", "opt_in_half_strided_view", None),
    ("half-view-arithmetic", "half_view_arithmetic", None),
    ("half-view-unary", "half_view_unary", None),
    ("half-view-abs", "half_view_abs", "abs.hepta"),
    ("half-sigmoid", "half_sigmoid", "sigmoid.hepta"),
    ("half-tanh", "half_tanh", "tanh.hepta"),
    ("half-exp", "half_exp", "exp.hepta"),
)
CHANGED = {"unary", "to_command", "to_strided_view", "public_f64_empty_strided_view",
           "so_tensor_live", "native_half_square", "native_half_reciprocal",
           "half_neg_tensor", "typed_relu_tensor", "opt_in_half_round"}
ADDED = {"native_half_empty_byte_offset_live", "native_float_empty_byte_offset_live",
         "half_view_abs_previous_unary", "native_half_view_abs",
         "half_sigmoid_previous_unary", "native_half_sigmoid", "native_half_sigmoid_word",
         "half_tanh_previous_unary", "native_half_tanh", "native_half_tanh_word",
         "half_exp_previous_unary", "native_half_exp", "native_half_exp_word"}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(condition, message):
    if not condition:
        raise ValueError(message)


def pins():
    return json.loads((HERE / "input-pins.json").read_bytes())


def pinned(relative):
    path = RUNTIME / relative
    need(path.is_file() and not path.is_symlink(), "regular component input required: " + relative)
    raw = path.read_bytes()
    need(sha(raw) == pins()[relative], "native view integration input changed: " + relative)
    return raw


def load(relative):
    raw = pinned(relative)
    path = RUNTIME / relative
    spec = importlib.util.spec_from_file_location("native_view_" + relative.replace("/", "_"), path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec"), module.__dict__)
    return module


def bodies(raw):
    return load("opt_in_half_strided_view/project.py").bodies(raw)


def inverse_step(before, candidate, directory, wrapper_kernel):
    """Recover complete predecessor bytes, including original definition order."""
    original, after = bodies(before), bodies(candidate)
    if wrapper_kernel:
        old = original["unary"]
        saved_name = directory + "_previous_unary"
        saved = old.replace(b"fn unary(", ("fn " + saved_name + "(").encode(), 1)
        suffix = pinned(directory + "/unary.hepta") + pinned(directory + "/" + wrapper_kernel)
        need(candidate.endswith(suffix), "native wrapper suffix differs: " + directory)
        inverse = candidate[:-len(suffix)]
        need(inverse.count(saved) == 1, "native wrapper predecessor is ambiguous: " + directory)
        inverse = inverse.replace(saved, old, 1)
    else:
        inverse = candidate
        if directory == "opt_in_half_strided_view":
            helpers = pinned(directory + "/offset_live.hepta")
            need(inverse.endswith(helpers), "native view helper suffix differs")
            inverse = inverse[:-len(helpers)]
        for name in sorted(original):
            if original[name] != after[name]:
                need(inverse.count(after[name]) == 1, "ambiguous replacement inverse: " + name)
                inverse = inverse.replace(after[name], original[name], 1)
    need(inverse == before, "complete source inverse failed: " + directory)
    return inverse


def extend_base(base):
    need(not sys.flags.optimize, "unoptimized Python is required")
    for relative in pins():
        pinned(relative)
    need(sha(base) == BASE885 and len(bodies(base)) == 885, "the exact complete 885-function source is required")
    source, stages = base, []
    for name, directory, wrapper_kernel in STEPS:
        before = source
        source = load(directory + "/project.py").apply_extension(before)
        inverse_step(before, source, directory, wrapper_kernel)
        stages.append((name, directory, wrapper_kernel, before, source))
    # Sqrt already belongs to 885. Verify its existing native bodies and the
    # exact direct-view functions instead of adding a second sqrt dispatcher.
    sqrt_contract = load("half_view_sqrt/project.py").contract()
    current, original = bodies(source), bodies(base)
    for name, digest in sqrt_contract["direct_view_functions"].items():
        need(sha(current.get(name, b"")) == digest, "direct Half sqrt dependency differs: " + name)
    for name in ("native_half_sqrt", "native_half_sqrt_word", "half_sqrt_previous_unary"):
        need(current[name] == original[name], "existing sqrt implementation changed: " + name)
    need(current.keys() == original.keys() | ADDED and len(current) == 898,
         "the complete 885 predecessor and thirteen new functions are required")
    need({name for name in original if original[name] != current[name]} == CHANGED,
         "unexpected predecessor function changed")
    inverse = source
    for _, directory, wrapper_kernel, before, after in reversed(stages):
        need(inverse == after, "reverse composition order differs")
        inverse = inverse_step(before, inverse, directory, wrapper_kernel)
    need(inverse == base, "complete 898-to-885 source inverse failed")
    return source, base, stages


def compose(parent):
    need(sha(parent) == PARENT, "the exact fixed858 source is required")
    return extend_base(load("native_integration/project.py").project(parent))


def from_half_scalar(source):
    return extend_base(load("native_integration/project.py").from_half_scalar(source))[0]


def from_half_rank2(source):
    return extend_base(load("native_integration/project.py").from_half_rank2(source))[0]


def from_sign_frac(source):
    return extend_base(load("native_integration/project.py").from_sign_frac(source))[0]


def project(parent):
    return compose(parent)[0]


def verify(parent, candidate):
    expected, base, stages = compose(parent)
    need(candidate == expected, "complete 898-function candidate differs")
    return {"schema": "heptatorch.native-view-integration-source.v1",
            "status": "SOURCE_CHECKED_NATIVE_NOT_RUN", "parent_sha256": sha(parent),
            "base885_sha256": sha(base), "source_sha256": sha(candidate), "functions": 898,
            "preserved_predecessor_functions": 885, "unchanged_predecessor_functions": 875,
            "changed_functions": sorted(CHANGED), "added_functions": sorted(ADDED),
            "stages": [{"name": name, "before_sha256": sha(before), "source_sha256": sha(after)}
                       for name, _, _, before, after in stages],
            "whole_source_inverse_verified": True, "existing_sqrt_bodies_unchanged": True,
            "original19_qualification_pending": True, "native_execution_performed": False,
            "canonical_credit": False, "full_pytorch_rewrite_complete": False}


def predecessor(parent, name):
    need(sha(parent) == PARENT, "exact fixed858 parent required")
    directory = "half_view_abs" if name == "abs" else "half_sigmoid"
    source = load(directory + "/project.py").predecessor(parent)
    if name == "activation":
        need(source == load("half_tanh/project.py").predecessor(parent),
             "the actual original activation predecessors must coincide")
        need(source == load("half_exp/project.py").predecessor(parent),
             "the actual original exp predecessor must coincide")
    return source


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expected-build", type=Path)
    parser.add_argument("--predecessor", choices=("abs", "activation"))
    args = parser.parse_args()
    need(not sys.flags.optimize, "assertions must remain enabled")
    parent = args.parent_source.read_bytes()
    if args.predecessor:
        source = predecessor(parent, args.predecessor)
        report = {"status": "SOURCE_CHECKED_NATIVE_NOT_RUN", "source_sha256": sha(source),
                  "functions": len(bodies(source)), "predecessor": args.predecessor}
    else:
        source = project(parent)
        report = verify(parent, source)
    args.output.mkdir(parents=True, exist_ok=False)
    if not args.predecessor:
        # The inherited nineteen suites continue to execute their exact old
        # predecessors. These stages are inputs, never replacement results.
        stages = load("native_integration/project.py").compose(parent)[1]
        (args.output / "stages").mkdir()
        for name, raw in stages.items():
            (args.output / "stages" / (name + ".hepta")).write_bytes(raw)
    aggregate = args.output / "aggregate.hepta"
    aggregate.write_bytes(source)
    (args.output / "projection.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    command = [sys.executable, "-I", "-S", "-B", str(RUNTIME / "partition.py"),
               "--runtime", str(aggregate), "--name", "native-half-view-integration",
               "--prefix", "halfviewintegrated", "--output", str(args.output / "source")]
    if args.expected_build:
        command += ["--expected-build", str(args.expected_build)]
    subprocess.run(command, check=True)
    print(json.dumps({key: report[key] for key in ("status", "source_sha256", "functions")}))


if __name__ == "__main__":
    main()
