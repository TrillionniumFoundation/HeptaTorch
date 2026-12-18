#!/usr/bin/env python3
"""Execute all 206 original observer inverses for a real image16 admission.

This preparatory stage binds both real cold builds and keeps every original
observer byte. It does not claim that changed constructor/FE/dispatch domains
have passed their independent source gates, reference producers or native gates.
"""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LEGACY = ROOT / "tools/current_runtime/successor_admission"
METADATA = ROOT / "tools/current_runtime/canonical972_admission/metadata"
ORIGINALS = "a9fe2901e18c335016ed9095776c5a8e8400b3a21ca95e9df609d79602ce2c78"
OBSERVER_PINS = "362dcee9af9f509f04074107a9c297aa235a2ea365ac497912f5387faf9067d2"
CONSTRUCTOR = "tests/current_runtime_original35/observer.py"
CONSTRUCTOR_SHA = "b45d14f848daf65fce29c662bd5d26bda75d1c9ef1af2eade877c73d88508509"
PROFILE_SHA = "e30207999a915ceec75f6447ccf93ac5af21799fa6f321538d3bd31259b98b02"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError("image16 whole observer derivation: " + message)


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def write(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)


def module(path, raw, role):
    value = types.ModuleType(role)
    value.__file__ = str(path)
    sys.modules[role] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def definition(raw, name):
    nodes = [node for node in ast.parse(raw).body if isinstance(node, ast.FunctionDef) and node.name == name]
    need(len(nodes) == 1, "one complete function: " + name)
    node = nodes[0]
    return b"".join(raw.splitlines(keepends=True)[node.lineno - 1:node.end_lineno]).decode()


def edits(rewrite, raw, rows):
    result = raw
    replacements = []
    for label, before, after in rows:
        if before == after:
            continue
        old, new = before.encode(), after.encode()
        need(old and result.count(old) == 1 and new not in result, "one exact complete source anchor: " + label)
        result = result.replace(old, new, 1)
        replacements.append(dict(label=label, before=before, after=after, count=1))
    old, new = rewrite.definitions(raw), rewrite.definitions(result)
    need(old.keys() == new.keys(), "all original definitions retained")
    changed = sorted(name for name in old if old[name] != new[name])
    derived, proof = rewrite.derive(raw, replacements, changed)
    need(derived == result, "independent whole source forward derivation")
    return derived, proof


def qualification_recipe():
    native_entry = '''def admit_build(directory, bind, expected=None):
    """Read both actual image16 cold builds and return the original receipt."""
    path = ROOT / "tools/current_runtime/successor_image16_v1/runtime_binding.py"
    raw = bind(path)
    implementation = types.ModuleType("original35_actual_image16_native_binding")
    implementation.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), implementation.__dict__)
    return implementation.admit_build(directory, bind, expected,
        manifest_path=PROFILE_PATH, manifest_raw=PROFILE_BYTES,
        source_sha256=SOURCE, native_sha256=IMAGE, functions=FUNCTIONS, units=UNITS)
'''
    return '''def qualification(original, profile):
    assert profile['functions'] == 2831 and profile['units'] == len(profile['object_sha256']) == 54
    replacements = [
        edit('explicit actual source partition manifest',
             'PROFILE_PATH = ROOT / "tools/current_runtime/source/manifest.json"',
             'PROFILE_PATH = Path(' + repr(profile['source_manifest']) + ')'),
        edit('explicit actual cold executable identity',
             'IMAGE = PROFILE["expected_native_sha256"]',
             'IMAGE = ' + repr(profile['native_sha256'])),
        edit('exact actual image16 linker identity',
             'LINKER = "761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e"',
             'LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"'),
    ]
    entry = ''' + repr(native_entry.rstrip("\n")) + '''
    replacements.append(edit('explicit original image16 whole artifact reader and outer two-cold bridge',
                             function(original, 'admit_build'), entry))
    return dict(changed_definitions=['admit_build'], injection=False, replacements=replacements)
'''


