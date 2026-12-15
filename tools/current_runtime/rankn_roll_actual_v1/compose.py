#!/usr/bin/env python3
"""Compose a reversible actual-reference correction over the frozen whole2122 roll source."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT_SHA = "fabb8559638c029fa98da9aad02eeade9d8912722d01eb4f8ab3dd1b3067b516"
COMMON_SHA = "ba5b32843df5d62b846b7f34de3d43f311bfa5511561d4ba0dea222b543d50ae"
GIT = "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
FALLBACK = "rankn_roll_actual228_previous_command"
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
    stable = lambda v: (v.st_dev, v.st_ino, v.st_mode, v.st_size, v.st_mtime_ns, v.st_ctime_ns)
    need(stable(before) == stable(after) and len(raw) == before.st_size, "unchanged whole input")
    return raw


def functions(raw):
    rows = list(FUNCTION.finditer(raw))
    result = {m[1].decode(): m[0] for m in rows}
    need(len(result) == len(rows) == len(re.findall(rb"^fn ", raw, re.M)), "unique complete HIA functions")
    return result


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def audit(current, external):
    callable_functions = dict(external)
    callable_functions.update(current)
    argc = {name: len(body.split(b"\n", 1)[0].split(b"(", 1)[1].split(b")", 1)[0].split(b","))
            if body.split(b"\n", 1)[0].split(b"(", 1)[1].split(b")", 1)[0] else 0
            for name, body in callable_functions.items()}
    calls = 0
    for name, body in current.items():
        assignments = re.findall(rb"^  ([A-Za-z_][A-Za-z0-9_]*):[A-Za-z0-9_]+ =", body, re.M)
        signatures = re.findall(rb"^block \w+\(([^\n]*)\)$", body, re.M)
        parameters = [p.split(b":")[0] for sig in signatures for p in sig.split(b",") if p]
        need(all(not sig or len(sig.split(b",")) <= 16 for sig in signatures), "block ABI bound: " + name)
        need(len(assignments + parameters) == len(set(assignments + parameters)), "whole-function unique SSA: " + name)
        for arguments, callee in re.findall(rb'call\(([^)\n]*)\) \{"function":"([^"]+)"\}', body):
            target = callee.decode()
            need(target in callable_functions and (len(arguments.split(b",")) if arguments else 0) == argc[target],
                 "complete resolved call ABI: " + name + " -> " + target)
            calls += 1
    return dict(functions=len(current), calls=calls, unique_ssa=True, full_call_arity=True,
                external_rng_functions=sorted(set(external) - set(current)), block_arguments_maximum=16)


def compose(parent):
    inputs = {}
    def capture(path):
        path = Path(path).resolve(strict=True)
        raw = read(path)
        inputs[str(path)] = dict(bytes=len(raw), sha256=sha(raw))
        return raw
    raw = capture(parent)
    old = functions(raw)
    need(sha(raw) == PARENT_SHA and len(old) == 2122, "exact whole2122 parent")
    need(not any("roll_actual228" in name for name in old), "fresh correction namespace")
    original = ROOT / "tools/current_runtime/rankn_roll_v1"
    capture(original / "author.py")
    frozen = load(original / "author.py", "actual_roll_frozen_author")
    for name, text in frozen.FUNCTIONS.items():
        need(capture(original / (name + ".hepta")) == old[name] == text.encode(),
             "entire unchanged original roll kernel: " + name)
    old_router = capture(original / "command.hepta")
    need(old_router == old["command"] == frozen.ROUTER.encode(), "exact original228 dispatcher")
    inherited_router = old["rankn_roll228_previous_command"].replace(
        b"fn rankn_roll228_previous_command(", b"fn command(", 1)
    original_suffix = old["rankn_roll228_previous_command"] + b"".join(old[n] for n in frozen.FUNCTIONS)
    need(raw.endswith(original_suffix), "complete original2122 additive suffix")
    common = raw[:-len(original_suffix)].replace(old_router, inherited_router, 1)
    need(sha(common) == COMMON_SHA and len(functions(common)) == 2102, "whole2122 inverse recovers exact2102")
    capture(HERE / "author.py")
    author = load(HERE / "author.py", "actual_roll_HIA_author")
    bodies, router_text = author.generated(old)
    need(len(bodies) == 7 and author.FALLBACK == FALLBACK, "exact seven-function correction inventory")
    expected_files = {name + ".hepta" for name in bodies} | {"command.hepta"}
    need({p.name for p in HERE.glob("*.hepta")} == expected_files, "whole explicit native file inventory")
    added = {}
    for name, text in bodies.items():
        body = capture(HERE / (name + ".hepta"))
        need(body == text.encode() and list(functions(body)) == [name], "complete derived HIA body: " + name)
        added[name] = body
    router = capture(HERE / "command.hepta")
    need(router == router_text.encode() and list(functions(router)) == ["command"], "whole correcting dispatcher")
    previous = old["command"].replace(b"fn command(", ("fn " + FALLBACK + "(").encode(), 1)
    suffix = previous + b"".join(added.values())
    need(raw.count(old["command"]) == 1, "one original dispatcher")
    source = raw.replace(old["command"], router, 1) + suffix
    current = functions(source)
    need(set(current) == set(old) | set(added) | {FALLBACK} and len(current) == 2130, "exact2130 inventory")
    need([name for name in old if current[name] != old[name]] == ["command"], "all2121 inherited non-dispatch bodies unchanged")
    need(source[:-len(suffix)].replace(router, old["command"], 1) == raw, "complete2130 inverse recovers exact2122 bytes")
    rng = capture(ROOT / "tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta")
    need(sha(rng) == "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865", "whole original rng ABI provider")
    source_audit = audit(current, functions(rng))
    upstream = json.loads(capture(HERE / "upstream/sources.json"))
    need(upstream["repository"] == "pytorch/pytorch" and upstream["commit"] == GIT
         and len(upstream["files"]) == 5, "fixed original official correction sources")
    for row in upstream["files"]:
        body = capture(ROOT / row["repo_path"])
        blob = hashlib.sha1(b"blob " + str(len(body)).encode() + b"\0" + body).hexdigest()
        need(blob == row["git_blob"] and len(body) == row["bytes"] and sha(body) == row["sha256"],
             "complete original official Git blob: " + row["path"])
    capture(Path(__file__))
    for name, recorded in inputs.items():
        observed = read(name)
        need(recorded == dict(bytes=len(observed), sha256=sha(observed)), "all complete source inputs unchanged")
    report = dict(schema="heptatorch.rankn-roll-actual.source.v1", status="PASS_COMPLETE_SOURCE_INVERSE",
        functions=2130, parent_functions=2122, unchanged_parent_functions=2121,
        changed_parent_functions=["command"], added_functions=[FALLBACK, *added],
        parent_source_sha256=PARENT_SHA, source_sha256=sha(source), source_bytes=len(source),
        common2102_source_sha256=COMMON_SHA, complete_parent_inverse=True, complete_common2102_inverse=True,
        source_audit=source_audit, opcode=228, protocol_version=1, dtype_ids=[0, 1, 2, 4, 5, 6],
        maximum_rank=64, maximum_arguments=64, maximum_dimension=262144,
        maximum_aggregate_copy_elements=16777216, maximum_flattened_elements=262144,
        symint_inline_minimum=-(1 << 62), symint_heap_negative_values="argument refusal before allocation, including empty Tensor",
        flatten_result_is_public_view=False, flatten_temporary_root_reclaimed=True,
        storage_and_version_independent_from_input=True, inherited_frozen_files_modified=False,
        autograd=False, host_numerical_fallback=False, native_executed=False,
        parent_runtime_qualification_inherited=False, runtime_qualified=False,
        full_pytorch_rewrite_complete=False, upstream=upstream, inputs=inputs)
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
