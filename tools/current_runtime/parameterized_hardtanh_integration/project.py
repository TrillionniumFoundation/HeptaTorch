#!/usr/bin/env python3
"""Admit parameterized Hardtanh to every complete inherited native matrix."""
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
FUNCTIONS = 927
PARENT_PROJECT_SHA256 = "1e14f8f9b223b8d2bff8bf8860054e2789ad6cd63a8c17488637389f24261fb0"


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
    path = RUNTIME / "clamp_activation_integration/project.py"
    need(path.is_file() and not path.is_symlink()
         and sha(path.read_bytes()) == PARENT_PROJECT_SHA256,
         "the complete original919 shared projector is required")
    value = module(path, "parameterized_original_clamp")
    value.input_inventory()
    return value


@lru_cache(maxsize=1)
def component():
    return module(RUNTIME / "parameterized_hardtanh_f32/project.py", "parameterized_complete_component")


PARENT = "6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"


def new_inputs():
    result = {}
    for directory in (HERE, RUNTIME / "parameterized_hardtanh_f32"):
        need(directory.is_dir() and not directory.is_symlink(), "regular component source root required")
        for path in sorted(directory.iterdir()):
            if path.suffix in (".py", ".hepta", ".json"):
                need(path.is_file() and not path.is_symlink(), "regular component source input required")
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
    if relative.startswith(("parameterized_hardtanh_f32/", "parameterized_hardtanh_integration/")):
        expected = pins()
        need(relative in expected, "unregistered clamp source input")
        path = RUNTIME / relative
        need(path.is_file() and not path.is_symlink(), "regular clamp source input required")
        raw = path.read_bytes()
        need(sha(raw) == expected[relative], "clamp source input changed")
        return raw
    return parent_module().pinned(relative)


def load(relative):
    return parent_module().load(relative)


def project(parent):
    need(sha(parent) == PARENT, "the exact fixed858 parent is required")
    return component().project(parent)


def verify(parent, candidate):
    result = component().verify(parent, candidate)
    need(result["functions"] == FUNCTIONS and result["whole_source_inverse_verified"],
         "the complete927-to919 source inverse is required")
    original = parent_module()
    old = original.project(parent)
    inherited = original.verify(parent, old)
    need(inherited["functions"] == 919 and inherited["whole_source_inverse_verified"],
         "the complete919-to909 source inverse is required")
    result.update(inherited919_source_sha256=sha(old),
                  inherited919_admission=inherited,
                  canonical_credit=False, full_pytorch_rewrite_complete=False)
    return result


def from_half_scalar(source):
    return component().apply_extension(parent_module().from_half_scalar(source))


def from_half_rank2(source):
    return component().apply_extension(parent_module().from_half_rank2(source))


def from_sign_frac(source):
    return component().apply_extension(parent_module().from_sign_frac(source))


def predecessor(parent, name=None):
    # Preserve the actual898/abs/activation predecessors required by the
    # original30 matrices. Their909 and the new919 parents are separately built.
    return parent_module().predecessor(parent, name)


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
                  "functions": len(parent_module().parent_module().bodies(source)), "native_execution_performed": False}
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
               "--runtime", str(aggregate), "--name", "parameterized-hardtanh-integration",
               "--prefix", "parameterizedintegration", "--output", str(args.output / "source")]
    if args.expected_build:
        command += ["--expected-build", str(args.expected_build)]
    subprocess.run(command, check=True)
    print(json.dumps({key: report[key] for key in ("status", "source_sha256", "functions")}))


if __name__ == "__main__":
    main()
