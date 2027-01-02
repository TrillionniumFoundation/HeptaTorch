#!/usr/bin/env python3
"""One complete source-only mean contribution patch; no HIA/native execution."""
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import resource
import signal
import sys
import time
import traceback
import types
import zlib

sys.dont_write_bytecode = True
ROOT = Path('/workspace/library-files/heptatorch-execution-cp175/owner/f32-mean-initial-gradient-version-v1')
PARENT = Path('/tmp/heptatorch-owner-mean-d5-recovery-v1/exact-d5')
EVIDENCE = Path('/workspace/library-files/heptatorch-execution-cp175/precision/f32-sum-boundary-v1')
TARGET = 'expm1_previous_incoming_describe'
RUNTIME = 'source82/tools/current_runtime/source/runtime.hepta'
UNIT = 'source82/tools/current_runtime/source/units/scan3920v1_02.hepta'
ENTRY_PIN = {'bytes': 11421, 'sha256': '9854f5444f7fb3a213892d24676b6158e1833f593efef376f834f6c821a9d52e'}
RUNTIME_PIN = {'bytes': 16212284, 'sha256': 'e5b9115d6d3a8bccdcbc108ba9c4932361804274a3568a2dda4ae809934f9fc2'}
UNIT_PIN = {'bytes': 496398, 'sha256': '7b6e4b67d7a1b63c22adff3971bfd532a3d7deabbbea94230d428e0385c17ce5'}
OLD = '  branch sign_frac_owned prelu_weight_layout() b31(v306)\n'
NEW = ('  real_mean_owned_kind:u64 = const() {"value":63324}\n'
       '  real_mean_owned:bool = compare.eq(v311,real_mean_owned_kind)\n'
       '  real_mean_or_previous_owned:bool = bool.or(sign_frac_owned,real_mean_owned)\n'
       '  branch real_mean_or_previous_owned prelu_weight_layout() b31(v306)\n')
CONTEXT = [TARGET, 'sd_mean_tensor_r46_v1', 'capacity_f32_sd_reduce_tensor_body_r46_v1',
    'sd_validate_metadata', 'sd_backward', 'gadd', 'incoming_gadd', 'gradient_finish',
    'incoming_describe', 'incoming_merge_edge', 'tanhshrink_previous_incoming_merge_edge',
    'silu_inplace_previous_incoming_merge_edge_v1', 'incoming_construct',
    'dview_previous_incoming_construct', 'toggle_previous_incoming_construct',
    'to_zero_factory_incoming', 'native_gradient_layout_previous_gradient_accumulate_v1',
    'incoming_adopt_gradient', 'incoming_version_bump']

def need(v, message):
    if not v:
        raise AssertionError(message)

def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest(),
            'git_blob_sha': hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()}

def same(raw, expected):
    p = pin(raw)
    need(all(p[k] == v for k, v in expected.items()), 'whole input pin mismatch')

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()

def save(root, name, raw):
    p = root / name
    with p.open('xb') as f:
        need(f.write(raw) == len(raw), 'short output write')
    need(p.read_bytes() == raw, 'complete output readback')
    return pin(raw)

def defs(raw):
    result = {}
    for block in re.split(rb'(?=^fn )', raw, flags=re.M):
        if not block.startswith(b'fn '):
            continue
        m = re.match(rb'fn ([A-Za-z0-9_]+)\(', block)
        need(m is not None, 'function name')
        name = m[1].decode()
        need(name not in result, 'duplicate function')
        result[name] = block.rstrip() + b'\n'
    return result

def physical(v):
    return dict(zip(('dev', 'ino', 'mode', 'nlink', 'size', 'mtime_ns', 'ctime_ns'), map(str, v)))

