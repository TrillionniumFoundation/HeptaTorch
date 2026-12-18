"""Connect the generated original resource entry to the complete fixed37 join.

The old generated functions remain recoverable through one whole-file inverse.
The frozen resource proof package is copied byte for byte into an independent
source basis, because its complete custody closure includes earlier materializer
documentation and producers.  No cold profile or execution result is supplied.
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
RELATIVE = "tools/current_runtime/f64_factory3485_original35_materializer_v1"
BASIS = RELATIVE + "/resource-basis/repository"
JOIN = BASIS + "/tools/current_runtime/f64_factory3485_resource37_v1/resource37.py"
INPUTS_SHA = "32feaae82107d08ca797760e42240f5ff20b4f4b70296409cb66c39dc23e10f1"
PARENT_SHA = "622f702e251ae57f2557411e19994351eecec1503833c717b0f4d1dcc04db817"
PARENT_BYTES = 29012
ORIGINAL_SHA = "75cffaf9d44a16b22e582a5141d74d86f995f5c4dd3d48cc77d3298bb5d834f9"
SOURCE = "8c029f6c60b42868399a68e35f25742d3d593ad6635427e83d4c4cb6b65bb84f"
CANONICAL = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")


def need(ok, message):
    if not ok:
        raise ValueError("final3485 generated resource37 bridge: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def read(path, expected=None, bind=None):
    path = Path(path).absolute()
    before = path.lstat()
    need(path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode)
         and before.st_nlink == 1, "one canonical single regular source input")
    raw = path.read_bytes() if bind is None else bind(path, expected)
    after = path.lstat()
    need(type(raw) is bytes and len(raw) == after.st_size
         and all(getattr(before, name) == getattr(after, name) for name in FIELDS),
         "complete physical source unchanged while reading")
    need(expected is None or sha(raw) == expected, "entire pinned source bytes: " + str(path))
    return raw


def configuration(bind=None):
    raw = read(HERE / "resource-inputs.json", INPUTS_SHA, bind)
    value = json.loads(raw)
    need(value["schema"] == "heptatorch.final3485.materializer-resource-source-inputs.v1"
         and value["source"] == dict(bytes=11582508, sha256=SOURCE)
         and value["canonical"] == dict(bytes=2664217, sha256=CANONICAL)
         and value["resource37_commit"] == "3e2dc10080b1a630577c97329498131269f23d48"
         and value["audit_commit"] == "0cba3cc04d06636cc7b7b67121959d557da27352"
         and value["resource_basis_relative"] == BASIS
         and value["complete_resource37_and_actual_audit_sources"] is True
         and value["every_basis_file_copied_byte_exact"] is True
         and value["source_only"] is True
         and value["numerical_qualification_transferred"] is False,
         "the complete fixed resource source package, never an old proof receipt")
    rows = value["files"]
    need(type(rows) is list and len(rows) == 139
         and len({row["path"] for row in rows}) == len(rows)
         and len({row["original_path"] for row in rows}) == len(rows),
         "all139 complete original and current dependencies")
    for row in rows:
        original = Path(row["original_path"])
        need(not original.is_absolute() and ".." not in original.parts
             and original.as_posix() == row["original_path"]
             and row["path"] == BASIS + "/" + row["original_path"],
             "explicit whole-source relocation without path aliases")
    return value


def source_paths():
    config = configuration()
    return [Path(__file__).resolve(), HERE / "resource-inputs.json",
            *[ROOT / row["path"] for row in config["files"]]]


def dependencies(bind=None):
    config = configuration(bind)
    fixed = {ROOT / row["path"]: row for row in config["files"]}
    paths = [Path(__file__).resolve(), HERE / "resource-inputs.json", *fixed]
    need(len(paths) == len(set(paths)) == 141, "entire distinct bridge and139-file proof closure")
    result = {}
    for path in paths:
        expected = fixed.get(path)
        raw = read(path, None if expected is None else expected["sha256"], bind)
        current = path.lstat()
        if expected is not None:
            need(len(raw) == expected["bytes"]
                 and stat.S_IMODE(current.st_mode) == expected["mode"]
                 and hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
                     == expected["git_sha"], "whole original bytes, Git object and mode")
        result[str(path)] = dict(**identity(raw),
            physical={name: getattr(current, name) for name in FIELDS})
    return result


def implementation(bind=None):
    before = dependencies(bind)
    path = ROOT / JOIN
    raw = read(path, before[str(path)]["sha256"], bind)
    module = types.ModuleType("_generated_original35_complete_resource37")
    module.__file__ = str(path)
    sys.modules[module.__name__] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(read(path) == raw, "whole fixed join unchanged through import")
    need(all(callable(getattr(module, name, None)) for name in
             ("source_paths", "prove_resource_sources", "resource_original_domain",
              "resource_half_audit_path")),
         "the complete resource37 API")
    declared = {ROOT / row["path"] for row in configuration()["files"]}
    actual = module.source_paths()
    need(len(actual) == len(set(actual)) == 139 and set(actual) == declared,
         "actual imported source_paths exactly matches every locked whole file")
    need(dependencies(bind) == before, "complete source closure unchanged through import")
    return module, before


def reader_contract(bind=None):
    module, before = implementation(bind)
    raw = read(module.__file__, bind=bind)
    tree = ast.parse(raw)
    expected = {
        "resource_original_domain": ["rt", "bind"],
        "resource_half_audit_path": ["actual", "canonical", "rt", "bind"],
        "prove_resource_sources": ["source", "canonical", "rt", "bind", "inverse"],
    }
    for name, arguments in expected.items():
        nodes = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name]
        need(len(nodes) == 1, "one entire fixed public function: " + name)
        args = nodes[0].args
        need([a.arg for a in args.args] == arguments and not args.posonlyargs
             and not args.kwonlyargs and not args.vararg and not args.kwarg and not args.defaults,
             "complete fixed source API: " + name)
    return dict(resource37_commit=configuration()["resource37_commit"],
        actual_audit_commit=configuration()["audit_commit"], join_relative=JOIN,
        join=identity(raw), complete_locked_input_count=139,
        full_bridge_input_count=len(before), all_original_files_copied_byte_exact=True,
        fixed_source_sha256=SOURCE, fixed_canonical_sha256=CANONICAL,
        source_contract_only=True, complete_resource_join_executed=False,
        actual_cold_profile_admitted=False, native_executed=False, Torch_executed=False)


def validate_result(result):
    need(type(result) is dict
         and result["status"] == "PASS_COMPLETE_CURRENT37_RESOURCE_SOURCE_JOIN_ONLY"
         and result["source_sha256"] == SOURCE and result["functions"] == 3485
         and result["all_original37_source_obligations_preserved"] is True,
         "this invocation executed the full current37 source join")
    inverse = result["actual_current_source_inverse"]
    need(inverse["source_sha256"] == SOURCE
         and inverse["canonical_source_sha256"] == CANONICAL
         and inverse["whole_round_trip_exact"] is True
         and inverse["all_definitions_and_order_accounted_for"] is True,
         "complete actual source inverse from the original independent transition")
    census = result["complete_actual_original37_obligations"]
    need(census["original_obligations"] == 37
         and census["explicitly_admitted_changed_bodies"] == 10
         and census["unchanged_complete_original_bodies"] == 27
         and len(result["obligations"]) == 10
         and len(census["every_original_obligation"]) == 37,
         "all ten changed and twenty-seven whole unchanged original obligations")
    audit = result["actual_dtype_audit_original_domain"]
    need(audit["audit_source_proof_complete"] is True
         and audit["actual_source_sha256"] == SOURCE
         and audit["canonical_source_sha256"] == CANONICAL
         and audit["actual_functions"] == 3485
         and audit["actual_family_state_proof_separately_required"] is True
         and audit["full_resource7_qualification_complete"] is False,
         "complete actual audit, original family and runtime conditions")
    need(result["historical_canonical800_changed_R4_obligations"]
         == ["command_argument", "dtype_audit", "to_command", "typed_command", "typed_fill"],
         "all five original fusion relations")
    route = result["actual_original_command_route"]
    need(route["complete_actual_dispatch_source_proof"]["complete_domains"] == 12
         and len(route["complete_actual_dispatch_source_proof"]["domains"]) == 12,
         "all twelve actual-root source domains are executed inside the full join")
    need(result["original_dtype_domain"] == [0, 1, 2, 3]
         and result["original_resource_requests_must_exclude_unary_opcode"] == 3
         and result["every_complete_actual_owner_requires_independent_domain_readback"] is True
         and result["family_trace_required"] is True
         and result["family_trace_status"] == "PENDING_FULL_EXECUTION_TRACE"
         and result["universal_family_word_noninterference_proved"] is False
         and result["source_inputs_before"] == result["source_inputs_after"],
         "all original family, whole Owner and physical source premises remain")
    need(all(result[name] is False for name in (
        "original_numeric_or_resource_assertions_modified",
        "historical_bodies_substituted_for_actual_bodies", "native_executed",
        "Torch_executed", "runtime_qualification_transferred",
        "full_resource7_qualification_complete", "full_original35_qualified")),
        "a source proof cannot supply original7/35 or numerical qualification")
    return result


def resource_original_domain(rt, bind):
    need(callable(bind) and all(callable(getattr(rt, name, None))
         for name in ("actual_source", "restore_canonical", "read")),
         "the original real runtime source/read/inverse interface")
    module, before = implementation(bind)
    result = module.resource_original_domain(rt, bind)
    validate_result(result)
    after = dependencies(bind)
    need(after == before, "all141 whole source inputs unchanged through the actual full join")
    result["generated_resource_bridge"] = dict(
        resource37_commit=configuration()["resource37_commit"], join_relative=JOIN,
        complete_resource37_execution_performed=True, old_generated_body_recoverable=True,
        complete_input_closure_before=before, complete_input_closure_after=after,
        actual_cold_profile_admitted=False, native_executed=False,
        original7_qualified=False, full_original35_qualified=False)
    return result


def resource_half_audit_path(actual, canonical, rt, bind):
    module, before = implementation(bind)
    result = module.resource_half_audit_path(actual, canonical, rt, bind)
    need(result["audit_source_proof_complete"] is True
         and result["actual_source_sha256"] == SOURCE
         and result["canonical_source_sha256"] == CANONICAL
         and result["actual_family_state_proof_separately_required"] is True
         and result["full_resource7_qualification_complete"] is False,
         "the actual audit entry preserves its original premises")
    need(dependencies(bind) == before, "whole proof inputs unchanged through the complete audit")
    return result


def function(raw, name):
    nodes = [n for n in ast.parse(raw).body
             if isinstance(n, ast.FunctionDef) and n.name == name]
    need(len(nodes) == 1, "one complete original function: " + name)
    return ast.get_source_segment(raw.decode(), nodes[0])


def generated_loader(bridge_sha):
    return (
        '    path = HERE.parent / "' + RELATIVE.split("/")[-1] + '/resource_bridge.py"\n'
        '    raw = rt.read(path, expected="' + bridge_sha + '", bind=bind)\n'
        '    need(sha(raw) == "' + bridge_sha + '", "whole fixed current37 resource bridge")\n'
        '    implementation = types.ModuleType("original35_generated_complete_resource37")\n'
        '    implementation.__file__ = str(path)\n'
        '    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), implementation.__dict__)\n'
        '    need(rt.read(path, bind=bind) == raw, "whole resource bridge unchanged")\n'
    )


def derive(raw, rewrite):
    need(type(raw) is bytes and identity(raw) == dict(bytes=PARENT_BYTES, sha256=PARENT_SHA),
         "the entire f51abc generated command reader before this independent stage")
    original = read(HERE / "basis/command_routes.py", ORIGINAL_SHA)
    old_audit = function(raw, "resource_half_audit_path")
    need(old_audit == function(original, "resource_half_audit_path"),
         "the whole original rejecting audit body is explicitly retained as inverse input")
    own = read(Path(__file__).resolve())
    loader = generated_loader(sha(own))
    replacements = [
        dict(label="complete current audit through the fixed139-input proof package",
             before=old_audit,
             after="def resource_half_audit_path(actual, canonical, rt, bind):\n" + loader
                   + "    return implementation.resource_half_audit_path(actual, canonical, rt, bind)",
             count=1),
        dict(label="actual generated resource entry executes all37 obligations and actual audit",
             before=function(raw, "resource_original_domain"),
             after="def resource_original_domain(bind):\n    rt = runtime(bind)\n" + loader
                   + "    return implementation.resource_original_domain(rt, bind)",
             count=1),
    ]
    changed, proof = rewrite.derive(raw, replacements,
        ["resource_half_audit_path", "resource_original_domain"])
    old, new = rewrite.definitions(raw), rewrite.definitions(changed)
    need(old.keys() == new.keys()
         and all(old[name] == new[name] for name in old if name not in
                 ("resource_half_audit_path", "resource_original_domain")),
         "every other complete generated function remains byte exact")
    proof.update(
        complete_previous_generated_reader=identity(raw),
        original_rejecting_audit_definition=identity(old_audit.encode()),
        resource37_commit="3e2dc10080b1a630577c97329498131269f23d48",
        whole_original_audit_body_recoverable=True,
        all_other_complete_generated_functions_unchanged=True,
        resource_bridge_sha256=sha(own), resource_input_lock_sha256=INPUTS_SHA,
        generated_full_resource_entry_execution_pending=True,
        source_generation_only=True, actual_cold_profile_admitted=False,
        native_executed=False, Torch_executed=False,
        original206_materialized=False, original221_inputs_materialized=False,
        original33_source_gates_passed=False, full_original35_qualified=False,
    )
    return changed, proof
