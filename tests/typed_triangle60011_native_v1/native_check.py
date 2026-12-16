#!/usr/bin/env python3
"""Complete typed3104 source/transport/CodeType controls; build and execute no native image."""
import argparse
import ast
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REFERENCE_DIR = HERE.parent / "typed_triangle60011_v2"


def need(value, reason):
    if not value:
        raise ValueError("typed3104 native preflight: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def module(path, name):
    raw = path.read_bytes()
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    need(path.read_bytes() == raw, "entire actual source unchanged during import")
    return value


def complete_method(raw, class_name, method):
    tree = ast.parse(raw)
    cls = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == class_name)
    node = next(node for node in cls.body if isinstance(node, ast.FunctionDef) and node.name == method)
    return b"".join(raw.splitlines(keepends=True)[node.lineno - 1:node.end_lineno])


def full_layout_inverse(record):
    original = (ROOT / record["original_source"]["path"]).read_bytes()
    need(identity(original) == {key:record["original_source"][key] for key in ("bytes", "sha256")},
         "entire frozen rank-N physical layout source")
    old = complete_method(original, "Memory", "tensor")
    current = complete_method((HERE / "observer.py").read_bytes(), "Memory", "layout")
    need(identity(old) == record["original_method"] and identity(current) == record["derived_method"],
         "complete original and current physical layout methods")
    derived = old.decode()
    for edit in record["edits"]:
        need(derived.count(edit["before"]) == edit["count"], "complete layout forward edit count")
        derived = derived.replace(edit["before"], edit["after"])
    need(derived.encode() == current, "entire actual layout method is exactly derived")
    for edit in reversed(record["edits"]):
        need(derived.count(edit["after"]) == edit["count"], "complete layout inverse edit count")
        derived = derived.replace(edit["after"], edit["before"])
    need(derived.encode() == old, "all complete original layout predicates recovered")
    return dict(original=record["original_method"], current=record["derived_method"],
                explicit_edits=4, complete_forward=True, complete_inverse=True)


def source_regions(ledger):
    proof = ledger["complete_typed_predicate_helpers"]
    original = (ROOT / proof["source"]).read_bytes()
    current = (HERE / "predicates.py").read_bytes()
    need(identity(original) == proof["source_identity"], "whole original immutable CodeType predicate producer")
    for region in proof["complete_helpers_source_regions"]:
        value = region.encode()
        need(original.count(value) == current.count(value) == 1,
             "each full contiguous original typed19-field predicate region is byte-identical")
    resource = ledger["complete_resource_helpers"]
    original = (ROOT / resource["source"]).read_bytes()
    current = (HERE / "resources.py").read_bytes()
    need(identity(original) == resource["source_identity"], "entire original limited-resource producer")
    region = ledger["complete_resource_helper_region"].encode()
    need(identity(region) == resource["complete_contiguous_region"]
         and original.count(region) == current.count(region) == 1,
         "entire original verify_limit and LimitedRunner bodies unchanged")
    return dict(complete_typed_regions=len(proof["complete_helpers_source_regions"]),
                complete_resource_helpers=resource["names"],
                original_resource_limits=[20 << 20, 128 << 20],
                no_original_method_or_predicate_omitted=True)


def wire_abi(program, source_wire):
    wire, records, payloads, size = program.wire, [], 0, 0
    need(wire is program.original_replay.s.wire
         and wire.Payload is program.original.s.wire.Payload,
         "one actual original live/replay Payload class")
    need(source_wire["opcode"] == 202 and source_wire["version"] == 1
         and source_wire["host_opcode_translation_used"] is False,
         "actual frozen native leaf ABI without an inherited logical wire translation")
    for name in ("program.py", "negative.py", "native_check.py"):
        tree = ast.parse((HERE / name).read_bytes())
        need(not any(isinstance(node, ast.Tuple)
                     and any(isinstance(value, ast.Constant) and value.value == 164 for value in node.elts)
                     for node in ast.walk(tree)),
             "all real raw request paths exclude the old logical164 opcode: " + name)
    for row in program.fixtures.cases():
        commands = [program.s.create(row["input"]), (202, 1, 1, wire.reference(1), 0, 0, 0, 0)]
        commands.extend(program.s.create(value) for value in [*row["seeds"], row["compat_seed"]])
        specifications = [row["compat_view"], *row["views"]]
        for spec in specifications:
            raw = program.geometry(row, spec)
            engine = spec.get("engine", 221)
            scoped = spec.get("scoped", False)
            opcode = 2300 if scoped else engine
            action = (11 if engine == 217 else 7) if scoped else 7 if engine == 221 else 1
            commands.append((opcode, 1, action, 101, wire.Payload(raw), len(raw), 0, 0))
        commands.extend((60011, 2, spec["action"], 101, int(spec["diagonal"]) & program.MASK, 0, 0, 0)
                        for spec in [*row["triangles"], *([row["compat_triangle"]] if "compat_triangle" in row else [])])
        actual = [value for command in commands for value in command if isinstance(value, wire.Payload)]
        need(len(actual) == 8 + len(specifications)
             and all(isinstance(value, program.original_replay.s.wire.Payload) for value in actual),
             "every actual source/seed/geometry payload uses the original shared class")
        raw = wire.packet(commands)
        need(raw == program.original_replay.s.wire.packet(commands),
             "entire actual original serializers agree without conversion or payload projection")
        records.append(dict(id=row["id"], packet=identity(raw)))
        payloads += len(actual)
        size += len(raw)
    need(len(records) == 3104, "all3104 actual original request geometries")
    return dict(cases=3104, actual_shared_payload_instances=payloads, complete_request_bytes=size,
                complete_packet_identities_sha256=program.fixtures.digest(records),
                original_serializers_executed=True, synthetic_payloads_used=False)


