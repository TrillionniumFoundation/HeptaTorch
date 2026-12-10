#!/usr/bin/env python3
"""Derive complete fixed component observers for the actual combined cold pair.

Every edit names a source, image, build census, report or admission role. The
complete worker can be restored byte for byte; numerical and lifecycle function
definitions are copied intact. Generated workers verify this derivation before
starting the independent reference process.
"""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
COMPONENTS = ("logsigmoid", "softsign", "tanhshrink")
MAIN_FUNCTIONS = ("compare", "observe", "check_result", "execute")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError("combined observer derivation: " + message)


def read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(path.is_file() and not path.is_symlink() and before.st_nlink == 1
         and path.resolve(strict=True) == path, "canonical complete single-link observer input")
    raw = path.read_bytes()
    after = path.lstat()
    signature = lambda row: (row.st_dev, row.st_ino, row.st_size, row.st_mode, row.st_mtime_ns, row.st_ctime_ns)
    need(signature(before) == signature(after), "whole observer input stable during read")
    need(expected is None or sha(raw) == expected, "complete observer source pin: " + str(path))
    return raw


def definitions(source):
    return {node.name: ast.get_source_segment(source, node)
            for node in ast.parse(source).body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}


def assignment(source, name, function=None):
    tree = ast.parse(source)
    scope = tree.body
    if function is not None:
        matches = [node for node in scope if isinstance(node, ast.FunctionDef) and node.name == function]
        need(len(matches) == 1, "one original admission function")
        scope = matches[0].body
    matches = [node for node in scope if isinstance(node, ast.Assign)
               and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name)
               and node.targets[0].id == name]
    need(len(matches) == 1, "one complete metadata role assignment: " + name)
    return ast.get_source_segment(source, matches[0])


class Edits:
    def __init__(self, raw):
        self.original = raw
        self.text = raw.decode("utf-8")
        self.rows = []

    def change(self, before, after, count=1, role=None):
        need(before and before != after and self.text.count(before) == count,
             "exact declared observer role: " + (role or before))
        self.text = self.text.replace(before, after)
        self.rows.append(dict(role=role, before=before, after=after, count=count))

    def finish(self, changed_definitions):
        original = self.original.decode("utf-8")
        old, new = definitions(original), definitions(self.text)
        need(old.keys() == new.keys(), "every original function and class is retained")
        preserved = sorted(set(old) - set(changed_definitions))
        need(all(old[name] == new[name] for name in preserved),
             "every numerical, ownership, lifecycle and helper definition is byte-identical")
        inverse = self.text
        for row in reversed(self.rows):
            need(inverse.count(row["after"]) == row["count"], "unambiguous complete source inverse")
            inverse = inverse.replace(row["after"], row["before"])
        need(inverse.encode() == self.original, "whole original observer byte inverse")
        compile(self.text, "<derived-complete-observer>", "exec", dont_inherit=True, optimize=0)
        return self.text.encode(), dict(original_sha256=sha(self.original),
            derived_sha256=sha(self.text.encode()), edits=self.rows,
            complete_original_byte_inverse=True,
            byte_identical_definitions={name: sha(old[name].encode()) for name in preserved},
            changed_definition_roles=sorted(changed_definitions),
            input_case_files_changed=False, numerical_tolerances_changed=False,
            numerical_qualification_transferred=False, native_executed=False)


def locations(edits, folder, compact=False):
    if compact:
        before = "HERE=Path(__file__).resolve().parent\nROOT=HERE.parents[2]"
    else:
        before = "HERE = Path(__file__).resolve().parent\nROOT = HERE.parents[2]"
    after = ("ADMISSION = Path(__file__).resolve().parent\n"
             "INTEGRATION = ADMISSION.parents[1]\n"
             "HERE = ADMISSION.parents[2] / " + repr(folder) + "\nROOT = HERE.parents[2]")
    edits.change(before, after, role="generated observer path and original component input directory")


