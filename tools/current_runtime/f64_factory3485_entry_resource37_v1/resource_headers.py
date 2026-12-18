"""Explicit repaired-header source entry for the unchanged complete37 proof.

The actual bf source and its complete 8c proof subject are separate identities.
The old generated reader, all of its fixed sources and every old predicate stay
byte exact.  This module grants source evidence only, never cold or runtime
qualification.
"""
import ast
import hashlib
import json
from pathlib import Path
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RELATIVE = "tools/current_runtime/f64_factory3485_entry_resource37_v1"
OLD_ROOT = HERE / "basis/c755"
OLD_BRIDGE = OLD_ROOT / "repository/tools/current_runtime/f64_factory3485_original35_materializer_v1/resource_bridge.py"
OLD_GENERATED = OLD_ROOT / "repository/tools/current_runtime/successor_admission/command_routes.py"
HEADERS = ROOT / "tools/current_runtime/f64_factory3485_entry_parameters_v1/source.py"
CANONICAL_INVERSE = ROOT / "tools/current_runtime/f64_factory3485_entry_original35_v1/source_inverse.py"
INPUTS_SHA = "51978cc2ec01e412bbb5b6f8044d69b336026201b4aaccd5258a7f51b408b76f"
SOURCE = dict(bytes=11582524, sha256="bf03720529a4afca0dc18f7294f4b60e8335ec8c4c4ba3c87697a0dab3f262e8")
PARENT = dict(bytes=11582508, sha256="8c029f6c60b42868399a68e35f25742d3d593ad6635427e83d4c4cb6b65bb84f")
CANONICAL = dict(bytes=2664217, sha256="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c")
PREVIOUS_GENERATED = dict(bytes=25327, sha256="ca861803a53e620aec73b144a77b4cd0536a371e518c33b02823626bc3cecd19")
FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")


