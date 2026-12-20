"""Explicit source inverses for the original Generator gates and three new tools.

The existing application cold receipt and all original case comparisons stay
bound. Only the independently built tool bundle has a different identity.
"""
import ast
import hashlib
import json
from pathlib import Path

OLD_ENTROPY = "761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e"
COLD_LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"
ENTROPY = "02efd32107e97dd327af1e46a16f672adbe717ea81406cbfe6574adca62eae33"
OLD_RUNTIME = "0c5176e3aa968631ae592b887c5dc3cf1e8e3f48f73593f076e9d7965ffacfd7"
RUNTIME = "083667843c5ff479e5a282c0fc5053c75257c696291a4c9baf4f2ad0de2bee89"
OLD_LEGACY = "aae650e8822ef0b1e74d15108ad1d0f17ec791205ed5a158ec60b709f48f0e16"
LEGACY = "c7f152c0d10368b6ad891c5af34334ab41f2e83726b635fe931236e2d25f66bb"
READER_PATH = "tools/current_runtime/generator131_current3632_tools_v1/common.py"
READER_SHA = "5308515a6bd730ac4d3f583bbc7964abe03d22e4e48a32a7a55ac1367d666fd4"
SOURCE_PATH = "tools/current_runtime/generator131_current3632_tools_v1/source.py"
BASIS = "separate-tool-basis/"
PROOF = "separate-tool-source-inverse.json"
PORTABLE_CHANGED = ("admission.py", "processes.py", "test_entry.py", "adaptation.json")
REPOSITORY_CHANGED = ("tests/current_runtime_generator_fixtures.py",
                      "tests/current_runtime_generator131.py",
                      "tests/qualify_current_runtime.py")
OLD_TOOL_BLOCK = "    tool=args.tool_build.resolve(strict=True)\n    tool_raw=inputs.bind(tool/'build.json',args.expected_tool_build_sha256)\n    tools=json.loads(tool_raw)\n    need(tools['schema']=='heptatorch.generator-entropy-linker.tool-only-build.v1'\n         and tools['status']=='PASS_NATIVE_ENTROPY_LINKER_BUILD_ONLY'\n         and tools['all_inputs_unchanged'] is True and tools['entropy_linker_sha256']==LINKER\n         and tools['entropy_linker_source_sha256']==TOOL_SOURCE and tools['startup_prefix_sha256']==TOOL_PREFIX\n         and tools['compiler_executed'] is True and tools['tool_linker_executed'] is True\n         and tools['generator_session_linker_executed'] is False\n         and tools['old_generator_application_built'] is False\n         and tools['old_generator_application_executed'] is False and tools['torch_executed'] is False,\n         'actual tool-only entropy bootstrap required')\n    need(len(tools['processes'])==2 and tools['other41_linker_function_asts_unchanged'] is True,\n         'actual two-tool bootstrap and41 original authoring functions required')\n    for row in tools['processes']:\n        need(row['started'] is True and row['exit_code']==0 and row['stdout_EOF'] is True\n             and row['stderr_EOF'] is True and row['timed_out'] is False and row['stderr_bytes']==0,\n             'entropy tool process did not finish completely')\n        directory=Path(row['directory'])\n        for leaf,key in (('input.bin','input'),('stdout.bin','stdout'),('stderr.bin','stderr')):\n            value=inputs.bind(directory/leaf,row[key+'_sha256'])\n            need(len(value)==row[key+'_bytes'], 'entropy tool raw stream differs')\n    for name,row in tools['products'].items():\n        inputs.bind(tool/name,row['sha256']);need(record(tool/name)==row, 'entropy product bytes/mode')\n    for name,row in tools['inputs'].items():\n        inputs.bind(Path(name),row['sha256']);need(record(Path(name))==row, 'entropy source bytes/mode')\n    need(inputs.bind(tool/'generator-session-linker',LINKER)==inputs.bind(build/'toolchain/stack-linker-session',LINKER),\n         'current build must use the freshly reproduced fixed entropy tool')\n    stack=args.stack_build.resolve(strict=True)\n    for name,pin in [('stack-module-compiler',COMPILER),('stack-linker-runtime',RUNTIME_LINKER),\n                     ('stack-linker-session',OLD_LINKER)]:\n        inputs.bind(stack/'native'/name,pin)\n"

