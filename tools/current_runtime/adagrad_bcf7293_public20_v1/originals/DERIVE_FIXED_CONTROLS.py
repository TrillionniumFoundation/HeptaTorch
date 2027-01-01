#!/usr/bin/env python3
"""Derive the unchanged Adagrad20 algorithm onto one explicitly new source/client."""
import argparse, ast, hashlib, json, os, re, resource, signal, time, traceback
from pathlib import Path

B = Path('/workspace/library-files/heptatorch-execution-cp175')
D = B / 'precision/adagrad-bcf7293-native20-v1'
ORIGINAL = D / 'client-inputs-v1/original-controls'
OLD_RUNTIME = B / 'root-composed-alpha-v1/actual/restored/package/source82/tools/current_runtime/source/runtime.hepta'
NEW_RUNTIME = B / 'owner/adam-lowprecision-rankn-v1/actual-source-v2/result/package/source82/tools/current_runtime/source/runtime.hepta'
OLD_PIN = (15993805, '0b78d42fd8ff0ae4a27224c5828bc89a51464258f36148a2dd116f363c63d937')
NEW_PIN = (16091283, 'bcf7293f6aacc85c64f73a0128e363c8b17679540fa14c3b5ec9b233823b920b')
ORIGINAL_PINS = {
    'CHECK_NATIVE_ADAGRAD20.v1.py': (22129, '5dfaeb912163893102561821bc6bf36eb0266a89600467642bb7f21b2be1be4f'),
    'READ_COMPLETE_ADAGRAD_NATIVE_BINDING.v1.py': (12642, 'f171c652d089904272f6c8968ab1fc578b772fa79218fb550cb5cf1fe0e286dd'),
    'RUN_NATIVE_ADAGRAD20_ONCE.v2.py': (4523, '2edb854f55a94155e70327874083be3c3ce5efee8ab740dc11384659c0a14556'),
    'PROC_EXIT_PIPE_SUPERVISOR.v3.py': (15445, '26bc6800d11dc5f832bdd7e9ec209ab98e791fc9fe7f6cd82ba6a88df80c20e0'),
    'PROC_EXIT_NATIVE_HELPERS.v2.py': (43508, '1fffb931430480a70c57d31b1c4974c50eac401b2048572feb4fb87dcf6b4c13'),
    'ADAGRAD_SCENARIOS.v1.py': (6220, '0ec679df8c6311df6006202e9379a55021218c380f58bcbbabdc8b1dfc0ed3d5'),
}
NEW_PROFILE_TEXT = 'PROFILE_PIN=(29401,"9def2c9ccb7bd1168838ba5f293fcdd3da7ad76b583aa791c84cd313b2ad452d")'
OLD_PROFILE_TEXT = 'PROFILE_PIN=(146024,"66b582c314c535adab55f7d9031de32e64ed6f0b5e2d82bba8c0236c27c470a7")'
NEW_RUNTIME_TEXT = 'RUNTIME_PIN=(16091283,"bcf7293f6aacc85c64f73a0128e363c8b17679540fa14c3b5ec9b233823b920b")'
OLD_RUNTIME_TEXT = 'RUNTIME_PIN=(15913287,"9fa8aa776a03053584c82d4add83faf3b094842c97a0d5bc2557fbb53b4f6263")'
MACHINE_GATE = '  need(binding.get("complete_machine64_actual_admission")is True and binding.get("machine64_source_and_image_bound")is True,"actual complete MACHINE64 of this exact image before new application")\n'

def need(v, m):
    if not v:
        raise AssertionError(m)

def pin(b):
    return dict(bytes=len(b), sha256=hashlib.sha256(b).hexdigest(), git_blob_sha=hashlib.sha1(b'blob ' + str(len(b)).encode() + b'\0' + b).hexdigest())

