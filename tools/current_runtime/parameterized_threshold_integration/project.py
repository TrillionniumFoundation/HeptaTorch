#!/usr/bin/env python3
"""Admit complete938 threshold while preserving every complete933 predecessor proof."""
import argparse
from functools import lru_cache
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
RUNTIME = HERE.parent
REPOSITORY = RUNTIME.parents[1]
FUNCTIONS = 938
PARENT = "6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
PARENT_PROJECT_SHA256 = "0e32f1e03e7ce4232691bbe126a37b0f443601d08a866b7640b86dd98f6c588b"
COMPONENT_PROJECT_SHA256 = "9545130ff11600b32ab0dd3a7fb12d5b559a59ca7f03dbbe38accc8283fe08e5"


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def module(path, name, digest=None):
    need(path.is_file() and not path.is_symlink(), "regular source module required")
    raw = path.read_bytes()
    if digest is not None:
        need(sha(raw) == digest, "the original source module identity changed")
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


@lru_cache(maxsize=1)
def parent_module():
    value = module(RUNTIME / "parameterized_leaky_relu_integration/project.py",
                   "threshold_original_repaired933", PARENT_PROJECT_SHA256)
    value.input_inventory()
    return value


@lru_cache(maxsize=1)
def component():
    return module(RUNTIME / "parameterized_threshold_f32/project.py",
                  "threshold_complete_component", COMPONENT_PROJECT_SHA256)


def new_inputs():
    result = {}
    for directory in (HERE, RUNTIME / "parameterized_threshold_f32"):
        need(directory.is_dir() and not directory.is_symlink(), "regular successor source directory required")
        for path in sorted(directory.iterdir()):
            if path.suffix in (".py", ".hepta", ".json"):
                need(path.is_file() and not path.is_symlink(), "regular successor source input required")
                result[str(path)] = sha(path.read_bytes())
    return result


def input_inventory():
    need(not sys.flags.optimize, "source predicates must remain enabled")
    result = dict(parent_module().input_inventory())
    # This explicitly verifies the component's fixed363-input predecessor
    # closure, rather than treating the dynamically collected parent as a pin.
    result.update({str(path): sha(raw) for path, raw in component().verify_inputs(REPOSITORY).items()})
    result.update(new_inputs())
    return result


def pins():
    result = dict(parent_module().pins())
    result.update({str(Path(path).relative_to(RUNTIME)): digest for path, digest in new_inputs().items()})
    return result


def pinned(relative):
    if relative.startswith(("parameterized_threshold_f32/", "parameterized_threshold_integration/")):
        expected = pins()
        need(relative in expected, "unregistered threshold successor source input")
        path = RUNTIME / relative
        need(path.is_file() and not path.is_symlink(), "regular threshold successor source input")
        raw = path.read_bytes()
        need(sha(raw) == expected[relative], "threshold successor source input changed")
        return raw
    return parent_module().pinned(relative)


def load(relative):
    return parent_module().load(relative)


def project(parent):
    need(sha(parent) == PARENT, "the exact fixed858 parent is required")
    return component().project(parent)


def owner_parent(parent):
    complete933 = parent_module().project(parent)
    need(sha(complete933) == component().PREDECESSOR, "the exact repaired933 source is required")
    unpatched = parent_module().component().project(parent)
    owner = parent_module().owner_fix()
    old = component().bodies(unpatched)[owner.FUNCTION]
    new = component().bodies(complete933)[owner.FUNCTION]
    need(sha(old) == owner.OLD_BODY and sha(new) == owner.NEW_BODY,
         "both exact historical owner-audit bodies required")
    candidate = component().apply_extension(complete933)
    need(candidate.count(new) == 1, "one actual repaired audit body in complete938 source")
    intermediate = candidate.replace(new, old, 1)
    proof = module(HERE / "owner_admission.py", "threshold_full938_owner_admission").verify(intermediate, candidate)
    need(proof["whole_source_inverse_verified"] and proof["functions"] == FUNCTIONS,
         "the actual938 pre-owner intermediate must retain the complete threshold source")
    return intermediate


def verify(parent, candidate):
    original = parent_module()
    complete933 = original.project(parent)
    inherited = original.verify(parent, complete933)
    need(inherited["functions"] == 933 and inherited["complete_source_inverse_chain_verified"],
         "the complete original32 source inverse chain is required")
    own = component().verify(parent, candidate)
    need(own["functions"] == FUNCTIONS and own["whole_source_inverse_verified"],
         "the complete938-to933 source inverse is required")
    owner_intermediate = owner_parent(parent)
    result = dict(inherited)
    result.update(own)
    result.update(schema="heptatorch.parameterized-threshold-integration-source.v1",
        inherited933_source_sha256=sha(complete933), inherited933_admission=inherited,
        threshold_component_admission=own, threshold_owner_parent_sha256=sha(owner_intermediate),
        complete_source_inverse_chain_verified=True, inherited32_numeric_qualification_transferred=False,
        canonical_credit=False, full_pytorch_rewrite_complete=False)
    return result


def from_half_scalar(source):
    return component().apply_extension(parent_module().from_half_scalar(source))


def from_half_rank2(source):
    return component().apply_extension(parent_module().from_half_rank2(source))


def from_sign_frac(source):
    return component().apply_extension(parent_module().from_sign_frac(source))


def predecessor(parent, name=None):
    return parent_module().predecessor(parent, name)


def unextended_bodies(source):
    return component().bodies(source)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expected-build", type=Path)
    parser.add_argument("--predecessor", choices=("base898", "abs", "activation"))
    args = parser.parse_args()
    parent = args.parent_source.read_bytes()
    if args.predecessor:
        source = predecessor(parent, None if args.predecessor == "base898" else args.predecessor)
        report = dict(status="SOURCE_CHECKED_NATIVE_NOT_RUN", source_sha256=sha(source),
                      functions=len(unextended_bodies(source)), native_execution_performed=False)
    else:
        source = project(parent)
        report = verify(parent, source)
    args.output.mkdir(parents=True, exist_ok=False)
    if not args.predecessor:
        stages = load("native_integration/project.py").compose(parent)[1]
        (args.output / "stages").mkdir()
        for name, raw in stages.items():
            (args.output / "stages" / (name + ".hepta")).write_bytes(raw)
    aggregate = args.output / "aggregate.hepta"
    aggregate.write_bytes(source)
    (args.output / "projection.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    command = [sys.executable, "-I", "-S", "-B", str(RUNTIME / "partition.py"),
        "--runtime", str(aggregate), "--name", "parameterized-threshold-integration",
        "--prefix", "thresholdintegration", "--output", str(args.output / "source")]
    if args.expected_build:
        command += ["--expected-build", str(args.expected_build)]
    subprocess.run(command, check=True)
    print(json.dumps({key: report[key] for key in ("status", "source_sha256", "functions")}))


if __name__ == "__main__":
    main()
