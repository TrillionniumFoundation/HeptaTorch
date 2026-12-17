#!/usr/bin/env python3
"""Admit gradient-bearing floating logical_not_ through the full existing descriptor validator."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT = "c532fc9227d24e823c919991cfc90987540f92f28e16f6f47e42caad3d20024c"
PREDECESSOR = "tools/current_runtime/rankn_inplace_logical_float_grad_v1/compose.py"
COMMON = "tools/current_runtime/common2764_bool_bitwise_v1/compose.py"
STRICT_PARSER = "tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py"
STRICT_PARSER_PIN = dict(bytes=18770, sha256="6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead")
TARGET = "rankn_inplace_not_command"
ADDED = "rankn_inplace_logical_float_lookup"
ORIGINAL_BODY = "609d5a0e20df90fe663d662d913f8df7299a63617f51f4c34e7a1ea1f0e52ce4"
ANCESTORS = ("parent2788", "parent2784", "parent2778", "parent2777", "parent2769", "parent2764", "parent2699", "parent2712")
OWN = ("compose.py", "build.py", "freeze_lock.py", "lookup.hepta", "inherited-inputs.json", "source-lock.json")
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
EDITS = json.loads("[[\"  node:u64 = call(lu_s,handle) {\\\"function\\\":\\\"rankn_repeat226_lookup\\\"}\\n\",\"  node:u64 = call(lu_s,handle,lu_action) {\\\"function\\\":\\\"rankn_inplace_logical_float_lookup\\\"}\\n\"]]")


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "ordinary complete source " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(len(raw) == before.st_size and all(getattr(before, k) == getattr(after, k) for k in fields),
         "unchanged complete source " + str(path))
    return raw


def module(path, name):
    before = read(path)
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    need(read(path) == before, "whole imported source unchanged")
    return result


def functions(raw):
    rows = list(FUNCTION.finditer(raw))
    result = {row[1].decode(): row[0] for row in rows}
    need(len(rows) == len(result) == len(re.findall(rb"^fn ", raw, re.M)), "all unique complete HIA bodies")
    return result


def inherited():
    seed = json.loads(read(HERE / "inherited-inputs.json"))
    need(seed["schema"] == "heptatorch.inplace-logical-float-lookup.inherited-inputs.v3"
         and seed["parent"]["sha256"] == PARENT, "whole fixed actual floating parent")
    captured = {}
    for relative, pin in seed["producer_files"].items():
        path = ROOT / relative
        need(identity(read(path)) == pin, "complete inherited producer " + relative)
        captured[str(path)] = pin
    for name, pin in seed["feature_files"].items():
        need(identity(read(HERE / name)) == pin, "complete fixed new producer " + name)
    return seed, captured


def source_paths():
    seed, unused = inherited()
    return tuple(sorted({HERE / name for name in OWN} | {ROOT / name for name in seed["producer_files"]}))



def strict_top_level(parent, source):
    path = ROOT / STRICT_PARSER
    need(identity(read(path)) == STRICT_PARSER_PIN, "entire original production source-envelope parser")
    parser = module(path, "float_lookup_exact_original_production_parser")
    original = parser.parse_source(parent)
    candidate = parser.parse_source(source)
    need(original["definitions"] == functions(parent) and candidate["definitions"] == functions(source),
         "both complete actual sources consumed by the strict production parser")
    need(not original["imports"] and not candidate["imports"]
         and not original["exports"] and not candidate["exports"],
         "unchanged aggregate envelope without imports or unit exports")
    need(original["functions"] == 2788 and candidate["functions"] == 2789,
         "complete production-parser function population")
    need(identity(read(path)) == STRICT_PARSER_PIN, "whole strict production parser unchanged")
    return dict(parser=STRICT_PARSER_PIN,
        parent={key: original[key] for key in ("functions", "blocks", "instructions")},
        source={key: candidate[key] for key in ("functions", "blocks", "instructions")},
        all_top_level_bytes_consumed=True, complete_bodies_match=True,
        original_parser_and_all_limits_unchanged=True, native_instruction_semantics_qualified=False)


def assemble(parent):
    old = functions(parent)[TARGET]
    need(identity(old)["sha256"] == ORIGINAL_BODY, "whole original public in-place command")
    before, after = (value.encode() for value in EDITS[0])
    need(old.count(before) == 1 and after not in old, "one exact original lookup invocation")
    command = old.replace(before, after, 1)
    need(command.count(after) == 1 and command.replace(after, before, 1) == old,
         "complete original public command inverse")
    helper = read(HERE / "lookup.hepta")
    need(functions(helper) == {ADDED: helper} and ADDED not in functions(parent),
         "one new complete lookup function and no reused symbol")
    source = parent.replace(old, command, 1) + helper
    need(source[:-len(helper)].replace(command, old, 1) == parent,
         "every original parent byte restored")
    envelope = strict_top_level(parent, source)
    proof = dict(original_command=identity(old), effective_command=identity(command),
        complete_strict_production_parser=envelope,
        lookup=identity(helper), edits=EDITS, complete_original_command_inverse=True,
        complete_parent_inverse=True, original_public_handle_validation_preserved=True,
        selected_action=1, selected_dtype_codes=[0, 4, 5, 6], selected_requires_grad=1,
        complete_existing_descriptor_validator_retained=True,
        other_domains_delegate_whole_original_lookup=True,
        graph_fields_written=False, error_state_cleared=False,
        saved_version_precheck_added=False, backward_qualification_granted=False)
    return source, proof

def dependency(common, parent, source):
    checker = common.module(ROOT / common.CHECKER, "float_lookup_original_declarations")
    before, after = functions(parent), functions(source)
    declarations = checker.external(before)
    need(declarations == checker.external(after), "complete external interface unchanged")
    return common.closure(after, [TARGET], declarations)


def prepare_lock(parent_path):
    seed, unused = inherited()
    parent = read(parent_path)
    need(identity(parent) == seed["parent"], "entire actual 2788 grad-forward parent")
    source, derivation = assemble(parent)
    common = module(ROOT / COMMON, "float_lookup_original_closure")
    closure, external = dependency(common, parent, source)
    return dict(schema="heptatorch.inplace-logical-float-lookup.complete-source-lock.v3",
        parent=identity(parent), source=identity(source), functions=2789,
        native_derivation=derivation, kernel=identity(read(HERE / "lookup.hepta")),
        complete_dependency_closure=closure, complete_external_dependency_closure=external,
        opcode=60028, action=1, dtype_codes=[0, 4, 5, 6], requires_grad=1,
        contract="strict public floating gradient lookup with the complete original descriptor validator",
        previous_qualification_transferred=False, backward_qualified=False)

def validate(parent, source, lock, common):
    before, after = functions(parent), functions(source)
    expected, derivation = assemble(parent)
    need(identity(parent) == lock["parent"] and lock["parent"]["sha256"] == PARENT,
         "complete exact grad-forward parent")
    need(len(before) == 2788 and len(after) == lock["functions"] == 2789
         and set(after) == set(before) | {ADDED}, "one declared complete new function")
    need([name for name in before if before[name] != after[name]] == [TARGET],
         "all2787 other complete original functions unchanged")
    helper = read(HERE / "lookup.hepta")
    need(after[ADDED] == helper and identity(helper) == lock["kernel"]
         and derivation == lock["native_derivation"], "whole declared lookup and exact command inverse")
    need(source.endswith(helper) and
         source[:-len(helper)].replace(after[TARGET], before[TARGET], 1) == parent,
         "every original parent byte recovered")
    closure, external = dependency(common, parent, source)
    need(closure == lock["complete_dependency_closure"] and external == lock["complete_external_dependency_closure"],
         "complete direct and transitive public lookup dependencies")
    need(source == expected and identity(source) == lock["source"], "complete frozen source")
    return dict(complete_parent_inverse=True, original_functions_unchanged=2787,
        changed_function=TARGET, added_functions=[ADDED], native_derivation=derivation,
        complete_dependency_closure=closure, complete_external_dependency_closure=external,
        graph_fields_preserved_by_unchanged_mutation_kernel=True, no_new_external_calls=True,
        native_executed=False, runtime_qualified=False, backward_qualified=False)


def structural(parent, source):
    """Keep the whole original checker; admit only the exact60028 handler identity delta."""
    path = ROOT / COMMON
    original = read(path)
    need(identity(original)["sha256"] ==
         "f0f665a343d022cfdd7ce4d5a7ad3f21fea991da62126979fbd0addbb6444194",
         "entire original structural checker")
    before_line = '    need(old_routes == new_routes, "every original u64 route and full handler body unchanged")'
    after_line = ('    need(_EXACT_PUBLIC_LOOKUP_ROUTE(old_routes, new_routes, before, after), '
                  '"every u64 route and sole declared60028 handler derivation")')
    a, b = before_line.encode(), after_line.encode()
    need(original.count(a) == 1 and b not in original, "one explicit original route predicate")
    effective = original.replace(a, b, 1)
    need(effective.count(b) == 1 and effective.replace(b, a, 1) == original,
         "whole original structural checker inverse")
    route_proof = {}

    def exact_route(old_routes, new_routes, before, after):
        original_command = before[TARGET]
        updated_command = after[TARGET]
        left, right = (value.encode() for value in EDITS[0])
        need(identity(original_command)["sha256"] == ORIGINAL_BODY
             and original_command.count(left) == 1
             and updated_command == original_command.replace(left, right, 1)
             and updated_command.count(right) == 1
             and updated_command.replace(right, left, 1) == original_command,
             "whole actual original60028 handler and one exact lookup call inverse")
        old_row = old_routes["exact_routes"]["60028"]
        new_row = new_routes["exact_routes"]["60028"]
        need(old_row["handler"] == new_row["handler"] == TARGET
             and old_row["handler_identity"] == identity(original_command)
             and new_row["handler_identity"] == identity(updated_command),
             "actual complete old and new handler bodies bound to exact60028")
        need([key for key, value in old_routes["exact_routes"].items()
              if value["handler"] == TARGET] == ["60028"]
             and old_routes["all_other_u64_opcodes"]["handler"] != TARGET,
             "only exact60028 reaches the changed original handler")
        expected = json.loads(json.dumps(old_routes))
        expected["exact_routes"]["60028"]["handler_identity"] = identity(updated_command)
        need(expected == new_routes,
             "entire u64 partition, all wrapper bodies, decisions, arguments and other handlers unchanged")
        need(read(path) == original, "entire original structural checker remains unchanged")
        route_proof.update(opcode=60028, handler=TARGET,
            original_handler=identity(original_command), effective_handler=identity(updated_command),
            complete_original_handler_inverse=True, exact_lookup_edits=EDITS,
            entire_u64_partition_preserved=True, all_wrapper_bodies_and_arguments_unchanged=True,
            all_other_handler_bodies_unchanged=True, sole_changed_field="exact_routes.60028.handler_identity")
        return True

    checker = types.ModuleType("float_lookup_complete_original_structural_checker")
    checker.__file__ = str(path)
    checker.__dict__["_EXACT_PUBLIC_LOOKUP_ROUTE"] = exact_route
    exec(compile(effective, str(path) + ":exact60028-lookup", "exec", dont_inherit=True, optimize=0),
         checker.__dict__)
    report = checker.structural(parent, source)
    need(route_proof and read(path) == original, "actual complete structural check and unchanged original file")
    report["explicit_public_route_derivation"] = route_proof
    report["whole_original_structural_checker_inverse"] = dict(
        original=identity(original), effective=identity(effective),
        edits=[dict(before=before_line, after=after_line, occurrences=1)],
        complete_original_inverse=True,
        all_original_SSA_block_callee_ABI_cycle_external_and_readonly_checks_executed_on_actual_candidate=True)
    return report


def compose(parent_path, expected_parent_sha256=PARENT, parent2788=None, parent2784=None, parent2778=None,
            parent2777=None, parent2769=None, parent2764=None, parent2699=None, parent2712=None):
    need(__debug__ and expected_parent_sha256 == PARENT, "exact parent with assertions enabled")
    seed, captured = inherited()
    ancestors = dict(parent2788=parent2788, parent2784=parent2784, parent2778=parent2778, parent2777=parent2777,
        parent2769=parent2769, parent2764=parent2764, parent2699=parent2699, parent2712=parent2712)
    need(all(path is not None for path in ancestors.values()), "all eight complete actual ancestors")
    parent = read(parent_path)
    need(identity(parent) == seed["parent"], "whole actual parent aggregate")
    captured[str(Path(parent_path))] = identity(parent)
    for name, path in ancestors.items():
        need(identity(read(path)) == seed["ancestors"][name], "whole fixed ancestor " + name)
        captured[str(Path(path))] = identity(read(path))
    for path in source_paths():
        captured[str(path)] = identity(read(path))
    previous = module(ROOT / PREDECESSOR, "float_lookup_complete_previous_composer")
    regenerated, parent_report = previous.compose(parent2788, previous.PARENT, parent2784, parent2778,
        parent2777, parent2769, parent2764, parent2699, parent2712)
    need(regenerated == parent, "whole parent regenerated through the complete original proof")
    for path, pin in parent_report["inputs"].items():
        simple = {key: pin[key] for key in ("bytes", "sha256")}
        need(captured.setdefault(path, simple) == simple and identity(read(path)) == simple,
             "every complete original producer still unchanged")
    common = module(ROOT / COMMON, "float_lookup_complete_original_structure")
    source, derivation = assemble(parent)
    lock = json.loads(read(HERE / "source-lock.json"))
    need(lock["schema"] == "heptatorch.inplace-logical-float-lookup.complete-source-lock.v3"
         and lock["opcode"] == 60028 and lock["action"] == 1 and lock["dtype_codes"] == [0, 4, 5, 6]
         and lock["requires_grad"] == 1,
         "fixed public forward scope")
    proof = validate(parent, source, lock, common)
    structure = structural(parent, source)
    original_extra = parent_report["structure"]["complete_original_additional_readonly_closures"]
    contract = json.loads(read(ROOT / common.CONTRACT))
    allowed = contract["readonly_closures"]["rankn_adview_common_private_base"]["opcodes"]
    readonly = common.module(ROOT / common.READONLY, "float_lookup_original_readonly")
    extra = {"readonly_closures": {name: {"opcodes": allowed} for name in original_extra}}
    checked = readonly.readonly_closures(functions(source), extra, types.SimpleNamespace(need=need))
    need(len(checked) == 14 and checked == original_extra, "all original additional read-only closures")
    structure["complete_original_additional_readonly_closures"] = checked
    bodies = functions(source)
    changes = (
        ("bypass-public-handle-validation", source.replace(bodies[ADDED],
            bodies[ADDED].replace(b'"rankn_previous_public_node"', b'"resolve_handle"', 1), 1)),
        ("admit-floating-bitwise-through-new-lookup", source.replace(bodies[ADDED],
            bodies[ADDED].replace(b'bool.and(logical_float,gradient)', b'bool.and(floating,gradient)', 1), 1)),
        ("skip-complete-descriptor-validation", source.replace(bodies[ADDED],
            bodies[ADDED].replace(b'"rankn_descriptor_valid"', b'"rankn_inplace_not_writable"', 1), 1)),
        ("change-existing-version-commit", source.replace(bodies["rankn_inplace_logical_float_tensor"],
            bodies["rankn_inplace_logical_float_tensor"].replace(b'"bump_version"', b'"version_can_bump"', 1), 1)),
    )
    controls = []
    for name, bad in changes:
        need(bad != source, "real changed-source control " + name)
        try:
            validate(parent, bad, dict(lock, source=identity(bad)), common)
        except (ValueError, KeyError) as error:
            controls.append(dict(name=name, status="EXPECTED_REJECTION", error=str(error),
                whole_candidate_identity_rebound=True))
        else:
            raise ValueError("changed source admitted: " + name)
    need(all(identity(read(path)) == pin for path, pin in captured.items()), "all whole physical inputs unchanged")
    return source, dict(schema="heptatorch.inplace-logical-float-lookup.source-admission.v3",
        status="PASS_COMPLETE_FLOAT_GRAD_LOOKUP_SOURCE_AND_ORIGINAL_ROUTE_PREDICATES",
        source=identity(source), parent=identity(parent), functions=2789, proof=proof,
        structure=structure, complete_original_float_report=parent_report,
        corruption_controls=controls, inputs=captured, all_inputs_unchanged=True,
        native_executed=False, runtime_qualified=False, backward_qualified=False,
        full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--expected-parent-sha256", default=PARENT)
    for name in ANCESTORS:
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source, report = compose(args.parent, args.expected_parent_sha256,
        *(getattr(args, name) for name in ANCESTORS))
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "source", "functions")}, sort_keys=True))


if __name__ == "__main__":
    main()
