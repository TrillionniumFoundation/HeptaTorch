"""Independently replay one complete, source-bound family-word observation.

This consumer is a conjunct of the original numerical, Owner, source and linked
entry-ABI checks. It proves only the family precondition of the actual admitted
executions. Native process identities must come from the original harness's own
launch/terminal records, never from the observer report being checked.
"""
import hashlib
import json
import os
from pathlib import Path
import signal
import stat
import struct

U64 = (1 << 64) - 1
ENTER_CONTROL = 1 | 4 | 16 | (1 << 20) | (2 << 22)


def need(condition, message):
    if not condition:
        raise ValueError('family observation: ' + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def uint(value, maximum=U64):
    return type(value) is int and 0 <= value <= maximum


def hash_value(value):
    need(type(value) is str and len(value) == 64 and
         all(c in '0123456789abcdef' for c in value), 'complete lowercase SHA256')
    return value


def strict_json(raw):
    def pairs(items):
        value = {}
        for key, item in items:
            need(key not in value, 'no duplicate JSON keys')
            value[key] = item
        return value
    def constant(value):
        raise ValueError('family observation: nonfinite JSON constant ' + value)
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=constant)


class WholeFiles:
    def __init__(self):
        self.reads = {}

    def read(self, path):
        path = Path(path).absolute()
        need(not path.is_symlink(), 'regular original file without symlink substitution')
        fd = os.open(path, os.O_RDONLY | os.O_CLOEXEC | os.O_NOFOLLOW)
        try:
            before = os.fstat(fd)
            need(stat.S_ISREG(before.st_mode), 'regular complete file')
            pieces = []
            while True:
                block = os.read(fd, 1024 * 1024)
                if not block:
                    break
                pieces.append(block)
            after = os.fstat(fd)
        finally:
            os.close(fd)
        identity = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns, s.st_mode)
        raw = b''.join(pieces)
        need(identity(before) == identity(after) and len(raw) == before.st_size,
             'complete unchanged file through EOF')
        item = dict(bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(before.st_mode))
        key = str(path)
        need(key not in self.reads or self.reads[key] == item, 'every repeated complete read agrees')
        self.reads[key] = item
        return raw


def profiles(value):
    if 'profiles' in value:
        need(value.get('schema') == 'heptatorch.family-watchpoint.profile-bundle.v1',
             'immutable explicit multi-image bundle')
        rows = value['profiles']
    else:
        rows = [value]
    need(type(rows) is list and rows, 'nonempty image profile list')
    result = {}
    for row in rows:
        key = hash_value(row['native_sha256'])
        need(key not in result, 'no duplicate image profiles')
        need(uint(row['native_bytes']) and row['native_bytes'] > 0, 'complete image length')
        need(uint(row['entry_address']) and row['entry_address'] > 0, 'bound linked entry')
        need(row['debug_register_offset'] == 848 and row['debug_word_bytes'] == 8 and
             row['family_offset'] == 4088, 'independent host layout and exact family word')
        need(type(row['entry_prefix_hex']) is str and len(bytes.fromhex(row['entry_prefix_hex'])) >= 16,
             'bound complete entry prefix')
        if 'expected_return_address' in row:
            need(uint(row['expected_return_address']) and row['expected_return_address'] > 0,
                 'bound linked original return site')
        result[key] = row
    return result


def identity(value):
    need(set(value) == {'pid', 'start_ticks', 'parent_pid'}, 'whole process birth identity')
    need(uint(value['pid']) and value['pid'] > 0 and uint(value['start_ticks']) and
         value['start_ticks'] > 0 and uint(value['parent_pid']), 'valid process birth identity')
    return dict(value)


def clean_event(value):
    return {k: v for k, v in value.items() if k not in ('sequence', 'kind', 'registers')}


