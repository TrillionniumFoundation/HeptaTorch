"""Whole-file adapters for the original35 materializer's proven source entry.

The full original generator is retained as a fixed input.  This module changes
only the explicit profile/source entry, source-domain dependencies and receipts.
It does not run a cold build, install a reference, or execute any numerical test.
"""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
RELATIVE = "tools/current_runtime/f64_factory3485_original35_materializer_v1"
PREPARE = "6fcb3108c6176d491d6461e403ca7e23b65091de8be921fd725ac05a51159dd1"
COMMAND = "75cffaf9d44a16b22e582a5141d74d86f995f5c4dd3d48cc77d3298bb5d834f9"
REWRITE = "0b6f850c729e807ae05462b9cbeedef384db9ee0bb09ff40f6c74e1fd9a2f4df"
PROFILE = "tools/current_runtime/f64_factory3485_final_profile_v1/profile.py"


def need(ok, message):
    if not ok:
        raise ValueError("original35 final3485 source derivation: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def module(path, raw, role):
    value = types.ModuleType(role)
    value.__file__ = str(path)
    sys.modules[role] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def rewrite_module():
    path = HERE / "basis/rewrite.py"
    raw = path.read_bytes()
    need(sha(raw) == REWRITE, "the whole unchanged original inverse implementation")
    return module(path, raw, "_original35_materializer_original_rewrite")


def function(raw, name):
    tree = ast.parse(raw)
    values = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name]
    need(len(values) == 1, "one entire original function: " + name)
    return ast.get_source_segment(raw.decode(), values[0])


def adapt(raw, changes):
    rewrite = rewrite_module()
    current = raw
    rows = []
    for label, before, after in changes:
        need(before != after and current.count(before.encode()) == 1 and after.encode() not in current,
             "one complete forward/inverse anchor: " + label)
        current = current.replace(before.encode(), after.encode(), 1)
        rows.append(dict(label=label, before=before, after=after, count=1))
    old, new = rewrite.definitions(raw), rewrite.definitions(current)
    need(old.keys() == new.keys(), "all original definitions and nested definitions remain")
    changed = sorted(n for n in old if old[n] != new[n])
    derived, proof = rewrite.derive(raw, rows, changed)
    need(derived == current and proof["whole_file_inverse_exact"],
         "the unchanged original reader independently verifies the whole source inverse")
    return derived, proof


def bridge_module():
    path = HERE / "dispatch_bridge.py"
    raw = path.read_bytes()
    value = module(path, raw, "_original35_materializer_dispatch_bridge")
    need(path.read_bytes() == raw, "whole dispatch bridge stable")
    return value, sha(raw)


def route_loader(bridge_sha):
    return '''    path = HERE.parent / "f64_factory3485_original35_materializer_v1/dispatch_bridge.py"
    raw = path.read_bytes()
    need(sha(raw) == ''' + repr(bridge_sha) + ''', "whole explicit final3485 dispatch bridge")
    implementation = types.ModuleType("original35_final3485_generated_routes")
    implementation.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), implementation.__dict__)
    need(path.read_bytes() == raw, "entire dispatch bridge unchanged")
'''


