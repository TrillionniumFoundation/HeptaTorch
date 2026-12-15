#!/usr/bin/env python3
"""Read all original public-SGD5 records; never execute an archived source or product."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import stat
import struct

ROOT = 'runner-temp/successor2044-original35-ci/qualification/original35/'
FRAME = struct.Struct('<8sQ')
RECORD = struct.Struct('<4Q')
MAX_FILE = 67108864
MAX_SNAPSHOT_LINE = 16777216
MAX_OWNER_DECODED_PER_CASE = 536870912
RESULT_REF = 0xfe000000
# Exact original bridge TENSOR_FIELDS; source SHA c2888687f8876ad3505f0e13c9aecddc45695eff22bfdd9fa16d760f9aa3dac5.
TENSOR_FIELDS = {
    2:(2,3), 3:(2,), 4:(2,), 5:(1,2), 6:(1,), 7:(1,), 8:(1,), 9:(1,),
    10:(1,), 11:(1,), 12:(1,), 13:(1,), 15:(1,2,3), 16:(1,2), 17:(1,),
    18:(1,), 19:(1,), 20:(2,), 21:(2,), 22:(1,2), 23:(2,), 24:(1,2,3),
    25:(1,2), 26:(1,2,3), 27:(1,2), 28:(1,2,3,4,5), 29:(1,2),
    30:(1,), 31:(1,), 32:(1,2), 36:(1,2), 37:(1,2), 39:(1,), 40:(1,),
    41:(1,), 42:(1,), 46:(1,), 55:(1,),
}
PLAN = (
    ('cross-frame-SGD-momentum', 64),
    ('cross-frame-SGD-dampening', 64),
    ('cross-frame-SGD-nesterov', 64),
    ('cross-frame-SGD-momentum-weight-decay', 64),
    ('owned-v2-300-prefix-SGD-across-capacity-growth', 32),
)


def need(value, message):
    if not value:
        raise ValueError(message)


def unique(items):
    value = {}
    for key, item in items:
        need(key not in value, 'no duplicate original JSON key')
        value[key] = item
    return value


def parse(raw):
    return json.loads(raw, object_pairs_hook=unique,
        parse_constant=lambda _x: (_ for _ in ()).throw(ValueError('nonfinite original JSON')))


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def canonical(value):
    # Exact original legacy_owner_rules.py canonical function, without a newline.
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def identity(st):
    return (st.st_dev, st.st_ino, st.st_mode, st.st_nlink, st.st_size,
        st.st_uid, st.st_gid, st.st_mtime_ns, st.st_ctime_ns)


def read(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
        and before.st_size <= MAX_FILE, 'bounded whole regular original evidence body')
    raw = path.read_bytes()
    need(len(raw) == before.st_size and identity(path.lstat()) == identity(before),
        'unchanged whole original evidence body')
    return raw


def framed(raw, magic):
    output, cursor = [], 0
    while cursor < len(raw):
        need(cursor + FRAME.size <= len(raw), 'complete original frame header')
        tag, length = FRAME.unpack_from(raw, cursor)
        end = cursor + FRAME.size + length
        need(tag == magic and 32 <= length <= 1048576 and end <= len(raw),
            'original frame magic, bounded full payload and exact extent')
        output.append(raw[cursor:end])
        cursor = end
    need(cursor == len(raw), 'all original stream bytes consumed')
    return output


def wire(requests, responses, row, steps, events):
    req = framed(requests, b'HTOWNR01')
    res = framed(responses, b'HTOWNS01')
    need(len(req) == len(res) == row['frames']
        and len(requests) == row['request_bytes'] and len(responses) == row['response_bytes'],
        'all original requests, responses and frame totals')
    digest = bytes(32)
    metadata, updates, bindings, all_bindings = [], [], {}, []
    need(len(events) == len(req), 'one original Owner event per complete frame')
    for a, b, event in zip(req, res, events):
        rmagic, count, size, reserved = struct.unpack_from('<8sQQQ', a, FRAME.size)
        need(rmagic == b'HTORCH03' and size == len(a) - FRAME.size
            and 32 + count * 64 <= size and reserved == 0, 'complete original protocol3 request')
        magic, version, observed_count, status = struct.unpack_from('<8sQQQ', b, FRAME.size)
        need(magic == b'HTORSP03' and version == 3 and status == 0
            and observed_count == count, 'original successful full response; no status substitution')
        commands = [list(struct.unpack_from('<8Q', a, FRAME.size + 32 + i * 64))
                    for i in range(count)]
        logical_commands = event['commands']
        need(event['expected_status'] == 0 and event['error'] is None
            and len(logical_commands) == count, 'original logical Owner commands and complete successful frame')
        tickets = event['tickets']
        produced = {ticket['logical']: ticket['record'] for ticket in tickets}
        by_record = {ticket['record']: ticket for ticket in tickets}
        need(len(produced) == len(by_record) == len(tickets), 'unique original creation tickets')
        def resolve(logical, ordinal):
            if logical == 0:
                return 0
            if logical in produced:
                need(produced[logical] < ordinal, 'original backward-only result reference')
                return RESULT_REF | (produced[logical] + 1)
            return bindings.get(logical, logical)
        for ordinal, (actual, logical) in enumerate(zip(commands, logical_commands)):
            need(type(logical) is list and len(logical) == 8, 'all eight original logical command words')
            expected = list(logical)
            for field in TENSOR_FIELDS.get(logical[0], ()):
                expected[field] = resolve(logical[field], ordinal)
            need(actual == expected, 'complete original wire command follows only the frozen typed-ID mapping')
            need(actual[0] not in (34, 35), 'fixed original five SGD schedules have no join payload')
        cursor = FRAME.size + 32
        pending = dict(bindings)
        for ordinal, command in enumerate(commands):
            need(cursor + RECORD.size <= len(b), 'complete original command result header')
            opcode, error, value, length = RECORD.unpack_from(b, cursor)
            cursor += RECORD.size
            need(opcode == command[0] and error == 0 and cursor + length <= len(b),
                'every original command/result opcode and full body')
            payload = b[cursor:cursor + length]
            cursor += length
            if ordinal in by_record:
                ticket = by_record[ordinal]
                need(ticket['opcode'] == opcode and ticket['count'] > 0 and not payload,
                    'original ticket identifies the complete successful Tensor result')
                generation, kind, slot = value >> 32, (value >> 24) & 255, value & 0xffffff
                need(generation > 0 and kind == 1 and 1 <= slot <= 65536,
                    'actual native Tensor ID retains its generation and slot')
                pending[ticket['logical']] = value
                all_bindings.append({'logical_client_id': ticket['logical'], 'actual_native_id': value,
                    'generation': generation, 'slot': slot, 'request_record': ordinal + 1})
            if opcode == 13:
                need(length == 128, 'all sixteen actual metadata words')
                words = struct.unpack('<16Q', payload)
                logical = logical_commands[ordinal][1]
                need(value == pending.get(logical, logical), 'actual metadata result names the original Tensor')
                metadata.append({'logical_client_id': logical, 'actual_native_id': value, 'StorageID': words[11],
                    'VersionID': words[12], 'counter': words[13],
                    'storage_offset_bytes': words[14], 'storage_bytes': words[15]})
            if opcode == 25:
                at = command[5]
                need(at >= 32 + count * 64 and at % 8 == 0 and at + 40 <= size,
                    'entire original five-word SGD option payload')
                options = list(struct.unpack_from('<5Q', a, FRAME.size + at))
                updates.append({'step': command[4], 'command': command, 'options': options})
        need(cursor == len(b), 'every original response byte consumed')
        bindings = pending
        digest = hashlib.sha256(digest + a + b).digest()
    need(digest.hex() == row['v3_bridge']['ordered_wire_sha256'],
        'complete original ordered request/response SHA chain')
    need(len(updates) == steps and [u['step'] for u in updates] == list(range(1, steps + 1)),
        'all original SGD25 updates, including equal and unequal Version steps')
    need(all_bindings == row['v3_bridge']['actual_typed_bindings'],
        'every actual Tensor creation binding equals the original complete ledger')
    bridge = row['v3_bridge']['raw_metadata_records']
    need(len(bridge) == len(metadata), 'complete original raw metadata population')
    for original, observed in zip(bridge, metadata):
        need({key: original[key] for key in observed} == observed,
            'actual wire words equal original bridge records; no Version or identity normalization')
    return {'requests': pin(requests), 'responses': pin(responses), 'frames': len(req),
        'ordered_wire_sha256': digest.hex(), 'all25_updates': updates,
        'raw_metadata_records': metadata, 'actual_typed_bindings': all_bindings}


def owner(path, event_raw, row):
    events = parse(event_raw)
    need(type(events) is list and len(events) == row['frames'],
        'one full original Owner event per request/response frame')
    wanted = set()
    for event in events:
        need(event['expected_status'] == 0
            and event['error'] is None, 'original Owner event command ledger and successful status')
        wanted.update((event['before'], event['after']))
    seen, decoded, count = set(), 0, 0
    before = identity(path.lstat())
    need(stat.S_ISREG(before[2]) and before[3] == 1 and before[4] <= MAX_FILE,
        'bounded original complete compressed Owner journal')
    with gzip.open(path, 'rb') as stream:
        while True:
            line = stream.readline(MAX_SNAPSHOT_LINE + 1)
            if not line:
                break
            need(len(line) <= MAX_SNAPSHOT_LINE and line.endswith(b'\n'),
                'bounded complete original Owner JSONL line')
            decoded += len(line)
            count += 1
            need(decoded <= MAX_OWNER_DECODED_PER_CASE and count <= 100000,
                'complete Owner journal has explicit decoded bounds')
            value = parse(line)
            need(set(value) == {'sha256', 'snapshot'} and value['sha256'] not in seen,
                'unique complete original Owner snapshot')
            need(hashlib.sha256(canonical(value['snapshot'])).hexdigest() == value['sha256'],
                'entire original snapshot canonical hash without projection')
            need(set(value['snapshot']['tables']) == set(map(str, range(1, 9))),
                'all eight original Owner tables retained')
            seen.add(value['sha256'])
    need(identity(path.lstat()) == before and seen == wanted,
        'complete original compressed EOF and exact event-to-snapshot set')
    need(row['private_node_observer']['frames_checked'] == len(events)
        and row['private_node_observer']['status'] == 'PASS', 'original observer report agrees')
    return {'events': pin(event_raw), 'frames': len(events), 'unique_snapshots': count,
        'decoded_owner_bytes': decoded, 'all_eight_tables_preserved': True,
        'original_semantic_owner_verifier_reexecuted': False}


def state_rows(row, steps):
    observations = row['optimizer_version_observations']
    need(type(observations) is list and len(observations) == steps + 1
        and [x['step'] for x in observations] == list(range(steps + 1)),
        'complete initial observation plus every original SGD step')
    differences, output = [], []
    for observation in observations:
        need(observation['optimizer'] == 'SGD' and len(observation['parameters']) == 1
            and len(observation['states']) == 1, 'original one-parameter/one-state schedule')
        parameter = observation['parameters'][0]
        state = observation['states'][0]
        need(state['state'] == 'momentum_buffer' and type(state['native_version']) is int,
            'original actual public momentum state observation')
        if observation['step'] == 0:
            need(state['pytorch_state_exists'] is False and state['pytorch_version'] is None
                and state['absolute_versions_equal'] is None, 'original pre-creation Torch state remains absent')
        else:
            need(state['pytorch_state_exists'] is True and type(state['pytorch_version']) is int
                and state['absolute_versions_equal'] == (state['native_version'] == state['pytorch_version']),
                'original Version equality flag is recomputed from untouched actual integers')
            if not state['absolute_versions_equal']:
                differences.append(dict(state, step=observation['step'], optimizer='SGD'))
        need(parameter['equal'] is True and parameter['native_version'] == parameter['pytorch_version'],
            'original parameter Version equality remains strict')
        output.append({'step': observation['step'], 'parameter': parameter, 'state': state})
    need(differences == row.get('explicit_state_version_differences', []),
        'entire original mismatch ledger, in order, derived from all original steps')
    raw = row['v3_bridge']['raw_metadata_records']
    for key, logical in (('parameter', output[0]['parameter']['native_handle']),
                         ('state', output[0]['state']['native_handle'])):
        actual = [record for record in raw if record['logical_client_id'] == logical]
        need(len(actual) == len(output), 'complete per-object native metadata sequence')
        for record, item in zip(actual, output):
            need(record['counter'] == item[key]['native_version'],
                'original recorded public Version equals exact wire metadata counter')
            if key == 'parameter':
                need(record['StorageID'] == item[key]['native_owner'],
                    'original parameter Storage identity equals the actual metadata word')
    return output, differences


def verify_paths(roles, config):
    need(config['schema'] == 'heptatorch.public-sgd283.original-records-transport.v1'
        and config['original'] == {'run_id': 49446551338, 'attempt': 1,
            'head_sha': '37d39e664fb73b8ab11c67fd5552e08eb76a45e4',
            'branch': 'codex/hia-native-20261210-closure',
            'workflow': '.github/workflows/successor2044-original35.yml',
            'job_id': 152209093233, 'conclusion': 'success'}
        and config['artifact'] == {'id': 16836126791,
            'name': 'successor2044-original35-49446551338-1', 'bytes': 741792595,
            'sha256': 'da4d5bdb8d988d8fcd5a7588bc4d2e4a6324fb1fd831930e87bd8a10c9a74896'},
        'same exact historical run and whole original artifact')
    report_path = ROOT + 'original-report.json'
    need(report_path in roles, 'complete original35 report is present')
    raw = read(roles[report_path])
    need(pin(raw)['sha256'] == '9d7da8cca70a2e70dcc59030283a5a8424a90270afb044f0f803f0e7a291a843',
        'original report SHA printed by actual49446551338, without reconstruction')
    original = parse(raw)
    need(original['status'] == 'PASS' and original['failed_cases'] == 0
        and original['cases'] == original['expected_cases'] == len(original['rows']) == 35,
        'unchanged original35 producer report')
    result = verify_cases(roles, original['rows'])
    result['whole_original_report'] = pin(raw)
    result['original_run'] = config['original']
    result['original_artifact'] = config['artifact']
    return result


def verify_cases(roles, rows):
    by_name = {row['case']: row for row in rows}
    need(len(by_name) == len(rows), 'unique original case names')
    output, updates, differences = [], 0, 0
    for case, steps in PLAN:
        need(case in by_name, 'every complete original SGD schedule present')
        row = by_name[case]
        need(row['status'] == 'PASS' and row['optimizer_steps'] == steps,
            'original successful SGD schedule has its full step count')
        key = hashlib.sha256(case.encode()).hexdigest()[:16]
        prefix = ROOT + 'wire/' + key + '/'
        owner_prefix = ROOT + 'observer/owners/' + key + '/'
        expected_owner = '/home/runner/work/_temp/successor2044-original35-ci/qualification/original35/observer/owners/' + key
        need(row['private_node_observer']['snapshot_directory'] == expected_owner,
            'original exact Owner path for this case')
        required = [prefix + 'requests.frames.bin', prefix + 'responses.frames.bin',
                    owner_prefix + 'events.json', owner_prefix + 'snapshots.jsonl.gz']
        need(all(p in roles for p in required), 'all original wire and Owner bodies')
        event_raw = read(roles[required[2]])
        events = parse(event_raw)
        need(type(events) is list, 'complete original Owner event list')
        wire_result = wire(read(roles[required[0]]), read(roles[required[1]]), row, steps, events)
        owner_result = owner(roles[required[3]], event_raw, row)
        observations, unequal = state_rows(row, steps)
        updates += steps
        differences += len(unequal)
        output.append({'case': case, 'steps': steps, 'wire': wire_result, 'Owner': owner_result,
            'initial_and_all_step_observations': observations, 'all_original_differences': unequal,
            'original_unequal_count': len(unequal)})
    need(len(output) == 5 and updates == 288 and differences == 283,
        'entire historical five schedules/288 steps/283 actual differences, no selection of failures only')
    return {'schema': 'heptatorch.public-sgd283.complete-original-read.v1',
        'status': 'PASS_ORIGINAL_BYTES_AND_INTERNAL_RECORD_BINDING_ONLY', 'cases': 5,
        'optimizer_steps': updates, 'historical_Version_differences': differences, 'rows': output,
        'native_or_Torch_executed': False, 'original_report_rewritten': False,
        'original_Version_gap_closed': False, 'historical_owner_semantic_PASS_transferred': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--decoded-directory', type=Path, required=True)
    parser.add_argument('--config', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    decoded = args.decoded_directory.resolve(strict=True)
    ledger = parse(read(decoded / 'roles.json'))
    need(ledger['status'] == 'PASS_COMPLETE_ORIGINAL_BYTES'
        and len(ledger['roles']) <= 512
        and [row['body_file'] for row in ledger['roles']] ==
            ['%04d.bin' % index for index in range(len(ledger['roles']))],
        'complete bounded carrier decoder output uses only its numeric ordinary filenames')
    roles = {row['role']: decoded / row['body_file'] for row in ledger['roles']}
    need(len(roles) == len(ledger['roles']), 'all decoded original roles are unique')
    for row in ledger['roles']:
        need(pin(read(roles[row['role']])) == {k: row[k] for k in ('bytes', 'sha256')},
            'complete decoded original role identity')
    config_raw = read(args.config)
    need('recovery-config.json' in roles and read(roles['recovery-config.json']) == config_raw,
        'standalone verifier uses the entire config actually transported with original records')
    result = verify_paths(roles, parse(config_raw))
    with args.output.open('xb') as output:
        output.write(canonical(result) + b'\n')
    print(json.dumps({'status': result['status'], 'cases': 5, 'optimizer_steps': 288,
        'historical_Version_differences': 283, 'original_Version_gap_closed': False}))


if __name__ == '__main__':
    main()