def main():
    wall0, cpu0 = time.monotonic(), time.process_time()
    resource.setrlimit(resource.RLIMIT_AS, (256 << 20, 256 << 20))
    resource.setrlimit(resource.RLIMIT_CPU, (10, 10))
    os.nice(max(0, 19 - os.getpriority(os.PRIO_PROCESS, 0)))
    def timeout(*unused):
        raise TimeoutError('original 15 second source alarm')
    signal.signal(signal.SIGALRM, timeout)
    signal.alarm(15)
    out = ROOT / 'actual-source-v1'
    out.mkdir(exist_ok=False)
    report = {'schema': 'heptatorch.f32-mean.owned-first-gradient-source.v1', 'status': 'FAIL',
        'limits': {'CPU': 10, 'wall': 15, 'AS': 256 << 20, 'nice': 19},
        'native_HIA_VM_Torch_executed': False, 'whole_Owner_first_trap_proved': False,
        'new_physical113_ENTRY_qualification': False, 'hard_cgroup_qualification': False}
    try:
        entry = (PARENT / 'ENTRY.py').read_bytes(); same(entry, ENTRY_PIN)
        E = types.ModuleType('_fixed_D5_entry'); E.__file__ = str(PARENT / 'ENTRY.py')
        exec(compile(entry, E.__file__, 'exec'), E.__dict__)
        c = E.load(PARENT / 'package'); B = c['builder']
        runtime, unit = c['data'][RUNTIME], c['data'][UNIT]
        same(runtime, RUNTIME_PIN); same(unit, UNIT_PIN)
        before_unit = B.parse_source(unit, unit=True)
        before = before_unit['definitions'][TARGET]
        need(before.count(OLD.encode()) == 1 and b'real_mean_' not in before, 'unique branch and fresh SSA names')
        after = before.replace(OLD.encode(), NEW.encode())
        need(after.replace(NEW.encode(), OLD.encode()) == before, 'full function inverse')
        need(before.splitlines()[0] == after.splitlines()[0], 'public signature unchanged')
        need(before.count(b' = ') + 3 == after.count(b' = ') and
             before.count(b'\nblock ') == after.count(b'\nblock '), 'exact three total operations')
        call_lines = lambda body: [line for line in body.splitlines() if b' = call(' in line]
        need(call_lines(before) == call_lines(after), 'all calls and effect order unchanged')
        need(runtime.count(before) == unit.count(before) == 1, 'complete function exact membership')
        new_runtime, new_unit = runtime.replace(before, after), unit.replace(before, after)
        need(new_runtime.replace(after, before) == runtime and new_unit.replace(after, before) == unit,
             'full runtime and unit inverse')
        old_defs, new_defs = defs(runtime), defs(new_runtime)
        need(old_defs.keys() == new_defs.keys() and len(old_defs) == 4668, 'whole core population')
        need(all(old_defs[n] == new_defs[n] for n in old_defs if n != TARGET), 'all 4667 other bodies unchanged')
        for n in CONTEXT:
            need(n in old_defs, 'complete context: ' + n)
        direct_callers = sorted(n for n, body in old_defs.items()
            if TARGET.encode() in B.CALL.findall(body))
        need(all(old_defs[n] == new_defs[n] for n in direct_callers), 'all direct callers unchanged')
        manifest = E.parse(c['data'][c['profile']['source_manifest']])
        manifest['name'] = 'f32-mean-owned-first-gradient-source-only-v1'
        manifest.pop('expected_native_sha256', None)
        manifest['runtime']['sha256'] = pin(new_runtime)['sha256']
        manifest['runtime']['instructions'] += 3
        found = 0
        for row in manifest['units']:
            if row['name'] == 'scan3920v1_02':
                row['sha256'] = pin(new_unit)['sha256']; row.pop('expected_object_sha256', None); found += 1
        need(found == 1, 'one changed unit')
        changes = {RUNTIME: new_runtime, UNIT: new_unit}
        def bind(path, expected=None):
            name = E.clean(path).relative_to(c['package']).as_posix()
            need(name in c['data'], 'declared original complete input')
            raw = changes.get(name, c['data'][name])
            need(expected is None or pin(raw)['sha256'] == expected, 'candidate source pin')
            return raw
        _, units, summary = B.check_sources(manifest,
            (c['package'] / c['profile']['source_manifest']).parent, bind)
        need({k: summary[k] for k in ('functions','blocks','instructions','units_planned')} ==
             {'functions':4668,'blocks':45290,'instructions':215009,'units_planned':64}, 'exact complete candidate counts')
        rows = []; imported_calls = 0
        for mr, raw, parsed in units:
            name = 'source82/tools/current_runtime/source/' + mr['path']
            old_raw = c['data'][name]
            if mr['name'] != 'scan3920v1_02':
                need(old_raw == raw, 'other 63 complete units unchanged')
            else:
                need(all(before_unit[k] == parsed[k] for k in ('imports','exports','signatures')), 'unit ABI/imports/exports unchanged')
                need(parsed['instructions'] == before_unit['instructions'] + 3 and
                     parsed['blocks'] == before_unit['blocks'], 'target source bounds delta')
            calls = sum(sum(target.decode() in parsed['imports'] for target in B.CALL.findall(body))
                        for body in parsed['definitions'].values())
            imported_calls += calls
            rows.append({'name':mr['name'], 'before':pin(old_raw), 'after':pin(raw),
                         'functions':len(parsed['signatures']), 'blocks':parsed['blocks'],
                         'instructions':parsed['instructions'], 'imported_call_instructions':calls})
        need(imported_calls == 27456, 'imported call census unchanged')
        E.recheck(c); need((PARENT / 'ENTRY.py').read_bytes() == entry, 'original ENTRY stable')
        patch = {'schema':'heptatorch.complete-function-patch.v1',
            'parent_runtime':pin(runtime), 'candidate_runtime':pin(new_runtime),
            'changed':{TARGET:{'before':before.decode(), 'after':after.decode(),
                'before_pin':pin(before), 'after_pin':pin(after)}}, 'additions':{},
            'edits':[{'before':OLD,'after':NEW,'occurrences':1}],
            'unit':UNIT, 'unit_before':pin(unit),'unit_after':pin(new_unit),
            'instruction_delta':3,'block_delta':0,'import_delta':0,
            'all_original14_limits':c['profile']['original14_limits'],
            'semantic_scope':'kind 63324 is computed owned F32 mean contribution; original incoming contract, adoption, numerical loops, existing-gradient accumulation and all other kind decisions remain unchanged',
            'candidate_HIA_VM_native_or_public_API_executed':False}
        patch_pin = save(out,'PATCH.json',encode(patch))
        save(out,'BEFORE.hepta',before); save(out,'AFTER.hepta',after)
        save(out,'UNIT02.before.hepta',unit); save(out,'UNIT02.after.hepta',new_unit)
        save(out,'candidate.manifest.json',encode(manifest))
        context = {n:old_defs[n].decode() for n in sorted(set(CONTEXT + direct_callers))}
        context_pin = save(out,'COMPLETE_CONTEXT.json',encode(context))
        proof = {'patch':patch,'complete_unit_before':unit.decode(),'complete_unit_after':new_unit.decode(),
            'source_summary':summary,'all64':rows,'all4667_other_function_bodies_equal':True,
            'direct_callers_unchanged':direct_callers,'imported_calls':imported_calls,
            'original_inputs':[{**pin(raw),'path':name,'new_physical_identity':physical(c['versions'][name])}
                               for name,raw in sorted(c['data'].items())]}
        proof_raw = encode(proof); compressed = zlib.compress(proof_raw,9)
        save(out,'COMPLETE_SOURCE_RELATION.json.zlib',compressed)
        proof_pin = save(out,'COMPLETE_SOURCE_RELATION.zlib.json',encode({'decoded':pin(proof_raw),
            'compressed':pin(compressed),'zlib_base64':base64.b64encode(compressed).decode()}))
        save(out,'ALL64_SOURCE_REPORT.json',encode({'summary':summary,'units':rows,'imported_calls':imported_calls}))
        report.update(status='PASS_COMPLETE64_SOURCE_ONLY_CANDIDATE',patch=patch_pin,context=context_pin,
            proof_carrier=proof_pin,parent_ENTRY=pin(entry),parent_runtime=pin(runtime),
            candidate_runtime=pin(new_runtime),candidate_unit02=pin(new_unit),source=summary,
            all113_original_inputs_unchanged=True,all4667_other_function_bodies_unchanged=True,
            other63_units_unchanged=True,all_original14_limits=c['profile']['original14_limits'],
            imported_calls=imported_calls,source_envelope_ABI_DAG_checked=True,
            native_semantic_typecheck_executed=False,actual_case31_regression_executed=False)
    except BaseException:
        report['traceback'] = traceback.format_exc()
    report['CPU_seconds'] = time.process_time()-cpu0
    report['wall_seconds'] = time.monotonic()-wall0
    report['actual_RLIMIT_CPU'] = list(resource.getrlimit(resource.RLIMIT_CPU))
    report['actual_RLIMIT_AS'] = list(resource.getrlimit(resource.RLIMIT_AS))
    if report['CPU_seconds'] > 10 or report['wall_seconds'] > 15:
        report['status'] = 'FAIL_RESOURCE'
    save(out,'REPORT.json',encode(report)); signal.alarm(0)
    print(json.dumps({k:report[k] for k in ('status','CPU_seconds','wall_seconds')}),flush=True)
    return 0 if report['status']=='PASS_COMPLETE64_SOURCE_ONLY_CANDIDATE' else 1

if __name__ == '__main__':
    raise SystemExit(main())
