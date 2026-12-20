"""Pure complete-record verifier called by the pinned recovery entry.

It verifies the historical execution, not the numerical qualification of the
newly restored files. The shared helpers are injected by recover.py.
"""
import ast
from functools import lru_cache
import hashlib
import json
from pathlib import PurePosixPath
import re
import struct
import types

ROOT = '/var/tmp/HeptaTorch-root-original76-NG3951-getters-v5'
BASE = '/var/tmp/HeptaTorch-compatibility776-original35-ng-adapters-v1/ng-f64-candidate-v3/candidate'
BUILD = '/var/tmp/HeptaTorch-root-original35-NG-direct-v1/actual-v1/native-first'
REFERENCES = '/tmp/HeptaTorch-original35-retain800-ai395-original35-execution-v1/actual-v1/native/references/original76'
INTENT = 'continuation/20261117/evidence/root-sum-integral-original76-reviewed-intent-v1.json'
SOURCE = '0613c882874d69b0fa83bc64a656a9805ba4eb4bf0abb9583af6735c90fab5c3'
IMAGE = '866b2872d65d328d915a7991456d3b215d32d4651426f5b37ac408d9b5564cac'
BUILD_SHA = '872bee9770de02a9713d53b165525298c06df0256aedf968400be30dea3f72b0'
SUITES = [('view26', 26), ('scalar32', 32), ('view14', 14), ('input4', 4)]
DEPENDENCIES = {
    'protocol.py': 'tests/differentiable_view_native_review/protocol.py',
    'owner_client.py': 'tests/differentiable_view_native_review/owner_client.py',
    'replay_direct_view14.py': 'tests/differentiable_view_native_review/replay_direct_view14.py',
    'native_observer_shape02.py': 'tests/differentiable_view_shape_review/native_observer_shape02.py',
    'identity_epochs.py': 'tests/differentiable_view_shape_review/identity_epochs.py',
    'replay_shape26_r3.py': 'tests/differentiable_view_shape_review/replay_shape26_r3.py',
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def local_name(name):
    p = PurePosixPath(name)
    need(isinstance(name, str) and name and not p.is_absolute() and '..' not in p.parts
         and p.as_posix() == name, 'closed logical evidence path')
    return name


def load_json(get, name):
    return json.loads(get(name))


def frames(raw, magic):
    result = []
    view = memoryview(raw)
    at = 0
    while at < len(raw):
        need(at + 16 <= len(raw), 'full raw owner header')
        actual, size = struct.unpack_from('<8sQ', raw, at)
        need(actual == magic and 32 <= size <= 1 << 20, 'raw owner frame magic and size')
        at += 16
        need(at + size <= len(raw), 'whole raw owner frame body')
        result.append(view[at:at + size])
        at += size
    need(at == len(raw), 'whole raw owner stream')
    return result


def command_record(request, response):
    magic, count, size, flags = struct.unpack_from('<8s3Q', request)
    need(magic == b'HTORCH03' and count == 1 and size == len(request)
         and flags == 0 and len(request) >= 96, 'actual single getter command')
    command = list(struct.unpack_from('<8Q', request, 32))
    magic, version, count, status = struct.unpack_from('<8s3Q', response)
    need(magic == b'HTORSP03' and version == 3 and count == 1 and status == 0
         and len(response) >= 64, 'actual successful getter response')
    opcode, error, value, size = struct.unpack_from('<4Q', response, 32)
    need(opcode == command[0] and error == 0 and len(response) == 64 + size,
         'whole successful getter response record')
    return command, dict(opcode=opcode, value=value, payload_hex=bytes(response[64:]).hex())


def exact_function(source, name):
    matches = re.findall(rb'^fn ' + re.escape(name.encode()) + rb'\([^\n]*\n.*?^end\n',
                         source, re.M | re.S)
    need(len(matches) == 1, 'one full HIA function ' + name)
    return matches[0]


def source_proof(get, original, logical, evidence):
    start = json.loads(evidence['evidence/start-and-derivations.json'])
    need(start['original_frozen_comparators_modified'] is False and start['qualified'] is False,
         'source derivation does not grant qualification')
    staged = json.loads(start['request']['stdin'])
    need(set(staged) == {'run.py', 'run_complete.py', 'original76_observer_transport_v3.py'},
         'complete source payload population')
    for name, row in staged.items():
        raw = row['text'].encode()
        need(pin(raw) == {k: row[k] for k in ('bytes', 'sha256')}
             and raw == get('source/' + name) == evidence['evidence/source/' + name],
             'whole actual executed source ' + name)
    runner = get('source/run.py')
    need(pin(runner) == start['runner'] == dict(bytes=15589,
         sha256='c1181a8f4bd3625a9d4c059bce7a34e104b64bdd96984a0d03ba94d2da2293c3'),
         'actual complete runner')
    inverse = runner
    need(len(start['runner_edits']) == 2, 'exact two original runner insertions')
    for row in reversed(start['runner_edits']):
        before, after = row['before'].encode(), row['after'].encode()
        need(inverse.count(after) == 1, 'unique whole runner inverse')
        inverse = inverse.replace(after, before, 1)
    need(pin(inverse) == dict(bytes=14963,
         sha256='e4f3c6118ce66bcec7489533a876652075674bca86ecb05cb4183b0a1780cb42')
         and inverse == original(BASE + '/tests/current_runtime_legacy/run.py'),
         'whole unchanged original runner after exact inverse')
    need(runner == get('candidate/tests/current_runtime_legacy/run.py'), 'actual staged runner')
    intent_raw = get('candidate/' + INTENT)
    need(pin(intent_raw) == dict(bytes=328866,
         sha256='2fb7e1f6a95e5cd6d0fe80468e414d65731f7b9d87852a33ec3c1812fbff07e8'),
         'full immutable original intent')
    intent = json.loads(intent_raw)
    manifest_raw = intent['source_manifest']['text'].encode()
    need(len(manifest_raw) == intent['source_manifest']['size']
         and sha(manifest_raw) == intent['source_manifest']['sha256']
         and get('native/frozen/source-manifest.json') == manifest_raw, 'whole frozen source manifest')
    manifest = json.loads(manifest_raw)
    need(set(manifest['files']) == set(intent['source_payloads']), 'complete frozen source payloads')
    for name, row in intent['source_payloads'].items():
        raw = row['text'].encode()
        need(PurePosixPath(name).name == name and len(raw) == row['size']
             and sha(raw) == row['sha256']
             and pin(raw) == {k: manifest['files'][name][k] for k in ('bytes', 'sha256')}
             and get('native/frozen/' + name) == raw, 'unchanged full original payload ' + name)
    configuration = json.loads(get('native/frozen/configuration.json'))
    need([(s['name'], s['cases']) for s in configuration['suites']] == SUITES,
         'all original populations and original suite order')
    for name, path in DEPENDENCIES.items():
        need(sha(get('candidate/' + path)) == configuration['fixed_dependencies'][name]['sha256'],
             'frozen full comparison dependency ' + name)
    references = {}
    for suite in configuration['suites']:
        for kind, basename in (('reference', 'actual.json'), ('probe', 'probe.py')):
            raw = original(REFERENCES + '/' + suite['name'] + '/' + basename)
            need(pin(raw) == {k: suite[kind][k] for k in ('bytes', 'sha256')}, 'full frozen reference/probe')
            references[(suite['name'], kind)] = raw
    observer_original = get('native/frozen/native_observer_integral_legacy.py')
    observer = observer_original
    for before, after in ((b'HTSINT01', b'HTSINT02'), (b'HTOSIN01', b'HTOSIN02')):
        need(observer.count(before) == 1 and after not in observer, 'unique published format inverse')
        observer = observer.replace(before, after, 1)
    need(observer.replace(b'HTSINT02', b'HTSINT01').replace(b'HTOSIN02', b'HTOSIN01')
         == observer_original and sha(observer) ==
         '519007114e258d7d64432d308233242767a5f0984fc9a78df0d14ca183e2ea63',
         'whole original bool700 format-only observer inverse')
    helper_raw = get('source/original76_observer_transport_v3.py')
    need(pin(helper_raw) == start['helper'] == dict(bytes=15319,
         sha256='5c6fc1086bf3b89478b78cfae118c622e28a780efa174fed8f43861c659552f7'),
         'complete actual native getter transport helper')
    helper = types.ModuleType('original76_pure_transport_derivation')
    exec(compile(helper_raw, '<complete-actual-getter-helper>', 'exec'), helper.__dict__)
    adapted, derivation = helper.adapt(observer)
    need(adapted.startswith(observer) and adapted[len(observer):] == helper.PAYLOAD.encode()
         and get('native/native_observer_bool700_legacy.py') == adapted,
         'whole appended adapter and unchanged observer prefix')
    bindings = load_json(get, 'native/source-bindings.json')
    need(bindings['native_getter_transport'] == derivation
         and bindings['comparison_readers_modified'] is False
         and bindings['assertions_or_expectations_modified'] is False
         and bindings['all_original_payloads_byte_identical'] is True
         and bindings['observer_whole_inverse_exact'] is True,
         'original full observer and comparator bindings')
    classes = [n for n in ast.parse(observer).body if isinstance(n, ast.ClassDef) and n.name == 'Memory']
    need(len(classes) == 1, 'whole unchanged original Memory reader')
    scope = dict(BASE=139264, TAG=1 << 63, struct=struct)
    exec(compile(ast.Module(body=classes, type_ignores=[]), '<frozen-Memory>', 'exec'), scope)
    source = get('native/profile/runtime.hepta')
    need(sha(source) == SOURCE and sha(get('native/profile/heptatorch')) == IMAGE,
         'complete actual projected source and native image')
    build_raw = get('native/profile/actual-build.json')
    need(pin(build_raw) == dict(bytes=48246, sha256=BUILD_SHA)
         and original(BUILD + '/build.json') == build_raw, 'unchanged complete actual build')
    bridge = load_json(get, 'native/profile/build.json')
    need(bridge['original_build_sha256'] == BUILD_SHA
         and bridge['bridge_adds_format_metadata_only'] is True
         and bridge['source_sha256'] == SOURCE and bridge['native_sha256'] == IMAGE
         and len(bridge['units']) == 31, 'explicit original format-only build bridge')
    for row in bridge['units']:
        need(PurePosixPath(row['name']).name == row['name'], 'ordinary native unit name')
        for suffix, key in (('.hepta', 'source_sha256'), ('.o', 'object_sha256')):
            name = row['name'] + suffix
            raw = get('native/profile/' + name)
            need(sha(raw) == row[key] and raw == original(BUILD + '/' + name),
                 'complete copied actual native product ' + name)
    payload_ast = ast.parse(helper.PAYLOAD)
    definitions = {n.targets[0].id: ast.literal_eval(n.value) for n in payload_ast.body
                   if isinstance(n, ast.Assign) and len(n.targets) == 1
                   and isinstance(n.targets[0], ast.Name)
                   and n.targets[0].id == '_ng_functions'}
    functions = definitions['_ng_functions']
    need(len(functions) == 9, 'complete actual getter function population')
    source_bindings = {}
    for name, digest in functions.items():
        raw = exact_function(source, name)
        need(sha(raw) == digest, 'whole actual HIA getter function')
        source_bindings[name] = dict(**pin(raw), source=raw.decode())
    owner_source = get('native/profile/owners.hepta')
    need(sha(owner_source) == '7270186475f7cabcf7ebd35d70b7a17f47e1d7335cc50fb9e5d72da04ece3806',
         'complete actual HIA owner source')
    owner_functions = {name: dict(**pin(exact_function(owner_source, name)),
                                 source=exact_function(owner_source, name).decode())
                       for name in ('step_impl', 'tensor_step')}
    proof = dict(original_runner=pin(inverse), actual_runner=pin(runner), intent=pin(intent_raw),
                 original_payloads=len(manifest['files']), frozen_dependencies=len(DEPENDENCIES),
                 frozen_references_and_probes=len(references), original_observer=pin(observer_original),
                 bool700_observer=pin(observer), actual_observer=pin(adapted), helper=pin(helper_raw),
                 runner_whole_inverse=True, observer_whole_inverse=True,
                 original_comparators_byte_identical=True, copied_native_products=64,
                 complete_HIA_getter_functions=9, complete_HIA_owner_functions=2)
    return configuration, references, scope['Memory'], source_bindings, owner_functions, proof


def terminal_proof(get, evidence, logical):
    outer = json.loads(evidence['evidence/complete-terminal-and-result.json'])
    status, streams = outer['status'], outer['streams']
    need(status['job_id'] == streams['job_id'] == '1a292a7b918-774e-bebd'
         and status['state'] == 'succeeded' and status['exit_code'] == 0
         and status['output_complete'] is True and status['output_durable'] is True
         and status['terminal_publication_confirmed'] is True
         and not status['timed_out'] and not status['cancelled'], 'authoritative whole H terminal')
    for name in ('stdout', 'stderr'):
        stream = streams[name]
        raw = bytes.fromhex(stream['bytes_hex'])
        need(raw == stream['text'].encode() and stream['offset'] == 0
             and len(raw) == stream['size'] == stream['next_offset']
             == status['log_bytes'][name]['seen'] == status['log_bytes'][name]['stored']
             and stream['eof'] is True and status['log_synced'][name] is True
             and not status['log_truncated'][name] and status['log_errors'][name] is None,
             'complete durable outer stream ' + name)
    need(streams['stderr']['size'] == 0 and streams['stdout']['size'] == 1889,
         'actual outer full streams')
    result = json.loads(evidence['evidence/actual-small/result.json'])
    need(result == outer['result'] == json.loads(streams['stdout']['text'].splitlines()[-1])
         and result['status'] == 'PASS_ACTUAL_ORIGINAL76_AND_COMPLETE_ORIGINALS'
         and result['cases'] == result['passed_cases'] == 76 and result['failed_cases'] == 0
         and result['error'] is None and result['source_sha256'] == SOURCE
         and result['native_sha256'] == IMAGE and result['actual_build_sha256'] == BUILD_SHA,
         'complete historical original76 final result')
    need(all(result[k] is False for k in ('source33_complete', 'whole_original35_qualified',
             'full_rewrite_complete', 'default_runtime_promoted', 'original_assertions_changed')),
         'finite original76 qualification only')
    need(result['archive'] == json.loads(evidence['evidence/actual-small/archive/verification.json']),
         'entire archive verification receipt')
    for row in outer['reports']:
        need(row['path'].startswith(ROOT + '/') and row['eof'] is True, 'whole original small report')
        name = row['path'][len(ROOT) + 1:]
        raw = evidence['evidence/actual-small/' + name]
        need(pin(raw) == {k: row[k] for k in ('bytes', 'sha256')}, 'whole independent report readback')
        if name in logical:
            need(get(name) == raw, 'small independent report equals archived original')
    receipt = load_json(get, 'control/terminal.json')
    need(receipt['started'] is True and receipt['exit_code'] == 0
         and receipt['stdout_EOF'] is True and receipt['stderr_EOF'] is True
         and receipt['stderr_bytes'] == 0 and not receipt.get('timed_out')
         and not receipt['forced_cleanup'] and not receipt['cleanup_errors']
         and not receipt['running_descendants_after_cleanup'], 'original supervisor natural terminal')
    for stream in ('stdout', 'stderr'):
        expected = dict(bytes=receipt[stream + '_bytes'], sha256=receipt[stream + '_sha256'])
        matches = [name for name, row in logical.items() if name.startswith('control/')
                   and row['bytes'] == expected['bytes'] and row['sha256'] == expected['sha256']]
        need(matches and all(pin(get(name)) == expected for name in matches), 'full original supervisor ' + stream)
    return dict(job_id=status['job_id'], exit_code=0, complete_durable_stdout_bytes=1889,
                stderr_bytes=0, original_supervisor=pin(get('control/terminal.json')),
                independently_read_small_reports=len(outer['reports']), final_result=pin(evidence['evidence/actual-small/result.json']))


def case_proof(get, logical, base, report, Memory, source_functions, owner_functions):
    transport_raw = get(base + '/raw/transport.json')
    transport = json.loads(transport_raw)
    requests_raw = get(base + '/raw/requests.frames.bin')
    responses_raw = get(base + '/raw/responses.frames.bin')
    requests = frames(requests_raw, b'HTOWNR01')
    responses = frames(responses_raw, b'HTOWNS01')
    count = report['frames']
    need(count == len(requests) == len(responses) == transport['frames'] == len(transport['rows']),
         'all real original request and response frames')
    need(transport['exit_code'] == report['exit_code'] == 0
         and transport['responses_before_stdin_eof'] is True
         and transport['executable_sha256'] == IMAGE, 'actual original native process terminal')
    for i, (response, row) in enumerate(zip(responses, transport['rows']), 1):
        need(row == dict(frame=i, pid=transport['pid'], response_bytes=len(response), stdin_open=True),
             'whole original transport frame row')

    @lru_cache(maxsize=16)
    def owner_bytes(name):
        raw = decode_xz(get(base + '/' + local_name(name)))
        Memory(raw)
        return raw

    owner_blobs = report['owner_blobs']
    need({base + '/' + local_name(r['path']) for r in owner_blobs.values()} ==
         {name for name in logical if name.startswith(base + '/owners/')},
         'closed original owner snapshot file population')
    owner_bytes_total = 0
    for digest, row in owner_blobs.items():
        need(row['path'] == 'owners/' + digest + '.bin.xz' and row['sha256'] == digest,
             'full original owner content name')
        packed = get(base + '/' + row['path'])
        need(len(packed) == row['compressed_bytes'] and sha(packed) == row['compressed_sha256'],
             'full original compressed owner bytes')
        raw = owner_bytes(row['path'])
        need(pin(raw) == {k: row[k] for k in ('bytes', 'sha256')}, 'complete original native owner')
        owner_bytes_total += len(raw)
    for row in report['owner_records']:
        need(row['sha256'] in owner_blobs and 0 <= row['frame'] <= count and row['pointer'] > 0
             and row['length'] == owner_blobs[row['sha256']]['bytes'], 'original whole-owner observation')

    folder = base + '/borrowed-gradient'
    bindings = load_json(get, folder + '/source-bindings.json')
    need(bindings['source_sha256'] == SOURCE and bindings['native_sha256'] == IMAGE
         and bindings['complete_functions'] == source_functions
         and bindings['complete_owner_functions'] == owner_functions
         and bindings['owners_sha256'] == '7270186475f7cabcf7ebd35d70b7a17f47e1d7335cc50fb9e5d72da04ece3806'
         and bindings['successful_frame_contract'] ==
             'allocate trial, clone original, execute, drop original, return trial',
         'all actual native getter and successful-mapping source bindings')
    bridge = load_json(get, folder + '/report.json')
    need(bridge['schema'] == 'heptatorch.original76.borrowed-gradient-transport.v1'
         and bridge['status'] == 'RECORDED_ACTUAL_NATIVE_TRANSPORT'
         and bridge['source_sha256'] == SOURCE and bridge['native_sha256'] == IMAGE
         and bridge['original_memory_assertions_unchanged'] is True
         and bridge['explicit_case_issue_commands_unchanged'] is True
         and bridge['numerical_comparisons_unchanged'] is True
         and bridge['numerical_suite_pass_inferred'] is False,
         'exact actual observational transport scope')

    def journal(name, expected):
        path = folder + '/' + name
        if path not in logical:
            need(not expected, 'no missing nonempty original journal')
            return
        raw = get(path)
        parsed = [json.loads(line) for line in raw.splitlines()]
        need(parsed == expected and raw == b''.join(
             (json.dumps(row, sort_keys=True) + '\n').encode() for row in expected),
             'whole exact original journal ' + name)

    journal('records.jsonl', bridge['records'])
    journal('metadata-getters.jsonl', bridge['metadata_getters'])
    need(bridge['calls'] == bridge['attempts'] == len(bridge['records']), 'all successful getter attempts')
    need(bridge['metadata_getter_count'] == len(bridge['metadata_getters']), 'all recorded metadata getters')
    seen_metadata_frames = set()
    for item in bridge['metadata_getters']:
        frame = item['frame']
        need(1 <= frame <= count and frame not in seen_metadata_frames, 'unique actual metadata frame')
        seen_metadata_frames.add(frame)
        need(len(item['original_command']) == 2 and item['original_command'][0] == 13
             and item['actual_command'] == item['original_command'] + [1], 'exact omitted-mode mapping')
        command, record = command_record(requests[frame - 1], responses[frame - 1])
        need(command == item['actual_command'] + [0] * 5
             and record['opcode'] == item['opcode'] == 13 and record['value'] == item['value'],
             'actual metadata command and response')
        payload = bytes.fromhex(record['payload_hex'])
        need(len(payload) == item['payload_bytes'] == 128 and sha(payload) == item['payload_sha256'],
             'full actual metadata response payload')

    used_borrowed_owners = set()
    def borrowed_owner(row):
        name = local_name(row['path'])
        need(name == 'owners/' + row['sha256'] + '.bin.xz' and row['pointer'] > 0,
             'closed actual borrowed-owner identity')
        used_borrowed_owners.add(folder + '/' + name)
        raw = owner_bytes('borrowed-gradient/' + name)
        need(len(raw) == row['length'] and sha(raw) == row['sha256'], 'full borrowed owner bytes')
        return raw

    acquired_count = borrowed_count = mapping_handoffs = 0
    previous_frame = 0
    for number, row in enumerate(bridge['records'], 1):
        attempt = load_json(get, folder + '/attempt-%06d.json' % number)
        need(attempt['attempt'] == number and attempt['status'] == row['status']
             and attempt['all_owner_bytes_restored'] is True, 'complete final successful attempt record')
        for key in ('input', 'gradient', 'token', 'reference_word_offset', 'first_frame', 'before', 'acquired', 'getter_record'):
            need(attempt[key] == row[key], 'actual attempt/record agreement ' + key)
        need(row['all_owner_bytes_restored'] is True
             and row['numeric_expectations_modified'] is False
             and row['successful_mapping_handoffs_verified'] is True
             and row['physical_pointer_identity_required_only_for_original_refusal_assertions'] is True,
             'actual borrow bridge checks and unchanged refusal assertions')
        first, last = row['first_frame'], row['last_frame']
        need(previous_frame <= first < last <= count, 'ordered original native bridge frames')
        previous_frame = last
        before = borrowed_owner(row['before'])
        acquired = borrowed_owner(row['acquired'])
        restored = borrowed_owner(row['restored'])
        need(before == restored, 'every original native owner byte restored')
        need(row['before']['pointer'] != row['acquired']['pointer'], 'successful getter mapping handoff')
        memory = Memory(before)
        original_node = memory.node(memory.public_node(row['input']))
        gradient = original_node[48] if original_node[45] else 0
        need(gradient == row['gradient'] and gradient > 0, 'actual original gradient binding')
        descriptor = memory.node(gradient)
        need(descriptor[24] == row['token'] and descriptor[25] == descriptor[30] == 1
             and memory.public_node(row['token']) == gradient, 'unchanged public singleton assertion')
        page = memory.q(4096 + (gradient >> 8) * 8)
        need(page & (1 << 63), 'actual native descriptor page')
        at = memory.start + (page & ((1 << 63) - 1)) + (gradient & 255) * 672 + 200
        need(at == row['reference_word_offset'] and 0 <= at <= len(before) - 8,
             'native-only complete reference-word address')
        command, record = command_record(requests[first], responses[first])
        need(command == [91, row['input']] + [0] * 6 and record == row['getter_record']
             == dict(opcode=91, value=row['token'], payload_hex=''), 'actual original getter frame')
        mapping_handoffs += 1
        if row['status'] == 'ACQUIRED_REFERENCE_BALANCED_BY_NATIVE_RELEASE':
            need(last == first + 2 and len(acquired) == len(before)
                 and struct.unpack_from('<Q', before, at)[0] == 1
                 and struct.unpack_from('<Q', acquired, at)[0] == 4294967298
                 and before[:at] == acquired[:at] and before[at + 8:] == acquired[at + 8:],
                 'only native reference encoding changed during acquisition')
            command, record = command_record(requests[first + 1], responses[first + 1])
            need(command == [41, row['token']] + [0] * 6
                 and record == row['release_record'] == attempt['release_record']
                 == dict(opcode=41, value=1, payload_hex='')
                 and attempt['restored'] == row['restored'], 'actual one-reference release')
            need(row['acquired']['pointer'] != row['restored']['pointer'], 'successful release mapping handoff')
            acquired_count += 1
            mapping_handoffs += 1
        else:
            need(row['status'] == 'BORROWED_NATIVE_GETTER_UNCHANGED' and last == first + 1
                 and acquired == before and row['release_record'] is None
                 and row['restored'] == row['acquired'], 'unchanged original borrowed getter')
            borrowed_count += 1
    need(bridge['balanced_acquisitions'] == acquired_count
         and bridge['predecessor_borrowed_calls'] == borrowed_count,
         'complete reported bridge outcome population')
    need({name for name in logical if name.startswith(folder + '/owners/')} == used_borrowed_owners,
         'all complete actual borrowed-owner files verified')
    need({name for name in logical if name.startswith(folder + '/attempt-')} ==
         {folder + '/attempt-%06d.json' % i for i in range(1, bridge['attempts'] + 1)},
         'all final original attempt files verified')
    return dict(path=base, index=report['index'], name=report['name'], frames=count,
                requests=pin(requests_raw), responses=pin(responses_raw), terminal=pin(transport_raw),
                original_owner_blobs=len(owner_blobs), original_owner_bytes=owner_bytes_total,
                original_owner_observations=len(report['owner_records']),
                borrowed_calls=bridge['calls'], balanced_acquisitions=acquired_count,
                predecessor_borrowed_calls=borrowed_count, borrowed_owner_files=len(used_borrowed_owners),
                recorded_successful_mapping_handoffs=mapping_handoffs,
                metadata_getter_frames=len(seen_metadata_frames),
                all_bridge_owner_bytes_and_request_response_frames_verified=True,
                historical_live_mapping_assertions_bound_to_exact_source_and_zero_exit=True,
                old_process_mappings_reobserved=False)


def verify(get, original, logical, evidence, output):
    configuration, references, Memory, source_functions, owner_functions, source = source_proof(
        get, original, logical, evidence)
    terminal = terminal_proof(get, evidence, logical)
    preparation = load_json(get, 'preparation/report.json')
    need(preparation['status'] ==
         'PASS_UNCHANGED_COMPARATORS_WITH_EXPLICIT_BORROWED_TRANSPORT_AND_ACTUAL_BUILD'
         and preparation['source'] == SOURCE and preparation['native'] == IMAGE
         and preparation['actual_build'] == BUILD_SHA
         and preparation['original_case_counts'] == [26, 32, 14, 4]
         and preparation['original_assertions_changed'] is False
         and preparation['native_or_Torch_executed'] is False,
         'complete source preparation and original actual-build admission')
    by_original = {row['original_path']: row for row in logical.values()}
    for name, expected in preparation['inputs'].items():
        row = by_original[name]
        need(all(row[k] == expected[k] for k in ('bytes', 'sha256', 'mode', 'physical')),
             'original preparation physical input unchanged through sealing')
        need(pin(original(name)) == {k: expected[k] for k in ('bytes', 'sha256')},
             'complete original source admission input')
    report = load_json(get, 'native/report.json')
    need(report['status'] == 'PASS' and report['native_executed'] is True
         and report['source_sha256'] == SOURCE and report['native_sha256'] == IMAGE
         and report['actual_build_sha256'] == BUILD_SHA and report['all_inputs_unchanged'] is True
         and report['cases'] == report['passed_cases'] == 76 and report['failed_cases'] == 0
         and report['assertions'] == 481580 and report['frames'] == 82765
         and report['torch_executed'] is False and report['old_pass_transferred'] is False
         and report['assertions_or_expectations_modified'] is False
         and report['whole_pytorch_rewrite_complete'] is False,
         'entire finite original76 actual execution report')
    for name, expected in report['inputs'].items():
        need(pin(original(name)) == {k: expected[k] for k in ('bytes', 'sha256')},
             'every full actual runner input')
    need([(r['name'], r['expected_cases']) for r in report['native_suites']] == SUITES,
         'complete native suite order and population')
    metrics = ('assertions', 'frames', 'exact_words', 'full_rng_bytes', 'rollback_bytes')
    totals = {key: 0 for key in metrics}
    cases = []
    suite_proofs = []
    all_transport_paths = set()
    for position, (name, count) in enumerate(SUITES):
        suite_row = report['native_suites'][position]
        suite_raw = get('native/' + name + '/report.json')
        suite = json.loads(suite_raw)
        need(suite_row['status'] == 'PASS' and suite_row['qualified'] is True
             and suite_row['exit_code'] == 0 and suite_row['stderr_bytes'] == 0
             and suite_row['stdout_EOF'] is True and suite_row['stderr_EOF'] is True
             and suite_row['report_sha256'] == sha(suite_raw), 'real complete original suite terminal')
        for stream in ('stdout', 'stderr'):
            raw = get('native/' + name + '.' + stream)
            need(sha(raw) == suite_row[stream + '_sha256']
                 and (stream != 'stderr' or len(raw) == suite_row['stderr_bytes'] == 0),
                 'complete original suite stream')
        need(suite['status'] == 'PASS' and suite['native_executed'] is True
             and suite['cases'] == suite['passed_cases'] == count
             and suite['failed_cases'] == 0 and len(suite['rows']) == count
             and suite['source_sha256'] == SOURCE and suite['native_sha256'] == IMAGE
             and suite['observer_sha256'] == source['actual_observer']['sha256']
             and suite['all_inputs_unchanged'] is True
             and suite.get('all_sessions_eof_exit_zero', suite.get('all_executed_sessions_eof_exit_zero')) is True,
             'all original cases and zero-exit sessions in suite ' + name)
        cfg = configuration['suites'][position]
        need(suite['reference_sha256'] == cfg['reference']['sha256']
             and suite['probe_sha256'] == cfg['probe']['sha256'], 'same frozen actual reference population')
        reference = json.loads(references[(name, 'reference')])
        need(len(reference['rows']) == count and reference['cases'] == count,
             'entire original reference population')
        custody = load_json(get, 'native/' + name + '/input-custody.json')
        need(set(custody) == set(suite['inputs_sha256']), 'all complete suite input copies')
        for original_path, digest in suite['inputs_sha256'].items():
            expected = custody[original_path]
            actual = original(original_path)
            need(sha(actual) == digest == expected['sha256'] and len(actual) == expected['bytes']
                 and get('native/' + name + '/' + local_name(expected['copy'])) == actual,
                 'whole original/copy equality for every suite input')
        argv = suite_row['argv']
        need(argv[1:4] == ['-I', '-S', '-B'] and '--prepare-only' not in argv
             and argv[4] == ROOT + '/native/frozen/' + cfg['reader'], 'actual unchanged frozen reader command')
        for flag, expected in (('--binary', ROOT + '/native/profile/heptatorch'),
                               ('--source', ROOT + '/native/profile/runtime.hepta'),
                               ('--observer', ROOT + '/native/native_observer_bool700_legacy.py'),
                               ('--expected-native-sha256', IMAGE), ('--expected-source-sha256', SOURCE)):
            need(argv.count(flag) == 1 and argv[argv.index(flag) + 1] == expected,
                 'exact actual source/image/observer argument')
        need([r['index'] for r in suite['rows']] == list(range(count)), 'no omitted or repeated case')
        if 'selected_case_indices' in suite:
            need(suite['selected_case_indices'] == list(range(count)), 'entire originally selected population')
        suite_cases = []
        for row in suite['rows']:
            index = row['index']
            need(row['status'] == 'PASS' and row['exit_code'] == 0 and row['error'] is None
                 and row['mismatches'] == [] and row['name'] == reference['rows'][index]['name'],
                 'real complete case verdict on its original reference')
            base = 'native/' + name + '/case-%02d' % index
            case = load_json(get, base + '/report.json')
            need(all(case[k] == value for k, value in row.items()), 'entire original per-case verdict')
            proof = case_proof(get, logical, base, case, Memory, source_functions, owner_functions)
            proof['suite'] = name
            cases.append(proof)
            suite_cases.append(proof)
            all_transport_paths.add(base + '/raw/transport.json')
        for metric in metrics:
            actual = sum(r[metric] for r in suite['rows'])
            need(actual == suite[metric] == suite_row[metric], 'complete original counter ' + metric)
            totals[metric] += actual
        need(sum(r['frames'] for r in suite_cases) == suite['frames'], 'all original frames per suite')
        suite_proofs.append(dict(name=name, cases=count, report=pin(suite_raw),
                                assertions=suite['assertions'], frames=suite['frames'],
                                complete_input_copies=len(custody)))
    need(all_transport_paths == {p for p in logical if p.startswith('native/')
                                 and p.endswith('/raw/transport.json')}, 'closed actual native session population')
    need(len(cases) == 76 and all(totals[k] == report[k] for k in metrics)
         and totals['frames'] == 82765 and totals['assertions'] == 481580,
         'every original session and complete aggregate counters')
    proof_rows = enc(cases)
    save(output / 'case-transport-proofs.json', proof_rows)
    return dict(schema='heptatorch.original76.NG3951.recorded-evidence-verification.v1',
        status='PASS_COMPLETE_ORIGINAL76_RECORDED_EVIDENCE', source_proof=source,
        authoritative_terminal=terminal, suites=suite_proofs, cases=76, **totals,
        case_transport_proofs=pin(proof_rows),
        original_owner_blobs=sum(r['original_owner_blobs'] for r in cases),
        original_owner_bytes=sum(r['original_owner_bytes'] for r in cases),
        original_owner_observations=sum(r['original_owner_observations'] for r in cases),
        borrowed_calls=sum(r['borrowed_calls'] for r in cases),
        balanced_acquisitions=sum(r['balanced_acquisitions'] for r in cases),
        predecessor_borrowed_calls=sum(r['predecessor_borrowed_calls'] for r in cases),
        borrowed_owner_files=sum(r['borrowed_owner_files'] for r in cases),
        recorded_successful_mapping_handoffs=sum(r['recorded_successful_mapping_handoffs'] for r in cases),
        metadata_getter_frames=sum(r['metadata_getter_frames'] for r in cases),
        all_original_reference_and_comparison_bytes_unchanged=True,
        all_recorded_owner_handoffs_and_native_reference_balances_verified=True,
        all_original_raw_frames_preserved_and_parsed=True,
        historical_original76_execution_verified=True, old_process_mappings_reobserved=False,
        native_executed_by_reader=False, Torch_executed=False,
        restored_image_numerical_qualification=False, source33_complete=False,
        whole_original35_qualified=False, default_runtime_promoted=False, full_rewrite_complete=False)
