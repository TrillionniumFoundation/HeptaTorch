"""Explicit E48 -> BF -> 8c -> canonical800 complete resource source proof.

The rejected historical BF source is a byte-exact proof subject, not the actual
program.  Every old predicate executes unchanged.  The actual E48 command has a
separate complete path-specialization proof and all original static gates.
This module neither runs nor qualifies a compiler, native image or numerical gate.
"""
import ast
import hashlib
import json
from pathlib import Path
import stat
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RELATIVE = "tools/current_runtime/f64_factory3485_noalias_resource37_v1"
OLD_REPOSITORY = HERE / "basis/bf/repository"
OLD_BRIDGE = OLD_REPOSITORY / "tools/current_runtime/f64_factory3485_entry_resource37_v1/resource_headers.py"
OLD_GENERATED = OLD_REPOSITORY / "tools/current_runtime/successor_admission/command_routes.py"
OLD_DRIVER = HERE / "basis/bf/full_entry_resource.py"
OLD_GENERATED_INVERSE = HERE / "basis/bf/generated-source-inverse.json"
NOALIAS = HERE / "basis/noalias/source.py"
RUNTIME_CALLBACK = HERE / "basis/actual-canonical/repository/tools/current_runtime/f64_factory3485_noalias_original35_v1/source_inverse.py"
INPUTS_SHA = "3e7947a964adcd90ee0bc81147961f312c8cda3960868960a1896ce8aa08a206"
SOURCE = dict(bytes=11598882, sha256="e48c4e1a0b19e42a98ac541ee863c3770221a0101f3f802d7306eddc5113a24d")
PARENT = dict(bytes=11582524, sha256="bf03720529a4afca0dc18f7294f4b60e8335ec8c4c4ba3c87697a0dab3f262e8")
OLDER_PARENT = dict(bytes=11582508, sha256="8c029f6c60b42868399a68e35f25742d3d593ad6635427e83d4c4cb6b65bb84f")
CANONICAL = dict(bytes=2664217, sha256="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c")
PREVIOUS_GENERATED = dict(bytes=25331, sha256="00bba1a1e6f60ee7e638c74c5050dc19e82457bfc17759c902bb698138742085")
FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")


