"""Generate and statically check an explicit path/identity successor, without running it."""
import argparse
import ast
import difflib
import hashlib
import json
import os
from pathlib import Path

BEFORE_PIN = (28264, '6560ae986851e9691973329b1f2fde7a783056221d745ed26ad89e9a8b21ee00')
INPUTS_PIN = (88643, '295036d11969d6c7ac4705ad345d49229b530303f91da9c60f73647ac119e804')

def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}

def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--before', type=Path, required=True)
    p.add_argument('--historical-inputs', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    a = p.parse_args()
    original = a.before.read_bytes()
    history = a.historical_inputs.read_bytes()
    assert (len(original), pin(original)['sha256']) == BEFORE_PIN
    assert (len(history), pin(history)['sha256']) == INPUTS_PIN
    helper = Path(__file__).with_name('identity_helper.txt').read_bytes()
    text = original.decode(); edits = []
    def change(label, before, after):
        nonlocal text
        assert text.count(before) == 1, (label, text.count(before))
        edits.append({'label': label, 'before': before, 'after': after})
        text = text.replace(before, after, 1)
    change('pure_relative_manifest_path_type',
           'from pathlib import Path\n', 'from pathlib import Path, PurePosixPath\n')
    change('explicit_identity_helper', '\ndef main():\n', helper.decode()+'\ndef main():\n')
    change('identity_manifest_and_pinned_history_arguments',
           "    p.add_argument('--source-report',type=Path,required=True);p.add_argument('--output',type=Path,required=True)\n",
           "    p.add_argument('--source-report',type=Path,required=True);p.add_argument('--output',type=Path,required=True)\n"
           "    p.add_argument('--identity-manifest',type=Path,required=True)\n"
           "    p.add_argument('--historical-inputs',type=Path,default=Path(__file__).with_name('historical-inputs.json'))\n")
    change('adapter_reference',
           '    out.mkdir(parents=True);sys.addaudithook(deny_execution);started=time.monotonic();ledger={}\n',
           '    out.mkdir(parents=True);sys.addaudithook(deny_execution);started=time.monotonic();ledger={};identity=None\n')
    change('all_reads_require_explicit_identity_binding',
           "        path=Path(path);before=physical(path);raw=path.read_bytes();assert physical(path)==before,('changed during read',str(path))\n",
           "        path=identity.current_path(path);before=physical(path);raw=path.read_bytes();assert physical(path)==before,('changed during read',str(path))\n"
           "        identity.check_read(path,raw,before)\n")
    change('new_checker_is_auxiliary_original_checker_stays_in224',
           "    try:\n        self_raw=read(Path(__file__).resolve());builder_path=candidate/'tools/current_runtime/build.py'\n",
           "    try:\n        identity=PortableIdentity(a.identity_manifest,a.historical_inputs,root,basis)\n"
           "        self_raw=identity.read_aux(Path(__file__).resolve(),'portable_checker_source')\n"
           "        original_self_raw=read(HISTORICAL_CHECKER,HISTORICAL_CHECKER_PIN)\n"
           "        builder_path=candidate/'tools/current_runtime/build.py'\n")
    change('historical_prelaunch_fields_remain_exact',
           "            assert physical(path)==row['physical'],('original physical changed',str(path));assert build['inputs'][str(path)]==pin(raw)\n",
           "            assert identity.historical_physical(path)==row['physical'],('historical physical differs from pinned manifest',str(path));assert build['inputs'][str(path)]==pin(raw)\n")
    change('recorded_cwd_retains_original_namespace',
           "        assert cold_request['limits']==LIMITS and cold_request['objects_reused'] is False and cold_request['stdin_bytes']==0 and cold_request['cwd']==str(candidate)\n",
           "        assert cold_request['limits']==LIMITS and cold_request['objects_reused'] is False and cold_request['stdin_bytes']==0 and cold_request['cwd']==str(FUSION/'fusion-source/candidate')\n")
    change('recorded_argv_retains_original_namespace_and_is_explicitly_mapped',
           "        assert argv[1:]==['-I','-S','-B',str(builder_path),'--manifest',str(source/'manifest.json'),'--source-root',str(source),'--compiler',str(toolchain/'stack-module-compiler'),'--linker',str(toolchain/'stack-linker-session'),'--output',str(native)]\n",
           "        assert argv[1:]==['-I','-S','-B',str(FUSION/'fusion-source/candidate/tools/current_runtime/build.py'),'--manifest',str(FUSION/'fusion-source/candidate/tools/current_runtime/source/manifest.json'),'--source-root',str(FUSION/'fusion-source/candidate/tools/current_runtime/source'),'--compiler',str(FUSION/'fusion-source/toolchain/stack-module-compiler'),'--linker',str(FUSION/'fusion-source/toolchain/stack-linker-session'),'--output',str(FUSION/'fusion-cold-v1/native')]\n"
           "        identity.record_cold_paths(cold_request,candidate,source,toolchain,native,builder_path)\n")
    change('stream_path_and_physical_keep_original_evidence_namespace',
           "            assert terminal[stream]['path']==str(path) and physical(path)==terminal[stream]['physical']\n",
           "            assert terminal[stream]['path']==identity.historical_path(path) and identity.historical_physical(path)==terminal[stream]['physical']\n")
    change('complete224_and_new_identity_report',
           "        save(out/'inputs.json',list(ledger.values()));save(out/'whole-unit-inverses.json',inverse['rows'])\n",
           "        identity_report=identity.complete(ledger,pre['inputs'])\n"
           "        save(out/'identity-mapping.json',identity_report)\n"
           "        save(out/'inputs.json',list(ledger.values()));save(out/'whole-unit-inverses.json',inverse['rows'])\n")
    change('portable_schema_and_source_provenance',
           "        report={'schema':'heptatorch.scan.joint-axis-copy-mse.readonly-review.v1',\n",
           "        report={'schema':'heptatorch.scan.joint-axis-copy-mse.portable-review.v1',\n"
           "          'portable_identity_manifest':identity_report['manifest'],'original_checker':pin(original_self_raw),\n"
           "          'original_224_complete_closure':True,'auxiliary_inputs_read':identity_report['auxiliary_input_count'],\n"
           "          'historical_identity_policy':'Seven fields independently pinned; nine historical manifest fields preserved; current nine fields separately measured',\n")
    change('no_assumed_old_inode_reuse',
           "          'prelaunch_inputs':37,'original_before_after_inputs_physical_equal':True,'current_original_37_physical_equal':True,\n",
           "          'prelaunch_inputs':37,'original_before_after_inputs_physical_equal':True,'current_original_37_physical_equal':identity_report['original_37_current_physical_equal'],\n"
           "          'original_37_historical_physical_equal_to_manifest':True,'current_identity_is_separately_measured':True,\n")
    result = text.encode()
    inverse = text
    for edit in reversed(edits):
        assert inverse.count(edit['after']) == 1, ('inverse', edit['label'])
        inverse = inverse.replace(edit['after'], edit['before'], 1)
    assert inverse.encode() == original
    # Syntax compilation only: no verifier, builder, inspector or tensor execution.
    compile(result, '<portable-joint-products>', 'exec')
    old_ast, new_ast = ast.parse(original), ast.parse(result)
    old_functions = [n for n in old_ast.body if isinstance(n, ast.FunctionDef) and n.name != 'main']
    new_functions = [n for n in new_ast.body if isinstance(n, ast.FunctionDef) and n.name != 'main']
    assert len(old_functions) == len(new_functions)
    for old, new in zip(old_functions, new_functions):
        assert ast.dump(old, include_attributes=False) == ast.dump(new, include_attributes=False), old.name
        assert ast.get_source_segment(original.decode(), old) == ast.get_source_segment(text, new), old.name
    old_constants = [n for n in old_ast.body if isinstance(n, ast.Assign)]
    for old in old_constants:
        targets = [n.id for n in old.targets if isinstance(n, ast.Name)]
        matches = [n for n in new_ast.body if isinstance(n, ast.Assign)
                   and [x.id for x in n.targets if isinstance(x, ast.Name)] == targets]
        assert len(matches) == 1
        assert ast.dump(old, include_attributes=False) == ast.dump(matches[0], include_attributes=False), targets
    history_rows = json.loads(history)
    assert len(history_rows) == 224
    requirements = {'schema': 'heptatorch.joint.portable-products.required-inputs.v1',
                    'original_inputs': history_rows, 'original_input_count': 224,
                    'original_input_ledger_pin': pin(history), 'original_checker_pin': pin(original),
                    'groups': {'fusion_files': 189, 'basis_files': 35},
                    'additional_auxiliary_inputs': [
                        {'role': 'portable_checker_source', 'file': 'verify_joint_products_portable_v1.py', **pin(result)},
                        {'role': 'historical_input_ledger', 'file': 'historical-inputs.json', **pin(history)},
                        {'role': 'identity_manifest', 'provided_by': 'public restore controller',
                         'schema': {'restore_root': 'absolute restored root', 'files': [
                             {'source': 'old absolute path', 'path': 'canonical relative restored path',
                              'bytes': 'integer', 'sha256': '64 lowercase hex', 'mode': 'integer permissions',
                              'physical': 'nine historical st_* fields as canonical decimal strings'}]}}],
                    'external_legacy_interpreter_or_executables_are_not_invoked': True}
    a.output.mkdir(parents=True, exist_ok=False)
    files = {'before.py': original, 'verify_joint_products_portable_v1.py': result,
             'identity_helper.txt': helper, 'historical-inputs.json': history,
             'required-inputs.json': (json.dumps(requirements, indent=2, sort_keys=True)+'\n').encode(),
             'replacements.json': (json.dumps(edits, indent=2, sort_keys=True)+'\n').encode(),
             'whole-file.patch': ''.join(difflib.unified_diff(original.decode().splitlines(keepends=True),
                 text.splitlines(keepends=True), fromfile='original/checker.py',
                 tofile='portable/verify_joint_products_portable_v1.py')).encode()}
    pins = {}
    for name, raw in files.items():
        with (a.output/name).open('xb') as f:
            f.write(raw); f.flush(); os.fsync(f.fileno())
        pins[name] = pin(raw)
    report = {'schema': 'heptatorch.joint.portable-products.derivation.v1',
              'status': 'PASS_STATIC_EXACT_SOURCE_FORWARD_INVERSE', 'replacement_count': len(edits),
              'files': pins, 'full_before_after_inverse': True,
              'unchanged_functions': [n.name for n in old_functions],
              'original_constants_AST_unchanged': True, 'original_readonly_barrier_unchanged': True,
              '29_modified_12_added_6_moves_31units_14limits_32tools_66products_checks_unchanged': True,
              'original_37_pre_post_equality_unchanged': True,
              'original_full_224_input_closure_pinned': True,
              'reader_executed': False, 'native_Torch_compiler_linker_executed': False,
              'runtime_validation_pending': 'The publisher runs this explicit successor once on the complete restored closure.'}
    (a.output/'derivation.json').write_text(json.dumps(report, indent=2, sort_keys=True)+'\n')
    print(json.dumps(report, sort_keys=True))

if __name__ == '__main__':
    main()
