"""Complete current CI source/65/machine bridge for the complete original731/additional1068 classification gate.

The historical H adapter remains present and unused on this route.  The generic
build verifier gains only explicit physical mappings and a named CI projection.
"""
import ast
import copy
import hashlib
import json
import re
from pathlib import Path
import struct
import sys
import types

CI_ADMISSION_PIN = {"bytes": 34307, "sha256": "350e251a7856b08263b61aac5f04041e13a06dae4ee6ee518976f3ce448c76f0"}
ORIGINAL_AUTHORITY_PIN = {"bytes": 15940, "sha256": "193e934146d775727adead00866503d836ff595768c609a56dd79811f035e168"}
SOURCE_SCHEMA = "heptatorch.current110.ci-classification1799.source110-projection.v1"
SOURCE_STATUS = "PASS_CURRENT110_CI_SOURCE_PROJECTION_ONLY"
ENDPOINT_SCHEMA = "heptatorch.classification1799.current-ci-classification1799-cold-endpoint.v1"
BINDING_SCHEMA = "heptatorch.classification1799.current-ci-classification1799-binding.v1"
HEADER_INPUTS = {
    "header_parent_source": {"bytes": 307129, "sha256": "cf0678cdd1799aeb9d4cbd79814b654dc77b911228ce119067df33c698e2870c"},
    "header_candidate_source": {"bytes": 309879, "sha256": "0e90decbccf6cdb4497b585a2aa465e93cc6a94cf4a8d21219d5c5d2ce583cf0"},
    "header_source_derivation": {"bytes": 7824, "sha256": "d523e6247aabd41b1ff2855df0bcd137abbaee685a979f62f4bbf507bfc38e4c"},
    "header_model": {"bytes": 24974, "sha256": "039ab78d2d91a4da234262192f33374b02ca8627bc4bf72d212ca3821bd5e39c"},
}


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def parse(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, "duplicate current CI evidence key")
            result[key] = value
        return result
    def constant(value):
        raise ValueError("nonfinite current CI evidence constant: " + value)
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=constant)


def ident(row):
    need(type(row) is dict and set(row) == {"path", "bytes", "sha256"},
         "one complete current physical evidence row")
    need(type(row["path"]) is str and Path(row["path"]).is_absolute()
         and ".." not in Path(row["path"]).parts, "absolute ordinary current evidence path")
    need(type(row["bytes"]) is int and row["bytes"] >= 0
         and type(row["sha256"]) is str and len(row["sha256"]) == 64
         and all(c in "0123456789abcdef" for c in row["sha256"]), "whole current evidence identity")
    return {k: row[k] for k in ("bytes", "sha256")}


def watcher(strict):
    rows, versions = {}, {}
    def take(row):
        wanted = ident(row)
        path = Path(row["path"])
        before = strict.identity(path.lstat())
        raw = strict.read(path, row)
        after = strict.identity(path.lstat())
        need(before == after and pin(raw) == wanted, "whole stable current CI authority input")
        need(row["path"] not in rows or rows[row["path"]] == row, "one complete pin per input path")
        need(row["path"] not in versions or versions[row["path"]] == after,
             "every physical input version is stable across the whole verification")
        rows[row["path"]] = dict(row)
        versions[row["path"]] = after
        return raw
    def final():
        for row in list(rows.values()):
            take(row)
    return take, final, rows


def module(raw, path, name, injected=None):
    ast.parse(raw, filename=str(path))
    result = types.ModuleType(name)
    result.__file__ = str(path)
    if injected:
        result.__dict__.update(injected)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


def complete_admission(strict, controls, lock, actual, take):
    path = Path(controls) / "CI_ADMISSION.py"
    raw = strict.read(path, CI_ADMISSION_PIN)
    need(pin(raw) == CI_ADMISSION_PIN, "whole approved 34307-byte CI65/machine gate")
    A = module(raw, path, "_numeric975_complete_current_ci_admission",
               {"need": need, "pin": pin, "enc": enc, "parse": parse, "Path": Path})
    result = A.api_verify_ci_endpoint(take, lock, actual)
    need(result["units_decoded"] == 64 and result["processes"] == 65
         and result["all_original14_limits"] is True
         and result["all64_views_and_whole_stack_recomputed"] is True
         and result["whole_link_request_equal"] is True
         and result["native_execution"] is False and result["numerical_qualification"] is None,
         "complete fresh physical source/65/64 checks precede any numerical execution")
    return A, result


