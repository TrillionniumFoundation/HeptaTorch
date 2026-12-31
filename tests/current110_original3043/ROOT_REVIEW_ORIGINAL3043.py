import ast
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path('/tmp/heptatorch-r55-verify-qobxn2pf/repo')
PACKAGE = Path('/tmp/heptatorch-precision-original3043-ci-v1')
OUT = Path('/tmp/heptatorch-r55-verify-qobxn2pf/root-original3043-review')
OUT.mkdir(exist_ok=False)

def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}

def replay(label, relation, expected_path):
    before = relation.get('whole_before_utf8', relation['before'].get('whole_utf8')).encode()
    after = relation.get('whole_after_utf8', relation['after'].get('whole_utf8')).encode()
    for value, declared in [(before, relation['before']), (after, relation['after'])]:
        assert pin(value) == {k: declared[k] for k in ['bytes', 'sha256']}, label
    current = before
    for e in relation['edits']:
        old, new, pos = e['before_utf8'].encode(), e['after_utf8'].encode(), e['offset']
        assert current[pos:pos+len(old)] == old, (label, 'forward', pos)
        current = current[:pos] + new + current[pos+len(old):]
    assert current == after == expected_path.read_bytes(), label
    for e in reversed(relation['edits']):
        old, new, pos = e['before_utf8'].encode(), e['after_utf8'].encode(), e['offset']
        assert current[pos:pos+len(new)] == new, (label, 'inverse', pos)
        current = current[:pos] + old + current[pos+len(new):]
    assert current == before, label
    return {'label': label, 'edits': len(relation['edits']), 'before': pin(before), 'after': pin(after), 'forward_and_inverse_exact': True}

result = {'schema': 'heptatorch.root.original3043.source-and-child-custody-review.v1',
          'scope': 'source, workflow and two real scoped descendant custody checks',
          'full_12_regression_suite_pass_claimed': False,
          'actual_3043_execution_claimed': False, 'status': 'IN_PROGRESS'}
try:
    ledger = json.loads((PACKAGE/'DELIVERY_LEDGER.json').read_bytes())
    for row in ledger['files']:
        raw = (ROOT/row['repository_path']).read_bytes()
        assert pin(raw) == {k: row[k] for k in ['bytes', 'sha256']}
        assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest() == row['git_blob_sha1']
    result['complete_installed_package_files'] = len(ledger['files'])
    testroot = ROOT/'tests/current110_original3043'
    outer = json.loads((testroot/'OUTER_WHOLE_INVERSE.json').read_bytes())
    result['whole_relations'] = [
        replay('driver', outer['driver'], ROOT/'tools/current_runtime/current110_ci.py'),
        replay('readback', outer['readback'], ROOT/'tools/current_runtime/current110_ci_readback.py'),
        replay('descendant custody', json.loads((testroot/'DESCENDANT_CUSTODY_WHOLE_INVERSE.json').read_bytes()), ROOT/'tools/current_runtime/current110_original3043.py'),
        replay('original worker', json.loads((testroot/'ORIGINAL_WORKER_WHOLE_RELATION.json').read_bytes()), testroot/'NATIVE_ORIGINAL3043.derived.py')]
    original = (testroot/'original/NATIVE_ORIGINAL3043.py').read_bytes()
    derived = (testroot/'NATIVE_ORIGINAL3043.derived.py').read_bytes()
    def definitions(raw):
        lines = raw.splitlines(keepends=True)
        return {n.name:b''.join(lines[n.lineno-1:n.end_lineno]) for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
    assert len(definitions(original)) == 13
    assert definitions(original) == definitions(derived)
    result['all_13_original_definition_bytes_unchanged'] = True
    pythons = sorted(ROOT/row['repository_path'] for row in ledger['files'] if row['repository_path'].endswith('.py'))
    for p in pythons:
        ast.parse(p.read_bytes(), filename=str(p))
    result['python_AST_files'] = len(pythons)

    spec = importlib.util.spec_from_file_location('root_original3043_review', ROOT/'tools/current_runtime/current110_original3043.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert mod.direct_children() == []
    prior = mod.child_subreaper()
    child = subprocess.Popen([sys.executable, '-I', '-S', '-B', '-c', 'import time; time.sleep(30)'], start_new_session=True)
    refused = False
    preexisting = OUT/'preexisting-child'; preexisting.mkdir()
    try:
        try:
            mod.run_child([sys.executable, '-I', '-S', '-B', '-c', 'pass'], {'PATH':'/usr/bin:/bin','LANG':'C.UTF-8','LC_ALL':'C.UTF-8'}, b'', 2, preexisting, OUT)
        except Exception as exc:
            assert 'pre-existing child' in str(exc)
            refused = True
        assert refused and child.poll() is None
        assert mod.child_subreaper() == prior
    finally:
        child.terminate(); child.wait(timeout=3)
    result['preexisting_child_refused_and_preserved'] = True
    orphan = OUT/'successful-worker-left-child'; orphan.mkdir()
    program = 'import subprocess,sys; p=subprocess.Popen([sys.executable,"-I","-S","-B","-c","import time; time.sleep(60)"],start_new_session=True); print(p.pid,flush=True)'
    process, process_row = mod.run_child([sys.executable, '-I', '-S', '-B', '-c', program], {'PATH':'/usr/bin:/bin','LANG':'C.UTF-8','LC_ALL':'C.UTF-8'}, b'', 3, orphan, OUT)
    leaked_pid = int((orphan/'worker.stdout').read_bytes())
    assert process['exit_code'] == 0 and process['unexpected_descendants'] is True
    assert process['all_descendants_reaped'] is True and mod.direct_children() == []
    assert not Path('/proc', str(leaked_pid)).exists()
    assert mod.child_subreaper() == prior
    gate = process['exit_code'] == 0 and not process['timed_out'] and process['stderr']['bytes'] == 0 and process['all_descendants_reaped'] is True and process['unexpected_descendants'] is False
    assert gate is False
    result['zero_exit_with_separate_session_descendant_reaped_but_rejected'] = True
    result['actual_process_record'] = process_row
    result['status'] = 'PASS_COMPLETE_SOURCE_RELATIONS_AND_SCOPED_CHILD_CUSTODY'
except BaseException as exc:
    result['status'] = 'FAIL_ROOT_REVIEW'
    result['error'] = {'type':type(exc).__name__, 'message':str(exc)}
    raise
finally:
    (OUT/'RESULT.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if isinstance(v,(str,int,bool))},ensure_ascii=False))
