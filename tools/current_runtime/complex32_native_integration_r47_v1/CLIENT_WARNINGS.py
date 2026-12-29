#!/usr/bin/env python3
"""Create an immutable complete110 client-warning assembly; native bytes unchanged."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import types


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()


def read(row):
    p = Path(row["path"])
    assert p.is_file() and not p.is_symlink()
    raw = p.read_bytes()
    assert pin(raw) == {k: row[k] for k in ("bytes", "sha256")}
    return raw


def put(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as f:
        f.write(raw)
    assert path.read_bytes() == raw
    return {"path": str(path), **pin(raw)}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source-index", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    original_raw = a.source_index.read_bytes()
    assert pin(original_raw)["sha256"] == "30d326256cf7710bfdfc561ed87e92ead4998208d51895f1ce11aee673ff5bcc"
    original = json.loads(original_raw)
    out = a.output.absolute()
    out.mkdir(parents=True, exist_ok=False)
    helper = (Path(__file__).parent / "BACKWARD_WARNING_HELPER.py").read_bytes()
    ast.parse(helper)
    index = {**original, "schema": "r47.complex32-native-integration.index.v2",
             "parent_index": {"path": str(a.source_index), **pin(original_raw)},
             "warning_scope": "native unary one-cast/one-view complex32 allocation state"}
    changes = []
    for group, directory, count in (("source82", "source82", 82), ("client14", "client14", 14),
                                    ("canonical_client14", "canonical-client14", 14)):
        assert len(original[group]) == count
        index[group] = {}
        for name, row in original[group].items():
            old = raw = read(row)
            if group != "source82" and name == "heptatorch/_tensor.py":
                text = raw.decode()
                cls = next(n for n in ast.parse(text).body if isinstance(n, ast.ClassDef) and n.name == "Tensor")
                fn = next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == "backward")
                before = "".join(text.splitlines(keepends=True)[fn.lineno-1:fn.end_lineno])
                old_call = "            seed = 0 if gradient is None else self._session._handle(gradient)\n"
                new_call = old_call + "            allocation_warnings = _complex32_backward_warning_count(self, gradient)\n"
                assert before.count(old_call) == 1
                after = before.replace(old_call, new_call, 1)
                after += "        for _ in range(allocation_warnings):\n            _warn_storage_allocation(complex32)\n"
                assert text.count(before) == 1
                text = text.replace(before, after, 1)
                marker = "def _physical_backward_metadata("
                assert text.count(marker) == 1
                text = text.replace(marker, helper.decode() + "\n\n" + marker, 1)
                raw = text.encode()
                ast.parse(raw)
                inverse = {"group": group, "path": name, "before": pin(old), "after": pin(raw),
                           "whole_before_utf8": old.decode(), "whole_after_utf8": raw.decode(),
                           "backward_before": before, "backward_after": after, "helper": helper.decode()}
                assert text.replace(helper.decode() + "\n\n", "", 1).replace(after, before, 1).encode() == old
                changes.append(put(out / (group + "_WHOLE_CLIENT_INVERSE.json"), encode(inverse)))
            index[group][name] = put(out / "candidate" / directory / name, raw)
    builder = types.ModuleType("unchanged_original_builder")
    builder.__file__ = index["source82"]["tools/current_runtime/build.py"]["path"]
    exec(compile(read(index["source82"]["tools/current_runtime/build.py"]), builder.__file__, "exec"), builder.__dict__)
    index["limits"] = builder.LIMITS
    assert len(index["limits"]) == 14 and len(changes) == 2
    for group in original:
        if group not in ("source82", "client14", "canonical_client14"):
            continue
        for name, row in original[group].items():
            read(row)
            assert pin(read(index[group][name])) == pin(read(row)) or (group != "source82" and name == "heptatorch/_tensor.py")
    target = put(out / "STATIC_SOURCE_INDEX.json", encode(index))
    report = {"status": "PASS_COMPLETE110_CLIENT_WARNING_COMPOSITION", "source_index": target,
              "whole_client_inverses": changes, "source82_unchanged": True,
              "changed_client_members": 2, "limits": builder.LIMITS,
              "native_rebuild_required": False, "full_SOURCE_admission": None}
    put(out / "REPORT.json", encode(report))
    print(json.dumps(report, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