NEW_TOOL_BLOCK = "    tool=args.tool_build.resolve(strict=True)\n    tool_raw=inputs.bind(tool/'build.json',args.expected_tool_build_sha256)\n    tool_reader_path=args.repository/'tools/current_runtime/generator131_current3632_tools_v1/common.py'\n    tool_reader=loaded_module(tool_reader_path,\n        inputs.bind(tool_reader_path,'5308515a6bd730ac4d3f583bbc7964abe03d22e4e48a32a7a55ac1367d666fd4'),\n        'generator131_independent_three_tool_complete_reader')\n    tool_readback=tool_reader.readback(tool,args.expected_tool_build_sha256,inputs.bind)\n    need(tool_readback['status']=='PASS_ALL_SIX_ORIGINAL_NATIVE_TOOL_PROCESSES_AND_SOURCES'\n         and tool_readback['actual_native_processes']==6\n         and tool_readback['original_cold_build_modified'] is False\n         and tool_readback['original_entry_deadline_seconds']==30,\n         'complete independent original three-tool construction and source inverses')\n    stack=args.stack_build.resolve(strict=True)\n    need(stack==(tool/'stack-build').resolve(strict=True),\n         'stack tools must be the same completely read fresh tool bundle')\n    inputs.bind(tool/'generator-session-linker',LINKER)\n    for name,pin in [('stack-module-compiler',COMPILER),('stack-linker-runtime',RUNTIME_LINKER),\n                     ('stack-linker-session',OLD_LINKER),('stack-linker-entropy',LINKER)]:\n        inputs.bind(stack/'native'/name,pin)\n    history_path=args.repository/'tools/current_runtime/generator131_current3632_tools_v1/historical.py'\n    role_lock=json.loads(inputs.bind(history_path.with_name('tool-role-lock.json')))\n    history=loaded_module(history_path,inputs.bind(history_path,role_lock['historical_gate_sha256']),\n                          'complete_original_and_actual_generator_tool_profiles')\n    historical_tool_admission=history.admit(args.repository,candidate,build,\n        Path(role_lock['historical_tool_build']),Path(role_lock['historical_stack_build']),inputs)\n"

def need(ok, message):
    if not ok:
        raise ValueError("Generator three-tool source: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def identity(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def definitions(raw):
    return {node.name: ast.dump(node, include_attributes=False)
            for node in ast.parse(raw).body
            if isinstance(node, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef))}


def edits(raw, replacements, changed_definitions):
    current = raw.decode("utf-8")
    rows = []
    for label, before, after in replacements:
        need(before != after and current.count(before) == 1 and after not in current,
             "one whole original anchor: " + label)
        current = current.replace(before, after, 1)
        rows.append(dict(label=label, before=before, after=after, count=1))
    result = current.encode("utf-8")
    inverse = current
    for row in reversed(rows):
        need(inverse.count(row["after"]) == 1, "one complete inverse anchor: " + row["label"])
        inverse = inverse.replace(row["after"], row["before"], 1)
    need(inverse.encode() == raw, "whole original byte inverse")
    if changed_definitions is not None:
        old, new = definitions(raw), definitions(result)
        need(old.keys() == new.keys()
             and sorted(name for name in old if old[name] != new[name]) == sorted(changed_definitions),
             "only explicitly listed whole definitions changed")
    return result, dict(original=identity(raw), derived=identity(result),
        edits=rows, changed_definitions=changed_definitions, whole_file_inverse_exact=True)