def need(value, message):
    if not value:
        raise ValueError("entry3485 complete resource37 bridge: " + message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def git(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def read(path, expected=None, bind=None):
    path = Path(path).absolute()
    before = path.lstat()
    need(path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode)
         and before.st_nlink == 1, "one canonical single regular input")
    raw = path.read_bytes() if bind is None else bind(path, expected)
    after = path.lstat()
    need(type(raw) is bytes and len(raw) == before.st_size
         and all(getattr(before, key) == getattr(after, key) for key in FIELDS),
         "complete physical input remains unchanged")
    need(expected is None or identity(raw)["sha256"] == expected,
         "whole expected source SHA256")
    return raw


def configuration(bind=None):
    lock = json.loads(read(HERE / "inputs.json", INPUTS_SHA, bind))
    need(lock["schema"] == "heptatorch.final3485.entry-resource37-inputs.v1"
         and lock["source"] == SOURCE and lock["parent"] == PARENT
         and lock["canonical"] == CANONICAL
         and lock["old_commit"] == "c755a6ea7d5f03a416818c1829160eb9c94c0cfa"
         and lock["headers_commit"] == "cf3a85ea879c459218e0e1e62418b1e04af43277"
         and lock["canonical_inverse_commit"] == "39a14291db1b951a669ac635c95b963d122ac977"
         and lock["fixed_input_count"] == 162 and lock["old_complete_input_count"] == 149
         and lock["old_fixed_input_count"] == 147 and lock["source_only"] is True
         and lock["native_executed"] is False and lock["Torch_executed"] is False
         and lock["numerical_qualification_transferred"] is False,
         "the fixed actual source, explicit parent and complete original proof")
    rows = lock["files"]
    need(len(rows) == len({r["path"] for r in rows}) == 162,
         "all distinct fixed complete sources")
    for row in rows:
        path = Path(row["path"])
        need(not path.is_absolute() and ".." not in path.parts
             and path.as_posix() == row["path"] and row["mode"] == 0o644,
             "an exact repository-relative regular source path")
    need(sum(r["role"] == "unchanged_c755_input" for r in rows) == 147
         and sum(r["role"] == "fixed_eight_header_producer" for r in rows) == 11
         and sum(r["role"] == "whole_actual_bf_to_canonical800_inverse" for r in rows) == 4,
         "all147 prior fixed inputs, eleven header inputs and four full inverse inputs")
    prior = lock["prior_complete_input_projection"]
    need(len(prior) == len({r["original_relative_path"] for r in prior}) == 149,
         "every original149 complete input remains explicitly listed")
    need([r for r in prior if r["role"] == "unchanged_c755_input"]
         == [r for r in rows if r["role"] == "unchanged_c755_input"],
         "the old147 sources are exact, without a replacement proof")
    aggregate = {r["original_relative_path"]:r for r in prior
                 if r["role"] == "whole_original_proof_aggregate"}
    need(set(aggregate) == {"source-inputs/actual3485.hepta", "source-inputs/canonical800.hepta"}
         and {k:aggregate["source-inputs/actual3485.hepta"][k] for k in PARENT} == PARENT
         and {k:aggregate["source-inputs/canonical800.hepta"][k] for k in CANONICAL} == CANONICAL,
         "the complete two original aggregate identities are not relabelled")
    return lock


def source_paths():
    lock = configuration()
    return [Path(__file__).resolve(), HERE / "inputs.json",
            *[ROOT / r["path"] for r in lock["files"]]]


def dependencies(bind=None):
    lock = configuration(bind)
    rows = {ROOT / r["path"]:r for r in lock["files"]}
    result = {}
    for path in [Path(__file__).resolve(), HERE / "inputs.json", *rows]:
        expected = rows.get(path)
        raw = read(path, None if expected is None else expected["sha256"], bind)
        state = path.lstat()
        if expected is not None:
            need(identity(raw) == {k:expected[k] for k in ("bytes", "sha256")}
                 and git(raw) == expected["git_sha"]
                 and stat.S_IMODE(state.st_mode) == expected["mode"],
                 "all fixed original bytes, modes and Git identities")
        result[str(path)] = dict(**identity(raw),
            physical={k:getattr(state,k) for k in FIELDS})
    need(len(result) == 164, "complete physical producer closure")
    return result


def module(path, bind, name):
    raw = read(path, bind=bind)
    value = types.ModuleType(name)
    value.__file__ = str(path)
    sys.modules[name] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    need(read(path, bind=bind) == raw, "whole imported source remains exact")
    return value


def implementations(bind):
    before = dependencies(bind)
    old = module(OLD_BRIDGE, bind, "_entry3485_unchanged_c755_resource_bridge")
    headers = module(HEADERS, bind, "_entry3485_fixed_eight_header_producer")
    inverse = module(CANONICAL_INVERSE, bind, "_entry3485_fixed_canonical_inverse")
    need(len(old.source_paths()) == 141
         and set(old.source_paths()).issubset({ROOT/r["path"] for r in configuration()["files"]})
         and len(headers.source_paths()) == 11
         and set(headers.source_paths()).issubset({ROOT/r["path"] for r in configuration()["files"]}),
         "actual imported closures are exactly the fixed complete old and header packages")
    need(headers.SOURCE == SOURCE and headers.PARENT == PARENT
         and inverse.SOURCE == SOURCE["sha256"] and inverse.CANONICAL == CANONICAL["sha256"],
         "independent complete-source interfaces agree on both identities")
    need(dependencies(bind) == before, "all complete sources unchanged through import")
    return old, headers, inverse, before


def validate_header_relation(proof):
    need(proof["status"] == "PASS_ALL3485_ENTRY_PARAMETERS_AND_ORIGINAL_STATIC_GATES_ONLY"
         and proof["parent"] == PARENT and proof["source"] == SOURCE
         and proof["functions"] == 3485 and len(proof["changed_functions"]) == 8
         and proof["unchanged_complete_functions"] == 3477
         and proof["complete_function_order_unchanged"] is True
         and proof["all_3485_block_bodies_unchanged"] is True
         and proof["all_calls_instructions_returns_and_effects_unchanged"] is True
         and proof["every_ordered_argument_type_and_arity_unchanged"] is True
         and proof["entire_parent_inverse_exact"] is True
         and proof["original_static_gates_executed"] is True
         and proof["entry_parameter_gate"]["functions"] == 3485
         and proof["complete_inverse"]["whole_byte_inverse_exact"] is True
         and proof["historical_uncompilable_parent_not_declared_native_equivalent"] is True
         and proof["compiler_executed"] is False and proof["native_executed"] is False
         and proof["Torch_executed"] is False
         and proof["numerical_qualification_transferred"] is False,
         "the complete actual header/source relation and all original static gates")
    need(all(row["all_block_bytes_unchanged"] is True
             and row["all_calls_and_instruction_bytes_unchanged"] is True
             for row in proof["changed_functions"]),
         "all eight complete block bodies remain byte exact")
    return proof


def validate_actual_inverse(proof):
    need(proof["source_sha256"] == SOURCE["sha256"]
         and proof["canonical_source_sha256"] == CANONICAL["sha256"],
         "the actual bf identity is retained by the caller's complete inverse")
    original_transition = (proof.get("whole_round_trip_exact") is True
                           and proof.get("all_definitions_and_order_accounted_for") is True)
    fixed_textual = (
        proof.get("schema") == "heptatorch.f64-factory3485.complete3485-to800-inverse.v1"
        and proof.get("source_bytes") == SOURCE["bytes"] and proof.get("functions") == 3485
        and proof.get("canonical_bytes") == CANONICAL["bytes"]
        and proof.get("canonical_functions") == 800
        and proof.get("whole_actual_to_original800_source_chain_verified") is True
        and proof.get("whole_forward_roundtrip_verified") is True
        and proof.get("all_68_original_numerical_bodies_byte_identical") is True
        and proof.get("source_inverse_is_textual_ancestry_not_automatic_behavior_equivalence") is True)
    need(original_transition or fixed_textual,
         "one complete actual-source inverse, never a source hash summary")
    return proof


def source_context(rt, bind):
    need(callable(bind) and all(callable(getattr(rt, n, None))
         for n in ("actual_source", "restore_canonical", "read")),
         "the original runtime source, inverse and read interface")
    old, headers, inverse, before = implementations(bind)
    actual = rt.actual_source(bind)
    need(type(actual) is bytes and identity(actual) == SOURCE, "whole actual repaired bf source")
    parent, reverse = headers.inverse(actual, bind)
    need(identity(parent) == PARENT and reverse["whole_byte_inverse_exact"] is True,
         "all parent bytes are reconstructed through the fixed eight headers")
    header_proof = validate_header_relation(headers.prove(parent, actual, bind))
    canonical, actual_inverse = rt.restore_canonical(actual, bind)
    need(type(canonical) is bytes and identity(canonical) == CANONICAL,
         "the actual runtime inverse returns the entire canonical800 source")
    validate_actual_inverse(actual_inverse)
    independently_restored, direct = inverse.verify(actual, bind)
    need(independently_restored == canonical, "fixed bf-to800 inverse agrees with the actual runtime source")
    validate_actual_inverse(direct)
    prepare = module(OLD_ROOT / "source-join-inputs/prepare_execution.py", bind,
                     "_entry3485_complete_original_source_transition")
    transition = module(OLD_ROOT / "source-join-inputs/transition.py", bind,
                        "_entry3485_complete_original_transition")
    partition_path = OLD_ROOT / "source-join-inputs/actual-source-partition.json"
    partition_raw = read(partition_path, bind=bind)
    partition = json.loads(partition_raw)
    need(partition["source"] == PARENT and partition["functions"] == 3485
         and partition["units"] == 30 and partition["all_inputs_unchanged"] is True
         and partition["all_unit_sources_reconstructed_byte_exact"] is True
         and partition["actual_cold_build_admitted"] is False
         and partition["native_execution_performed"] is False,
         "the original source-only8c partition is retained as its own identity")
    declaration = dict(functions=3485, units=30,
        source_partition_proof_sha256=identity(partition_raw)["sha256"])
    contract, delta, parent_inverse = prepare.source_transition(
        canonical, parent, declaration, transition)
    need(parent_inverse["source_sha256"] == PARENT["sha256"]
         and parent_inverse["canonical_source_sha256"] == CANONICAL["sha256"]
         and parent_inverse["whole_round_trip_exact"] is True
         and parent_inverse["all_definitions_and_order_accounted_for"] is True,
         "the original source_transition and full restore execute for the exact parent")
    calls = dict(actual_source=0, restore_canonical=0)

    class ExplicitParentSubject:
        read = staticmethod(rt.read)

        def actual_source(self, reader):
            need(reader is bind, "the same input callback reaches the parent subject")
            calls["actual_source"] += 1
            return parent

        def restore_canonical(self, subject, reader):
            need(reader is bind and subject == parent, "whole explicit parent proof subject")
            calls["restore_canonical"] += 1
            current_contract, current_delta, current_inverse = prepare.source_transition(
                canonical, subject, declaration, transition)
            need(current_contract == contract and current_delta == delta
                 and current_inverse == parent_inverse,
                 "old transition fully reexecutes, without accepting a prior proof receipt")
            return canonical, current_inverse

    relation = dict(
        actual_source=SOURCE, explicit_parent_subject=PARENT, canonical=CANONICAL,
        actual_header_and_static_proof=header_proof,
        actual_runtime_source_inverse=actual_inverse,
        independent_actual_source_inverse=direct,
        complete_parent_source_inverse=parent_inverse,
        complete_parent_source_contract=contract,
        complete_parent_delta=identity(delta),
        original149_aggregate_input_contents=dict(parent=identity(parent), canonical=identity(canonical)),
        all_3485_block_bodies_byte_equal=True,
        source_projection_explicit=True,
        old_uncompilable_source_not_declared_native_equivalent=True)
    need(dependencies(bind) == before, "complete proof inputs unchanged before the original join")
    return old, headers, ExplicitParentSubject(), parent, canonical, relation, calls, before


def validate_result(result, old):
    need(result["status"] == "PASS_COMPLETE_ENTRY3485_RESOURCE37_SOURCE_ONLY"
         and result["actual_source"] == SOURCE and result["explicit_parent_subject"] == PARENT
         and result["canonical"] == CANONICAL
         and result["source_projection_explicit"] is True
         and result["old_c755_body_and_input_lock_unmodified"] is True
         and result["all_original149_input_contents_preserved"] is True
         and result["normal_result_owner_family_conditions_preserved"] is True,
         "the actual bf and complete8c proof remain distinct and explicit")
    relation = result["source_relation"]
    validate_header_relation(relation["actual_header_and_static_proof"])
    validate_actual_inverse(relation["actual_runtime_source_inverse"])
    validate_actual_inverse(relation["independent_actual_source_inverse"])
    need(relation["actual_source"] == SOURCE and relation["explicit_parent_subject"] == PARENT
         and relation["all_3485_block_bodies_byte_equal"] is True
         and relation["source_projection_explicit"] is True
         and relation["old_uncompilable_source_not_declared_native_equivalent"] is True,
         "all function blocks and proof premises are related explicitly")
    old.validate_result(result["complete_unchanged_parent_resource_proof"])
    need(result["complete_inputs_before"] == result["complete_inputs_after"]
         and result["parent_subject_calls"] == dict(actual_source=1, restore_canonical=1),
         "whole dependency custody and the actual complete parent invocation")
    need(all(result[k] is False for k in (
        "actual_cold_profile_admitted", "native_executed", "Torch_executed",
        "numerical_qualification_transferred", "original7_qualified",
        "original33_qualified", "full_original35_qualified")),
        "no cold, numerical or original qualification is inferred")
    return result


def resource_original_domain(rt, bind):
    old, headers, subject, parent, canonical, relation, calls, before = source_context(rt, bind)
    proof = old.resource_original_domain(subject, bind)
    old.validate_result(proof)
    need(calls == dict(actual_source=1, restore_canonical=1),
         "all37 original obligations and actual audit consume the explicit whole parent")
    after = dependencies(bind)
    need(after == before, "all164 complete source inputs remain physically unchanged")
    result = dict(
        schema="heptatorch.final3485.entry-resource37-complete-source-bridge.v1",
        status="PASS_COMPLETE_ENTRY3485_RESOURCE37_SOURCE_ONLY",
        actual_source=SOURCE, explicit_parent_subject=PARENT, canonical=CANONICAL,
        source_projection_explicit=True,
        old_c755_body_and_input_lock_unmodified=True,
        all_original149_input_contents_preserved=True,
        normal_result_owner_family_conditions_preserved=True,
        source_relation=relation, complete_unchanged_parent_resource_proof=proof,
        complete_inputs_before=before, complete_inputs_after=after,
        parent_subject_calls=calls, actual_cold_profile_admitted=False,
        native_executed=False, Torch_executed=False, numerical_qualification_transferred=False,
        original7_qualified=False, original33_qualified=False, full_original35_qualified=False)
    return validate_result(result, old)


def resource_half_audit_path(actual, canonical, rt, bind):
    old, headers, subject, parent, original, relation, calls, before = source_context(rt, bind)
    parser = old.implementation(bind)[0].c.basis(
        "tools/current_runtime/successor_image16_v1/resource_record_domain.py", bind)
    actual_raw = rt.actual_source(bind)
    need(actual == parser.functions(actual_raw) and canonical == parser.functions(original),
         "both complete supplied function maps equal the actual whole bf and canonical sources")
    parent_bodies = parser.functions(parent)
    audit = old.resource_half_audit_path(parent_bodies, canonical, subject, bind)
    need(audit["audit_source_proof_complete"] is True
         and audit["actual_source_sha256"] == PARENT["sha256"]
         and audit["full_resource7_qualification_complete"] is False,
         "the unchanged full audit executes on the explicit parent subject")
    need(dependencies(bind) == before, "all source inputs remain unchanged through the whole audit")
    return dict(
        schema="heptatorch.final3485.entry-resource37-direct-audit.v1",
        status="PASS_ENTRY3485_COMPLETE_AUDIT_SOURCE_ONLY",
        actual_source=SOURCE, explicit_parent_subject=PARENT, source_projection_explicit=True,
        audit_source_proof_complete=True, actual_source_sha256=SOURCE["sha256"],
        canonical_source_sha256=CANONICAL["sha256"], actual_functions=3485,
        actual_family_state_proof_separately_required=True,
        source_relation=relation, complete_unchanged_parent_audit=audit,
        normal_result_owner_family_conditions_preserved=True,
        full_resource7_qualification_complete=False, full_original35_qualified=False,
        native_executed=False, Torch_executed=False, numerical_qualification_transferred=False)


def function(raw, name):
    nodes = [n for n in ast.parse(raw).body if isinstance(n, ast.FunctionDef) and n.name == name]
    need(len(nodes) == 1, "one complete generated function")
    return ast.get_source_segment(raw.decode(), nodes[0])


def derive(raw, rewrite):
    need(type(raw) is bytes and identity(raw) == PREVIOUS_GENERATED,
         "the whole fixed c755 generated reader")
    own_sha = identity(read(Path(__file__).resolve()))["sha256"]
    loader = (
        '    path = HERE.parent / "f64_factory3485_entry_resource37_v1/resource_headers.py"\n'
        '    raw = rt.read(path, expected="' + own_sha + '", bind=bind)\n'
        '    need(sha(raw) == "' + own_sha + '", "whole fixed header-resource bridge")\n'
        '    implementation = types.ModuleType("original35_generated_entry3485_resource37")\n'
        '    implementation.__file__ = str(path)\n'
        '    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), implementation.__dict__)\n'
        '    need(rt.read(path, bind=bind) == raw, "complete header-resource bridge unchanged")\n')
    replacements = [
        dict(label="complete actual bf audit through explicit whole eight-header inverse",
             before=function(raw, "resource_half_audit_path"),
             after="def resource_half_audit_path(actual, canonical, rt, bind):\n" + loader
                   + "    return implementation.resource_half_audit_path(actual, canonical, rt, bind)", count=1),
        dict(label="complete actual bf resource37 entry retaining the original runtime loader",
             before=function(raw, "resource_original_domain"),
             after="def resource_original_domain(bind):\n    rt = runtime(bind)\n" + loader
                   + "    return implementation.resource_original_domain(rt, bind)", count=1)]
    changed, proof = rewrite.derive(raw, replacements,
                                   ["resource_half_audit_path", "resource_original_domain"])
    old, new = rewrite.definitions(raw), rewrite.definitions(changed)
    need(old.keys() == new.keys() and all(old[n] == new[n] for n in old
         if n not in ("resource_half_audit_path", "resource_original_domain")),
         "every other whole generated function remains byte exact")
    proof.update(actual_source=SOURCE, explicit_parent_subject=PARENT,
        complete_c755_generated_reader=PREVIOUS_GENERATED,
        old_source_constants_and_all_predicates_unmodified=True,
        complete_eight_header_inverse_required=True,
        source_projection_explicit=True, actual_cold_profile_admitted=False,
        native_executed=False, Torch_executed=False,
        original33_qualified=False, full_original35_qualified=False)
    return changed, proof