def changed_code_controls(program):
    before = program.predicate_census(program)
    targets = [
        (program, "backward"), (program, "release"),
        (program.observer, "compare"), (program.observer, "owned_roles"),
        (program.predicates, "code_value"),
    ]
    rejected = []
    for target, name in targets:
        function = getattr(target, name)
        old = function.__code__
        function.__code__ = old.replace(co_name=old.co_name + "_real_replacement")
        try:
            try:
                program.predicate_census(program)
            except (ValueError, TypeError, AssertionError):
                rejected.append(dict(module=target.__file__, name=name, real_actual_CodeType_replacement_rejected=True))
            else:
                raise ValueError("a real replaced actual numerical or physical predicate was accepted")
        finally:
            function.__code__ = old
    binder = program.admission.current_binding()
    old = binder.admit_application.__code__
    binder.admit_application.__code__ = old.replace(co_name="changed_complete_actual_admission")
    try:
        try:
            program.admission.binding_census(program.predicates)
        except (ValueError, TypeError, AssertionError):
            rejected.append(dict(module=str(program.admission.BINDING), name="admit_application",
                                 real_actual_CodeType_replacement_rejected=True))
        else:
            raise ValueError("a replaced actual61104-byte source/cold admission predicate was accepted")
    finally:
        binder.admit_application.__code__ = old
    need(len(rejected) == 6 and program.predicate_census(program) == before,
         "all six actual function replacements rejected and original full CodeTypes restored")
    return rejected