def _tools_portable(files, modes, manifest):
    """Return a new complete portable package, retaining every predecessor byte."""
    need(__debug__, "all original assertions enabled")
    need(isinstance(files, dict) and isinstance(modes, dict) and set(files) == set(modes),
         "complete source and mode mappings")
    need(manifest["schema"] == "heptatorch.generator3632-original-qualification-source.v1"
         and manifest["original_cases_and_controls_unchanged"] is True,
         "explicit complete current3632 profile before separate tools")
    need(manifest["files"] == {name: dict(**identity(raw), mode=modes[name])
                              for name, raw in sorted(files.items())},
         "every complete predecessor source byte and mode")
    need(all(name in files for name in PORTABLE_CHANGED)
         and PROOF not in files and not any(name.startswith(BASIS) for name in files),
         "fresh complete tool overlay")
    result, result_modes = dict(files), dict(modes)
    ledger = {}

    def apply(name, replacements, changed):
        result[name], ledger[name] = edits(files[name], replacements, changed)

    apply("admission.py", [
        ("complete independent three-tool original reader", OLD_TOOL_BLOCK, NEW_TOOL_BLOCK),
        ("distinct immutable cold and newly executed entropy tool",
         "LINKER = '" + OLD_ENTROPY + "'",
         "COLD_LINKER = '" + COLD_LINKER + "'\nLINKER = '" + ENTROPY + "'"),
        ("new runtime tool full ELF identity", "RUNTIME_LINKER = '" + OLD_RUNTIME + "'",
         "RUNTIME_LINKER = '" + RUNTIME + "'"),
        ("new original-three-parameter tool full ELF identity", "OLD_LINKER = '" + OLD_LEGACY + "'",
         "OLD_LINKER = '" + LEGACY + "'"),
        ("original cold receipt remains bound to its original linker",
         "receipt['compiler_sha256']==COMPILER and receipt['linker_sha256']==LINKER",
         "receipt['compiler_sha256']==COMPILER and receipt['linker_sha256']==COLD_LINKER"),
        ("exact original image16 request and image bounds with all other limits retained",
         "and receipt['limits']==builder.LIMITS and receipt['all_inputs_unchanged'] is True",
         "and receipt['limits']==dict(builder.LIMITS,link_bytes=33554432,image_bytes=16777216)\n"
         "         and receipt['all_inputs_unchanged'] is True"),
        ("whole original image16 portable-builder derivation remains mandatory",
         "    need(receipt['module_dependencies']==summary['module_dependencies'], 'cold source dependency graph')",
         "    need(receipt['linker_image16_derivation']==json.loads(" + repr("{\"all_original_compiler_object_module_stack_abi_and_process_predicates_preserved\":true,\"complete_original_source_inverse\":true,\"derived_sha256\":\"f0511f74fb857c0485cd30de6a97bc0218629177191c5ea4cce324f864f5281e\",\"new_image_size_check_tightens_old_outer_input_size_check\":true,\"original_sha256\":\"1ddca6a1447ac514babbc6c5e0b990db27ea10d246cbdd4a7df1a1d229c5e30e\",\"schema\":\"heptatorch.linker-image16.portable-derivation.v1\",\"selected_image_bytes\":16777216,\"selected_linker_sha256\":\"63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68\",\"unchanged_input_bytes\":33554432,\"unchanged_stack_bytes\":8388608}") + "),\n"
         "         'complete original image16 portable-builder source derivation')\n"
         "    need(receipt['module_dependencies']==summary['module_dependencies'], 'cold source dependency graph')"),
        ("original cold toolchain remains unchanged",
         "inputs.bind(build/'toolchain/stack-linker-session',LINKER)",
         "inputs.bind(build/'toolchain/stack-linker-session',COLD_LINKER)"),
        ("preserve whole independent tool admission in the result",
         "'cold_build_sha256':sha(raw),'entropy_tool_build_sha256':sha(tool_raw),",
         "'cold_build_sha256':sha(raw),'entropy_tool_build_sha256':sha(tool_raw),\n"
         "            'separate_tool_admission':tool_readback,'historical_tool_admission':historical_tool_admission,"),
    ], ["admit"])
    apply("processes.py", [
        ("same fresh entropy tool used by actual original subprocesses",
         "self.tools[str((self.build/'toolchain/stack-linker-session').resolve())]=LINKER",
         "self.tools[str((Path(stack)/'native/stack-linker-entropy').resolve())]=LINKER"),
    ], ["ToolAudit"])
    apply("test_entry.py", [
        ("actual runtime probe linker identity", "RUNTIME_LINKER='" + OLD_RUNTIME + "'",
         "RUNTIME_LINKER='" + RUNTIME + "'"),
        ("actual original-three-parameter linker identity", "OLD_SESSION='" + OLD_LEGACY + "'",
         "OLD_SESSION='" + LEGACY + "'"),
        ("actual entropy tool path with unchanged original production image",
         "linker=build/'toolchain/stack-linker-session';image=build/'heptatorch'",
         "linker=stack/'native/stack-linker-entropy';image=build/'heptatorch'"),
        ("explicit new tool identity and unchanged cold image identity",
         "assert SHA(linker.read_bytes())==identity['linker_sha256'] and SHA(image.read_bytes())==identity['native_sha256']",
         "assert SHA(linker.read_bytes())=='" + ENTROPY + "' and SHA(image.read_bytes())==identity['native_sha256']"),
    ], ["main"])

    adaptation = json.loads(files["adaptation.json"])
    entry = adaptation["files"]["test_entry.py"]
    need(entry["derived_sha256"] == sha(files["test_entry.py"])
         and entry["whole_file_inverse_exact"] is True
         and entry["comparisons_expectations_or_case_bodies_changed"] is False,
         "entire original59 source inversion remains required")
    entry["changes"] += [{key: row[key] for key in ("before", "after")}
                        for row in ledger["test_entry.py"]["edits"]]
    entry["derived_sha256"] = sha(result["test_entry.py"])
    entry["separate_tool_identity_only"] = True
    new_adaptation = encoded(adaptation)
    result["adaptation.json"], ledger["adaptation.json"] = edits(files["adaptation.json"], [
        ("preserve original source inverses with appended explicit tool bindings",
         files["adaptation.json"].decode(), new_adaptation.decode()),
    ], None)

    # The executable package's existing package() reader replays the original
    # test_entry inverse itself. This also verifies the whole original94 source
    # proof here, before any native or independent Torch invocation.
    restored = result["test_entry.py"].decode()
    for row in reversed(entry["changes"]):
        need(restored.count(row["after"]) == 1, "original59 complete inverse anchor")
        restored = restored.replace(row["after"], row["before"], 1)
    need(sha(restored.encode()) == entry["original_sha256"]
         and restored.encode() == files["frozen/test_entry.py"],
         "entire frozen original59 source recovered")

    for name in PORTABLE_CHANGED:
        result[BASIS + name] = files[name]
        result_modes[BASIS + name] = modes[name]
    baseline = encoded(manifest)
    result[BASIS + "generated-package-manifest.json"] = baseline
    result_modes[BASIS + "generated-package-manifest.json"] = 0o644
    proof = dict(schema="heptatorch.generator131.independent-tools-source-inverse.v1",
        predecessor_generated_manifest=identity(baseline),
        changes=ledger, complete_original_files_retained=True,
        original_case_expectations_and_assertions_unchanged=True,
        original_cold_linker_sha256=COLD_LINKER, actual_new_entropy_linker_sha256=ENTROPY,
        actual_new_runtime_linker_sha256=RUNTIME, actual_new_legacy_linker_sha256=LEGACY,
        complete_tool_reader_sha256=READER_SHA, original_entry_deadline_seconds=30,
        native_or_torch_executed_by_source_adapter=False,
        old_runtime_qualification_transferred=False)
    result[PROOF], result_modes[PROOF] = encoded(proof), 0o644
    result_manifest = dict(manifest,
        separate_tools_source_inverse_sha256=sha(result[PROOF]),
        files={name: dict(**identity(raw), mode=result_modes[name])
               for name, raw in sorted(result.items())})
    need(set(result) - set(files) == {PROOF, BASIS + "generated-package-manifest.json"}
         | {BASIS + name for name in PORTABLE_CHANGED},
         "only explicitly labelled complete predecessor files and proof added")
    return result, result_modes, result_manifest