def main_identity_bind(key, row, actual, identities):
    return (
        '    bind(ADMISSION / "qualify_main.py", args.expected_qualifier_sha256)\n'
        '    derivation = load(INTEGRATION / "derive_components.py",\n'
        '                      "combined_' + key + '_observer_source_derivation", ' + repr(identities["derivation"]) + ')\n'
        '    derivation.verify_generated(ADMISSION / "qualify_main.py", ' + repr(key) + ', "main",\n'
        '                                ' + repr(identities["qualification_contract"]) + ')\n'
        '    bind(INTEGRATION / "derive_components.py", ' + repr(identities["derivation"]) + ')\n'
        '    bind(INTEGRATION / "qualification-contract.json", ' + repr(identities["qualification_contract"]) + ')\n'
        '    bind(INTEGRATION / "component-observers.json", ' + repr(identities["observers"]) + ')\n'
        '    bind(HERE / "qualify_main.py", ' + repr(row["roles"]["main"]["sha256"]) + ')\n'
        '    for evidence_role in derivation.qualification(' + repr(identities["qualification_contract"]) + ')[0]["negative_fixture"].values():\n'
        '        bind(Path(evidence_role["path"]), evidence_role["sha256"])')


def derive_main(raw, key, row, actual, identities):
    edits = Edits(raw)
    locations(edits, row["folder"])
    edits.change(assignment(edits.text, "PROJECT"),
        'COMPONENT_PROJECT = ' + repr(row["project_sha256"]) + '\nPROJECT = ' + repr(actual["admission_sha256"]),
        role="distinct fixed original component project and actual combined source callback")
    edits.change(assignment(edits.text, "SOURCE"), 'SOURCE = ' + repr(actual["source_sha256"]),
                 role="actual combined source identity")
    edits.change(assignment(edits.text, "IMAGE"),
        'EXPECTED_IMAGE = ' + repr(actual["native_sha256"]) + '\nIMAGE = ' + repr(actual["native_sha256"]),
        role="actual combined ELF identity with an explicit immutable expected digest")
    old = assignment(edits.text, "project", "admit")
    need(old.endswith(", PROJECT)"), "one original component-project load")
    edits.change(old, old.removesuffix(", PROJECT)") + ', COMPONENT_PROJECT)' + '\n    combined = load(INTEGRATION / "admission.py",\n'
        '                    "combined_' + key + '_actual_source", ' + repr(actual["admission_sha256"]) + ')',
        role="complete combined source admission beside unchanged component project")
    edits.change("project.verify_inputs().items()", "combined.verify_inputs().items()",
                 role="complete combined source closure includes every original component input")
    edits.change("project.verify_source, expected_build_sha256=", "combined.verify_source, expected_build_sha256=",
                 role="actual combined two-cold source inverse callback")
    edits.change('profile["functions"] == ' + str(row["functions"]),
                 'profile["functions"] == ' + str(actual["functions"]), role="actual complete function census")
    edits.change('and profile["native_sha256"] == IMAGE',
                 'and profile["native_sha256"] == IMAGE == EXPECTED_IMAGE', role="strengthen actual image pin")
    edits.change('"actual' + str(row["functions"]) + ' image, both complete cold builds and whole original800 inverse"',
                 '"actual' + str(actual["functions"]) + ' image, both complete cold builds and whole original800 inverse"',
                 role="truthful admission diagnostic")
    edits.change("[project, strict, q, custody, case_module, profile_module,",
                 "[project, combined, strict, q, custody, case_module, profile_module,",
                 role="snapshot every executed combined admission module")
    edits.change('    bind(HERE / "qualify_main.py", args.expected_qualifier_sha256)',
                 main_identity_bind(key, row, actual, identities), role="self-verified complete observer derivation")
    edits.change('functions=' + str(row["functions"]) + ',cases=',
                 'functions=' + str(actual["functions"]) + ',cases=', role="actual result census")
    edits.change('cases=2376, functions=' + str(row["functions"]) + ')',
                 'cases=2376, functions=' + str(actual["functions"]) + ')', role="actual progress census")
    old_schema = "heptatorch." + key + "-cpu-f32.strict-main-matrix.v1"
    new_schema = "heptatorch.integrated-activation1052." + key + ".strict-main-matrix.v1"
    edits.change('schema="' + old_schema + '"', 'schema="' + new_schema + '"', role="combined report identity")
    source, proof = edits.finish({"admit", "main"})
    need(set(MAIN_FUNCTIONS) <= set(proof["byte_identical_definitions"]),
         "all complete original main numerical predicates are preserved")
    proof.update(component=key, observer_role="main", source_sha256=actual["source_sha256"],
                 native_sha256=actual["native_sha256"], functions=actual["functions"])
    return source, proof


