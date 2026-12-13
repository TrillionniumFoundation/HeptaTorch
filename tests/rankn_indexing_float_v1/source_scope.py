#!/usr/bin/env python3
"""Prove an exact whole-source inverse from complete1646 to indexing1511."""
import argparse
import importlib.util
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("indexing_float_scope_adapters", HERE / "adapters.py")
a = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a)
INDEXING_SHA256 = "1d2f840e39cb0263ac3e73f4a99326d59ecdb6b41deb680801de02927ddeb459"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
CHANGED = ("command", "rankn_geometry_count", "rankn_wire_geometry_count")


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    result = {m[1].decode("ascii"): m[0] for m in matches}
    a.need(len(result) == len(matches) == len(re.findall(rb"^fn ", raw, re.M)),
           "complete unique HIA function population")
    return result


def verify(indexing_source, build_report):
    before = a.source_inventory()
    bound = a.binder().bind_build(build_report, build_report.parent / "heptatorch")
    original = a.read(indexing_source)
    current = a.read(build_report.parent / "runtime.hepta")
    a.need(a.sha(original) == INDEXING_SHA256 and a.sha(current) == a.SOURCE_SHA256,
           "two complete fixed aggregate byte streams")
    old, new = functions(original), functions(current)
    a.need(len(old) == 1511 and len(new) == 1646 and set(old) <= set(new),
           "all original indexing1511 functions in complete1646")
    changed = sorted(name for name in old if old[name] != new[name])
    a.need(changed == sorted(CHANGED), "only outer dispatcher and explicit empty geometry repair differ")
    extra = [name for name in new if name not in old]
    a.need(len(extra) == 135 and list(new) == list(old) + extra,
           "original function order and exactly 135 appended float functions")
    tail = b"".join(new[name] for name in extra)
    a.need(current.endswith(tail), "entire added region is the literal 135-function append")
    inverse = current[:-len(tail)]
    for name in CHANGED:
        a.need(inverse.count(new[name]) == 1, ("unique complete replaced function", name))
        inverse = inverse.replace(new[name], old[name], 1)
    a.need(inverse == original, "complete byte inverse to every byte of indexing1511")
    a.need(before == a.source_inventory(), "source bridge inputs unchanged")
    return dict(schema="heptatorch.complete1646-indexing-source-inverse.v1",
                status="PASS_WHOLE_INDEXING1511_INVERSE",
                indexing_source_sha256=INDEXING_SHA256, current_source_sha256=a.SOURCE_SHA256,
                indexing_functions=1511, current_functions=1646, unchanged_parent_bodies=1508,
                added_functions=extra, changed_functions=changed,
                changed_hashes={name: dict(indexing=a.sha(old[name]), current=a.sha(new[name])) for name in CHANGED},
                complete_parent_inverse=True, build=bound,
                empty_geometry_repair_preserved=True,
                old_numerical_predicates_changed=False,
                parent_native_qualification_inherited=False,
                native_executed=False, torch_executed=False, full_pytorch_rewrite_complete=False)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("indexing-source", "build-report", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    args = p.parse_args()
    result = verify(args.indexing_source, args.build_report)
    a.save(args.output, result)
    print(result["status"], flush=True)


if __name__ == "__main__":
    main()
