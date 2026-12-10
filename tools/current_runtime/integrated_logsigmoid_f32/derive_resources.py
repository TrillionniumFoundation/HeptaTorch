#!/usr/bin/env python3
"""Carry whole LogSigmoid resource producers/readers onto the actual1036 image.

All lifecycle, allocation-pressure, rollback, numerical and saved-reference
functions retain their original bytes. Only the complete main admission role,
image/report identity and explicit derivation verification are adapted.
"""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ORIGINAL = HERE.parent / "logsigmoid_f32"
PROJECT = "a377d2eaf48f0955835f3e0af5d1dda5f59f2d6c3d659c791285a515450d4e69"
SOURCE = "97fb2d9369920ee6f44755f1f1c5b819e1d8bd71a1c7531e39a60d07028f7105"
MAIN_DERIVATION = "1f1ba3bd290abbfd4eea604b0e3b8b0f0da0c17572b65a2a012312aed0a56ab9"
ORIGINAL_MAIN = "c8c7fd8d1e1dcc4085d387999a69d674ac0880f4c4cea86c87a586e4061f5c60"
ORIGINALS = {
    "qualify_lifecycle.py": "a02fc244988c66ec40c82be9d91691be1432665f6217085124b5916f70ee57f4",
    "qualify_backward_resource.py": "f3b02eb488601fc929dbbf1a78e72cab5d081ed96b0ac9eab67f1127c06551db",
    "read_lifecycle.py": "e3fde9f1b9b9a138e6d61a7c3431152d5892df01b3cd56998b83c6ea3fb06d69",
    "read_backward_resource.py": "43293ab78cb05d81f5d334e89b336646409954eb66042e610bab25cd422c95ff",
}
PRODUCERS = ("qualify_lifecycle.py", "qualify_backward_resource.py")
SCHEMAS = {
    "qualify_lifecycle.py": ("heptatorch.logsigmoid-cpu-f32.lifecycle-resource.v1",
                             "heptatorch.integrated-logsigmoid-f32.lifecycle-resource.v1"),
    "qualify_backward_resource.py": ("heptatorch.logsigmoid-cpu-f32.backward-resource.v1",
                                     "heptatorch.integrated-logsigmoid-f32.backward-resource.v1"),
}
PRESERVED_PRODUCER_FUNCTIONS = {
    "qualify_lifecycle.py": ("lifecycle", "extra_lifetime", "vm_size", "forward_resource"),
    "qualify_backward_resource.py": ("backward_resource",),
}
LIFECYCLE_OBSERVATION_CORRECTION = dict(
    previous_producer_sha256="010c01be2454a975d5ec694485975c64bdefb691936be7e43e6d7494ebca6002",
    corrected_producer_sha256=ORIGINALS["qualify_lifecycle.py"],
    previous_reader_sha256="126069d3c798ea0127010b1080854070343665e9da857728a241ef91e1632334",
    corrected_reader_sha256=ORIGINALS["read_lifecycle.py"],
    original_lifecycle_scenarios=29, additional_transactional_saved_free_controls=3,
    partial_saved_free_controls=3, partial_command58_exact_payload=[10, 0, 0, 71],
    transactional_command29_status=10, transactional_complete_Owner_rollback_required=True,
    intermediate_producer_sha256="0c41068cf083f203d8ae9699a4b3737e15a8165a8a4c2cf61e9c24a217ff1de5",
    intermediate_reader_sha256="4239810a83f5d8613077cc22a2d69c21185b40052db9e7441cb2ce63fb113e1f",
    unknown_suffix_selector=65551, atomic_prefix_expected_status=4,
    atomic_prefix_complete_Owner_rollback_required=True,
    native_source_changed=False, original_failures_reclassified=False)