def reader_identity_bind(key, role, row, identities, original_name):
    return (
        '        this = lib.read(Path(__file__).resolve())\n'
        '        derivation = load(INTEGRATION / "derive_components.py",\n'
        '                          "combined_' + key + '_reader_source_derivation", ' + repr(identities["derivation"]) + ')\n'
        '        derivation.verify_generated(Path(__file__).resolve(), ' + repr(key) + ', ' + repr(role) + ',\n'
        '                                    ' + repr(identities["qualification_contract"]) + ')\n'
        '        lib.read(INTEGRATION / "derive_components.py", ' + repr(identities["derivation"]) + ')\n'
        '        lib.read(INTEGRATION / "qualification-contract.json", ' + repr(identities["qualification_contract"]) + ')\n'
        '        lib.read(INTEGRATION / "component-observers.json", ' + repr(identities["observers"]) + ')\n'
        '        lib.read(HERE / ' + repr(original_name) + ', ' + repr(row["roles"][role]["sha256"]) + ')')


def derive_simple_reader(raw, key, row, actual, identities):
    edits = Edits(raw)
    locations(edits, row["folder"])
    edits.change('report["functions"] == ' + str(row["functions"]),
                 'report["functions"] == ' + str(actual["functions"]), role="actual complete producer census")
    edits.change('profile["functions"] == ' + str(row["functions"]),
                 'profile["functions"] == ' + str(actual["functions"]), role="actual admitted build census")
    edits.change('path = HERE / "qualify_main.py"', 'path = ADMISSION / "qualify_main.py"',
                 role="actual whole derived observer in the original source snapshot")
    edits.change('gate.PROJECT)', 'gate.COMPONENT_PROJECT)',
                 role="unchanged component helpers use the original component project identity")
    edits.change('contract = lib.jsonfile(HERE / "source-contract.json")',
                 'contract = lib.jsonfile(INTEGRATION / "source-contract.json")', role="actual combined source contract")
    edits.change('contract["candidate_source_sha256"]', 'contract["source_sha256"]',
                 role="combined source contract field")
    edits.change('        this = lib.read(Path(__file__).resolve())',
                 reader_identity_bind(key, "read_main", row, identities, row["roles"]["read_main"]["file"]),
                 role="reader source derivation and original reader pin")
    edits.change('schema="heptatorch.' + key + '-cpu-f32.readback.v1"',
                 'schema="heptatorch.integrated-activation1052.' + key + '.readback.v1"',
                 role="combined physical readback identity")
    source, proof = edits.finish({"run"})
    proof.update(component=key, observer_role="read_main", original_frame_and_owner_predicates_unchanged=True)
    return source, proof


