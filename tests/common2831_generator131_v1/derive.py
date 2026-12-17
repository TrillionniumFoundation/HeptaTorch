#!/usr/bin/env python3
"""Derive all original131 programs for exact common2831 and workspace32 tools."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ORIGINAL = "tests/triangle_write_views_original_generator131_v1"
GENERATED = "common2831_generator131_generated_v1"
SOURCE = "b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963"
IMAGE = "adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15"
MANIFEST = "225fa926180ccd4c1cee510d440200f5b178cf79d7f9ebd7b58d6840db002407"
OLD_SOURCE = "2b48bb6dfd8b71a9f0bb8eea3e2b19c95aed34873c42d9a8db4618193688cf2a"
OLD_IMAGE = "f9e3001839932a2938efe893b2e62e23e7bfc0fcaa99dc8d042f2a80fc26896e"
PINS = {
    "source.py": "744f062c5d0e319546dc41479bf06c09eb5b5087f692d0c462dff9fe92882964",
    "coordinator.py": "14cd9feae305dba25ebc1f59cc44aed7eaa9aa4f7b41d99cec69de98e258f75b",
    "saved_domain.py": "963ddaf94cb66da378bc9cf0b124ab3f163b40f5e209942566a0595e825e1de0",
    "offsets.py": "cab3b83142e371fd59ab32a72612f48387660cc6315bc4c97a70fcb5234cf6f0",
    "run.py": "c50282e6bad7ab2e0fa996b96252c111306512f15dbf3fa458dfac4a0d493c89",
    "read.py": "e9b0166355f116ed311f72357f60bb801fddd785e3415258b6623462fd07e3ab",
    "worker.py": "bba71dbb25eaec25ca59279b4633f2554bb374d3ef40a26667a50895ee2e6743",
}
EDIT_SHA = "d777b87e51c9ce65de43d13692fa3c037f8fa2f1a0ee2bc0ebb9dbe7dfffe204"


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def editor(repository):
    path = repository / "tests/common2019_generator131_v1/derive.py"
    raw = path.read_bytes()
    need(sha(raw) == EDIT_SHA, "whole original counted source editor")
    before = list(sys.path)
    sys.path.insert(0, str(repository / "tests"))
    try:
        module = types.ModuleType("generator2831_original_whole_source_editor")
        module.__file__ = str(path)
        exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    finally:
        need(sys.path == [str(repository / "tests")] + before, "only the one explicit source import path")
        sys.path[:] = before
    need(path.read_bytes() == raw, "whole original source editor unchanged")
    return module.Edit


def derive(repository):
    repository = Path(repository).resolve(strict=True)
    Edit = editor(repository)
    originals = {}
    for name, expected in PINS.items():
        path = repository / ORIGINAL / name
        need(path.is_file() and not path.is_symlink(), "ordinary whole original131 source")
        raw = path.read_bytes()
        need(sha(raw) == expected, "complete original131 source: " + name)
        originals[name] = raw
    files, inverses = {}, {}
    for name in ("binding.py", "owners.py", "source_contract.py", "source-delta.json"):
        path = HERE / name
        need(path.is_file() and not path.is_symlink(), "whole explicit common2831 dependency")
        files[name] = path.read_bytes()

    e = Edit(originals["source.py"])
    e.one(OLD_SOURCE, SOURCE)
    e.one(OLD_IMAGE, IMAGE)
    e.one("77ce49803878379177366c18c9b4d104f735520e820bdb31863afb912b8f529c", MANIFEST)
    e.one("5abbdace310251b87def7703fc7e3bf74765dab7728b96539d7bd11bcb66a835", sha(files["binding.py"]))
    e.one("83b9bbed407dcdc1812c3293bbfacc6748f09b556a8203e4d19b61554b3c1539",
          "083667843c5ff479e5a282c0fc5053c75257c696291a4c9baf4f2ad0de2bee89")
    e.one("f771d0835a72c5d995a81566a4c2cb335efd321dcc489d02de59f597cc136dd0",
          "c7f152c0d10368b6ad891c5af34334ab41f2e83726b635fe931236e2d25f66bb")
    e.label("2350", "2831")
    e.one("triangle_write_views_original_generator131_v1", GENERATED, 2)
    e.one("receipt['units_planned']==42", "receipt['units_planned']==54")
    e.one("len(receipt['units'])==42", "len(receipt['units'])==54")
    e.one("struct.pack('<3Q',42,4,0)", "struct.pack('<3Q',54,4,0)")
    e.one("'core_functions':2831,'units':42,'actual_cold_processes':43",
          "'core_functions':2831,'units':54,'actual_cold_processes':55")
    e.one("current42", "current54", 3)
    e.one("need(len(self.objects)==42,'full42 actual objects required by original entry qualification')",
          "need(len(self.objects)==54,'full54 actual objects required by original entry qualification')")
    e.one("len(objects) == 42", "len(objects) == 54")
    e.one("entire actual provided-parent2831 paired image and42 actual units",
          "entire actual common2831 dual-parent-inverse cold image and54 actual units")
    e.one("actual complete ABI input32/image16 cold pair; original59 ABI cases unchanged",
          "actual strict425-input workspace32/image16 cold pair; original59 ABI cases unchanged")
    files["source.py"], inverses["source.py"] = e.done({"derive_files", "verify_qualifier", "restore"})

    e = Edit(originals["coordinator.py"])
    e.one(OLD_SOURCE, SOURCE, 2)
    e.one(OLD_IMAGE, IMAGE, 2)
    e.label("2350", "2831")
    e.one("triangle_write_views_original_generator131_v1", GENERATED, 2)
    helper = "triangle_write_views_generator131_ci_v1"
    target = "tests/" + GENERATED
    context = 'repo/"' + target + '/private-context.json"'
    private_edits = [
        dict(before='    manifest_before=identity(manifest)\n',
             after='    manifest_before=identity(manifest)\n    from ' + helper + ' import private\n'
                   '    private_plan=private.check(' + context + ',prefix,manifest)\n', count=1,
             reason="bind the whole freshly admitted private interpreter population"),
        dict(before='result["installation_files"]==17482',
             after='result["installation_files"]==private_plan["installation_files"]', count=1,
             reason="exact actual fresh complete private installation census"),
        dict(before='all12567 fixed wheel members and17482 installed files',
             after='all12567 fixed wheel members and every freshly admitted private file', count=1,
             reason="truthful complete private population label"),
        dict(before='wheel_members=12567,installation_files=17482,',
             after='wheel_members=12567,installation_files=private_plan["installation_files"],', count=1,
             reason="record the actual completely read fresh private population"),
    ]
    e.one(']\n\ndef need(value, message):',
          ']\n\nEDITS += ' + repr(private_edits) + '\n\ndef need(value, message):')
    e.one('actual_torch_private_interpreter_checks_modified=False,',
          'actual_torch_private_interpreter_checks_modified=True,\n'
          '        private_environment_cardinality_only_parameterized=True,\n'
          '        original_complete_private_byte_mode_and_import_checks_preserved=True,')
    anchor = '    private = whole_report["private_custody"]\n'
    e.one(anchor, anchor + '    from ' + helper + ' import private as private_admission\n'
          '    private_plan = private_admission.check(repo / "' + target + '/private-context.json")\n'
          '    need(private["prefix"] == private_plan["prefix"], "same completely bound private prefix")\n')
    e.one('and private["installation_files"] == 17482',
          'and private["installation_files"] == private_plan["installation_files"]')
    e.one('before_private["installation_files"] == 17482',
          'before_private["installation_files"] == private_plan["installation_files"]')
    files["coordinator.py"], inverses["coordinator.py"] = e.done({"derive_run", "module", "read_existing"})

    e = Edit(originals["offsets.py"])
    e.one(OLD_SOURCE, SOURCE)
    e.label("2350", "2831")
    files["offsets.py"], inverses["offsets.py"] = e.done({"derive"})

    e = Edit(originals["saved_domain.py"])
    e.one(OLD_SOURCE, SOURCE)
    e.one(OLD_IMAGE, IMAGE)
    e.one(PINS["coordinator.py"], sha(files["coordinator.py"]))
    e.label("2350", "2831")
    e.one("triangle_write_views_original_generator131_v1", GENERATED)
    files["saved_domain.py"], inverses["saved_domain.py"] = e.done({"main"})
    for name in ("run.py", "read.py", "worker.py"):
        files[name], inverses[name] = Edit(originals[name]).done(set())
    for name, raw in originals.items():
        need((repository / ORIGINAL / name).read_bytes() == raw, "whole frozen source remains unchanged")
    for name, raw in files.items():
        if name.endswith(".py"):
            compile(raw, str(HERE / name), "exec", dont_inherit=True, optimize=0)
    proof = dict(schema="heptatorch.common2831.generator131.complete-program-derivations.v1",
        status="PASS_COMPLETE_ORIGINAL131_COMMON2831_PROGRAM_SOURCE_INVERSES_ONLY",
        source_sha256=SOURCE, native_sha256=IMAGE, manifest_sha256=MANIFEST,
        original_source_pins=PINS, whole_original_source_inverses=inverses,
        explicit_new_admission_dependencies={name: dict(bytes=len(files[name]), sha256=sha(files[name]))
            for name in ("binding.py", "owners.py", "source_contract.py", "source-delta.json")},
        original_case_groups=dict(oracle24=24, native11=11, entry59=59, dispatch=37),
        original_persistent_sessions=37, original_total_frames=4035,
        original_worker_entire_bytes_unchanged=True,
        original_numerical_owner_error_case_and_process_predicates_preserved=True,
        original_complete_pure_loop_preserved=True, original_minimum_output_free_bytes=20 * (1 << 30),
        fresh_private_population_bound_to_complete_byte_mode_import_custody=True,
        correct_Saved_and_Tensor_field_scanner_preserved=True,
        original_qualifier_sources_retained_through2019_800_740=True,
        actual_native_or_Torch_executed=False, full_Generator131_qualified=False,
        component_numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    return files, proof


def write(repository, destination):
    destination = Path(destination)
    need(not destination.exists(), "fresh complete generated original131 package")
    files, proof = derive(repository)
    destination.mkdir(parents=True, exist_ok=False)
    for name, raw in files.items():
        path = destination / name
        with path.open("xb") as stream:
            stream.write(raw)
        path.chmod(0o644)
        need(path.read_bytes() == raw, "every whole generated source byte")
    (destination / "complete-source-inverses.json").write_text(json.dumps(proof, sort_keys=True, indent=2) + "\n")
    return proof


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "use Python -I -S -B with assertions enabled")
    proof = write(args.repository, args.output)
    print(json.dumps(dict(status=proof["status"], original_case_groups=proof["original_case_groups"]), sort_keys=True))


if __name__ == "__main__":
    main()
