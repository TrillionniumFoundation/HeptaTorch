#!/usr/bin/env python3
"""Bind exact D7 rel8 v2 native65 to all original machine algorithms; no build."""
import argparse
import ast
import hashlib
import json
import types
from collections import Counter
from pathlib import Path

B = Path('/workspace/library-files/heptatorch-execution-cp175')
OLD_ROOT = B / 'root-integrated-runtime-v5/machine-v2'
OLD = OLD_ROOT / 'controls/RUN_MACHINE64_LOCAL.py'


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest(),
            'git_blob_sha': hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()}


def identity(path):
    value = pin(path.read_bytes())
    return {key: value[key] for key in ('bytes', 'sha256')}


def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()


def write(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        assert stream.write(raw) == len(raw)
    assert path.read_bytes() == raw


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--package', required=True, type=Path)
    parser.add_argument('--entry', required=True, type=Path)
    parser.add_argument('--native-build', required=True, type=Path)
    parser.add_argument('--toolchain', required=True, type=Path)
    parser.add_argument('--native-relation', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    assert not args.output.exists()
    for path in (args.package, args.entry, args.native_build, args.native_relation, args.output):
        assert path.is_absolute() and not any(p.is_symlink() for p in (path, *path.parents))
    profile_raw = (args.package / 'PROFILE.json').read_bytes()
    profile = json.loads(profile_raw)
    counts = profile['source_counts']
    assert counts['functions'] == 4671 and counts['units_planned'] == 64
    builder_path = args.package / profile['builder']['path']
    builder_raw = builder_path.read_bytes()
    assert identity(builder_path) == {k: profile['builder'][k] for k in ('bytes', 'sha256')}
    builder = types.ModuleType('original_complete_builder_candidate_call_census')
    builder.__file__ = str(builder_path)
    exec(compile(builder_raw, str(builder_path), 'exec', dont_inherit=True), builder.__dict__)
    observed = {}

    def bind(path, expected=None):
        raw = builder.read_file(path, expected)
        assert path not in observed or observed[path] == raw
        observed[path] = raw
        return raw

    manifest_path = args.package / profile['source_manifest']
    manifest_raw = bind(manifest_path)
    manifest = json.loads(manifest_raw, object_pairs_hook=builder.unique_object)
    runtime, units, summary = builder.check_sources(manifest, manifest_path.parent, bind)
    assert len(units) == 64
    assert all(summary[key] == counts[key] for key in counts)
    rows = []
    for unit, source, parsed in units:
        imported = set(parsed['imports'])
        calls = Counter(target.decode('ascii') for target in builder.CALL.findall(source)
                        if target.decode('ascii') in imported)
        rows.append({'name': unit['name'], 'source': pin(source),
                     'imported_calls': sum(calls.values()), 'per_import_calls': dict(sorted(calls.items()))})
    total = sum(row['imported_calls'] for row in rows)
    for path, raw in observed.items():
        assert path.read_bytes() == raw
    assert builder_path.read_bytes() == builder_raw
    assert (args.package / 'PROFILE.json').read_bytes() == profile_raw
    census = {'schema': 'heptatorch.rel8v2-exact-D7.full64.imported-call-census.v1',
              'source': pin(runtime), 'source_counts': summary, 'rows': rows,
              'imported_calls': total, 'original_builder': pin(builder_raw),
              'original_profile': pin(profile_raw), 'original_manifest': pin(manifest_raw),
              'all_inputs_unchanged': True, 'compiler_linker_or_application_executed': False}
    native_relation_raw = args.native_relation.read_bytes()
    native_relation = json.loads(native_relation_raw)
    assert {k: native_relation['complete_runtime_unchanged'][k] for k in ('bytes','sha256','git_blob_sha')} == pin(runtime)
    assert native_relation['new_profile_complete'].encode() == profile_raw
    assert native_relation['new_builder_complete'].encode() == builder_raw
    assert native_relation['complete_all_forward_and_inverse_equal'] is True
    assert args.entry.read_bytes() == native_relation['new_entry_complete'].encode()
    assert native_relation['source_counts'] == counts
    assert {k:summary[k] for k in counts} == counts
    assert profile['toolchain']['compiler'] == {'bytes':729088,'sha256':'77eeb4121a19091d4e61b5572f3dfdffcfef8ea83e2635c2a997816fbae584de'}
    assert profile['toolchain']['linker'] == {'bytes':450560,'sha256':'9bfa0583f822697d54669542fbf3dd0f31893bee145384947a538114b4534322'}
    native_report = json.loads((args.native_build / 'REPORT.json').read_bytes())
    assert native_report['status'] == 'PASS_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC_ONLY'
    assert native_report['schema'] == 'heptatorch.rel8v2-exact240d4341.new-local-original65-diagnostic.v1'
    assert native_report['exit_code'] == 0 and native_report['stdout_EOF'] and native_report['stderr_EOF']
    assert native_report['whole_inputs_after_equal'] and not native_report['cleanup_actions']
    original_raw = OLD.read_bytes()
    original = original_raw.decode()
    candidate = original
    edits = []

    def change(before, after, occurrences=1):
        nonlocal candidate
        assert before != after
        assert candidate.count(before) == occurrences, (before, candidate.count(before), occurrences)
        candidate = candidate.replace(before, after)
        edits.append({'before': before, 'after': after, 'occurrences': occurrences})

    change('/tmp/heptatorch-precision-f32-sum-order-v1/complete113-v1/package', str(args.package))
    change('/tmp/heptatorch-root-integrated-runtime-v5/native65', str(args.native_build))
    new_counts = {k: counts[k] for k in ('functions', 'blocks', 'instructions')}
    new_counts.update(external_calls=total, unit_count=64)
    change('EXPECTED_COUNTS={"functions":4668,"blocks":45290,"instructions":215006,"external_calls":27456,"unit_count":64}',
           'EXPECTED_COUNTS=' + json.dumps(new_counts, separators=(',', ':')))
    old_source_counts = '{"functions":4668,"blocks":45290,"instructions":215006,"units_planned":64}'
    change(old_source_counts, json.dumps({k: counts[k] for k in ('functions', 'blocks', 'instructions', 'units_planned')}, separators=(',', ':')))
    change('J["complete_core_bodies_matched"]==4668',
           'J["complete_core_bodies_matched"]==' + str(counts['functions']))
    for label, path in (('ENTRY', args.entry), ('PROFILE', args.package / 'PROFILE.json'),
                        ('REPORT', args.native_build / 'REPORT.json'), ('BUILD', args.native_build / 'cold/build.json'),
                        ('IMAGE', args.native_build / 'cold/heptatorch')):
        lines = [line for line in candidate.splitlines() if line.startswith('EXPECTED_' + label + '=')]
        assert len(lines) == 1
        change(lines[0], 'EXPECTED_' + label + '=' + json.dumps(identity(path), separators=(',', ':')))
    change('heptatorch.integratede5b9115d-sum-order.new-local-original65-diagnostic.v1', native_report['schema'])
    change('newe5b9115dsumorder', 'newrel8v2exact240d4341', original.count('newe5b9115dsumorder'))
    change('/workspace/library-files/heptatorch-execution-cp175/owner/optimizer-scheduler-v1/compact-native-v3/toolchain', str(args.toolchain))
    original_machine_raw = (OLD.parent / 'ORIGINAL_MACHINE64_CONTROLLER.py').read_bytes()
    assert len(original_machine_raw)==43046 and hashlib.sha256(original_machine_raw).hexdigest()=='f5f07ff1ad2fe276c2e7b5f389307da29ebed8f7f2582a1df4624109d12830fd'
    block_line = next(line for line in original.splitlines() if line.startswith('BLOCK_SPEC='))
    specs = ast.literal_eval(block_line.split('=',1)[1])
    spec = next(x for x in specs if x['name']=='entire_builder_linker_identity_relation')
    original_block = original_machine_raw.decode()[spec['offset']:spec['offset']+spec['bytes']]
    assert pin(original_block.encode())['sha256']==spec['sha256']
    block_edits = [
        {'before':'4472d348bd698a5c5a498344f00c371fb8e886b14a99876fbd9aac43fa94d337','after':profile['toolchain']['compiler']['sha256']},
        {'before':'S["executed_builder_relation"]','after':'Q["new_local_executed_builder_relation"]'},
        {'before':'BUILD_ROOT / "COMPLETE_EXECUTED_BUILDER_RELATION.json"','after':'HERE / "NEW_LOCAL_EXECUTED_BUILDER_RELATION.json"'},
        {'before':'S["executed_builder"] == builder_row','after':'ident(J["inputs"][builder_row["path"]]) == ident(builder_row)'}
    ]
    derived_block = original_block
    for edit in block_edits:
        assert derived_block.count(edit['before'])==1
        derived_block=derived_block.replace(edit['before'],edit['after'],1)
    back=derived_block
    for edit in reversed(block_edits):
        assert back.count(edit['after'])==1
        back=back.replace(edit['after'],edit['before'],1)
    assert back==original_block
    original_builder=(args.package/'source82/tools/current_runtime/build.py').read_bytes()
    before_linker=b'LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"\n'
    after_linker=b'LINKER = "9bfa0583f822697d54669542fbf3dd0f31893bee145384947a538114b4534322"\n'
    before_compiler=b'COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"\n'
    after_compiler=('COMPILER = "'+profile['toolchain']['compiler']['sha256']+'"\n').encode()
    assert all(original_builder.count(x)==1 for x in (before_linker,before_compiler))
    intermediate=original_builder.replace(before_linker,after_linker,1)
    assert intermediate.replace(before_compiler,after_compiler,1)==builder_raw
    assert builder_raw.replace(after_compiler,before_compiler,1).replace(after_linker,before_linker,1)==original_builder
    executed_relation={'original':{k:pin(original_builder)[k]for k in ('bytes','sha256')},
                      'derived':{k:pin(builder_raw)[k]for k in ('bytes','sha256')},
                      'edits':[{'role':'linker','before_utf8':before_linker.decode(),'after_utf8':after_linker.decode(),'offset':original_builder.index(before_linker)},
                               {'role':'compiler','before_utf8':before_compiler.decode(),'after_utf8':after_compiler.decode(),'offset':intermediate.index(before_compiler)}],
                      'before_complete_utf8':original_builder.decode(),'after_complete_utf8':builder_raw.decode(),
                      'forward_complete_bytes_equal':True,'reverse_complete_bytes_equal':True,
                      'stack_inspector':{k:pin((args.package/'source82/tools/stack_budget/inspect_stack.py').read_bytes())[k]for k in ('bytes','sha256')}}
    expected_block_pin={k:pin(derived_block.encode())[k]for k in ('bytes','sha256')}
    expected_relation_pin={k:pin(encode(executed_relation))[k]for k in ('bytes','sha256')}
    before=' exec(compile("if True:\\n"+text,str(ORIGINAL)+":"+name,"exec",dont_inherit=True,optimize=0),globals())'
    after=' if name=="entire_builder_linker_identity_relation":\n'
    after+='  for edit in '+repr(block_edits)+':\n'
    after+='   need(text.count(edit["before"])==1,"one complete builder block edit");text=text.replace(edit["before"],edit["after"],1)\n'
    after+='  need(pin(text.encode())=='+repr(expected_block_pin)+',"complete independently derived builder role block")\n'
    after+='  need(read({"path":str(HERE/"DERIVED_BUILDER_BLOCK.py"),**'+repr(expected_block_pin)+'})==text.encode(),"whole fixed derived block bytes")\n'
    after+=before
    change(before,after)
    before=' block("entire_builder_linker_identity_relation")'
    after=' Q["new_local_executed_builder_relation"]={"path":str(HERE/"NEW_LOCAL_EXECUTED_BUILDER_RELATION.json"),**'+repr(expected_relation_pin)+'}\n'
    after+=' read(Q["new_local_executed_builder_relation"])\n'+before
    change(before,after)
    change('proof={"schema":','proof={"new_builder_relation_role":"independently prepared full source82-to-executed relation joined to actual J.inputs; original native REPORT untouched","builder_block_exact_edits":'+repr(block_edits)+',"other_four_original_computation_blocks_unchanged":True,"schema":')
    change(' R.update(status="PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY",',' R.update(builder_relation_source="whole actual source82 and executed builder independently rejoined to actual build inputs",builder_block_exact_edits='+repr(block_edits)+',other_four_original_computation_blocks_unchanged=True,status="PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY",')
    inverse = candidate
    for edit in reversed(edits):
        assert inverse.count(edit['after']) == edit['occurrences']
        inverse = inverse.replace(edit['after'], edit['before'])
    assert inverse == original
    for tag in ('BLOCK_SPEC=', 'EXPECTED_LIMITS='):
        assert [line for line in original.splitlines() if line.startswith(tag)] == [line for line in candidate.splitlines() if line.startswith(tag)]
    controls = args.output / 'controls'
    compile(candidate, str(controls / 'RUN_MACHINE64_LOCAL.py'), 'exec', dont_inherit=True)
    write(controls / 'RUN_MACHINE64_LOCAL.py', candidate.encode())
    write(controls / 'DERIVED_BUILDER_BLOCK.py', derived_block.encode())
    write(controls / 'NEW_LOCAL_EXECUTED_BUILDER_RELATION.json', encode(executed_relation))
    block_relation={'before_complete_utf8':original_block,'after_complete_utf8':derived_block,'edits':block_edits,'whole_forward_and_inverse_equal':True,'other_four_blocks_unchanged':True,'original_native_REPORT_modified':False,'actual_builder_input_role_source':'J.inputs from exact successful original65'}
    write(args.output / 'COMPLETE_ORIGINAL_BLOCK_DERIVATION.json',encode(block_relation))
    copies = []
    for name in ('ORIGINAL_MACHINE64_CONTROLLER.py', 'ORIGINAL_SUPERVISED65.py', 'CHECK_COMPLETE_ORIGINAL_HEADER.py'):
        path = OLD.parent / name
        raw = path.read_bytes()
        write(controls / name, raw)
        copies.append({'source': str(path), 'target': str(controls / name), 'content': pin(raw)})
    entry_raw = args.entry.read_bytes()
    write(controls / 'ENTRY.py', entry_raw)
    wrapper_raw = (OLD_ROOT / 'RUN_MACHINE_ONCE.py').read_bytes()
    write(args.output / 'RUN_MACHINE_ONCE.py', wrapper_raw)
    write(args.output / 'ALL64_IMPORTED_CALL_CENSUS.json', encode(census))
    relation = {'schema': 'heptatorch.rel8v2-exact-D7.machine64.binding-inverse.v1',
                'original': {'path': str(OLD), 'content': pin(original_raw), 'text': original},
                'candidate': {'content': pin(candidate.encode()), 'text': candidate},
                'edits': edits, 'whole_inverse_equal': True, 'copied_controls': copies,
                'entry': pin(entry_raw), 'outer_unchanged': pin(wrapper_raw), 'census': pin(encode(census)),
                'native_relation': pin(native_relation_raw),
                'original_four_other_computation_blocks_and_all14_caps_unchanged': True,
                'builder_computation_only_compiler_literal_and_actual_relation_roles_changed': block_relation,
                'compiler_linker_or_application_executed': False}
    write(args.output / 'COMPLETE_CONTROL_RELATION.json', encode(relation))
    assert OLD.read_bytes() == original_raw and args.native_relation.read_bytes() == native_relation_raw
    print(json.dumps({'status': 'PASS_COMPLETE64_CENSUS_AND_ORIGINAL_MACHINE_BINDING',
                      'imported_calls': total, 'source_counts': summary,
                      'controller': pin(candidate.encode()), 'census': pin(encode(census))}, sort_keys=True))


if __name__ == '__main__':
    main()
