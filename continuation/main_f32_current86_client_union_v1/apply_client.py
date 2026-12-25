#!/usr/bin/env python3
"""Compose the complete main/current86 public client without changing HIA.

This producer rereads the exact frozen source82 composition, keeps its entire
source tree, materializes one complete merged client14, and compiles/imports
that Python source. It does not execute Tensor numerical operations.
"""
import argparse
import ast
import hashlib
import importlib.util
import inspect
import os
from pathlib import Path
import stat
import sys
import types

PARENT = {"path":"continuation/main_f32_current86_source_union_v1/apply_source.py","blob_sha":"07feb5757ad443c497bc509b30634f490b1c97ec","bytes":18853,"sha256":"605f098e242b4bee88802e9db4c84d3741ee85d3d9e26059ab8067921edecefa"}
PARENT_INPUT = {"path":"continuation/main_f32_current86_source_union_v1/input.json","blob_sha":"3570f6e4a4577d31395a2f18e6134b565acba7cf","bytes":68745,"sha256":"d78213d6d51b5302c7da56ce0d2c43fe19ce5b29c0e6670b5d77feabce3a3c81"}
PROFILE = "main-f32-current86-public-source-v1"
SCHEMA = "heptatorch.main-f32-current86-client-union.input.v1"
PREFIX = "continuation/main_f32_current86_client_union_v1"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return {"blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode()
                                    + b"\0" + raw).hexdigest(),
            "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def initial_read(path, pin):
    require(not path.is_symlink() and path.is_file(), "regular initial file")
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        raw = stream.read()
        after = os.fstat(stream.fileno())
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size",
              "st_mtime_ns", "st_ctime_ns")
    require(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
            and all(getattr(before, k) == getattr(after, k)
                    == getattr(path.lstat(), k) for k in fields),
            "initial complete file remained fixed")
    require(identity(raw) == {k: pin[k] for k in ("blob_sha", "bytes", "sha256")},
            "complete fixed initial program identity")
    return raw


def module(raw, path, name):
    value = types.ModuleType(name)
    value.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), value.__dict__)
    return value


def parent_bind(repository):
    path = repository / PARENT["path"]
    U = module(initial_read(path, PARENT), path, "main_f32_client_parent_source")
    root, R, UI, upin = U.bind(
        repository, repository / PARENT_INPUT["path"], PARENT_INPUT["sha256"])
    return root, U, R, UI, upin


def bind(repository, input_path, input_sha256):
    repository = Path(repository).resolve(strict=True)
    root, U, R, UI, upin = parent_bind(repository)
    path = Path(input_path).resolve(strict=True)
    require(path == R.relative(root, PREFIX + "/input.json"),
            "fixed client composition input path")
    raw, input_fact = R.complete(path)
    require(identity(raw)["sha256"] == input_sha256, "complete client input SHA")
    I = R.decode(raw)
    require(I["schema"] == SCHEMA and I["profile"] == PROFILE,
            "fixed independent public SOURCE profile")
    require(R.same(I["parent_program"], PARENT)
            and R.same(I["parent_input"], PARENT_INPUT),
            "unchanged complete HIA source producer")
    program_path = R.relative(root, I["program"]["path"])
    R.complete(program_path, I["program"])
    require(program_path.resolve(strict=True) == Path(__file__).resolve(strict=True),
            "executing fixed complete public composition program")
    paths = [p["path"] for p in I["files"]]
    require(len(paths) == len(set(paths)) == I["file_count"]
            and sum(p["bytes"] for p in I["files"]) == I["full_file_bytes"],
            "complete declared client runtime census")
    for pin in I["files"]:
        R.complete(R.relative(root, pin["path"]), pin)
    return root, U, R, UI, upin, I, input_fact


def fixed(root, R, pin, facts):
    raw, fact = R.complete(R.relative(root, pin["path"]), pin)
    facts[pin["path"]] = fact
    return raw


