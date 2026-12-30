"""Pure data binding for the already frozen first native phase.

Call only with the real complete INSTALL report and its durable receipt row.
This helper starts no process, reads or writes no file, and adds no ZIP gate.
It does not attest execution; it checks the supplied bytes and produces exact
reversible request data for the existing RUN_BIND_PHASE.py.
"""
import copy
import hashlib
import json

ROOT = '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1'
REQUEST = {'bytes': 422, 'sha256': 'af46115fbec7b9a3bbb93329b947daa182f9774b29bf912cb4a9def6d743a330'}
LAUNCH = {'bytes': 1015, 'sha256': 'e5a9fd4c7097f93defd65c46b36fcb5d01fbfa0d4af2dc741dfac626be377401'}

def need(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}

def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode('utf-8')

def parse(raw):
    def pairs(rows):
        d = {}
        for k, v in rows:
            need(k not in d, 'duplicate JSON key')
            d[k] = v
        return d
    return json.loads(raw.decode('utf-8', 'strict'), object_pairs_hook=pairs,
                      parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))

def inverse(before, after, paths):
    a, b = parse(before), parse(after)
    restored, forward = copy.deepcopy(b), copy.deepcopy(a)
    edits = []
    for path in paths:
        old, new, rp, fp = a, b, restored, forward
        for key in path[:-1]:
            old, new, rp, fp = old[key], new[key], rp[key], fp[key]
        leaf = path[-1]
        need(old[leaf] != new[leaf], 'changed declared data leaf')
        edits.append({'path': path, 'before': old[leaf], 'after': new[leaf]})
        rp[leaf], fp[leaf] = old[leaf], new[leaf]
    need(enc(restored) == before and enc(forward) == after, 'exact full forward and reverse metadata bytes')
    return {'schema': 'r54.c8fd.puretype.first-native-actual-install-binding-inverse.v1',
            'before': {**pin(before), 'whole_utf8': before.decode()},
            'after': {**pin(after), 'whole_utf8': after.decode()},
            'edits': edits, 'whole_forward_equal': True, 'whole_reverse_equal': True}

def derive(installation_raw, installation_row, original_request, original_launch):
    need(type(installation_row) is dict and set(installation_row) == {'path', 'bytes', 'sha256'}, 'real complete installation row required')
    need(installation_row['path'] == ROOT + '/MATERIALIZATION_REPORT.json', 'exact original installation output path')
    need(type(installation_row['bytes']) is int and 0 <= installation_row['bytes'] <= 1048576,
         'bounded original complete installation report')
    need(type(installation_raw) is bytes and pin(installation_raw) == {k: installation_row[k] for k in ('bytes', 'sha256')}, 'entire actual installation bytes')
    need(pin(original_request) == REQUEST and pin(original_launch) == LAUNCH, 'both original frozen first-native templates')
    report, request, launch = parse(installation_raw), parse(original_request), parse(original_launch)
    need(report['status'] == 'PASS_EXACT_CURRENT_CONTROL_MATERIALIZATION_ONLY' and report['root'] == ROOT,
         'same native binder actual-installation gate')
    need(launch['stdin'].encode() == original_request, 'original full request is launch stdin')
    need(request['ready'] is False and request['factory_request'] == {
        'schema': 'r54.c8fd.puretype-bind-actual-inputs.v1', 'ready': False,
        'phase': 'native', 'report': None, 'terminal': None, 'summary': None}, 'original closed unbound native request')
    need(request['phase'] == 'native' and request['resource'] == {
        'cpu_seconds': 30, 'wall_alarm_seconds': 60, 'outer_timeout_seconds': 65, 'memory_max_bytes': 536870912}, 'original binding resource declaration')
    ready = copy.deepcopy(request)
    ready['ready'] = True
    ready['factory_request']['ready'] = True
    ready['factory_request']['report'] = dict(installation_row)
    ready_raw = enc(ready)
    bound_launch = copy.deepcopy(launch)
    bound_launch['stdin'] = ready_raw.decode()
    launch_raw = enc(bound_launch)
    request_inverse = inverse(original_request, ready_raw, [['ready'], ['factory_request', 'ready'], ['factory_request', 'report']])
    launch_inverse = inverse(original_launch, launch_raw, [['stdin']])
    return {
        'BIND_NATIVE_REQUEST.ready.json': ready_raw,
        'BIND_NATIVE_LAUNCH.ready.json': launch_raw,
        'BIND_NATIVE_REQUEST_READY_WHOLE_INVERSE.json': enc(request_inverse),
        'BIND_NATIVE_LAUNCH_READY_WHOLE_INVERSE.json': enc(launch_inverse),
        'FIRST_NATIVE_BINDING_PROOF.json': enc({
            'schema': 'r54.c8fd.puretype.first-native-actual-install-binding.v1',
            'status': 'PREPARED_EXISTING_NATIVE_BIND_PHASE_ONLY',
            'actual_installation_report': installation_row,
            'original_request': REQUEST, 'original_launch': LAUNCH,
            'ready_request': pin(ready_raw), 'ready_launch': pin(launch_raw),
            'request_data_edits': 3, 'launch_data_edits': 1,
            'phase_binder_source_changed': False, 'native_source_changed': False,
            'reference_ZIP_added_as_native_gate': False,
            'H_process_started': False, 'native_executed': False,
            'full_contract_qualified': None, 'registry_changed': False})}
