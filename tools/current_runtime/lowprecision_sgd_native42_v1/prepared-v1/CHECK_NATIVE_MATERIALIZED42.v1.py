#!/usr/bin/env python3
"""Actual native lowp SGD: fixed42 first steps, retaining all original process and wire gates."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import resource
import signal
import stat
import struct
import sys
import time
import traceback

OPTIM = (42118, 'e46ee37ce07643ee25c7b2663d4a16a3a84821780847bd957407aa8b0418bd43')
CASES = (200573, '66663599b9795d41cb4c27b6cda347ee88efb1d292e6e8080347b95b37088fa9')
REFERENCE = (1216630, 'd5af9007359051d855e4299020e1d14bb36820387bde1e395c13097ce8f03503')
FIELDS = ('dtype', 'rank', 'shape', 'strides', 'count', 'version', 'logical_bits', 'requires_grad', 'is_leaf', 'storage_nbytes', 'storage_offset')

def need(value, message):
    if not value:
        raise AssertionError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(), git_blob_sha=hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest())

def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()

def physical(path):
    s = path.lstat()
    need(stat.S_ISREG(s.st_mode) and not path.is_symlink(), 'ordinary input')
    return tuple(getattr(s, k) for k in ('st_dev', 'st_ino', 'st_mode', 'st_size', 'st_mtime_ns', 'st_ctime_ns'))

def binding(path, wanted=None):
    before = physical(path)
    raw = path.read_bytes()
    need(before == physical(path) and len(raw) == before[3], 'whole stable input')
    if wanted:
        need((len(raw), pin(raw)['sha256']) == wanted, 'fixed whole input ' + str(path))
    return dict(path=str(path), content=pin(raw), physical=before)

def put(path, raw):
    with path.open('xb') as stream:
        need(stream.write(raw) == len(raw), 'complete create-only result')
        stream.flush()
    need(path.read_bytes() == raw, 'whole result readback')

def frames(raw, magic):
    rows = []
    at = 0
    while at < len(raw):
        need(at + 16 <= len(raw), 'complete outer frame header')
        actual, size = struct.unpack_from('<8sQ', raw, at)
        need(actual == magic and at + 16 + size <= len(raw), 'complete outer frame extent')
        rows.append((raw[at + 16:at + 16 + size], raw[at:at + 16 + size]))
        at += 16 + size
    need(at == len(raw), 'complete outer stream EOF')
    return rows

def audit_trace(path):
    requests = frames((path / 'requests.frames.bin').read_bytes(), b'HTOWNR01')
    responses = frames((path / 'responses.frames.bin').read_bytes(), b'HTOWNS01')
    events = [json.loads(line) for line in (path / 'frames.jsonl').read_text().splitlines()]
    need(len(requests) == len(responses) == len(events), 'all actual frame/event associations')
    ops = {}
    statuses = []
    for index, ((q, qw), (r, rw), event) in enumerate(zip(requests, responses, events)):
        need(event['frame'] == index + 1, 'monotone actual frame identity')
        need(event['request'] == {k: pin(qw)[k] for k in ('bytes', 'sha256')} and event['response'] == {k: pin(rw)[k] for k in ('bytes', 'sha256')}, 'whole outer bytes match original transport event')
        count = struct.unpack_from('<Q', q, 8)[0]
        need(len(q) >= 32 + count * 64 and len(r) >= 32, 'complete inner wire')
        for j in range(count):
            op = struct.unpack_from('<Q', q, 32 + 64 * j)[0]
            ops[str(op)] = ops.get(str(op), 0) + 1
        status = struct.unpack_from('<Q', r, 24)[0]
        need(status == event['status'], 'original reply status and transport event')
        statuses.append(status)
    transport = json.loads((path / 'transport.json').read_bytes())
    need(transport['process_stopped'] and transport['clean_eof'] and transport['exit_code'] == 0 and not transport['cleanup_errors'], 'actual native child stopped with both EOF and no cleanup error')
    need(transport['attempted_frames'] == transport['completed_frames'] == len(requests), 'all native frames complete without retry')
    need(transport['stderr']['bytes'] == transport['stdout_after_responses']['bytes'] == 0, 'empty trailing streams')
    return dict(frames=len(requests), opcodes=ops, statuses=statuses, transport=pin((path / 'transport.json').read_bytes()), files={p.name: pin(p.read_bytes()) for p in sorted(path.iterdir()) if p.is_file()})

def snapshot(tensor):
    meta = tensor.metadata()
    raw = tensor.to_bytes()
    need(meta.dtype.value in (5, 6) and len(raw) == meta.numel * 2, 'complete low-precision logical bytes')
    return dict(dtype=meta.dtype.value, rank=len(meta.shape), shape=list(meta.shape), strides=list(meta.strides), count=meta.numel, version=meta.version, logical_bits=list(struct.unpack('<' + 'H' * meta.numel, raw)), requires_grad=meta.requires_grad, is_leaf=meta.is_leaf, storage_nbytes=meta.storage_bytes, storage_offset=meta.storage_offset_bytes // 2)

def compare(actual, expected, label):
    differences = [dict(field=k, actual=actual[k], expected=expected[k]) for k in FIELDS if type(actual[k]) is not type(expected[k]) or actual[k] != expected[k]]
    need(not differences, label + ': ' + str(differences))

LABELS = ('decay-maximize-first',)
GROUPS = (('decay-maximize-first',),)
EXPECTED_CONFIG_WORDS = (4598175219545276416, 4602678819172646912, 0, 4593671619917905920, 0, 1)
ORIGINAL14 = {'blocks':2560, 'blocks_per_function':256, 'functions':256,
              'image_bytes':16777216, 'instructions':8192, 'link_bytes':33554432,
              'object_bytes':1048576, 'objects':64, 'parameters':16, 'results':3,
              'source_bytes':1048576, 'stack_bytes':8388608,
              'stack_path_bytes':8384512, 'stack_reserve_bytes':4096}
FORBIDDEN_IMAGES = (
    '1741fec39d4ac9152d1028b6b699f7900d1039b2a563a262ac37abb073c1136c',
    '7db415a81adcaf5d820bbfefc98a762eedddd3983ac80194672cbfad9c6b364a',
    'b9842e903c33b11ee2b4fc15c51e087de2d17a0bd9727449939083d383ff27e1')
CLIENT_PINS = {
    "__init__.py": [
        3133,
        "c6ce783c5682a95c8242123d61b943da3fd5523e564659b5808995088ba1dbb6"
    ],
    "_functional.py": [
        57526,
        "b83dd0fcb255823fda965a8c9a579928b2b9cb0dfb30e42371944c89fcc8024e"
    ],
    "_functional_binary.py": [
        7180,
        "4305fa3d933ccbde247557fc9891ecf5effdda21144f94c3b33068d86b8053ed"
    ],
    "_functional_complex.py": [
        268,
        "141cab0e1b1f09ceb769799a5b657f6a6dfeb7129cc03b1d5f6be1bb7cd08a2f"
    ],
    "_functional_ops.py": [
        2411,
        "4da20906dc5e7319d63844799efb47ac5c00e677bb90b24c4637e61f484787c1"
    ],
    "_functional_partition.py": [
        9086,
        "82dd31e3dc809bdf850c2fa2c068d69524dea30de64918298892dea4faf1f688"
    ],
    "_functional_selection.py": [
        733,
        "726327a975ff739ccd626ef21db7e2fed00875458aa826d0c142dcc033fd36fa"
    ],
    "_grad_mode.py": [
        3980,
        "a6b2d39e51dfad1d04844347614403da054426099fa3cdfcfed260ce718d0dbc"
    ],
    "_hooks.py": [
        1834,
        "65fe58f96d94f2206e3818a75070ff173ad56c7c685be870444c721db203e6b4"
    ],
    "_native.py": [
        18709,
        "4dec04918159b07a2cb0c4e75932ce176c7db3e023d751be793c7a5d9afbd026"
    ],
    "_rankn.py": [
        6812,
        "8c343dfda138ce854f0c27d1a6605e54db4eaffaa24076aecee0d716363d1919"
    ],
    "_tensor.py": [
        199374,
        "05a542ec221c8219c9419a61d054b95a9330f9b50aeb481d221cf88445f43cfd"
    ],
    "nn.py": [
        90407,
        "6a285a974788b705847b8ef38465a5194a38e4195b3d07617ee69f9f337a4777"
    ],
    "optim.py": [
        42118,
        "e46ee37ce07643ee25c7b2663d4a16a3a84821780847bd957407aa8b0418bd43"
    ]
}

class CohortDeadline(BaseException):
    pass

def strict_equal(a, b):
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(strict_equal(a[k], b[k]) for k in a)
    if isinstance(a, (list, tuple)):
        return len(a) == len(b) and all(strict_equal(x, y) for x, y in zip(a, b))
    return a == b

def children(pid=None):
    pid = os.getpid() if pid is None else pid
    before = process_identity(pid)
    if before is None:
        raise FileNotFoundError('observed parent PID exited')
    # Kernels may omit task/children; fully read every numeric /proc stat instead.
    entries = sorted(int(p.name) for p in Path('/proc').iterdir() if p.name.isdigit())
    need(len(entries) == len(set(entries)) and pid in entries, 'complete visible parent/process inventory')
    rows = [process_identity(candidate) for candidate in entries]
    after = process_identity(pid)
    if after is None:
        raise FileNotFoundError('observed parent PID exited during full inventory')
    need(before['start_ticks'] == after['start_ticks'], 'same parent incarnation across inventory')
    return sorted(row['pid'] for row in rows if row is not None and row['ppid'] == pid)

def process_identity(pid):
    try:
        raw = Path('/proc', str(pid), 'stat').read_text()
    except FileNotFoundError:
        return None
    end = raw.rfind(')')
    words = raw[end + 2:].split()
    need(end >= 0 and len(words) > 19, 'complete actual process stat')
    return dict(pid=pid, start_ticks=int(words[19]), ppid=int(words[1]),
                pgrp=int(words[2]), session=int(words[3]), state=words[0], raw=raw)

def guard(deadline):
    if time.monotonic() >= deadline:
        raise CohortDeadline('original complete-cohort 120-second wall bound')

def normalize_materialized_spec(index, row):
    source = row['case']
    return dict(case=index, name=row['name'], original_case=row['original_case'],
                dtype=source['dtype'], rank=len(source['shape']), shape=source['shape'],
                parameter=source['parameter'], gradient=source['gradient'])

def expected_from_materialized(spec, row):
    # These are recorded Torch outputs, copied without numerical recomputation.
    stages = row['stages']
    parameter = dict(stages['parameter_before'])
    need(parameter['requires_grad'] is False and parameter['is_leaf'] is True,
         'fixed source snapshot precedes actual Parameter construction')
    parameter['requires_grad'] = True
    gradient = dict(stages['gradient_before'])
    initial = dict(parameter=parameter, gradient=gradient)
    observation = dict(label='decay-maximize-first',
        before=dict(parameter=parameter, gradient=gradient, momentum=None),
        parameter=stages['optimizer_parameter'], gradient=stages['gradient_after'],
        momentum=stages['optimizer_momentum'], exception=None,
        grad_object_preserved=True, same_buffer_object=None,
        optimizer_state_keys=['momentum_buffer'])
    return dict(case=spec['case'], spec=spec, initial=initial,
                assignment=dict(parameter=parameter, gradient=gradient, same_grad_object=True),
                observations=[observation])

def check_reference(plan, reference):
    need(reference.get('status') == 'PASS_ACTUAL_FIXED_TORCH_ALL42_ORDINARY_MATERIALIZED_INTERMEDIATES_ONLY',
         'complete actual fixed42 materialized reference')
    need(reference.get('Torch_executed') is True and reference.get('HIA_VM_executed') is False
         and reference.get('native_HIA_executed') is False, 'original actual42 provenance')
    provenance = reference['reference']
    need(provenance['torch'] == '2.15.0+cpu'
         and provenance['git'] == 'd0f2af8b66b20da4baa50644c0cd3f887a2eae2e'
         and provenance['capability'] == 'AVX2' and provenance['threads'] == 1
         and provenance['interop_threads'] == 1, 'whole fixed42 actual runtime')
    need(plan['schema'] == 'heptatorch.native-lowprecision-materialized42.predeclared.v1'
         and plan['source_reference'] == dict(bytes=1216630,
         sha256='d5af9007359051d855e4299020e1d14bb36820387bde1e395c13097ce8f03503',
         git_blob_sha='1b3261ecdabd960fcd0c66e92b995a57d27f026e'),
         'complete original42 source authority')
    need(len(plan['cases']) == len(reference['cases']) == 42
         and len({row['name'] for row in reference['cases']}) == 42, 'all42 unique ordered cases')
    need(set(plan['configs']) == {'decay-maximize-first'} and LABELS == ('decay-maximize-first',)
         and GROUPS == (('decay-maximize-first',),), 'one fixed first-step state per42 case')
    need(strict_equal(plan['configs']['decay-maximize-first'], list(EXPECTED_CONFIG_WORDS)), 'all six exact original u64 config words')
    config = options(plan['configs'], 'decay-maximize-first')
    need(config['maximize'] is True and config['nesterov'] is False
         and config['weight_decay'] != 0 and config['momentum'] != 0 and config['dampening'] == 0,
         'same ordinary first-step decay/maximize configuration')
    all_fields = set(FIELDS) | {'storage_words'}
    labels = {'parameter_before','gradient_before','negative','decay','cloned',
              'optimizer_parameter','optimizer_momentum','gradient_after'}
    for index, (spec, row) in enumerate(zip(plan['cases'], reference['cases'])):
        need(type(spec['case']) is int and spec['case'] == index
             and strict_equal(spec, normalize_materialized_spec(index, row)),
             'full typed original42 case correspondence')
        need(row['status'] == 'PASS_ACTUAL_FIXED_TORCH_MATERIALIZED_INTERMEDIATES_ONLY',
             'every fixed42 actual case complete')
        need(set(row['stages']) == labels, 'all eight original reference snapshots retained')
        need(spec['dtype'] in (5,6) and type(spec['dtype']) is int and spec['rank'] == 2
             and len(spec['shape']) == 2 and spec['shape'][0] == 2
             and all(type(n) is int and n > 0 for n in spec['shape']),
             'fixed ordinary two-row lowp shape')
        count = spec['shape'][0] * spec['shape'][1]
        for role in ('parameter','gradient'):
            body = spec[role]
            need(len(body['strides']) == 2 and all(type(s) is int and 0 <= s < (1<<63)
                 for s in body['strides']) and type(body['storage_bits']) is list
                 and all(type(x) is int and 0 <= x < 65536 for x in body['storage_bits']),
                 'whole exact positive-or-zero signed-stride valid fixture')
            actual_logical = [body['storage_bits'][i*body['strides'][0]+j*body['strides'][1]]
                              for i in range(2) for j in range(spec['shape'][1])]
            need(strict_equal(actual_logical,body['logical_bits']),
                 'all declared physical-to-logical input words')
        for label, value in row['stages'].items():
            need(set(value) == all_fields, 'complete twelve original tensor fields')
            need(type(value['dtype']) is int and value['dtype'] == spec['dtype']
                 and type(value['rank']) is int and value['rank'] == 2
                 and strict_equal(value['shape'], spec['shape'])
                 and type(value['count']) is int and value['count'] == count,
                 'full original stage dtype and shape')
            need(type(value['strides']) is list and len(value['strides']) == 2
                 and all(type(x) is int and 0 <= x < (1<<63) for x in value['strides'])
                 and type(value['version']) is int and value['version'] >= 0
                 and type(value['storage_offset']) is int and value['storage_offset'] == 0
                 and type(value['storage_nbytes']) is int and value['storage_nbytes'] >= 0
                 and value['storage_nbytes'] % 2 == 0
                 and type(value['is_leaf']) is bool and type(value['requires_grad']) is bool,
                 'original metadata scalar types')
            need(type(value['logical_bits']) is list and len(value['logical_bits']) == count
                 and type(value['storage_words']) is list
                 and len(value['storage_words']) * 2 == value['storage_nbytes']
                 and all(type(x) is int and 0 <= x < 65536 for x in value['logical_bits']+value['storage_words']),
                 'all original word fields and exact physical extent')
        stages = row['stages']
        for role in ('parameter','gradient'):
            before = stages[role+'_before']
            need(strict_equal(before['strides'], spec[role]['strides'])
                 and strict_equal(before['logical_bits'], spec[role]['logical_bits'])
                 and strict_equal(before['storage_words'], spec[role]['storage_bits']),
                 'all original raw input fields')
        need(strict_equal(stages['gradient_before'], stages['gradient_after'])
             and strict_equal(stages['cloned'], stages['optimizer_momentum']),
             'actual original gradient preservation and clone/momentum relation')
        expected = expected_from_materialized(spec, row)
        need(expected['observations'][0]['parameter']['requires_grad'] is True
             and expected['initial']['parameter']['requires_grad'] is True
             and expected['initial']['gradient']['requires_grad'] is False
             and expected['observations'][0]['momentum']['requires_grad'] is False,
             'explicit Parameter wrapper requires-grad field only')
        if index < 2:
            need(row['original_case'] == (9,19)[index]
                 and row['all_original_reference_fields_equal'] is True,
                 'two original overlap-tail cases are first and exact')
        else:
            need(row['original_case'] is None, 'forty new fixed layout boundary cases')
    return True
def options(configs, label):
    words = configs['plain' if label == 'undefined-gradient' else label]
    need(len(words) == 6 and all(type(x) is int and 0 <= x < (1 << 64) for x in words),
         'unchanged six full u64 config words')
    doubles = [struct.unpack('<d', struct.pack('<Q', word))[0] for word in words[:4]]
    need(all(struct.unpack('<Q', struct.pack('<d', value))[0] == word
             for value, word in zip(doubles, words[:4])), 'bit-exact literal config decode')
    need(words[4] in (0, 1) and words[5] in (0, 1), 'literal config flags')
    return dict(lr=doubles[0], momentum=doubles[1], dampening=doubles[2],
                weight_decay=doubles[3], nesterov=bool(words[4]), maximize=bool(words[5]),
                foreach=False, fused=False, differentiable=False)

def tensor_identity(tensor):
    meta = tensor.metadata()
    return dict(public_handle=tensor._session._handle(tensor),
                incarnation=meta.incarnation, storage_id=meta.storage_id,
                version_id=meta.version_id)

def full_snapshot(tensor, storage_base, retained, deadline):
    guard(deadline)
    if tensor is None:
        return None
    value = snapshot(tensor)  # Original 11-field implementation, byte-for-byte retained.
    size = value['storage_nbytes']
    need(type(size) is int and size >= 0 and size % 2 == 0, 'whole lowp storage word extent')
    if storage_base is None:
        # This only creates a real native read view. No tensor numerical operation is emulated.
        storage_base = tensor.as_strided((size // 2,), (1,), storage_offset=0)
        retained.append(storage_base)
    raw = storage_base.to_bytes()
    need(len(raw) == size, 'complete actual storage bytes')
    value['storage_words'] = list(struct.unpack('<' + 'H' * (size // 2), raw))
    return value

def compare_full(actual, expected, label):
    if expected is None:
        need(actual is None, label + ': absent actual momentum')
        return
    need(actual is not None, label + ': actual tensor exists')
    compare(actual, expected, label)  # Original 11-field comparison is retained verbatim.
    need(all(strict_equal(actual[k], expected[k]) for k in FIELDS),
         label + ': recursive original field types and values')
    need(strict_equal(actual['storage_words'], expected['storage_words']),
         label + ': complete underlying storage bits')

def state_keys(optimizer, parameter):
    values = optimizer.state.get(parameter, {})
    need(type(values) is dict and set(values) <= {'momentum_buffer'}, 'ordinary native SGD state')
    return sorted(values)

def owner_audit(session, row, label, deadline):
    guard(deadline)
    reply = session.native.command(53)
    item = dict(label=label, value=reply.value, payload_hex=reply.payload.hex(),
                frame=session.native._completed)
    row.setdefault('public53', []).append(item)
    need(type(reply.value) is int and reply.value == 1 and not reply.payload,
         'actual public53 complete success')

def ensure_session_gone(session, starting_children):
    process = session.native._process
    need(process.poll() == 0, 'actual native process wait exit zero')
    need(process_identity(process.pid) is None, 'original native PID absent after wait')
    try:
        os.killpg(process.pid, 0)
    except ProcessLookupError:
        group_absent = True
    else:
        group_absent = False
    need(group_absent, 'original native process group absent')
    need(children() == starting_children, 'no remaining direct native children')
    return dict(child_reaped=True, exit_code=0, pid_absent=True,
                process_group_absent=True, direct_children_unchanged=True)

def single_success_record(request, response, expected_words):
    need(len(request) == 96 and request[:8] in (b'HTORCH03', b'HTINSP01') and
         struct.unpack_from('<Q', request, 8)[0] == 1 and
         struct.unpack_from('<Q', request, 16)[0] == 96 and
         struct.unpack_from('<8Q', request, 32) == expected_words,
         'exact immediate original client fallback request')
    need(len(response) >= 64 and struct.unpack_from('<8s3Q', response) ==
         (b'HTORSP03', 3, 1, 0), 'whole original fallback success header')
    op, error, value, size = struct.unpack_from('<4Q', response, 32)
    need(op == expected_words[0] and error == 0 and len(response) == 64 + size,
         'complete fallback result record and payload EOF')
    return value, response[64:]

def exact_original_rankn_fallback(index, requests, responses):
    q, r = requests[index][0], responses[index][0]
    need(len(q) == 96 and q[:8] == b'HTORCH03' and
         struct.unpack_from('<3Q', q, 8) == (1, 96, 0) and
         r == struct.pack('<8s3Q', b'HTORSP03', 3, 0, 7),
         'only the exact empty status7 original legacy probe')
    words = struct.unpack_from('<8Q', q, 32)
    opcode, handle = words[:2]
    need(opcode in (13, 41) and handle != 0 and words[2:] == (0,)*6
         and index + 1 < len(requests), 'only original metadata/release fallback probes')
    action = 2 if opcode == 13 else 5
    following = (147, 1, action, handle, 0, 0, 0, 0)
    value, payload = single_success_record(requests[index+1][0], responses[index+1][0], following)
    need(requests[index+1][0][:8] == b'HTORCH03' and
         struct.unpack_from('<Q', requests[index+1][0], 24)[0] == 0,
         'unversioned exact147 fallback envelope')
    row = dict(rejected_frame=index+1, successful_frame=index+2,
               opcode=opcode, status=7, handle=handle, action=action)
    if opcode == 41:
        need(value == 1 and not payload, 'original full owned-reference release acknowledgment')
        return row
    need(value == handle and len(payload) >= 112 and len(payload) % 8 == 0,
         'complete original rankN metadata fallback')
    fields = struct.unpack('<'+'Q'*(len(payload)//8), payload)
    version, code, rank, count, offset, elements, storage, version_id, current_version, requires, view, base, geometry_hold, geometry_bytes = fields[:14]
    need(version == 1 and code in (5,6) and rank <= 64 and len(fields) == 14+2*rank
         and requires in (0,1) and view in (0,1) and storage and version_id,
         'original rankN metadata header domain')
    shape, strides = fields[14:14+rank], fields[14+rank:]
    product = 1
    for size in shape:
        product *= size
    need(product == count and count <= 16777216 and all(x <= 262144 for x in shape)
         and all(x < 1<<63 for x in strides) and offset <= elements,
         'complete original rankN geometry domain')
    need(not count or offset+sum((size-1)*step for size,step in zip(shape,strides)) < elements,
         'original initialized Storage extent')
    need(index+2 < len(requests), 'physical dtype request after rankN metadata')
    typed_request = requests[index+2][0]
    need(typed_request[:8] == b'HTINSP01' and
         struct.unpack_from('<Q',typed_request,24)[0] == 1,
         'original versioned physical dtype envelope')
    typed_value, typed_payload = single_success_record(
        typed_request,responses[index+2][0],(96,handle,6,0,0,0,0,0))
    need(len(typed_payload) == 40, 'complete original physical dtype metadata')
    dtype,width,incarnation,leaf,typed_view = struct.unpack('<5Q',typed_payload)
    need(typed_value == dtype == code and width == 2 and incarnation != 0
         and leaf in (0,1) and typed_view == view,
         'all original lowp physical dtype/leaf/alias obligations')
    row.update(typed_frame=index+3, rank=rank, dtype=code, complete_metadata=pin(payload),
               complete_typed_metadata=pin(typed_payload))
    return row

def audit_sgd_trace(path, image, observation_rows):
    base = audit_trace(path)  # Original exact frames, events, transport and EOF checks.
    requests = frames((path / 'requests.frames.bin').read_bytes(), b'HTOWNR01')
    responses = frames((path / 'responses.frames.bin').read_bytes(), b'HTOWNS01')
    sgd_rows, audits, fallbacks = [], [], []
    for index, ((q, _), (r, _)) in enumerate(zip(requests, responses)):
        need(q[:8] in (b'HTORCH03', b'HTINSP01', b'HTSTOR01', b'HTOPT066') and
             struct.unpack_from('<Q', q, 16)[0] == len(q), 'whole original request header')
        count = struct.unpack_from('<Q', q, 8)[0]
        magic, version, response_count, status = struct.unpack_from('<8s3Q', r)
        need(magic == b'HTORSP03' and version == 3, 'original complete response schema')
        if status:
            fallbacks.append(exact_original_rankn_fallback(index, requests, responses))
            continue
        need(response_count == count, 'all successful command/result populations')
        cursor = 32
        for command_index in range(count):
            words = struct.unpack_from('<8Q', q, 32 + 64 * command_index)
            need(cursor + 32 <= len(r), 'complete native result record header')
            op, error, value, length = struct.unpack_from('<4Q', r, cursor)
            cursor += 32
            need(op == words[0] and error == 0 and cursor + length <= len(r),
                 'exact command/result association and whole payload')
            payload = r[cursor:cursor + length]
            cursor += length
            if op == 61130:
                need(count == 1 and words[1] == 5 and words[5:] == (0, 0, 0) and
                     words[4] % 8 == 0 and words[4] + 48 == len(q), 'actual lowp version5 request')
                need(length == 16 and struct.unpack('<2Q', payload) == (5, 0),
                     'actual version5 no-error semantic acknowledgement')
                sgd_rows.append(dict(frame=index + 1, parameter_handle=words[2],
                                     previous_momentum_handle=words[3], returned_momentum_handle=value,
                                     config_words=list(struct.unpack_from('<6Q', q, words[4]))))
            elif op == 53:
                need(value == 1 and not payload, 'all actual public53 replies are success')
                audits.append(index + 1)
        need(cursor == len(r), 'complete native response EOF after all records')
    expected = [x for x in observation_rows if x['label'] != 'undefined-gradient']
    need(len(sgd_rows) == len(expected) == 1, 'one actual numerical version5 command per fixed42 case')
    for actual, observed in zip(sgd_rows, expected):
        need(observed['frame_before_step'] < actual['frame'] <= observed['frame_after_step'],
             'each fixed observation joins its own actual native step')
        need(actual['parameter_handle'] == observed['identity_before']['parameter']['public_handle']
             and actual['previous_momentum_handle'] == observed['momentum_handle_before']
             and strict_equal(actual['config_words'], observed['config_words'])
             and actual['returned_momentum_handle'] == observed['momentum_handle_after'],
             'whole exact native step operands, payload and momentum identity')
    need(len(observation_rows) == 1 and observation_rows[0]['label'] == 'decay-maximize-first',
         'fixed42 observes only the actual first decay/maximize step')
    transport = json.loads((path / 'transport.json').read_bytes())
    need(transport['binary_before'] == image and transport['binary_after'] == image,
         'complete transport executable byte binding')
    need(transport['automatic_request_retry'] is False, 'no automatic request retry')
    for name in ('requests.frames.bin', 'responses.frames.bin', 'frames.jsonl'):
        need(transport[name] == {k: pin((path / name).read_bytes())[k]
                                 for k in ('bytes', 'sha256')}, 'full saved transport role pin')
    need((path / 'stderr.bin').read_bytes() == b'' and
         (path / 'stdout-after-responses.bin').read_bytes() == b'', 'actual empty terminal files')
    need(len(audits) == 3, 'one initial, one assigned and one post-step public Owner audit')
    base.update(sgd_version5=sgd_rows, public53_frames=audits,
                recognized_original_rankn_fallbacks=fallbacks,
                complete_stdout_EOF=True, complete_stderr_EOF=True)
    return base

def validate_image_binding(raw, image_path):
    record = json.loads(raw)
    need(record['schema'] == 'heptatorch.native-lowprecision-materialized42.image-binding.v1'
         and record['status'] == 'PASS_READONLY_NEW_NATIVE65_SOURCE_IMAGE_BINDING',
         'new completed source/image binding')
    need(strict_equal(record['original14_limits'], ORIGINAL14) and record['objects_reused'] is False
         and type(record['source_units']) is int and record['source_units'] == 64
         and type(record['completed_native_processes']) is int and record['completed_native_processes'] == 65,
         'all original native64+link and original14 limits')
    image = record['image']
    need(image['path'] == str(image_path) and 0 < image['content']['bytes'] <= 16777216
         and image['content']['sha256'] not in FORBIDDEN_IMAGES, 'explicit new image, never fixture-only donor')
    need(record['runtime_has_lowp_v5_provider'] is True and
         record['native_application_execution_inherited'] is False,
         'new lowp source presence does not inherit application qualification')
    return record, (image['content']['bytes'], image['content']['sha256'])

def run_case(h, image_path, image_pin, spec, expected, configs, output, deadline, report):
    guard(deadline)
    row = dict(case=spec['case'], spec=spec, status='FAIL', phase='start',
               session_construction_entered=False, session_constructor_returned=False,
               native_process_started=None, observations=[], groups=[])
    report['cases'].append(row)
    trace = output / ('case-%02d' % spec['case'])
    starting_children = children()
    session = None
    case_error = None
    finish_ok = False
    retained = []
    expected_rows = {x['label']:x for x in expected['observations']}
    try:
        row['session_construction_entered'] = True
        session = h.TensorSession(image_path, expected_sha256=image_pin[1],
                                  trace_directory=trace,
                                  timeout=min(15, deadline - time.monotonic()))
        row['session_constructor_returned'] = True
        row['native_process_started'] = True
        report['native_executed'] = True
        row['native_process'] = process_identity(session.native.pid)
        need(row['native_process'] is not None and
             row['native_process']['ppid'] == os.getpid() and
             row['native_process']['pgrp'] == row['native_process']['session'] == session.native.pid,
             'actual uniquely owned native child and new process session')
        with (output / 'NATIVE_CHILDREN.jsonl').open('a') as stream:
            stream.write(json.dumps(row['native_process'], sort_keys=True) + '\n')
            stream.flush()
        dtype = h.float16 if spec['dtype'] == 5 else h.bfloat16
        live_handles = set()
        for group_number, labels in enumerate(GROUPS):
            guard(deadline)
            group = dict(index=group_number, labels=list(labels), initial={})
            row['groups'].append(group)
            tensors, bases = {}, {}
            for role in ('parameter', 'gradient'):
                row['phase'] = '%d/%s-construction' % (group_number, role)
                bits = spec[role]['storage_bits']
                raw = struct.pack('<' + 'H' * len(bits), *bits)
                base = session.from_bytes(raw, (len(bits),), dtype=dtype)
                bases[role] = base
                retained.append(base)
                # Exactly the original root fixture construction; the detached pair is fresh.
                tensor = base.as_strided(tuple(spec['shape']), tuple(spec[role]['strides'])).detach()
                if role == 'parameter':
                    tensor.requires_grad_(True)
                tensors[role] = tensor
                retained.append(tensor)
                identity = tensor_identity(tensor)
                need(identity['public_handle'] not in live_handles, 'fresh distinct live parameter and gradient pair')
                live_handles.add(identity['public_handle'])
                group.setdefault('initial_identities', {})[role] = identity
                group['initial'][role] = full_snapshot(tensor, base, retained, deadline)
                compare_full(group['initial'][role], expected['initial'][role],
                             '%d/%s/initial' % (group_number, role))
                need(base.to_bytes() == raw, 'complete original storage unchanged during construction')
            parameter, gradient = tensors['parameter'], tensors['gradient']
            need(parameter.grad is None, 'fresh undefined gradient binding')
            owner_audit(session, row, '%d/initial' % group_number, deadline)
            optimizer = h.optim.SGD([parameter], **options(configs, labels[0]))
            old_buffer = None
            for label in labels:
                guard(deadline)
                row['phase'] = label
                want = expected_rows[label]
                if label != 'undefined-gradient' and parameter.grad is None:
                    parameter.grad = gradient
                    need(parameter.grad is gradient, 'actual public92 same gradient object')
                    owner_audit(session, row, '%d/post-public92' % group_number, deadline)
                    if group_number == 0:
                        assignment = {k:full_snapshot(tensors[k], bases[k], retained, deadline)
                                      for k in ('parameter', 'gradient')}
                        group['assignment'] = assignment
                        for role in assignment:
                            compare_full(assignment[role], expected['assignment'][role],
                                         'original-assignment/' + role)
                        need(expected['assignment']['same_grad_object'] is True,
                             'fixed original gradient-assignment identity')
                optimizer.param_groups[0].update(options(configs, label))
                previous = optimizer.state.get(parameter, {}).get('momentum_buffer')
                before = {k:full_snapshot(tensors[k], bases[k], retained, deadline)
                          for k in ('parameter', 'gradient')}
                before['momentum'] = full_snapshot(previous, None, retained, deadline)
                if 'before' in want:
                    for role in before:
                        compare_full(before[role], want['before'][role], label + '/before/' + role)
                identities = {k:tensor_identity(tensors[k]) for k in ('parameter', 'gradient')}
                if previous is not None:
                    identities['momentum'] = tensor_identity(previous)
                item = dict(label=label, group=group_number, before=before,
                            identity_before=identities,
                            config_words=list(configs['plain' if label == 'undefined-gradient' else label]),
                            momentum_handle_before=0 if previous is None else identities['momentum']['public_handle'],
                            frame_before_step=session.native._completed, exception=None)
                row['observations'].append(item)
                report['SGD_step_entered'] = True
                try:
                    result = optimizer.step()
                    item['step_returned'] = True
                    item['return_is_none'] = result is None
                except Exception as error:
                    item['exception'] = dict(type=type(error).__name__, message=str(error))
                item['frame_after_step'] = session.native._completed
                need(strict_equal(item['exception'], want.get('exception')), label + ': exact exception')
                need(item.get('return_is_none') is True, 'native client step result without closure')
                buffer = optimizer.state.get(parameter, {}).get('momentum_buffer')
                item['after'] = {k:full_snapshot(tensors[k], bases[k], retained, deadline)
                                 for k in ('parameter', 'gradient')}
                item['after']['momentum'] = full_snapshot(buffer, None, retained, deadline)
                for role, got in item['after'].items():
                    compare_full(got, want[role], label + '/after/' + role)
                item['identity_after'] = {k:tensor_identity(tensors[k]) for k in ('parameter', 'gradient')}
                for role in ('parameter', 'gradient'):
                    need(strict_equal(item['identity_after'][role], identities[role]),
                         label + ': stable parameter/gradient public, Storage and version identity')
                item['momentum_handle_after'] = 0
                if buffer is not None:
                    item['identity_after']['momentum'] = tensor_identity(buffer)
                    item['momentum_handle_after'] = item['identity_after']['momentum']['public_handle']
                    need(buffer is not parameter and buffer is not gradient, 'distinct native momentum tensor')
                    if previous is not None:
                        need(buffer is previous and strict_equal(item['identity_after']['momentum'],
                                                                 identities['momentum']),
                             label + ': stable complete momentum identity')
                item['same_buffer_object'] = old_buffer is buffer if old_buffer is not None else None
                item['gradient_object_preserved'] = parameter.grad is gradient
                item['optimizer_state_keys'] = state_keys(optimizer, parameter)
                if label == 'undefined-gradient':
                    item['grad_bound'] = parameter.grad is not None
                    need(item['grad_bound'] is want['grad_bound'] is False and buffer is None
                         and item['optimizer_state_keys'] == [], 'undefined gradient preserves no state')
                else:
                    need(item['gradient_object_preserved'] is want['grad_object_preserved'] is True
                         and item['same_buffer_object'] is want['same_buffer_object']
                         and strict_equal(item['optimizer_state_keys'], want['optimizer_state_keys']),
                         label + ': exact original optimizer/gradient/momentum identities')
                owner_audit(session, row, label + '/after', deadline)
                old_buffer = buffer
            guard(deadline)
        need(tuple(x['label'] for x in row['observations']) == LABELS and len(row['groups']) == 1,
             'complete one fixed first-step state in one fresh group')
        guard(deadline)
        row['phase'] = 'normal-close'
        session.close()
        row['wire'] = audit_sgd_trace(trace, dict(bytes=image_pin[0], sha256=image_pin[1]),
                                     row['observations'])
        row['terminal'] = ensure_session_gone(session, starting_children)
        guard(deadline)
        finish_ok = True  # Only after every actual EOF, stream, wait and child check.
        row['status'] = 'PASS_NATIVE_LOWP_MATERIALIZED_FIRST_STEP'
        row['phase'] = 'completed'
    except BaseException as error:
        case_error = error
        row['failure'] = dict(type=type(error).__name__, message=str(error),
                              traceback=traceback.format_exc())
    finally:
        if not finish_ok:
            # No release, retry, optimizer call or public request after any failure.
            if session is not None and not session.native.closed:
                try:
                    session.native.__exit__(type(case_error) if case_error else RuntimeError,
                                            case_error, None)
                except BaseException as error:
                    row['cleanup_failure'] = dict(type=type(error).__name__, message=str(error))
            row['remaining_direct_children'] = children()
            if session is not None:
                row['native_exit_after_cleanup'] = session.native._process.poll()
                row['native_pid_after_cleanup'] = process_identity(session.native.pid)
            else:
                row['native_process_started'] = None
        row['finish_ok'] = finish_ok
        if trace.exists():
            row['complete_saved_files'] = {p.name:pin(p.read_bytes())
                                          for p in sorted(trace.iterdir()) if p.is_file()}
        put(output / ('case-%02d.RESULT.json' % spec['case']), enc(row))
        print(json.dumps(dict(case=spec['case'], status=row['status'], phase=row['phase'],
                              observations=len(row['observations']),
                              frames=row.get('wire', {}).get('frames'),
                              failure=row.get('failure'))), flush=True)
    if isinstance(case_error, CohortDeadline):
        raise case_error
    need(not row.get('remaining_direct_children'), 'no child leak after failed case')
    return row

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ('client', 'image', 'image-binding', 'cases', 'reference', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--image-binding-sha256', required=True)
    a = parser.parse_args()
    a.output.mkdir(parents=True, exist_ok=False)
    resource.setrlimit(resource.RLIMIT_CPU, (90, 90))
    resource.setrlimit(resource.RLIMIT_AS, (2147483648, 2147483648))
    os.nice(max(0, 19 - os.nice(0)))
    def expired(*unused):
        raise CohortDeadline('original120-second bound for the complete new42 native cohort')
    signal.signal(signal.SIGALRM, expired)
    start, cpu = time.monotonic(), time.process_time()
    deadline = start + 120
    signal.setitimer(signal.ITIMER_REAL, 120)
    child_initial = resource.getrusage(resource.RUSAGE_CHILDREN)
    report = dict(schema='heptatorch.lowprecision-client.native-materialized42.v1', status='FAIL',
                  native_executed=False, Torch_executed=False, source_VM_executed=False,
                  SGD_step_entered=False, full_PyTorch=False, cases=[], compared_fields=list(FIELDS)+['storage_words'],
                  aggregate_cgroup_qualification=False, hard_resource_qualification=False,
                  source_job11116='UNKNOWN', inherited_application_qualification=False,
                  limits=dict(CPU_seconds=90, alarm_seconds=120, outer_seconds=150,
                              AS_bytes=2147483648, nice=19), coverage=dict(cases=42,
                              states_per_case=1, total_states=42, fresh_groups_per_case=1))
    initial = []
    try:
        proof_raw = a.image_binding.read_bytes()
        need(pin(proof_raw)['sha256'] == a.image_binding_sha256, 'fixed explicit new image binding')
        proof, image_pin = validate_image_binding(proof_raw, a.image)
        report['image_binding'] = proof
        paths = sorted((a.client / 'heptatorch').glob('*.py'))
        need({p.name for p in paths} == set(CLIENT_PINS), 'exact unchanged complete current14 client')
        initial = [binding(p, tuple(CLIENT_PINS[p.name])) for p in paths]
        initial += [binding(a.image, image_pin), binding(a.image_binding),
                    binding(a.cases, CASES), binding(a.reference, REFERENCE),
                    binding(Path(__file__).resolve())]
        report['whole_inputs_before'] = initial
        plan = json.loads(a.cases.read_bytes())
        reference = json.loads(a.reference.read_bytes())
        check_reference(plan, reference)
        need(children() == [], 'initial worker has no inherited subprocess')
        sys.path.insert(0, str(a.client))
        import heptatorch as h
        for spec, materialized in zip(plan['cases'], reference['cases']):
            guard(deadline)
            expected = expected_from_materialized(spec, materialized)
            row = run_case(h, a.image, image_pin, spec, expected, plan['configs'],
                           a.output, deadline, report)
            child_now = resource.getrusage(resource.RUSAGE_CHILDREN)
            spent = (time.process_time() - cpu + child_now.ru_utime + child_now.ru_stime
                     - child_initial.ru_utime - child_initial.ru_stime)
            need(spent <= 90, 'observed complete worker-plus-reaped-native CPU stays in original90')
        final = [binding(Path(r['path'])) for r in initial]
        need(final == initial, 'all original and new complete input bytes/physical identities unchanged')
        report['whole_inputs_after'] = final
        guard(deadline)
        report['completed_cases'] = len(report['cases'])
        report['passed_cases'] = sum(r['status'] == 'PASS_NATIVE_LOWP_MATERIALIZED_FIRST_STEP'
                                     for r in report['cases'])
        report['completed_states'] = sum(len(r['observations']) for r in report['cases'])
        report['frames'] = sum(r.get('wire', {}).get('frames', 0) for r in report['cases'])
        report['actual_version5_commands'] = sum(len(r.get('wire', {}).get('sgd_version5', []))
                                               for r in report['cases'])
        report['public53_successes'] = sum(len(r.get('wire', {}).get('public53_frames', []))
                                          for r in report['cases'])
        need(report['completed_cases'] == report['passed_cases'] == 42 and
             report['completed_states'] == 42 and report['actual_version5_commands'] == 42
             and report['public53_successes'] == 126, 'all fixed42 first steps and complete native wire joins')
        report['status'] = 'PASS_ACTUAL_NATIVE_LOWP_MATERIALIZED42_FIRST_STEP_FIXED_TORCH'
    except BaseException as error:
        report['failure'] = dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        child_final = resource.getrusage(resource.RUSAGE_CHILDREN)
        report.update(CPU_seconds=time.process_time()-cpu, wall_seconds=time.monotonic()-start,
                      reaped_native_CPU_seconds=child_final.ru_utime+child_final.ru_stime-child_initial.ru_utime-child_initial.ru_stime,
                      configured_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),
                      configured_AS=list(resource.getrlimit(resource.RLIMIT_AS)), nice=os.nice(0))
        report['observed_aggregate_CPU_seconds'] = report['CPU_seconds'] + report['reaped_native_CPU_seconds']
        report['observed_original_resource_bounds'] = (
            report['observed_aggregate_CPU_seconds'] <= 90 and report['wall_seconds'] <= 120
            and report['configured_CPU'] == [90,90] and report['configured_AS'] == [2147483648,2147483648]
            and report['nice'] == 19)
        if not report['observed_original_resource_bounds']:
            report['semantic_status_before_resource_check'] = report['status']
            report['status'] = 'FAIL_OBSERVED_ORIGINAL_RESOURCE_BOUND'
        report['constructor_start_unknown'] = any(r['session_construction_entered'] and
            not r['session_constructor_returned'] for r in report['cases'])
        if report['constructor_start_unknown'] and report['native_executed'] is False:
            report['native_executed'] = None
        report['final_direct_children'] = children()
        if report['final_direct_children']:
            report['status'] = 'FAIL_NATIVE_CHILDREN_REMAIN'
        put(a.output / 'REPORT.json', enc(report))
        print(json.dumps({k:report.get(k) for k in ('status','completed_cases','passed_cases',
              'completed_states','frames','actual_version5_commands','public53_successes',
              'observed_aggregate_CPU_seconds','wall_seconds','failure')}, sort_keys=True), flush=True)
    return int(report['status'] != 'PASS_ACTUAL_NATIVE_LOWP_MATERIALIZED42_FIRST_STEP_FIXED_TORCH')

if __name__ == '__main__':
    raise SystemExit(main())