def definitions(raw):
    text = raw.decode("utf-8")
    lines = text.splitlines(keepends=True)
    result, counts, classes = {}, {}, []
    tree = ast.parse(text)
    def walk(node, scope):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            base = ".".join(scope + [node.name])
            counts[base] = counts.get(base, 0) + 1
            name = base if counts[base] == 1 else base + "#" + str(counts[base])
            start = min([node.lineno] + [d.lineno for d in node.decorator_list])
            body = "".join(lines[start - 1:node.end_lineno]).encode()
            if isinstance(node, ast.ClassDef):
                classes.append(name)
            else:
                require(name not in result, "unique complete function source")
                result[name] = body
            scope = scope + [node.name]
        for child in ast.iter_child_nodes(node):
            walk(child, scope)
    walk(tree, [])
    return result, classes


def preserved_definitions(main, current, after):
    main_changed = {
        "heptatorch/_rankn.py": ["metadata"],
        "heptatorch/_tensor.py": [
            "Tensor.backward", "Tensor._binary", "Tensor.__neg__",
            "Tensor.abs", "Tensor.clone", "Tensor.__bool__"],
    }
    current_changed = {
        "heptatorch/_functional.py": [
            "hardswish", "mish", "_normalization_f32"],
        "heptatorch/_tensor.py": [
            "Tensor._saved_failure_message", "Tensor.backward"],
        "heptatorch/nn.py": [
            "Module._load_from_state_dict", "Module.load_state_dict",
            "Module.load_state_dict.load", "Hardswish.extra_repr"],
    }
    records = []
    for name in sorted(after):
        A, ac = definitions(main[name])
        B, bc = definitions(current[name])
        Q, qc = definitions(after[name])
        require(set(Q) == set(A) | set(B)
                and set(qc) == set(ac) | set(bc),
                "complete function/class union without loss: " + name)
        am = sorted(n for n in A if A[n] != Q[n])
        bm = sorted(n for n in B if B[n] != Q[n])
        require(am == sorted(main_changed.get(name, []))
                and bm == sorted(current_changed.get(name, [])),
                "exact declared complete function resolutions: " + name)
        records.append({"path": name, "main_functions": len(A),
                        "current86_functions": len(B), "after_functions": len(Q),
                        "main_changed": am, "current86_changed": bm,
                        "main_preserved": len(A) - len(am),
                        "current86_preserved": len(B) - len(bm)})
    return records


def construct(root, U, R, UI, upin, I, recovery_output, source_output):
    parent = U.read_source(root, R, UI, upin, recovery_output, source_output)
    require(parent["status"] == "PASS_COMPLETE_STOPPED_SOURCE_COMPOSITION_READBACK"
            and parent["public_client_merge_complete"] is False,
            "complete unchanged HIA parent source readback")
    facts = {}
    D = R.decode(fixed(root, R, I["derivation"], facts))
    require(D["profile"] == PROFILE and D["source_bytes_unchanged"] is True
            and R.same(D["parent_source_program"], PARENT)
            and R.same(D["parent_source_input"], PARENT_INPUT),
            "fixed separate client derivation with unchanged HIA source")
    SD = R.decode(fixed(root, R, UI["derivation"], facts))
    require(R.same(SD["after_runtime"], D["source_runtime"])
            and SD["after_counts"]["functions"] == 4393,
            "exact4393 parent aggregate remains unchanged")
    source = {}
    for name, pin in SD["source82_after"].items():
        raw, _ = R.complete(R.relative(source_output / "source82", name))
        require(R.same(identity(raw), pin), "complete unchanged parent source82")
        source[name] = raw
    require(len(source) == 82, "exact parent82 population")
    main, current = {}, {}
    for label, expected, output in (
            ("main-client14", D["main_client14"], main),
            ("current86-client14", D["current86_client14"], current)):
        require(len(expected) == 14, "complete parent14 domain")
        for name, pin in expected.items():
            raw, _ = R.complete(R.relative(source_output / label, name))
            require(R.same(identity(raw), pin), "whole fixed parent client: " + label)
            output[name] = raw
    require(set(main) == set(current) == set(D["after_client14"])
            == set(D["selection"]), "exact complete14 paths")
    after = {}
    for name, side in D["selection"].items():
        require(side in ("main", "current", "merged_main_plus_current"),
                "declared complete client source")
        if side == "merged_main_plus_current":
            require(name == "heptatorch/_tensor.py", "only Tensor has literal composition")
            raw = main[name]
            operations = D["tensor"]["operations"]
            require(len(operations) == 11, "exact11 whole client literal routes")
            for op in operations:
                before, following = op["before"].encode(), op["after"].encode()
                require(type(op["count"]) is int and op["count"] == 1
                        and before and following and before != following
                        and raw.count(before) == 1,
                        "exact complete client before literal")
                result = raw.replace(before, following, 1)
                require(result.count(following) == 1
                        and result.replace(following, before, 1) == raw,
                        "complete client local inverse")
                raw = result
            inverse = raw
            for op in reversed(operations):
                before, following = op["before"].encode(), op["after"].encode()
                require(inverse.count(following) == 1, "unique full inverse literal")
                inverse = inverse.replace(following, before, 1)
            require(inverse == main[name], "whole merged Tensor inverse equals main")
        else:
            raw = (main if side == "main" else current)[name]
        require(R.same(identity(raw), D["after_client14"][name]),
                "complete merged client identity")
        after[name] = raw
    require(len(D["after_files"]) == 14
            and {p["name"] for p in D["after_files"]} == set(after),
            "complete published after14 roster")
    for row in D["after_files"]:
        require(fixed(root, R, row["pin"], facts) == after[row["name"]],
                "whole derived client equals immutable published file")
    require(after["heptatorch/optim.py"].startswith(current["heptatorch/optim.py"])
            and b"class AdamW" not in after["heptatorch/optim.py"],
            "original SGD prefix and main Adam; separate AdamW increment excluded")
    records = preserved_definitions(main, current, after)
    for name, raw in after.items():
        compile(raw, name, "exec")
    return source, after, D, parent, facts, records