def complete_header(A, actual, cold, build, profile, take):
    """Replay the complete unchanged header function from the actual CI controller."""
    controller = take(actual["cold"]["controller"])
    need(pin(controller) == A.CI_CONTROLLER_PINS["cold"], "whole actual CI65 controller source")
    text = controller.decode("utf-8", "strict")
    definitions = {n.name: ast.get_source_segment(text, n)
                   for n in ast.parse(text).body if isinstance(n, ast.FunctionDef)}
    names = ("pin", "enc", "unique", "parse", "need", "ident", "module", "fresh_image_stack")
    need(all(name in definitions for name in names), "all complete original header-model helpers")
    request = parse(take(actual["cold"]["request"]))
    tool_root = Path(request["linker"]).parent
    need(Path(request["compiler"]) == tool_root / "inputs" / "stack-module-compiler",
         "same original four-tool build directory")
    headers = {
        "header_parent_source": {"path": str(tool_root / "sources/parent-linker.hepta"),
                                 **HEADER_INPUTS["header_parent_source"]},
        "header_candidate_source": {"path": str(tool_root / "sources/candidate-linker.hepta"),
                                    **HEADER_INPUTS["header_candidate_source"]},
        "header_source_derivation": {"path": str(tool_root / "sources/page_stack_source.py"),
                                     **HEADER_INPUTS["header_source_derivation"]},
        "header_model": {"path": str(Path(actual["cold"]["controller"]["path"]).with_name(
            "CHECK_COMPLETE_ORIGINAL_HEADER.py")), **HEADER_INPUTS["header_model"]},
    }
    expected_files = {name: HEADER_INPUTS[key] for name, key in (
        ("PARENT_SOURCE.hepta", "header_parent_source"),
        ("CANDIDATE_SOURCE.hepta", "header_candidate_source"),
        ("page_stack_source.py", "header_source_derivation"))}
    scope = {"__name__": "_numeric975_unchanged_ci_header_helpers",
             "__file__": actual["cold"]["controller"]["path"],
             "ast": ast, "hashlib": hashlib, "json": json, "types": types, "struct": struct,
             "Path": Path, "FRESH_STARTUP_FROZEN": headers, "EXPECTED_FILES": expected_files}
    for name in names:
        exec(compile(definitions[name], scope["__file__"] + "#" + name,
                     "exec", dont_inherit=True, optimize=0), scope)
    value = scope["fresh_image_stack"](take, headers, take(actual["native"]),
        build["stack"]["maximum_path_bytes"], build["stack"]["required_stack_bytes"])
    need(take(cold["complete_current_image_startup_stack"]) == enc(value),
         "entire newly replayed original header equals the actual current image proof")
    need(value["whole_actual_HIA_header_executed"] is True
         and value["all_original_error_guard_cleanup_bytes_checked"] is True
         and value["maximum_stack_bytes"] == profile["original14_limits"]["stack_bytes"]
         and value["maximum_image_bytes"] == profile["original14_limits"]["image_bytes"]
         and value["application_executed"] is False and value["resource_test_qualification"] is None,
         "both guard pages, all error paths and original caps remain separate from the 24MiB test")
    return value, {name: pin(definitions[name].encode()) for name in names}