def derive_command_routes(original, source, canonical, bind=None):
    need(sha(original) == COMMAND and len(original) == 30035, "whole fixed original command reader")
    bridge, bridge_sha = bridge_module()
    certificate = bridge.prove(source, canonical, bind)
    hook = certificate["hook"]
    target = hook["target"]["name"]
    old_guard = function(original, "command_guard")
    need(old_guard.count("native_parameterized_leaky_unary") == 3,
         "all three original unary-target checks remain in the full retained guard")
    runtime_old = function(original, "runtime")
    anchor = "    module.configuration(bind)\n    return module"
    replacement = ("    module.configuration(bind)\n" + route_loader(bridge_sha)
                   + "    implementation.bind_dependencies(bind)\n    return module")
    need(runtime_old.count(anchor) == 1, "original runtime dependency boundary")
    binary_new = ("def resource_binary_path(actual, canonical):\n" + route_loader(bridge_sha)
                  + "    return implementation.binary_route(actual, canonical)")
    routes_new = ("def prove_routes(source, canonical, group):\n" + route_loader(bridge_sha)
                  + "    return implementation.prove_routes(source, canonical, group)")
    resource_old = function(original, "resource_original_domain")
    original_check = "        if name!='to_command':\n            need(actual[name]==historical[name], 'complete actual original R4 wrapper remains byte exact: '+name)"
    explicit_check = '''        if name == 'command_argument':
            argument = route['actual_command_argument_domain']
            need(argument == route['complete_actual_dispatch_source_proof']['domains']['actual_command_argument'],
                 'the actual argument root has its complete separately executed source-domain proof')
        elif name != 'to_command':
            need(actual[name]==historical[name], 'complete actual original R4 wrapper remains byte exact: '+name)'''
    need(resource_old.count(original_check) == 1, "one original R4 unchanged-body gate")
    resource_new = resource_old.replace(original_check, explicit_check, 1)
    old_relation = "            relation='actual body and separately verified original-domain delegation; historical proof nested explicitly',"
    new_relation = "            relation=(dict(kind='complete actual command-argument domain', proof=argument) if name == 'command_argument' else 'actual body and separately verified original-domain delegation; historical proof nested explicitly'),"
    need(resource_new.count(old_relation) == 1, "whole original per-body relation remains explicit")
    resource_new = resource_new.replace(old_relation, new_relation, 1)
    current, proof = adapt(original, [
        ("complete retained unary guard after actual-root proof", old_guard,
         old_guard.replace("native_parameterized_leaky_unary", target)),
        ("all physical source-domain dependencies at the real runtime boundary", runtime_old,
         runtime_old.replace(anchor, replacement, 1)),
        ("all twelve actual-root domains instead of a historical root substitution",
         function(original, "prove_routes"), routes_new),
        ("complete independently proved actual binary domain", function(original, "resource_binary_path"), binary_new),
        ("full actual argument proof for its declared R4 role only", resource_old, resource_new),
    ])
    old_defs, new_defs = rewrite_module().definitions(original), rewrite_module().definitions(current)
    need(old_defs["resource_half_audit_path"] == new_defs["resource_half_audit_path"],
         "the unproved old audit gate is preserved and may still reject; no twelve-domain substitution")
    original_dispatch_stage = dict(proof)
    resource_path = HERE / "resource_bridge.py"
    resource_raw = resource_path.read_bytes()
    resource_bridge = module(resource_path, resource_raw, "original35_full_resource37_source_adapter")
    resource_contract = resource_bridge.reader_contract(bind)
    complete, resource_inverse = resource_bridge.derive(current, rewrite_module())
    replacements = [*proof["replacements"], *resource_inverse["replacements"]]
    old_defs = rewrite_module().definitions(original)
    complete_defs = rewrite_module().definitions(complete)
    changed = sorted(name for name in old_defs if old_defs[name] != complete_defs[name])
    restored, proof = rewrite_module().derive(original, replacements, changed)
    need(restored == complete and resource_path.read_bytes() == resource_raw,
         "whole original command reader and both independent source stages")
    proof.update(actual_root_to_retained_hook=hook, complete_actual_source_certificate=certificate,
        original_dispatch_stage_inverse=original_dispatch_stage,
        generated_resource37_adapter_inverse=resource_inverse,
        complete_resource_source_dependency_contract=resource_contract,
        original_resource_half_audit_body_unchanged=False,
        original_resource_half_audit_body_wholly_recoverable=True,
        resource_half_audit_current_source_qualified=False,
        generated_full_resource_entry_execution_pending=True,
        constructor_and_FE_gates_substituted=False, native_executed=False,
        original33_source_gates_passed=False, full_original35_qualified=False)
    return complete, proof


