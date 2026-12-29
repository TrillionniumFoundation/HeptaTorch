#!/usr/bin/env python3
"""Assemble both R53 optimizer clients over the exact R51 native source.

The canonical interface gains the matching client's Adam and AdamW objects.
Both interfaces retain the R52 SGD and R53 Adam gradient ownership repairs.
Parameter and optimizer-state arithmetic remains in the HIA image.
"""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path

REPOSITORY = Path(__file__).resolve().parents[3]
CANONICAL = "canonical-client14/heptatorch/optim.py"
MATCHING = "client14/heptatorch/optim.py"
ADAM_START = "\nfrom collections import defaultdict\n"


def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def load_module(name, relative):
    spec = importlib.util.spec_from_file_location(name, REPOSITORY / relative)
    if spec is None or spec.loader is None:
        raise ValueError("unable to load optimizer composition module")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def class_ast(source, name):
    classes = [node for node in ast.parse(source).body
               if isinstance(node, ast.ClassDef) and node.name == name]
    if len(classes) != 1:
        raise ValueError("expected exactly one " + name + " class")
    return ast.dump(classes[0], include_attributes=False)


def canonical_adam(canonical, matching):
    """Add the complete native Adam implementation without changing SGD."""
    if canonical.count("from ._native import ProtocolError\n") != 1:
        raise ValueError("unexpected canonical native imports")
    if ADAM_START in canonical or matching.count(ADAM_START) != 1:
        raise ValueError("unexpected optimizer class composition")
    before_sgd = class_ast(canonical, "SGD")
    tail = matching[matching.index(ADAM_START):]
    result = canonical.replace(
        "from ._native import ProtocolError\n",
        "from ._native import Payload, ProtocolError, Response\n",
    ) + tail
    if class_ast(result, "SGD") != before_sgd:
        raise ValueError("canonical SGD changed during Adam composition")
    for name in ("Adam", "AdamW"):
        if class_ast(result, name) != class_ast(matching, name):
            raise ValueError("canonical and matching " + name + " bodies differ")
    compile(result, "heptatorch/optim.py", "exec")
    return result


def read_source(base, index):
    payloads = {}
    for relative, pin in index["files"].items():
        path = base / relative
        if any(item.is_symlink() for item in (path, *path.parents)):
            raise ValueError("symlinked source path refused: " + relative)
        raw = path.read_bytes()
        if identity(raw) != pin:
            raise ValueError("original R51 source identity mismatch: " + relative)
        payloads[relative] = raw
    if len(payloads) != 110:
        raise ValueError("complete original 110-file source assembly required")
    return payloads


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--base-assembly", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    base = args.base_assembly.absolute()
    output = args.output.absolute()
    if (output.exists() or output == base or base in output.parents
            or any(item.is_symlink() for item in (output, *output.parents))):
        raise ValueError("output must be fresh, outside the source, without symlinks")
    index_raw = (REPOSITORY / "runtime/retained_cast_r51/SOURCE_INDEX.json").read_bytes()
    index = json.loads(index_raw)
    original = read_source(base, index)
    sgd = load_module("r53_canonical_sgd", "tools/current_runtime/sgd_lifecycle_r52_v1/apply.py")
    adam = load_module("r53_canonical_adam", "tools/current_runtime/adam_gradient_lifecycle_r53_v1/apply.py")
    canonical = sgd.transform(original[CANONICAL].decode("utf-8"))
    matching = adam.transform(sgd.transform(original[MATCHING].decode("utf-8")))
    successor = dict(original)
    successor[MATCHING] = matching.encode("utf-8")
    successor[CANONICAL] = canonical_adam(canonical, matching).encode("utf-8")
    changed = sorted(name for name in original if original[name] != successor[name])
    if changed != sorted((CANONICAL, MATCHING)):
        raise ValueError("only the two optimizer modules may change")
    for name in (CANONICAL, MATCHING):
        compile(successor[name], name, "exec")
    if read_source(base, index) != original:
        raise ValueError("base source changed during composition")
    output.mkdir(parents=True, exist_ok=False)
    for relative, raw in successor.items():
        target = output / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
    if any((output / name).read_bytes() != raw for name, raw in successor.items()):
        raise RuntimeError("optimizer assembly readback mismatch")
    report = {
        "schema": "heptatorch.canonical-adam-client.r53.v1",
        "status": "PASS_SOURCE_ASSEMBLY", "base_index": identity(index_raw),
        "source": str(base), "output": str(output),
        "files": {name: identity(raw) for name, raw in successor.items()},
        "changed_files": changed,
        "before": {name: identity(original[name]) for name in changed},
        "native_source_files_unchanged": 82, "unmodified_client_files": 26,
        "canonical_sgd_body_preserved_after_r52": True,
        "adam_class_bodies_identical_between_clients": True,
        "native_image": index["native"], "native_image_changed": False,
        "source_unchanged": True, "runtime_qualified": False,
        "full_optimizer_contract_qualified": False,
        "whole_pytorch_rewrite_complete": False,
    }
    (output / "COMPOSITION.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": report["status"], "changed_files": changed,
                      "report": str(output / "COMPOSITION.json")}, sort_keys=True))


if __name__ == "__main__":
    main()