def execution_source_maps(actual, cold, build, profile, index, take):
    original = take(index["source82"]["tools/current_runtime/build.py"])
    inspector = take(index["source82"]["tools/stack_budget/inspect_stack.py"])
    executed = take(cold["executed_builder"])
    before = b'LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"\n'
    after = b'LINKER = "9bfa0583f822697d54669542fbf3dd0f31893bee145384947a538114b4534322"\n'
    need(original.count(before) == executed.count(after) == 1
         and original.replace(before, after, 1) == executed
         and executed.replace(after, before, 1) == original,
         "entire original builder differs only in the separately built fixed linker pin")
    expected = dict(original=pin(original), derived=pin(executed),
                    before_utf8=before.decode(), after_utf8=after.decode(),
                    offset=original.index(before), forward_complete_bytes_equal=True,
                    reverse_complete_bytes_equal=True, stack_inspector=pin(inspector))
    need(take(cold["executed_builder_relation"]) == enc(expected),
         "whole actual CI builder relation is freshly reconstructed")
    request = parse(take(actual["cold"]["request"]))
    package = Path(request["package"])
    executed_inspector = package / profile["stack_inspector"]["path"]
    need(take(dict(path=str(executed_inspector), **pin(inspector))) == inspector,
         "entire executed stack inspector is unchanged")
    source_rows = {
        cold["executed_builder"]["path"]: {
            "logical_source": "source82/tools/current_runtime/build.py",
            "original_identity": pin(original), "executed_identity": pin(executed)},
        str(executed_inspector): {
            "logical_source": "source82/tools/stack_budget/inspect_stack.py",
            "original_identity": pin(inspector), "executed_identity": pin(inspector)},
    }
    tool_rows = {}
    for role, logical in (("compiler", "stack-module-compiler"), ("linker", "stack-linker-session")):
        row = dict(path=request[role], **profile["toolchain"][role])
        raw = take(row)
        need(pin(raw) == profile["toolchain"][role], "entire actual CI tool identity")
        tool_rows[row["path"]] = dict(logical_tool=logical, identity=pin(raw))
    manifest = parse(take(index["source82"]["tools/current_runtime/source/manifest.json"]))
    names = {"tools/current_runtime/source/manifest.json", "tools/current_runtime/source/runtime.hepta",
             *("tools/current_runtime/source/" + u["path"] for u in manifest["units"])}
    need(len(names) == 66 and len(manifest["units"]) == 64, "all66 actual compiler source inputs")
    inputs = {index["source82"][name]["path"]: ident(index["source82"][name]) for name in names}
    for path, row in source_rows.items():
        need(path not in inputs, "distinct executed source")
        inputs[path] = row["executed_identity"]
    for path, row in tool_rows.items():
        need(path not in inputs, "distinct actual tool")
        inputs[path] = row["identity"]
    need(len(source_rows) == len(tool_rows) == 2 and len(inputs) == 70
         and build["inputs"] == inputs, "all70 original actual input paths and full pins")
    for path, identity in inputs.items():
        take(dict(path=path, **identity))
    return source_rows, tool_rows, expected

def derive_ci_build(strict, old, verifier, verifier_raw, frozen, frozen_raw, source_rows, tool_rows):
    derived, new_frozen, original_relation = old.derive_build(
        strict, verifier, verifier_raw, frozen, frozen_raw, source_rows, tool_rows)
    before = original_relation["after"]["whole_utf8"].encode()
    old_schema = b'index["schema"] == "heptatorch.integrated-compat.source110.r53.v1"\n           and index["status"] == "PASS_INTEGRATED_SOURCE_ONLY"'
    new_schema = (b'index["schema"] == "' + SOURCE_SCHEMA.encode()
                  + b'"\n           and index["status"] == "' + SOURCE_STATUS.encode() + b'"')
    need(before.count(old_schema) == 1, "one explicit complete source-projection interface site")
    at = before.index(old_schema)
    after = before[:at] + new_schema + before[at + len(old_schema):]
    need(after[:at] + old_schema + after[at + len(new_schema):] == before,
         "whole source-projection edit restores the original derivative")
    namespace = dict(derived.__globals__)
    exec(compile(after, str(Path(verifier.__file__)) + "#explicit-ci-source-projection",
                 "exec", dont_inherit=True, optimize=0), namespace)
    answer = namespace["build"]
    need(all(namespace[k] is v for k, v in derived.__globals__.items() if k != "build"),
         "all previously verified original build globals remain identical")
    need(old.whole_function(verifier_raw, "build") == original_relation["before"]["whole_utf8"].encode(),
         "the whole original generic build module and function stay untouched")
    relation = {
        "schema": "heptatorch.classification1799.ci-classification1799.generic-build-whole-derivation.v1",
        "complete_original_two_physical_mapping_derivation": original_relation,
        "before": dict(**pin(before), whole_utf8=before.decode()),
        "after": dict(**pin(after), whole_utf8=after.decode()),
        "edits": [dict(offset=at, before=pin(before), after=pin(after),
                       removed=old_schema.decode(), inserted=new_schema.decode())],
        "only_additional_change": "explicit independently derived CI source-projection schema/status",
        "all_original_110_64_65_70_14_EOF_object_stack_and_image_predicates_retained": True,
        "original_module_unchanged": True, "all_nonbinding_globals_identical": True,
        "native_execution": False, "numerical_qualification": None,
    }
    return answer, new_frozen, relation


