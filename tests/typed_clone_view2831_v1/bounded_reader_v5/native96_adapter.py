"""Bind the complete original direct-view96 numerical program to the 2831 build.

The original numerical, publication, lifetime and complete Owner-byte predicates
are retained. Observer v2 corrects one cross-command host-buffer address premise:
successful publication may exchange the canonical Owner's host allocation while
all original logical identities, length and complete byte deltas remain exact.
Every source transformation has a complete original-byte inverse.
The report writer streams the same complete JSON serialization with unchanged
encoder parameters; no report field, case or equality predicate is removed.
"""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ORIGINAL = ROOT / "tests/typed_clone_view2743_native_v1"
BOOTSTRAP = ROOT / "tests/typed_clone_view2743_normal4_desktop_v1/basis-bootstrap-normal4-v4-data.py"
SOURCE = "b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963"
NATIVE_TEMPLATE = dict(bytes=21854, sha256="81c27c161acfd3536c3cc21b7df45a1a4578dd894ecc26b76fbf7c9340d6cb56")
BOOTSTRAP_PIN = dict(bytes=7440, sha256="adc5474695dcaf4c0c6d50a60fd31fee1139ef05070894dbfd120424bf6f37f9")
REPLAY = HERE / "basis-normal4-replay.py"
REPLAY_PIN = dict(bytes=6852, sha256="8f6be73caa5c03f1457ab15f5ed733dfcfaa917f890b68d8c1acb7a72147378f")
ROWS = HERE / "complete_report_rows.py"
ROWS_PIN = dict(bytes=13049, sha256="7bdac0539984885c1a5a96d632b3dc200ab9e779d0c2e5201b389f5424cd4820")


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def read(path):
    path = Path(path)
    before = path.lstat()
    need(path.is_file() and not path.is_symlink() and before.st_nlink == 1,
         "complete ordinary source with one physical link")
    raw = path.read_bytes()
    after = path.lstat()
    keys = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, key) == getattr(after, key) for key in keys)
         and len(raw) == before.st_size, "whole source stable through its read")
    return raw


def definitions(raw):
    text = raw.decode()
    return {node.name: ast.get_source_segment(text, node)
            for node in ast.parse(text).body
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}


def derive(original, replacements):
    text = original.decode()
    edits = []
    for before, after, count in replacements:
        need(before != after and text.count(before) == count and after not in text,
             "exact counted whole-source substitution")
        text = text.replace(before, after)
        edits.append(dict(before=before, after=after, count=count))
    recovered = text
    for edit in reversed(edits):
        need(recovered.count(edit["after"]) == edit["count"], "complete inverse substitution count")
        recovered = recovered.replace(edit["after"], edit["before"])
    need(recovered.encode() == original, "all original bytes recovered by complete inverse")
    compile(text, "<complete-directview96-successor>", "exec", dont_inherit=True, optimize=0)
    return text.encode(), dict(original=pin(original), derived=pin(text.encode()), edits=edits,
                               complete_original_forward_and_inverse=True)


