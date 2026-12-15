#!/usr/bin/env python3
"""Compose explicit native roll228 onto the exact2102 source with a whole-byte inverse."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT_SHA = "ba5b32843df5d62b846b7f34de3d43f311bfa5511561d4ba0dea222b543d50ae"
GIT = "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
FALLBACK = "rankn_roll228_previous_command"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "ordinary complete source input: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    stable = lambda x: (x.st_dev, x.st_ino, x.st_mode, x.st_size, x.st_mtime_ns, x.st_ctime_ns)
    need(stable(before) == stable(after) and len(raw) == before.st_size, "stable complete source")
    return raw


def functions(raw):
    rows = list(FUNCTION.finditer(raw))
    result = {m[1].decode(): m[0] for m in rows}
    need(len(result) == len(rows) == len(re.findall(rb"^fn ", raw, re.M)), "unique complete HIA functions")
    return result


def compose(parent):
    inputs = {}
    def capture(path):
        path = Path(path).resolve(strict=True)
        raw = read(path)
        inputs[str(path)] = dict(bytes=len(raw), sha256=sha(raw))
        return raw
    raw = capture(parent)
    old = functions(raw)
    need(sha(raw) == PARENT_SHA and len(old) == 2102, "exact complete2102 parent")
    need(not any("roll228" in name for name in old), "fresh roll helper namespace")
    need(not any(b'const() {"value":228}' in body for name, body in old.items()
                 if name == "command" or name.endswith("_command")), "wire228 is not routed in the whole parent")
    capture(HERE / "author.py")
    spec = importlib.util.spec_from_file_location("roll_explicit_HIA_author", HERE / "author.py")
    author = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(author)
    need(len(author.FUNCTIONS) == 19, "entire explicit nineteen-function kernel inventory")
    expected_files = {name + ".hepta" for name in author.FUNCTIONS} | {"command.hepta"}
    need({p.name for p in HERE.glob("*.hepta")} == expected_files, "exact native source file inventory")
    added = {}
    for name, expected in author.FUNCTIONS.items():
        body = capture(HERE / (name + ".hepta"))
        need(body == expected.encode() and list(functions(body)) == [name], "entire explicit native body: " + name)
        added[name] = body
    router = capture(HERE / "command.hepta")
    need(router == author.ROUTER.encode(), "whole explicit dispatcher")
    previous = old["command"].replace(b"fn command(", ("fn " + FALLBACK + "(").encode(), 1)
    suffix = previous + b"".join(added.values())
    need(raw.count(old["command"]) == 1, "one parent dispatcher")
    source = raw.replace(old["command"], router, 1) + suffix
    current = functions(source)
    need(set(current) == set(old) | set(added) | {FALLBACK} and len(current) == 2122, "exact2122 function inventory")
    need([name for name in old if current[name] != old[name]] == ["command"], "every inherited non-dispatch body unchanged")
    need(source[:-len(suffix)].replace(router, old["command"], 1) == raw, "complete byte-for-byte parent inverse")
    dependencies = set()
    for body in [router, previous, *added.values()]:
        calls = [c.decode() for c in re.findall(rb'\{"function":"([^"]+)"\}', body)]
        need(all(name in current for name in calls), "every native dependency resolved")
        dependencies.update(name for name in calls if name not in added and name != FALLBACK)
        assignments = re.findall(rb"^  ([A-Za-z_][A-Za-z0-9_]*):[A-Za-z0-9_]+ =", body, re.M)
        signatures = re.findall(rb"^block \w+\(([^\n]*)\)$", body, re.M)
        parameters = [p.split(b":")[0] for sig in signatures for p in sig.split(b",") if p]
        need(all(len(sig.split(b",")) <= 16 for sig in signatures), "native block argument bound")
        need(len(assignments + parameters) == len(set(assignments + parameters)), "unique global SSA within each function")
    upstream = json.loads(capture(HERE / "upstream/sources.json"))
    need(upstream["repository"] == "pytorch/pytorch" and upstream["commit"] == GIT
         and len(upstream["files"]) == 7, "fixed official source identity population")
    for name, record in upstream["files"].items():
        body = capture(HERE / "upstream" / name)
        blob = hashlib.sha1(b"blob " + str(len(body)).encode() + b"\0" + body).hexdigest()
        need(blob == record["blob"] and len(body) == record["bytes"] and sha(body) == record["sha256"],
             "complete original official Git blob: " + name)
    license_raw = capture(HERE / "upstream/LICENSE")
    need(sha(license_raw) == "bd018feef8825e88181c84eb7e3aa4eafb8f08a20d9fd6ef948569610c4a3e43", "original upstream license")
    cat = capture(ROOT / "tools/current_runtime/rankn_unfold_v1/upstream/TensorShape.cpp")
    need(sha(cat) == "ea89ebf0352140a392c29db196c010e8c715b9f98f774b47e8a25e0ca8d542ba", "complete fixed cat memory-format and copy dispatch source")
    capture(Path(__file__))
    for name, recorded in inputs.items():
        observed = read(name)
        need(recorded == dict(bytes=len(observed), sha256=sha(observed)), "complete source inputs unchanged")
    report = dict(schema="heptatorch.rankn-roll.source.v1", status="PASS_COMPLETE_SOURCE_INVERSE",
        functions=2122, parent_functions=2102, unchanged_parent_functions=2101,
        changed_parent_functions=["command"], added_functions=[FALLBACK, *added],
        parent_source_sha256=PARENT_SHA, source_sha256=sha(source), source_bytes=len(source),
        complete_parent_inverse=True, opcode=228, protocol_version=1, dtype_ids=[0, 1, 2, 4, 5, 6],
        maximum_rank=64, maximum_arguments=64, maximum_dimension=262144,
        maximum_aggregate_copy_elements=16777216, maximum_flattened_elements=262144,
        signed_subtraction_overflow="explicit native profile refusal; not an upstream error claim",
        flatten_returns_view_of_independent_internal_copy=True, repeated_dimensions="sequential",
        autograd=False, host_numerical_fallback=False, native_executed=False,
        parent_runtime_qualification_inherited=False, runtime_qualified=False,
        full_pytorch_rewrite_complete=False, dependencies=sorted(dependencies), upstream=upstream, inputs=inputs)
    return source, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source, report = compose(args.parent)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: report[k] for k in ("status", "functions", "parent_functions", "source_sha256", "opcode")}))


if __name__ == "__main__":
    main()