def import_complete_client(R, output, expected):
    package = output / "client14/heptatorch"
    prefix = "_heptatorch_main_f32_current86_source_only"
    require(not any(n == prefix or n.startswith(prefix + ".") for n in sys.modules),
            "fresh isolated SOURCE module namespace")
    spec = importlib.util.spec_from_file_location(
        prefix, package / "__init__.py", submodule_search_locations=[str(package)])
    require(spec is not None and spec.loader is not None,
            "complete private package import specification")
    value = importlib.util.module_from_spec(spec)
    sys.modules[prefix] = value
    try:
        spec.loader.exec_module(value)
        for name, pin in expected.items():
            suffix = name[len("heptatorch/"):-3]
            logical = prefix if suffix == "__init__" else prefix + "." + suffix
            loaded = sys.modules.get(logical)
            require(loaded is not None and Path(loaded.__file__).resolve(strict=True)
                    == R.relative(output / "client14", name).resolve(strict=True),
                    "each complete14 module loaded from fixed output")
            raw, _ = R.complete(Path(loaded.__file__).resolve(strict=True))
            require(R.same(identity(raw), pin), "each imported whole module identity")
        require(sys.modules.get(prefix + ".nn.functional") is value._functional
                and value.nn.functional is value._functional,
                "original nn.functional module alias")
        expected_modules = {prefix if n == "heptatorch/__init__.py" else
                            prefix + "." + n[len("heptatorch/"):-3]
                            for n in expected}
        expected_modules.add(prefix + ".nn.functional")
        actual_modules = {n for n in sys.modules
                          if n == prefix or n.startswith(prefix + ".")}
        require(actual_modules == expected_modules, "complete14 plus original alias")
        signature = inspect.signature(value.Tensor.backward)
        require(signature.parameters["retain_graph"].default is None
                and signature.parameters["inputs"].default is None
                and value.Tensor.__hash__ is object.__hash__,
                "existing backward entry and Tensor identity hash")
        for name in ("pow", "heaviside", "floor_divide", "bitwise_left_shift",
                     "eq", "sign"):
            require(callable(getattr(value, name)), "existing integer public entry")
        for name in ("Conv2d", "LayerNorm", "PReLU", "Hardtanh",
                     "LeakyReLU", "Threshold"):
            require(issubclass(getattr(value.nn, name), value.nn.Module),
                    "preserved main public layer")
        require(value.optim.Adam.__module__ == prefix + ".optim"
                and value.optim.SGD.__module__ == prefix + ".optim",
                "preserved complete main and current optimizers")
        return {"complete_modules": sorted(n.replace(prefix, "heptatorch", 1)
                                            for n in actual_modules),
                "root_exports": list(value.__all__),
                "nn_exports": list(value.nn.__all__),
                "optim_exports": list(value.optim.__all__),
                "backward_signature": str(signature),
                "Tensor_identity_hash_preserved": True,
                "numerical_operations_executed": False,
                "native_process_started": False}
    finally:
        for name in list(sys.modules):
            if name == prefix or name.startswith(prefix + "."):
                del sys.modules[name]