def derive_log_extra(raw, role, row, actual, identities, derived_main_sha):
    edits = Edits(raw)
    locations(edits, row["folder"], compact=True)
    edits.change(assignment(edits.text, "MAIN"), 'MAIN=' + repr(derived_main_sha),
                 role="complete derived main observer pin")
    edits.change('HERE/"qualify_main.py"', 'ADMISSION/"qualify_main.py"', count=3,
                 role="actual combined main admission path in read/load/compile")
    edits.change('functions=' + str(row["functions"]) + ',two_cold_builds_checked=True',
                 'functions=' + str(actual["functions"]) + ',two_cold_builds_checked=True',
                 role="actual combined function census")
    suffix = "lifecycle-resource.v1" if role == "lifecycle" else "backward-resource.v1"
    edits.change('schema="heptatorch.logsigmoid-cpu-f32.' + suffix + '"',
                 'schema="heptatorch.integrated-activation1052.logsigmoid.' + suffix + '"',
                 role="combined extra qualification identity")
    original = row["roles"][role]
    anchor = '        state=main_gate.admit(args)'
    insertion = (anchor + '\n'
        '        derivation = main_gate.load(INTEGRATION / "derive_components.py",\n'
        '                                    "combined_logsigmoid_' + role + '_derivation", ' + repr(identities["derivation"]) + ')\n'
        '        derivation.verify_generated(Path(__file__).resolve(), "logsigmoid", ' + repr(role) + ',\n'
        '                                    ' + repr(identities["qualification_contract"]) + ')\n'
        '        if main_gate.COMPONENT_PROJECT != ' + repr(row["project_sha256"]) + ':\n'
        '            raise ValueError("complete original component project remains fixed")')
    edits.change(anchor, insertion, role="extra observer checks its whole original byte derivation before the oracle")
    if role == "lifecycle":
        fixed = 'native.error([(3,LOGSIGMOID,view),(3,18446744073709551615,view)],4)'
        need(definitions(edits.text)["extra_lifetime"].count(fixed) == 1,
             "original corrected LogSigmoid negative fixture uses UINT64_MAX and unknown-op status4")
    source, proof = edits.finish({"main"})
    protected = {"lifecycle", "extra_lifetime", "forward_resource"} if role == "lifecycle" else {"backward_resource"}
    need(protected <= set(proof["byte_identical_definitions"]),
         "complete original lifecycle and resource predicates")
    proof.update(component="logsigmoid", observer_role=role, original_extra_source_sha256=original["sha256"])
    if role == "lifecycle":
        proof.update(negative_fixture_byte_identical=True, negative_fixture_selector=18446744073709551615,
                     negative_fixture_expected_status=4, all_original_rollback_predicates_byte_identical=True)
    return source, proof


def independent_guard(role, identities):
    return (
        '\n    guard_path = INTEGRATION / "derive_components.py"\n'
        '    guard_source = guard_path.read_bytes()\n'
        '    need(sha(guard_source) == ' + repr(identities["derivation"]) + ', "complete observer derivation source")\n'
        '    guard_spec = importlib.util.spec_from_file_location("combined_logsigmoid_' + role + '_guard", guard_path)\n'
        '    guard_module = importlib.util.module_from_spec(guard_spec)\n'
        '    sys.modules[guard_spec.name] = guard_module\n'
        '    exec(compile(guard_source, str(guard_path), "exec", dont_inherit=True, optimize=0), guard_module.__dict__)\n'
        '    guard_module.verify_generated(Path(__file__).resolve(), "logsigmoid", ' + repr(role) + ',\n'
        '                                  ' + repr(identities["qualification_contract"]) + ')')


def derived_relative(key, entry):
    return (HERE / "observers" / key / entry["file"]).relative_to(ROOT).as_posix()


def derive_log_lifecycle_reader(raw, row, actual, identities, main_sha, lifecycle_sha):
    edits = Edits(raw)
    locations(edits, row["folder"], compact=True)
    edits.change(assignment(edits.text, "QUALIFIER"), 'QUALIFIER=' + repr(lifecycle_sha),
                 role="whole actual combined lifecycle observer pin")
    main_role = dict(path=derived_relative("logsigmoid", row["roles"]["main"]), sha256=main_sha)
    edits.change(assignment(edits.text, "MAIN_ROLE"), 'MAIN_ROLE=' + repr(main_role),
                 role="actual combined main source role")
    original_path = "tools/current_runtime/" + row["folder"] + "/" + row["roles"]["lifecycle"]["file"]
    edits.change('path="' + original_path + '"',
                 'path=' + repr(derived_relative("logsigmoid", row["roles"]["lifecycle"])),
                 role="executed combined lifecycle qualifier path")
    edits.change('report["schema"]=="heptatorch.logsigmoid-cpu-f32.lifecycle-resource.v1"',
                 'report["schema"]=="heptatorch.integrated-activation1052.logsigmoid.lifecycle-resource.v1"',
                 role="actual combined lifecycle result schema")
    anchor = '    need(sha(Path(__file__).read_bytes())==args.expected_reader_sha256,"complete lifecycle physical reader")'
    edits.change(anchor, anchor + independent_guard("read_lifecycle", identities),
                 role="complete reader byte inverse checked before physical replay")
    source, proof = edits.finish({"main", "replay_lifecycle"})
    proof.update(component="logsigmoid", observer_role="read_lifecycle",
                 all_original_lifecycle_and_resource_replay_predicates_preserved=True,
                 original_negative_fixture_byte_identical=True)
    return source, proof