def derive_prepare_execution(original):
    need(sha(original) == PREPARE and len(original) == 29220, "whole fixed0eed prepare_execution.py")
    bridge, bridge_sha = bridge_module()
    interface_path = HERE / "profile_interface.py"
    interface_raw = interface_path.read_bytes()
    interface_sha = sha(interface_raw)
    generator_sha = sha((HERE / "generator_bridge.py").read_bytes())
    resource_sha = sha((HERE / "resource_bridge.py").read_bytes())
    old_profile = '''    profile_module = module(HERE / "profile.py", (HERE / "profile.py").read_bytes(), "successor_prepare_profile")
    inputs = profile_module.Inputs()
    inputs.bind(Path(__file__).resolve())
    locked = profile_module.pins(inputs)
'''
    new_profile = '''    bridge_path = PACKAGE / "dispatch_bridge.py"
    bridge_raw = bridge_path.read_bytes()
    need(sha(bridge_raw) == ''' + repr(bridge_sha) + ''', "fixed complete final3485 source bridge")
    source_bridge = module(bridge_path, bridge_raw, "final3485_actual_source_bridge")
    resource_path = PACKAGE / "resource_bridge.py"
    resource_raw = resource_path.read_bytes()
    need(sha(resource_raw) == ''' + repr(resource_sha) + ''', "complete fixed resource37 source bridge")
    resource_bridge = module(resource_path, resource_raw, "final3485_complete_resource_source_bridge")
    interface_path = PACKAGE / "profile_interface.py"
    interface_raw = interface_path.read_bytes()
    need(sha(interface_raw) == ''' + repr(interface_sha) + ''', "complete explicit physical profile API")
    profile_interface = module(interface_path, interface_raw, "final3485_real_profile_interface")
    profile_path = ROOT / profile_interface.PROFILE_RELATIVE
    profile_raw = profile_path.read_bytes()
    need(type(expected_profile_sha256) is str and sha(profile_raw) == expected_profile_sha256,
         "the caller binds the actual complete profile implementation")
    profile_module = module(profile_path, profile_raw, "final3485_real_prepare_profile")
    profile_interface.require_api(profile_module, profile_raw, expected_profile_sha256)
    inputs = profile_module.Inputs()
    inputs.bind(Path(__file__).resolve())
    inputs.bind(profile_path, expected_profile_sha256)
    materializer_sources = list(dict.fromkeys([*source_bridge.source_paths(), interface_path,
                                              PACKAGE / "derive.py", PACKAGE / "generator_bridge.py",
                                              *resource_bridge.source_paths(),
                                              *profile_module.source_paths()]))
    for dependency in materializer_sources:
        inputs.bind(dependency)
    original_profile = module(HERE / "profile.py", inputs.bind(HERE / "profile.py",
                              "6f29b2e1b1764748808d56d115bdda10782aff5040343f006468ae23f8d1cc55"),
                              "original35_unchanged_original_pin_reader")
    locked = original_profile.pins(inputs)
'''
    start = '    physical_build = json.loads(inputs.bind(Path(profile["build_directory"]) / "build.json", profile["build_sha256"]))\n'
    stop = '    original_raw = inputs.bind(METADATA / "original-inputs.json", ORIGINALS_SHA)\n'
    need(original.count(start.encode()) == original.count(stop.encode()) == 1, "entire old physical layout region")
    i, j = original.index(start.encode()), original.index(stop.encode())
    physical_old = original[i:j].decode()
    physical_new = '''    physical = profile_interface.physical_inputs(profile, profile_module, inputs.bind)
    original_manifest = Path(physical["original_source_manifest"])
    original_manifest_raw = inputs.bind(original_manifest, profile["manifest_sha256"])
    metadata_profile = dict(profile, source_manifest=str(original_manifest),
                            cold_build_manifest=physical["cold_manifest_path"],
                            source_manifest_role="actual original source-partition input from the cold producer receipt")
'''
    command_start = '    tree = ast.parse(command_raw)\n'
    command_stop = '    generated_runtime["command_routes.py"] = command\n'
    need(original.count(command_start.encode()) == original.count(command_stop.encode()) == 1,
         "one whole old hook-discovery/generation region")
    i = original.index(command_start.encode()); j = original.index(command_stop.encode(), i) + len(command_stop)
    command_old = original[i:j].decode()
    command_new = '''    derive_path = PACKAGE / "derive.py"
    derive_raw = inputs.bind(derive_path)
    derive_implementation = module(derive_path, derive_raw, "final3485_complete_source_adapters")
    command, command_proof = derive_implementation.derive_command_routes(
        command_raw, source, canonical, inputs.bind)
    target = command_proof["actual_root_to_retained_hook"]["target"]["name"]
    generated_runtime["command_routes.py"] = command
'''
    metadata_old = '        changed, proof = edits(rewrite, raw, replacements.get(name, []))\n'
    metadata_new = '''        ordinary_rows = replacements.get(name, [])
        after_standard, _ = edits(rewrite, raw, ordinary_rows)
        backend_rows = profile_interface.backend_recipe_rows(profile_module, name, after_standard, profile)
        changed, proof = edits(rewrite, raw, [*ordinary_rows, *backend_rows])
'''
    helper_old = '    helper_inputs.update(observer_pins)\n'
    helper_new = '''    for dependency in materializer_sources:
        relative = Path(dependency).resolve(strict=True).relative_to(ROOT).as_posix()
        need(relative not in originals,
             "new complete source-domain helpers cannot replace an original observer")
        raw = inputs.bind(dependency)
        if relative in observer_pins:
            need(sha(raw) == observer_pins[relative], "the full original frozen helper remains unchanged")
        destination = output / "candidate" / relative
        if destination.exists():
            need(inputs.bind(destination, sha(raw)) == raw, "complete already copied source-domain helper")
        else:
            write(destination, raw)
        helper_inputs[relative] = sha(raw)
    helper_inputs.update(observer_pins)
'''
    generator_old = '    preparer.verify_derivations(originals, derived, records)\n'
    generator_new = (
        '    generator_path = PACKAGE / "generator_bridge.py"\n'
        '    generator_raw = inputs.bind(generator_path, ' + repr(generator_sha) + ')\n'
        '    generator_bridge = module(generator_path, generator_raw, "final3485_original_generator_source_bridge")\n'
        '    generator_reader_contract = generator_bridge.reader_contract(inputs.bind)\n'
        '    generator_relative = "tests/current_runtime_generator_binding.py"\n'
        '    changed, generator_proof = generator_bridge.derive(derived[generator_relative], rewrite)\n'
        '    generator_proof["complete_reader_source_contract"] = generator_reader_contract\n'
        '    controls.append_stage(derived, records, generator_relative, changed, generator_proof)\n'
        + generator_old)
    changes = [
        ("new explicit namespace retains the original physical source root",
         'HERE = Path(__file__).resolve().parent\nROOT = HERE.parents[2]\n',
         'PACKAGE = Path(__file__).resolve().parent\nROOT = PACKAGE.parents[2]\nHERE = ROOT / "tools/current_runtime/successor_admission"\n'),
        ("required real profile implementation identity",
         'def prepare(admission_path, expected_admission_sha256, output, validation_source):',
         'def prepare(admission_path, expected_admission_sha256, output, validation_source, *, expected_profile_sha256):'),
        ("real source/cold provider and unchanged original pin registry", old_profile, new_profile),
        ("bind the original whole inverse callback without a legacy profile loader",
         '    callback = profile_module.load(callback_path, "successor_prepare_inverse", inputs, callback_row["sha256"])\n',
         '    callback = module(callback_path, inputs.bind(callback_path, callback_row["sha256"]), "successor_prepare_inverse")\n'),
        ("real explicit source/manifest/ordered compiled-source paths", physical_old, physical_new),
        ("full backend recipe inverses retain all original metadata recipes", metadata_old, metadata_new),
        ("actual aggregate path supplied by complete physical profile",
         '    source = inputs.bind(Path(profile["build_directory"]) / "runtime.hepta", profile["source_sha256"])\n',
         '    source = inputs.bind(Path(physical["source_path"]), profile["source_sha256"])\n'),
        ("actual-root proof precedes separately retained hook discovery", command_old, command_new),
        ("bind/copy every new complete source helper without replacing old inputs", helper_old, helper_new),
        ("explicit real-profile Generator source call before complete inverse verification",
         generator_old, generator_new),
        ("preserve the entire added Generator stage report",
         '    write(output / "coordinator-source-derivations.json", encoded(coordinator_proof))\n',
         '    write(output / "coordinator-source-derivations.json", encoded(coordinator_proof))\n'
         '    write(output / "generator-source-derivations.json", encoded(generator_proof))\n'),
        ("record the whole Generator stage without changing any population",
         '        control_source_derivations_sha256=sha(encoded(control_proof)),\n',
         '        control_source_derivations_sha256=sha(encoded(control_proof)),\n'
         '        generator_source_derivations_sha256=sha(encoded(generator_proof)),\n'),
        ("record actual cold manifest role without a layout guess",
         '            cold_manifest_copy=profile["source_manifest"], sha256=profile["manifest_sha256"],\n',
         '            cold_manifest_copy=physical["cold_manifest_path"], sha256=profile["manifest_sha256"],\n'),
        ("CLI requires an actual profile module identity",
         '    parser.add_argument("--expected-admission-sha256", required=True)\n',
         '    parser.add_argument("--expected-admission-sha256", required=True)\n    parser.add_argument("--expected-profile-sha256", required=True)\n'),
        ("explicit profile identity reaches original generator entry",
         '    result = prepare(args.admission, args.expected_admission_sha256, args.output, args.validation_source)\n',
         '    result = prepare(args.admission, args.expected_admission_sha256, args.output, args.validation_source, expected_profile_sha256=args.expected_profile_sha256)\n'),
    ]
    derived, proof = adapt(original, changes)
    need(proof["changed_definitions"] == ["main", "prepare"], "only explicit materializer/CLI entry changes")
    proof.update(actual_source_sha256=bridge.SOURCE, canonical_source_sha256=bridge.CANONICAL,
        profile_module_relative_path=PROFILE, actual_profile_available_or_admitted=False,
        generator_reader_sha256="b86a380ad2686c1b62e54abe9f22e958f7da5611129d4394dd7518d1cd4b1e24",
        generator_source_bridge_sha256=generator_sha, original_generator_builder_binding_retained=True,
        resource_source_bridge_sha256=resource_sha,
        complete_fixed_resource_input_closure_copied=True,
        full_resource_join_execution_required_at_generated_entry=True,
        original206_and221_materialization_executed=False,
        original33_source_gates_executed=False, original35_groups=35, original35_cases=16365,
        f64_cases=1124, f64_sessions=1175, native_executed=False, Torch_executed=False,
        original_source_mode_checks_and_validation_materializer_preserved=True,
        original_cold_reader_not_replaced_by_a_synthetic_receipt=True,
        full_original35_qualified=False)
    return derived, proof


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(not args.output.exists(), "new isolated source-generation output")
    raw = (HERE / "basis/prepare_execution.py").read_bytes()
    derived, inverse = derive_prepare_execution(raw)
    args.output.mkdir(parents=True)
    (args.output / "prepare_execution.py").write_bytes(derived)
    (args.output / "whole-source-inverse.json").write_text(json.dumps(inverse, indent=2, sort_keys=True) + "\n")
    print(json.dumps(dict(status="PASS_ORIGINAL_MATERIALIZER_SOURCE_INVERSE_ONLY",
        bytes=len(derived), sha256=sha(derived), original_materializer_executed=False,
        actual_cold_profile_admitted=False, full_original35_qualified=False), sort_keys=True))


if __name__ == "__main__":
    main()