def need(ok, message):
    if not ok:
        raise ValueError("noalias3485 complete resource37 bridge: " + message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def git(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def read(path, expected=None, bind=None):
    path = Path(path).absolute()
    before = path.lstat()
    need(path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode)
         and before.st_nlink == 1, "one canonical independent regular input")
    raw = path.read_bytes() if bind is None else bind(path, expected)
    after = path.lstat()
    need(type(raw) is bytes and len(raw) == before.st_size
         and all(getattr(before, key) == getattr(after, key) for key in FIELDS),
         "whole source and physical identity are unchanged")
    need(expected is None or identity(raw)["sha256"] == expected, "whole expected source SHA256")
    return raw


def configuration(bind=None):
    lock = json.loads(read(HERE / "inputs.json", INPUTS_SHA, bind))
    need(lock["schema"] == "heptatorch.final3485.noalias-resource37-inputs.v1"
         and lock["source"] == SOURCE and lock["parent"] == PARENT
         and lock["older_parent"] == OLDER_PARENT and lock["canonical"] == CANONICAL
         and lock["actual_runtime_callback_files"] == 4 and lock["previous_E48_consumer_basis_files"] == 2
         and lock["previous_E48_consumer_commit"] == "62661e0485bd1b5a3c6ceaaf1b5487e5dcaa8a1b"
         and lock["runtime_callback_commit"] == "5ec79cdc2fcce42a62415a00554dc4e62ba20ff4"
         and lock["old_commit"] == "61d9f3b37191dbecc655984f13bdf01e18dd1753"
         and lock["noalias_commit"] == "92fb04548cb8d95c6eb9ec708099fff09b948503"
         and lock["fixed_input_count"] == 194 and lock["original_noalias_controls_files"] == 1 and lock["previous_bf_source_paths"] == 164
         and lock["noalias_source_paths"] == 20 and lock["previous_generated_and_test_files"] == 3
         and lock["previous_generated"] == PREVIOUS_GENERATED
         and lock["original149_input_contents_unchanged"] is True
         and lock["source_only"] is True
         and all(lock[k] is False for k in ("compiler_executed", "native_executed", "Torch_executed")),
         "complete independent source chain and all original dependency populations")
    rows = lock["files"]
    need(len(rows) == len({r["path"] for r in rows}) == 194, "all fixed complete dependencies")
    need({role: sum(r["role"] == role for r in rows) for role in
          ("unchanged_bf_fixed_input", "fixed_noalias_source_input", "unchanged_bf_test_and_generated_input", "unchanged_noalias_controls", "fixed_actual_runtime_callback", "unchanged_E48_consumer_basis")}
         == {"unchanged_bf_fixed_input": 164, "fixed_noalias_source_input": 20,
             "unchanged_bf_test_and_generated_input": 3, "unchanged_noalias_controls": 1, "fixed_actual_runtime_callback": 4, "unchanged_E48_consumer_basis": 2}, "all previous sources and whole test producers")
    for row in rows:
        path = Path(row["path"])
        need(not path.is_absolute() and ".." not in path.parts and path.as_posix() == row["path"]
             and row["mode"] == 0o644, "exact independent relative source path")
    return lock


def source_paths():
    return [Path(__file__).resolve(), HERE / "inputs.json",
            *[HERE / row["path"] for row in configuration()["files"]]]


def dependencies(bind=None):
    lock = configuration(bind)
    rows = {HERE / r["path"]: r for r in lock["files"]}
    result = {}
    for path in source_paths():
        expected = rows[path]["sha256"] if path in rows else INPUTS_SHA if path.name == "inputs.json" and path.parent == HERE else None
        before = path.lstat()
        raw = read(path, expected, bind)
        after = path.lstat()
        need(all(getattr(before, key) == getattr(after, key) for key in FIELDS), "stable whole input")
        need(stat.S_IMODE(after.st_mode) == 0o644, "fixed regular source mode")
        if path in rows:
            row = rows[path]
            need(identity(raw) == {k: row[k] for k in ("bytes", "sha256")}
                 and git(raw) == row["git_blob_sha1"], "whole fixed input and Git identity")
        result[str(path)] = dict(**identity(raw), git_blob_sha1=git(raw),
                                physical={key: getattr(after, key) for key in FIELDS})
    need(len(result) == 196, "all196 complete bridge input files")
    return result


def module(path, bind, name):
    raw = read(path, bind=bind)
    value = types.ModuleType(name)
    value.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    need(read(path, bind=bind) == raw, "whole loaded module unchanged")
    return value


def implementations(bind=None):
    before = dependencies(bind)
    old = module(OLD_BRIDGE, bind, "unchanged_complete_bf_resource37")
    noalias = module(NOALIAS, bind, "fixed_complete_noalias_source")
    inverse = module(old.CANONICAL_INVERSE, bind, "unchanged_complete_bf_canonical_inverse")
    lock = configuration(bind)
    old_paths = {HERE / r["path"] for r in lock["files"] if r["role"] == "unchanged_bf_fixed_input"}
    noalias_paths = {HERE / r["path"] for r in lock["files"] if r["role"] == "fixed_noalias_source_input"}
    need(set(old.source_paths()) == old_paths and len(old_paths) == 164
         and set(noalias.source_paths()) == noalias_paths and len(noalias_paths) == 20,
         "both entire original physical dependency closures are exact")
    need(old.SOURCE == PARENT and old.PARENT == OLDER_PARENT and old.CANONICAL == CANONICAL
         and noalias.SOURCE == SOURCE and noalias.PARENT == PARENT,
         "each unchanged implementation has its own actual source identity")
    need(dependencies(bind) == before, "all inputs unchanged after module loading")
    return old, noalias, inverse, before


def validate_noalias_relation(proof):
    need(proof["status"] == "PASS_PUBLIC60029_NOALIAS_SOURCE_RELATION_AND_ORIGINAL_STATIC_GATES_ONLY"
         and proof["source"] == SOURCE and proof["parent"] == PARENT
         and proof["functions"] == 3485 and proof["changed_functions"] == ["command"]
         and proof["unchanged_complete_functions"] == 3484
         and proof["complete_function_order_unchanged"] is True
         and proof["complete_BF_inverse_exact"] is True
         and proof["old_three_helpers_unchanged"] is True and proof["old_dispatcher_unchanged"] is True
         and proof["original_static_gates_executed"] is True
         and proof["historical_rejected_parent_not_declared_native_equivalent"] is True,
         "complete current command specialization and unchanged 3484 whole functions")
    reverse = proof["complete_inverse"]
    need(reverse["source"] == SOURCE and reverse["parent"] == PARENT
         and reverse["whole_byte_inverse_exact"] is True
         and reverse["restored_functions"] == 3485
         and reverse["unchanged_complete_functions"] == 3484, "complete current-to-BF inverse")
    gates = proof["original_static_gates"]
    need(gates["whole_source"] == SOURCE and gates["functions"] == 3485
         and gates["all_function_SSA_checked"] is True
         and gates["original_call_arity_and_DAG"] is True
         and gates["original_highest_SSA_limit"] == 2047
         and gates["native_block_parameter_limit"] == 16, "all original whole-source static gates")
    need(proof["source_only"] is True and all(proof[k] is False for k in
         ("compiler_executed", "native_executed", "Torch_executed", "numerical_qualification_transferred")),
         "source relation does not transfer execution qualification")
    return proof


def validate_actual_inverse(report):
    if report["schema"] == "heptatorch.f64-factory3485.complete3485-to800-inverse.v1":
        need(report["source_sha256"] == SOURCE["sha256"] and report["source_bytes"] == SOURCE["bytes"]
             and report["functions"] == 3485 and report["canonical_source_sha256"] == CANONICAL["sha256"]
             and report["canonical_bytes"] == CANONICAL["bytes"] and report["canonical_functions"] == 800,
             "the actual runtime callback describes the full E48 source and canonical800")
        need(len(report["modified"]) == 100 and len(report["added"]) == 2685
             and not (set(report["modified"]) & set(report["added"])) and report["unchanged_functions"] == 700,
             "the complete actual runtime function inventory")
        need(all(report[k] is True for k in ("all_68_original_numerical_bodies_byte_identical",
             "whole_actual_to_original800_source_chain_verified", "whole_forward_roundtrip_verified",
             "source_inverse_is_textual_ancestry_not_automatic_behavior_equivalence")),
             "all whole runtime inverse, forward and original numerical-body predicates")
        need(all(report[k] is False for k in ("compiler_executed", "Torch_executed",
             "native_execution_performed", "numerical_qualification_transferred", "full_pytorch_rewrite_complete")),
             "runtime source evidence does not transfer any execution qualification")
        return report
    need(report["schema"] == "heptatorch.final3485.noalias-resource37-canonical-inverse.v1"
         and report["source"] == SOURCE and report["parent"] == PARENT
         and report["older_parent"] == OLDER_PARENT and report["canonical"] == CANONICAL
         and report["whole_BF_inverse_exact"] is True and report["whole_forward_roundtrip_exact"] is True
         and report["whole_canonical800_inverse_exact"] is True
         and report["unchanged_complete_functions"] == 3484
         and report["historical_rejected_parent_not_declared_native_equivalent"] is True,
         "complete actual E48 -> BF -> 8c -> canonical800 identity, never a source alias")
    reverse = report["complete_noalias_inverse"]
    need(reverse["source"] == SOURCE and reverse["parent"] == PARENT
         and reverse["whole_byte_inverse_exact"] is True, "all actual noalias inverse bytes")
    need(all(report[k] is False for k in ("compiler_executed", "native_executed", "Torch_executed",
         "numerical_qualification_transferred")), "canonical inverse is only source evidence")
    return report


def verify(actual, bind=None):
    """Complete source-only canonical callback; the real runtime must still bind its cold pair."""
    old, noalias, inverse, before = implementations(bind)
    need(type(actual) is bytes and identity(actual) == SOURCE, "the entire actual E48 input")
    parent, reverse = noalias.inverse(actual, bind)
    restored, forward = noalias.transform(parent, bind)
    need(identity(parent) == PARENT and restored == actual, "full actual/BF forward and inverse")
    canonical, prior = inverse.verify(parent, bind)
    old.validate_actual_inverse(prior)
    need(identity(canonical) == CANONICAL and dependencies(bind) == before, "complete canonical bytes and input postreads")
    report = dict(schema="heptatorch.final3485.noalias-resource37-canonical-inverse.v1",
        source=SOURCE, parent=PARENT, older_parent=OLDER_PARENT, canonical=CANONICAL,
        whole_BF_inverse_exact=True, whole_forward_roundtrip_exact=True,
        whole_canonical800_inverse_exact=True, unchanged_complete_functions=3484,
        complete_noalias_inverse=reverse, complete_noalias_forward=forward,
        complete_unchanged_BF_canonical_inverse=prior,
        historical_rejected_parent_not_declared_native_equivalent=True,
        compiler_executed=False, native_executed=False, Torch_executed=False,
        numerical_qualification_transferred=False)
    validate_actual_inverse(report)
    return canonical, report


def runtime_callback(bind=None):
    # Every physical dependency is independently present in the complete input lock.
    value = module(RUNTIME_CALLBACK, bind, "fixed_actual_E48_runtime_canonical_callback")
    need(value.SOURCE == SOURCE["sha256"] and value.CANONICAL == CANONICAL["sha256"],
         "the exact published callback uses actual E48, never BF")
    need(identity(read(RUNTIME_CALLBACK, bind=bind)) == dict(bytes=3374,
         sha256="46d85c1b34908fc605998a3497589a67016aabb1bcb43de8504a1e77326f6ed9"),
         "the complete published actual callback body")
    return value


def source_context(rt, bind):
    need(callable(bind) and all(callable(getattr(rt, name, None)) for name in
         ("actual_source", "restore_canonical", "read")), "whole actual runtime source and original reader APIs")
    old, noalias, inverse, before = implementations(bind)
    actual = rt.actual_source(bind)
    need(type(actual) is bytes and identity(actual) == SOURCE, "actual source is E48, never the BF subject")
    parent, reverse = noalias.inverse(actual, bind)
    need(identity(parent) == PARENT, "all bytes of explicit historical BF subject")
    current_relation = noalias.prove(parent, actual, bind)
    validate_noalias_relation(current_relation)
    canonical, runtime_inverse = rt.restore_canonical(actual, bind)
    validate_actual_inverse(runtime_inverse)
    need(runtime_inverse["schema"] == "heptatorch.f64-factory3485.complete3485-to800-inverse.v1",
         "the actual runtime exposes the newly published E48 callback contract")
    callback = runtime_callback(bind)
    callback_canonical, callback_report = callback.verify(actual, bind)
    validate_actual_inverse(callback_report)
    need(callback_canonical == canonical and callback_report == runtime_inverse,
         "every actual runtime callback field equals its independently executed complete fixed producer")
    direct_canonical, direct = verify(actual, bind)
    need(canonical == direct_canonical and identity(canonical) == CANONICAL,
         "caller and independent complete canonical800 inverse agree byte for byte")
    calls = dict(actual_source=0, restore_canonical=0)

    class ExplicitBFSubject:
        """Full rejected-parent proof input; explicitly not the runtime E48 source."""
        read = staticmethod(rt.read)

        def actual_source(self, reader):
            need(reader is bind, "same original input reader for the BF proof subject")
            calls["actual_source"] += 1
            return parent

        def restore_canonical(self, subject, reader):
            need(reader is bind and type(subject) is bytes and subject == parent
                 and identity(subject) == PARENT, "complete BF subject, not an E48 alias")
            calls["restore_canonical"] += 1
            restored, evidence = inverse.verify(subject, reader)
            old.validate_actual_inverse(evidence)
            need(restored == canonical, "unchanged BF callback reconstructs every canonical byte")
            return restored, evidence

    relation = dict(actual_source=SOURCE, explicit_BF_subject=PARENT,
        older_8c_subject=OLDER_PARENT, canonical=CANONICAL,
        actual_runtime_callback=dict(bytes=3374, sha256="46d85c1b34908fc605998a3497589a67016aabb1bcb43de8504a1e77326f6ed9"),
        actual_runtime_callback_commit="5ec79cdc2fcce42a62415a00554dc4e62ba20ff4",
        complete_actual_runtime_callback_report_equal=True,
        all_four_actual_runtime_callback_inputs_bound=True,
        actual_noalias_relation_and_static_gates=current_relation,
        complete_noalias_inverse=reverse, caller_actual_canonical_inverse=runtime_inverse,
        independent_actual_canonical_inverse=direct,
        command_only_changed=True, all_other3484_complete_functions_unchanged=True,
        old_BF_implementation_and_164_inputs_byte_exact=True,
        old149_input_contents_and_all_old_predicates_preserved=True,
        historical_rejected_parent_not_declared_native_equivalent=True)
    need(dependencies(bind) == before, "all196 source inputs unchanged through the full source relation")
    return old, noalias, ExplicitBFSubject(), actual, parent, canonical, relation, calls, before


def validate_result(result, old):
    need(result["schema"] == "heptatorch.final3485.noalias-resource37-complete-source-bridge.v1"
         and result["status"] == "PASS_COMPLETE_NOALIAS3485_RESOURCE37_SOURCE_ONLY"
         and result["actual_source"] == SOURCE and result["explicit_BF_subject"] == PARENT
         and result["older_8c_subject"] == OLDER_PARENT and result["canonical"] == CANONICAL
         and result["source_projection_explicit"] is True
         and result["old_BF_implementation_and_164_inputs_byte_exact"] is True
         and result["all_original149_input_contents_preserved"] is True
         and result["normal_result_owner_family_conditions_preserved"] is True,
         "distinct actual source and complete old proof with all conditions")
    relation = result["source_relation"]
    need(relation["actual_runtime_callback"] == dict(bytes=3374,
         sha256="46d85c1b34908fc605998a3497589a67016aabb1bcb43de8504a1e77326f6ed9")
         and relation["actual_runtime_callback_commit"] == "5ec79cdc2fcce42a62415a00554dc4e62ba20ff4"
         and relation["complete_actual_runtime_callback_report_equal"] is True
         and relation["all_four_actual_runtime_callback_inputs_bound"] is True,
         "the complete actual canonical callback is bound and actually compared")
    validate_noalias_relation(relation["actual_noalias_relation_and_static_gates"])
    validate_actual_inverse(relation["caller_actual_canonical_inverse"])
    validate_actual_inverse(relation["independent_actual_canonical_inverse"])
    need(relation["command_only_changed"] is True
         and relation["all_other3484_complete_functions_unchanged"] is True
         and relation["old_BF_implementation_and_164_inputs_byte_exact"] is True
         and relation["old149_input_contents_and_all_old_predicates_preserved"] is True
         and relation["historical_rejected_parent_not_declared_native_equivalent"] is True,
         "all complete unchanged bodies, original gates and historical failure boundaries")
    c755 = old.module(old.OLD_BRIDGE, None, "unchanged_nested_resource_validator")
    old.validate_result(result["complete_unchanged_BF_resource_proof"], c755)
    need(result["BF_subject_calls"] == dict(actual_source=1, restore_canonical=1),
         "the entire old BF proof actually consumed and restored its full subject")
    need(len(result["complete_inputs_before"]) == 196
         and result["complete_inputs_before"] == result["complete_inputs_after"],
         "all physical inputs completely reread after the actual proof")
    need(all(result[k] is False for k in ("actual_cold_profile_admitted", "compiler_executed",
         "native_executed", "Torch_executed", "numerical_qualification_transferred",
         "original7_qualified", "original33_qualified", "full_original35_qualified")),
         "source evidence does not qualify any executable or numerical gate")
    return result


def resource_original_domain(rt, bind):
    old, noalias, subject, actual, parent, canonical, relation, calls, before = source_context(rt, bind)
    proof = old.resource_original_domain(subject, bind)
    c755 = old.module(old.OLD_BRIDGE, bind, "unchanged_c755_validation_for_actual_noalias")
    old.validate_result(proof, c755)
    need(calls == dict(actual_source=1, restore_canonical=1), "the whole old BF resource proof was actually replayed")
    after = dependencies(bind)
    need(before == after, "all actual complete source inputs unchanged")
    result = dict(schema="heptatorch.final3485.noalias-resource37-complete-source-bridge.v1",
        status="PASS_COMPLETE_NOALIAS3485_RESOURCE37_SOURCE_ONLY",
        actual_source=SOURCE, explicit_BF_subject=PARENT, older_8c_subject=OLDER_PARENT, canonical=CANONICAL,
        source_projection_explicit=True, old_BF_implementation_and_164_inputs_byte_exact=True,
        all_original149_input_contents_preserved=True, normal_result_owner_family_conditions_preserved=True,
        source_relation=relation, complete_unchanged_BF_resource_proof=proof,
        complete_inputs_before=before, complete_inputs_after=after, BF_subject_calls=calls,
        actual_cold_profile_admitted=False, compiler_executed=False, native_executed=False, Torch_executed=False,
        numerical_qualification_transferred=False, original7_qualified=False,
        original33_qualified=False, full_original35_qualified=False)
    return validate_result(result, old)


def resource_half_audit_path(actual, canonical, rt, bind):
    old, noalias, subject, actual_raw, parent, original, relation, calls, before = source_context(rt, bind)
    c755 = old.module(old.OLD_BRIDGE, bind, "unchanged_c755_parser_for_actual_noalias")
    parser = c755.implementation(bind)[0].c.basis(
        "tools/current_runtime/successor_image16_v1/resource_record_domain.py", bind)
    need(actual == parser.functions(actual_raw) and canonical == parser.functions(original),
         "both supplied complete maps equal actual E48 and canonical800 bytes")
    audit = old.resource_half_audit_path(parser.functions(parent), canonical, subject, bind)
    need(audit["audit_source_proof_complete"] is True
         and audit["actual_source_sha256"] == PARENT["sha256"]
         and audit["full_resource7_qualification_complete"] is False,
         "the unchanged full half-audit actually ran on the explicit BF subject")
    after = dependencies(bind)
    need(after == before, "all complete physical inputs remain unchanged")
    return dict(schema="heptatorch.final3485.noalias-resource37-direct-audit.v1",
        status="PASS_NOALIAS3485_COMPLETE_AUDIT_SOURCE_ONLY", actual_source=SOURCE,
        explicit_BF_subject=PARENT, older_8c_subject=OLDER_PARENT, source_projection_explicit=True,
        audit_source_proof_complete=True, actual_source_sha256=SOURCE["sha256"],
        canonical_source_sha256=CANONICAL["sha256"], actual_functions=3485,
        source_relation=relation, complete_unchanged_BF_audit=audit,
        complete_inputs_before=before, complete_inputs_after=after,
        actual_family_state_proof_separately_required=True,
        normal_result_owner_family_conditions_preserved=True,
        full_resource7_qualification_complete=False, full_original35_qualified=False,
        compiler_executed=False, native_executed=False, Torch_executed=False,
        numerical_qualification_transferred=False)


def function(raw, name):
    nodes = [n for n in ast.parse(raw).body if isinstance(n, ast.FunctionDef) and n.name == name]
    need(len(nodes) == 1, "one entire generated function")
    return ast.get_source_segment(raw.decode(), nodes[0])


def derive(raw, rewrite):
    need(type(raw) is bytes and identity(raw) == PREVIOUS_GENERATED,
         "the whole unchanged previous BF generated command reader")
    own_sha = identity(read(Path(__file__).resolve()))["sha256"]
    loader = (
        '    path = HERE.parent / "f64_factory3485_noalias_resource37_v1/resource_noalias.py"\n'
        '    raw = rt.read(path, expected="' + own_sha + '", bind=bind)\n'
        '    need(sha(raw) == "' + own_sha + '", "whole fixed noalias resource bridge")\n'
        '    implementation = types.ModuleType("original35_generated_noalias3485_resource37")\n'
        '    implementation.__file__ = str(path)\n'
        '    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), implementation.__dict__)\n'
        '    need(rt.read(path, bind=bind) == raw, "whole noalias resource bridge unchanged")\n')
    replacements = [dict(label="whole E48 half audit via explicit BF and eight-header inverse",
        before=function(raw, "resource_half_audit_path"),
        after="def resource_half_audit_path(actual, canonical, rt, bind):\n" + loader
              + "    return implementation.resource_half_audit_path(actual, canonical, rt, bind)", count=1),
        dict(label="whole E48 resource37 entry retaining actual runtime admission",
        before=function(raw, "resource_original_domain"),
        after="def resource_original_domain(bind):\n    rt = runtime(bind)\n" + loader
              + "    return implementation.resource_original_domain(rt, bind)", count=1)]
    changed, proof = rewrite.derive(raw, replacements, ["resource_half_audit_path", "resource_original_domain"])
    old, new = rewrite.definitions(raw), rewrite.definitions(changed)
    need(old.keys() == new.keys() and all(old[n] == new[n] for n in old
         if n not in ("resource_half_audit_path", "resource_original_domain")),
         "all other complete generated definitions are unchanged")
    proof.update(actual_source=SOURCE, explicit_BF_subject=PARENT, older_8c_subject=OLDER_PARENT,
        whole_previous_BF_generated_reader=PREVIOUS_GENERATED, source_projection_explicit=True,
        complete_noalias_relation_and_static_gates_required=True,
        entire_old_BF_resource_and_all_conditions_preserved=True,
        actual_runtime_loader_preserved=True, actual_cold_profile_admitted=False,
        compiler_executed=False, native_executed=False, Torch_executed=False,
        original33_qualified=False, full_original35_qualified=False)
    return changed, proof