def _restore_tools_portable(files, modes, manifest):
    """Read the complete source overlay and independently regenerate every byte."""
    need(manifest["files"] == {name: dict(**identity(raw), mode=modes[name])
                              for name, raw in sorted(files.items())},
         "every complete overlaid source and mode")
    proof = json.loads(files[PROOF])
    need(sha(files[PROOF]) == manifest["separate_tools_source_inverse_sha256"]
         and set(proof["changes"]) == set(PORTABLE_CHANGED),
         "fixed complete overlay proof population")
    before_raw = files[BASIS + "generated-package-manifest.json"]
    need(identity(before_raw) == proof["predecessor_generated_manifest"],
         "whole predecessor generated manifest")
    original_manifest = json.loads(before_raw)
    original = {name: files[BASIS + name] if name in PORTABLE_CHANGED else files[name]
                for name in original_manifest["files"]}
    original_modes = {name: row["mode"] for name, row in original_manifest["files"].items()}
    for name, change in proof["changes"].items():
        need(identity(original[name]) == change["original"]
             and identity(files[name]) == change["derived"], "whole original and derived identities")
        inverse = files[name].decode()
        for row in reversed(change["edits"]):
            need(row["count"] == 1 and inverse.count(row["after"]) == 1,
                 "complete stored source inverse")
            inverse = inverse.replace(row["after"], row["before"], 1)
        need(inverse.encode() == original[name], "all predecessor source bytes restored")
    expected_files, expected_modes, expected_manifest = _tools_portable(original, original_modes, original_manifest)
    need((files, modes, manifest) == (expected_files, expected_modes, expected_manifest),
         "independent deterministic complete overlay reproduction")
    return original, original_modes, original_manifest


