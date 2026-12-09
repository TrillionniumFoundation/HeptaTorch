#!/usr/bin/env python3
"""Run unchanged recovered ELU numerical/resource predicates on actual1009."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
REPOSITORY = HERE.parents[2]
DERIVATION = HERE / "elu-derivation.json"


def need(value, message):
    if not value:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path, expected=None):
    path = Path(path).resolve(strict=True)
    need(path.is_file() and path.stat().st_nlink == 1, "ordinary complete wrapper dependency")
    raw = path.read_bytes()
    need(expected is None or sha(raw) == expected, "wrapper dependency SHA: " + str(path))
    return raw


def load(path, role, expected):
    raw = read(path, expected)
    spec = importlib.util.spec_from_file_location("canonical1009_elu_" + role, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def run(args):
    need(__debug__ and not sys.flags.optimize and sys.flags.isolated and sys.flags.dont_write_bytecode,
         "isolated unoptimized actual ELU qualification")
    sys.pycache_prefix = str(args.output.absolute() / "NO_BYTECODE_CACHE")
    need(not Path(sys.pycache_prefix).exists(), "fresh no-bytecode-cache prefix")
    derivation = json.loads(read(DERIVATION))
    need(derivation["schema"] == "heptatorch.canonical1009-activations.elu-derivation.v1"
         and derivation["numeric_predicates_modified"] is False
         and derivation["numerical_qualification_transferred"] is False,
         "exact source-admission-only ELU adaptation")
    fixed = {}
    for relative, digest in derivation["repository_inputs"].items():
        path = REPOSITORY / relative
        need(path.resolve(strict=True) == path and ".." not in Path(relative).parts and not Path(relative).is_absolute(),
             "fixed repository-relative wrapper dependency")
        fixed[path] = read(path, digest)
    project_path = HERE / "project.py"
    p = load(project_path, "source", derivation["repository_inputs"][project_path.relative_to(REPOSITORY).as_posix()])
    component = HERE.parent / "parameterized_elu_layout_f32"
    qualifier_path = component / ("qualify_backward_resource.py" if args.backward_resource else "qualify.py")
    q = load(qualifier_path, "resource" if args.backward_resource else "numerical",
             derivation["repository_inputs"][qualifier_path.relative_to(REPOSITORY).as_posix()])

    def source_admission(original994, actual):
        bound = {}
        def bind(path, expected=None):
            path = Path(path).resolve(strict=True)
            raw = p.read(path, expected)
            need(path not in bound or bound[path] == raw, "consistent complete bound source input")
            bound[path] = raw
            return raw
        for path, raw in fixed.items():
            need(bind(path, sha(raw)) == raw, "wrapper dependency bytes unchanged")
        bind(Path(__file__).resolve())
        bind(DERIVATION)
        canonical800, proof = p.verify_source(actual, bind)
        elu = p.component("elu")
        original = elu.original().apply_extension(p.recover972(actual))
        need(original994 == original and sha(original994) == elu.PARENT,
             "the actual1009 source reconstructs the supplied entire immutable994 ELU ancestor")
        need(proof["whole_actual_to_original800_source_chain_verified"] is True
             and proof["canonical800_source_sha256"] == sha(canonical800)
             and proof["whole_source_inverse_verified"] is True
             and proof["numerical_qualification_transferred"] is False,
             "complete actual1009-to800 inverse and no transferred numerical qualification")
        for path, raw in bound.items():
            need(p.read(path, sha(raw)) == raw, "all callback dependency bytes survive full inverse")
        proof = dict(proof, original994_sha256=sha(original994),
                     original994_reconstructed_from_actual1009=True,
                     source_inputs={str(path): sha(raw) for path, raw in sorted(bound.items())},
                     elu_wrapper_derivation_sha256=sha(read(DERIVATION)))
        return proof

    result = q.run(args, source_admission=source_admission)
    need(all(read(path, sha(raw)) == raw for path, raw in fixed.items()),
         "all pinned wrapper dependencies unchanged after actual qualification")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", required=True, type=Path)
    parser.add_argument("--second-build", required=True, type=Path)
    parser.add_argument("--original-source", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--backward-resource", action="store_true")
    run(parser.parse_args())


if __name__ == "__main__":
    main()