def verify_kernel_waits(files, root, report, event_raw):
    need(report.get('wait_collection') == 'registered-pids-fair-wnohang-v1' and
         report.get('kernel_terminal_drain') == 'ECHILD',
         'registered PID collection and complete kernel child exhaustion')
    observer = identity(report['observer_identity'])
    need(report['root_identity']['parent_pid'] == observer['pid'],
         'original root was created by this observer')
    raw = files.read(root / 'kernel-waits.jsonl')
    need(raw and raw.endswith(b'\n') and sha(raw) == report['kernel_wait_stream_sha256'],
         'complete original kernel wait journal through EOF')
    waits = [strict_json(line) for line in raw.splitlines()]
    events = [strict_json(line) for line in event_raw.splitlines()]
    need(len(waits) == report['kernel_wait_count'] and type(report['kernel_wait_count']) is int,
         'complete kernel wait count')
    births = {report['root_identity']['pid']: identity(report['root_identity'])}
    live = set(births)
    newborn_pending = set()
    expected_start = 1
    for index, row in enumerate(waits):
        need(set(row) == {'sequence','pid','status','selected_pid','identity','next_event_sequence'} and
             type(row['sequence']) is int and row['sequence'] == index + 1,
             'strict complete kernel wait record and sequence')
        pid = row['pid']
        need(type(pid) is int and pid in live and type(row['selected_pid']) is int and
             row['selected_pid'] == pid and identity(row['identity']) == births[pid],
             'every successful named wait was for an already authenticated live birth')
        need(uint(row['status'], 0xffffffff) and type(row['next_event_sequence']) is int and
             row['next_event_sequence'] == expected_start,
             'complete raw status and contiguous semantic interval')
        end = waits[index+1]['next_event_sequence'] if index+1 < len(waits) else len(events)+1
        need(type(end) is int and expected_start < end <= len(events)+1,
             'every successful wait has a nonempty bounded semantic interval')
        segment = events[expected_start-1:end-1]
        need(all(e['pid'] == pid for e in segment), 'raw wait and every derived event identify one process')
        kinds = [e['kind'] for e in segment]
        status = row['status']
        if pid in newborn_pending:
            need(os.WIFSTOPPED(status) and status >> 16 == 128 and kinds == ['inherited-stop'],
                 'every authenticated newborn initial stop is present before exec or any other event')
            newborn_pending.remove(pid)
        if index == 0:
            need(kinds == ['root-created'] and os.WIFSTOPPED(status) and
                 os.WSTOPSIG(status) == signal.SIGTRAP and status >> 16 == 128,
                 'exact newly created root interrupt kernel status')
        elif os.WIFEXITED(status) or os.WIFSIGNALED(status):
            code = os.WEXITSTATUS(status) if os.WIFEXITED(status) else -os.WTERMSIG(status)
            need(kinds == ['exit'] and segment[0]['exit_code'] == code,
                 'exact original kernel exit or terminating signal')
            live.remove(pid)
        else:
            need(os.WIFSTOPPED(status), 'complete original stopped status')
            sig, event = os.WSTOPSIG(status), status >> 16
            if event in (1,2,3):
                need(sig == signal.SIGTRAP and kinds == ['fork'] and segment[0]['event'] == event,
                     'kernel fork/vfork/clone status matches authenticated birth event')
                child = identity(segment[0]['child_identity'])
                need(child['pid'] not in births, 'new child cannot reuse an earlier recorded identity')
                births[child['pid']] = child
                live.add(child['pid'])
                newborn_pending.add(child['pid'])
            elif event == 4:
                need(sig == signal.SIGTRAP and kinds in (['exec'], ['exec','matched-image']),
                     'one kernel exec and optional immediate native image admission')
            elif event == 6:
                need(sig == signal.SIGTRAP and kinds == ['exit-stop'], 'exact original kernel exit stop')
            elif event == 128:
                need(len(segment) == 1 and kinds[0] in
                     ('inherited-stop','group-stop','inherited-or-interrupt-stop') and segment[0]['signal'] == sig,
                     'exact original seized-child or group-stop signal')
            elif event == 0 and kinds == ['forward-signal']:
                need(segment[0]['signal'] == sig, 'original signal delivery is unchanged')
            else:
                order = {'frame-enter':0,'family-write':1,'frame-return':2}
                need(event == 0 and sig == signal.SIGTRAP and 1 <= len(kinds) <= 3 and
                     all(k in order for k in kinds) and
                     [order[k] for k in kinds] == sorted(set(order[k] for k in kinds)),
                     'one hardware trap accounts for all original entry/write/return events')
        expected_start = end
    need(not live and not newborn_pending and expected_start == len(events)+1,
         'all kernel waits and all original semantic events are exhausted exactly')
    return dict(kernel_wait_count=len(waits), kernel_wait_stream_sha256=sha(raw),
                original_kernel_statuses_independently_replayed=True,
                registered_pid_collection_verified=True, kernel_terminal_drain='ECHILD')


