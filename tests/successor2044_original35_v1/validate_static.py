#!/usr/bin/env python3
"""Check complete original35 source bridges; start no runtime or compiler."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def need(ok, rule):
    if not ok:
        raise AssertionError(rule)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest())


def read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(),
         "ordinary single-link source")
    raw = path.read_bytes()
    after = path.lstat()
    identity = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns, s.st_nlink)
    need(identity(before) == identity(after) and len(raw) == before.st_size, "stable full source read")
    if expected is not None:
        actual = pin(raw)
        need(all(actual[k] == v for k, v in expected.items() if k in actual),
             "complete exact source identity: " + str(path))
    return raw


def function(raw, name):
    tree = ast.parse(raw)
    nodes = [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == name]
    need(len(nodes) == 1, "one complete original function")
    node = nodes[0]
    need(not node.decorator_list, "original selected function has no decorators")
    return b"".join(raw.splitlines(keepends=True)[node.lineno - 1:node.end_lineno]).rstrip(b"\n") + b"\n"


def edits(before, after, rows):
    current = before.decode("utf-8")
    for row in rows:
        count = row.get("count", 1)
        need(current.count(row["before"]) == count, "whole original edit occurrence")
        current = current.replace(row["before"], row["after"])
    need(current.encode() == after, "complete forward derivation")
    for row in reversed(rows):
        count = row.get("count", 1)
        need(current.count(row["after"]) == count, "whole derived inverse occurrence")
        current = current.replace(row["after"], row["before"])
    need(current.encode() == before, "complete original byte inverse")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expected-contract-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated no-site source validation")
    contract_raw = read(HERE / "source-contract.json", {"sha256": args.expected_contract_sha256})
    contract = json.loads(contract_raw)
    need(contract["schema"] == "heptatorch.successor2044.inherited-original35-source.v1"
         and contract["scope"] == dict(groups=["current35"], cases=35, frames=6344,
             compared_values=2590274, positive_controls=4, negative_controls=18,
             preserved_explicit_state_version_differences=283),
         "complete unchanged original35 plan")
    sources, repository = {}, {}
    for name, expected in contract["runtime_files"].items():
        need(Path(name).name == name and name != "source-contract.json", "fixed local source name")
        sources[name] = read(HERE / name, expected)
    actual = set()
    for path in HERE.iterdir():
        if path.suffix in (".py", ".json"):
            read(path)
            actual.add(path.name)
    need(actual == set(sources) | {"source-contract.json"}, "complete noncircular local source population")
    for relative, expected in contract["repository_inputs"].items():
        path = Path(relative)
        need(not path.is_absolute() and ".." not in path.parts and str(path) == relative,
             "canonical fixed repository dependency")
        repository[relative] = read(ROOT / relative, expected)
    derived = json.loads(sources["derivation.json"])
    results = {}
    for row in derived["whole_module_derivations"]:
        old = repository[row["parent_path"]]
        new = sources[row["name"]]
        need(old == row["before"]["text"].encode() and new == row["after"]["text"].encode()
             and pin(old) == {k: row["before"][k] for k in pin(old)}
             and pin(new) == {k: row["after"][k] for k in pin(new)}, "all whole module endpoints")
        edits(old, new, row["edits"])
        results[row["name"]] = dict(whole_forward=True, whole_inverse=True, edits=len(row["edits"]))
    for name, row in derived["unchanged_modules"].items():
        need(sources[name] == repository[row["parent_path"]]
             and pin(sources[name]) == row["pin"], "entire retained original module: " + name)
    reader_spec = derived["physical_reader"]
    old_reader = repository["tests/current_runtime_admission.py"]
    need(pin(old_reader) == reader_spec["before_parent"], "original full physical reader")
    reader = sources["admission35.py"]
    expected_reader = reader_spec["new_import_prefix"].encode()
    expected_reader += b"\n\n".join(function(old_reader, row["name"]) for row in reader_spec["whole_functions"])
    need(expected_reader == reader, "complete six-function physical reader construction")
    for row in reader_spec["whole_functions"]:
        need(function(reader, row["name"]) == function(old_reader, row["name"]) == row["text"].encode()
             and pin(function(reader, row["name"])) == row["pin"], "full original reader predicate")
    need([node.name for node in ast.parse(reader).body if isinstance(node, ast.FunctionDef)]
         == [row["name"] for row in reader_spec["whole_functions"]], "exact original reader functions")
    qualifier_spec = derived["outer_qualifier"]
    old_qualifier = repository["tests/successor2044_inherited_v1/qualify270.py"]
    new_qualifier = sources["qualify35.py"]
    need(pin(old_qualifier) == qualifier_spec["parent"], "entire qualifier ancestor")
    for row in qualifier_spec["unchanged_whole_helpers"]:
        need(function(old_qualifier, row["name"]) == function(new_qualifier, row["name"])
             == row["text"].encode() and pin(function(new_qualifier, row["name"])) == row["pin"],
             "complete retained exclusive-write/source/supervision helper")
    for before_key, after_key, name in (("contract_before", "contract_after", "contract"),
                                        ("runner_before", "runner_after", "read_runner")):
        need(function(old_qualifier, name) == qualifier_spec[before_key].encode()
             and function(new_qualifier, name) == qualifier_spec[after_key].encode(),
             "complete qualifier boundary adaptation")
    need(pin(new_qualifier) == qualifier_spec["after"], "complete new qualifier identity")
    edits(old_qualifier, new_qualifier, qualifier_spec["whole_module_edits"])
    python_files = []
    for name, raw in sources.items():
        if name.endswith(".py"):
            ast.parse(raw, filename=str(HERE / name))
            compile(raw, str(HERE / name), "exec", dont_inherit=True, optimize=0)
            python_files.append(name)
    sys.path.insert(0, str(HERE))
    from binding import Inputs
    import source_bridge
    import constructor_transition
    import observer
    inputs = Inputs()
    candidate_path = ROOT / "tools/current_runtime/transpose_copy168_bool2044_v1/aggregate.hepta"
    candidate = read(candidate_path)
    bodies = source_bridge.functions(candidate, 2044)
    # This is a declared source identity for static checks, not a fabricated
    # cold report and not runtime admission. No build object or ELF is opened.
    declared_source_identity = dict(source_sha256=source_bridge.SOURCE,
        native_sha256=source_bridge.IMAGE, functions=2044, units_planned=37)
    ancestor, domain, relation = source_bridge.source_domain(declared_source_identity, bodies, inputs)
    profile = json.loads(repository["tests/tensor_to_frozen35_accounting/profile.json"])
    constructor_pins, constructor_proof = constructor_transition.checked_transition(
        declared_source_identity, bodies, profile["function_pins"], observer.CONSTRUCTORS, inputs=inputs)
    view_pins, view_proof = source_bridge.checked_viewinfo(
        declared_source_identity, bodies, profile["function_pins"], observer.VIEWINFO_ROOT_FUNCTIONS, inputs)
    need(len(constructor_pins) == 20 and len(view_pins) == 6
         and relation["recorded_domain_pass"] is None
         and constructor_proof["historical_profile_used_only_for_source_inverse"] is True,
         "explicit old-source/current-source distinction with no runtime credit")
    # Configure only the read-only Owner adapter in its original Python module.
    # pin_profile, the only closure that reads an ELF, is never invoked here.
    unused_directory = HERE / "__source_validation_never_materialized_build__"
    need(not unused_directory.exists() and not unused_directory.is_symlink(), "no fake build directory")
    configured, adaptation = observer.configure(declared_source_identity, bodies, unused_directory, inputs)
    need(adaptation["decoder_entire_inverse_AST_equals_original"]
         and adaptation["general_snapshot_and_transition_predicates_unchanged"]
         and adaptation["full_84_word_snapshots"]
         and adaptation["viewinfo_accounting"]["functions"],
         "complete original Owner adapter and inverse AST, without a captured snapshot")
    need(inputs.recheck() == [], "all source-only imports and dependencies unchanged")
    need(read(HERE / "source-contract.json") == contract_raw, "whole final contract unchanged")
    for name, raw in sources.items():
        need(read(HERE / name) == raw, "whole final local source unchanged")
    for relative, raw in repository.items():
        need(read(ROOT / relative) == raw, "whole final repository input unchanged")
    result = dict(schema="heptatorch.successor2044.inherited-original35-static.v1",
        status="PASS_SOURCE_DERIVATIONS_ONLY", whole_module_inverses=results,
        unchanged_modules=sorted(derived["unchanged_modules"]),
        full_original_reader_functions=[row["name"] for row in reader_spec["whole_functions"]],
        Python_AST_and_compile_only=sorted(python_files),
        local_source_files=len(sources) + 1, repository_source_files=len(repository),
        source_relation=relation, constructor_source_proof=constructor_proof,
        actual_source_constructor_pins=constructor_pins, actual_source_viewinfo_pins=view_pins,
        complete_adapter_source=adaptation,
        cases_not_executed=35, frames_not_executed=6344, controls_not_executed=22,
        original_all35_group_cases_not_qualified=16365, F64_view_not_executed=1124,
        cold_executed=False, native_executed=False, Torch_executed=False,
        recorded_snapshot_source_domain_not_executed=True)
    output = args.output.absolute()
    need(not output.exists() and not output.is_symlink()
         and output.parent.resolve(strict=True) == output.parent, "new canonical static result")
    with output.open("xb") as stream:
        stream.write((json.dumps(result, sort_keys=True, indent=2) + "\n").encode())
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