def repository_sources(sources, source_sha256):
    """Adapt only three already derived current3632 repository observer sources.

    The caller must append these explicit deltas to its complete source206
    inverse ledger before running original33, F64 or original35.
    """
    need(set(sources) == set(REPOSITORY_CHANGED), "exact three repository source inputs")
    source_raw = Path(__file__).resolve().read_bytes()
    need(sha(source_raw) == source_sha256, "complete executing source helper identity")
    output, proof = {}, {}
    fixture = "tests/current_runtime_generator_fixtures.py"
    need(b"heptatorch.generator3632-original-qualification-source.v1" in sources[fixture],
         "already admitted image16 profile source")
    original_return = "    return output, file_modes, manifest, original_proof\n"
    new_return = (
        "    import types\n"
        "    tool_source_path = Path(__file__).resolve().parents[1] / " + repr(SOURCE_PATH) + "\n"
        "    tool_source_raw = read(tool_source_path, " + repr(source_sha256) + ", inputs)\n"
        "    tool_source = types.ModuleType('generator131_explicit_separate_tool_source')\n"
        "    tool_source.__file__ = str(tool_source_path)\n"
        "    exec(compile(tool_source_raw, str(tool_source_path), 'exec', dont_inherit=True, optimize=0), tool_source.__dict__)\n"
        "    output, file_modes, manifest = tool_source.portable(output, file_modes, manifest, bind=lambda path, expected: read(path, expected, inputs))\n"
        + original_return)
    output[fixture], proof[fixture] = edits(sources[fixture], [
        ("derive the complete separate-tool package after the original complete profile",
         original_return, new_return)
    ], ["successor_qualifier"])
    reader = "tests/current_runtime_generator131.py"
    output[reader], proof[reader] = edits(sources[reader], [
        ("bind original131 complete process inventory to actual independent entropy tool",
         "tools[str((build / 'toolchain/stack-linker-session').resolve())] = admission.LINKER",
         "tools[str((stack_build / 'native/stack-linker-entropy').resolve())] = admission.LINKER")
    ], ["verify_current_object_links"])
    qualification = "tests/qualify_current_runtime.py"
    output[qualification], proof[qualification] = edits(sources[qualification], [
        ("the original35 tool input uses new entropy ELF; original cold binding is separate",
         'LINKER = "' + OLD_ENTROPY + '"', 'LINKER = "' + ENTROPY + '"')
    ], [])
    return output, dict(schema="heptatorch.generator131.separate-tool-repository-source-inverse.v1",
        files=proof, helper_sha256=source_sha256, complete_tool_reader_sha256=READER_SHA,
        every_original_case_control_and_comparison_preserved=True,
        original_cold_source_and_image_unchanged=True,
        native_or_torch_executed=False, numerical_qualification_transferred=False)


PROCESS_HELPERS = {
    "process_births.py": {
        "bytes": 3920,
        "sha256": "1ee2500fff0c8071bd5ddfdf89d5f95ebbcd56b123aefcc33e07d0e8085f7185"
    },
    "process_population.py": {
        "bytes": 31857,
        "sha256": "b7ae622945b89aa3b57d201c21e6264e97a2f5caffcb0da052b645c1d43de614"
    }
}

PROCESS_BASIS = "independent-process-basis/"
PROCESS_PROOF = "independent-process-source-inverse.json"

