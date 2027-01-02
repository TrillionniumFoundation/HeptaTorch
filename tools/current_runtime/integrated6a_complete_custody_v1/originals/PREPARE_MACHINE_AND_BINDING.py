"""Derive exact machine and application readers for the fresh merged build."""
import ast, hashlib, json, re
from pathlib import Path
B = Path('/workspace/library-files/heptatorch-execution-cp175')
O = B / 'owner/optimizer-scheduler-v1'


def pin(b):
    return {'bytes': len(b), 'sha256': hashlib.sha256(b).hexdigest(),
            'git_blob_sha': hashlib.sha1(b'blob ' + str(len(b)).encode() + b'\0' + b).hexdigest()}


def ident(p):
    return {k: v for k, v in pin(p.read_bytes()).items() if k != 'git_blob_sha'}


def put(p, b):
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open('xb') as f:
        assert f.write(b) == len(b)
    assert p.read_bytes() == b


def derive(path, target, replacements):
    before = path.read_bytes()
    text = before.decode()
    edits = []
    for old, new, count in replacements:
        assert text.count(old) == count, (old, text.count(old), count)
        text = text.replace(old, new)
        edits.append({'before': old, 'after': new, 'occurrences': count})
    inverse = text
    for row in reversed(edits):
        assert inverse.count(row['after']) == row['occurrences']
        inverse = inverse.replace(row['after'], row['before'])
    assert inverse.encode() == before
    ast.parse(text)
    put(target, text.encode())
    assert path.read_bytes() == before
    return {'before': pin(before), 'after': pin(text.encode()), 'complete_before': before.decode(),
            'complete_after': text, 'edits': edits, 'whole_inverse_equal': True}


def assignment(text, name, replacement):
    lines = re.findall('^' + re.escape(name) + r'=[^\n]+$', text, re.M)
    assert len(lines) == 1
    return lines[0], name + '=' + replacement, 1


def main():
    root = Path(__file__).resolve().parent
    package = root / 'complete113-v2/package'
    build = root / 'native-integrated-local65-v1'
    sr = json.loads((root / 'complete113-v2/REPORT.json').read_bytes())
    nr = json.loads((build / 'REPORT.json').read_bytes())
    assert sr['status'] == 'PASS_COMPLETE113_INTEGRATED_SOURCE_ONLY'
    assert nr['status'] == 'PASS_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC_ONLY' and nr['exit_code'] == 0
    assert nr['stdout_EOF'] and nr['stderr_EOF'] and nr['whole_inputs_after_equal'] and not nr['cleanup_actions']
    machine = root / 'machine-v1'
    controls = machine / 'controls'
    assert not machine.exists()
    controls.mkdir(parents=True)
    old_path = O / 'compact-native-v3/machine-v1/controls/RUN_MACHINE64_LOCAL.py'
    old = old_path.read_text()
    edits = [assignment(old, 'PACKAGE', 'Path(' + json.dumps(str(package)) + ')'),
             assignment(old, 'BUILD_ROOT', 'Path(' + json.dumps(str(build)) + ')'),
             assignment(old, 'EXPECTED_COUNTS', '{"functions":4648,"blocks":45170,"instructions":214131,"external_calls":27388,"unit_count":64}'),
             ('{"functions":4648,"blocks":45165,"instructions":214050,"units_planned":64}', '{"functions":4648,"blocks":45170,"instructions":214131,"units_planned":64}', 1),
             ('heptatorch.current6ced6faa-typed-steplr-disp8.new-local-original65-diagnostic.v1', 'heptatorch.integrated-steplr-rrelu-join.new-local-original65-diagnostic.v1', 1),
             ('new6ced6faatypedsteplrdisp8', 'new6a423d87integrated', old.count('new6ced6faatypedsteplrdisp8'))]
    for name, p in [('ENTRY', root / 'complete113-v2/ENTRY.py'), ('PROFILE', package / 'PROFILE.json'),
                    ('REPORT', build / 'REPORT.json'), ('BUILD', build / 'cold/build.json'), ('IMAGE', build / 'cold/heptatorch')]:
        edits.append(assignment(old, 'EXPECTED_' + name, json.dumps(ident(p), separators=(',', ':'))))
    relation = derive(old_path, controls / 'RUN_MACHINE64_LOCAL.py', edits)
    new = (controls / 'RUN_MACHINE64_LOCAL.py').read_text()
    for tag in ('BLOCK_SPEC=', 'EXPECTED_LIMITS='):
        assert [s for s in old.splitlines() if s.startswith(tag)] == [s for s in new.splitlines() if s.startswith(tag)]
    copies = []
    for name in ('ORIGINAL_MACHINE64_CONTROLLER.py', 'ORIGINAL_SUPERVISED65.py', 'CHECK_COMPLETE_ORIGINAL_HEADER.py'):
        source = old_path.parent / name
        raw = source.read_bytes()
        put(controls / name, raw)
        copies.append({'path': str(source), 'content': pin(raw)})
    put(controls / 'ENTRY.py', (root / 'complete113-v2/ENTRY.py').read_bytes())
    outer = O / 'compact-native-v3/machine-v1/RUN_MACHINE_ONCE.py'
    put(machine / 'RUN_MACHINE_ONCE.py', outer.read_bytes())
    relation.update(original_five_blocks_and14_caps_unchanged=True, copies=copies,
                    original_wall600_AS4GiB_unlimitedCPU_nice19_unchanged=True, native_not_reexecuted=True)
    put(machine / 'COMPLETE_CONTROL_RELATION.json', (json.dumps(relation, indent=2, sort_keys=True) + '\n').encode())
    binding = root / 'native-binding-controls-v1'
    binding.mkdir()
    path = O / 'native-signed6-controls-v1/READ_COMPLETE_NATIVE_BINDING.v1.py'
    old = path.read_text()
    edits = []
    for name, p in [('PROFILE_PIN', package / 'PROFILE.json'), ('RUNTIME_PIN', package / 'source82/tools/current_runtime/source/runtime.hepta'),
                    ('BUILD_PIN', build / 'cold/build.json'), ('IMAGE_PIN', build / 'cold/heptatorch'), ('NATIVE_REPORT_PIN', build / 'REPORT.json')]:
        identity = ident(p)
        edits.append(assignment(old, name, repr((identity['bytes'], identity['sha256']))))
    edits.append(assignment(old, 'COUNTS', 'dict(functions=4648,blocks=45170,instructions=214131,units_planned=64)'))
    relation = derive(path, binding / 'READ_COMPLETE_NATIVE_BINDING.py', edits)
    helper = path.with_name('PROC_EXIT_NATIVE_HELPERS.v2.py')
    put(binding / helper.name, helper.read_bytes())
    relation.update(only_fixed_input_constants_changed=True, all_reader_function_bodies_unchanged=True,
                    original10CPU_15wall_256MiB_nice19_unchanged=True, native_not_reexecuted=True)
    put(binding / 'COMPLETE_CONTROL_RELATION.json', (json.dumps(relation, indent=2, sort_keys=True) + '\n').encode())
    print(json.dumps({'status': 'PASS_PREPARED_MACHINE_AND_BINDING', 'machine': ident(controls / 'RUN_MACHINE64_LOCAL.py'),
                      'binding': ident(binding / 'READ_COMPLETE_NATIVE_BINDING.py'), 'runtime': sr['runtime']}))


if __name__ == '__main__':
    main()