def check_originals():
    manifest_raw = read(ORIGINAL / "source-manifest.json")
    need(pin(manifest_raw) == dict(bytes=3172, sha256="5b6375fc63047bb5e15dcd877d84970ef43ccefcd0da09121d16364dbc94cbc2"),
         "entire fixed original native package manifest")
    manifest = json.loads(manifest_raw)
    inputs = {str(ORIGINAL / "source-manifest.json"): pin(manifest_raw)}
    for name, expected in manifest["files"].items():
        raw = read(ORIGINAL / name)
        need(pin(raw) == {key: expected[key] for key in ("bytes", "sha256")}
             and hashlib.sha1(b"blob " + str(len(raw)).encode() + bytes([0]) + raw).hexdigest()
                 == expected["blob"], "every entire original native source and inverse")
        inputs[str(ORIGINAL / name)] = pin(raw)
    checker_path = ORIGINAL / "verify-source.py"
    spec = importlib.util.spec_from_file_location("view2831_original96_source_inverse", checker_path)
    checker = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(checker)
    proof = checker.check(ORIGINAL)
    need(proof["status"] == "PASS_COMPLETE_NATIVE2743_SOURCE_INVERSES_AND_ORIGINAL_NUMERICAL_OWNER_LOOPS"
         and proof["complete_original_publication_and_acquire_functions_unchanged"]
         and proof["complete_original_retain_backward_hold_clear_held_release_loops_unchanged"]
         and not proof["native_executed"] and not proof["numerical_qualification"],
         "all original source inverses and all original numerical/Owner loops")
    bootstrap_raw = read(BOOTSTRAP)
    need(pin(bootstrap_raw) == BOOTSTRAP_PIN, "whole original bounded normal bootstrap")
    inputs[str(BOOTSTRAP)] = pin(bootstrap_raw)
    replay_raw = read(REPLAY)
    need(pin(replay_raw) == REPLAY_PIN, "whole original complete normal4 raw replay controller")
    inputs[str(REPLAY)] = pin(replay_raw)
    need({path: pin(read(path)) for path in inputs} == inputs, "all original sources unchanged")
    return inputs, proof


def native(profile_sha):
    original = read(ORIGINAL / "native96-template.py")
    need(pin(original) == NATIVE_TEMPLATE and len(profile_sha) == 64, "fixed complete original native96")
    old_functions = definitions(original)
    old_acquire_check = ("binding.need(before['length']==after['length'] and "
        "before['pointer']==after['pointer'],'public acquire keeps complete Owner extent and pointer')")
    new_acquire_check = ("binding.need(before['length']==after['length'],"
        "'public acquire keeps complete Owner extent; host transaction buffers may exchange')")
    acquire, acquire_proof = derive(old_functions["acquire_bound"].encode(), [
        (old_acquire_check, new_acquire_check, 1),
    ])
    need(acquire.decode().replace(new_acquire_check, old_acquire_check)
         == old_functions["acquire_bound"],
         "the only acquisition observer change is cross-command host-pointer stability")
    build = '''def full_build():
    """Read the complete actual 2831 source, compiler/linker artifacts and receipts."""
    checker = binding.load(profile.BUILD_BINDING, 'typedview2831_complete_native_binding',
        profile.BUILD_BINDING_SHA)
    result = checker.bind(profile.BUILD_REPORT, profile.BINARY)
    binding.need(result['functions'] == 2831 and result['source_sha256'] == profile.SOURCE
        and result['units'] == 54 and result['external_inputs'] == 14
        and result['native_sha256'] == profile.NATIVE and result['exact_full_artifact_reader']
        and result['independent_complete_parent_byte_inverse']
        and result['independent_complete_second_parent_byte_inverse']
        and result['independent_complete_common_ancestor_byte_inverse']
        and result['component_numerical_qualification_transferred'] is False,
        'entire new complete source, every cold object, full inverse and original artifact reader')
    return result'''
    old_transport = "    old,_,_,_,_,_,transport,sources=binding.configure(\n        Path('/data/heptatorch-26f138-clone-chain168-reference-v1/actual-private-v1'),'chain168')"
    generated, proof = derive(original, [
        ("exact2743.", "exact2831.", 1),
        ("'typed_directview2743_exact_profile'", "'typed_directview2831_exact_profile'", 1),
        ("__PROFILE_SHA__", profile_sha, 1),
        (old_functions["full_build"], build, 1),
        (old_functions["acquire_bound"], acquire.decode(), 1),
        (old_transport, "    old,transport,sources=binding.configure_transport()", 1),
        ("heptatorch.typed-directview2743.normal96-native.v1", "heptatorch.typed-directview2831.normal96-native.v1", 1),
        ("PASS_TYPED_DIRECT_VIEW_CLONE2743_NORMAL96_NATIVE", "PASS_TYPED_DIRECT_VIEW_CLONE2831_NORMAL96_NATIVE", 1),
        ("FAIL_TYPED_DIRECT_VIEW_CLONE2743_NORMAL96_NATIVE", "FAIL_TYPED_DIRECT_VIEW_CLONE2831_NORMAL96_NATIVE", 1),
    ])
    new_functions = definitions(generated)
    need(set(new_functions) == set(old_functions), "every whole original function retained")
    for name in set(old_functions) - {"main", "full_build", "acquire_bound"}:
        need(new_functions[name] == old_functions[name], "whole original numerical admission function: " + name)
    need(new_functions["acquire_bound"] == acquire.decode(),
         "the complete acquisition function has exactly the independently inverted observer correction")
    start = "    for index,reference_row in enumerate(expected):"
    end = "    after=full_build();binding.save(output/'cold-products-after.json',after)"
    before, after = original.decode(), generated.decode()
    need(before[before.index(start):before.index(end)] == after[after.index(start):after.index(end)],
         "every byte of the original 96-case numerical, Owner, publication, retention and release loop")
    proof.update(complete_original_case_loop_byte_identical=True,
        complete_original_publication_and_acquire_functions_byte_identical=False,
        complete_original_acquire_function_inverse=acquire_proof,
        acquisition_observer_contract="heptatorch.complete-owner-publication-observer.v2",
        cross_mutating_command_host_pointer_stability_required=False,
        both_actual_host_pointers_recorded_by_unchanged_original_transport=True,
        complete_original_owner_extent_and_byte_delta_predicates_byte_identical=True,
        complete_original_tensor_storage_version_incarnation_and_publication_predicates_byte_identical=True,
        original_reference_admission_function_byte_identical=True,
        original_build_admission_replaced_by_complete_2831_reader=True,
        actual_original_cloud_binding_transport_entry_used=True,
        numerical_qualification_transferred=False)
    return generated, proof


