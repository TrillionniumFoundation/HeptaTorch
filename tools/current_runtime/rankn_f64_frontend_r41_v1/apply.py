"""Build the source-matched rank-N F64 client without changing live bindings."""
import argparse
import ast
import copy
import hashlib
import json
from pathlib import Path
import stat


OLD = (
    "                from ._grad_mode import is_grad_enabled\n"
    "                no_grad_real = meta.dtype is float64 and not is_grad_enabled()\n"
    "                command = ((60025, 1, 1, handle, Payload(config), len(config))\n"
    "                           if (meta.dtype is float32 or no_grad_real) and meta.requires_grad\n"
    "                           else _rankn.alias_command(handle, config, meta.dtype))\n"
)
NEW = (
    "                command = ((60025, 1, 1, handle, Payload(config), len(config))\n"
    "                           if meta.dtype in (float32, float64) and meta.requires_grad\n"
    "                           else _rankn.alias_command(handle, config, meta.dtype))\n"
)


def pin(data):
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_client(path, expected):
    require(path.is_dir() and not path.is_symlink(), "client must be a regular directory")
    actual = {p.name for p in path.iterdir()}
    require(actual == set(expected), "client must contain exactly the thirteen pinned modules")
    data = {}
    for name, identity in sorted(expected.items()):
        file = path / name
        require(not file.is_symlink() and stat.S_ISREG(file.stat().st_mode),
                "client modules must be regular files: " + name)
        raw = file.read_bytes()
        require(pin(raw) == identity, "client input differs from fixed source: " + name)
        ast.parse(raw, filename=name)
        data[name] = raw
    return data


def other_tensor_nodes(source):
    tree = ast.parse(source)
    kept = copy.deepcopy(tree)
    targets = []
    for node in kept.body:
        if isinstance(node, ast.ClassDef) and node.name == "Tensor":
            for method in node.body:
                if isinstance(method, ast.FunctionDef) and method.name == "as_strided":
                    targets.append(method)
            node.body = [method for method in node.body if method not in targets]
    require(len(targets) == 1, "expected exactly one Tensor.as_strided definition")
    return ast.dump(kept, include_attributes=False), ast.dump(targets[0], include_attributes=False)


def derive(data, reverse=False):
    before, after = (NEW, OLD) if reverse else (OLD, NEW)
    source = data["_tensor.py"].decode("utf-8")
    require(source.count(before) == 1, "dispatch block must occur exactly once")
    result = source.replace(before, after, 1)
    require(result.count(after) == 1 and result.replace(after, before, 1) == source,
            "complete Tensor byte inverse failed")
    untouched_before, method_before = other_tensor_nodes(source)
    untouched_after, method_after = other_tensor_nodes(result)
    require(untouched_before == untouched_after, "an unrelated Tensor AST node changed")
    output = dict(data)
    output["_tensor.py"] = result.encode("utf-8")
    return output, {
        "changed_method": "Tensor.as_strided",
        "complete_tensor_byte_inverse": True,
        "other_tensor_ast_nodes_identical": True,
        "other_modules_identical": 12,
        "before_method_ast": pin(method_before.encode("utf-8")),
        "after_method_ast": pin(method_after.encode("utf-8")),
    }


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False, description=__doc__)
    parser.add_argument("--basis", type=Path, required=True,
                        help="the complete pinned heptatorch module directory")
    parser.add_argument("--output", type=Path, required=True,
                        help="an absent parent directory for heptatorch and its report")
    parser.add_argument("--reverse", action="store_true")
    args = parser.parse_args()
    package = Path(__file__).resolve().parent
    before = json.loads((package / "before-index.json").read_text())
    after = json.loads((package / "after-index.json").read_text())
    require(len(before) == len(after) == 13 and set(before) == set(after),
            "invalid thirteen-module package indexes")
    require(not args.output.exists() and not args.output.is_symlink(),
            "output must not already exist")
    expected_input, expected_output = (after, before) if args.reverse else (before, after)
    inputs = read_client(args.basis, expected_input)
    products, proof = derive(inputs, reverse=args.reverse)
    require({name: pin(raw) for name, raw in products.items()} == expected_output,
            "derived client differs from fixed output")
    require(read_client(args.basis, expected_input) == inputs,
            "input changed during frontend derivation")
    args.output.mkdir(parents=True, exist_ok=False)
    client = args.output / "heptatorch"
    client.mkdir()
    for name, raw in sorted(products.items()):
        with (client / name).open("xb") as stream:
            stream.write(raw)
    require(read_client(client, expected_output) == products,
            "written client differs from derived source")
    report = {
        "schema": "heptatorch.rankn-f64-frontend.r41.v1",
        "status": "PASS",
        "direction": "reverse" if args.reverse else "forward",
        "input_modules": expected_input,
        "output_modules": expected_output,
        "proof": proof,
        "native_execution_performed": False,
        "live_bindings_changed": False,
        "whole_pytorch_rewrite_complete": False,
    }
    (args.output / "frontend-report.json").write_text(
        json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({"status": "PASS", "modules": 13, "changed_modules": 1,
                      "direction": report["direction"]}, sort_keys=True))


if __name__ == "__main__":
    main()
