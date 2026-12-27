#!/usr/bin/env python3
"""Expose existing HIA storage-layout copies through both pinned Python clients."""
import argparse
import ast
import hashlib
import json
from pathlib import Path


GROUPS = {"source82": "source82", "client14": "client14",
          "canonical_client14": "canonical-client14"}
TENSOR = "heptatorch/_tensor.py"
FUNCTIONAL = "heptatorch/_functional_ops.py"
PARENT_PATH = "tools/current_runtime/current96_cast_int64_r48_v1/SPEC.json"
PARENT_PIN = {"bytes": 40774, "sha256": "4886700551423e3836da1be5fe3ce37581e2f48ca987ec3c63e3988593efd103"}
SPEC_PIN = {'bytes': 40593, 'sha256': '0805d9a9944cd1f94bd6ab95973b6937d5705e02d66476d36d4a8c366fd1e353'}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def transform_tensor(raw):
    pairs = [
        ('''_STORAGE_DTYPES = (complex32,) + _FLOAT8_DTYPES
''', '''_STORAGE_DTYPES = (complex32,) + _FLOAT8_DTYPES
# These additional layouts are admitted only without autograd. The existing
# float32/float64/bool/int64 branches keep their original gradient behavior.
_MEMORY_FORMAT_STORAGE_DTYPES = (
    float16, bfloat16, DType.uint8, int8, int16, int32
) + _STORAGE_DTYPES
'''),
        ('''        if len(metadata.shape) > 4 or metadata.dtype not in (float32, float64, int64, bool_dtype):
            raise NotImplementedError(
                "native memory-format commands currently support real and bool tensors of rank 0..4")
''', '''        legacy = metadata.dtype in (float32, float64, int64, bool_dtype)
        storage = (metadata.dtype in _MEMORY_FORMAT_STORAGE_DTYPES
                   and not metadata.requires_grad)
        if len(metadata.shape) > 4 or not (legacy or storage):
            raise NotImplementedError(
                "native memory-format commands require rank 0..4 and a supported "
                "storage dtype; additional storage dtypes require requires_grad=False")
'''),
        ('''                if (len(metadata.shape) <= 4
                        and metadata.dtype in (float32, float64, int64, bool_dtype)
                        and (metadata.dtype is not float64 or not metadata.requires_grad)):
''', '''                legacy = (metadata.dtype in (float32, float64, int64, bool_dtype)
                          and (metadata.dtype is not float64 or not metadata.requires_grad))
                storage = (metadata.dtype in _MEMORY_FORMAT_STORAGE_DTYPES
                           and not metadata.requires_grad)
                if len(metadata.shape) <= 4 and (legacy or storage):
'''),
    ]
    result = raw
    for before, after in pairs:
        before, after = before.encode(), after.encode()
        require(result.count(before) == 1, "unique complete layout routing preimage required")
        result = result.replace(before, after, 1)
    reverse = result
    for before, after in reversed(pairs):
        require(reverse.count(after.encode()) == 1, "unique layout routing inverse required")
        reverse = reverse.replace(after.encode(), before.encode(), 1)
    require(reverse == raw, "whole client inverse mismatch")
    ast.parse(result, TENSOR)
    return result


def function_source(raw, name, *, method=False):
    text = raw.decode()
    module = ast.parse(text)
    owner = next(node for node in module.body if isinstance(node, ast.ClassDef)
                 and node.name == "Tensor") if method else module
    matches = [node for node in owner.body if isinstance(node, ast.FunctionDef)
               and node.name == name]
    require(len(matches) == 1, "unique pinned method donor required: " + name)
    node = matches[0]
    return "".join(text.splitlines(keepends=True)[node.lineno - 1:node.end_lineno])


def transform_canonical(raw, matching):
    """Add missing public transport methods, retaining the old default fallback."""
    original_clone = '''    def clone(self):
        with self._session._gate:
            return self._session._wrap(self._session.native.command(18, self._session._handle(self)))
'''
    new_clone = function_source(matching, "clone", method=True)
    matching_legacy = '''                legacy = (metadata.dtype in (float32, float64, int64, bool_dtype)
                          and (metadata.dtype is not float64 or not metadata.requires_grad))
'''
    require(new_clone.count(matching_legacy) == 1, "matching clone legacy branch required")
    new_clone = new_clone.replace(matching_legacy, "", 1).replace(
        "if len(metadata.shape) <= 4 and (legacy or storage):",
        "if len(metadata.shape) <= 4 and storage:", 1)
    donor_constant = matching.decode().split("# These additional layouts", 1)[1].split("\n\n", 1)[0]
    require(donor_constant.count("_MEMORY_FORMAT_STORAGE_DTYPES") == 1,
            "unique matching dtype admission donor")
    helpers = "\n".join(function_source(matching, name, method=True) + "\n"
                          for name in ("_memory_format_metadata", "_is_contiguous_native",
                                       "is_contiguous", "contiguous"))
    pairs = [
        ("_STORAGE_DTYPES = (complex32,) + _FLOAT8_DTYPES\n",
         "_STORAGE_DTYPES = (complex32,) + _FLOAT8_DTYPES\n# These additional layouts" + donor_constant + "\n"),
        ("class DType(Enum):\n", function_source(matching, "_memory_format_args") + "\n\nclass DType(Enum):\n"),
        ("    def _memory_format_copy(self, opcode, format, metadata):\n",
         helpers + "    def _memory_format_copy(self, opcode, format, metadata):\n"),
        (original_clone, new_clone),
    ]
    result = raw
    for before, after in pairs:
        require(result.count(before.encode()) == 1, "unique canonical transport preimage required")
        result = result.replace(before.encode(), after.encode(), 1)
    reverse = result
    for before, after in reversed(pairs):
        require(reverse.count(after.encode()) == 1, "unique canonical transport inverse required")
        reverse = reverse.replace(after.encode(), before.encode(), 1)
    require(reverse == raw, "whole canonical client inverse mismatch")
    ast.parse(result, TENSOR)
    return result