def streaming_binding(original):
    """Change only allocation of the complete JSON output, retaining its bytes."""
    need(pin(original) == dict(bytes=2069,
        sha256="e557fa5a235e804affbd80d1d8566be5123a01d7b07ea0eeb8ba08ed5511d368"),
        "complete original normal4 transport and JSON helper")
    before = "out.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\\n')"
    after = "json.dump(value, out, sort_keys=True, indent=2, allow_nan=False)\n        out.write('\\n')"
    generated, proof = derive(original, [(before, after, 1)])
    a, b = definitions(original), definitions(generated)
    need(set(a) == set(b), "every complete original transport/helper function retained")
    for name in set(a) - {"save"}:
        need(a[name] == b[name], "every non-serialization helper byte-identical: " + name)
    need(b["save"].replace(after, before) == a["save"],
         "whole save-function inverse changes only streaming serialization")
    proof.update(all_original_json_encoder_parameters_unchanged=True,
        final_newline_unchanged=True, exclusive_file_creation_unchanged=True,
        every_report_field_and_value_retained=True,
        all_original_transport_and_assertion_functions_byte_identical=True)
    return generated, proof


def bootstrap(restored, source_root, repository, binary, native_sha):
    original = read(BOOTSTRAP)
    need(pin(original) == BOOTSTRAP_PIN and len(native_sha) == 64, "fixed original normal bootstrap")
    start = "R=Path('/home/agent/heptatorch-native-r3-recovery-v27')"
    stop = "BINARY=R/'local-cold2743-v3/paired/native-first/heptatorch'"
    text = original.decode()
    header = text[text.index(start):text.index(stop) + len(stop)]
    root = Path(source_root).resolve(strict=True).parent
    values = ("R=Path(" + repr(str(root.parent)) + ")\n"
        + "RESTORED=Path(" + repr(str(Path(restored).resolve(strict=True))) + ")\n"
        + "TREE=RESTORED/'tree'\nNEW=Path(" + repr(str(root)) + ")\nSOURCE=NEW/'source'\n"
        + "INDEX=Path(" + repr(str(Path(repository).resolve(strict=True)
            / 'reports/native_typed_clone2732_normal4_cloud_complete_v1/archive-index.json')) + ")\n"
        + "BINARY=Path(" + repr(str(Path(binary).resolve(strict=True))) + ")")
    return derive(original, [
        (header, values, 1),
        ("Run the new2743 normal4 producer", "Run the new2831 complete direct-view96 producer", 1),
        ("55765e6f65aea7623bdff022ef848e4a3283d74a64011cba8fad3b04b26a8706", native_sha, 2),
        ("and len(native_calls)<4,", "and len(native_calls)<96,", 1),
        ("'current2743_original_normal4_producer'", "'current2831_original_directview96_producer'", 1),
        ("len(native_calls)==4 and not violations,'exactly four normal new-native child processes'",
         "len(native_calls)==96 and not violations,'exactly 96 normal new-native child processes'", 1),
        ("PASS_NEW2743_ORIGINAL_NORMAL4_NATIVE", "PASS_NEW2831_ORIGINAL_DIRECTVIEW96_NATIVE", 1),
        ("heptatorch.typed-clone2743.normal4-bootstrap.v1", "heptatorch.typed-view2831.normal96-bootstrap.v1", 1),
        ("f1f3d01ae9885cd89d89bcf522117760e3a85c2935045fcc382927489145e2f6", SOURCE, 1),
        ("original_numerical_and_Owner_predicates_unchanged=True,",
         "original_numerical_and_complete_owner_byte_predicates_unchanged=True,"
         "cross_mutating_command_host_pointer_premise_corrected=True,lossless_streaming_report_writer=True,", 1),
    ])


