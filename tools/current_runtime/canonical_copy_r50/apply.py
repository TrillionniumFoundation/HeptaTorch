#!/usr/bin/env python3
"""Restore the canonical client's missing native copy_ and scalar add_ methods."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import sys

GROUPS = {"source82": 82, "client14": 14, "canonical-client14": 14}
TENSOR = "heptatorch/_tensor.py"
BINARY = "heptatorch/_functional_binary.py"
DONOR = {
    (TENSOR, "Tensor.copy_"): "a689d11f3d2111e1ce1978663fb0f5792132ad02aef6e3d5b939bc6073309c64",
    (TENSOR, "Tensor.add_"): "f43a54997c6b49b5effa83eb6b8d0f53ba23e463be3a6e0c8ae0328cb4e9ad73",
    (BINARY, "_alpha_binary"): "41bf23316e68f979e28b858318c34620d34a861c17a4f1a40f97589ce95e3f9a",
    (BINARY, "_alpha_options"): "bb981539d733f43ef66f2229bf401853a25a5e46980c81fadb8c90132df97e0a",
}
CANONICAL_ALPHA = "3a28853b1b3398342490d6ae607c253e0649784d1a8fadb71c91836e40c52cb5"
COMMON = {
    (TENSOR, "_flag"): "498d22fdb9387fc99e45d3c25e6e3b16780a20048871a384ca87ba0c97eba247",
    (BINARY, "_operands"): "41dad1e84c897faa4df6e7c883f3ea79c30dbf07c2a94b65b82db76007e58837",
}


def require(value, message):
    if not value:
        raise ValueError(message)


def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def read(path):
    require(path.is_file() and not any(p.is_symlink() for p in (path, *path.parents)),
            "regular input required: " + str(path))
    return path.read_bytes()


def definitions(raw):
    """Keep duplicate property getter/setter names distinct without rewriting AST."""
    tree, lines = ast.parse(raw), raw.splitlines(keepends=True)
    result = {}

    def scan(nodes, prefix=""):
        for node in nodes:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                name = prefix + node.name
                start = min([node.lineno] + [d.lineno for d in node.decorator_list]) - 1
                result.setdefault(name, []).append(b"".join(lines[start:node.end_lineno]))
            elif isinstance(node, ast.ClassDef):
                scan(node.body, prefix + node.name + ".")

    scan(tree.body)
    return tree, result


def one(defs, name):
    require(name in defs and len(defs[name]) == 1, "one definition required: " + name)
    return defs[name][0]


def transform(before):
    extracted, canonical = {}, {}
    for file in (TENSOR, BINARY):
        _, donor_defs = definitions(before["client14/" + file])
        _, canonical[file] = definitions(before["canonical-client14/" + file])
        for (owner, name), pin in DONOR.items():
            if owner == file:
                body = one(donor_defs, name)
                require(identity(body)["sha256"] == pin, "matching donor preimage: " + name)
                extracted[name] = body
        for (owner, name), pin in COMMON.items():
            if owner == file:
                require(identity(one(donor_defs, name))["sha256"] == pin
                        and identity(one(canonical[file], name))["sha256"] == pin,
                        "shared dependency preimage: " + name)
    require("Tensor.copy_" not in canonical[TENSOR] and "Tensor.add_" not in canonical[TENSOR],
            "canonical copy_ and add_ must be absent")
    require("_alpha_options" not in canonical[BINARY], "canonical alpha options must be absent")
    old_alpha = one(canonical[BINARY], "_alpha_binary")
    require(identity(old_alpha)["sha256"] == CANONICAL_ALPHA, "canonical alpha helper preimage")

    after = dict(before)
    tensor_path, binary_path = "canonical-client14/" + TENSOR, "canonical-client14/" + BINARY
    tensor = before[tensor_path]
    tree, _ = definitions(tensor)
    classes = [n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "Tensor"]
    require(len(classes) == 1, "one Tensor class")
    lines = tensor.splitlines(keepends=True)
    boundary = classes[0].end_lineno
    after[tensor_path] = (b"".join(lines[:boundary]) + b"\n"
                          + extracted["Tensor.add_"] + b"\n"
                          + extracted["Tensor.copy_"] + b"".join(lines[boundary:]))

    binary = before[binary_path]
    require(binary.count(old_alpha) == 1, "one original alpha helper body")
    binary = binary.replace(old_alpha,
                            extracted["_alpha_binary"] + b"\n\n" + extracted["_alpha_options"], 1)
    require(binary.count(b"import operator\n") == 1 and b"import struct\n" not in binary,
            "canonical imports preimage")
    after[binary_path] = binary.replace(b"import operator\n", b"import operator\nimport struct\n", 1)
    for file in (TENSOR, BINARY):
        raw = after["canonical-client14/" + file]
        compile(raw, file, "exec")
        _, updated = definitions(raw)
        for name, bodies in canonical[file].items():
            require(updated[name] == ([extracted[name]] if name == "_alpha_binary" else bodies),
                    "existing definition changed unexpectedly: " + name)
        additions = {"Tensor.copy_", "Tensor.add_"} if file == TENSOR else {"_alpha_options"}
        require(set(updated) == set(canonical[file]) | additions, "exact added definition set")
        for name in additions:
            require(one(updated, name) == extracted[name], "exact donor method/helper: " + name)
    changed = sorted(name for name in before if before[name] != after[name])
    require(changed == sorted([tensor_path, binary_path]), "only two canonical files change")
    return after, changed


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--assembly", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    require(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
            and not sys.flags.optimize, "run with -I -S -B and assertions enabled")
    base, output = args.assembly.absolute(), args.output.absolute()
    require(not output.exists() and base != output and base not in output.parents
            and output not in base.parents, "fresh output outside parent assembly required")
    require(not any(p.is_symlink() for p in (base, *base.parents, output, *output.parents)),
            "symlinked assembly paths refused")
    before = {}
    for group, count in GROUPS.items():
        paths = sorted(p for p in (base / group).rglob("*") if p.is_file())
        require(len(paths) == count, "complete assembly group: " + group)
        for path in paths:
            before[path.relative_to(base).as_posix()] = read(path)
    after, changed = transform(before)
    require(all(read(base / name) == raw for name, raw in before.items()), "parent inputs unchanged")
    output.mkdir(parents=True)
    for name, raw in after.items():
        path = output / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
        require(read(path) == raw, "candidate file readback")
    index = {"schema": "heptatorch.canonical-copy-r50.assembly.v1", "groups": GROUPS,
             "files": {name: identity(raw) for name, raw in after.items()}}
    report = {"schema": "heptatorch.canonical-copy-r50.patch.v1", "status": "PASS_SOURCE",
              "changed_files": changed, "source_files": len(after),
              "source82_unchanged": True, "matching_client14_unchanged": True,
              "canonical_unchanged_files": 12, "parent_inputs_unchanged": True,
              "added_methods": ["Tensor.copy_", "Tensor.add_"],
              "added_helpers": ["_alpha_options"], "replaced_helpers": ["_alpha_binary"],
              "added_imports": ["struct"],
              "before": {name: identity(before[name]) for name in changed},
              "after": {name: identity(after[name]) for name in changed},
              "donor_functions": {name: {"file": owner, "sha256": pin}
                                  for (owner, name), pin in DONOR.items()},
              "native_source_changed": False, "compiler_executed": False,
              "runtime_qualified": False, "full_pytorch_rewrite_complete": False}
    (output / "ASSEMBLY_INDEX.json").write_bytes(encode(index))
    (output / "PATCH_REPORT.json").write_bytes(encode(report))
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