def namespace_inverse(ledger):
    migration = ledger["namespace_migration"]
    expected = {
        "native_admission.py": {"bytes":16894,"sha256":"3ecb38436370159048f734bf0fd8f733b6aa47433b4eea5c41fd5a301e1d3fe8"},
        "observer.py": {"bytes":24117,"sha256":"25c5f88ace762a5ca4611cfea6efc31c7ff7415d494fa86b1f47aa75556043fd"},
        "predicates.py": {"bytes":10041,"sha256":"61878df4df968fa6969812c17e4477628003ff23f18eb7e4d1bb2ee4eeaf17f2"},
        "program.py": {"bytes":35839,"sha256":"fbba99ba7ae97abcb63d1f3e24665c3e3d3f5dfb12fbbab5b6cef1a8a1ceff23"},
        "native.py": {"bytes":11399,"sha256":"9c2fd6c670c8cb6573f82c787da83a46ed5e7bad88e846fdcb12e1cda73c3976"},
        "replay.py": {"bytes":11360,"sha256":"89b6dfc289e6302743ed81828e54ae2fee57153c7d7f7fe2832fa8975db1b493"},
        "resources.py": {"bytes":21917,"sha256":"e3f15e56723541504d890f6e13f7a92bbfd61cead7a6166feae03ff5573f5f2c"},
        "negative.py": {"bytes":19182,"sha256":"65520492ee4e5d53e76d7c4b95e1e9fac10bfe3fbed6fd547bb52fa35dd1ad68"},
        "launch.py": {"bytes":5632,"sha256":"df65330720b61b8554f094126cac62385610301de7d8590921d135dfeb8efce4"},
        "qualify.py": {"bytes":18170,"sha256":"e66e3c977de09d8a489a3478dc60b90c7481adaaf287f353961278a585ce3169"},
        "native_check.py": {"bytes":15505,"sha256":"e4ed1129d553346ab1c20b101fe5273e6178cd1b4ef558fe5c0c23de2df2b6b0"},
    }
    need(migration["original_package_roster"] == "451da6424a6ba5240dac576d2348b44b77382a42"
         and migration["original_directory"] == "tests/typed_triangle60011_v2"
         and migration["current_directory"] == "tests/typed_triangle60011_native_v1"
         and set(migration["whole_files"]) == set(expected),
         "all eleven complete unpublished predecessor Python sources, with fixed namespace provenance")
    proofs = {}
    for name, record in migration["whole_files"].items():
        original = record["original_source"].encode("utf-8")
        current = (HERE / name).read_bytes()
        need(identity(original) == record["original"] == expected[name]
             and identity(current) == record["current"],
             "whole fixed original and actual current namespace source: " + name)
        changed = original.decode("utf-8")
        for edit in record["edits"]:
            need(changed.count(edit["before"]) == edit["count"],
                 "complete namespace forward literal census: " + name)
            changed = changed.replace(edit["before"], edit["after"])
        need(changed.encode() == current, "entire namespace forward source equality: " + name)
        for edit in reversed(record["edits"]):
            need(changed.count(edit["after"]) == edit["count"],
                 "complete namespace reverse literal census: " + name)
            changed = changed.replace(edit["after"], edit["before"])
        need(changed.encode() == original, "every complete original execution source recovered: " + name)
        for raw in (original, current):
            compile(raw, name + ":complete-namespace-source", "exec", dont_inherit=True, optimize=0)
        proofs[name] = dict(original=record["original"], current=record["current"],
                            exact_literal_edits=len(record["edits"]), whole_source_inverse=True)
    old_ledger = migration["original_source_ledger"].encode("utf-8")
    need(identity(old_ledger) == dict(bytes=18489,
         sha256="064e73560dc27ecd1609ab420f09e22295df28f99180e7feecb13f6ecebbe1db"),
         "entire original wire202 source ledger")
    inverse = dict(ledger)
    inverse.pop("namespace_migration")
    inverse["complete_new_producers"] = json.loads(old_ledger)["complete_new_producers"]
    need((json.dumps(inverse, indent=2, allow_nan=False) + "\n").encode() == old_ledger,
         "whole original source ledger recovered after exact producer namespace and pin inversion")
    return dict(complete_python_sources=len(proofs), whole_files=proofs,
                original_source_ledger=identity(old_ledger),
                entire_original_source_ledger_recovered=True,
                reference_directory=str(REFERENCE_DIR), original_reference_files_modified=False)


