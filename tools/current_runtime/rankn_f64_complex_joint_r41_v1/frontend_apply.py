"""Apply the exact original complex literal delta to the qualified cumulative client.

Recovered generator: the previous generator file was lost with its execution volume.
The thirteen input/output module identities and the original two-line delta are fixed.
"""
import argparse
import ast
import copy
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import textwrap

BEFORE = "4e8a320ca5e0e9e52c69eaba98ac2d4db6cc02952d3688b7e8c4a2afe40527ae"
AFTER = "749489676b122ea39a1de32e0ecaa901fbae3c3d9316b1a24014cbcf11be8813"
TENSOR = "31e0ec11dd520c6c91bdeba07a8c425a7b44f449e2045447daf898832ed1a3a8"
OLD_GUARD = b'    if dtype.value in (7, 8):\n        raise NotImplementedError("complex literal construction supports ranks 0 through 4")\n'
FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
          "st_size", "st_mtime_ns", "st_ctime_ns")


def need(value, message):
    if not value:
        raise RuntimeError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def direct(path):
    path = Path(path)
    need(path.is_absolute() and ".." not in path.parts, "absolute canonical path required")
    need(not any(p.is_symlink() for p in (path, *path.parents)), "direct non-symlink paths")
    return path


def read(path, expected=None):
    path = direct(path)
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "single ordinary file")
        raw = stream.read()
        after = os.fstat(stream.fileno())
    identity = {name: str(getattr(after, name)) for name in FIELDS}
    need(identity == {name: str(getattr(before, name)) for name in FIELDS}
         == {name: str(getattr(path.lstat(), name)) for name in FIELDS}, "stable complete read")
    if expected:
        need(pin(raw) == {key: expected[key] for key in ("bytes", "sha256")}, "complete pinned input")
    return raw, {"path": str(path), **pin(raw), "physical": identity}