def calculate(root, U, R, UI, upin, I, input_fact,
              recovery_output, source_output, output):
    source, client, D, parent, facts, records = construct(
        root, U, R, UI, upin, I, recovery_output, source_output)
    files = {**{("source82", n): raw for n, raw in source.items()},
             **{("client14", n): raw for n, raw in client.items()}}
    expected = sorted(domain + "/" + name for domain, name in files)
    found = R.inventory(output)
    require(found in (expected, sorted(expected + ["REPORT.json"])),
            "exact96 complete public source products")
    output_facts = []
    for (domain, name), raw in sorted(files.items()):
        got, fact = R.complete(R.relative(output, domain + "/" + name))
        require(got == raw, "complete materialized source/client equals derivation")
        output_facts.append(fact)
    imports = import_complete_client(R, output, D["after_client14"])
    return {"schema": "heptatorch.main-f32-current86-client-union.report.v1",
            "status": "PASS_COMPLETE_PUBLIC_SOURCE_COMPOSITION_ONLY",
            "profile": PROFILE, "input": input_fact,
            "derivation": I["derivation"], "parent_source_readback": parent,
            "source_runtime": D["source_runtime"],
            "source82_byte_unchanged": True,
            "source82_count": 82, "client14_count": 14,
            "complete_function_resolutions": records,
            "whole_client14": D["after_client14"],
            "actual_python_source_import": imports,
            "fixed_input_facts": [facts[n] for n in sorted(facts)],
            "output_facts": output_facts,
            "public_source_merge_complete": True,
            "native_executed": False, "Torch_executed": False,
            "numerical_qualification": False, "compatibility_qualification": False,
            "qualification_transferred": False, "refs_written": False}


def read_client(root, U, R, UI, upin, I, input_fact,
                recovery_output, source_output, output):
    raw, fact = R.complete(output / "REPORT.json")
    value = calculate(root, U, R, UI, upin, I, input_fact,
                      recovery_output, source_output, output)
    require(raw == R.encode(value) and R.same(R.decode(raw), value),
            "complete independent public SOURCE report bytes and value")
    return {"status": "PASS_COMPLETE_STOPPED_PUBLIC_SOURCE_READBACK",
            "report": {"fact": fact, "value": value}, "profile": PROFILE,
            "public_source_merge_complete": True, "native_executed": False,
            "Torch_executed": False, "numerical_qualification": False,
            "compatibility_qualification": False, "qualification_transferred": False}


def run_client(root, U, R, UI, upin, I, input_fact,
               recovery_output, source_output, output):
    require(not output.exists() and not output.is_symlink()
            and all(base != output and base not in output.parents
                    and output not in base.parents
                    for base in (root, recovery_output, source_output)),
            "fresh public candidate output separate from all verified inputs")
    source, client, _, _, _, _ = construct(
        root, U, R, UI, upin, I, recovery_output, source_output)
    output.mkdir(parents=True)
    for domain, values in (("source82", source), ("client14", client)):
        for name, raw in sorted(values.items()):
            R.write_new(R.relative(output, domain + "/" + name), raw)
    value = calculate(root, U, R, UI, upin, I, input_fact,
                      recovery_output, source_output, output)
    R.write_new(output / "REPORT.json", R.encode(value))
    return read_client(root, U, R, UI, upin, I, input_fact,
                       recovery_output, source_output, output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("repository", "input", "input-sha256",
                 "recovery-output", "source-output", "output"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--mode", choices=("run", "read"), required=True)
    args = parser.parse_args()
    root, U, R, UI, upin, I, input_fact = bind(
        args.repository, args.input, args.input_sha256)
    recovery_output = Path(args.recovery_output).resolve(strict=True)
    source_output = Path(args.source_output).resolve(strict=True)
    output = Path(args.output).resolve()
    result = (run_client if args.mode == "run" else read_client)(
        root, U, R, UI, upin, I, input_fact, recovery_output, source_output, output)
    sys.stdout.buffer.write(R.encode(result))


if __name__ == "__main__":
    main()
