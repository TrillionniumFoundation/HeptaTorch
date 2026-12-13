#!/usr/bin/env python3
"""Apply two complete HIA empty-geometry repairs with an exact parent inverse."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
CHANGED = ("rankn_wire_geometry_count", "rankn_geometry_count")


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def functions(raw):
    rows = list(FUNCTION.finditer(raw))
    result = {row[1].decode("ascii"): row[0] for row in rows}
    need(len(rows) == len(result) == len(re.findall(rb"^fn ", raw, re.M)), "unique complete functions")
    return result


def load_derivation():
    path = HERE / "derive.py"
    spec = importlib.util.spec_from_file_location("empty_geometry_derivation", path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def apply(parent):
    """Composable patch; caller binds the entire parent and runtime profile.

    This operation itself admits only the exact frozen old helper bodies, proves
    the exact new HIA transformation, and inversely reconstructs all parent bytes.
    It grants no numerical qualification to either parent or resulting runtime.
    """
    old = functions(parent)
    derive = load_derivation()
    current, inventory, replacements = parent, {}, {}
    for directory in ("before", "after"):
        need({p.name for p in (HERE / directory).iterdir()} == {name + ".hepta" for name in CHANGED},
             "complete explicit two-function source inventory")
    for name in CHANGED:
        before_path, after_path = HERE / "before" / (name + ".hepta"), HERE / "after" / (name + ".hepta")
        before, after = before_path.read_bytes(), after_path.read_bytes()
        need(old[name] == before and current.count(before) == 1, "exact complete old helper " + name)
        need(after == derive.derive(before), "only the declared geometry transformation " + name)
        need(list(functions(after)) == [name], "one complete replacement body " + name)
        results = re.findall(rb"^  ([A-Za-z_][A-Za-z0-9_]*):[A-Za-z0-9_]+ =", after, re.M)
        need(len(results) == len(set(results)), "unique HIA SSA result names " + name)
        current = current.replace(before, after, 1)
        replacements[name] = (before, after)
        for path, raw in ((before_path, before), (after_path, after)):
            inventory[str(path)] = dict(bytes=len(raw), sha256=sha(raw))
    new = functions(current)
    need(list(new) == list(old), "same complete ordered function population")
    need({name for name in old if old[name] != new[name]} == set(CHANGED), "exactly two changed helpers")
    inverse = current
    for before, after in replacements.values():
        need(inverse.count(after) == 1, "one complete inverse body")
        inverse = inverse.replace(after, before, 1)
    need(inverse == parent, "complete parent byte inverse")
    for filename in ("compose.py", "derive.py"):
        path = HERE / filename
        raw = path.read_bytes()
        inventory[str(path)] = dict(bytes=len(raw), sha256=sha(raw))
    return current, dict(schema="heptatorch.rankn-empty-tensor.source-admission.v1",
        status="PASS_COMPLETE_SOURCE_INVERSE", source_sha256=sha(current), source_bytes=len(current),
        parent_source_sha256=sha(parent), functions=len(new), parent_functions=len(old),
        changed_parent_functions=list(CHANGED), unchanged_parent_functions=len(old)-2,
        added_functions=[], complete_parent_inverse=True, public_dispatchers_unchanged=True,
        nonempty_dimension_limit=262144, nonempty_element_limit=16777216,
        size_and_stride_limit=9223372036854775807, numel_prefix_limit=18446744073709551615,
        checked_numel_prefix_order="left_to_right",
        maximum_rank=64, native_executed=False, runtime_qualified=False,
        full_pytorch_rewrite_complete=False, inputs=inventory, parent_inputs={})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", required=True, type=Path)
    parser.add_argument("--parent-sha256", required=True,
                        help="Explicit SHA-256 of the caller's complete admitted parent aggregate.")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    parent = args.parent.read_bytes()
    need(sha(parent) == args.parent_sha256, "entire parent source matches the explicit caller binding")
    current, report = apply(parent)
    report["parent_inputs"][str(args.parent.resolve())] = dict(bytes=len(parent), sha256=sha(parent))
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(current)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: v for k, v in report.items() if k not in ("inputs", "parent_inputs")}, sort_keys=True))


if __name__ == "__main__":
    main()
