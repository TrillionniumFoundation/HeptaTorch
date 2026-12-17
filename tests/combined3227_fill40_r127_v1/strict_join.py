#!/usr/bin/env python3
"""Join actual native40 with the original fixed40 and replay all recorded public Tensor reads."""
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import struct
import sys
import traceback

FIELDS = ('dtype', 'element_size', 'shape', 'strides', 'numel', 'storage_offset', 'storage_bytes',
          'version', 'requires_grad', 'is_leaf', 'is_view', 'retains_grad', 'logical_hex', 'storage_hex')
FIXED = {
 'report.json': (14269, '25c1f62e2e1920600884407780514934d8494966f625148d009f5d1773af0cfb'),
 'actual-provenance/report.json': (17115, '7e9f391bbd7aaa10e3e74bc9d50bceed106e4bc8dc15c47de0b9254ba982e4ac'),
 'actual-provenance/native-reference.json': (591257, 'a8bb01edb8ec19c2d4c632ce918f4936f5ad750b378d829ea2ddc09b7c41b6fa'),
 'actual-provenance/elementary-matmul-report.json': (607840, 'b93ea482c9eafc81a55d06e12fa11fdc3026c4e95ae2798dace76446fc3c8e51'),
}
NATIVE_INDEX = dict(bytes=3773, sha256='8607f8e365f7fae7508400256043cc6eb0cf681c16cb79d542d146a34c241a21')
FIXED_INDEX = dict(bytes=1159, sha256='8657a7cd479af35bd2df7847a88f575091989c542dfe2fa49355b99d2b0f4937')
CASES = dict(bytes=84168, sha256='1906502d4a96158f4b42ef2e10d8e10420f2c24e3dba0091f55da224ea352565')
ELEVEN_KEYS = {
 'direct_url_archive_sha256_matches', 'direct_url_matches', 'distribution_version_matches',
 'git_matches_oracle_build_pin', 'pip_report_archive_sha256_matches', 'pip_report_requested',
 'pip_report_url_matches', 'pip_report_version_matches', 'platform_matches', 'python_matches',
 'version_backend_matches',
}


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Bound:
    def __init__(self):
        self.inputs = {}

    def read(self, path, expected=None):
        path = Path(path)
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode) and not path.is_symlink() and before.st_nlink == 1,
             'complete ordinary original ' + str(path))
        raw = path.read_bytes()
        after = path.lstat()
        need(len(raw) == before.st_size and all(getattr(before, k) == getattr(after, k)
             for k in ('st_dev', 'st_ino', 'st_mode', 'st_size', 'st_mtime_ns', 'st_ctime_ns')),
             'stable complete original ' + str(path))
        actual = pin(raw)
        if expected is not None:
            need(actual == {k: expected[k] for k in ('bytes', 'sha256')}, 'entire original pin ' + str(path))
        key = str(path)
        need(key not in self.inputs or self.inputs[key] == actual, 'unchanged bound original ' + key)
        self.inputs[key] = actual
        return raw

    def json(self, path, expected=None):
        return json.loads(self.read(path, expected))

    def source(self, root, expected):
        raw = self.read(root / 'source-index.json', expected)
        index = json.loads(raw)
        need({p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()}
             == set(index['files']) | {'source-index.json'}, 'entire original source census')
        for name, wanted in index['files'].items():
            self.read(root / name, wanted)
        return index

    def unchanged(self):
        for name, expected in list(self.inputs.items()):
            self.read(name, expected)


def receipt(bound, directory, expected):
    actual = bound.json(directory / 'runner.json')
    need(actual == expected and actual['started'] and actual['pid'] > 0 and actual['exit_code'] == 0
         and actual['stdout_EOF'] and actual['stderr_EOF'] and actual['stderr_bytes'] == 0
         and not actual['forced_cleanup'] and not actual.get('timed_out')
         and not actual.get('execution_error') and not actual['cleanup_errors']
         and not actual['running_descendants_after_cleanup'] and not actual['terminated_process_groups'],
         'whole actual successful original process and cleanup')
    intent = bound.json(directory / 'request-intent.json')
    need(intent['argv'] == actual['argv'] and intent['timeout_seconds'] == actual['timeout_seconds'],
         'whole original actual argv and timeout intent')
    for channel in ('stdout', 'stderr'):
        bound.read(directory / ('runner.' + channel),
                   dict(bytes=actual[channel + '_bytes'], sha256=actual[channel + '_sha256']))
    return actual, intent


