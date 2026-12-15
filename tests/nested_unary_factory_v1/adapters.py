#!/usr/bin/env python3
"""Run entire original Int32 producers with an explicitly admitted complete2371 binding."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = HERE.parent / "rankn_triidx32_v1"
LOCK_SHA = "88116eefb6b530c40c40835864175ae8bdb67d8c43bb2d8ec9ec5db6de3110ec"
BUILD_KEYS = ("functions", "native_sha256", "source_sha256", "units_planned")
ENTRIES = ("native", "replay", "resource-native", "resource-replay")


def need(ok, reason):
    if not ok:
        raise AssertionError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def replace_complete(raw, edits):
    body, offsets = raw, []
    for before, after, count in edits:
        a, b = before.encode(), after.encode()
        need(count > 0 and body.count(a) == count, "every complete source-edit context")
        cursor = 0
        for _ in range(count):
            at = body.index(a, cursor)
            body = body[:at] + b + body[at+len(a):]
            offsets.append((at, a, b))
            cursor = at + len(b)
    inverse = body
    for at, a, b in reversed(offsets):
        need(inverse[at:at+len(b)] == b, "every exact whole-source inverse offset")
        inverse = inverse[:at] + a + inverse[at+len(b):]
    need(inverse == raw, "complete original source restored byte for byte")
    return body


def image_fields(raw):
    tree = ast.parse(raw, filename="complete-original-int32-verifier")
    result = {}
    for name in ("NATIVE", "SOURCE"):
        rows = [node for node in tree.body if isinstance(node, ast.Assign)
                and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name)
                and node.targets[0].id == name]
        need(len(rows) == 1 and isinstance(rows[0].value, ast.Constant)
             and isinstance(rows[0].value.value, str)
             and re.fullmatch("[0-9a-f]{64}", rows[0].value.value),
             "one exact literal original image identity: " + name)
        result[name] = rows[0].value.value
    rows = [node for node in ast.walk(tree)
            if isinstance(node, ast.Compare) and len(node.ops) == len(node.comparators) == 1
            and isinstance(node.ops[0], ast.Eq) and isinstance(node.left, ast.Subscript)
            and isinstance(node.left.value, ast.Name) and node.left.value.id == "value"
            and isinstance(node.left.slice, ast.Constant) and node.left.slice.value == "functions"]
    need(len(rows) == 1 and isinstance(rows[0].comparators[0], ast.Constant)
         and type(rows[0].comparators[0].value) is int, "one complete original function-count identity")
    result["functions"] = rows[0].comparators[0].value
    return result


def relocate(raw, target):
    old = image_fields(raw)
    need(set(target) == {"NATIVE", "SOURCE", "functions"}
         and all(isinstance(target[key], str) and re.fullmatch("[0-9a-f]{64}", target[key])
                 for key in ("NATIVE", "SOURCE"))
         and type(target["functions"]) is int and target["functions"] > 0,
         "explicit complete target image identities")
    edits = [
        ('NATIVE = "' + old["NATIVE"] + '"', 'NATIVE = "' + target["NATIVE"] + '"', 1),
        ('SOURCE = "' + old["SOURCE"] + '"', 'SOURCE = "' + target["SOURCE"] + '"', 1),
        ('value["functions"] == ' + str(old["functions"]),
         'value["functions"] == ' + str(target["functions"]), 1),
    ]
    body = replace_complete(raw, edits)
    need(image_fields(body) == target, "all three image identities changed exactly")
    return body, dict(original=identity(raw), derived=identity(body),
        edits=[dict(before=a, after=b, count=n) for a, b, n in edits],
        whole_original_source_inverse=True, numerical_and_Owner_predicates_changed=False)


def admit_physical(raw, original, allowed):
    fields = image_fields(raw)
    need(fields["functions"] in allowed, "only the explicit complete original verifier profile")
    recovered, inverse = relocate(raw, image_fields(original))
    need(recovered == original, "current physical verifier differs only in its three image identities")
    return inverse


def function_source(raw, name):
    tree = ast.parse(raw)
    rows = [node for node in tree.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
            and node.name == name]
    need(len(rows) == 1, "one entire original function: " + name)
    node = rows[0]
    return b"".join(raw.splitlines(keepends=True)[node.lineno-1:node.end_lineno])


def code_record(code):
    def constant(value):
        if isinstance(value, types.CodeType):
            return dict(code=code_record(value))
        if isinstance(value, bytes):
            return dict(bytes=value.hex())
        if isinstance(value, tuple):
            return dict(tuple=[constant(item) for item in value])
        if isinstance(value, frozenset):
            return dict(frozenset=sorted((constant(item) for item in value), key=canonical))
        if value is None or type(value) in (str, int, bool, float):
            return value
        return dict(type=type(value).__name__, repr=repr(value))
    fields = ("co_argcount", "co_posonlyargcount", "co_kwonlyargcount", "co_nlocals",
              "co_stacksize", "co_flags", "co_name", "co_qualname", "co_firstlineno",
              "co_names", "co_varnames", "co_freevars", "co_cellvars")
    value = {name: getattr(code, name) for name in fields}
    value.update(co_code=code.co_code.hex(), co_consts=[constant(item) for item in code.co_consts],
                 co_linetable=code.co_linetable.hex(), co_exceptiontable=code.co_exceptiontable.hex())
    return value


def compiled_functions(raw):
    code = compile(raw, "complete-retained-source", "exec", dont_inherit=True, optimize=0)
    return {value.co_name: value for value in code.co_consts
            if isinstance(value, types.CodeType)}


def code_identity(code):
    return identity(canonical(code_record(code)).encode())


def static():
    need(__debug__, "all complete original assertions enabled")
    captured = {}
    def read(path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = path.read_bytes()
        fact = identity(raw)
        need(expected is None or all(fact[key] == value for key, value in expected.items()
                                    if key in fact), "whole exact source identity: " + str(path))
        previous = captured.setdefault(str(path), fact)
        need(previous == fact, "complete source stable throughout admission")
        return raw
    lock_raw = read(HERE / "source-lock.json", dict(sha256=LOCK_SHA))
    lock = json.loads(lock_raw)
    need(lock["schema"] == "heptatorch.nested-int32-factory.complete-source-lock.v1"
         and len(lock["unchanged_active_sources"]) == 9
         and len(lock["active_original_derivations"]) == 9
         and lock["receiving_binding"]["functions"] == 2371
         and lock["physical_original_verifier_allowed_function_counts"] == [2326],
         "exact complete original and receiving source profiles")
    names = {path.name for path in HERE.glob("*.py")}
    expected_files = set(lock["required_python"]) | {"README.md", "source-lock.json", "original-source-edits.json"}
    need({path.name for path in HERE.iterdir() if path.is_file()} == expected_files,
         "complete exact adapter source and documentation inventory")
    need(names == set(lock["required_python"]) and len(names) == 6,
         "every complete factory adapter Python file is included")
    for name in sorted(names):
        ast.parse(read(HERE / name), filename=str(HERE / name))
    read(HERE / "README.md")
    original = read(HERE / "original_verify.py", lock["original_verifier"])
    physical = read(ORIGINAL / "verify.py")
    physical_inverse = admit_physical(physical, original,
        lock["physical_original_verifier_allowed_function_counts"])
    for path, fact in lock["unchanged_active_sources"].items():
        read(ROOT / path, fact)
    need(read(HERE / "counts_control.py") == read(ORIGINAL / "counts_control.py"),
         "entire3186-byte original altered-count controller copied without edits")
    ledger = json.loads(read(HERE / "original-source-edits.json", lock["original_derivation_ledger"]))
    need(ledger["schema"] == "heptatorch.triidx32.complete-producer-derivations.v1"
         and len(ledger["files"]) == 10
         and set(lock["active_original_derivations"]) == set(ledger["files"]) - {"build_recheck.py"},
         "all nine original active numerical/Owner producer inverses retained")
    inverses = {}
    for name in lock["active_original_derivations"]:
        row = ledger["files"][name]
        ancestor = read(ROOT / row["path"], row["original"])
        current = original if name == "verify.py" else read(ORIGINAL / name, row["derived"])
        body = replace_complete(ancestor, [(item["before"], item["after"], item["count"])
                                          for item in row["edits"]])
        need(body == current and identity(body) == row["derived"],
             "whole original active Int32 producer recovered exactly: " + name)
        inverses[name] = dict(original=identity(ancestor), current=identity(current),
                              complete_original_source_inverse=True)
    # Historical I64 and standalone-build entries remain retained producer
    # evidence; they are not receiving-image numerical or build admission code.
    for name in lock["retained_inactive_original_sources"]:
        read(ORIGINAL / name)
    generic = lock["generic_binding"]
    generic_raw = read(ROOT / generic["path"], generic["source"])
    generic_function = function_source(generic_raw, generic["function_name"])
    need(identity(generic_function) == generic["function"],
         "entire obsolete generic image binding retained with its exact source and function identity")
    binding = lock["receiving_binding"]
    read(ROOT / binding["path"], {key: binding[key] for key in ("bytes", "sha256")})
    for path, fact in captured.items():
        need(identity(Path(path).read_bytes()) == fact, "all complete original producers unchanged")
    return dict(schema="heptatorch.nested-int32-factory.source.v1",
        status="PASS_COMPLETE_ORIGINAL_INT32_FACTORY_SOURCES",
        original_verifier=identity(original), physical_verifier=identity(physical),
        physical_verifier_identity_inverse=physical_inverse,
        original_active_producer_inverses=inverses, generic_binding=generic,
        receiving_binding=binding, complete_inputs=captured, python_sources=6,
        original_numerical_and_Owner_predicates_changed=False,
        standalone_inactive_entries_retained_without_execution=True,
        public_I64_entry_executed=False, native_executed=False, actual_Torch_executed=False)


def derive(view):
    need(set(view) == set(BUILD_KEYS) and view["functions"] == 2371
         and type(view["units_planned"]) is int and 3 <= view["units_planned"] <= 64,
         "all four original build fields from the complete receiving2371 native report")
    raw = (HERE / "original_verify.py").read_bytes()
    need(identity(raw)["sha256"] == "1816eefc09c854642b67d6e92e87dbf3f50424b513aad2ead5d8f3132c97a318",
         "whole frozen original verifier")
    body, proof = relocate(raw, dict(NATIVE=view["native_sha256"],
                                    SOURCE=view["source_sha256"], functions=view["functions"]))
    before, after = compiled_functions(raw), compiled_functions(body)
    need(set(before) == set(after), "entire original verifier function census")
    unchanged = {}
    for name in before:
        if name != "bind":
            need(code_record(before[name]) == code_record(after[name]),
                 "complete original compiled predicate unchanged: " + name)
            unchanged[name] = code_identity(after[name])
    proof.update(complete_unchanged_compiled_verifier_functions=unchanged,
        complete_bound_bind_code=code_identity(after["bind"]),
        build_projection=dict(view), original_I64_numerical_entry_admitted=False)
    return body, proof


def modules(view, admitted_bind):
    body, proof = derive(view)
    verifier = types.ModuleType("nested_int32_entire_original_verifier")
    verifier.__file__ = str(ORIGINAL / "verify.py")
    exec(compile(body, str(ORIGINAL / "verify.py") + ":complete2371-admission",
                 "exec", dont_inherit=True, optimize=0), verifier.__dict__)
    old_bind = verifier.native.bind
    old_source = (ROOT / "tests/rankn_triangle_v1/native.py").read_bytes()
    need(code_record(old_bind.__code__) == code_record(compiled_functions(old_source)["bind"]),
         "actual obsolete generic binding is the complete retained original function")
    verifier.native.bind = admitted_bind
    original_native = load(ORIGINAL / "native.py", "nested_int32_entire_original_native")
    original_native.verify = verifier
    original_native.ROOT, original_native.s = verifier.ROOT, verifier.s
    original_native.cases, original_native.reader = verifier.cases, verifier.reader
    for name in ("bind", "execute", "controls", "prepare"):
        setattr(original_native, name, getattr(verifier, name))
    previous_producers = original_native.producer_paths
    additional = {path for path in HERE.iterdir() if path.is_file()}
    additional.add(ROOT / "tests/nested_options_int32_unary_v1/binding.py")
    def complete_producers():
        return sorted(set(previous_producers()) | additional)
    original_native.producer_paths = complete_producers
    original_replay = load(ORIGINAL / "replay.py", "nested_int32_entire_original_replay")
    original_replay.native, original_replay.s = original_native, original_native.s
    original_resources = load(ORIGINAL / "resources.py", "nested_int32_entire_original_resources")
    original_resources.native, original_resources.replay = original_native, original_replay
    original_resources.s = original_native.s
    checks = {}
    for label, module, names in (
        ("native.py", original_native, ("population", "main")),
        ("replay.py", original_replay, ("json_lines", "main")),
        ("resources.py", original_resources, ("recipes", "encode", "verify_limit", "execute", "producers", "main")),
    ):
        expected = compiled_functions((ORIGINAL / label).read_bytes())
        checks[label] = {}
        for name in names:
            actual = getattr(module, name).__code__
            need(code_record(actual) == code_record(expected[name]),
                 "entire actual executed original function CodeType: " + label + ":" + name)
            checks[label][name] = code_identity(actual)
    for label, class_name, value in (
        ("replay.py", "Replay", original_replay.Replay),
        ("resources.py", "LimitedRunner", original_resources.LimitedRunner),
    ):
        expected_class = compiled_functions((ORIGINAL / label).read_bytes())[class_name]
        members = {value.co_name: value for value in expected_class.co_consts
                   if isinstance(value, types.CodeType)}
        checks[label][class_name] = {}
        for name, expected in members.items():
            actual = getattr(value, name).__code__
            need(code_record(actual) == code_record(expected),
                 "every complete original live/replay class method: " + class_name + ":" + name)
            checks[label][class_name][name] = code_identity(actual)
    need(code_record(verifier.native.check_output.__code__) ==
         code_record(compiled_functions(old_source)["check_output"]),
         "complete original shared physical and public output checker unchanged")
    for name in ("call", "owner", "memory", "finish"):
        need(code_record(getattr(original_resources.LimitedRunner, name).__code__) ==
             code_record(getattr(original_native.s.Runner, name).__code__),
             "all original full-Owner transport and rollback inherited methods retained")
    proof.update(actual_complete_original_functions=checks,
        obsolete_generic_bind_code=code_identity(old_bind.__code__),
        generic_bind_dependency_replaced_by_complete_receiving_admission=True,
        original_generic_check_output_unchanged=True,
        original_verify_bind_body_retained_except_function_count=True,
        original_native_replay_resources_source_changed=False,
        complete_original_3186byte_counts_controller_preserved=True)
    return original_native, original_replay, original_resources, proof


def context(application):
    application = Path(application).resolve(strict=True)
    source_proof = static()
    binding_path = ROOT / source_proof["receiving_binding"]["path"]
    binding = load(binding_path, "nested_int32_factory_complete_cold_binding")
    inputs = binding.Inputs()
    for path, fact in source_proof["complete_inputs"].items():
        inputs.read(path, fact)
    current, inverse, binary, cold = binding.admit_application(application, inputs)
    build_path = application / "native/build.json"
    original_report = inputs.json(build_path, current["build_report"])
    view = {key: original_report[key] for key in BUILD_KEYS}
    need(binary == application / "native/heptatorch" and view["functions"] == 2371
         and all(view[key] == current[key] for key in ("functions", "native_sha256", "source_sha256"))
         and view["units_planned"] == current["units"]
         and current["artifacts"]["heptatorch"]["sha256"] == view["native_sha256"],
         "all four original build fields are exact values from the fully admitted native report")
    def admitted_bind(requested_binary, requested_report):
        need(Path(requested_binary).resolve(strict=True) == binary
             and Path(requested_report).resolve(strict=True) == build_path,
             "only the complete admitted primary source/ELF build may execute or replay")
        inputs.recheck()
        return dict(view)
    native, replay, resources, derivation = modules(view, admitted_bind)
    need(native.bind(binary, build_path) == view,
         "the complete original verify.bind calls the complete receiving binding")
    return dict(application=application, binary=binary, build_report=build_path,
        view=view, native=native, replay=replay, resources=resources,
        source_proof=source_proof, derivation=derivation, inputs=inputs,
        current=current, inverse=inverse, cold=cold)


def run_entry(entry, output, rest):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "complete isolated original producer profile")
    need(entry in ENTRIES, "one full original native/replay/resource entry")
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--runtime", type=Path, required=True)
    parser.add_argument("--build-report", type=Path, required=True)
    parser.add_argument("--reference", type=Path)
    selected, unused = parser.parse_known_args(rest)
    binary, build_path = selected.runtime.resolve(strict=True), selected.build_report.resolve(strict=True)
    need(binary.name == "heptatorch" and binary.parent.name == "native"
         and build_path == binary.parent / "build.json",
         "explicit complete receiving primary build paths")
    if entry in ("native", "replay"):
        need(selected.reference is not None, "entire1354-case actual reference is mandatory")
    context_value = context(binary.parent.parent)
    program = context_value[entry] if entry in ("native", "replay") else context_value["resources"]
    args = [str(program.__file__), "--output", str(output), *rest]
    if entry.startswith("resource-"):
        args += ["--mode", entry.removeprefix("resource-")]
    previous_argv = list(sys.argv)
    try:
        sys.argv = args
        program.main()
    finally:
        sys.argv = previous_argv
    need(static() == context_value["source_proof"],
         "every original producer and complete source inverse unchanged after execution/readback")
    report_raw = context_value["inputs"].read(Path(output) / "report.json")
    complete_inputs = context_value["inputs"].recheck()
    result = dict(schema="heptatorch.nested-int32-factory.entry.v1",
        status="PASS_COMPLETE_ORIGINAL_INT32_FACTORY_ENTRY_ON_2371", entry=entry,
        build=context_value["view"], original_output_report=identity(report_raw),
        full_receiving_build=context_value["current"],
        complete_receiving_source_and_cold_admission=context_value["inverse"],
        cold_pair=context_value["cold"], complete_inputs=complete_inputs,
        complete_original_source_proof=context_value["source_proof"],
        complete_verifier_derivation=context_value["derivation"],
        original_generic_image_binding_explicitly_replaced=True,
        original_numeric_Owner_mutation_release_and_error_predicates_unchanged=True,
        native_executed=entry in ("native", "resource-native"),
        actual_Torch_executed=False, public_I64_entry_executed=False,
        old_image_evidence_transferred=False, full_pytorch_rewrite_complete=False)
    with (Path(output) / "factory-entry-admission.json").open("x") as stream:
        stream.write(json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n")


def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--entry", choices=ENTRIES, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args, rest = parser.parse_known_args()
    run_entry(args.entry, args.output, rest)


if __name__ == "__main__":
    main()