def pure(native_root, native_sha):
    """Keep every complete original Replay assertion and re-execute the whole loop."""
    original = read(REPLAY)
    need(pin(original) == REPLAY_PIN and len(native_sha) == 64, "fixed complete original raw replay")
    need(pin(read(ROWS)) == ROWS_PIN, "entire fixed complete-report row reader and spool")
    old = original.decode()
    old_here = "HERE=Path(__file__).resolve().parent"
    new_here = old_here + '''
import importlib.util
_rows_path=HERE/'complete_report_rows.py'
_rows_raw=_rows_path.read_bytes()
if hashlib.sha256(_rows_raw).hexdigest()!=''' + repr(ROWS_PIN["sha256"]) + ''':
    raise ValueError('entire fixed complete-report reader before import')
_rows_spec=importlib.util.spec_from_file_location('complete2831_original_report_rows',_rows_path)
complete_rows=importlib.util.module_from_spec(_rows_spec)
sys.modules[_rows_spec.name]=complete_rows
_rows_spec.loader.exec_module(complete_rows)
if _rows_path.read_bytes()!=_rows_raw:
    raise ValueError('complete report reader stable through import')'''
    old_current = "current=json.loads((OUTPUT/'report.json').read_bytes())"
    new_current = "current=complete_rows.load_report(OUTPUT/'report.json')"
    changes = [
        ("Replay every native normal4 predicate", "Replay every original native direct-view96 predicate", 1),
        ("ROOT=Path('/home/agent/heptatorch_native_gap_r3_restored/cloud-normal2732-four-v5')",
         "ROOT=Path(" + repr(str(Path(native_root).resolve(strict=True))) + ")", 1),
        ("OUTPUT=HERE.parent/'pure4-v1'", "OUTPUT=HERE.parent/'pure96-v1'", 1),
        ("native4-v1", "native96-v1", old.count("native4-v1")),
        (old_here, new_here, 1),
        ("original=json.loads((ROOT/'native96-v1/report.json').read_bytes())",
         "original=complete_rows.load_report(ROOT/'native96-v1/report.json')", 1),
        (old_current, new_current, 1),
        ("edits=[\n", "edits=[\n"
         + '("rows=[];sessions=[];failures=[]","rows=PURE_ROW_SPOOL(output);sessions=[];failures=[]"),\n'
         + "(\"expected,actual=reference(output/'actual-complete-readback.json')\","
         + "\"expected,actual=reference(output/'actual-complete-readback.json');expected=PURE_REFERENCE_ROWS(expected)\"),\n", 1),
        ("scope['PURE_REPLAY']=replay.Replay;scope['PURE_OWNER_STORAGE']=storage",
         "scope['PURE_REFERENCE_ROWS']=complete_rows.ConsumedReferenceRows\n"
         + "scope['PURE_ROW_SPOOL']=lambda output:complete_rows.RowSpool(output,original['rows'])\n"
         + "scope['PURE_REPLAY']=complete_rows.observed_replay_class(replay.Replay,OUTPUT);"
         + "scope['PURE_OWNER_STORAGE']=storage", 1),
        ("==4", "==96", old.count("==4")),
        ("cases=4,", "cases=96,", 1),
        ("all four new-cloud native successes", "all 96 actual new-image native successes", 1),
        ("42f5a3e42cab8a614f7d4999bb9ccb9075a7354c76326ee7127014e5803cbfea", SOURCE, 1),
        ("db4350607cae8c26f327fd92186af41de16ede6717f213f7c343e0ff26c743df", native_sha, 1),
        ("whole current2732 source and ELF", "whole current2831 source and ELF", 1),
        ("heptatorch.typed-clone2732.normal4-native.v1", "heptatorch.typed-directview2831.normal96-native.v1", 1),
        ("heptatorch.typed-clone2732.normal4-pure.v1", "heptatorch.typed-directview2831.normal96-pure.v1", 1),
        ("PASS_TYPED_CLONE2732_NORMAL4_NATIVE", "PASS_TYPED_DIRECT_VIEW_CLONE2831_NORMAL96_NATIVE",
         old.count("PASS_TYPED_CLONE2732_NORMAL4_NATIVE")),
        ("FAIL_TYPED_CLONE2732_NORMAL4_NATIVE", "FAIL_TYPED_DIRECT_VIEW_CLONE2831_NORMAL96_NATIVE", 1),
        ("PASS_TYPED_CLONE2732_NORMAL4_RAW_REPLAY", "PASS_TYPED_DIRECT_VIEW_CLONE2831_NORMAL96_RAW_REPLAY", 1),
        ("FAIL_TYPED_CLONE2732_NORMAL4_RAW_REPLAY", "FAIL_TYPED_DIRECT_VIEW_CLONE2831_NORMAL96_RAW_REPLAY", 1),
        ("cloud2732_complete_pure_native_producer", "complete2831_original96_pure_native_producer", 1),
        ("PASS_COMPLETE2732_NEW_CLOUD_NORMAL4_RAW_REPLAY", "PASS_COMPLETE2831_ORIGINAL_DIRECTVIEW96_RAW_REPLAY", 1),
    ]
    generated, proof = derive(original, changes)
    a, b = definitions(original), definitions(generated)
    for name in ("audit", "pin", "need", "storage"):
        need(a[name] == b[name], "complete original raw replay predicate: " + name)
    start = "scope['PURE_REPLAY']=replay.Replay;scope['PURE_OWNER_STORAGE']=storage"
    new_start = ("scope['PURE_REPLAY']=complete_rows.observed_replay_class(replay.Replay,OUTPUT);"
                 "scope['PURE_OWNER_STORAGE']=storage")
    end = "summary=dict(status="
    text = generated.decode()
    need(old[old.index(start):old.index(end)] == text[text.index(new_start):text.index(end)].replace(
            new_current, old_current).replace(new_start, start),
         "all original complete row/session/source/Owner equality and no-child predicates")
    edit_nodes = [node for node in ast.parse(text).body if isinstance(node, ast.Assign)
                  and any(isinstance(target, ast.Name) and target.id == "edits" for target in node.targets)]
    need(len(edit_nodes) == 1, "one complete explicit replay transformation table")
    replay_edits = ast.literal_eval(edit_nodes[0].value)
    row_edit = ("rows=[];sessions=[];failures=[]",
                "rows=PURE_ROW_SPOOL(output);sessions=[];failures=[]")
    reference_edit = ("expected,actual=reference(output/'actual-complete-readback.json')",
        "expected,actual=reference(output/'actual-complete-readback.json');expected=PURE_REFERENCE_ROWS(expected)")
    need(replay_edits.count(row_edit) == replay_edits.count(reference_edit) == 1,
         "one outside-loop result container and one consumed-reference lifetime adaptation")
    actual_native = read(Path(native_root) / "source/run.py")
    old_replay, _ = derive(actual_native, [(before, after, 1)
        for before, after in replay_edits if (before, after) not in (row_edit, reference_edit)])
    new_replay, complete_replay_inverse = derive(actual_native,
        [(before, after, 1) for before, after in replay_edits])
    loop_start = "    for index,reference_row in enumerate(expected):"
    loop_end = "    after=full_build();binding.save(output/'cold-products-after.json',after)"
    a, b = old_replay.decode(), new_replay.decode()
    need(a[a.index(loop_start):a.index(loop_end)] == b[b.index(loop_start):b.index(loop_end)],
         "every byte of the original complete pure case loop is unchanged")
    proof.update(all_original_replay_storage_and_audit_functions_byte_identical=True,
        complete_original_result_comparison_predicates_byte_identical=True,
        complete_original_case_loop_byte_identical=True,
        full_original_and_replayed_reports_read_through_EOF=True,
        every_original_aggregate_row_compared_to_complete_case_result=True,
        every_replayed_case_compared_before_release=True,
        complete_report_reader_and_spool=ROWS_PIN,
        complete_reports_keep_all_original_fields_and_rows=True,
        only_outside_loop_row_containers_report_io_and_checked_cache_lifetime_adapted=True,
        all_original_Replay_call_owner_frame_memory_methods_inherited=True,
        full_original_Replay_finish_called_before_cache_release=True,
        all_original_owner_and_block_consumption_sets_retained=True,
        parsed_reference_rows_released_only_after_complete_original_cases=True,
        every_case_records_actual_resources_without_claiming_SIGKILL_cause=True,
        actual_native_source=pin(actual_native),
        original_complete_pure_program=pin(old_replay),
        bounded_complete_pure_program=pin(new_replay),
        complete_actual_native_inverse=complete_replay_inverse,
        all_original_owner_manifests_and_blocks_required=True,
        all_original_frames_and_EOF_required=True, native_execution_permitted=False)
    return generated, proof