def transform_functional(raw):
    before = b'''def clone(input):
    """Copy using the native Tensor.clone default layout behavior."""
    return _tensor(input).clone()
'''
    after = b'''def clone(input, *args, **kwargs):
    """Copy using the native Tensor.clone layout behavior."""
    return _tensor(input).clone(*args, **kwargs)
'''
    require(raw.count(before) == 1, "unique canonical functional clone preimage")
    result = raw.replace(before, after, 1)
    require(result.count(after) == 1 and result.replace(after, before, 1) == raw,
            "whole canonical functional clone inverse mismatch")
    ast.parse(result, FUNCTIONAL)
    return result


def regular(path):
    require(not any(p.is_symlink() for p in (path, *path.parents)), "symlink path rejected")


def read_tree(root, expected):
    regular(root)
    require(root.is_dir(), "complete source/client directory required")
    members = list(root.rglob("*"))
    require(not any(p.is_symlink() for p in members), "symlink member rejected")
    require({p.relative_to(root).as_posix() for p in members if p.is_file()} == set(expected),
            "complete source/client membership mismatch")
    result = {}
    for name, identity in expected.items():
        part = Path(name)
        require(not part.is_absolute() and ".." not in part.parts, "relative member required")
        raw = (root / part).read_bytes()
        require(pin(raw) == identity, "source/client identity mismatch: " + name)
        result[name] = raw
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--base-assembly", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--repository", type=Path,
                        default=Path(__file__).resolve().parent.parents[2])
    args = parser.parse_args()
    base, output, repository = args.base_assembly.absolute(), args.output.absolute(), args.repository.absolute()
    for path in (base, output, repository):
        regular(path)
    base, output, repository = base.resolve(strict=True), output.resolve(), repository.resolve(strict=True)
    require(not output.exists(), "fresh output required")
    require(base != output and base not in output.parents and output not in base.parents,
            "disjoint input/output required")
    package = Path(__file__).resolve().parent
    spec_raw = (package / "SPEC.json").read_bytes()
    require(pin(spec_raw) == SPEC_PIN, "independent layout specification changed")
    spec = json.loads(spec_raw)
    parent_path = repository / PARENT_PATH
    regular(parent_path)
    parent_raw = parent_path.read_bytes()
    require(pin(parent_raw) == PARENT_PIN, "independent parent specification changed")
    parent = json.loads(parent_raw)
    require(spec["schema"] == "heptatorch.storage-layout-client.r49.v1", "schema mismatch")
    require(spec["before"] == parent["after"]
            and spec["native_after"] == parent["native_after"]
            and spec["counts_after"] == parent["counts_after"]
            and spec["limits"] == parent["limits"], "complete parent identity binding")
    require([len(spec["before"][key]) for key in GROUPS] == [82, 14, 14]
            and [len(spec["after"][key]) for key in GROUPS] == [82, 14, 14],
            "complete source and both client populations required")
    before = {key: read_tree(base / directory, spec["before"][key])
              for key, directory in GROUPS.items()}
    after = {key: dict(files) for key, files in before.items()}
    after["client14"][TENSOR] = transform_tensor(before["client14"][TENSOR])
    after["canonical_client14"][TENSOR] = transform_canonical(
        before["canonical_client14"][TENSOR], after["client14"][TENSOR])
    after["canonical_client14"][FUNCTIONAL] = transform_functional(before["canonical_client14"][FUNCTIONAL])
    index = {key: {name: pin(raw) for name, raw in files.items()} for key, files in after.items()}
    require(index == spec["after"], "independent complete output identity mismatch")
    require(index["source82"] == spec["before"]["source82"], "native source must remain unchanged")
    output.mkdir(parents=True)
    for key, directory in GROUPS.items():
        for name, raw in after[key].items():
            target = output / directory / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(raw)
        require(read_tree(output / directory, index[key]) == after[key], "output readback mismatch")
        require(read_tree(base / directory, spec["before"][key]) == before[key], "input changed")
    require((package / "SPEC.json").read_bytes() == spec_raw and parent_path.read_bytes() == parent_raw,
            "specification changed during assembly")
    report = {"schema": "heptatorch.storage-layout-assembly.r49.v1", "status": "PASS_SOURCE_ASSEMBLY",
              "specification": pin(spec_raw), "parent_specification": pin(parent_raw),
              "source_files_unchanged": 82, "client_files_changed": 3,
              "counts": spec["counts_after"], "limits": spec["limits"],
              "expected_native": spec["native_after"], "native_executed": False,
              "compiler_executed": False, "full_PyTorch_qualification": False,
              "numerical_backend": "existing HIA memory-format opcodes 143, 144, 145"}
    (output / "ASSEMBLED_FILES.json").write_bytes(encode(index))
    (output / "REPORT.json").write_bytes(encode(report))
    print(json.dumps(report, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