def need(value, message):
    if not value:
        raise ValueError("integrated resource derivation: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path, expected=None, bind=None):
    path = Path(path).resolve(strict=True)
    raw = path.read_bytes() if bind is None else bind(path, expected)
    need(expected is None or sha(raw) == expected, "complete original source identity: " + str(path))
    return raw


def module(path, name, raw):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[name] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def definitions(source):
    text = source.decode() if isinstance(source, bytes) else source
    return {node.name: ast.get_source_segment(text, node)
            for node in ast.parse(text).body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}


def constants(source):
    return {node.targets[0].id: ast.literal_eval(node.value)
            for node in ast.parse(source).body
            if isinstance(node, ast.Assign) and len(node.targets) == 1
            and isinstance(node.targets[0], ast.Name) and isinstance(node.value, ast.Constant)}


def main_admission(image, bind=None):
    need(isinstance(image, str) and len(image) == 64
         and all(c in "0123456789abcdef" for c in image), "complete actual native image identity")
    read(HERE / "project.py", PROJECT, bind)
    contract = json.loads(read(HERE / "source-contract.json", bind=bind))
    need(contract["source_sha256"] == SOURCE and contract["functions"] == 1036,
         "one exact1036 source contract")
    original = read(ORIGINAL / "qualify_main.py", ORIGINAL_MAIN, bind)
    path = HERE / "derive_main.py"
    derivation = module(path, "integrated_resource_original_main_derivation",
                        read(path, MAIN_DERIVATION, bind))
    expected, proof = derivation.generate("logsigmoid", image)
    actual = read(HERE / "qualify_logsigmoid.py", bind=bind)
    need(actual == expected and proof["complete_original_byte_inverse"] is True
         and proof["original_sha256"] == sha(original), "whole original1029 main observer inverse")
    roles = constants(actual)
    need(roles["SOURCE"] == SOURCE and roles["IMAGE"] == image and roles["PROJECT"] == PROJECT,
         "actual derived main binds this exact source, ELF and projector")
    return sha(actual), proof


def apply_edits(original, edits):
    """Require declared counts and recover the entire original source byte for byte."""
    text = original.decode()
    for label, before, after, count in edits:
        need(before != after and text.count(before) == count, "exact forward edit: " + label)
        text = text.replace(before, after)
    recovered = text
    for label, before, after, count in reversed(edits):
        need(recovered.count(after) == count, "unambiguous complete inverse: " + label)
        recovered = recovered.replace(after, before)
    need(recovered.encode() == original, "complete original whole-file byte inverse")
    return text.encode()


def producer_edits(name, main_sha, image, own_sha):
    before_schema, after_schema = SCHEMAS[name]
    original_start = "    state=native=None\n    processes=[]\n    try:\n"
    verified_start = (
        '    derivation=main_gate.load(HERE/"derive_resources.py",\n'
        '        "integrated_logsigmoid_resource_source_derivation",' + repr(own_sha) + ')\n'
        '    derivation.verify_generated(Path(__file__).resolve(),' + repr(image) + ')\n'
        '    derivation.load_original(' + repr(name) + ')\n' + original_start)
    return [
        ("complete-main-source-role", 'MAIN="' + ORIGINAL_MAIN + '"', 'MAIN="' + main_sha + '"', 1),
        ("derived-main-filename", '"qualify_main.py"', '"qualify_logsigmoid.py"', 3),
        ("actual-function-census", "functions=1029,two_cold_builds_checked=True",
         "functions=1036,two_cold_builds_checked=True", 1),
        ("scoped-report-schema", 'schema="' + before_schema + '"', 'schema="' + after_schema + '"', 1),
        ("pre-oracle-whole-file-source-inverse", original_start, verified_start, 1),
    ]


def reader_verification(image, own_sha):
    return (
        '        derivation=record["common"].load(HERE/"derive_resources.py",\n'
        '            "integrated_logsigmoid_resource_reader_derivation",\n'
        '            ' + repr(own_sha) + ',record["lib"].read)\n'
        '        derivation.verify_generated(Path(__file__).resolve(),' + repr(image) + ',\n'
        '                                    bind=record["lib"].read)\n')


def reader_edits(name, main_sha, producer_sha, image, own_sha):
    old_folder = "tools/current_runtime/logsigmoid_f32/"
    new_folder = "tools/current_runtime/integrated_logsigmoid_f32/"
    verify = reader_verification(image, own_sha)
    if name == "read_lifecycle.py":
        before_schema, after_schema = SCHEMAS["qualify_lifecycle.py"]
        return [
            ("complete-producer-source-role", 'QUALIFIER="' + ORIGINALS["qualify_lifecycle.py"] + '"',
             'QUALIFIER="' + producer_sha + '"', 1),
            ("complete-main-source-role", 'sha256="' + ORIGINAL_MAIN + '"', 'sha256="' + main_sha + '"', 1),
            ("derived-main-role", 'path="' + old_folder + 'qualify_main.py"',
             'path="' + new_folder + 'qualify_logsigmoid.py"', 1),
            ("derived-resource-role", 'path="' + old_folder + 'qualify_lifecycle.py"',
             'path="' + new_folder + 'qualify_lifecycle.py"', 1),
            ("scoped-report-schema", 'report["schema"]=="' + before_schema + '"',
             'report["schema"]=="' + after_schema + '"', 1),
            ("bound-whole-file-source-inverse", "        replay_lifecycle(record,library)\n",
             verify + "        replay_lifecycle(record,library)\n", 1),
        ]
    need(name == "read_backward_resource.py", "one declared complete resource reader")
    return [
        ("complete-producer-source-role", "'qualifier': '" + ORIGINALS["qualify_backward_resource.py"] + "'",
         "'qualifier': '" + producer_sha + "'", 1),
        ("complete-main-source-role", "'main': '" + ORIGINAL_MAIN + "'", "'main': '" + main_sha + "'", 1),
        ("derived-resource-role", "'" + old_folder + "qualify_backward_resource.py'",
         "'" + new_folder + "qualify_backward_resource.py'", 1),
        ("derived-main-preload-role", '.endswith("/qualify_main.py")',
         '.endswith("/qualify_logsigmoid.py")', 1),
        ("bound-whole-file-source-inverse", "        sys.addaudithook(forbid_os)\n",
         "        sys.addaudithook(forbid_os)\n" + verify, 1),
    ]


def generate(name, image, bind=None):
    need(name in ORIGINALS, "one declared original producer or reader")
    main_sha, main_proof = main_admission(image, bind)
    original = read(ORIGINAL / name, ORIGINALS[name], bind)
    own_sha = sha(read(Path(__file__).resolve(), bind=bind))
    if name in PRODUCERS:
        edits = producer_edits(name, main_sha, image, own_sha)
        allowed = {"main"}
        producer_sha = None
    else:
        producer_name = name.replace("read_", "qualify_", 1)
        producer, producer_proof = generate(producer_name, image, bind)
        producer_sha = sha(producer)
        need(producer_proof["complete_original_byte_inverse"] is True,
             "reader admits the complete independently derived original producer")
        edits = reader_edits(name, main_sha, producer_sha, image, own_sha)
        allowed = {"main", "replay_lifecycle"} if name == "read_lifecycle.py" else {"main"}
    derived = apply_edits(original, edits)
    before, after = definitions(original), definitions(derived)
    need(before.keys() == after.keys(), "same complete function/class census")
    changed = sorted(key for key in before if before[key] != after[key])
    need(set(changed) == allowed, "only declared source/identity admission functions change")
    preserved = sorted(set(before) - allowed)
    need(all(before[key] == after[key] for key in preserved),
         "all complete original numerical/resource/reference functions and classes byte-identical")
    if name in PRODUCERS:
        need(set(PRESERVED_PRODUCER_FUNCTIONS[name]) <= set(preserved),
             "every original lifecycle/resource predicate function is preserved")
    compile(derived, str(HERE / name), "exec", dont_inherit=True, optimize=0)
    proof = dict(name=name, original_path=(ORIGINAL / name).relative_to(ROOT).as_posix(),
        original_sha256=sha(original), derived_sha256=sha(derived), functions=1036,
        source_sha256=SOURCE, native_sha256=image, main_sha256=main_sha,
        main_whole_original_inverse_verified=main_proof["complete_original_byte_inverse"],
        complete_original_byte_inverse=True, declared_edits=[dict(label=label, occurrences=count)
            for label, before, after, count in edits],
        changed_admission_definitions=changed, complete_definitions_byte_identical=preserved,
        original_resource_and_reference_predicates_changed=False,
        original_native_commands_changed=False, original_reference_filenames_changed=False,
        original_tolerances_changed=False, native_executed=False, Torch_executed=False)
    if producer_sha is not None:
        proof["complete_producer_sha256"] = producer_sha
    return derived, proof


def verify_generated(path, image, bind=None):
    path = Path(path).resolve(strict=True)
    need(path.parent == HERE and path.name in ORIGINALS, "one actual generated resource path")
    expected, proof = generate(path.name, image, bind)
    need(read(path, bind=bind) == expected, "entire actual resource file matches its original byte inverse")
    return proof


def load_original(name):
    """Expose the actual original input to the unchanged worker source census."""
    need(name in PRODUCERS, "one original source-only resource producer")
    path = ORIGINAL / name
    return module(path, "integrated_logsigmoid_original_" + path.stem,
                  read(path, ORIGINALS[name]))


def source_roles(name):
    """Explicit unchanged-supervisor source roles needed by a resource worker."""
    need(name in PRODUCERS, "one complete resource worker")
    paths = [HERE / "qualify_logsigmoid.py", HERE / "derive_main.py",
             HERE / "derive_resources.py", ORIGINAL / name]
    return [dict(path=path.relative_to(ROOT).as_posix(), sha256=sha(read(path))) for path in paths]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native-sha256", required=True)
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "isolated unoptimized source derivation")
    generated = {name: generate(name, args.native_sha256) for name in ORIGINALS}
    if not args.check_only:
        need(all(not (HERE / name).exists() for name in ORIGINALS)
             and not (HERE / "resource-derivation.json").exists(), "all fresh derived destinations")
    reports = []
    for name, (raw, proof) in generated.items():
        if args.check_only:
            verify_generated(HERE / name, args.native_sha256)
        else:
            with (HERE / name).open("xb") as stream:
                stream.write(raw)
        reports.append(proof)
    result = dict(schema="heptatorch.integrated-logsigmoid-f32.resource-derivation.v1",
        status="PASS_COMPLETE_RESOURCE_SOURCE_DERIVATIONS_ONLY",
        source_sha256=SOURCE, native_sha256=args.native_sha256, functions=1036,
        derivation_sha256=sha(read(Path(__file__).resolve())), files=reports,
        required_preload_sources={name: source_roles(name) for name in PRODUCERS},
        original_main_source_required=dict(path=(ORIGINAL / "qualify_main.py").relative_to(ROOT).as_posix(),
                                           sha256=ORIGINAL_MAIN),
        original_lifecycle_observation_correction=LIFECYCLE_OBSERVATION_CORRECTION,
        source_contract_LOCAL_inputs_changed=False, native_executed=False, Torch_executed=False,
        full_pytorch_rewrite_complete=False)
    if not args.check_only:
        with (HERE / "resource-derivation.json").open("x") as stream:
            json.dump(result, stream, sort_keys=True, indent=2)
            stream.write("\n")
    print(json.dumps(result, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