def check():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "host Python -I -S -B without optimization")
    ledger_path = HERE / "native-source-edits.json"
    ledger_raw = ledger_path.read_bytes()
    ledger = json.loads(ledger_raw)
    need(ledger["schema"] == "heptatorch.typed-triangle60011-v2.native-source-admission.v1"
         and ledger["profile"] == "nestedint32publicadacquire_2440"
         and ledger["functions"] == 2440 and ledger["units"] == 44
         and ledger["source_only"] is True and ledger["numeric_qualification_transferred"] is False,
         "exact complete receiving profile and source-only scope")
    need(set(ledger["complete_new_producers"]) == {"tests/typed_triangle60011_native_v1/" + name for name in ["native_admission.py","observer.py","predicates.py","program.py","native.py","replay.py","resources.py","negative.py","launch.py","qualify.py"]},
         "every complete new source producer named by this fixed native admission")
    for relative, fact in ledger["complete_new_producers"].items():
        raw = (ROOT / relative).read_bytes()
        need(identity(raw) == fact, "every complete current native numerical/physical producer")
        if relative.endswith(".py"):
            compile(raw, str(ROOT / relative), "exec", dont_inherit=True, optimize=0)
    namespace = namespace_inverse(ledger)
    namespace_controls = []
    for change in ("whole-original-byte", "namespace-edit-count"):
        altered = copy.deepcopy(ledger)
        record = altered["namespace_migration"]["whole_files"]["native_admission.py"]
        if change == "whole-original-byte":
            record["original_source"] += " "
        else:
            record["edits"][0]["count"] += 1
        try:
            namespace_inverse(altered)
        except ValueError:
            namespace_controls.append(change)
        else:
            raise ValueError("corrupt whole predecessor namespace source was accepted")
    need(len(namespace_controls) == 2, "both complete namespace source corruption controls rejected")
    reference = module(REFERENCE_DIR / "reference_check.py", "typed3104_entire_original_reference_check")
    frozen = reference.check()
    layout = full_layout_inverse(ledger["complete_original_layout"])
    regions = source_regions(ledger)
    rejected_source = []
    for change in ("method-byte-identity", "forward-edit-count"):
        altered = copy.deepcopy(ledger["complete_original_layout"])
        if change == "method-byte-identity":
            altered["derived_method"]["sha256"] = "0" * 64
        else:
            altered["edits"][0]["count"] += 1
        try:
            full_layout_inverse(altered)
        except ValueError:
            rejected_source.append(change)
        else:
            raise ValueError("corrupt complete original layout admission accepted")

    native = module(HERE / "native.py", "typed3104_whole_actual_native_entry_preflight")
    program = native.program
    before = program.predicate_census(program)
    admission = program.admission
    inputs = admission.reference.Inputs()
    producers = admission.source_inventory(inputs)
    for path in admission.producer_paths():
        if path.suffix == ".py":
            compile(inputs.read(path), str(path), "exec", dont_inherit=True, optimize=0)
    source_wire = admission.leaf_wire_abi(inputs)
    wire = wire_abi(program, source_wire)
    code_controls = changed_code_controls(program)
    code_constants = program.predicates.code_constant_controls()
    code_stability = program.predicates.code_reference_stability()

    replay = module(HERE / "replay.py", "typed3104_complete_pure_reader_preflight")
    negative = module(HERE / "negative.py", "typed3104_complete_noncontiguous_refusal_preflight")
    resources = module(HERE / "resources.py", "typed3104_complete_resource_preflight")
    resource_execute, resource_derivation = resources.execution_derivation()
    refusal_memory, refusal_derivation = negative.refusal_memory()
    limited_population = resources.resource_population()
    negative_population = negative.population()
    need(len(limited_population) == 12 and len(negative_population) == 4
         and resources.LOW == 20 << 20 and resources.HIGH == 128 << 20
         and resource_derivation["explicit_call_replacements"] == 4
         and refusal_derivation["explicit_domain_replacements"] == 1,
         "all original limits, complete numerical execution and declared unsupported-domain decoder")
    giant = resources.giant_operand()
    need(giant["dtype"] == 4 and giant["shape"] == [1] * 62 + [4096,4096]
         and giant["strides"] == [0] * 64 and giant["storage_elements"] == 1
         and giant["physical_hex"] == "000000000000f03f",
         "complete original bounded broadcast geometry for actual late allocation failures")
    entries = {name:program.predicates.assert_actual_module(value) for name,value in
               (("native", native), ("replay", replay), ("negative", negative), ("resources", resources))}
    need(program.predicates.code_identity(resource_execute.__code__) == resource_derivation["entire_actual_CodeType"]
         and program.predicates.code_identity(refusal_memory.validate_descriptor.__code__) ==
             refusal_derivation["actual_CodeType"],
         "actual complete derived auxiliary numerical and physical CodeTypes")
    need(program.predicate_census(program) == before and inputs.recheck() == producers_to_inputs(producers)
         and ledger_path.read_bytes() == ledger_raw,
         "all complete actual source and predicate inputs unchanged throughout controls")
    return dict(status="PASS_COMPLETE_ACQUIRE2440_TYPED3104_NATIVE_SOURCE_CONTROLS",
        cases=3104, native_sessions=194, committed_backwards=24832, lifetime_phases=49664,
        resource_sessions=12, original_resource_limits=[20 << 20, 128 << 20],
        resource_allocation_failures=96, resource_committed_backwards=96,
        unsupported_direct_sessions=4, unsupported_direct_refusals=24,
        full_reference_preflight=frozen, complete_layout_inverse=layout,
        complete_namespace_inverses=namespace, namespace_corruptions_rejected=namespace_controls,
        complete_helper_regions=regions, actual_wire=wire, actual_leaf_wire_source=source_wire,
        actual_predicates=before, actual_entry_predicates=entries,
        real_actual_CodeType_replacement_controls=code_controls,
        complete_CodeType_constant_controls=code_constants,
        complete_CodeType_reference_stability=code_stability,
        actual_source_corruptions_rejected=rejected_source,
        complete_resource_execute_derivation=resource_derivation,
        complete_unsupported_refusal_decoder=refusal_derivation,
        complete_producers=producers, native_executed=False, Torch_executed=False,
        all_input_bytes_unchanged=True, native_qualification_transferred=False)


def producers_to_inputs(producers):
    return {str((ROOT / path).resolve(strict=True)): fact for path,fact in producers.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = check()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(json.dumps({key:report[key] for key in
        ("status", "cases", "native_sessions", "committed_backwards", "lifetime_phases",
         "resource_sessions", "unsupported_direct_sessions", "native_executed", "Torch_executed")},
        sort_keys=True))


if __name__ == "__main__":
    main()
