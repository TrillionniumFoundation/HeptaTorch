#!/usr/bin/env python3
"""Preserve complete historical source gates and explicit current3777 derivations."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path, PurePosixPath
import sys
import textwrap
import traceback
import types

HERE = Path(__file__).resolve().parent
COMMON_SHA = "73ec98140a33a5e67bd5abf6c9bd6cd226c0541b847011559145a5eb75bea10b"
_common_path = HERE / "common.py"
_common_raw = _common_path.read_bytes()
if hashlib.sha256(_common_raw).hexdigest() != COMMON_SHA:
    raise ValueError("entire current application common")
_spec = importlib.util.spec_from_file_location("main3777_application_source_common", _common_path)
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)
if _common_path.read_bytes() != _common_raw:
    raise ValueError("same common after import")


def relative(root, name):
    p = PurePosixPath(name)
    G.need(type(name) is str and name and not p.is_absolute() and p.as_posix() == name
           and "\\" not in name and all(x not in ("", ".", "..") for x in p.parts),
           "canonical relative source")
    result = root.joinpath(*p.parts)
    G.need(result.is_relative_to(root), "contained fixed source")
    return result


def write_once(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        G.need(stream.write(raw) == len(raw), "complete independent source copy")
    G.need(G.C.read(path)[0] == raw, "complete copy readback")
    return G.identity(raw)


def function_sources(raw):
    source = raw.decode("utf-8")
    tree = ast.parse(source)
    rows = {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            G.need(node.name not in rows and not node.decorator_list, "complete undecorated definitions")
            rows[node.name] = ast.get_source_segment(source, node).encode("utf-8")
    return rows


def replay_file(raw, rows):
    original = raw
    record = []
    for row in rows:
        before, after = row["before"].encode("utf-8"), row["after"].encode("utf-8")
        G.need(before and after and before != after and G.identity(raw) == row["original"],
               "complete original source")
        positions = []
        at = 0
        while True:
            at = raw.find(before, at)
            if at < 0:
                break
            positions.append(at)
            at += len(before)
        G.need(positions == row["source_offsets"] and len(positions) == row["count"],
               "all source occurrence coordinates")
        changed = raw.replace(before, after)
        G.need(changed.count(after) == row["count"] and G.identity(changed) == row["current"]
               and changed.replace(after, before) == raw, "whole forward and global inverse")
        inverse = changed
        for at in reversed(row["target_offsets"]):
            G.need(inverse[at:at + len(after)] == after, "complete target coordinates")
            inverse = inverse[:at] + before + inverse[at + len(after):]
        G.need(inverse == raw, "whole coordinate inverse")
        record.append(dict(original=row["original"], current=row["current"],
                           complete_before=row["before"], complete_after=row["after"],
                           source_offsets=row["source_offsets"], target_offsets=row["target_offsets"],
                           whole_forward=True, whole_global_inverse=True, whole_coordinate_inverse=True))
        raw = changed
    return raw, dict(original=G.identity(original), current=G.identity(raw), complete_edits=record)


def historical_gate(args, value, reads, output):
    origin = value["historical_application"]
    checkout = value["historical_source_checkout"]
    G.need(value["profile_name"] == "bool25"
           and checkout["publication"] == origin["publication"] == "18f0367eec1feb33136857abf5932028988214ad"
           and checkout["path"] == ".toolchain/main3777-bool25-historical"
           and checkout["namespace"] == origin["namespace"] == "tests/bool_not25_existing_images3435_v1",
           "one exact separate historical Bool25 source checkout")
    historical_root = args.historical_bool25_root
    G.need(historical_root != args.producer_root
           and historical_root == relative(args.producer_root, checkout["path"]).resolve(strict=True),
           "actual CLI names the independent immutable historical checkout")
    prefix = origin["namespace"] + "/"
    historical_namespace_inputs = {path: pin for path, pin in value["historical_inputs"].items() if path.startswith(prefix)}
    G.need(len(historical_namespace_inputs) == 29 and historical_namespace_inputs == checkout["complete_namespace_inputs"],
           "all29 original namespace files retain their exact full identities")
    historical_here = relative(historical_root, origin["namespace"])
    G.need({p.name for p in historical_here.iterdir()} == {path[len(prefix):] for path in historical_namespace_inputs}
           and all("/" not in path[len(prefix):] for path in historical_namespace_inputs),
           "complete immutable historical namespace without extra or missing files")
    current_repaired = {}
    G.need(len(checkout["current_repaired_inputs"]) == 5
           and set(checkout["current_repaired_inputs"]) <= set(historical_namespace_inputs),
           "exact five current repaired files are separately preserved")
    for path, pin in sorted(checkout["current_repaired_inputs"].items()):
        current_repaired[path] = G.identity(reads.bind(relative(args.producer_root, path), pin))
    root = output / "historical-root"
    root.mkdir()
    copied = {}
    for path, pin in sorted(value["historical_inputs"].items()):
        source_root = historical_root if path.startswith(prefix) else args.producer_root
        original = relative(source_root, path)
        raw = reads.bind(original, pin)
        target = relative(root, path)
        write_once(target, raw)
        copied[path] = dict(identity=pin, original_path=str(original), copied_path=str(target),
                            original_physical=reads.rows[str(original)]["physical"],
                            copied_physical=G.C.read(target)[1])
    old_here = relative(root, origin["namespace"])
    old_contract = G.parse(G.C.read(old_here / "contract.json")[0])
    G.need(G.identity(G.C.read(old_here / "contract.json")[0]) == origin["contract"]
           and {p.name for p in old_here.iterdir()} == set(old_contract["local_inputs"]) | {"contract.json"},
           "exact original namespace without new helpers or reports")
    path = old_here / "check.py"
    source = G.C.read(path)[0]
    expected = old_contract["local_inputs"]["check.py"]
    G.need(G.identity(source) == expected, "exact complete original checker")
    module = types.ModuleType("immutable_original_application_source_check")
    module.__file__ = str(path)
    code = compile(source, str(path), "exec", dont_inherit=True, optimize=0)
    exec(code, module.__dict__)
    codes = {c.co_name: c for c in code.co_consts if isinstance(c, types.CodeType)}
    G.need(module.main.__code__ is codes["main"] and G.C.read(path)[0] == source,
           "actual original main CodeType")
    old_output = output / "historical-check"
    argv = [str(path), "--output", str(old_output)]
    if value["profile_name"] == "original94":
        argv += ["--original-root", str(args.original_root), "--reference-source", str(args.reference_source)]
    elif value["profile_name"] == "saved6_22":
        argv += ["--baseline", str(args.baseline), "--producer-root", str(root)]
    else:
        G.need(value["profile_name"] == "bool25", "only three fixed original gates")
    old_argv = sys.argv
    try:
        sys.argv = argv
        result = module.main()
        G.need(result in (None, 0), "original checker normal success return")
    finally:
        sys.argv = old_argv
    report_path = old_output / origin["report"]
    report_raw = G.C.read(report_path)[0]
    report = G.parse(report_raw)
    G.need(report["status"] == origin["success_status"] and report["native_executed"] is False
           and report.get("Torch_executed", report.get("Torch_executed_this_run")) is False,
           "complete successful historical source check only")
    for path, row in copied.items():
        G.need(reads.bind(Path(row["original_path"]), row["identity"]) ==
               G.C.read(Path(row["copied_path"]))[0], "every source and copy unchanged")
    return dict(original_publication=origin["publication"], original_contract=origin["contract"],
                complete_historical_source_checkout=dict(publication=checkout["publication"],
                    path=str(historical_root), namespace=origin["namespace"],
                    complete_namespace_inputs=historical_namespace_inputs, current_repaired_inputs=current_repaired,
                    original_namespace_files=29, current_repaired_files_preserved=5),
                original_check=expected, invocation=list(argv), original_main_invoked_in_same_process=True,
                argv_restored=sys.argv is old_argv, complete_input_copies=copied,
                complete_original_report=report, complete_original_report_identity=G.identity(report_raw),
                native_executed=False, Torch_executed=False)


def execute(args, output, reads):
    value = G.source_inventory(reads)
    G.need({p.name for p in HERE.iterdir()} == set(value["local_inputs"]) | {"contract.json"},
           "entire current namespace")
    provenance = G.parse(reads.bind(HERE / "source-provenance.json",
                                   value["local_inputs"]["source-provenance.json"]))
    G.need(provenance["schema"] == "heptatorch.main3777.application-source-provenance.v1"
           and provenance["source"] == value["source"] and provenance["profile"] == value["profile_name"],
           "fixed current source and profile")
    categories = [set(provenance[key]) for key in ("complete_file_derivations", "complete_unchanged_files", "complete_authored_files")]
    G.need(not any(categories[a] & categories[b] for a in range(3) for b in range(a + 1, 3))
           and set.union(*categories) == set(value["local_inputs"]) - {"source-provenance.json"},
           "every full current input has exactly one source origin")
    for name, pin in provenance["complete_authored_files"].items():
        G.need(pin == value["local_inputs"][name] and G.identity(reads.bind(HERE / name, pin)) == pin,
               "entire separately authored current source input")
    old = historical_gate(args, value, reads, output)
    inverses = {}
    for name, chain in provenance["complete_file_derivations"].items():
        parent = chain["parent"]
        raw = reads.bind(relative(args.producer_root, parent["path"]), parent["identity"])
        current, proof = replay_file(raw, chain["edits"])
        G.need(current == reads.bind(HERE / name, value["local_inputs"][name]),
               "entire new source from its complete parent: " + name)
        inverses[name] = proof
    unchanged = {}
    for name, parent in provenance["complete_unchanged_files"].items():
        raw = reads.bind(relative(args.producer_root, parent["path"]), parent["identity"])
        G.need(raw == reads.bind(HERE / name, value["local_inputs"][name]), "complete unchanged file")
        unchanged[name] = G.identity(raw)
    protected = {}
    for name, names in provenance["complete_unchanged_definitions"].items():
        parent = provenance["complete_definition_parents"][name]
        before = function_sources(reads.bind(relative(args.producer_root, parent["path"]), parent["identity"]))
        after = function_sources(reads.bind(HERE / name, value["local_inputs"][name]))
        protected[name] = {}
        for definition in names:
            G.need(before[definition] == after[definition], "complete definition: " + name + ":" + definition)
            protected[name][definition] = G.identity(after[definition])
    compiled, executed = {}, {}
    for name, pin in value["local_inputs"].items():
        raw = reads.bind(HERE / name, pin)
        if name.endswith(".py"):
            code = textwrap.dedent(raw.decode("utf-8")) if name == "historical-reference-block.py" else raw
            compile(code, str(HERE / name), "exec", dont_inherit=True, optimize=0)
            compiled[name] = pin
    for name in provenance["complete_loadable_modules"]:
        _, executed[name] = G.local(name)
    bridge, bridge_code = G.local("source_binding.py")
    fixed = bridge.parse(reads.bind(HERE / "source-binding.json", value["local_inputs"]["source-binding.json"]))
    G.need(bridge.SOURCE == value["source"] and bridge.OWNER == value["required_Owner"]
           and bridge.INPUT == value["local_inputs"]["source-binding.json"],
           "new exact source/Owner bridge; whole HIA checked by actual cold reader")
    if value["profile_name"] != "original94":
        memory, _ = G.local("observer.py")
        G.need(memory.SOURCE_ABI == fixed["complete_original69"] and memory.SOURCE == value["source"]
               and memory.CURRENT_RECORD == fixed["complete_record_current"]["raw"],
               "original69 complete bodies plus only current MSE record extension")
        cases, _ = G.local("cases.py")
        fixture = cases.load()
        G.need(fixture == G.parse(reads.bind(HERE / "fixtures.json",
                                            value["local_inputs"]["fixtures.json"])), "complete real fixture")
        if value["profile_name"] == "saved6_22":
            policy, _ = G.local("prefix-policy.py")
            G.need(fixture["native_target"] == policy.SOURCE == value["fixture_origin_source"]
                   and len(fixture["cases"]) == 22,
                   "historical fixture origin preserved; actual runtime bound separately")
    return dict(schema="heptatorch.main3777.complete-application-source-admission.v1",
                status="PASS_COMPLETE_CURRENT3777_APPLICATION_SOURCE_ONLY",
                profile=value["profile_name"], source=value["source"], required_Owner=value["required_Owner"],
                complete_original_source_gate=old, complete_current_source_derivations=inverses,
                complete_unchanged_original_files=unchanged, complete_unchanged_original_definitions=protected,
                complete_compiled_Python=compiled, complete_loaded_CodeTypes=executed,
                complete_source_bridge_code=bridge_code, complete_source_bridge_input=bridge.INPUT,
                current_source_and_images_checked_by_later_cold_reader=True,
                actual_current_runtime=None, complete_inputs=reads.unchanged(),
                HIA_executed=False, compiler_executed=False, native_executed=False, Torch_executed=False,
                qualification="HOLD")


def main():
    G.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
           and not sys.flags.optimize and sys.implementation.name == "cpython"
           and sys.version_info[:2] == (3, 12), "CPython3.12 -I -S -B source-only gate")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("baseline", "producer-root", "original-root", "reference-source", "historical-bool25-root", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    for name in ("baseline", "producer_root", "original_root", "reference_source", "historical_bool25_root"):
        setattr(args, name, getattr(args, name).resolve(strict=True))
    output = args.output.absolute()
    G.need(not output.is_relative_to(G.ROOT) and not output.exists(), "new source evidence outside source tree")
    output.mkdir(parents=True, exist_ok=False)
    reads = G.Reads()
    result = dict(schema="heptatorch.main3777.complete-application-source-admission.v1",
                  status="FAIL_CURRENT3777_APPLICATION_SOURCE", native_executed=False,
                  Torch_executed=False, qualification="HOLD")
    try:
        result = execute(args, output, reads)
    except BaseException as error:
        result["failure"] = dict(type=type(error).__name__, message=str(error))
        write_once(output / "failure.txt", traceback.format_exc().encode("utf-8"))
        raise
    finally:
        result["captured_inputs"] = dict(sorted(reads.rows.items()))
        G.dump(output / "report.json", result)
        print(json.dumps({key: result[key] for key in ("status", "native_executed", "Torch_executed", "qualification")}),
              flush=True)


if __name__ == "__main__":
    main()
