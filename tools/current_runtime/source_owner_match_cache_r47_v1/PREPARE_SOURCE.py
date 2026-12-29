"""Prepare a fresh original-budget SOURCE with exact Owner fullmatch caching."""
import argparse
import ast
import collections
import hashlib
import json
import os
from pathlib import Path
import re
import zlib

V4_MANIFEST = {'bytes': 13050, 'sha256': '17df751c878a2cb64417178090383cd46ac64187ad3cf549f3e7c369fa78b56f'}
CACHE_PROGRAM = {'bytes': 10916, 'sha256': '9de4986c05745cbd017845b2d4e267f44837436a7ba5f9a9578b66ecd116a895'}
DERIVED_VM = {'bytes': 16524, 'sha256': 'c675c6eadf05691a9a239973d4138e86b8462f22243ea962c810ca12e53150aa'}
OLD_STAGE = 'source-transport-39d4e389-v4-r2'
NEW_STAGE = 'source-owner-match-cache-39d4e389-v5'
OLD_UNIT = 'heptatorch-r47-c188-'+OLD_STAGE+'-followupv2.service'
NEW_UNIT = 'heptatorch-r47-c188-'+NEW_STAGE+'-followupv2.service'


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False)+'\n').encode()


def transform(before, output, cache_program, derived_vm):
    assert pin(cache_program) == CACHE_PROGRAM and pin(derived_vm) == DERIVED_VM
    after = dict(before)
    edits = []
    def replace(name, old, new, count=1):
        text = after[name].decode()
        assert text.count(old) == count, (name, old[:80], text.count(old))
        positions = []
        start = 0
        for _ in range(count):
            at = text.index(old, start)
            positions.append(at)
            start = at+len(old)
        changed = text.replace(old, new)
        inverse = changed
        for index, at in reversed(list(enumerate(positions))):
            at += index*(len(new)-len(old))
            assert inverse[at:at+len(new)] == new
            inverse = inverse[:at]+old+inverse[at+len(new):]
        assert inverse == text
        edits.append({'file': name, 'before': pin(after[name]), 'after': pin(changed.encode()),
                      'positions': positions, 'old_utf8': old, 'new_utf8': new})
        after[name] = changed.encode()
    def assignment(name, key, value):
        lines = re.findall(r'^'+key+r'=.*$', after[name].decode(), re.M)
        assert len(lines) == 1
        replace(name, lines[0], key+'='+json.dumps(value, separators=(',', ':')))
    for name, count in [('PHYSICAL_GATE_CHILD.py', 1), ('QUERY_GROUP_TASK.py', 1),
                        ('FULL_SEMANTIC_CORE.py', 2), ('GRAPH_GROUP_CHILD.py', 1),
                        ('RECORDED_BINDING_PRELUDE.py', 1)]:
        replace(name, OLD_UNIT, NEW_UNIT, count)
    assignment('FULL_SEMANTIC_CORE.py', 'GRAPH_CHILD', pin(after['GRAPH_GROUP_CHILD.py']))
    replace('FULL_SEMANTIC_CORE.py', 'TARGET="gradient_get_public"\n',
            'OWNER_MATCH_CACHE_PROGRAM='+json.dumps(CACHE_PROGRAM, separators=(',', ':'))+'\n'
            'OWNER_MATCH_CACHE_VM='+json.dumps(DERIVED_VM, separators=(',', ':'))+'\n'
            'TARGET="gradient_get_public"\n')
    original = ' om=OM.verify(owner_base,combined_raw,fixed["SOURCE_MODEL.original.py"],fixed["ACTUAL_CASE991_SNAPSHOT.json"],fixed["ACTUAL_CASE991_WIRE.json"],fixed["ACTUAL_NAMED_CASES.json"])\n'
    setup = (' cache_path=Path(__file__).absolute().parent/"OWNER_MATCH_CACHE.py"\n'
             ' cache_vm_path=Path(__file__).absolute().parent/"OWNER_MATCH_CACHE_VM.py"\n'
             ' cache_program=read(cache_path,OWNER_MATCH_CACHE_PROGRAM);cache_vm=read(cache_vm_path,OWNER_MATCH_CACHE_VM)\n'
             ' Cache=module("_bounded_original_owner_match_cache",cache_program,cache_path)\n'
             ' owner_cache=Cache.ExactOwnerFullmatch(cache_vm)\n')
    replace('FULL_SEMANTIC_CORE.py', ' mark("full_original_owner_callable_start")\n',
            setup+' mark("full_original_owner_callable_start")\n')
    replacement = (' with owner_cache:\n'+' '+original+
                   ' cache_info=owner_cache.info()\n'
                   ' need(cache_info["original_fullmatch_restored"]is True and cache_info["original_vm_module_binding_restored"]is True and cache_info["exact_caller_code_bindings"]==1 and cache_info["cache"]["hits"]>0,"exact original Owner caller cached and original parser restored")\n'
                   ' need(read(cache_path,OWNER_MATCH_CACHE_PROGRAM)==cache_program and read(cache_vm_path,OWNER_MATCH_CACHE_VM)==cache_vm,"entire bounded Owner parser cache controls unchanged")\n'
                   ' owner_cache_receipt=put(out/"OWNER_MATCH_CACHE_ACTUAL.json",enc(dict(program=pin(cache_program),derived_vm=pin(cache_vm),cache=cache_info,source_cgroup=source_cgroup(),original_Owner_callable_reexecuted=True,model_result_cache=False,full_SOURCE_admission=None)))\n')
    replace('FULL_SEMANTIC_CORE.py', original, replacement)
    replace('FULL_SEMANTIC_CORE.py', ' return final\n',
            ' final["bounded_host_parser_cache"]=owner_cache_receipt\n return final\n')
    for key, name in [('FULL_CORE', 'FULL_SEMANTIC_CORE.py'), ('QUERY_TASK', 'QUERY_GROUP_TASK.py'),
                      ('RECORDED_PRELUDE', 'RECORDED_BINDING_PRELUDE.py'), ('PHYSICAL_GATE_CHILD', 'PHYSICAL_GATE_CHILD.py')]:
        assignment('SOURCE.py', key, pin(after[name]))
    inputs = json.loads(after['RUN_SOURCE_INPUTS.json'])
    old_output, old_script = inputs['proposal_output'], inputs['stage']['command'][4]
    inputs['actual_output'] = str(output/'actual')
    inputs['proposal_output'] = str(output/'proposal')
    inputs['stage']['name'], inputs['stage']['unit'] = NEW_STAGE, NEW_UNIT
    inputs['stage']['command'] = [str(output/'controls/SOURCE.py') if x == old_script else
                                  str(output/'proposal') if x == old_output else x for x in inputs['stage']['command']]
    assert inputs['stage']['timeout_seconds'] == 180 and inputs['stage']['memory_max_bytes'] == 2147483648
    assert inputs['stage']['unit'] == 'heptatorch-r47-c188-'+inputs['stage']['name']+'-followupv2.service'
    replace('RUN_SOURCE_INPUTS.json', after['RUN_SOURCE_INPUTS.json'].decode(), enc(inputs).decode())
    assert before['RUN_SOURCE.py'] == after['RUN_SOURCE.py']
    assert before['ORIGINAL_SOURCE_SUPERVISOR.py'] == after['ORIGINAL_SOURCE_SUPERVISOR.py']
    after['OWNER_MATCH_CACHE.py'], after['OWNER_MATCH_CACHE_VM.py'] = cache_program, derived_vm
    return after, edits


