#!/usr/bin/env python3
"""Compose complete Half log and F32 LeakyReLU sources over the exact view898."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
import types

HERE = Path(__file__).resolve().parent
RUNTIME = HERE.parent
REPOSITORY = RUNTIME.parents[1]
EXTERNAL_MANIFEST = "native_extension_integration/external-pins.json"
REQUIRED_RUNTIME_INPUTS = {
    EXTERNAL_MANIFEST, "opt_in_round_strided/project.py",
    "opt_in_round_strided/qualify.py", "opt_in_round_rne/observe.py",
    "opt_in_round_autograd/qualify.py",
}
REQUIRED_REPOSITORY_INPUTS = {
    "compatibility/pytorch-oracle-lock.json", "compatibility/upstream-lock.json",
    "tests/half_logical/__init__.py", "tests/half_logical/native.py",
    "tests/half_logical/reference.py", "tests/integer_tensor_review/wire/protocol.py",
    "tests/integer_tensor_review/wire/owner_client.py", "tests/pytorch_oracle.py",
    "tools/stack_budget/inspect_stack.py",
}
PARENT = "6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
BASE898 = "bfee021ec49bd3032845f04cf5d89176160e9c7b38904bb9520b1b2fbaedbc23"
CHANGED = {"unary", "partial_apply_node", "record_body", "gradient_direct",
           "to_original_incoming_describe", "dview_output_value"}
HALF_ADDED = {"half_log_previous_unary", "native_half_log", "native_half_log_word"}
LEAKY_ADDED = {"leaky_relu_previous_unary", "leaky_relu_previous_apply_node",
               "native_f32_leaky_relu", "native_f32_leaky_relu_word",
               "native_f32_leaky_relu_backward", "native_leaky_relu_vector_lane",
               "native_previous_dview_output_value", "native_nonoverlap_view_index"}
ADDED = HALF_ADDED | LEAKY_ADDED
FUNCTIONS = 898 + len(ADDED)
LEAKY_FUNCTIONS = 898 + len(LEAKY_ADDED)
LEAKY_STAGE = "leaky-relu" + str(LEAKY_FUNCTIONS)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(condition, message):
    if not condition:
        raise ValueError(message)


def relative_path(relative):
    need(isinstance(relative, str) and relative and "\\" not in relative,
         "canonical relative source input path required")
    parsed = PurePosixPath(relative)
    need(not parsed.is_absolute() and parsed.parts
         and not ({".", ".."} & set(parsed.parts)) and str(parsed) == relative,
         "invalid source input path")
    return parsed


def pin_map(raw):
    value = json.loads(raw)
    need(isinstance(value, dict) and value, "nonempty source input inventory required")
    for relative, digest in value.items():
        relative_path(relative)
        need(isinstance(digest, str) and re.fullmatch("[0-9a-f]{64}", digest),
             "invalid source input digest")
    return value


def read_bound(root, relative, expected=None):
    parsed = relative_path(relative)
    need(root.is_absolute() and root.is_dir() and not root.is_symlink()
         and root == root.resolve(), "canonical source input root required")
    path = root
    for part in parsed.parts:
        path = path / part
        need(not path.is_symlink(), "source input symlink rejected: " + relative)
    need(path.is_file() and path.resolve().is_relative_to(root),
         "regular source input inside its root required: " + relative)
    raw = path.read_bytes()
    if expected is not None:
        need(sha(raw) == expected, "native extension integration input changed: " + relative)
    return raw


def pins():
    value = pin_map(read_bound(HERE, "input-pins.json"))
    need(REQUIRED_RUNTIME_INPUTS <= value.keys(), "complete runtime loading closure required")
    return value


def pinned(relative):
    relative_path(relative)
    manifest = pins()
    need(relative in manifest, "unregistered native integration input: " + relative)
    return read_bound(RUNTIME, relative, manifest[relative])


def repository_pins():
    value = pin_map(pinned(EXTERNAL_MANIFEST))
    need(value.keys() == REQUIRED_REPOSITORY_INPUTS,
         "complete repository loading closure required")
    return value


def repository_pinned(relative):
    relative_path(relative)
    manifest = repository_pins()
    need(relative in manifest, "unregistered repository integration input: " + relative)
    return read_bound(REPOSITORY, relative, manifest[relative])


def input_inventory():
    """Validate both bounded namespaces and return absolute path -> expected SHA."""
    need(not sys.flags.optimize, "unoptimized Python is required")
    manifest = pins()
    external = repository_pins()
    result = {str(HERE / "input-pins.json"): sha(read_bound(HERE, "input-pins.json"))}
    for root, values in ((RUNTIME, manifest), (REPOSITORY, external)):
        for relative, digest in values.items():
            read_bound(root, relative, digest)
            path = str(root / relative)
            need(path not in result, "duplicate source input across namespaces")
            result[path] = digest
    return result


def check_inputs():
    input_inventory()


def load(relative):
    raw = pinned(relative)
    path = RUNTIME / relative
    module = types.ModuleType("native_extension_" + relative.replace("/", "_").replace(".", "_"))
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), module.__dict__)
    return module


def bodies(raw):
    result = {}
    for match in re.finditer(rb"(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)\(", raw):
        name = match[1].decode()
        need(name not in result, "duplicate HIA function: " + name)
        end = raw.find(b"\nend\n", match.start())
        need(end >= 0, "unterminated HIA function: " + name)
        result[name] = raw[match.start():end + 5]
    return result


def replace(raw, old, new, label):
    need(old and raw.count(old) == 1, "ambiguous source transition: " + label)
    return raw.replace(old, new, 1)


def rename(body, old, new):
    return replace(body, ("fn " + old + "(").encode(),
                   ("fn " + new + "(").encode(), "rename " + old)


def extend_base(base):
    """Combine two complete sibling projections with an explicit dispatcher edge.

    Both components retain their exact898-only admission. All arithmetic and
    graph bodies come byte for byte from their independent complete projections.
    The sole composition-specific body is the saved LeakyReLU dispatcher, which
    delegates to the already admitted Half-log dispatcher instead of old898.
    """
    check_inputs()
    need(sha(base) == BASE898 and len(bodies(base)) == 898,
         "the exact complete view898 predecessor is required")
    half_module = load("half_log/project.py")
    leaky_module = load("leaky_relu_f32/project.py")
    half = half_module.apply_extension(base)
    leaky = leaky_module.apply_extension(base)
    old, h, l = bodies(base), bodies(half), bodies(leaky)
    need(len(h) == 901 and h.keys() == old.keys() | HALF_ADDED,
         "the complete Half log901 projection is required")
    need(len(l) == LEAKY_FUNCTIONS and l.keys() == old.keys() | LEAKY_ADDED,
         "the complete F32 LeakyReLU906 projection is required")
    need({name for name in old if old[name] != h[name]} == {"unary"},
         "unexpected Half-log predecessor change")
    need({name for name in old if old[name] != l[name]} == CHANGED,
         "unexpected LeakyReLU predecessor change")

    half_suffix = pinned("half_log/unary.hepta") + pinned("half_log/log.hepta")
    leaky_suffix = b"".join(pinned("leaky_relu_f32/" + name)
                            for name in ("unary.hepta", "forward.hepta", "backward.hepta", "vector_lane.hepta",
                                         "nonoverlap_index.hepta", "output_value.hepta"))
    need(half.endswith(half_suffix) and leaky.endswith(leaky_suffix),
         "complete native component suffixes are required")
    saved_half = rename(old["unary"], "unary", "half_log_previous_unary")
    saved_leaky = rename(h["unary"], "unary", "leaky_relu_previous_unary")
    saved_apply = rename(old["partial_apply_node"], "partial_apply_node",
                         "leaky_relu_previous_apply_node")
    saved_view = rename(old["dview_output_value"], "dview_output_value",
                        "native_previous_dview_output_value")
    need(h["half_log_previous_unary"] == saved_half
         and l["leaky_relu_previous_apply_node"] == saved_apply
         and l["native_previous_dview_output_value"] == saved_view,
         "original fallback bodies differ")

    source = replace(half, h["unary"], saved_leaky, "Half-log fallback composition")
    changes = {"partial_apply_node": saved_apply, "dview_output_value": saved_view}
    changes.update({name: l[name] for name in CHANGED - {"unary", *changes}})
    for name, body in changes.items():
        source = replace(source, old[name], body, "LeakyReLU graph hook " + name)
    source += leaky_suffix
    current = bodies(source)
    need(len(current) == FUNCTIONS and current.keys() == old.keys() | ADDED,
         "all898 predecessor functions and eleven new functions are required")
    need({name for name in old if old[name] != current[name]} == CHANGED,
         "an unrelated predecessor body changed")
    need(current["leaky_relu_previous_unary"] == saved_leaky,
         "LeakyReLU must delegate to the complete Half-log dispatcher")
    for name in HALF_ADDED:
        need(current[name] == h[name], "Half-log kernel body changed: " + name)
    for name in (LEAKY_ADDED - {"leaky_relu_previous_unary"}) | CHANGED:
        need(current[name] == l[name], "LeakyReLU kernel or graph body changed: " + name)

    # Reverse the complete LeakyReLU addition and graph changes back to901.
    inverse_half = source[:-len(leaky_suffix)]
    inverse_half = replace(inverse_half, saved_leaky, h["unary"], "inverse saved Half-log dispatcher")
    for name, body in changes.items():
        inverse_half = replace(inverse_half, body, old[name], "inverse graph hook " + name)
    need(inverse_half == half, "complete909-to901 source inverse differs")
    inverse_base = replace(inverse_half[:-len(half_suffix)], saved_half, old["unary"],
                           "inverse Half-log original dispatcher")
    need(inverse_base == base, "complete909-to901-to898 source inverse differs")

    # Independently remove Half log from909 to recover the whole906 sibling,
    # including its original function ordering and dispatcher body bytes.
    composed_half_tail = replace(half_suffix, h["unary"], saved_leaky,
                                 "complete Half-log suffix composition")
    inverse_leaky = replace(source, composed_half_tail, b"", "inverse Half-log suffix")
    inverse_leaky = replace(inverse_leaky, saved_half, l["leaky_relu_previous_unary"],
                            "restore exact906 dispatcher")
    need(inverse_leaky == leaky, "complete909-to906 sibling inverse differs")
    check_inputs()
    stages = {"base898": base, "half-log901": half, LEAKY_STAGE: leaky}
    return source, base, stages


def base_source(parent):
    check_inputs()
    need(sha(parent) == PARENT, "the exact fixed858 parent is required")
    base = load("native_view_integration/project.py").project(parent)
    need(sha(base) == BASE898 and len(bodies(base)) == 898, "complete view898 source differs")
    check_inputs()
    return base


def compose(parent):
    return extend_base(base_source(parent))


def project(parent):
    return compose(parent)[0]


def from_half_scalar(source):
    return extend_base(load("native_view_integration/project.py").from_half_scalar(source))[0]


def from_half_rank2(source):
    return extend_base(load("native_view_integration/project.py").from_half_rank2(source))[0]


def from_sign_frac(source):
    return extend_base(load("native_view_integration/project.py").from_sign_frac(source))[0]


def predecessor(parent, name=None):
    """Keep the actual old abs/activation executables required by original suites."""
    if name is None:
        return base_source(parent)
    need(name in ("abs", "activation"), "unknown original predecessor")
    check_inputs()
    source = load("native_view_integration/project.py").predecessor(parent, name)
    check_inputs()
    return source


def verify(parent, candidate):
    expected, base, stages = compose(parent)
    need(candidate == expected, "complete909-function extension candidate differs")
    before, after = bodies(base), bodies(candidate)
    return {"schema": "heptatorch.native-extension-integration-source.v1",
            "status": "SOURCE_CHECKED_NATIVE_NOT_RUN", "parent_sha256": sha(parent),
            "base898_sha256": sha(base), "source_sha256": sha(candidate), "functions": FUNCTIONS,
            "preserved_predecessor_functions": 898, "unchanged_predecessor_functions": 898 - len(CHANGED),
            "changed_functions": sorted(CHANGED), "added_functions": sorted(ADDED),
            "stage_sha256": {name: sha(raw) for name, raw in stages.items()},
            "input_pins_sha256": sha((HERE / "input-pins.json").read_bytes()),
            "external_pins_sha256": sha(pinned(EXTERNAL_MANIFEST)),
            "repository_input_pin_count": len(repository_pins()),
            "input_pin_count": len(pins()), "whole_source_inverse_verified": True,
            "complete901_inverse_verified": True, "complete906_inverse_verified": True,
            "half_log_kernel_bodies_unchanged": True, "leaky_relu_kernel_bodies_unchanged": True,
            "original19_qualification_pending": True, "original27_qualification_pending": True,
            "native_execution_performed": False,
            "canonical_credit": False, "full_pytorch_rewrite_complete": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expected-build", type=Path)
    parser.add_argument("--predecessor", choices=("base898", "abs", "activation"))
    args = parser.parse_args()
    need(not sys.flags.optimize, "assertions must remain enabled")
    parent = args.parent_source.read_bytes()
    if args.predecessor:
        source = predecessor(parent, None if args.predecessor == "base898" else args.predecessor)
        report = {"status": "SOURCE_CHECKED_NATIVE_NOT_RUN", "source_sha256": sha(source),
                  "functions": len(bodies(source)), "predecessor": args.predecessor,
                  "native_execution_performed": False}
    else:
        source = project(parent)
        report = verify(parent, source)
    args.output.mkdir(parents=True, exist_ok=False)
    if not args.predecessor:
        # Original nineteen observers must rebuild these exact old stages;
        # extended images never replace their original refusal executions.
        inherited = load("native_integration/project.py").compose(parent)[1]
        (args.output / "stages").mkdir()
        for name, raw in inherited.items():
            (args.output / "stages" / (name + ".hepta")).write_bytes(raw)
    aggregate = args.output / "aggregate.hepta"
    aggregate.write_bytes(source)
    (args.output / "projection.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    command = [sys.executable, "-I", "-S", "-B", str(RUNTIME / "partition.py"),
               "--runtime", str(aggregate), "--name", "native-extension-integration",
               "--prefix", "nativeextensions", "--output", str(args.output / "source")]
    if args.expected_build:
        command += ["--expected-build", str(args.expected_build)]
    subprocess.run(command, check=True)
    print(json.dumps({key: report[key] for key in ("status", "source_sha256", "functions")}))


if __name__ == "__main__":
    main()
