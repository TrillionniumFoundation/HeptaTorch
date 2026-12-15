#!/usr/bin/env python3
"""Reconstruct the whole2323 factory source, then add complete scoped Int32 fill policies."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
CURRENT = HERE.parent
BASE_SHA = "acb92e80f6bee6bb12fc43eece9b100d2c6e3bb5e6eeab16c2063edaacb0a8aa"
PATCH_SHA = "3b86779f15add46a00bce29b17c266de6e630c3c01aabbdf070d6e62dbe22860"
BASE_SOURCE = dict(bytes=7241163, sha256="37ec47312e22ef5880610862f0b0aba56877cdf8d171f1883dcfe27157bfeced")
FUNCTIONS = 2326


def need(ok, reason):
    if not ok:
        raise ValueError("Int32 complete mutable source: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(path, name, pin):
    raw = path.read_bytes()
    need(identity(raw)["sha256"] == pin, "entire pinned source producer")
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    need(path.read_bytes() == raw, "producer unchanged after import")
    return value, raw


def compose(parent):
    base_path = CURRENT / "rankn_triidx32_v1/compose.py"
    patch_path = CURRENT / "rankn_int32_fill_v1/patch.py"
    base, base_bytes = load(base_path, "int32_mutable_complete_original_source", BASE_SHA)
    patch, patch_bytes = load(patch_path, "int32_mutable_complete_fill_policy", PATCH_SHA)
    original, original_proof = base.compose(parent)
    need(identity(original) == BASE_SOURCE and original_proof["functions"] == 2323
         and original_proof["complete_parent_inverse"],
         "entire original2323 donor and every original2313 inverse reexecuted")
    source, mutation = patch.apply(original, 2323)
    need(mutation["complete_parent_inverse"] and mutation["parent"] == BASE_SOURCE
         and mutation["source"] == identity(source) and mutation["functions"] == FUNCTIONS
         and mutation["changed_functions"] == ["rankn_fill_tensor"]
         and mutation["added_functions"] == list(patch.ADDED),
         "whole scoped fill inverse binds the complete reconstructed factory")
    inputs = dict(original_proof["inputs"])
    for path, fact in mutation["inputs"].items():
        need(path not in inputs or inputs[path] == fact, "all repeated complete source inputs")
        inputs[path] = fact
    for path, raw in ((base_path, base_bytes), (patch_path, patch_bytes),
                      (Path(__file__).resolve(), Path(__file__).read_bytes())):
        need(path.read_bytes() == raw, "source producer unchanged")
        inputs[str(path.resolve())] = identity(raw)
    for path, fact in inputs.items():
        need(identity(patch.read(path)) == fact, "every complete ancestry and current producer unchanged")
    report = dict(original_proof)
    changed = sorted(set(original_proof["changed_parent_functions"]) | {"rankn_fill_tensor"})
    report.update(schema="heptatorch.triidx32-fill.source.v1",
        source=identity(source), source_sha256=identity(source)["sha256"], functions=FUNCTIONS,
        changed_parent_functions=changed,
        unchanged_parent_functions=original_proof["parent_functions"]-len(changed),
        added_functions=[*original_proof["added_functions"], *patch.ADDED],
        complete_parent_inverse=True, complete_original2323_reconstruction=True,
        complete_original2323_source=BASE_SOURCE, complete_original2323_admission=original_proof,
        complete_scoped_fill_inverse=mutation,
        scoped_Int32_fill_admission=True, all_global_view_policies_unchanged=True,
        inputs=inputs, native_executed=False, runtime_qualified=False,
        full_pytorch_rewrite_complete=False)
    return source, report


def main():
    need(__debug__, "complete source assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source, report = compose(args.parent)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    need((args.output / "aggregate.hepta").read_bytes() == source, "whole emitted HIA readback")
    print(json.dumps({key: report[key] for key in ("status", "functions", "source_sha256",
                                                  "complete_parent_inverse")}))


if __name__ == "__main__":
    main()