def _process_portable(files, modes, manifest, helpers):
    need(set(helpers) == set(PROCESS_HELPERS)
         and all(identity(raw) == PROCESS_HELPERS[name] for name, raw in helpers.items()),
         "every complete fixed independent population helper")
    need(not any(name in files for name in PROCESS_HELPERS) and PROCESS_PROOF not in files
         and not any(name.startswith(PROCESS_BASIS) for name in files), "fresh independent-process overlay")
    result, result_modes = dict(files), dict(modes)
    before = "if __name__=='__main__':\n    raise SystemExit(main())"
    after = ("if __name__=='__main__':\n"
             "    import process_population as _independent_process_population\n"
             "    raise SystemExit(_independent_process_population.main(sys.modules[__name__]))")
    result["run.py"], edit = edits(files["run.py"],
        [("observe every original Popen around unchanged original main", before, after)], [])
    result[PROCESS_BASIS + "run.py"] = files["run.py"]
    result_modes[PROCESS_BASIS + "run.py"] = modes["run.py"]
    baseline = encoded(manifest)
    result[PROCESS_BASIS + "package-manifest.json"] = baseline
    result_modes[PROCESS_BASIS + "package-manifest.json"] = 0o644
    for name, raw in helpers.items():
        result[name], result_modes[name] = raw, 0o644
    proof = dict(schema="heptatorch.generator131.independent-population-source-inverse.v1",
        predecessor_manifest=identity(baseline), run_entry=edit, helper_files=PROCESS_HELPERS,
        all_original_function_definitions_unchanged=True, original_case_comparisons_unchanged=True,
        original_deadline_seconds=30, original_reference_subprocess_run_unchanged=True,
        independent_birth_identity_source="live original Popen /proc stat and complete executable",
        observer_trace_used_for_expected_population=False, native_or_Torch_executed=False)
    result[PROCESS_PROOF], result_modes[PROCESS_PROOF] = encoded(proof), 0o644
    result_manifest = dict(manifest, independent_process_source_inverse_sha256=sha(result[PROCESS_PROOF]),
        files={name: dict(**identity(raw), mode=result_modes[name]) for name, raw in sorted(result.items())})
    need(set(result) - set(files) == set(PROCESS_HELPERS)
         | {PROCESS_PROOF, PROCESS_BASIS + "run.py", PROCESS_BASIS + "package-manifest.json"},
         "only explicit complete predecessor, helper and proof additions")
    return result, result_modes, result_manifest

def portable(files, modes, manifest, bind=None):
    """Keep all original functions, independently observe every native launch."""
    files, modes, manifest = _tools_portable(files, modes, manifest)
    helpers = {}
    for name, pin in PROCESS_HELPERS.items():
        path = Path(__file__).resolve().with_name(name)
        raw = path.read_bytes() if bind is None else bind(path, pin["sha256"])
        need(identity(raw) == pin, "whole independently pinned capture helper")
        helpers[name] = raw
    return _process_portable(files, modes, manifest, helpers)

def restore_portable(files, modes, manifest):
    """Invert both layers and regenerate the full source population exactly."""
    need(manifest["files"] == {name: dict(**identity(raw), mode=modes[name])
                              for name, raw in sorted(files.items())}, "whole final package source population")
    proof = json.loads(files[PROCESS_PROOF])
    need(sha(files[PROCESS_PROOF]) == manifest["independent_process_source_inverse_sha256"]
         and proof["helper_files"] == PROCESS_HELPERS, "complete process proof and fixed helper population")
    baseline = files[PROCESS_BASIS + "package-manifest.json"]
    need(identity(baseline) == proof["predecessor_manifest"], "whole predecessor tool package manifest")
    predecessor = json.loads(baseline)
    original = {name: files[PROCESS_BASIS + "run.py"] if name == "run.py" else files[name]
                for name in predecessor["files"]}
    original_modes = {name: pin["mode"] for name, pin in predecessor["files"].items()}
    edit = proof["run_entry"]
    need(identity(original["run.py"]) == edit["original"]
         and identity(files["run.py"]) == edit["derived"] and edit["changed_definitions"] == [],
         "all original run function definitions preserved")
    restored = files["run.py"].decode()
    for row in reversed(edit["edits"]):
        need(row["count"] == 1 and restored.count(row["after"]) == 1, "one full original entry inverse")
        restored = restored.replace(row["after"], row["before"], 1)
    need(restored.encode() == original["run.py"], "entire predecessor original runner recovered")
    regenerated = _process_portable(original, original_modes, predecessor,
                                   {name: files[name] for name in PROCESS_HELPERS})
    need((files, modes, manifest) == regenerated, "complete deterministic process overlay reproduction")
    return _restore_tools_portable(original, original_modes, predecessor)
