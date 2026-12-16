#!/usr/bin/env python3
"""Admit unchanged original typed-detach predicates on the exact canonical2483 image."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PARENT = "tools/current_runtime/rankn_kernels_original35_v1/typed_detach_successors.py"
PARENT_SHA = "b18fd909db2745709a88b16de8da95718c6993059cabd9a50db8db67d2f17bb6"
DERIVED_SHA = "a57b6d0cda2c36cf54b4b195f088a524f4940be675a9cb6b8d0e603d361a11df"
LEGACY_INTEGRATION = "tools/current_runtime/rankn_kernels_original35_v1/typed_detach_integration.py"
LEGACY_INTEGRATION_SHA = "14b81bb1c2221160d558d596b2e7f49944e23f8e0163f3c11779977d42d44c61"
BUILD_READER = "tests/canonical_leaf2483_original95_v1/build_binding.py"
BUILD_READER_SHA = "853844fc1b6c375480330f34e8485b0e0d6207d06a94a90165e1475eacbd6b1c"
SOURCE_SHA = "43783e6332706cbf05d57f882d552b915d7a479070c93e752041e019709b7284"
IMAGE_SHA = "acd5a359169744d85c2456abcf98860aca0c9edf2d7c3073089ce345b85243dd"
ORIGINAL_SOURCE_SHA = "d764c800fd50f693ae33e65999eb9603399e2245952535eda51eaca0240ed180"
ORIGINAL_IMAGE_SHA = "aecf086a4ea89c4fc0f256f60639f2b5bd610dc9bf37122f7fb0e6ecd58096c0"
ORIGINAL_BODY_PINS = {
    "detach": "2eb1066aeb5d80662528c227afabb51e0de14ec65a65d27b44905bd128a58406",
    "bind_alias": "62394d53ec998d34e4241bea1ec282b1cb090c8c6ad1a8ea9d4d9616e89283e5",
    "data_alias": "e5df04cee4583a2d9d5344a83e472123efabfffd9c4d201351da22e26683bd0a",
}
CURRENT_DATA_ALIAS_SHA = "baec9e87e08393d34871d5846faeb7d97776883aabc5db55ed5f03912dbd47ad"
CURRENT_DATA_ALIAS = "tests/current_data_alias_v1/frozen/data_alias.hepta"
REFERENCE = "tests/rankn_kernels_original35/typed_detach_reference"
METHODS = ("observe", "frame", "companion", "success", "prepare_entry")
PREDICATES = {"need", "Memory", "verify_creation", "verify_fill", "verify_shared_release",
              "first_free", "verify_companion_final", "definitions",
              *("Successor." + name for name in METHODS)}
EDITS = [
  {
    "before": "SOURCE = \"d764c800fd50f693ae33e65999eb9603399e2245952535eda51eaca0240ed180\"",
    "after": "SOURCE = \"43783e6332706cbf05d57f882d552b915d7a479070c93e752041e019709b7284\"",
    "reason": "explicit complete canonical2483 native-source subject"
  },
  {
    "before": "IMAGE = \"aecf086a4ea89c4fc0f256f60639f2b5bd610dc9bf37122f7fb0e6ecd58096c0\"",
    "after": "IMAGE = \"acd5a359169744d85c2456abcf98860aca0c9edf2d7c3073089ce345b85243dd\"",
    "reason": "explicit exact canonical2483 native-image subject"
  },
  {
    "before": "\"data_alias\": \"e5df04cee4583a2d9d5344a83e472123efabfffd9c4d201351da22e26683bd0a\"",
    "after": "\"data_alias\": \"baec9e87e08393d34871d5846faeb7d97776883aabc5db55ed5f03912dbd47ad\"",
    "reason": "actual data-alias body with a separate complete predecessor inverse"
  },
  {
    "before": "\"exact separately admitted actual1466 cold build\"",
    "after": "\"exact separately admitted actual canonical2483 cold build\"",
    "reason": "accurate diagnostic for the current build subject"
  },
  {
    "before": "data_alias55_retains_old_refusal=True",
    "after": "data_alias55_retains_old_refusal=False",
    "reason": "do not misreport broadened opcode55 as an unchanged old refusal"
  }
]


def need(ok, message):
    if not ok:
        raise ValueError("canonical2483 original typed detach admission: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def bind(inputs, path, expected=None):
    path = Path(path).resolve(strict=True)
    need(path.is_file() and not path.is_symlink(), "ordinary complete input: " + str(path))
    raw = inputs.bind(path, expected) if expected is not None else inputs.bind(path)
    need(type(raw) is bytes and (expected is None or sha(raw) == expected),
         "complete source identity: " + str(path))
    return raw



def custody_recheck(inputs):
    """Rebind complete existing ledgers, including the original no-recheck ABI."""
    ledgers = {name: getattr(inputs, name) for name in ("rows", "records")
               if isinstance(getattr(inputs, name, None), dict)}
    need(ledgers and any(ledgers.values()), "nonempty complete caller input inventory")
    before = {name: json.loads(encoded(rows)) for name, rows in ledgers.items()}
    original = getattr(inputs, "recheck", None)
    if callable(original):
        original()
    checked, modes = set(), set()
    for name, rows in before.items():
        for spelling, pin in rows.items():
            need(isinstance(spelling, str) and isinstance(pin, dict)
                 and type(pin.get("bytes")) is int and pin["bytes"] >= 0
                 and isinstance(pin.get("sha256"), str) and re.fullmatch("[0-9a-f]{64}", pin["sha256"]),
                 "complete recorded input extent and digest")
            path = Path(spelling)
            raw = inputs.bind(path, pin["sha256"])
            need(type(raw) is bytes and len(raw) == pin["bytes"] and sha(raw) == pin["sha256"],
                 "whole original caller input rechecked: " + spelling)
            if "mode" in pin:
                need(stat.S_IMODE(path.lstat().st_mode) == pin["mode"],
                     "exact original caller input mode: " + spelling)
                modes.add(spelling)
            checked.add(spelling)
        need(getattr(inputs, name, None) == rows,
             "complete original caller input records and census unchanged: " + name)
    need({name for name in ("rows", "records") if isinstance(getattr(inputs, name, None), dict)}
         == set(before), "no caller inventory added or removed during custody readback")
    need(all(getattr(inputs, name) == rows for name, rows in before.items()),
         "every complete caller input record still equals the initial census")
    return dict(status="PASS_COMPLETE_CALLER_INPUT_CUSTODY_RECHECK",
                inventories={name: len(rows) for name, rows in before.items()},
                unique_inputs=len(checked), exact_original_modes=len(modes),
                original_recheck_called=callable(original), full_record_and_census_equality=True)


def load(inputs, path, name, expected):
    path = Path(path).resolve(strict=True)
    raw = bind(inputs, path, expected)
    result = types.ModuleType(name)
    result.__file__ = str(path)
    sys.modules[name] = result
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


def predicates(raw):
    lines, result = raw.splitlines(keepends=True), {}
    for node in ast.parse(raw).body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name != "Successor":
            result[node.name] = b"".join(lines[node.lineno - 1:node.end_lineno])
        elif isinstance(node, ast.ClassDef) and node.name == "Successor":
            methods = [method for method in node.body if isinstance(method, ast.FunctionDef)]
            need({method.name for method in methods} == {"__init__", *METHODS},
                 "whole original successor method population")
            for method in methods:
                if method.name != "__init__":
                    result["Successor." + method.name] = b"".join(lines[method.lineno - 1:method.end_lineno])
    need(set(result) == PREDICATES and len(result) == 13, "all thirteen original predicate bodies")
    return result


def derive(original):
    need(sha(original) == PARENT_SHA, "complete unchanged original1466 helper")
    current, sites = original, []
    for edit in EDITS:
        before, after = edit["before"].encode(), edit["after"].encode()
        need(current.count(before) == 1 and after not in current, "one declared profile source edit")
        current = current.replace(before, after, 1)
        sites.append(dict(edit, count=1))
    inverse = current
    for edit in reversed(EDITS):
        before, after = edit["before"].encode(), edit["after"].encode()
        need(inverse.count(after) == 1, "one unambiguous profile inverse")
        inverse = inverse.replace(after, before, 1)
    need(inverse == original and sha(current) == DERIVED_SHA, "complete exact current/helper byte inverse")
    old, new = predicates(original), predicates(current)
    need(old == new, "every original numerical, shared-Version and whole-Owner predicate byte is unchanged")
    compile(current, str(HERE / "typed_successors.py"), "exec", dont_inherit=True, optimize=0)
    return current, dict(
        schema="heptatorch.canonical2483.typed-detach-helper-source-inverse.v1",
        original_sha256=PARENT_SHA, derived_sha256=DERIVED_SHA,
        original_bytes=len(original), derived_bytes=len(current), edits=sites,
        complete_original_inverse=True, original_predicate_bodies={name: sha(raw) for name, raw in old.items()},
        original_predicate_bodies_unchanged=13,
        original_numeric_reference_Owner_shared_Version_and_lifetime_predicates_unchanged=True,
        original_request_code_and_labels_unchanged=True, native_executed=False, torch_executed=False)


def data_alias_delta(actual):
    need(sha(actual) == CURRENT_DATA_ALIAS_SHA, "whole actual current data_alias body")
    current = b"  branch v22 b3(v7) b4(v7,v8)\n"
    previous = b"  branch v28 b3(v7) b4(v7,v8)\n"
    need(actual.count(current) == 1 and previous not in actual, "sole complete current dtype selector")
    original = actual.replace(current, previous, 1)
    need(sha(original) == ORIGINAL_BODY_PINS["data_alias"]
         and original.replace(previous, current, 1) == actual, "entire old data_alias body recovered")
    return dict(original_sha256=sha(original), current_sha256=sha(actual),
                original_complete_body=original.decode(), current_complete_body=actual.decode(),
                exact_old_branch=previous.decode(), exact_current_branch=current.decode(),
                complete_body_inverse=True, original_rejected_dtypes=[3, 4, 5, 6], current_rejected_dtypes=[3],
                separate_opcode55_successor_required=True, typed_detach_predicates_changed=False)


def source_scope(raw, current_alias):
    need(sha(raw) == SOURCE_SHA, "entire actual canonical2483 native source")
    rows = re.findall(rb"^(fn (\w+)\([^\n]*\n.*?^end\n)", raw, re.M | re.S)
    bodies = {name.decode(): body for body, name in rows}
    need(len(rows) == len(bodies) == 2483, "complete current function census")
    unchanged = {}
    for name in ("detach", "bind_alias"):
        need(sha(bodies[name]) == ORIGINAL_BODY_PINS[name], "whole unchanged original constructor: " + name)
        unchanged[name] = dict(sha256=sha(bodies[name]), complete_body=bodies[name].decode())
    need(bodies["data_alias"] == current_alias, "same whole data_alias body admitted by the current fixed3 gate")
    delta = data_alias_delta(bodies["data_alias"])
    return dict(schema="heptatorch.canonical2483.typed-detach-native-source-scope.v1",
                source_sha256=SOURCE_SHA, native_sha256=IMAGE_SHA, functions=2483,
                scope="all three native constructor bodies bound by the original typed-detach helper",
                unchanged_bodies=unchanged, changed_bodies={"data_alias": delta},
                complete_original_three_body_census=True, current_data_alias_body_separately_identified=True,
                whole_original1466_image_equivalence_claimed=False, native_executed=False)


def source_admission(repository, inputs):
    repository = Path(repository).resolve(strict=True)
    bind(inputs, Path(__file__).resolve())
    parent = bind(inputs, repository / PARENT, PARENT_SHA)
    expected, proof = derive(parent)
    actual = bind(inputs, HERE / "typed_successors.py", DERIVED_SHA)
    need(actual == expected, "whole committed successor equals the explicit derivation")
    alias = bind(inputs, repository / CURRENT_DATA_ALIAS, CURRENT_DATA_ALIAS_SHA)
    delta = data_alias_delta(alias)
    legacy = load(inputs, repository / LEGACY_INTEGRATION, "options_detach_original_integration",
                  LEGACY_INTEGRATION_SHA)
    terminal = legacy.verify_half_terminal(repository, inputs)
    return legacy, proof, terminal, alias, delta


def reference_admission(repository, reference_root, inputs, legacy):
    reference_root = Path(reference_root).resolve(strict=True)
    files = {path.relative_to(reference_root).as_posix() for path in reference_root.rglob("*") if path.is_file()}
    need(files == set(legacy.REFERENCE_FILES) and len(files) == 19,
         "all nineteen original actual Torch reference files")
    pins = {}
    for relative, expected in legacy.REFERENCE_FILES.items():
        path = reference_root / relative
        raw = bind(inputs, path, expected["sha256"])
        need(len(raw) == expected["bytes"], "complete original reference file extent")
        pins[str(path)] = dict(bytes=len(raw), sha256=sha(raw))
    return pins


def install(repository, build, build_sha, inputs, reference_root=None):
    """Match the old install ABI while requiring the complete current cold image."""
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "use Python -I -S -B with original assertions")
    repository, build = Path(repository).resolve(strict=True), Path(build).resolve(strict=True)
    reference_root = Path(reference_root).resolve(strict=True) if reference_root else repository / REFERENCE
    need(build.name == "cold-a", "the separately admitted canonical2483 primary cold directory")
    legacy, derivation, terminal, alias, _ = source_admission(repository, inputs)
    current = load(inputs, repository / BUILD_READER, "options_detach_complete_cold_reader", BUILD_READER_SHA)
    inventory = current.current_inventory()
    complete = current.bind_current(build / "build.json", build / "heptatorch")
    need(current.current_inventory() == inventory and complete["functions"] == 2483
         and complete["units"] == 44 and complete["compiler_linker_processes"] == 90
         and complete["source_sha256"] == SOURCE_SHA and complete["native_sha256"] == IMAGE_SHA,
         "complete current source, both44-object cold builds and all90 actual compiler/linker processes")
    for path, pin in complete["complete_artifacts"].items():
        raw = bind(inputs, path, pin["sha256"])
        need(len(raw) == pin["bytes"], "every complete cold-artifact extent enters caller custody")
    actual_build = json.loads(bind(inputs, build / "build.json", build_sha))
    source = bind(inputs, build / "runtime.hepta", SOURCE_SHA)
    bind(inputs, build / "heptatorch", IMAGE_SHA)
    scope = source_scope(source, alias)
    reference = reference_admission(repository, reference_root, inputs, legacy)
    helper = load(inputs, HERE / "typed_successors.py", "options_detach_unchanged_predicates", DERIVED_SHA)
    result = helper.Successor(reference_root / "reference", actual_build, inputs,
                              build / "runtime.hepta", build / "heptatorch", repository / "tests")
    result.proof.update(
        terminal_predicate_inverse=terminal, current_helper_derivation=derivation,
        actual_native_constructor_scope=scope, complete_current_cold_admission=complete,
        original_reference_files=reference,
        original_profile=dict(source_sha256=ORIGINAL_SOURCE_SHA, native_sha256=ORIGINAL_IMAGE_SHA,
                              body_sha256=ORIGINAL_BODY_PINS),
        source_profile_adaptation_is_explicit=True, old_native_PASS_transferred=False,
        fresh_Torch_reference_claimed=False, full_original47_48_entry_qualification_granted=False,
        numeric_qualification_granted_by_admission=False,
        separate_current_opcode55_successor_required=True)
    result._canonical2483_admission = types.SimpleNamespace(
        repository=repository, build=build, build_sha=build_sha, inputs=inputs,
        reference_root=reference_root, current=current, inventory=inventory, complete=complete,
        helper=helper, derivation=derivation, terminal=terminal, scope=scope,
        reference=reference, reference_rows=encoded(result.rows), reference_audit=encoded(result.audit),
        proof=encoded(source_contract(result)))
    result._canonical2483_entry_bindings = []
    for name in METHODS:
        need(getattr(result, name).__func__ is helper.Successor.__dict__[name],
             "actual current callable retains the exact original predicate: " + name)
    custody_recheck(inputs)
    return result


def install_from_view(repository, view, reference_root=None):
    """Use the same uniquely admitted build receipt as the existing view overlay."""
    digest = view.proof["actual_build_sha256"]
    rows = getattr(view.inputs, "rows", None)
    if rows is None:
        rows = getattr(view.inputs, "records", None)
    need(isinstance(rows, dict), "complete caller input inventory")
    paths = [Path(name) for name, pin in rows.items()
             if Path(name).name == "build.json" and pin["sha256"] == digest]
    need(len(paths) == 1, "one existing exact current native build receipt")
    return install(repository, paths[0].parent, digest, view.inputs, reference_root)



def original_entry_code(inputs, original, helper):
    """Additional admission before the unchanged original entry dispatcher."""
    need(isinstance(original, types.FunctionType) and original.__name__ == "entry_controls",
         "actual unchanged original entry callable")
    filename = str(Path(original.__code__.co_filename).resolve(strict=True))
    need(original.__code__.co_filename == filename, "real original control source filename")
    raw = bind(inputs, filename)
    groups = [group for group, expected in helper.CONTROLS.items() if sha(raw) == expected]
    need(len(groups) == 1, "whole exact original F64 or Half control file")
    group = groups[0]
    need(sha(helper.definitions(raw)["entry_controls"]) == helper.ENTRY[group],
         "whole exact original entry function source")
    module_code = compile(raw, filename, "exec", dont_inherit=True, optimize=0)
    candidates = [value for value in module_code.co_consts
                  if isinstance(value, types.CodeType) and value.co_name == "entry_controls"]
    need(len(candidates) == 1 and candidates[0] == original.__code__,
         "actual entry bytecode equals the complete freshly compiled original file")
    need(original.__defaults__ is None and original.__kwdefaults__ is None and original.__closure__ is None,
         "original one-argument entry has no substituted defaults or closure")
    return dict(group=group, source_path=filename, whole_source_sha256=sha(raw),
                entry_source_sha256=helper.ENTRY[group], entire_actual_code_object_matches=True,
                original_request_code_unchanged=True, native_executed=False)


def prepare_entry(successor, original, wire):
    """Verify the actual whole original code, then call the unchanged old method."""
    context = successor._canonical2483_admission
    proof = original_entry_code(successor.inputs, original, context.helper)
    changed, accepted = successor.prepare_entry(original, wire)
    need(changed.__code__ is original.__code__ and not accepted,
         "same whole entry after installing only the original typed-detach dispatcher")
    successor._canonical2483_entry_bindings.append(proof)
    return changed, accepted


def source_contract(successor):
    return {key: value for key, value in successor.proof.items() if key != "completed"}


def recheck(successor):
    context = successor._canonical2483_admission
    need(type(successor) is context.helper.Successor, "same admitted actual successor class")
    for name in METHODS:
        need(getattr(successor, name).__func__ is context.helper.Successor.__dict__[name],
             "unchanged actual numerical and physical method binding: " + name)
    legacy, derivation, terminal, alias, _ = source_admission(context.repository, context.inputs)
    need((derivation, terminal) == (context.derivation, context.terminal), "same complete helper and terminal inverses")
    need(context.current.current_inventory() == context.inventory
         and context.current.bind_current(context.build / "build.json", context.build / "heptatorch") == context.complete,
         "complete current cold artifacts and constructor inputs remain unchanged")
    need(source_scope(bind(context.inputs, context.build / "runtime.hepta", SOURCE_SHA), alias) == context.scope,
         "whole actual native constructor scope unchanged")
    need(reference_admission(context.repository, context.reference_root, context.inputs, legacy) == context.reference,
         "all original actual-reference files unchanged")
    reader = load(context.inputs, context.repository / "tests/rankn_kernels_original35/typed_detach_readback.py",
                  "options_detach_retained_reference_recheck", context.helper.REFERENCE_READER_SHA)
    rows, audit = reader.load_reference(context.reference_root / "reference", context.repository / "tests")
    need(encoded(rows) == encoded(successor.rows) == context.reference_rows
         and encoded(audit) == encoded(successor.audit) == context.reference_audit,
         "entire original actual-reference rows and original custody predicates unchanged")
    need(encoded(source_contract(successor)) == context.proof, "all admission claims unchanged after execution")
    custody = custody_recheck(context.inputs)
    return dict(caller_input_custody=custody, status="PASS_CANONICAL2483_TYPED_DETACH_ADMISSION_RECHECK",
                completed_original_detach_labels=[row["label"] for row in successor.proof["completed"]],
                whole_original_entry_bindings=successor._canonical2483_entry_bindings,
                native_execution_inferred_from_admission=False, full_original47_48_qualified=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build-report", type=Path, required=True)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--repository", type=Path, default=ROOT)
    parser.add_argument("--reference-root", type=Path)
    args = parser.parse_args()
    need(not args.output.exists(), "fresh current admission report")
    inputs_reader = load(types.SimpleNamespace(bind=lambda path, expected=None: Path(path).read_bytes()),
                         args.repository / BUILD_READER, "options_detach_input_reader", BUILD_READER_SHA)
    inputs = inputs_reader.Inputs()
    report_path = args.build_report.resolve(strict=True)
    need(args.binary.resolve(strict=True) == report_path.parent / "heptatorch", "one exact selected image")
    instance = install(args.repository, report_path.parent, sha(report_path.read_bytes()), inputs, args.reference_root)
    checked = recheck(instance)
    result = dict(status="PASS_CANONICAL2483_ORIGINAL_TYPED_DETACH_SOURCE_AND_COLD_ADMISSION",
                  proof=source_contract(instance), recheck=checked, inputs=inputs.records,
                  native_executed=False, torch_executed=False, full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        json.dump(result, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")
    print(result["status"])


if __name__ == "__main__":
    main()