def assertions(raw):
    tree = ast.parse(raw.decode().replace(NEW_UNIT, OLD_UNIT))
    return collections.Counter(ast.dump(node, include_attributes=False) for node in ast.walk(tree)
                               if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == 'need')


def verify(before, after, edits):
    inverse = {name: after[name] for name in before}
    for edit in reversed(edits):
        name = edit['file']
        assert pin(inverse[name]) == edit['after']
        text, old, new = inverse[name].decode(), edit['old_utf8'], edit['new_utf8']
        for index, at in reversed(list(enumerate(edit['positions']))):
            at += index*(len(new)-len(old))
            assert text[at:at+len(new)] == new
            text = text[:at]+old+text[at+len(new):]
        inverse[name] = text.encode()
        assert pin(inverse[name]) == edit['before']
    assert inverse == before
    counts = {}
    for name in ('SOURCE.py', 'PHYSICAL_GATE_CHILD.py', 'FULL_SEMANTIC_CORE.py', 'QUERY_GROUP_TASK.py',
                 'GRAPH_GROUP_CHILD.py', 'RECORDED_BINDING_PRELUDE.py', 'RUN_SOURCE.py'):
        a, b = assertions(before[name]), assertions(after[name])
        assert not a-b
        counts[name] = {'before_occurrences': sum(a.values()), 'after_occurrences': sum(b.values())}
    def owner_call(raw):
        return [ast.dump(n, include_attributes=False) for n in ast.walk(ast.parse(raw))
                if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                and isinstance(n.func.value, ast.Name) and n.func.value.id == 'OM' and n.func.attr == 'verify']
    original_call, new_call = owner_call(before['FULL_SEMANTIC_CORE.py']), owner_call(after['FULL_SEMANTIC_CORE.py'])
    assert len(original_call) == 1 and original_call == new_call
    for name in after:
        if name.endswith('.py'):
            ast.parse(after[name])
    return counts


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--original', type=Path, required=True)
    parser.add_argument('--cache-controls', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    manifest_raw = (args.original/'CONTROL_MANIFEST.json').read_bytes()
    assert pin(manifest_raw) == V4_MANIFEST
    manifest = json.loads(manifest_raw)
    assert {p.relative_to(args.original).as_posix() for p in args.original.rglob('*') if p.is_file()} == set(manifest['files'])|{'CONTROL_MANIFEST.json'}
    assert all(not p.is_symlink() for p in args.original.rglob('*'))
    before = {name: (args.original/name).read_bytes() for name in manifest['files']}
    assert all(pin(raw) == manifest['files'][name] for name, raw in before.items())
    cache_program = (args.cache_controls/'MATCH_CACHE.py').read_bytes()
    derived_vm = (args.cache_controls/'DERIVED_VM.py').read_bytes()
    after, edits = transform(before, args.output, cache_program, derived_vm)
    counts = verify(before, after, edits)
    changed = {name: {'before': pin(before[name]), 'after': pin(after[name])}
               for name in before if before[name] != after[name]}
    relation = {'schema': 'r47.source-owner-match-cache.complete-control-inverse.v5',
                'original_manifest': V4_MANIFEST, 'changes': changed,
                'sequential_exact_edits': edits, 'complete_inverse_equal': True,
                'original_assertions_retained': counts,
                'original_owner_call_and_all_arguments_unchanged': True,
                'original_postcheck_runner_and_supervisor_unchanged': True,
                'original_model_files_unchanged': True, 'HIA_source_changes': False,
                'bounded_host_parser_cache_program': CACHE_PROGRAM,
                'derived_VM_reference_only': DERIVED_VM,
                'full_SOURCE_admission': None}
    after['CONTROL_OWNER_MATCH_CACHE_INVERSE_V5.json.zlib'] = zlib.compress(enc(relation), 9)
    after['PARENT_CONTROL_MANIFEST_V4.json'] = manifest_raw
    schedule = {'schema': 'r47.source-owner-match-cache.schedule.v5', 'source_execution_required': True,
                'source_budget': {'timeout_seconds': 180, 'memory_max_bytes': 2147483648},
                'all_original_assertions_retained': True, 'all_original_populations_retained': True,
                'model_result_cache': False, 'new_processes': 0, 'HIA_source_changes': False,
                'host_parser_cache': {'maximum_entries': 16384, 'maximum_line_characters': 2048,
                                      'pattern_count': 6, 'attribute_maximum_entries': 4096, 'fresh_attribute_mapping': True, 'one_exact_VM_module_only': True},
                'full_SOURCE_admission': None}
    after['CONTROL_OWNER_MATCH_CACHE_SCHEDULE_V5.json'] = enc(schedule)
    args.output.mkdir(parents=True, exist_ok=False)
    controls = args.output/'controls'
    controls.mkdir()
    for name, raw in after.items():
        path = controls/name
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open('xb') as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        assert path.read_bytes() == raw
    new_manifest = dict(manifest)
    new_manifest.update(schema='r47.source-owner-match-cache.control-manifest.v5', parent_control_manifest=V4_MANIFEST,
                        owner_match_cache=schedule['host_parser_cache'], source_executed=False)
    new_manifest['files'] = {name: pin(raw) for name, raw in sorted(after.items())}
    (controls/'CONTROL_MANIFEST.json').write_bytes(enc(new_manifest))
    assert all((args.original/name).read_bytes() == raw for name, raw in before.items())
    assert (args.original/'CONTROL_MANIFEST.json').read_bytes() == manifest_raw
    report = {'status': 'PASS_SOURCE_OWNER_CACHE_PREPARATION_ONLY', 'original': str(args.original),
              'output': str(args.output), 'input_file_count': len(before)+1, 'output_file_count': len(after)+1,
              'edits': len(edits), 'changes': changed, 'original_assertions_retained': counts,
              'control_manifest': pin((controls/'CONTROL_MANIFEST.json').read_bytes()),
              'full_SOURCE_admission': None}
    (args.output/'PREPARE_RESULT.json').write_bytes(enc(report))
    print(json.dumps(report, sort_keys=True))


if __name__ == '__main__':
    main()