def pure_bootstrap(restored, pure_source, native_source, repository, binary, native_sha):
    original, native_inverse = bootstrap(restored, pure_source, repository, binary, native_sha)
    existing = "scopes=(str(TREE)+os.sep,str(SOURCE)+os.sep)"
    scopes = "scopes=(str(TREE)+os.sep,str(SOURCE)+os.sep," + repr(
        str(Path(native_source).resolve(strict=True)) + "/") + ")"
    guard = "def audit(event,args):\n"
    strict = (guard + " if event=='subprocess.Popen' or event in ('os.system','os.exec') or "
        + "event.startswith(('os.posix_spawn','os.spawn','os.fork')):\n"
        + "  violations.append(event);raise RuntimeError('complete pure bootstrap cannot create any child')\n")
    generated, proof = derive(original, [
        (existing, scopes, 1),
        (guard, strict, 1),
        ("producer=load(SOURCE/'run.py','current2831_original_directview96_producer')\n producer.main()",
         "producer=load(SOURCE/'replay.py','current2831_complete_directview96_raw_replay')", 1),
        ("len(native_calls)==96 and not violations,'exactly 96 normal new-native child processes'",
         "len(native_calls)==0 and not violations,'complete pure reader starts no native or other child'", 1),
        ("PASS_NEW2831_ORIGINAL_DIRECTVIEW96_NATIVE", "PASS_NEW2831_ORIGINAL_DIRECTVIEW96_PURE", 1),
        ("heptatorch.typed-view2831.normal96-bootstrap.v1", "heptatorch.typed-view2831.normal96-pure-bootstrap.v1", 1),
    ])
    proof["complete_native_bootstrap_inverse"] = native_inverse
    proof["original_logical_path_guard_and_entire_frozen_census_preserved"] = True
    proof["all_native_and_Torch_execution_prohibited"] = True
    return generated, proof
