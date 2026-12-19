"""Bind frozen getter requests to the actual public13 mode, with whole inverses."""
import ast
import hashlib
import json
from pathlib import Path
import re
import shutil
import sys

HERE = Path(__file__).resolve().parent
FUNCTION = re.compile(rb"^(fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]* entry\([A-Za-z_][A-Za-z_0-9]*\)\n.*?^end\n)", re.M | re.S)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def need(ok, message):
    if not ok:
        raise ValueError("explicit original76 getter wire: " + message)

def dump(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")

def checked(path, row):
    raw = path.read_bytes()
    need(len(raw) == row["bytes"] and sha(raw) == row["sha256"], "complete pinned source: " + str(path))
    return raw

def derive(original, row):
    executed = original
    for item in row["edits"]:
        before, after = item["before"].encode(), item["after"].encode()
        need(executed.count(before) == item["count"] and after not in executed,
             "exact finite whole-source edit count")
        executed = executed.replace(before, after)
    reversed_source = executed
    for item in reversed(row["edits"]):
        before, after = item["before"].encode(), item["after"].encode()
        need(reversed_source.count(after) == item["count"], "exact inverse anchor count")
        reversed_source = reversed_source.replace(after, before)
    need(reversed_source == original, "whole original reader inverse bytes")
    need(len(executed) == row["bytes"] and sha(executed) == row["sha256"], "entire declared executed source")
    compile(executed, "explicit-getter-source", "exec", dont_inherit=True, optimize=0)
    original_tree = ast.parse(original)
    inverse_tree = ast.parse(reversed_source)
    need(ast.dump(original_tree, include_attributes=False) == ast.dump(inverse_tree, include_attributes=False),
         "all original statements and assertions recovered")
    # Every public request edit is in a method named snapshot. No constructor,
    # arithmetic, backward, weak reference, transport, or comparison routine is edited.
    candidates = [n for n in ast.walk(original_tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    seen = 0
    for call in ast.walk(original_tree):
        if not isinstance(call, ast.Call) or not isinstance(call.func, ast.Attribute) or call.func.attr != "one":
            continue
        if len(call.args) != 2 or not isinstance(call.args[0], ast.Constant) or call.args[0].value != 13:
            continue
        if not isinstance(call.args[1], ast.Name) or call.args[1].id != "token":
            continue
        segment = ast.get_source_segment(original.decode(), call)
        if segment != "self.n.one(13, token)":
            continue
        enclosing = sorted((f for f in candidates if f.lineno <= call.lineno <= f.end_lineno),
                           key=lambda f: f.end_lineno - f.lineno)
        need(enclosing and enclosing[0].name == "snapshot", "only explicit semantic getter sites")
        seen += 1
    request_count = sum(e["count"] for e in row["edits"] if e["before"] == "self.n.one(13, token)")
    need(seen == request_count, "all selected getter sites accounted for")
    return executed

def source_gate():
    need(__debug__ and not sys.flags.optimize, "all original and adapter assertions enabled")
    policy = json.loads((HERE / "policy.json").read_bytes())
    source_lock = json.loads((HERE / "source-lock.json").read_bytes())
    for relative, row in source_lock["files"].items():
        complete = checked(HERE / relative, row)
        if relative.endswith(".py"):
            compile(complete, str(HERE / relative), "exec", dont_inherit=True, optimize=0)
    evidence = []
    for relative, row in policy["derived"].items():
        original = checked(HERE / "basis" / relative, policy["originals"][relative])
        actual = derive(original, row)
        need(checked(HERE / "derived" / relative, row) == actual, "physical executed source equals complete derivation")
        evidence.append(dict(path=relative, original=policy["originals"][relative],
                             executed=dict(bytes=len(actual), sha256=sha(actual)),
                             edits=row["edits"], whole_file_inverse_exact=True,
                             all_original_assertions_and_expected_values_unchanged=True))
    checked(HERE / "basis/runner/run.py", policy["originals"]["runner/run.py"])
    for name, row in policy["native_bodies"].items():
        checked(HERE / "native" / (name + ".hepta"), row)
    need(policy["case_counts"] == dict(view26=26, scalar32=32, view14=14, input4=4),
         "all four complete populations")
    return policy, evidence

def apply(repository, directory, out, bind, original_frozen_sources):
    policy, evidence = source_gate()
    for path in sorted(HERE.rglob("*")):
        if path.is_file():
            bind(path)
    # First execute the original frozen-source admission and both old format edits.
    configuration, frozen, dependencies, observer = original_frozen_sources(out, bind)
    need([r["cases"] for r in configuration["suites"]] == [26, 32, 14, 4], "unaltered original case plan")
    for path in sorted(frozen.iterdir()):
        if path.is_file():
            bind(path)
    raw = bind(directory / "runtime.hepta", policy["source_sha256"])
    bind(directory / "heptatorch", policy["native_sha256"])
    bind(directory / "build.json", policy["build_sha256"])
    bodies = {n.decode(): b for b, n in FUNCTION.findall(raw)}
    need(len(bodies) == 3632, "whole actual retained800 compiled source")
    for name, row in policy["native_bodies"].items():
        need(name in bodies and len(bodies[name]) == row["bytes"] and sha(bodies[name]) == row["sha256"],
             "actual complete public getter body: " + name)
        need(bodies[name] == bind(HERE / "native" / (name + ".hepta")), "physical source and pinned getter body")
    target = out / "explicit-getter-readers"
    target.mkdir()
    support_dir = out / "explicit-getter-support"
    support_dir.mkdir()
    for relative, row in policy["derived"].items():
        name = Path(relative).name
        original_path = dependencies[name] if relative.startswith("support/") else frozen / name
        original = bind(original_path, policy["originals"][relative]["sha256"])
        need(original == (HERE / "basis" / relative).read_bytes(), "complete frozen original input retained")
        executed = derive(original, row)
        destination = (support_dir if relative.startswith("support/") else target) / name
        destination.write_bytes(executed)
        bind(destination, row["sha256"])
        if relative.startswith("support/"):
            dependencies[name] = destination
    dump(out / "explicit-getter-binding.json", dict(
        schema=policy["schema"], status="SOURCE_BOUND_PENDING_NATIVE_EXECUTION",
        source_sha256=policy["source_sha256"], native_sha256=policy["native_sha256"],
        original_frozen_directory=str(frozen), actual_reader_directory=str(target),
        actual_support_directory=str(support_dir), evidence=evidence,
        whole_original_frozen_sources_function_executed=True,
        original_reference_and_probe_and_all_comparison_expectations_unchanged=True,
        original_protocol_and_observer_and_owner_transport_unchanged=True,
        only_runtime_binding="frozen_sources result selects explicitly derived getter readers",
        ordinary_metadata_reads_still_mode0=True, actual_gradfn_and_edge_getters_mode=1,
        original_15_failed_cases_not_reclassified=True, old_pass_transferred=False,
        native_executed=False, Torch_executed=False, full_pytorch_rewrite_complete=False))
    bind(out / "explicit-getter-binding.json")
    return configuration, target, dependencies, observer