def write(path, raw):
    path = direct(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        need(stream.write(raw) == len(raw), "complete exclusive write")
        stream.flush()
        os.fsync(stream.fileno())
    check, record = read(path)
    need(check == raw, "complete output readback")
    return record


def ast_proof(old, new):
    need(old.count(OLD_GUARD) == 1 and OLD_GUARD not in new
         and old.replace(OLD_GUARD, b"", 1) == new, "one exact original two-line byte delta")
    original = ast.parse(old)
    candidate = ast.parse(new)
    guard = ast.parse(textwrap.dedent(OLD_GUARD.decode())).body[0]
    expected = copy.deepcopy(original)
    functions = [node for node in expected.body
                 if isinstance(node, ast.FunctionDef) and node.name == "literal_commands"]
    need(len(functions) == 1, "one original literal_commands function")
    positions = [i for i, node in enumerate(functions[0].body)
                 if ast.dump(node, include_attributes=False) == ast.dump(guard, include_attributes=False)]
    need(len(positions) == 1, "one exact original complex literal refusal")
    del functions[0].body[positions[0]]
    need(ast.dump(expected, include_attributes=False) == ast.dump(candidate, include_attributes=False),
         "whole module AST differs only by the exact original guard")
    return {"function": "literal_commands", "removed_statements": 1,
            "removed_source_lines": 2, "whole_module_ast_inverse": True,
            "whole_original_byte_inverse": True}


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site
         and sys.flags.dont_write_bytecode and not sys.flags.optimize, "use Python -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--basis", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--reverse", action="store_true")
    args = parser.parse_args()
    basis, output = direct(args.basis), direct(args.output)
    need(basis.is_dir() and not output.exists() and output.parent.is_dir(), "existing basis and fresh output")
    need(output != basis and output not in basis.parents and basis not in output.parents, "disjoint trees")
    package = Path(__file__).absolute().parent
    watch = {}

    def checked(path, expected=None):
        raw, record = read(path, expected)
        need(str(path) not in watch or watch[str(path)] == record, "previous input unchanged")
        watch[str(path)] = record
        return raw

    manifest_raw = checked(package / "frontend-inputs.json")
    manifest = json.loads(manifest_raw)
    need(manifest["schema"] == "heptatorch.complex-frontend.recovered-generator-inputs.r41.v1", "fixed recovery schema")
    sources = {name: checked(package / name, expected) for name, expected in manifest["files"].items()}
    need("frontend_apply.py" in sources and sources["frontend_apply.py"] == checked(Path(__file__).absolute()),
         "complete executed recovered generator")
    before_raw, after_raw = sources["frontend-before-index.json"], sources["frontend-after-index.json"]
    need(pin(before_raw) == {"bytes": 1649, "sha256": BEFORE}
         and pin(after_raw) == {"bytes": 1649, "sha256": AFTER}, "fixed original thirteen-module identities")
    before, after = json.loads(before_raw), json.loads(after_raw)
    need(len(before) == len(after) == 13 and set(before) == set(after), "all thirteen original modules")
    need(before["_tensor.py"] == after["_tensor.py"]
         and before["_tensor.py"]["sha256"] == TENSOR, "whole cumulative Tensor module unchanged")
    need({name for name in before if before[name] != after[name]} == {"_rankn.py"}, "only original rankn delta")
    old, new = sources["original-r40-before-rankn.py"], sources["original-r40-after-rankn.py"]
    need(pin(old) == before["_rankn.py"] and pin(new) == after["_rankn.py"], "original published module pair")
    proof = ast_proof(old, new)
    incoming, outgoing = (after, before) if args.reverse else (before, after)
    need({p.name for p in basis.iterdir()} == set(incoming), "exact thirteen-module input membership")
    input_bytes = {name: checked(basis / name, expected) for name, expected in incoming.items()}
    need(input_bytes["_rankn.py"] == (new if args.reverse else old), "exact current rankn basis")
    output_bytes = dict(input_bytes)
    output_bytes["_rankn.py"] = old if args.reverse else new
    for name, raw in output_bytes.items():
        need(pin(raw) == outgoing[name], "whole target module identity")
        ast.parse(raw, filename=name)
    roundtrip = dict(output_bytes)
    if args.reverse:
        roundtrip["_rankn.py"] = output_bytes["_rankn.py"].replace(OLD_GUARD, b"", 1)
    else:
        position = old.index(OLD_GUARD)
        current = output_bytes["_rankn.py"]
        roundtrip["_rankn.py"] = current[:position] + OLD_GUARD + current[position:]
    need(roundtrip == input_bytes, "all thirteen complete module byte inverse")
    output.mkdir(mode=0o700)
    records = {name: write(output / "heptatorch" / name, raw) for name, raw in output_bytes.items()}
    index_pin = write(output / "client-index.json", after_raw if not args.reverse else before_raw)
    need({p.name for p in (output / "heptatorch").iterdir()} == set(outgoing), "exact output module membership")
    for path, previous in watch.items():
        _, actual = read(Path(path), previous)
        need(actual == previous, "original inputs and nine physical fields unchanged")
    result = {"schema": "heptatorch.complex-frontend.recovered-application.r41.v1",
              "status": "PASS", "direction": "reverse" if args.reverse else "forward",
              "basis": str(basis), "output": str(output), "modules": 13,
              "changed_modules": ["_rankn.py"], "unchanged_modules": 12,
              "client_index": index_pin, "outputs": records, "ast": proof,
              "full_thirteen_module_byte_inverse": True,
              "all_input_bytes_and_nine_fields_unchanged": True,
              "generator_original_bytes_recovered": False,
              "generator_recovery_explicit": True, "native_executed": False,
              "inputs": watch}
    write(output / "frontend-inverse-proof.json", encoded(proof))
    report_pin = write(output / "frontend-report.json", encoded(result))
    print(encoded({"status": "PASS", "report": report_pin, "client_index": index_pin}).decode(), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
