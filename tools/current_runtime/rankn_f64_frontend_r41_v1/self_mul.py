"""Derive the explicit self-multiply client from the pinned rank-N F64 client."""
import argparse
import ast
import copy
import hashlib
import json
import os
from pathlib import Path
import stat
import sys


BEFORE_TENSOR = {"bytes": 86486, "sha256": "2cde6ac0c9917b28d3f68f866444ad4b014d6e7575817a30716292863b47804d"}
AFTER_TENSOR = {"bytes": 86564, "sha256": "31e0ec11dd520c6c91bdeba07a8c425a7b44f449e2045447daf898832ed1a3a8"}
OVERLAY_FUNCTION = {"bytes": 541, "sha256": "bf6e495b0c092b91baf18a974dea287306b05809e9b0f5d244339fc793dc3d2b"}


def require(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def direct(path):
    require(path.is_absolute() and ".." not in path.parts, "absolute canonical paths")
    require(not any(part.is_symlink() for part in (path, *path.parents)), "no symbolic-link path")
    return path


def read(path):
    direct(path)
    require(stat.S_ISREG(path.stat().st_mode), "regular input file: " + str(path))
    return path.read_bytes()


def write(path, raw):
    direct(path)
    with path.open("xb") as stream:
        require(stream.write(raw) == len(raw), "complete output write")
        stream.flush()
        os.fsync(stream.fileno())
    require(read(path) == raw, "complete output readback")


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("ascii")


def read_client(directory, expected):
    direct(directory)
    require(directory.is_dir() and {path.name for path in directory.iterdir()} == set(expected),
            "exact complete thirteen-module client")
    result = {}
    for name, identity in sorted(expected.items()):
        require(Path(name).name == name and name.endswith(".py"), "plain module filename")
        raw = read(directory / name)
        require(pin(raw) == identity, "fixed module identity: " + name)
        ast.parse(raw, filename=name)
        result[name] = raw
    return result


def binary_ast(source):
    tree = copy.deepcopy(ast.parse(source))
    classes = [node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == "Tensor"]
    require(len(classes) == 1, "one Tensor class")
    methods = [node for node in classes[0].body if isinstance(node, ast.FunctionDef) and node.name == "_binary"]
    require(len(methods) == 1, "one Tensor._binary method")
    classes[0].body.remove(methods[0])
    return ast.dump(tree, include_attributes=False), ast.dump(methods[0], include_attributes=False)


def load_overlay(raw, path):
    tree = ast.parse(raw, filename=str(path))
    functions = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "frontend_overlay"]
    require(len(functions) == 1, "one selected frontend overlay function")
    text = ast.get_source_segment(raw.decode("utf-8"), functions[0]).encode("utf-8")
    require(pin(text) == OVERLAY_FUNCTION, "exact reviewed frontend overlay function")
    literals = {}
    for node in functions[0].body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            name = node.targets[0].id
            if name in ("old", "new"):
                require(name not in literals, "one old/new overlay literal")
                literals[name] = ast.literal_eval(node.value)
    require(set(literals) == {"old", "new"} and all(type(value) is bytes and value for value in literals.values()),
            "two exact byte replacement literals")
    namespace = {}
    exec(compile(ast.Module(body=functions, type_ignores=[]), str(path), "exec"), namespace)
    return namespace["frontend_overlay"], literals["old"], literals["new"]


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--basis", type=Path, required=True,
                        help="the exact existing rank-N F64 heptatorch module directory")
    parser.add_argument("--output", type=Path, required=True,
                        help="an absent parent directory for the explicitly derived client")
    parser.add_argument("--reverse", action="store_true")
    args = parser.parse_args()
    require(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
            "run unoptimized Python with -I -S -B")
    direct(args.basis)
    direct(args.output)
    require(not args.output.exists(), "new output directory")
    package = Path(__file__).resolve().parent
    paths = {"before_index": package / "after-index.json",
             "after_index": package / "self-mul-after-index.json",
             "overlay_source": package.parent / "rankn_f64_tracked_r41_v1/self_mul_patch.py",
             "runner": Path(__file__).resolve()}
    sources = {name: read(path) for name, path in paths.items()}
    before, after = json.loads(sources["before_index"]), json.loads(sources["after_index"])
    require(len(before) == len(after) == 13 and set(before) == set(after), "thirteen-module fixed indexes")
    require(before["_tensor.py"] == BEFORE_TENSOR and after["_tensor.py"] == AFTER_TENSOR,
            "reviewed input and output Tensor identities")
    require(all(before[name] == after[name] for name in before if name != "_tensor.py"),
            "the other twelve modules stay byte-identical")
    expected_input, expected_output = (after, before) if args.reverse else (before, after)
    inputs = read_client(args.basis, expected_input)
    overlay, old, new = load_overlay(sources["overlay_source"], paths["overlay_source"])
    source = inputs["_tensor.py"]
    if args.reverse:
        require(source.count(new) == 1, "one reverse binary result")
        tensor = source.replace(new, old, 1)
        require(overlay(tensor) == source, "complete reverse Tensor byte inverse")
    else:
        tensor = overlay(source)
        require(source.count(old) == tensor.count(new) == 1 and tensor == source.replace(old, new, 1),
                "only the selected binary result bytes change")
        require(tensor.replace(new, old, 1) == source, "complete forward Tensor byte inverse")
    untouched_before, method_before = binary_ast(source)
    untouched_after, method_after = binary_ast(tensor)
    require(untouched_before == untouched_after, "all other Tensor AST nodes stay identical")
    products = dict(inputs)
    products["_tensor.py"] = tensor
    require({name: pin(raw) for name, raw in products.items()} == expected_output, "fixed complete output client")
    require(read_client(args.basis, expected_input) == inputs, "source client remains unchanged")
    require(all(read(paths[name]) == raw for name, raw in sources.items()), "all derivation sources remain unchanged")
    args.output.mkdir(parents=True, exist_ok=False)
    client = args.output / "heptatorch"
    client.mkdir()
    for name, raw in sorted(products.items()):
        write(client / name, raw)
    require(read_client(client, expected_output) == products, "written complete client matches derived bytes")
    write(args.output / "client-index.json", encoded(expected_output))
    report = {"schema": "heptatorch.rankn-f64-self-mul-frontend.r41.v1", "status": "PASS",
              "direction": "reverse" if args.reverse else "forward",
              "input_modules": expected_input, "output_modules": expected_output,
              "sources": {name: {"path": str(paths[name]), **pin(raw)} for name, raw in sources.items()},
              "overlay_function": OVERLAY_FUNCTION,
              "proof": {"changed_method": "Tensor._binary", "complete_tensor_byte_inverse": True,
                        "other_tensor_ast_nodes_identical": True, "other_modules_identical": 12,
                        "before_method_ast": pin(method_before.encode("utf-8")),
                        "after_method_ast": pin(method_after.encode("utf-8"))},
              "native_execution_performed": False, "native_self_multiply_qualification_claimed": False,
              "live_bindings_changed": False, "default_runtime_promoted": False,
              "whole_pytorch_rewrite_complete": False}
    require(read_client(args.basis, expected_input) == inputs
            and all(read(paths[name]) == raw for name, raw in sources.items()),
            "all input bytes remain unchanged through publication")
    write(args.output / "frontend-self-mul-report.json", encoded(report))
    print(json.dumps({"status": "PASS", "direction": report["direction"], "modules": 13,
                      "changed_modules": 1, "native_execution_performed": False}), flush=True)


if __name__ == "__main__":
    main()