def framed(raw, magic):
    result, at = [], 0
    while at < len(raw):
        need(at + 16 <= len(raw), 'complete recorded outer frame header')
        actual, size = struct.unpack_from('<8sQ', raw, at)
        need(actual == magic and 32 <= size <= 1048576 and at + 16 + size <= len(raw),
             'complete bounded recorded outer frame')
        result.append(raw[at + 16:at + 16 + size])
        at += 16 + size
    need(at == len(raw), 'all complete original transport bytes consumed')
    return result


def replay_case(bound, case_dir, row, spec, O, image):
    transport = bound.json(case_dir / 'raw/transport.json')
    frames = bound.json(case_dir / 'frames.json')
    requests = framed(bound.read(case_dir / 'raw/requests.frames.bin'), b'HTOWNR01')
    responses = framed(bound.read(case_dir / 'raw/responses.frames.bin'), b'HTOWNS01')
    count = len(frames)
    need(count == row['frames'] == transport['frames'] == len(transport['rows']) == len(requests) == len(responses)
         and row['complete_Owner_endpoints'] == 2 * count and row['native_exit_code'] == transport['exit_code'] == 0
         and row['actual_pid'] == transport['pid'] > 0 and transport['executable_sha256'] == image['sha256']
         and transport['responses_before_stdin_eof'] is True,
         'every original frame and real native child identity')
    nodes, observations = {}, []
    names = ['a'] if spec['kind'] == 'leaf' else ['a', 'b', 'seed']
    previous = pending = final_raw = None
    initial_found = False
    totals = dict(frames=count, complete_Owner_endpoints=2 * count, public_tensor_reads=0,
                  fill_successes=0, fill_refusals=0, saved_version_refusals=0, freed_graph_refusals=0)
    cache = {}

    def owner(endpoint):
        expected_path = case_dir / 'owners' / (endpoint['raw']['sha256'] + '.gz')
        need(endpoint['archive']['path'] == str(expected_path), 'contained exact complete Owner archive')
        key = str(expected_path)
        if key in cache:
            raw = cache[key]
        else:
            compressed = bound.read(expected_path, endpoint['archive'])
            raw = gzip.decompress(compressed)
            need(pin(raw) == endpoint['raw'], 'complete decompressed physical Owner identity and gzip CRC')
            cache.clear()
            cache[key] = raw
        need(endpoint['length'] == len(raw) and endpoint['live'] == 1
             and ((endpoint['pointer'] == 0) == (len(raw) == 0)), 'exact live Owner mapping and extent')
        return (endpoint['pointer'], endpoint['length'], endpoint['live'], raw)

    for i, (frame, request, response, transport_row) in enumerate(zip(frames, requests, responses, transport['rows'])):
        need(frame['frame'] == transport_row['frame'] == i + 1 and transport_row['pid'] == row['actual_pid']
             and transport_row['stdin_open'] is True and transport_row['response_bytes'] == len(response)
             and frame['request'] == pin(request) and frame['response'] == pin(response),
             'every original transport row and inner packet byte')
        before, after = owner(frame['before']), owner(frame['after'])
        if previous is not None:
            need(before == previous, 'complete continuous Owner bytes and mapping between original frames')
        previous, final_raw = after, after[3]
        header = struct.unpack_from('<8s3Q', request)
        need(header == (b'HTORCH03', 1, len(request), 0), 'one complete original public command')
        words = struct.unpack_from('<8Q', request, 32)
        status, records = O.wire.parse(response)
        need(status == frame['status'], 'actual original response status')
        if status:
            need(before == after and not records, 'every refused original request preserves all Owner bytes and mapping')
        if after[3] and pin(after[3])['sha256'] == row['lifetime_before_graph']['owner_sha256']:
            need(O.life.capture(O.memory, after[3]) == row['lifetime_before_graph'],
                 'entire original initial lifetime is physically present in this actual trace')
            initial_found = True
        if words[0] == 147:
            need(status == 0 and words[1:3] == (1, 1) and len(records) == 1 and len(nodes) < len(names),
                 'only the exact literal input factories')
            name = names[len(nodes)]
            item = spec[name]
            raw_values = O.P.raw_values(item)
            geometry = [item['dtype'], len(item['shape']), item.get('offset', 0), len(item['values']),
                        *item['shape'], *item.get('strides', O.P.strides(item['shape']))]
            geo = struct.pack('<' + 'Q' * len(geometry), *geometry)
            need(request == O.wire.packet([(147, 1, 1, O.wire.Payload(geo), len(geo),
                                           O.wire.Payload(raw_values), len(raw_values), 0)]),
                 'every input geometry and storage byte equals the original literal factory')
            nodes[name] = records[0]['value']
        elif words[0] == 32:
            need(status == 0 and words == (32, nodes['a'], nodes['b'], 0, 0, 0, 0, 0)
                 and len(records) == 1 and 'y' not in nodes, 'one exact original matmul')
            nodes['y'] = records[0]['value']
        elif words[0] == 91:
            need(status == 0 and len(records) == 1, 'actual public gradient acquisition')
            matches = [name for name in ('a', 'b') if nodes.get(name) == words[1]]
            need(len(matches) == 1 and spec[matches[0]]['requires'], 'gradient belongs to the actual required leaf')
            name = 'g_' + matches[0]
            need(name not in nodes and records[0]['value'] != 0, 'each held gradient is acquired exactly once')
            nodes[name] = records[0]['value']
        elif words[0] == 201:
            if status == 0:
                need(len(records) == 1 and records[0]['opcode'] == 201
                     and records[0]['value'] == 1 and not records[0]['payload'], 'whole actual fill response')
                totals['fill_successes'] += 1
            else:
                need(status in (5, 7), 'separate canonical fill refusal statuses')
                totals['fill_refusals'] += 1
        elif words[0] == 57:
            if status:
                need(status in (6, 7), 'separate actual saved-Version and freed-graph refusal')
                totals['saved_version_refusals' if status == 6 else 'freed_graph_refusals'] += 1
        elif words[0] == 53:
            need(status == 0 and len(records) == 1 and records[0]['value'] == 1,
                 'complete original native Owner audit result')
        else:
            need(words[0] == 202 and status == 0, 'only the frozen original public operation population')
        if words[0] == 202 and words[2] == 2:
            need(pending is None and words == (202, 1, 2, words[3], 0, 0, 0, 0)
                 and status == 0 and len(records) == 1, 'entire original opcode202 public query')
            pending = (words[3], before[3], records[0], after[3])
        elif words[0] == 202 and words[2] == 3:
            need(pending is not None and pending[0] == words[3]
                 and words == (202, 1, 3, words[3], 0, 0, 0, 0) and len(records) == 1,
                 'entire consecutive original opcode202 public data read')
            token, prior, query_record, query_after = pending
            replay = object.__new__(O.Observer)
            replay.memory, replay.wire, replay.bases = O.memory, O.wire, {}
            replay.after = dict(bytes=prior)
            queue = [((202, 1, 2, token), query_record, query_after),
                     ((202, 1, 3, token), records[0], after[3])]

            def one(command):
                need(queue, 'exactly the two original public Tensor reads')
                expected, record, physical = queue.pop(0)
                need(tuple(command) == expected, 'unchanged original public Tensor reader commands')
                replay.after = dict(bytes=physical)
                return record

            replay.one = one
            observation = replay.tensor(token)
            need(not queue, 'all complete original Tensor-reader assertions executed')
            observations.append((token, observation))
            totals['public_tensor_reads'] += 1
            pending = None
        elif pending is not None:
            raise ValueError('nonconsecutive public Tensor read')
    need(pending is None and initial_found and final_raw is not None, 'complete public reads and initial physical lifetime')
    expected = [(nodes['a'], row['snapshots']['input_a'])]
    if spec['kind'] == 'graph':
        expected += [(nodes['b'], row['snapshots']['input_b']), (nodes['seed'], row['snapshots']['seed']),
                     (nodes['y'], row['snapshots']['output'])]
        for group in row['gradient_cycles']:
            if group['stage'] == 'before_fill':
                expected += [(nodes['g_' + name], value) for name, value in group['tensors'].items() if value is not None]
        target = nodes[spec['target']]
    else:
        target = nodes['a']
    expected.append((target, row['snapshots']['target_before']))
    for i, fill in enumerate(row['fills']):
        expected.append((target, fill['snapshot']))
        if i == 0:
            expected += [(target, fill['snapshot']) for _ in row['guards']]
    if spec['kind'] == 'graph':
        for group in row['gradient_cycles']:
            if group['stage'] != 'before_fill':
                expected += [(nodes['g_' + name], value) for name, value in group['tensors'].items() if value is not None]
        expected.append((target, row['snapshots']['target_after_backward']))
    need(observations == expected, 'all actual public Tensor reads equal every complete reported snapshot in exact command order')
    final = O.life.finish(O.memory, final_raw, row['lifetime_before_graph'])
    need(final == row['final_complete_lifetime'], 'complete original final lifetime and all eight physical object tables')
    need(totals['fill_successes'] == len(row['fills']) and totals['fill_refusals'] == len(row['guards'])
         and totals['saved_version_refusals'] == row['saved_version_refusals']
         and totals['freed_graph_refusals'] == row['freed_graph_refusals'], 'all recorded mutation and refusal counts')
    return totals


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'actual isolated complete join and pure replay')
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ('native-root', 'native-source', 'fixed-root', 'fixed-source', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    B = Bound()
    result = dict(schema='heptatorch.f64-rankn-fill40.complete-fixed-join.v1', status='FAIL', error=None,
                  native_executed_by_join=False, Torch_executed_by_join=False,
                  full_pytorch_rewrite_complete=False, differences=[], snapshots=0, fields=0, case_rows=[])
    try:
        B.read(Path(__file__).resolve())
        B.source(args.native_source, NATIVE_INDEX)
        B.source(args.fixed_source, FIXED_INDEX)
        literal_raw = B.read(args.native_source / 'cases.json', CASES)
        need(B.read(args.fixed_source / 'cases.json', CASES) == literal_raw, 'one exact complete literal40 source')
        plan = json.loads(literal_raw)
        need(len(plan['cases']) == 40 and plan['population'] == dict(graph=24, leaf=16, ranks=[5, 64]),
             'all forty original rank5/rank64 literal cases')
        controller = B.json(args.native_root / 'controller-report.json')
        need(controller['status'] == 'PASS_DOUBLE_COLD_AND_NATIVE40_OBSERVATION_STRICT_JOIN_PENDING'
             and controller['all193_products_identical'] and controller['all_complete_inputs_unchanged']
             and controller['native_cases'] == 40 and controller['functions'] == 3227,
             'complete actual source, two cold builds, and native40 authority')
        for label, wanted in controller['processes'].items():
            receipt(B, args.native_root / (label + '-authority'), wanted)
        for name, wanted in controller['inputs'].items():
            B.read(name, wanted)
        cold = B.json(args.native_root / 'double-cold-comparison.json')
        need(cold['status'] == 'PASS_TWO_ACTUAL_COLD_BUILDS_ALL193_PRODUCTS_IDENTICAL'
             and cold['products'] == 193 and cold['units'] == 62
             and cold['builds'][0]['artifacts'] == cold['builds'][1]['artifacts'], 'all original two-build product records')
        for build in cold['builds']:
            root = Path(build['path'])
            B.read(root / 'build.json', build['report'])
            need({p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()}
                 == set(build['artifacts']) | {'build.json'}, 'whole cold product census')
            for name, wanted in build['artifacts'].items():
                B.read(root / name, wanted)
                need(stat.S_IMODE((root / name).lstat().st_mode) == wanted['mode'], 'unchanged cold product mode')
        native = B.json(args.native_root / 'native40-v1/report.json', controller['native_report'])
        identity = B.json(args.native_root / 'native-identity.json', controller['identity'])
        need(native['status'] == 'PASS_ALL40_RANKN_FILL_AND_COMPLETE_OWNER'
             and native['cases'] == len(native['rows']) == 40 and not native['failed_cases']
             and native['identity'] == identity and native['source_index'] == NATIVE_INDEX,
             'same complete actual native image and all original forty observations')
        for name, wanted in native['inputs'].items():
            B.read(name, wanted)
        fixed = {name: B.json(args.fixed_root / name, dict(bytes=size, sha256=digest))
                 for name, (size, digest) in FIXED.items()}
        suite = fixed['report.json']
        eleven = fixed['actual-provenance/report.json']
        reference = fixed['actual-provenance/native-reference.json']
        data = fixed['actual-provenance/elementary-matmul-report.json']
        need(suite['status'] == 'PASS_COMPLETE_FIXED_TORCH40_RANKN_FILL_AND_FULL_CUSTODY'
             and suite['cases'] == 40 and suite['private_files'] == 17467 and suite['official_members'] == 12567
             and suite['entire_before_after_custody_equal'] and suite['lock_released_before_join']
             and suite['all_inputs_unchanged'], 'original complete successful fixed40 custody suite')
        fixed_receipt, fixed_intent = receipt(B, args.fixed_root / 'process', suite['process'])
        need(fixed_intent == suite['request_intent'], 'whole exact original private Python intent')
        before = B.read(args.fixed_root / 'complete-private-before.json', suite['before'])
        after = B.read(args.fixed_root / 'complete-private-after.json', suite['after'])
        need(before == after, 'entire original 17467-file and 12567-member custody records are byte-identical')
        need(eleven['status'] == 'PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES'
             and set(eleven['oracle_provenance']['checks']) == ELEVEN_KEYS
             and all(v is True for v in eleven['oracle_provenance']['checks'].values())
             and eleven['oracle_provenance']['status'] == 'PASS'
             and eleven['actual_cpu_capability'] == 'AVX2' and eleven['torch_threads'] == 1
             and eleven['audit'] == dict(process_attempts=0)
             and eleven['all_complete_source_inputs_unchanged'], 'all eleven unchanged original predicates')
        actual = eleven['actual_process']
        need(actual['pid'] == fixed_receipt['pid'] and actual['argv'] == fixed_receipt['argv']
             and actual['cwd'] == fixed_intent['cwd']
             and actual['flags'] == dict(isolated=0, no_site=0, dont_write_bytecode=1, optimize=0),
             'same exact ordinary -B private Python child')
        need(data['status'] == 'OBSERVED_ALL40_ACTUAL_FIXED_TORCH_RANKN_FILL'
             and reference['status'] == 'PASS' and data['rows'] == reference['rows']
             and len(reference['rows']) == reference['cases'] == 40
             and reference['source_manifest'] == data['source_manifest'] == suite['source_manifest'] == FIXED_INDEX
             and reference['case_source'] == data['case_source'] == CASES
             and reference['actual_process'] == data['actual_process']
             and reference['provenance'] == eleven['oracle_provenance']
             and reference['original_eleven_report'] == data['original_eleven_report'] == suite['actual_eleven_report'],
             'complete normalized values belong to the same source-bound original11 capture')
        for key in ('pid', 'argv', 'cwd', 'flags'):
            need(reference['actual_process'][key] == actual[key], 'same actual process ' + key)
        need(data['audit'] == data['original_audit'] == dict(process_attempts=0)
             and data['rng_before_hex'] == data['rng_after_hex'] and data['rng_unchanged']
             and data['actual_cpu_capability'] == 'AVX2' and data['torch_threads'] == 1
             and data['all_inputs_unchanged'] and data['observed_successes'] == 40 and data['observed_exceptions'] == 0,
             'whole actual fixed40 process, CPU, thread, RNG, and source predicates')
        for group in (suite['inputs'], suite['fixed_sources'], eleven['inputs'], data['inputs']):
            for name, wanted in group.items():
                B.read(name, wanted)
        O = load(args.native_source / 'owner.py', 'pure_complete_original_rankn_fill_owner')
        need(O.INVERSE['whole_original_inverse'], 'whole unchanged original Tensor reader inverse')
        totals = {}
        pids = set()

        def compare_snapshot(label, n, r):
            if n is None or r is None:
                need(n is r is None, 'same absent gradient ' + label)
                return
            need(set(r) == set(FIELDS) and set(n) == set(FIELDS) | {'node_words', 'registered_geometry'},
                 'complete exact public/native snapshot fields ' + label)
            result['snapshots'] += 1
            for field in FIELDS:
                result['fields'] += 1
                if type(n[field]) is not type(r[field]) or n[field] != r[field]:
                    result['differences'].append(dict(path=label + '/' + field, native=n[field], reference=r[field]))

        for i, (spec, n, r) in enumerate(zip(plan['cases'], native['rows'], reference['rows'])):
            need(n['name'] == r['name'] == spec['name'] and n['spec'] == r['spec'] == spec
                 and n['status'] == 'PASS_COMPLETE_RANKN_FILL40_CASE'
                 and r['status'] == 'OBSERVED_COMPLETE_RANKN_FILL40_CASE'
                 and r['actual_pid'] == actual['pid'] and r['index'] == i, 'each complete literal case and actual identity')
            case_dir = args.native_root / 'native40-v1' / ('%02d' % i)
            need(B.json(case_dir / 'report.json') == n, 'whole per-case native report')
            replay = replay_case(B, case_dir, n, spec, O, identity['native'])
            for key, value in replay.items():
                totals[key] = totals.get(key, 0) + value
            pids.add(n['actual_pid'])
            before_differences = len(result['differences'])
            need(set(n['snapshots']) == set(r['snapshots']), 'all original named snapshots')
            for name in r['snapshots']:
                compare_snapshot(spec['name'] + '/snapshots/' + name, n['snapshots'][name], r['snapshots'][name])
            need(len(n['fills']) == len(r['fills']) == len(spec['fill_values']), 'all actual fill operations')
            for j, (nf, rf, value) in enumerate(zip(n['fills'], r['fills'], spec['fill_values'])):
                need(nf['status'] == rf['status'] == 0
                     and struct.pack('<d', nf['value']) == struct.pack('<d', rf['value']) == struct.pack('<d', value),
                     'exact literal fill value including signed zero')
                compare_snapshot(spec['name'] + '/fill/' + str(j), nf['snapshot'], rf['snapshot'])
            need(len(n['gradient_cycles']) == len(r['gradient_cycles']), 'all original gradient observation stages')
            for ng, rg in zip(n['gradient_cycles'], r['gradient_cycles']):
                need(ng['stage'] == rg['stage'] and set(ng['tensors']) == set(rg['tensors']) == {'a', 'b'},
                     'complete corresponding gradient stage')
                for name in ('a', 'b'):
                    compare_snapshot(spec['name'] + '/gradients/' + ng['stage'] + '/' + name,
                                     ng['tensors'][name], rg['tensors'][name])
            for nk, rk in (('backward_attempts', 'backward_attempts'),
                           ('successful_backward_operations', 'successful_backward_operations'),
                           ('saved_version_refusals', 'saved_version_exceptions'),
                           ('freed_graph_refusals', 'freed_graph_exceptions')):
                need(n[nk] == r[rk], 'each exact backward outcome counter')
            if spec['kind'] == 'graph':
                need(n['backward_status'] == r['backward_status'] == spec['expected_backward_status'],
                     'saved-Version6 and freed-graph7 retain their separate actual meanings')
            result['case_rows'].append(dict(name=spec['name'], replay=replay,
                exact_public_field_differences=len(result['differences']) - before_differences))
        need(len(pids) == 40 and result['snapshots'] == 266 and result['fields'] == 3724,
             'forty actual native children and all 266 complete public observations / 3724 exact fields')
        need(totals['frames'] == native['frames'] and totals['complete_Owner_endpoints'] == native['complete_Owner_endpoints']
             and totals['fill_successes'] == 56 and totals['fill_refusals'] == 238
             and totals['saved_version_refusals'] == 14 and totals['freed_graph_refusals'] == 2,
             'every raw frame, complete physical Owner endpoint, and exact refusal population replayed')
        B.unchanged()
        result.update(status='PASS_ALL40_EXACT_FIXED_TORCH_FIELDS_AND_ORIGINAL_OWNER_REPLAY'
                      if not result['differences'] else 'FAIL_EXACT_REFERENCE_DIFFERENCES',
                      cases=40, difference_count=len(result['differences']), replay=totals,
                      source=controller['source'], native=controller['native'], functions=3227,
                      fixed_Torch_pid=actual['pid'], native_pids=sorted(pids),
                      original_eleven_predicates=11, private_files=17467, official_members=12567,
                      complete_custody_bytes_equal=True, two_cold_builds_all193_products_equal=True,
                      all_original_public_tensor_reader_assertions_replayed=True,
                      complete_initial_and_final_all_eight_table_lifetimes_replayed=True,
                      all_refused_packets_preserve_complete_Owner_bytes_and_mapping=True,
                      every_raw_request_response_byte_replayed=True,
                      no_numeric_tolerance=True, signed_zero_compared_as_bytes=True,
                      all_complete_inputs_unchanged=True, inputs=B.inputs)
    except BaseException:
        result['error'] = traceback.format_exc()
        result['inputs'] = B.inputs
    raw = (json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()
    with (args.output / 'report.json').open('xb') as stream:
        stream.write(raw)
    summary = {k: result.get(k) for k in ('status', 'error', 'cases', 'snapshots', 'fields', 'difference_count',
               'replay', 'source', 'native', 'fixed_Torch_pid')}
    summary['complete_report'] = pin(raw)
    with (args.output / 'summary.json').open('x') as stream:
        stream.write(json.dumps(summary, sort_keys=True, indent=2) + '\n')
    print(json.dumps(summary, sort_keys=True), flush=True)
    return int(result['status'] != 'PASS_ALL40_EXACT_FIXED_TORCH_FIELDS_AND_ORIGINAL_OWNER_REPLAY')


if __name__ == '__main__':
    raise SystemExit(main())