def derive_log_backward_reader(raw, row, actual, identities, main_sha, resource_sha):
    edits = Edits(raw)
    locations(edits, row["folder"], compact=True)
    role = derived_relative("logsigmoid", row["roles"]["backward_resource"])
    registry = {role: dict(operator="logsigmoid", qualifier=resource_sha, main=main_sha)}
    edits.change(assignment(edits.text, "REGISTRY"), 'REGISTRY=' + repr(registry),
                 role="complete combined resource producer and main role pins")
    edits.change('record["qualifier_path"]==HERE/"' + row["roles"]["backward_resource"]["file"] + '"',
                 'record["qualifier_path"]==ADMISSION/"' + row["roles"]["backward_resource"]["file"] + '"',
                 role="actual complete resource qualifier path")
    anchor = '    need(sha(Path(__file__).read_bytes())==args.expected_reader_sha256,"complete observed resource reader")'
    edits.change(anchor, anchor + independent_guard("read_backward_resource", identities),
                 role="whole reader source derivation checked before replay")
    source, proof = edits.finish({"main"})
    proof.update(component="logsigmoid", observer_role="read_backward_resource",
                 all_original_resource_replay_predicates_byte_identical=True)
    return source, proof


def qualification(expected=None):
    raw = read(HERE / "qualification-contract.json", expected)
    value = json.loads(raw)
    need(value["schema"] == "heptatorch.integrated-activation1052.qualification-contract.v1"
         and value["derivation_sha256"] == sha(read(Path(__file__).resolve()))
         and value["numerical_qualification_transferred"] is False,
         "sealed actual combined qualification roles")
    observers_raw = read(HERE / "component-observers.json", value["observer_pins_sha256"])
    observers = json.loads(observers_raw)
    need(set(observers["components"]) == set(COMPONENTS), "all three complete component observer families")
    source_contract = json.loads(read(HERE / "source-contract.json", value["source_contract_sha256"]))
    actual = value["actual"]
    need(source_contract["source_sha256"] == actual["source_sha256"]
         and source_contract["functions"] == actual["functions"]
         and source_contract["local_inputs"]["project.py"] == actual["project_sha256"]
         and source_contract["local_inputs"]["admission.py"] == actual["admission_sha256"]
         and source_contract["local_inputs"]["derive_components.py"] == value["derivation_sha256"]
         and source_contract["local_inputs"]["component-observers.json"] == value["observer_pins_sha256"],
         "source, actual census and full combined projector agree")
    read(HERE / "project.py", actual["project_sha256"])
    read(HERE / "admission.py", actual["admission_sha256"])
    proof_roles = value["negative_fixture"]
    need(set(proof_roles) == {"producer", "reader"}, "both real refusal and physical readback roles")
    proof = {key: json.loads(read(Path(role["path"]), role["sha256"])) for key, role in proof_roles.items()}
    native, replay = proof["producer"], proof["reader"]
    need(native["status"] == "PASS_ACTUAL_UNKNOWN_SELECTOR_AND_ATOMIC_ROLLBACK_ONLY"
         and replay["status"] == "PASS_NEGATIVE_FIXTURE_AND_ATOMIC_ROLLBACK_READBACK"
         and replay["producer_report_sha256"] == proof_roles["producer"]["sha256"]
         and replay["all_frames_and_owners_consumed"] is True
         and replay["complete_original_predicates_replayed"] is True
         and replay["cases"] == replay["refusal_frames"] == 2
         and native["native_executed"] is True and native["Torch_executed"] is False
         and replay["native_executed_by_reader"] is False and replay["Torch_executed_by_reader"] is False,
         "actual unknown-op refusal and full independent rollback readback")
    for result in proof.values():
        need(all(result[key] == actual[key] for key in ("source_sha256", "native_sha256", "functions"))
             and result["selector"] == (1 << 64) - 1 and result["expected_status"] == 4
             and result["all_inputs_unchanged"] is True,
             "actual combined image and exact original UINT64_MAX/status4 fixture")
    for key, row in observers["components"].items():
        binding = source_contract["components"][key]
        need(binding["folder"] == row["folder"] and binding["functions"] == row["functions"]
             and binding["project"] == row["project_sha256"], "exact complete source of component " + key)
        for role in row["roles"].values():
            read(HERE.parent / row["folder"] / role["file"], role["sha256"])
        for name, digest in row["data_inputs"].items():
            read(HERE.parent / row["folder"] / name, digest)
    identities = dict(derivation=value["derivation_sha256"], qualification_contract=sha(raw),
                      observers=value["observer_pins_sha256"])
    return value, observers["components"], identities