def enc(x):
    return (json.dumps(x, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()

def put(p, b):
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open('xb') as f:
        need(f.write(b) == len(b), 'whole exclusive write')
    need(p.read_bytes() == b, 'complete readback')

def physical(p):
    s = p.stat()
    return [str(v) for v in (s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns)]

def functions(s):
    matches = list(re.finditer(r'^fn ([A-Za-z0-9_]+)\([^\n]*\n.*?^end\n', s, re.M | re.S))
    out = {m.group(1): m.group(0) for m in matches}
    need(len(out) == len(matches) == len(re.findall(r'^fn ', s, re.M)), 'complete unique function spans')
    return out

def calls(body):
    out = []
    for line in body.splitlines():
        if 'call(' in line:
            attrs = json.loads(line[line.index('{'):])
            need(set(attrs) == {'function'} and isinstance(attrs['function'], str), 'exact named HIA call')
            out.append(attrs['function'])
    return out

def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument('--output', required=True, type=Path)
    a = ap.parse_args()
    a.output.mkdir(parents=True, exist_ok=False)
    resource.setrlimit(resource.RLIMIT_CPU, (10, 10))
    resource.setrlimit(resource.RLIMIT_AS, (268435456, 268435456))
    signal.alarm(15)
    os.nice(max(0, 19-os.nice(0)))
    start, cpu = time.monotonic(), time.process_time()
    report = dict(schema='heptatorch.adagrad20.bcf7293.fixed-control-derivation.v1', status='FAIL', native_executed=False, HIA_VM_executed=False, Torch_executed=False, application_qualification=False)
    inputs = {}
    def read(p, want):
        st = physical(p)
        b = p.read_bytes()
        need((len(b), pin(b)['sha256']) == want and physical(p) == st, 'whole fixed stable input '+str(p))
        inputs[str(p)] = dict(path=str(p), content=pin(b), physical_decimal_strings=st)
        return b
    try:
        originals = {n: read(ORIGINAL/n, p) for n, p in ORIGINAL_PINS.items()}
        worker_before = originals['CHECK_NATIVE_ADAGRAD20.v1.py'].decode()
        binder_before = originals['READ_COMPLETE_ADAGRAD_NATIVE_BINDING.v1.py'].decode()
        relations = []
        def derive(name, before, edits):
            after = before
            rows = []
            for old, new in edits:
                need(old != new and after.count(old) == 1, 'single exact control edit')
                after = after.replace(old, new, 1)
                rows.append(dict(before=old, after=new))
            restored = after
            for e in reversed(rows):
                need(restored.count(e['after']) == 1, 'unique inverse control edit')
                restored = restored.replace(e['after'], e['before'], 1)
            need(restored == before, 'complete original control inverse')
            compile(after, name, 'exec')
            before_nodes = {x.name: ast.get_source_segment(before, x) for x in ast.parse(before).body if isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}
            after_nodes = {x.name: ast.get_source_segment(after, x) for x in ast.parse(after).body if isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}
            need(before_nodes.keys() == after_nodes.keys(), 'all original top-level callable population')
            same = [n for n in before_nodes if before_nodes[n] == after_nodes[n]]
            need(set(before_nodes)-set(same) <= {'main'}, 'all observation/math/protocol functions preserved')
            if name.startswith('CHECK_NATIVE_'):
                need(after_nodes['main'].replace(MACHINE_GATE, '', 1) == before_nodes['main'], 'complete worker main only additive MACHINE admission')
            row = dict(name=name, before=pin(before.encode()), after=pin(after.encode()), before_text=before, after_text=after, edits=rows, whole_inverse=True, unchanged_complete_functions=same)
            relations.append(row)
            put(a.output/'controls'/name, after.encode())
            return after
        worker = derive('CHECK_NATIVE_ADAGRAD20.bcf7293.v1.py', worker_before, [
            (OLD_PROFILE_TEXT, NEW_PROFILE_TEXT), (OLD_RUNTIME_TEXT, NEW_RUNTIME_TEXT),
            ('CLIENT_MANIFEST_PIN=(1787,"5f475a5a1c302919e9161f505397efb1e8d9a040c062fb29d884fa0b771f4753")', 'CLIENT_MANIFEST_PIN=(1787,"dedcd7368ab0e491a3316a6f9480beeff2bf854973c918a70d94758ca5ab25b7")'),
            ('  need((binding["runtime"]["content"]["bytes"],binding["runtime"]["content"]["sha256"])==RUNTIME_PIN,"exact new Adagrad source")\n', MACHINE_GATE+'  need((binding["runtime"]["content"]["bytes"],binding["runtime"]["content"]["sha256"])==RUNTIME_PIN,"exact new Adagrad source")\n'),
        ])
        binder = derive('READ_COMPLETE_ADAGRAD_NATIVE_BINDING.bcf7293.v1.py', binder_before, [
            ('Read completed9fa8aa Adagrad source113/native65 in full;', 'Read completedbcf7293 unified source113/native65 in full;'),
            (OLD_PROFILE_TEXT, NEW_PROFILE_TEXT), (OLD_RUNTIME_TEXT, NEW_RUNTIME_TEXT),
            ('COUNTS=dict(functions=4547,blocks=44589,instructions=210846,units_planned=64)', 'COUNTS=dict(functions=4626,blocks=44972,instructions=212856,units_planned=64)'),
            ('build["complete_core_bodies_matched"]==4547', 'build["complete_core_bodies_matched"]==4626'),
        ])
        unchanged = []
        for name, raw in originals.items():
            if name in ('CHECK_NATIVE_ADAGRAD20.v1.py', 'READ_COMPLETE_ADAGRAD_NATIVE_BINDING.v1.py'):
                continue
            compile(raw, name, 'exec')
            put(a.output/'controls'/name, raw)
            unchanged.append(dict(name=name, content=pin(raw), entire_bytes_unchanged=True))
        put(a.output/'COMPLETE_CONTROL_INVERSES.json', enc(dict(schema='heptatorch.adagrad20.bcf7293.complete-controls.v1', relations=relations, unchanged=unchanged, original_observation_functions_unchanged=True, original_scenario_and_supervisor_v3_unchanged=True, old_unused_binder_constants_retained_without_treating_them_as_active_bindings=True)))
        old_raw, new_raw = read(OLD_RUNTIME, OLD_PIN), read(NEW_RUNTIME, NEW_PIN)
        old, new = functions(old_raw.decode()), functions(new_raw.decode())
        need(len(old)==4588 and len(new)==4626, 'whole declared source populations')
        roots = ['adagrad_public_dispatch_v1', 'adagrad_public_state_command_v1', 'adagrad_public_state_bind_v1', 'adagrad_public_discard_state_v1']
        need(all(old[n] == new[n] for n in roots), 'four complete alpha-repaired Adagrad public HIA bodies unchanged')
        todo, seen = list(roots), set()
        while todo:
            name = todo.pop()
            if name in seen:
                continue
            need(name in new, 'complete named HIA closure')
            seen.add(name)
            todo.extend(calls(new[name]))
        rows = [dict(name=n, before=pin(old[n].encode()) if n in old else None, after=pin(new[n].encode()), callees=calls(new[n]), entire_body_same=old.get(n)==new[n]) for n in sorted(seen)]
        changed = [dict(name=r['name'], before_text=old.get(r['name']), after_text=new[r['name']], before=r['before'], after=r['after']) for r in rows if not r['entire_body_same']]
        need(len(seen)==812 and len(changed)==10, 'complete original/new reachable source census')
        need({x['name'] for x in changed if x['before_text'] is not None} == {'adam_public_state_tensor_r46_v1','owned_adam_new_step'}, 'explicit two shared body changes, not silently inherited equality')
        source_relation = dict(schema='heptatorch.adagrad20.bcf7293.full-reachable-source-relation.v1', before=pin(old_raw), after=pin(new_raw), before_functions=4588, after_functions=4626, exact_public_bodies=[dict(name=n,source=new[n],content=pin(new[n].encode())) for n in roots], complete_reachable_functions=rows, shared_or_new_changes=changed, root_public_bodies_byte_identical=True, complete_reachable_bodies_byte_identical=False, runtime_and_Owner_equivalence_claimed=False, native_application_required=True, static_scope='Whole byte relationships and explicit complete named call closure only; lowprecision shared additions do not inherit application qualification.')
        put(a.output/'COMPLETE_HIA_SOURCE_RELATION.json', enc(source_relation))
        for row in inputs.values():
            p=Path(row['path'])
            need(physical(p)==row['physical_decimal_strings'] and pin(p.read_bytes())==row['content'], 'all source/control originals stable at final read')
        report.update(status='PASS_NEW_FIXED_CONTROLS_AND_COMPLETE_SOURCE_RELATIONS_ONLY', inputs=list(inputs.values()), control_relations=2, whole_control_edits=sum(len(r['edits']) for r in relations), untouched_controls=unchanged, source_closure_functions=812, exact_public_bodies=4, changed_existing_reachable_bodies=2, new_reachable_bodies=8, worker=pin(worker.encode()), binder=pin(binder.encode()))
    except BaseException as ex:
        report['failure']=dict(type=type(ex).__name__,message=str(ex),traceback=traceback.format_exc())
    report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU=10,wall=15,outer=20,AS=268435456,nice=19))
    if report['status'].startswith('PASS_') and (report['CPU_seconds']>10 or report['wall_seconds']>15):
        report['semantic_status']=report['status'];report['status']='FAIL_OBSERVED_ORIGINAL_RESOURCE_BOUND'
    put(a.output/'REPORT.json',enc(report))
    print(json.dumps({k:report.get(k) for k in ('status','CPU_seconds','wall_seconds','whole_control_edits','source_closure_functions','failure')}),flush=True)
    return 0 if report['status'].startswith('PASS_') else 1

if __name__=='__main__':
    raise SystemExit(main())
