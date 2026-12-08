#!/usr/bin/env python3
"""Admit LeakyReLU, view-gradient reduction and Half ownership to all inherited matrices."""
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
FUNCTIONS = 933
PARENT_PROJECT_SHA256 = "c5cbcac0c442ba7f4a2e8128c5f7626e13839cc725dd0fbb1d7d99214ba9958f"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def module(path, name):
    need(path.is_file() and not path.is_symlink(), "regular source module required")
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


@lru_cache(maxsize=1)
def parent_module():
    path = RUNTIME / "parameterized_hardtanh_integration/project.py"
    need(path.is_file() and not path.is_symlink()
         and sha(path.read_bytes()) == PARENT_PROJECT_SHA256,
         "the complete original927 shared projector is required")
    value = module(path, "leaky_original_parameterized_hardtanh")
    value.input_inventory()
    return value


@lru_cache(maxsize=1)
def component():
    return module(RUNTIME / "parameterized_leaky_relu_f32/project.py", "leaky_complete_component")


@lru_cache(maxsize=1)
def owner_fix():
    return module(RUNTIME / "half_view_owner_audit/geometry_v2/project.py", "full32_half_owner_fix")


@lru_cache(maxsize=1)
def view_gradient_fix():
    return module(RUNTIME / "strided_view_grad_accumulation/project.py", "full32_view_gradient_fix")


PARENT = "6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"


def new_inputs():
    result = {}
    for directory in (HERE, RUNTIME / "parameterized_leaky_relu_f32",
                      RUNTIME / "strided_view_grad_accumulation",
                      RUNTIME / "half_view_owner_audit",
                      RUNTIME / "half_view_owner_audit/geometry_v2"):
        need(directory.is_dir() and not directory.is_symlink(), "regular component source root required")
        for path in sorted(directory.iterdir()):
            if path.suffix in (".py", ".hepta", ".json"):
                need(path.is_file() and not path.is_symlink(), "regular component source input required")
                result[str(path)] = sha(path.read_bytes())

    path = RUNTIME / "parameterized_leaky_relu_f32/broadcast_phase/qualify.py"
    need(path.is_file() and not path.is_symlink(), "regular required broadcast witness input")
    result[str(path)] = sha(path.read_bytes())
    return result


def input_inventory():
    need(not sys.flags.optimize, "assertions must remain enabled")
    result = parent_module().input_inventory()
    result.update(new_inputs())
    return result


def pins():
    result = parent_module().pins()
    result.update({str(Path(path).relative_to(RUNTIME)): digest for path, digest in new_inputs().items()})
    return result


def pinned(relative):
    # All inherited observer bytes retain their original, fixed source pins.
    if relative.startswith(("parameterized_leaky_relu_f32/", "parameterized_leaky_relu_integration/",
                            "half_view_owner_audit/", "strided_view_grad_accumulation/")):
        expected = pins()
        need(relative in expected, "unregistered successor source input")
        path = RUNTIME / relative
        need(path.is_file() and not path.is_symlink(), "regular successor source input required")
        raw = path.read_bytes()
        need(sha(raw) == expected[relative], "successor source input changed")
        return raw
    return parent_module().pinned(relative)


def load(relative):
    return parent_module().load(relative)


def project(parent):
    need(sha(parent) == PARENT, "the exact fixed858 parent is required")
    return owner_fix().apply_extension(view_gradient_fix().apply_extension(component().project(parent)))


def verify(parent, candidate):
    unpatched = component().project(parent)
    leaky = component().verify(parent, unpatched)
    need(leaky["functions"] == FUNCTIONS and leaky["whole_source_inverse_verified"],
         "the complete933-to927 LeakyReLU source inverse is required")
    gradient_source = view_gradient_fix().apply_extension(unpatched)
    gradient = view_gradient_fix().verify(unpatched, gradient_source)
    need(gradient["functions"] == FUNCTIONS and gradient["whole_source_inverse_verified"]
         and gradient["changed_functions"] == sorted(view_gradient_fix().CHANGED)
         and gradient["added_functions"] == []
         and gradient["public_sum_and_shared_add_helpers_byte_unchanged"] is True,
         "the complete isolated view-gradient reduction repair is required")
    repair = owner_fix().verify(gradient_source, candidate)
    need(repair["functions"] == FUNCTIONS and repair["whole_source_inverse_verified"]
         and repair["changed_functions"] == ["half_dtype_audit"]
         and repair["added_functions"] == [],
         "the exact one-function Half/BF16 owner repair is required")
    original = parent_module()
    old = original.project(parent)
    inherited = original.verify(parent, old)
    need(inherited["functions"] == 927 and inherited["whole_source_inverse_verified"],
         "the complete927-to919 source inverse is required")
    result = dict(leaky)
    result.update(schema="heptatorch.parameterized-leaky-relu-integration-source.v1",
                  source_sha256=sha(candidate),
                  unpatched933_source_sha256=sha(unpatched),
                  gradient_fixed_source_sha256=sha(gradient_source),
                  inherited927_source_sha256=sha(old),
                  parameterized_leaky_admission=leaky,
                  strided_view_gradient_admission=gradient,
                  half_view_owner_admission=repair,
                  inherited927_admission=inherited,
                  complete_source_inverse_chain_verified=True,
                  canonical_credit=False, full_pytorch_rewrite_complete=False)
    return result


def from_half_scalar(source):
    return owner_fix().apply_extension(view_gradient_fix().apply_extension(component().apply_extension(parent_module().from_half_scalar(source))))


def from_half_rank2(source):
    return owner_fix().apply_extension(view_gradient_fix().apply_extension(component().apply_extension(parent_module().from_half_rank2(source))))


def from_sign_frac(source):
    return owner_fix().apply_extension(view_gradient_fix().apply_extension(component().apply_extension(parent_module().from_sign_frac(source))))


def predecessor(parent, name=None):
    # Preserve the actual898/abs/activation predecessors required by the
    # original31 matrices. Their909, 919 and new927 parents are separately built.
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
        report = {"status": "SOURCE_CHECKED_NATIVE_NOT_RUN", "source_sha256": sha(source),
                  "functions": len(unextended_bodies(source)), "native_execution_performed": False}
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
    (args.output / "projection.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    command = [sys.executable, "-I", "-S", "-B", str(RUNTIME / "partition.py"),
               "--runtime", str(aggregate), "--name", "parameterized-leaky-relu-integration",
               "--prefix", "leakyintegration", "--output", str(args.output / "source")]
    if args.expected_build:
        command += ["--expected-build", str(args.expected_build)]
    subprocess.run(command, check=True)
    print(json.dumps({key: report[key] for key in ("status", "source_sha256", "functions")}))


if __name__ == "__main__":
    main()