def derive(admission_path, expected_admission_sha256, output):
    need(__debug__ and not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site
         and sys.flags.dont_write_bytecode and sys.implementation.name == "cpython"
         and sys.version_info[:2] == (3, 12), "CPython 3.12 -I -S -B with every assertion enabled")
    profile_raw = (HERE / "profile.py").read_bytes()
    need(sha(profile_raw) == PROFILE_SHA, "the independently executed complete image16 profile")
    image16 = module(HERE / "profile.py", profile_raw, "image16_source_preparation_profile")
    inputs = image16.Inputs()
    inputs.bind(Path(__file__).resolve())
    inputs.bind(HERE / "profile.py", PROFILE_SHA)
    original_profile = module(LEGACY / "profile.py", inputs.bind(LEGACY / "profile.py"),
                              "original35_original_source_pin_reader")
    pins = original_profile.pins(inputs)
    for relative, expected in pins.items():
        inputs.bind(ROOT / relative, expected)
    observer_pins = json.loads(inputs.bind(LEGACY / "frozen-observer-inputs.json", OBSERVER_PINS))
    for relative, expected in observer_pins.items():
        inputs.bind(ROOT / relative, expected)
    admission_path = admission_path.resolve(strict=True)
    receipt = json.loads(inputs.bind(admission_path, expected_admission_sha256))
    need(receipt["status"] == "PASS_TWO_COLD_BUILD_AND_SOURCE_ADMISSION_ONLY"
         and receipt["numerical_qualification_transferred"] is False, "explicit actual two-cold admission")
    prior = receipt["profile"]
    row = receipt["source_inverse_implementation"]
    callback_path = Path(row["path"])
    callback = module(callback_path, inputs.bind(callback_path, row["sha256"]), "image16_whole_source_inverse")
    profile, replay = image16.admit_pair(prior["build_directory"], prior["second_build_directory"],
        callback.verify, expected_build_sha256=(prior["build_sha256"], prior["second_build_sha256"]),
        bind=inputs.bind)
    need(profile == prior and replay["profile_sha256"] == receipt["profile_sha256"],
         "the actual complete physical profile replays before adapting any observer")
    original_manifest = Path(profile["original_source_manifest"])
    manifest_raw = inputs.bind(original_manifest, profile["manifest_sha256"])
    need(inputs.bind(Path(profile["source_manifest"]), profile["manifest_sha256"]) == manifest_raw,
         "both unchanged actual manifest paths")
    metadata_profile = dict(profile, source_manifest=str(original_manifest),
        cold_build_manifest=profile["source_manifest"],
        source_manifest_role="actual original source-partition input from the cold producer receipt")
    original_raw = inputs.bind(METADATA / "original-inputs.json", ORIGINALS)
    inventory = json.loads(original_raw)
    need((inventory["original_group_count"], inventory["original_case_count"],
          inventory["additional_f64_view_cases"], inventory["additional_f64_view_sessions"])
         == (35, 16365, 1124, 1175) and len(inventory["original_files"]) == 205,
         "every original complete denominator")
    originals = {rel:inputs.bind(ROOT / rel, digest) for rel,digest in inventory["original_files"].items()}
    originals[CONSTRUCTOR] = inputs.bind(ROOT / CONSTRUCTOR, CONSTRUCTOR_SHA)
    rewrite = module(METADATA / "rewrite.py", inputs.bind(METADATA / "rewrite.py",
        pins[(METADATA / "rewrite.py").relative_to(ROOT).as_posix()]), "image16_original_whole_file_rewrite")
    output = output.absolute()
    need(output.resolve() == output and not output.exists() and not output.is_relative_to(ROOT),
         "new isolated source derivation directory")
    output.mkdir(parents=True)
    metadata_dir = output / "metadata"
    replacements = {
        "recipes_core.py": [
            ("exact actual recipe unit count", "assert u == 21", "assert u == 54"),
            ("actual resource source description", "actual972 resource paths", "actual successor resource paths")],
        "recipes_numeric.py": [
            ("actual numerical source-unit count", "assert units == 21", "assert units == 54"),
            ("actual linked support description", "the actual21-object build links", "the actual54-object build links")],
        "recipes_structural.py": [
            ("actual complete function and source-unit counts", "assert type(n) is int and n == 972 and u == 21",
             "assert type(n) is int and n == 2831 and u == 54")],
        "recipes_dependencies.py": [
            ("actual complete cold input description", "all actual21-object build inputs", "all actual54-object build inputs")],
        "rewrite.py": [
            ("explicit isolated successor runtime loader", "tools/current_runtime/canonical933_admission/runtime.py",
             "tools/current_runtime/successor_admission/runtime.py")],
    }
    recipes = {}
    for name in ("prepare.py", "rewrite.py", "recipes_core.py", "recipes_numeric.py", "recipes_dependencies.py", "recipes_structural.py"):
        path = METADATA / name
        raw = inputs.bind(path, pins[path.relative_to(ROOT).as_posix()])
        rows = list(replacements.get(name, []))
        if name == "recipes_core.py":
            rows.append(("explicit full image16 reader bridge with whole generic-reader inverse",
                         definition(raw, "qualification"), qualification_recipe().rstrip("\n")))
        changed, proof = edits(rewrite, raw, rows)
        write(metadata_dir / name, changed)
        recipes[name] = proof
    write(metadata_dir / "original-inputs.json", original_raw)
    preparer = module(metadata_dir / "prepare.py", (metadata_dir / "prepare.py").read_bytes(),
                       "image16_all_original_metadata_recipes")
    derived, records, adapted = preparer.plan(originals, inventory, metadata_profile, structural=True)
    records["additional_original_inputs"] = {CONSTRUCTOR:CONSTRUCTOR_SHA}
    records["total_original_files_verified"] = 206
    before = ('    constructor_pins, constructor_transition = checked_transition(\n'
              '        build, bodies, config["function_pins"], CONSTRUCTORS)\n')
    after = ('    current_constructor_admission = load(\n'
             '        ROOT / "tools/current_runtime/successor_admission/constructor.py",\n'
             '        "successor_original35_constructor_admission")\n'
             '    constructor_pins, constructor_transition = current_constructor_admission.checked_transition(\n'
             '        build, bodies, config["function_pins"], CONSTRUCTORS,\n'
             '        ROOT, directory, inputs, checked_transition)\n')
    old = derived[CONSTRUCTOR]
    changed, proof = edits(rewrite, old, [("complete actual constructor source-admission entry", before, after)])
    derived[CONSTRUCTOR] = changed
    records["files"][CONSTRUCTOR] = dict(original_sha256=sha(old), derived_sha256=sha(changed), stages=[proof])
    controls_path = LEGACY / "control_sources.py"
    controls = module(controls_path, inputs.bind(controls_path), "image16_original_complete_control_sources")
    derived, records, extra, control_proof = controls.apply(
        derived, records, preparer, rewrite, ROOT, inputs, observer_pins, profile)
    coordinator_path = LEGACY / "coordinator_sources_v3.py"
    coordinator = module(coordinator_path, inputs.bind(coordinator_path,
        "c83acc6a1d84673e67a89bd514fcaec342668e68c96baf76e7da4bcd4df1b452"), "image16_original_complete_scoped_coordinator")
    derived, records, extra, coordinator_proof = coordinator.apply(
        derived, records, extra, rewrite, inputs, adapted)
    relative = "tests/current_runtime_generator_binding.py"
    before = "    runtime, units, summary = builder.check_sources(manifest, source, bind)\n"
    after = ('    partition_path = repository / "tools/current_runtime/successor_image16_v1/runtime_binding.py"\n'
             '    actual_partition = loaded(partition_path, read(partition_path, inputs), "image16_generator_source_partition")\n'
             '    runtime, units, summary = actual_partition.check_sources(manifest, source, bind)\n')
    changed, proof = edits(rewrite, derived[relative], [("actual complete image16 partition reader", before, after)])
    controls.append_stage(derived, records, relative, changed, proof)
    preparer.verify_derivations(originals, derived, records)
    need(len(originals) == len(derived) == 206
         and records["original_groups"] == 35 and records["original_cases"] == 16365,
         "complete original domains after every new source edit")
    for relative, raw in originals.items():
        write(output / "original" / relative, raw)
        write(output / "candidate" / relative, derived[relative])
    for relative, raw in extra.items():
        need(relative not in derived, "added helper cannot replace an original observer")
        write(output / "candidate" / relative, raw)
    bridge = output / "candidate/tools/current_runtime/successor_image16_v1"
    helper_files = ("runtime_binding.py", "profile.py", "binding2831.py",
        "reader-repository/tools/current_runtime/linker_image16_v1/application_reader.py",
        "reader-repository/tests/native_extensions_v3/cold_pair.py")
    for relative in helper_files:
        write(bridge / relative, inputs.bind(HERE / relative))
    binding = dict(schema="heptatorch.successor-image16.runtime-binding.v1",
        profile_implementation_sha256=PROFILE_SHA, admission_path=str(admission_path),
        admission_sha256=expected_admission_sha256, profile_sha256=receipt["profile_sha256"],
        source_sha256=profile["source_sha256"], native_sha256=profile["native_sha256"],
        native_execution_performed=False, numerical_qualification_transferred=False)
    write(bridge / "runtime-binding.json", encoded(binding))
    write(output / "profile.json", encoded(adapted))
    write(output / "derivations.json", encoded(records))
    write(output / "recipe-derivations.json", encoded(recipes))
    write(output / "control-source-derivations.json", encoded(control_proof))
    write(output / "coordinator-source-derivations.json", encoded(coordinator_proof))
    inputs.recheck()
    report = dict(schema="heptatorch.successor-image16.original206-source-preparation.v1",
        status="PASS_COMPLETE206_SOURCE_INVERSES_ONLY",
        original_groups=35, original_cases=16365, additional_f64_cases=1124, additional_f64_sessions=1175,
        source_sha256=profile["source_sha256"], native_sha256=profile["native_sha256"],
        functions=2831, units=54, original_files=206, whole_file_inverses_verified=206,
        changed_original_files=len(records["files"]), derived_files=206,
        actual_cold_profile_replayed=True, actual_native_receipts_modified=False,
        original_file_sha256={rel:sha(raw) for rel,raw in originals.items()},
        derived_file_sha256={rel:sha(raw) for rel,raw in derived.items()},
        source_domain_gates_executed=False, executable_candidate_complete=False,
        mandatory_remaining=["actual changed constructor27, FE99 and command-domain source admission",
            "all 33 original source gates", "complete fixed validation and execution inputs",
            "fresh pinned reference custody", "same-image F64 1124 cases and 1175 sessions",
            "same-image all 35 original groups and 16365 cases with independent complete readers"],
        native_execution_performed=False, reference_execution_performed=False,
        numerical_qualification_transferred=False, full_original35_qualified=False,
        all_inputs_unchanged=True, inputs=inputs.records)
    write(output / "preparation.json", encoded(report))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--admission", type=Path, required=True)
    parser.add_argument("--expected-admission-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = derive(args.admission, args.expected_admission_sha256, args.output)
    print(json.dumps({key:result[key] for key in ("status", "original_files", "changed_original_files", "derived_files")}, sort_keys=True))


if __name__ == "__main__":
    main()
