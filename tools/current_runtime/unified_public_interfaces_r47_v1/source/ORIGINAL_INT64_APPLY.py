#!/usr/bin/env python3
"""Route public high-rank int64 arithmetic to the existing native HIA kernel."""
import argparse
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PARENT_SPEC = ROOT.parent / "current96_unified_retained_rank_r47_v1/SPEC.json"
PARENT_SPEC_PIN = {"bytes": 46267, "sha256": "98d907d57486fa2d6731cc693e93d1362b43642c06556f303de0ed9b49e46633"}
GROUPS = {"source82": "source82", "client14": "client14", "canonical_client14": "canonical-client14"}
TENSOR = "heptatorch/_tensor.py"
FUNCTIONAL = "heptatorch/_functional_binary.py"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def transform_tensor(raw):
    """Change only wire dispatch; native HIA owns all numeric and shape work."""
    pairs = [
        ('''                        if self._rankn or other._rankn:
                            raise NotImplementedError("int64 add/sub/mul requires rank-0..4 operands")
''', '''                        if self._rankn or other._rankn:
                            return self._session._wrap(
                                self._session.native.command(150, 1, operation, left, right),
                                rankn=True)
'''),
        ('''                    if self._rankn:
                        raise NotImplementedError("int64 add/sub/mul requires rank-0..4 operands")
                    other = operator.index(other)
                    if not -(1 << 63) <= other < (1 << 63):
                        raise OverflowError("other is outside the signed int64 range")
                    opcode = 103
''', '''                    other = operator.index(other)
                    if not -(1 << 63) <= other < (1 << 63):
                        raise OverflowError("other is outside the signed int64 range")
                    opcode = 150 if self._rankn else 103
'''),
        ('''            rows = self._session.native.request(
                [literal, (opcode, operation, left, right), (41, reference(1))])
            return self._session._wrap(rows[1])
''', '''            binary = ((150, 1, operation, left, right) if opcode == 150
                      else (opcode, operation, left, right))
            rows = self._session.native.request([literal, binary, (41, reference(1))])
            return self._session._wrap(rows[1], rankn=opcode == 150)
'''),
    ]
    after = raw
    for before, replacement in pairs:
        before, replacement = before.encode(), replacement.encode()
        require(after.count(before) == 1, "unique complete int64 routing preimage required")
        after = after.replace(before, replacement, 1)
    reverse = after
    for before, replacement in reversed(pairs):
        require(reverse.count(replacement.encode()) == 1, "unique int64 routing inverse required")
        reverse = reverse.replace(replacement.encode(), before.encode(), 1)
    require(reverse == raw, "whole client inverse mismatch")
    return after


def read_tree(root, expected):
    require(root.is_dir() and not any(p.is_symlink() for p in (root, *root.parents)),
            "regular source/client tree required")
    members = list(root.rglob("*"))
    require(not any(p.is_symlink() for p in members), "symlink in source/client tree")
    require({p.relative_to(root).as_posix() for p in members if p.is_file()} == set(expected),
            "complete source/client membership mismatch")
    result = {}
    for name, identity in expected.items():
        path = Path(name)
        require(not path.is_absolute() and ".." not in path.parts, "relative member required")
        raw = (root / path).read_bytes()
        require(pin(raw) == identity, "source/client identity mismatch: " + name)
        result[name] = raw
    return result


def transform_functional(raw):
    before = b'''        if len(meta.shape) > 4 or (other_meta is not None and len(other_meta.shape) > 4):
            raise NotImplementedError("nondefault alpha requires rank-0..4 operands")
'''
    after = b'''        if meta.dtype is not int64 and (len(meta.shape) > 4 or (
                other_meta is not None and len(other_meta.shape) > 4)):
            raise NotImplementedError("nondefault alpha requires rank-0..4 operands")
'''
    require(raw.count(before) == 1, "unique complete integer alpha routing preimage required")
    result = raw.replace(before, after, 1)
    require(result.replace(after, before, 1) == raw, "whole alpha client inverse mismatch")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--base-assembly", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    base, output = args.base_assembly.absolute(), args.output.absolute()
    require(not output.exists() and not output.is_symlink()
            and not any(p.is_symlink() for p in output.parents), "fresh regular output required")
    require(base not in output.parents and output not in base.parents, "disjoint source/output required")
    raw = PARENT_SPEC.read_bytes()
    require(pin(raw) == PARENT_SPEC_PIN, "independent parent specification changed")
    parent = json.loads(raw)
    expected = parent["after"]
    require([len(expected[k]) for k in GROUPS] == [82, 14, 14], "complete parent profile required")
    before = {key: read_tree(base / directory, expected[key]) for key, directory in GROUPS.items()}
    after = {key: dict(files) for key, files in before.items()}
    for key in ("client14", "canonical_client14"):
        after[key][TENSOR] = transform_tensor(before[key][TENSOR])
        after[key][FUNCTIONAL] = transform_functional(before[key][FUNCTIONAL])
    output.mkdir(parents=True)
    index = {}
    for key, directory in GROUPS.items():
        index[key] = {}
        for name, data in after[key].items():
            target = output / directory / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            index[key][name] = pin(data)
        require(read_tree(output / directory, index[key]) == after[key], "output readback mismatch")
    for key, directory in GROUPS.items():
        require(read_tree(base / directory, expected[key]) == before[key], "parent changed during assembly")
    report = {"schema": "heptatorch.int64-rankn-client.r48.v1", "status": "PASS_SOURCE_ASSEMBLY",
              "source_files_unchanged": 82, "changed_client_files": 4,
              "native": parent["native_after"], "native_executed": False,
              "numerical_backend": "existing native HIA rankn_i64_default_command opcode 150",
              "supported_operations": ["add", "sub", "mul"], "tensor_rank_limit": 64,
              "before": {key: {path: expected[key][path] for path in (TENSOR, FUNCTIONAL)}
                         for key in ("client14", "canonical_client14")},
              "after": {key: {path: index[key][path] for path in (TENSOR, FUNCTIONAL)}
                        for key in ("client14", "canonical_client14")}}
    (output / "ASSEMBLED_FILES.json").write_bytes(encode(index))
    (output / "REPORT.json").write_bytes(encode(report))
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