def generated_path(key, role, row):
    return HERE / "observers" / key / row["roles"][role]["file"]


def generate_all(expected=None):
    locked, components, identities = qualification(expected)
    actual = locked["actual"]
    generated = {}
    for key in COMPONENTS:
        row = components[key]
        raw = read(HERE.parent / row["folder"] / "qualify_main.py", row["roles"]["main"]["sha256"])
        generated[(key, "main")] = derive_main(raw, key, row, actual, identities)
    for key in ("softsign", "tanhshrink"):
        row = components[key]
        role = row["roles"]["read_main"]
        raw = read(HERE.parent / row["folder"] / role["file"], role["sha256"])
        generated[(key, "read_main")] = derive_simple_reader(raw, key, row, actual, identities)
    row = components["logsigmoid"]
    for role in ("lifecycle", "backward_resource"):
        entry = row["roles"][role]
        raw = read(HERE.parent / row["folder"] / entry["file"], entry["sha256"])
        generated[("logsigmoid", role)] = derive_log_extra(raw, role, row, actual, identities,
            sha(generated[("logsigmoid", "main")][0]))
    main_sha = sha(generated[("logsigmoid", "main")][0])
    for role, source_role, maker in (("read_lifecycle", "lifecycle", derive_log_lifecycle_reader),
                                    ("read_backward_resource", "backward_resource", derive_log_backward_reader)):
        entry = row["roles"][role]
        raw = read(HERE.parent / row["folder"] / entry["file"], entry["sha256"])
        generated[("logsigmoid", role)] = maker(raw, row, actual, identities,
                                               main_sha, sha(generated[("logsigmoid", source_role)][0]))
    return generated, locked, components


def verify_worker_bytes(raw, component, role, expected_contract):
    generated, locked, components = generate_all(expected_contract)
    need((component, role) in generated, "declared complete observer role")
    expected, proof = generated[(component, role)]
    need(raw == expected, "every executed observer byte equals its complete pinned original derivation")
    return proof


def verify_generated(path, component, role, expected_contract):
    _, components, _ = qualification(expected_contract)
    expected = generated_path(component, role, components[component])
    need(Path(path).resolve(strict=True) == expected, "canonical complete derived observer path")
    return verify_worker_bytes(read(expected), component, role, expected_contract)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expected-contract-sha256", required=True)
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()
    generated, locked, components = generate_all(args.expected_contract_sha256)
    rows = []
    for (component, role), (raw, proof) in generated.items():
        path = generated_path(component, role, components[component])
        if args.check_only:
            need(read(path) == raw, "complete existing derived observer")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as stream:
                stream.write(raw)
        rows.append(dict(component=component, role=role, path=path.relative_to(ROOT).as_posix(), **proof))
    record = dict(schema="heptatorch.integrated-activation1052.observer-derivations.v1",
        status="PASS_COMPLETE_SOURCE_DERIVATIONS_ONLY", qualification_contract_sha256=args.expected_contract_sha256,
        actual=locked["actual"], workers=rows, native_executed=False, Torch_executed=False,
        numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    if not args.check_only:
        with (HERE / "observer-derivations.json").open("x") as stream:
            json.dump(record, stream, sort_keys=True, indent=2)
            stream.write("\n")
    print(json.dumps(dict(status=record["status"], complete_observers=len(rows))), flush=True)


if __name__ == "__main__":
    main()
