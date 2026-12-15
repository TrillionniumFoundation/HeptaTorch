#!/usr/bin/env python3
"""Combine complete native autograd and fixed expand/repeat sources."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat

HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
CALL = re.compile(rb'"function"\s*:\s*"([A-Za-z_][A-Za-z0-9_]*)"')
BASE_SHA = "0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
LAYOUT_SHA = "35bbfce96fc2472860289fc44b91a77fc07b5161bc7757ff8927c57a3b627927"
FALLBACK = "rankn_expand225_previous_command"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "ordinary complete source required: " + str(path))
    raw = path.read_bytes()
    key = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mode, s.st_mtime_ns, s.st_ctime_ns)
    need(key(before) == key(path.lstat()) and len(raw) == before.st_size,
         "source changed while reading: " + str(path))
    return raw


def functions(raw):
    need(raw.startswith(HEADER), "complete runtime header")
    matches = list(FUNCTION.finditer(raw))
    result = {m[1].decode(): m[0] for m in matches}
    need(len(result) == len(matches), "unique complete functions")
    need(HEADER + b"".join(result.values()) == raw, "all top-level source bytes parsed")
    return result


def rename(raw, old, new):
    prefix = ("fn " + old + "(").encode()
    need(raw.startswith(prefix), "entire declared function")
    return ("fn " + new + "(").encode() + raw[len(prefix):]


def external(bodies):
    return {m[1].decode() for body in bodies.values() for m in CALL.finditer(body)} - set(bodies)


def compose(parent_path, base_path, layout_path):
    paths = dict(parent=parent_path.resolve(strict=True), base=base_path.resolve(strict=True),
                 layout=layout_path.resolve(strict=True))
    sources = {name: read(path) for name, path in paths.items()}
    need(identity(sources["base"])["sha256"] == BASE_SHA, "exact complete2019 common source")
    need(identity(sources["layout"])["sha256"] == LAYOUT_SHA, "exact complete2038 layout source")
    parent, base, layout = (functions(sources[name]) for name in ("parent", "base", "layout"))
    need(len(base) == 2019 and len(layout) == 2038, "whole fixed source populations")
    need(set(base) <= set(parent) and len(parent) >= 2071, "complete automatic-backward parent")
    need({"tb221_backward", "tb_ieee_seed_readable", "tb_ieee_accumulation_pass"} <= set(parent),
         "IEEE automatic-backward entry points required")
    need([name for name in base if layout[name] != base[name]] == ["command"],
         "layout changes only the complete common dispatcher")
    added = {name: body for name, body in layout.items() if name not in base}
    need(len(added) == 19 and FALLBACK in added and not set(added).intersection(parent),
         "nineteen disjoint complete layout helpers")
    need(rename(added[FALLBACK], FALLBACK, "command") == base["command"],
         "layout fallback is the exact common dispatcher")
    need(external(layout) == external(base) == external(parent),
         "unchanged complete external runtime bindings")

    # The existing repeat router selects 226, then its unchanged fallback
    # selects expand 225. All other requests now reach the complete parent
    # dispatcher, including its existing automatic-backward routing.
    additions = dict(added)
    additions[FALLBACK] = rename(parent["command"], "command", FALLBACK)
    tail = b"".join(additions.values())
    need(sources["parent"].count(parent["command"]) == 1, "single parent dispatcher")
    source = sources["parent"].replace(parent["command"], layout["command"], 1) + tail
    current = functions(source)
    need(len(current) == len(parent) + 19 and set(current) == set(parent) | set(added),
         "whole combined function population")
    need([name for name in parent if current[name] != parent[name]] == ["command"],
         "every non-dispatch parent body unchanged")
    need([name for name in added if current[name] != added[name]] == [FALLBACK],
         "eighteen layout helper bodies unchanged")
    need(source[:-len(tail)].replace(layout["command"], parent["command"], 1)
         == sources["parent"], "complete parent byte-for-byte inverse")
    need(rename(current[FALLBACK], FALLBACK, "command") == parent["command"],
         "entire parent dispatch is retained")
    need(external(current) == external(parent), "no new external runtime dependency")
    for name, path in paths.items():
        need(read(path) == sources[name], "complete input unchanged: " + name)
    report = dict(schema="heptatorch.layout-autograd.source.v1", status="PASS_COMPLETE_SOURCE_COMPOSITION",
                  functions=len(current), parent_functions=len(parent), added_functions=list(added),
                  changed_parent_functions=["command"], unchanged_parent_functions=len(parent)-1,
                  unchanged_layout_helpers=18, complete_parent_inverse=True,
                  complete_parent_dispatch_retained=True, native_executed=False,
                  runtime_qualified=False, full_pytorch_rewrite_complete=False,
                  default_runtime_changed=False, source=identity(source),
                  inputs={name: dict(path=str(paths[name]), **identity(raw)) for name, raw in sources.items()})
    return source, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parent", "common-parent", "layout-source", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__, "run without Python optimization")
    source, report = compose(args.parent, args.common_parent, args.layout_source)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({k: report[k] for k in ("status", "functions", "source", "complete_parent_inverse")}))


if __name__ == "__main__":
    main()