CLASSIFICATION_BODIES_PIN = {'bytes': 31608, 'sha256': '6fa3b835426f7b576e10d499b090329dde7a81bfcacd3e5cfe351bf1e8673ca3'}


def complete_classification_bodies(controls, index, take):
    raw = take(dict(path=str(Path(controls) / "CLASSIFICATION_COMPLETE22_BODIES.json"),
                    **CLASSIFICATION_BODIES_PIN))
    expected = parse(raw)
    need(type(expected) is dict and len(expected) == 22,
         "all22 complete classification functions and their exact dependencies")
    runtime = take(index["source82"]["tools/current_runtime/source/runtime.hepta"])
    found = {}
    for item in re.finditer(rb"^fn ([^\s(]+)\([^\n]*\n.*?^end\n", runtime, re.M | re.S):
        name = item.group(1).decode("utf-8", "strict")
        need(name not in found, "unique complete HIA function")
        found[name] = item.group(0)
    need(len(found) == 4470, "entire current HIA definition population")
    observed = {}
    for name, wanted in expected.items():
        need(type(wanted) is dict and set(wanted) == {"bytes", "sha256", "whole_utf8"}
             and name in found, "complete fixed classification body row")
        body = wanted["whole_utf8"].encode("utf-8", "strict")
        need(pin(body) == {k: wanted[k] for k in ("bytes", "sha256")}
             and found[name] == body, "entire current classification function: " + name)
        observed[name] = dict(**pin(body), whole_utf8=body.decode())
    return {"runtime": index["source82"]["tools/current_runtime/source/runtime.hepta"],
            "complete22_bodies": observed, "all4470_definition_names_unique": True,
            "native_execution": False, "numerical_qualification": None}