def verify_trace(trace_directory, *, profile_path, observer_source_path,
                 expected_root_argv, expected_root_cwd, expected_native_processes):
    root = Path(trace_directory).absolute()
    need(root.is_dir() and not root.is_symlink(), 'original trace directory')
    files = WholeFiles()
    report_raw = files.read(root / 'report.json')
    report = strict_json(report_raw)
    profile_raw = files.read(profile_path)
    profile = strict_json(profile_raw)
    admitted = profiles(profile)
    need(strict_json(files.read(root / 'profile.json')) == profile == report['profile'],
         'complete expected profile bundle matches the observed execution')
    source = files.read(observer_source_path)
    need(files.read(root / 'producer.py') == source and len(source) == report['observer_source_bytes'] and
         sha(source) == report['observer_source_sha256'] and report['observer_source_unchanged'] is True,
         'whole independently supplied observer source and entire observed source lifetime')
    need(report['schema'] == 'heptatorch.original-family-word.complete-hardware-observation.v2',
         'complete observation schema')
    need(type(expected_root_argv) is list and expected_root_argv and
         all(type(v) is str for v in expected_root_argv), 'explicit original root command')
    need(report['argv'] == expected_root_argv and report['cwd'] == expected_root_cwd,
         'exact original root command and working directory')
    root_identity = identity(report['root_identity'])
    need(report['root_exit_code'] == 0 and report['failures'] == [],
         'complete original root succeeded without observer qualification failures')
    need(report['executable_or_data_bytes_modified'] is False and
         report['original_signal_and_exit_status_forwarding'] is True and
         report['universal_source_noninterference_proved'] is False and
         report['full_pytorch_rewrite_complete'] is False, 'exact observation scope')
    expected, entry_minima, expected_wires = {}, {}, {}
    need(type(expected_native_processes) is list and expected_native_processes,
         'original independent native process population')
    for item in expected_native_processes:
        need(all(k in item for k in ('pid', 'start_ticks', 'image_sha256', 'exit_code')),
             'original launch and terminal identity fields')
        need(uint(item['pid']) and item['pid'] > 0 and uint(item['start_ticks']) and item['start_ticks'] > 0,
             'valid original native identity')
        need(type(item['exit_code']) is int and -64 <= item['exit_code'] <= 255,
             'original native terminal result')
        key = (item['pid'], item['start_ticks'])
        need(key not in expected and hash_value(item['image_sha256']) in admitted,
             'unique original process in a fixed image profile')
        expected[key] = {k: item[k] for k in ('pid', 'start_ticks', 'image_sha256', 'exit_code')}
        minimum = item.get('minimum_entry_calls', 0)
        need(uint(minimum), 'original source-derived minimum entry count')
        entry_minima[key] = minimum
        wanted_wires = item.get('wire_sha256_counts', {})
        need(type(wanted_wires) is dict, 'original complete wire multiplicity map')
        for wire_sha, count in wanted_wires.items():
            hash_value(wire_sha)
            need(uint(count) and count > 0, 'positive original request multiplicity')
        expected_wires[key] = wanted_wires
    event_raw = files.read(root / 'events.jsonl')
    need(event_raw and event_raw.endswith(b'\n') and sha(event_raw) == report['event_stream_sha256'],
         'complete event journal through EOF and matching full hash')
    lines = event_raw.splitlines()
    need(len(lines) == report['complete_event_count'] and all(lines), 'complete event count, no blank records')
    states, ended, completed, wires = {}, [], [], {}
    pending_match = None
    root_exit = None
    for number, line in enumerate(lines, 1):
        event = strict_json(line)
        need(type(event) is dict and event['sequence'] == number and type(event['sequence']) is int,
             'strict contiguous event sequence')
        kind, pid = event['kind'], event['pid']
        need(uint(pid) and pid > 0, 'explicit event process')
        if pending_match is not None:
            need(kind == 'matched-image' and pid == pending_match, 'every admitted exec immediately installs observation')
        if kind == 'root-created':
            need(number == 1 and not states and identity(event['identity']) == root_identity and
                 pid == root_identity['pid'] and event['argv'] == expected_root_argv and
                 event['cwd'] == expected_root_cwd, 'one exact original root birth')
            states[pid] = dict(row=dict(root_identity, matched=False, active=None), alive=True, exit_stop=False)
            continue
        need(pid in states and states[pid]['alive'], 'every event belongs to a live owned descendant')
        state = states[pid]
        row = state['row']
        if kind == 'fork':
            child = identity(event['child_identity'])
            need(event['event'] in (1, 2, 3) and event['child'] == child['pid'] and
                 child['pid'] not in states and not row['matched'],
                 'complete descendant birth without unsupported native concurrency')
            states[child['pid']] = dict(row=dict(child, matched=False, active=None, newborn=True),
                                        alive=True, exit_stop=False)
        elif kind == 'exec':
            need(not row['matched'] and row['active'] is None and not state['exit_stop'],
                 'native image never changes after admission and no entry is abandoned')
            image_sha = hash_value(event['image_sha256'])
            need(uint(event['image_bytes']) and event['image_bytes'] > 0 and type(event['image_path']) is str,
                 'whole exec image identity')
            row.update(image_sha256=image_sha, image_bytes=event['image_bytes'], matched=False, active=None)
            if image_sha in admitted:
                pending_match = pid
        elif kind == 'matched-image':
            need(pending_match == pid and not row['matched'], 'one immediate observation admission')
            chosen = admitted[row['image_sha256']]
            need(event['image_sha256'] == row['image_sha256'] and
                 event['image_bytes'] == row['image_bytes'] == chosen['native_bytes'] and
                 event['entry'] == chosen['entry_address'] and event['start_ticks'] == row['start_ticks'] and
                 event['parent_pid'] == row['parent_pid'], 'whole actual image, entry and original identity')
            need(event['profile_sha256'] == sha(json.dumps(chosen, sort_keys=True).encode()),
                 'whole per-image profile binding')
            loads = event['executable_loads']
            need(type(loads) is list and loads and event['executable_loads_verified_at_exec'] is True,
                 'every complete executable LOAD verified at exec')
            inside = []
            for load in loads:
                need(set(load) == {'address', 'file_offset', 'bytes', 'sha256', 'flags'} and
                     all(uint(load[k]) for k in ('address', 'file_offset', 'bytes', 'flags')) and
                     load['bytes'] > 0 and load['flags'] & 1 and not load['flags'] & 2,
                     'complete nonwritable executable LOAD descriptor')
                hash_value(load['sha256'])
                need(load['file_offset'] + load['bytes'] <= chosen['native_bytes'] and
                     load['address'] + load['bytes'] <= U64, 'complete LOAD inside fixed image and address domain')
                if load['address'] <= event['entry'] < load['address'] + load['bytes']:
                    inside.append(load)
            need(len(inside) == 1 and event['entry'] + len(bytes.fromhex(chosen['entry_prefix_hex'])) <=
                 inside[0]['address'] + inside[0]['bytes'], 'whole entry prefix in one complete executable LOAD')
            need(event['registers'] == [event['entry'], 0, 0, 0, 1], 'exact initial execution watchpoint')
            row.update(matched=True, entry=event['entry'], frame_count=0, write_count=0,
                       profile_sha256=event['profile_sha256'], executable_loads=loads,
                       executable_loads_verified_at_exec=True)
            pending_match = None
        elif kind == 'frame-enter':
            need(row['matched'] and row['active'] is None and not state['exit_stop'],
                 'one active entry for one admitted process')
            chosen = admitted[row['image_sha256']]
            need(event['process_start_ticks'] == row['start_ticks'] and event['image_sha256'] == row['image_sha256'] and
                 event['frame'] == row['frame_count'] + 1 and type(event['frame']) is int,
                 'every entered frame counted in original process order')
            args = event['args']
            need(type(args) is list and len(args) == 8 and all(uint(v) for v in args) and
                 args[1] <= 1048576 and args[3] <= 1048576 and 4096 <= args[5] <= (1 << 30) + (1 << 26),
                 'complete original packed buffer domain')
            need(all(args[i] + args[i + 1] <= U64 for i in (0, 2, 4, 6)) and args[4] % 8 == 0,
                 'nonwrapping buffers and aligned whole family word')
            need(all(uint(event[k]) and event[k] > 0 for k in
                     ('packed_arguments_address', 'return_values_address', 'stack_pointer', 'return_address')),
                 'actual packed ABI and return boundary')
            if 'expected_return_address' in chosen:
                need(event['return_address'] == chosen['expected_return_address'], 'whole-linked original return address')
            need(event['return_address'] != row['entry'] and event['initial_family'] in (0, 217, 220) and
                 type(event['initial_family']) is int and event['writes'] == [] and event['violations'] == [],
                 'original family precondition at every actual entry')
            need(event['registers'] == [row['entry'], args[4] + 4088, event['return_address'], 0, ENTER_CONTROL],
                 'complete eight-byte write watchpoint through the actual return')
            wire_sha = hash_value(event['wire_sha256'])
            need(event['wire_bytes'] == args[1] and event['wire_path'] == 'wire/' + wire_sha + '.bin',
                 'exact content-addressed original wire capsule')
            if wire_sha not in wires:
                wires[wire_sha] = files.read(root / event['wire_path'])
            need(len(wires[wire_sha]) == args[1] and sha(wires[wire_sha]) == wire_sha,
                 'every complete original request including failed trials and retries')
            hash_value(event['owner_before_sha256'])
            row['active'] = clean_event(event)
            row['frame_count'] += 1
        elif kind == 'family-write':
            frame = row['active']
            need(row['matched'] and frame is not None and event['frame'] == frame['frame'],
                 'every write belongs to the active original entry')
            need(set(event) == {'sequence', 'kind', 'pid', 'frame', 'instruction_after', 'value', 'unchanged'},
                 'complete hardware write record')
            need(uint(event['instruction_after']) and event['instruction_after'] > 0 and
                 type(event['value']) is int and event['value'] == frame['initial_family'] and event['unchanged'] is True,
                 'family word never changes, including any write restored before return')
            frame['writes'].append({k: event[k] for k in ('instruction_after', 'value', 'unchanged')})
            row['write_count'] += 1
        elif kind == 'frame-return':
            frame = row['active']
            need(row['matched'] and frame is not None, 'every return has its complete observed entry')
            final = clean_event(event)
            added = {'final_family', 'owner_after_sha256', 'reply_capacity_sha256', 'reply_header_hex',
                     'reply_header_status', 'return_packet_hex', 'return_packet_word', 'returned',
                     'source_domain_family_preserved'}
            need(set(final) == set(frame) | added and all(final[k] == v for k, v in frame.items()),
                 'return reproduces the entire independently replayed entry and every intermediate write')
            need(final['final_family'] == frame['initial_family'] and type(final['final_family']) is int and
                 final['returned'] is True and final['source_domain_family_preserved'] is True,
                 'original return preserves the family domain')
            need(event['registers'] == [row['entry'], 0, 0, 0, 1], 'watchpoint reset only after full return')
            hash_value(final['owner_after_sha256']); hash_value(final['reply_capacity_sha256'])
            reply = bytes.fromhex(final['reply_header_hex'])
            returned = bytes.fromhex(final['return_packet_hex'])
            need(len(reply) == min(32, frame['args'][3]) and len(returned) == 8,
                 'complete observed reply header and actual result word')
            need(final['reply_header_status'] == (struct.unpack_from('<Q', reply, 24)[0] if len(reply) >= 32 else None)
                 and final['return_packet_word'] == struct.unpack('<Q', returned)[0], 'exact observed return decoding')
            completed.append(final)
            row['active'] = None
        elif kind == 'exit-stop':
            need(not state['exit_stop'] and row['active'] is None and event['matched'] is row['matched'],
                 'all entries returned before one complete process exit stop')
            need(event['executable_loads_verified_at_exit'] is row['matched'],
                 'every admitted full executable LOAD and whole ELF verified at exit')
            if row['matched']:
                row['executable_loads_verified_at_exit'] = True
            state['exit_stop'] = True
        elif kind == 'exit':
            need(state['exit_stop'] and row['active'] is None and type(event['exit_code']) is int and
                 -64 <= event['exit_code'] <= 255, 'complete native terminal result after all frames')
            row['exit_code'] = event['exit_code']
            ended.append(dict(row))
            state['alive'] = False
            if pid == root_identity['pid']:
                root_exit = event['exit_code']
        elif kind == 'inherited-stop':
            need(row.pop('newborn', False) is True and uint(event['signal'], 64) and event['signal'] > 0,
                 'one newborn stop cleared before execution')
        elif kind in ('forward-signal', 'group-stop', 'inherited-or-interrupt-stop'):
            need(uint(event['signal'], 64) and event['signal'] > 0, 'original signal preserved')
            if kind == 'group-stop':
                need(event['signal'] in (signal.SIGSTOP, signal.SIGTSTP, signal.SIGTTIN, signal.SIGTTOU),
                     'original job-control stop remains a stop')
        else:
            raise ValueError('family observation: unknown event kind ' + str(kind))
    need(pending_match is None and states and all(not x['alive'] for x in states.values()) and root_exit == 0,
         'whole original descendant population reaches terminal state')
    need(ended == report['processes'] and completed == report['frames'],
         'complete journal reproduces every full process and frame report')
    observed = {(r['pid'], r['start_ticks']): {k: r[k] for k in
                ('pid', 'start_ticks', 'image_sha256', 'exit_code')} for r in ended if r['matched']}
    need(observed == expected, 'exact independent original native population; no omitted or extra process')
    for row in ended:
        if not row['matched']:
            continue
        key = (row['pid'], row['start_ticks'])
        need(row['frame_count'] >= entry_minima[key], 'all original required entries including repeated requests')
        counts = {}
        for frame in completed:
            if (frame['pid'], frame['process_start_ticks']) == key:
                wire_sha = frame['wire_sha256']
                counts[wire_sha] = counts.get(wire_sha, 0) + 1
        need(all(counts.get(k, 0) >= n for k, n in expected_wires[key].items()),
             'every original complete wire occurrence and any additional failed attempts retained')
    writes = sum(len(f['writes']) for f in completed)
    need(completed and len(completed) == report['complete_frames'] and writes == report['complete_hardware_write_events'] and
         sum(r['frame_count'] for r in ended if r['matched']) == len(completed) and
         sum(r['write_count'] for r in ended if r['matched']) == writes,
         'all entries, complete returns and hardware events counted without sampling')
    need(report['status'] == 'PASS_COMPLETE_OBSERVED_FAMILY_DOMAIN' and report['source_domain_family_preserved'] is True,
         'report summary agrees with the independent full replay')
    need({p.name for p in (root / 'wire').iterdir()} == {k + '.bin' for k in wires},
         'all complete unique wire capsules accounted for')
    kernel_replay = verify_kernel_waits(files, root, report, event_raw)
    for path in list(files.reads):
        files.read(path)
    return dict(schema='heptatorch.family-word.independent-complete-observation.v1',
        status='PASS_COMPLETE_OBSERVED_FAMILY_DOMAIN',
        family_preconditions_observed_for_all_expected_processes=True,
        complete_frames=len(completed), complete_hardware_write_events=writes,
        complete_event_count=len(lines), complete_native_processes=len(observed),
        native_processes=[dict(observed[(r['pid'], r['start_ticks'])], frame_count=r['frame_count'],
                               write_count=r['write_count']) for r in ended if r['matched']],
        complete_unique_wire_capsules=len(wires), original_root_argv=expected_root_argv,
        original_minimum_entry_calls=sum(entry_minima.values()),
        original_required_wire_occurrences=sum(sum(v.values()) for v in expected_wires.values()),
        original_root_cwd=expected_root_cwd, original_root_identity=root_identity,
        report_sha256=sha(report_raw), event_stream_sha256=sha(event_raw),
        profile_sha256=sha(profile_raw), observer_source_sha256=sha(source),
        original_numeric_Owner_and_linked_ABI_checks_still_required=True,
        universal_source_noninterference_proved=False, full_pytorch_rewrite_complete=False,
        whole_file_reads=files.reads, **kernel_replay)
