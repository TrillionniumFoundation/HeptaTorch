#!/usr/bin/env python3
"""Bind the unchanged original training4 algorithm to D7 and the fixed b7 client16."""
import ast, hashlib, json, os, resource, runpy, signal, time
from pathlib import Path
B = Path('/workspace/library-files/heptatorch-execution-cp175')
HERE = Path(__file__).resolve().parent
D5 = B / 'root-integrated-runtime-v5'
D7 = B / 'root-integrated-runtime-v7'
OLD = 'e5b9115d6d3a8bccdcbc108ba9c4932361804274a3568a2dda4ae809934f9fc2'
NEW = '240d43410815cfb9c57d0c18c70e176330b4a2b5bcec9bf3c1fc62978e9d74b7'
CLIENT = B / 'owner/optimizer-scheduler-v1/constant-lr-v1/d5-composition-v1/client16-v1'
OUT = HERE / 'training4-v1/controls-v2'
RESULT = Path('/tmp/heptatorch-owner-d7-training4-v2/execution/result')

def main():
    resource.setrlimit(resource.RLIMIT_CPU, (10, 10))
    resource.setrlimit(resource.RLIMIT_AS, (256 << 20, 256 << 20))
    signal.alarm(15)
    os.nice(max(0, 19 - os.nice(0)))
    start, cpu = time.monotonic(), time.process_time()
    parent = D5 / 'PREPARE_TRAINING4_D5.py'
    parent_raw = parent.read_bytes()
    assert len(parent_raw) == 8534 and hashlib.sha256(parent_raw).hexdigest() == '6d732b8cf2064dd7f159a4faacdec620908623bc914c0de08d876504976aade3'
    helper = HERE / 'training4-v1/PREPARATION_HELPERS.v2.py'
    helper_raw = helper.read_bytes()
    assert len(helper_raw) == 8675 and hashlib.sha256(helper_raw).hexdigest() == '30896560bc3555447381fe4a492209714fd96f30142f6db59aa3ee5fdcf4d236'
    M = runpy.run_path(str(helper), run_name='fixed_readonly_preparation_helpers')
    need, read, put, pin, enc = (M[n] for n in ('need', 'read', 'put', 'pin', 'enc'))
    need(not OUT.exists() and not RESULT.parent.exists(), 'new controls and execution identity')
    OUT.mkdir(parents=True)
    previous = D5 / 'training4-controls-v1'
    old_path = previous / 'CHECK_TRAINING4_D5.v1.py'
    old = read(old_path, dict(bytes=27624, sha256='553f73afa7324ce33a6a3688a65a3dd3eceb799e1c06d1fbcdbb5403f59c2c06'))
    need(old.count(OLD.encode()) == 1 and NEW.encode() not in old, 'one exact old source literal')
    new = old.replace(OLD.encode(), NEW.encode())
    need(new.replace(NEW.encode(), OLD.encode()) == old, 'whole worker source inverse')
    old_text, new_text = old.decode(), new.decode()
    unchanged = {}
    for a, b in zip(ast.parse(old_text).body, ast.parse(new_text).body, strict=True):
        if isinstance(a, ast.FunctionDef):
            need(isinstance(b, ast.FunctionDef) and a.name == b.name, 'same complete function order')
            if a.name != 'main':
                aa, bb = ast.get_source_segment(old_text, a), ast.get_source_segment(new_text, b)
                need(aa == bb, 'unchanged complete function ' + a.name)
                unchanged[a.name] = pin(aa.encode())
    need(set(unchanged) == {'module', 'apply_views', 'graph_observation', 'audit_wire', 'run_case'}, 'all five unchanged complete observers')
    compile(new, str(OUT / 'CHECK_TRAINING4_D7.v1.py'), 'exec')
    worker = put(OUT / 'CHECK_TRAINING4_D7.v1.py', new)
    copied = []
    for name, (size, sha) in M['COPIES'].items():
        raw = read(previous / name, dict(bytes=size, sha256=sha))
        if name.endswith('.py'):
            compile(raw, str(OUT / name), 'exec')
        copied.append(put(OUT / name, raw))
    worker_relation = dict(schema='heptatorch.d7.training4.complete-worker-source-inverse.v1',
        before=dict(path=str(old_path), content=pin(old), source=old_text),
        after=dict(**worker, source=new_text), edits=[dict(before=OLD, after=NEW)],
        whole_inverse=True, complete_unchanged_functions=unchanged,
        unchanged_helpers_outer_and_plan=copied, original_preparer=dict(path=str(parent), content=pin(parent_raw), source=parent_raw.decode()),
        limits=M['LIMITS'], native_executed=False, Torch_executed=False)
    put(OUT / 'COMPLETE_WORKER_RELATION.json', enc(worker_relation))
    op = previous / 'NATIVE_REQUEST.json'
    oldq = read(op, dict(bytes=7538, sha256='8c719fd7814989284080c45b2ddb63dabd3fd7ba497904aea066cab4886d4a5d'))
    original, q = json.loads(oldq), json.loads(oldq)
    need(q['kind'] == 'candidate-native' and q['limits'] == M['LIMITS'] and q['cohort'] == dict(cases=4, stages=52), 'original complete finite cohort and limits')
    old_manifest_raw = read(Path(q['client_manifest']['path']), q['client_manifest']['content'])
    cm_path = CLIENT / 'MANIFEST.json'
    cm_raw = read(cm_path, dict(bytes=3088, sha256='b96b273417603709a098e1c5b2f79f7b0f46b71d07c874fe6c2d59d33db7628d'))
    old_manifest, cm = json.loads(old_manifest_raw), json.loads(cm_raw)
    old_client, client = Path(q['client']) / 'heptatorch', CLIENT / 'client/heptatorch'
    need(len(cm) == 16 and set(cm) == set(old_manifest) == {p.relative_to(client).as_posix() for p in client.rglob('*.py')}, 'complete two client16 populations')
    client_records = []
    for name in cm:
        a, b = read(old_client / name, old_manifest[name]), read(client / name, cm[name])
        client_records.append(dict(name=name, before=pin(a), after=pin(b), whole_bytes_equal=a == b))
        if name != 'optim/lr_scheduler.py':
            need(a == b, 'all15 other complete client files unchanged')
    sa, sb = (old_client / 'optim/lr_scheduler.py').read_text(), (client / 'optim/lr_scheduler.py').read_text()
    old_defs = {n.name: ast.get_source_segment(sa, n) for n in ast.parse(sa).body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    new_defs = {n.name: ast.get_source_segment(sb, n) for n in ast.parse(sb).body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    need(set(new_defs) - set(old_defs) == {'MultiStepLR', 'ConstantLR'}, 'only two additional complete scheduler classes')
    need(all(new_defs[k] == body for k, body in old_defs.items()), 'all original scheduler definitions unchanged')
    marker = '\nclass MultiStepLR(LRScheduler):'
    need(sb.count(marker) == 1, 'single additional scheduler suffix')
    prefix, appended = sb.split(marker, 1)
    edits = [dict(before='', after='from bisect import bisect_right\nfrom collections import Counter\n'),
             dict(before='__all__ = ["LRScheduler", "StepLR", "ExponentialLR", "LinearLR"]', after='__all__ = ["LRScheduler", "StepLR", "ExponentialLR", "LinearLR", "MultiStepLR", "ConstantLR"]')]
    need(prefix.count(edits[0]['after']) == prefix.count(edits[1]['after']) == 1, 'exact scheduler module additions')
    reverse = prefix.replace(edits[0]['after'], '').replace(edits[1]['after'], edits[1]['before'])
    need(reverse == sa, 'whole original scheduler module recovered without any old definition edit')
    cr = dict(schema='heptatorch.d7.training4.complete-client16-inverse.v1', before_manifest=dict(path=q['client_manifest']['path'], content=pin(old_manifest_raw)),
        after_manifest=dict(path=str(cm_path), content=pin(cm_raw)), records=client_records,
        scheduler_before=dict(content=pin(sa.encode()), source=sa), scheduler_after=dict(content=pin(sb.encode()), source=sb),
        module_edits=edits, appended_complete_suffix=marker + appended,
        all15_other_files_equal=True, all_old_scheduler_definitions_equal=True, whole_scheduler_inverse=True)
    put(OUT / 'COMPLETE_CLIENT_RELATION.json', enc(cr))
    bp = D7 / 'native-binding-v1/NATIVE_IMAGE_BINDING.json'
    br = read(bp, dict(bytes=255914, sha256='85a0d44f61bdd8d82f564c9f2eaf685d1d2102640940f2cfe3bb74239f52a337'))
    binding = json.loads(br)
    need(binding['schema'] == 'heptatorch.integrated240d4341.native65-image-binding.v1' and binding['status'] == 'PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING', 'exact complete new D7 schema')
    need(binding['runtime']['content']['sha256'] == NEW and binding['source_counts'] == dict(functions=4671, blocks=45335, instructions=215204, units_planned=64), 'actual new source and full population')
    need(binding['image']['content']['bytes'] == 16384000 and binding['image']['content']['sha256'] == 'dc7da3f55fe58a7ce9512760f89ce2d5bc2e5426822659d5fe13f6cb2f94e9c4', 'actual new D7 image')
    for item in binding['checked_inputs']:
        read(Path(item['path']), item['content'])
    mp = Path('/tmp/heptatorch-root-integrated-runtime-v7/machine-v1/controls/result/REPORT.json')
    mr = read(mp, dict(bytes=141349, sha256='b4df4ccc88b1d903ffcab3fe387223d6c3772f372f190154541aaa4c358e9fee'))
    machine = json.loads(mr)
    tp = D7 / 'machine-process-v1/TERMINAL.json'
    tr = read(tp, dict(bytes=886, sha256='285e0374317e555e28517e5c4cf266b709699c4572f5b8df883260831aa89b92'))
    terminal = json.loads(tr)
    need(machine['status'] == 'PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY' and machine['units_decoded'] == 64 and machine['imported_call_occurrences'] == 27476, 'complete actual new MACHINE64')
    need(machine['native'] == dict(path=binding['image']['path'], **{k: binding['image']['content'][k] for k in ('bytes', 'sha256')}) and machine['original14_limits'] == binding['original14_limits'], 'same new image and original14 caps')
    need(machine['expected_source_counts'] == dict(functions=4671, blocks=45335, instructions=215204, unit_count=64, external_calls=27476), 'same complete source and import census')
    for key in ('all110_files_fully_read', 'all113_package_versions_rechecked', 'all64_call_matrices_recomputed', 'all64_machine_frames_decoded', 'all65_products_fully_read', 'all_inputs_unchanged', 'whole_stack_longest_path_recomputed'):
        need(machine[key] is True, 'original machine gate ' + key)
    need(terminal['status'] == 'PASS' and terminal['exit_code'] == 0 and terminal['stdout_EOF'] is True and terminal['stderr_EOF'] is True and terminal['timed_out'] is False and terminal['wait_returned'] is True, 'actual complete MACHINE terminal')
    q['worker'] = worker
    q['image'] = {k: binding['image'][k] for k in ('path', 'content')}
    q['image_binding'] = dict(path=str(bp), content=pin(br))
    for row in q['control_inputs']:
        p = Path(row['path'])
        if p.parent == previous:
            p = OUT / ('CHECK_TRAINING4_D7.v1.py' if p.name == 'CHECK_TRAINING4_D5.v1.py' else p.name)
        elif p == D5 / 'machine-v2/controls/result/REPORT.json':
            p = mp
        elif p == D5 / 'machine-process-v2/TERMINAL.json':
            p = tp
        row.update(path=str(p), content=pin(read(p)))
    for p in (OUT / 'COMPLETE_CLIENT_RELATION.json', Path(__file__), helper, HERE / 'training4-v1/COMPLETE_PREPARATION_HELPER_RELATION.json'):
        q['control_inputs'].append(dict(path=str(p), content=pin(read(p))))
    q['client'] = str(CLIENT / 'client')
    q['client_manifest'] = dict(path=str(cm_path), content=pin(cm_raw))
    q['plan'] = dict(path=str(OUT / 'LEGAL_TRAINING4_PLAN.json'), content=pin(read(OUT / 'LEGAL_TRAINING4_PLAN.json')))
    q['output'] = str(RESULT)
    q['worker_report_path'] = str(RESULT / 'REPORT.json')
    read(Path(q['reference']['path']), q['reference']['content'])
    need(q['reference']['content']['sha256'] == 'ef15dd4f7f45f3ecd45a62db22d19ebb92749c4cf0a716cde2e613a285bbedf7', 'same complete original19258 reference')
    allowed = {'worker', 'control_inputs', 'image', 'image_binding', 'output', 'plan', 'worker_report_path', 'client', 'client_manifest'}
    need({k: original[k] for k in original if k not in allowed} == {k: q[k] for k in q if k not in allowed}, 'all original options/reference/limits preserved')
    newq = enc(q)
    qr = dict(schema='heptatorch.d7.training4.complete-request-inverse.v1', before=dict(path=str(op), content=pin(oldq), source=oldq.decode()),
        after=dict(content=pin(newq), source=newq.decode()), changed_fields=sorted(k for k in q if q[k] != original[k]), allowed_fields=sorted(allowed),
        all_other_fields_equal=True, limits=M['LIMITS'], original_failures_unchanged=True, reference19258_reexecuted=False,
        machine_report=dict(path=str(mp), content=pin(mr)), machine_terminal=dict(path=str(tp), content=pin(tr)))
    put(OUT / 'COMPLETE_REQUEST_RELATION.json', enc(qr))
    request = put(OUT / 'NATIVE_REQUEST.json', newq)
    total, elapsed = time.process_time() - cpu, time.monotonic() - start
    need(total <= 10 and elapsed <= 15, 'original pure preparation bounds')
    report = dict(status='PASS_PREPARED_NEW_D7_TRAINING4_ONLY', worker=worker, request=request,
        complete_unchanged_functions=unchanged, all15_client_files_equal=True, all_old_scheduler_definitions_equal=True,
        source_input_files_read=len(binding['checked_inputs']), machine_report=qr['machine_report'], machine_terminal=qr['machine_terminal'],
        native_executed=False, Torch_executed=False, CPU_seconds=total, wall_seconds=elapsed,
        preparation_limits=dict(CPU=10, wall=15, AS=256 << 20), application_limits=M['LIMITS'])
    put(OUT / 'PREPARATION_REPORT.json', enc(report))
    signal.alarm(0)
    print(json.dumps(report, sort_keys=True))

if __name__ == '__main__':
    main()