def prepare(repository, controls, request, strict):
    repository, controls = Path(repository).resolve(strict=True), Path(controls).resolve(strict=True)
    need(type(request) is dict and set(request) == {
        "schema", "candidate", "source_index", "build_report", "native", "supervised_report"}
        and request["schema"] == ENDPOINT_SCHEMA and all(v is not None for v in request.values()),
        "explicit genuine CI classification1799 endpoint remains unbound until all actual gates exist")
    expected = parse(strict.read(controls / "EXPECTED_SOURCE.json"))
    need(expected["schema"] == "heptatorch.classification1799.ci-classification1799.expected-source.v1",
         "explicit current CI source declaration")
    binding = expected["ci_binding"]
    need(binding["schema"] == BINDING_SCHEMA and binding["head"] == binding["actual_lock"]["cold"]["head"]
         == binding["actual_lock"]["machine"]["head"], "one explicit current checkout")
    lock, actual = binding["source_lock"], binding["actual_lock"]
    take, final, watched = watcher(strict)
    A, admission = complete_admission(strict, controls, lock, actual, take)
    need(request["build_report"] == actual["build"] and request["native"] == actual["native"]
         and request["supervised_report"] == actual["cold_report"]
         and request["source_index"] == binding["source_projection"],
         "all five complete actual physical endpoint fields")
    candidate = Path(request["candidate"])
    need(candidate.is_absolute() and candidate.resolve(strict=True) == candidate
         and candidate == Path(binding["copied_source_root"]), "exact isolated whole110 source copy")
    index = parse(take(actual["source_index"]))
    classification = complete_classification_bodies(controls, index, take)
    flat = {prefix + "/" + name: ident(row)
            for group, prefix in (("source82", "source82"), ("client14", "client14"),
                                  ("canonical_client14", "canonical-client14"))
            for name, row in index[group].items()}
    need(len(flat) == 110 and expected["files"] == flat and expected["limits"] == lock["limits"]
         and expected["counts"] == lock["counts"] and expected["required_functions"] == lock["required_functions"],
         "all110 source members, original14 limits, counts and complete semantic bodies")
    projection = parse(take(binding["source_projection"]))
    wanted_projection = {
        "schema": SOURCE_SCHEMA, "status": SOURCE_STATUS, "actual_source": True, "unit_count": 64,
        "files": flat, "limits": lock["limits"], "canonical_source_index": actual["source_index"],
        "canonical_source_binding": actual["source_report"], "canonical_profile": lock["canonical_profile"],
        "copied_source_root": str(candidate), "historical_H_source_index_fabricated": False,
        "native_qualification": None, "full_SOURCE_admission": None,
    }
    need(projection == wanted_projection and take(binding["source_projection"]) == enc(wanted_projection),
         "the named CI projection is derived in full, without a fabricated historical R53 index")
    for group, prefix in (("source82", "source82"), ("client14", "client14"),
                          ("canonical_client14", "canonical-client14")):
        for name, original in index[group].items():
            row = dict(path=str(candidate / prefix / name), **ident(original))
            need(take(row) == take(original), "whole current canonical member and isolated copy are identical")
    runtime_name = "source82/tools/current_runtime/source/runtime.hepta"
    need(expected["runtime"] == flat[runtime_name], "complete current runtime identity")
    cold = parse(take(actual["cold_report"]))
    build = parse(take(actual["build"]))
    profile = parse(take(lock["canonical_profile"]))
    source_rows, tool_rows, builder_relation = execution_source_maps(actual, cold, build, profile, index, take)
    image_relation, header_helpers = complete_header(A, actual, cold, build, profile, take)
    compat = repository / "tests/integrated_compat_r53_v1"
    common = strict.module(compat / "common.py", "_ci975_original_generic_build_common")
    frozen_raw = strict.read(compat / "FROZEN_INPUTS.json")
    need(pin(frozen_raw)["sha256"] == common.FROZEN_SHA256, "whole original frozen limits and tool declarations")
    frozen = parse(frozen_raw)
    need(frozen["limits"] == expected["limits"] and len(frozen["limits"]) == 14,
         "all original limits including 16MiB image and 8MiB stack are preserved")
    saved = sys.modules.get("common")
    try:
        sys.modules["common"] = common
        verifier = strict.module(compat / "verify.py", "_ci975_original_generic_build_verifier")
    finally:
        if saved is None:
            sys.modules.pop("common", None)
        else:
            sys.modules["common"] = saved
    old_path = controls / "CURRENT_NATIVE_AUTHORITY.py"
    old_raw = strict.read(old_path, ORIGINAL_AUTHORITY_PIN)
    old = module(old_raw, old_path, "_ci975_whole_historical_generic_mapping")
    verifier_raw = strict.read(compat / "verify.py")
    derived, new_frozen, derivation = derive_ci_build(
        strict, old, verifier, verifier_raw, frozen, frozen_raw, source_rows, tool_rows)
    relation = {
        "schema": "heptatorch.classification1799.ci-classification1799.complete-current-authority.v1",
        "actual_source65_machine": admission,
        "complete_classification22_body_relation": classification,
        "complete_builder_relation": builder_relation,
        "complete_current_header_relation": image_relation,
        "original_complete_header_helpers": header_helpers,
        "complete_original_generic_build_derivation": derivation,
        "original24MiB_resource_test_preserved": True,
        "all_original64_65_70_110_and14_limits_preserved": True,
        "all_complete_authority_inputs": watched,
        "historical_H_qualification_inherited": False,
        "native_executed": False, "numerical_qualification": None,
    }
    final()

    class CurrentBuild:
        SOURCE_SHA256 = expected["runtime"]["sha256"]

        @staticmethod
        def source_paths():
            return [compat / name for name in ("common.py", "verify.py", "FROZEN_INPUTS.json")]

        @staticmethod
        def bind(build_report, binary, expected_source_sha256, parent_source):
            need(Path(build_report).absolute() == Path(request["build_report"]["path"])
                 and Path(binary).absolute() == Path(request["native"]["path"])
                 and expected_source_sha256 == expected["runtime"]["sha256"]
                 and Path(parent_source).absolute() == candidate / runtime_name,
                 "every original numerical bind call names the entire current CI tuple")
            for name in ("source_index", "build_report", "native", "supervised_report"):
                take(request[name])
            value = derived(candidate, Path(request["source_index"]["path"]), request["source_index"]["sha256"],
                Path(request["native"]["path"]), request["native"]["sha256"],
                Path(request["build_report"]["path"]), new_frozen)
            need(value["files"] == flat and value["complete_cold_build_bound"] is True
                 and value["machine_graph_reaudit_performed"] is False,
                 "all original generic cold predicates execute with the complete separately checked machine proof")
            for path, wanted in {**value["bound_inputs"], **value["build_artifacts"]}.items():
                take(dict(path=path, **wanted))
            final()
            return dict(value, actual_supervised_original65=request["supervised_report"],
                        complete_current_source65_machine_relation=relation)

    return CurrentBuild
