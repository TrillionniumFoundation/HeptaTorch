#!/usr/bin/env python3
"""Combine fixed StepLR and graph metadata increments through the original source gate."""
import argparse
import copy
import hashlib
import json
import re
import signal
import sys
import time
import traceback
import types
import zlib
from pathlib import Path

sys.dont_write_bytecode = True
COMMON = Path('/workspace/library-files/heptatorch-execution-cp175/owner/adam-lowprecision-rankn-v1/CONSTRUCT_COMPLETE113.v2.py')
COMMON_PIN = {'bytes': 14309, 'sha256': '26b9f4c49f00a62dff4ed5c97720b824877f49d3204ee0713583af73d4499929'}
OPT_ENTRY = {'bytes': 11421, 'sha256': '284a87647df044b555d3489af0b2fb858af1cafc0549ae5b6ccfb6bb9f40cddb'}
OPT_PROFILE = {'bytes': 43232, 'sha256': '5ab554f5939f7e60f0980d3e409b235dea71781f196fb1e559744a7663fdc2d9'}
OPT_RUNTIME = {'bytes': 16159752, 'sha256': '6ced6faa98b2aaf71129ecaf67e1fb6a8e19bd25b287506ceb98d1422de4d1a0'}
GRAPH_ENTRY = {'bytes': 11421, 'sha256': '1145d195d05b0c8ffcfef74a15d42ecbba469b2eba86931ca6a919b05304151d'}
GRAPH_PROFILE = {'bytes': 42287, 'sha256': '3cb08d26c09ad062ba19c3c0377ae6e98479ee1b72db60fcdf6ce043b7db663d'}
BASE_RUNTIME = {'bytes': 16107085, 'sha256': 'e157e6931a62bd284e3902aa0fb024cc03f646a029c8f77367382f8f442c1719'}
GRAPH_CHANGED = {'capacity_graph_classification_shared_r46_v1', 'native_f32_graph_arity_r46_v1', 'native_f32_owned_graph_query_r46_v1'}
OPT_CHANGED = {'command', 'sgd_scalar64_command_v1', 'r56_sgd_shared_call_9_v1'}
OPT_ADDED = {'steplr_log_at_v1', 'steplr_big_times_i64_v1', 'steplr_big_multiply_v1', 'steplr_big_to_f64_v1', 'steplr_power_integer_v1', 'steplr_values_v1', 'steplr_i64_multiply_v1', 'steplr_state_v1', 'steplr_mul64_v1', 'steplr_value_v1', 'steplr_big_power_v1', 'steplr_floor_magnitude_v1', 'steplr_typed_multiply_v1', 'steplr_command_v1'}
RUNTIME = 'source82/tools/current_runtime/source/runtime.hepta'
MANIFEST = 'source82/tools/current_runtime/source/manifest.json'
UNITS = 'source82/tools/current_runtime/source/units/'
NAME = 'current4648-steplr-rrelu-variable-cat-stack-v1'


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ('optimizer-package', 'optimizer-entry', 'graph-package', 'graph-entry', 'base-runtime', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    common_raw = COMMON.read_bytes()
    assert len(common_raw) == COMMON_PIN['bytes'] and hashlib.sha256(common_raw).hexdigest() == COMMON_PIN['sha256']
    C = types.ModuleType('fixed_complete113_helpers')
    C.__file__ = str(COMMON)
    exec(compile(common_raw, str(COMMON), 'exec'), C.__dict__)
    C.cap()
    start, cpu = time.monotonic(), time.process_time()
    out = args.output.resolve()
    report = {'schema': 'heptatorch.integrated.steplr-rrelu-join.complete113.v1', 'status': 'FAIL',
              'source_only': True, 'native_or_VM_or_Torch_executed': False,
              'original_source_limits': {'CPU': 60, 'wall': 90, 'AS': 2147483648}}
    try:
        C.need(not out.exists(), 'fresh integrated source identity')
        C.need(all(out not in p.resolve().parents and p.resolve() not in out.parents for p in (args.optimizer_package, args.graph_package)), 'independent immutable source parents')
        out.mkdir(parents=True)
        oe = C.safe_read(args.optimizer_entry, OPT_ENTRY)
        ge = C.safe_read(args.graph_entry, GRAPH_ENTRY)
        base = C.safe_read(args.base_runtime, BASE_RUNTIME)
        O = C.module(oe, 'fixed_optimizer_entry', args.optimizer_entry)
        G = C.module(ge, 'fixed_graph_entry', args.graph_entry)
        C.need(O.EXPECTED_PROFILE == OPT_PROFILE and G.EXPECTED_PROFILE == GRAPH_PROFILE, 'both fixed whole profile bindings')
        oc, gc = O.load(args.optimizer_package), G.load(args.graph_package)
        C.need(len(oc['data']) == len(gc['data']) == 113, 'two complete113 populations')
        osr, gsr = O.check(oc), G.check(gc)
        C.same(oc['data'][RUNTIME], OPT_RUNTIME, 'fixed complete optimizer runtime')
        B = oc['builder']
        bd = B.parse_source(base)['definitions']
        od = B.parse_source(oc['data'][RUNTIME])['definitions']
        gp = B.parse_source(gc['data'][RUNTIME])
        gd = gp['definitions']
        C.need(set(gd) == set(bd) and len(bd) == 4634, 'graph retains all original definitions')
        C.need(set(od) == set(bd) | OPT_ADDED and len(od) == 4648, 'optimizer adds only fourteen declared functions')
        C.need({n for n in bd if gd[n] != bd[n]} == GRAPH_CHANGED, 'exact three graph metadata bodies')
        C.need({n for n in bd if od[n] != bd[n]} == OPT_CHANGED, 'exact three optimizer dispatcher/config bodies')
        C.need(not GRAPH_CHANGED & OPT_CHANGED, 'source changes are disjoint')
        C.need(gp['blocks'] == 45035 and gp['instructions'] == 213151, 'fixed variable-parent source census')
        for name, body in bd.items():
            signature = B.signature(B.HEADER.match(body))
            C.need(B.signature(B.HEADER.match(od[name])) == signature == B.signature(B.HEADER.match(gd[name])), 'all original ABI signatures retained')
        data = dict(oc['data'])
        changed_members = {RUNTIME}
        body_relations = []
        for name in sorted(GRAPH_CHANGED):
            before, after = od[name], gd[name]
            C.need(before == bd[name], 'optimizer preserves original graph preimage')
            old_calls, new_calls = B.CALL.findall(before), B.CALL.findall(after)
            if name == 'native_f32_graph_arity_r46_v1':
                getw = b'r43_local_getw_scan3920v1_27'
                C.need(old_calls == [b'dptr', getw] and new_calls == old_calls + [getw] * 4, 'exact original two calls followed by four bounded join reads')
            else:
                C.need(old_calls == new_calls, 'other graph bodies preserve complete ordered calls')
            C.need(data[RUNTIME].count(before) == 1, 'one complete runtime body')
            data[RUNTIME] = data[RUNTIME].replace(before, after)
            locations = [p for p in data if p.startswith(UNITS) and p.endswith('.hepta') and before in data[p]]
            C.need(len(locations) == 1 and data[locations[0]].count(before) == 1, 'one owning unit body')
            unit = locations[0]
            data[unit] = data[unit].replace(before, after)
            changed_members.add(unit)
            body_relations.append({'name': name, 'unit': unit, 'before': before.decode(), 'after': after.decode(),
                                   'before_pin': C.pin(before), 'after_pin': C.pin(after)})
        inverse = data[RUNTIME]
        for row in reversed(body_relations):
            before, after = row['before'].encode(), row['after'].encode()
            C.need(inverse.count(after) == 1, 'one inverse runtime body')
            inverse = inverse.replace(after, before)
        C.need(inverse == oc['data'][RUNTIME], 'whole optimizer runtime inverse')
        np = B.parse_source(data[RUNTIME])
        C.need(set(np['definitions']) == set(od), 'complete merged definition set')
        for name, body in od.items():
            C.need(np['definitions'][name] == (gd[name] if name in GRAPH_CHANGED else body), 'every merged body matches its exact source')
        expected_counts = {'functions': 4648, 'blocks': 45170, 'instructions': 214131, 'units_planned': 64}
        C.need({**{k: np[k] for k in ('functions', 'blocks', 'instructions')}, 'units_planned': 64} == expected_counts, 'independent complete merged census')
        census = []
        for name in sorted(p for p in data if p.startswith(UNITS) and p.endswith('.hepta')):
            unit = B.parse_source(data[name], unit=True)
            C.need(len(unit['signatures']) <= 256 and unit['blocks'] <= 2560 and unit['instructions'] <= 8192, 'original per-unit declaration/block/instruction caps')
            census.append({'path': name, 'content': C.pin(data[name]), 'declarations': len(unit['signatures']),
                           'functions': len(unit['definitions']), 'blocks': unit['blocks'], 'instructions': unit['instructions']})
        C.need(len(census) == 64, 'all64 original source units')
        manifest = O.parse(data[MANIFEST])
        manifest['name'] = NAME
        manifest.pop('expected_native_sha256', None)
        manifest['runtime'] = {'path': 'runtime.hepta', 'sha256': C.pin(data[RUNTIME])['sha256'], **{k: np[k] for k in ('functions', 'blocks', 'instructions')}}
        for row in manifest['units']:
            row['sha256'] = C.pin(data[UNITS + row['path'].split('/')[-1]])['sha256']
            row.pop('expected_object_sha256', None)
        data[MANIFEST] = C.dump(manifest)
        changed_members.add(MANIFEST)
        profile = copy.deepcopy(oc['profile'])
        profile['name'] = NAME
        profile['expected_native_sha256'] = None
        profile['source_counts'] = expected_counts
        profile['source_derivation'] = {'schema': 'heptatorch.integrated.steplr-rrelu-variable-join.source.v1',
            'optimizer_profile': OPT_PROFILE, 'optimizer_runtime': OPT_RUNTIME,
            'graph_profile': GRAPH_PROFILE, 'graph_runtime': C.pin(gc['data'][RUNTIME]), 'base_runtime': BASE_RUNTIME,
            'optimizer_parent_derivation': oc['profile']['source_derivation'],
            'graph_parent_derivation': gc['profile']['source_derivation'], 'generator': C.pin(Path(__file__).read_bytes()),
            'disjoint_old_changed_function_sets': [sorted(OPT_CHANGED), sorted(GRAPH_CHANGED)],
            'all_original_ABIs_unchanged': True, 'optimizer_functions_unchanged': True,
            'graph_call_delta': {'native_f32_graph_arity_r46_v1': ['r43_local_getw_scan3920v1_27'] * 4},
            'other_graph_ordered_calls_unchanged': True,
            'compact_toolchain_and_all14_limits_unchanged': True, 'native_qualification_inherited': False}
        for name in profile['files']:
            profile['files'][name] = C.pin(data[name])
        data['PROFILE.json'] = C.dump(profile)
        changed_members.add('PROFILE.json')
        expected = C.pin(data['PROFILE.json'])
        entry = re.sub(rb'^EXPECTED_PROFILE = .*\n', b'EXPECTED_PROFILE = ' + json.dumps(expected, separators=(',', ':')).encode() + b'\n', oe, count=1, flags=re.M)
        neutral = lambda b: re.sub(rb'^EXPECTED_PROFILE = .*\n', b'EXPECTED_PROFILE = PIN\n', b, count=1, flags=re.M)
        C.need(neutral(entry) == neutral(oe), 'only source profile pin changes in ENTRY')
        for name, body in sorted(data.items()):
            C.write(out / 'package' / name, body)
        C.write(out / 'ENTRY.py', entry)
        N = C.module(entry, 'integrated_entry', out / 'ENTRY.py')
        nc = N.load(out / 'package')
        nsr = N.check(nc)
        C.need(len(data) == len(nc['data']) == 113, 'complete merged physical113')
        C.need({n for n in data if data[n] != oc['data'][n]} == changed_members, 'exact changed member set')
        C.need(profile['original14_limits'] == oc['profile']['original14_limits'] == gc['profile']['original14_limits'] == B.LIMITS, 'all14 original limits')
        C.need(profile['toolchain'] == oc['profile']['toolchain'] and profile['original_supervised_gate'] == oc['profile']['original_supervised_gate'], 'same compact compiler and native process bounds')
        O.recheck(oc)
        G.recheck(gc)
        N.recheck(nc)
        C.need(C.safe_read(args.optimizer_entry) == oe and C.safe_read(args.graph_entry) == ge and C.safe_read(args.base_runtime) == base and C.safe_read(COMMON) == common_raw, 'all complete source inputs unchanged')
        proof = {'schema': 'heptatorch.integrated.complete-source-inverses.v1', 'base_runtime': BASE_RUNTIME,
            'optimizer_runtime': OPT_RUNTIME, 'graph_runtime': C.pin(gc['data'][RUNTIME]), 'runtime': C.pin(data[RUNTIME]),
            'body_relations': body_relations, 'whole_runtime_inverse_equal': True,
            'all_other4645_optimizer_function_bodies_unchanged': True, 'all4648_ABIs_unchanged': True,
            'changed_members': sorted(changed_members),
            'complete_changed_members': {n: {'before': oc['data'][n].decode(), 'after': data[n].decode()} for n in sorted(changed_members - {RUNTIME})},
            'entry_before': oe.decode(), 'entry_after': entry.decode(), 'complete64_census': census,
            'all113_before': [{'path': n, **C.pin(b)} for n, b in sorted(oc['data'].items())],
            'all113_after': [{'path': n, **C.pin(b)} for n, b in sorted(data.items())],
            'source_checks': {'optimizer': osr, 'graph': gsr, 'merged': nsr}}
        raw = C.dump(proof)
        packed = zlib.compress(raw, 6)
        C.need(zlib.decompress(packed) == raw, 'whole source relation lossless inverse')
        C.write(out / 'COMPLETE_SOURCE_RELATION.json.zlib', packed)
        C.write(out / 'ALL64_CENSUS.json', C.dump(census))
        C.write(out / 'SOURCE_REPORT.json', C.dump(nsr))
        used, elapsed = time.process_time() - cpu, time.monotonic() - start
        C.need(used <= 60 and elapsed <= 90, 'original complete source gate envelope')
        report.update(status='PASS_COMPLETE113_INTEGRATED_SOURCE_ONLY', functions=4648, blocks=45170, instructions=214131,
            units=64, runtime=C.pin(data[RUNTIME]), profile=expected, entry=C.pin(entry),
            changed_functions=sorted(GRAPH_CHANGED), changed_members=sorted(changed_members),
            relation={'encoded': C.pin(packed), 'decoded': C.pin(raw)}, all_original14_limits=profile['original14_limits'],
            all113_final_whole_reads=True, actual_CPU_seconds=used, actual_wall_seconds=elapsed)
        C.write(out / 'REPORT.json', C.dump(report))
        signal.alarm(0)
        print(json.dumps(report, sort_keys=True), flush=True)
        return 0
    except BaseException as exc:
        report.update(error_type=type(exc).__name__, error=str(exc), traceback=traceback.format_exc(),
                      actual_CPU_seconds=time.process_time() - cpu, actual_wall_seconds=time.monotonic() - start)
        if out.is_dir() and not (out / 'REPORT.json').exists():
            C.write(out / 'REPORT.json', C.dump(report))
        print(json.dumps(report, sort_keys=True), file=sys.stderr, flush=True)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
