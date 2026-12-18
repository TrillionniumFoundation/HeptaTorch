#!/usr/bin/env python3
"""Independently consume complete a38 family hardware-observation evidence.

This module does not import the observer or use its summarized PASS as proof.
It reconstructs each allowed ptrace transition, register snapshot, trial and
frame from complete immutable files. Server authentication and the original
parent's later native exit remain separate caller obligations.
"""
import hashlib
import json
import os
from pathlib import Path
import stat
import struct

SOURCE = 'a38b5f15071959f8b092a04730012ce0266d1ab084c535908c036c7749305569'
IMAGE = '37a0ae3f3efbc56c7343628eefe16fc4e7feaa8ba4e0c40f97f25c65c7bd95b3'
ENTRY = 15642244
RETURN = 16705015
IMAGE_BYTES = 12533760
MASK = (1 << 64) - 1
DRS = (0, 1, 2, 3, 6, 7)
SEIZE, INTERRUPT, CONT, DETACH = 0x4206, 0x4207, 7, 17
PEEKUSER, POKEUSER, GETREGS, GETSIGINFO = 3, 6, 12, 0x4202
OPTIONS = 1048670
ENTRY_DR7, INSIDE_DR7 = 1, 9437204
REG_NAMES = ('r15 r14 r13 r12 rbp rbx r11 r10 r9 r8 rax rcx rdx rsi rdi '
             'orig_rax rip cs eflags rsp ss fs_base gs_base ds es fs gs').split()
STAT_FIELDS = ('st_dev', 'st_ino', 'st_mode', 'st_nlink', 'st_size', 'st_mtime_ns', 'st_ctime_ns')
EMPTY = hashlib.sha256(b'').hexdigest()


def need(condition, message):
    if not condition:
        raise ValueError('independent family trace readback: ' + message)


def uint(value, minimum=0):
    need(type(value) is int and minimum <= value <= MASK, 'exact unsigned integer')
    return value


def digest(value):
    need(type(value) is str and len(value) == 64
         and all(c in '0123456789abcdef' for c in value), 'canonical whole SHA256')
    return value


def encoded(value):
    return (json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False) + '\n').encode('utf-8')


def same(actual, expected, message):
    need(encoded(actual) == encoded(expected), message)


def pin(raw):
    need(type(raw) is bytes, 'complete bound bytes')
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def keys(value, names, message):
    need(type(value) is dict and set(value) == set(names.split()), message)


def identity(value):
    keys(value, 'bytes sha256', 'complete two-field content identity')
    uint(value['bytes'])
    digest(value['sha256'])
    return value


def decode(raw):
    need(type(raw) is bytes, 'complete JSON bytes')
    def pairs(items):
        out = {}
        for key, value in items:
            need(key not in out, 'duplicate JSON key')
            out[key] = value
        return out
    def constant(value):
        raise ValueError('non-finite JSON constant: ' + value)
    return json.loads(raw.decode('utf-8', errors='strict'),
                      object_pairs_hook=pairs, parse_constant=constant)


def document(raw):
    value = decode(raw)
    same_raw = encoded(value)
    need(same_raw == raw, 'complete canonical JSON document through EOF')
    return value


def json_lines(raw):
    need(raw and raw.endswith(b'\n'), 'complete nonempty JSONL through final newline')
    rows = raw.splitlines(keepends=True)
    return [document(row) for row in rows]


def unhex(value, size):
    need(type(value) is str and len(value) == 2 * size
         and all(c in '0123456789abcdef' for c in value), 'complete canonical machine-byte hex')
    return bytes.fromhex(value)


def snapshot(value):
    keys(value, '0 1 2 3 6 7', 'complete six debug-register snapshot')
    return {number: uint(value[str(number)]) for number in DRS}


def stop_status(value, event):
    uint(value)
    need(value <= 0xffffffff and (value & 0xff) == 0x7f
         and ((value >> 8) & 0xff) == 5 and value >> 16 == event,
         'exact SIGTRAP stop identity')
    return value


def whole(path):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path, 'canonical complete file path')
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, 'single-link regular evidence file')
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC)
    try:
        first = os.fstat(fd)
        expected = tuple(getattr(before, name) for name in STAT_FIELDS)
        need(tuple(getattr(first, name) for name in STAT_FIELDS) == expected, 'same opened evidence file')
        blocks = []
        while True:
            block = os.read(fd, 1024 * 1024)
            if not block:
                break
            blocks.append(block)
        raw = b''.join(blocks)
        after = os.fstat(fd)
    finally:
        os.close(fd)
    need(len(raw) == before.st_size and tuple(getattr(after, name) for name in STAT_FIELDS) == expected
         and tuple(getattr(path.lstat(), name) for name in STAT_FIELDS) == expected,
         'complete unchanged evidence file through EOF')
    return raw


def canonical_prefix(value):
    need(type(value) in (str, type(Path('/'))), 'explicit directory prefix')
    result = Path(value)
    need(result.is_absolute() and str(result) == str(value)
         and '..' not in result.parts and '.' not in result.parts
         and str(result) != '/', 'canonical non-root directory prefix')
    return result


def request_domain(raw):
    if 32 <= len(raw) <= 1048576:
        magic, count, size, reserved = struct.unpack_from('<8s3Q', raw)
        valid = magic == b'HTORCH03' and size == len(raw) and reserved == 0 \
            and count <= (len(raw) - 32) // 64
    else:
        valid = False
    if not valid:
        return dict(valid_tensor_frame=False, expected_envelope_status=100, opcodes=[])
    opcodes = [struct.unpack_from('<Q', raw, 32 + 64 * i)[0] for i in range(count)]
    need(all(op <= 119 and op not in (3, 115, 116, 117, 118, 119) for op in opcodes),
         'complete original resource opcode domain')
    return dict(valid_tensor_frame=True, records=count, opcodes=opcodes,
                complete_table_bytes=64 * count, payload_bytes=len(raw) - 32 - 64 * count)


def original_response(raw):
    need(32 <= len(raw) <= 1048576, 'complete original response size')
    magic, version, count, status = struct.unpack_from('<8s3Q', raw)
    need(magic == b'HTORSP03' and version == 3, 'original response identity')
    if status:
        need(count == 0 and len(raw) == 32, 'whole original error response')
    else:
        at = 32
        for _ in range(count):
            need(at + 32 <= len(raw), 'whole response record')
            opcode, error, value, length = struct.unpack_from('<4Q', raw, at)
            at += 32
            need(error == 0 and length <= len(raw) - at, 'whole response payload')
            at += length
        need(at == len(raw), 'response consumed exactly through EOF')
    return status


class Calls:
    def __init__(self, rows):
        self.rows, self.at = rows, 0
        for index, row in enumerate(rows, 1):
            keys(row, 'index request address data result errno', 'complete ptrace-call row')
            same(row['index'], index, 'contiguous complete ptrace-call indexes')
            for name in ('request', 'address', 'data'):
                uint(row[name])
            need(type(row['result']) is int and -(1 << 63) <= row['result'] < (1 << 63),
                 'complete signed ptrace result')
            same(row['errno'], 0, 'every retained ptrace call succeeded')

    def take(self, request, address=0, data=0, *, buffer=False):
        need(self.at < len(self.rows), 'ptrace journal contains next required call')
        row = self.rows[self.at]
        self.at += 1
        same(row['request'], request, 'exact next ptrace operation')
        same(row['address'], address, 'exact ptrace address')
        if buffer:
            uint(row['data'], 1)
        else:
            same(row['data'], data, 'complete ptrace data word')
        if request != PEEKUSER:
            same(row['result'], 0, 'successful non-read ptrace result')
        return row['result'] & MASK

    def debug(self):
        return {number: self.take(PEEKUSER, 848 + 8 * number) for number in DRS}

    def set(self, number, value):
        self.take(POKEUSER, 848 + 8 * number, value)

    def cleared(self, actual):
        need(actual[6] & (15 | (7 << 13)) == 0, 'no pending debug cause when resumed')

    def entry(self):
        self.set(7, 0)
        for number, value in ((0, ENTRY), (1, 0), (2, RETURN), (3, 0), (6, 0), (7, ENTRY_DR7)):
            self.set(number, value)
        actual = self.debug()
        same({n: actual[n] for n in (0, 1, 2, 3, 7)},
             {0: ENTRY, 1: 0, 2: RETURN, 3: 0, 7: ENTRY_DR7}, 'whole entry arming readback')
        self.cleared(actual)

    def inside(self, address):
        for number, value in ((7, 0), (1, address), (6, 0), (7, INSIDE_DR7)):
            self.set(number, value)
        actual = self.debug()
        same({n: actual[n] for n in (0, 1, 2, 3, 7)},
             {0: ENTRY, 1: address, 2: RETURN, 3: 0, 7: INSIDE_DR7}, 'whole eight-byte write and return arming')
        self.cleared(actual)


class Events:
    def __init__(self, rows, calls, pid):
        self.rows, self.calls, self.pid, self.at = rows, calls, pid, 0
        for index, row in enumerate(rows, 1):
            need(type(row) is dict, 'complete event object')
            same(row.get('index'), index, 'contiguous event indexes')
            same(row.get('pid'), pid, 'one exact registered native PID per session')

    def peek(self):
        need(self.at < len(self.rows), 'next required event')
        return self.rows[self.at].get('kind')

    def take(self, kind, frame, extras):
        need(self.at < len(self.rows), 'complete event journal')
        row = self.rows[self.at]
        self.at += 1
        keys(row, 'index kind pid frame_index ptrace_calls_through ' + extras,
             'exact ' + kind + ' event schema')
        same(row['kind'], kind, 'exact event sequence')
        same(row['frame_index'], frame, 'event belongs to the exact original frame')
        same(row['ptrace_calls_through'], self.calls.at, 'event and full ptrace chronology agree')
        return row


class Evidence:
    def __init__(self, directory, original, bind):
        self.directory, self.original, self.bind = directory, original, bind
        self.contents = {}

    def read(self, relative):
        need(type(relative) is str and not relative.startswith('/') and '..' not in Path(relative).parts,
             'exact relative evidence path')
        path = self.directory / relative
        raw = whole(path)
        bound = self.bind(path)
        need(type(bound) is bytes and bound == raw, 'caller binds the same complete physical evidence bytes')
        need(self.contents.setdefault(relative, raw) == raw, 'repeated evidence read is unchanged')
        return raw

    def record(self, value, relative):
        keys(value, 'path bytes sha256', 'whole file record')
        same(value['path'], str(self.original / relative), 'only the authenticated exact original prefix is relocated')
        raw = self.read(relative)
        same({key: value[key] for key in ('bytes', 'sha256')}, pin(raw), 'complete physical file identity')
        return raw

    def census(self):
        found = set()
        directories = set()
        for base, child_dirs, files in os.walk(self.directory, followlinks=False):
            base = Path(base)
            for name in child_dirs:
                path = base / name
                need(stat.S_ISDIR(path.lstat().st_mode) and path.resolve(strict=True) == path,
                     'physical evidence directory without symlink')
                directories.add(path.relative_to(self.directory).as_posix())
            for name in files:
                path = base / name
                row = path.lstat()
                need(stat.S_ISREG(row.st_mode) and row.st_nlink == 1, 'no special or aliased evidence file')
                found.add(path.relative_to(self.directory).as_posix())
        need(found == set(self.contents), 'complete evidence census has no unconsumed or omitted file')
        expected_dirs = {'frames'}
        if any(name.startswith('trials/') for name in found):
            expected_dirs.add('trials')
        need(directories == expected_dirs, 'exact session directory census')
        for relative, raw in self.contents.items():
            need(self.read(relative) == raw, 'whole bound evidence unchanged at final reread')
        return [dict(path=name, **pin(self.contents[name])) for name in sorted(self.contents)]


def verify_session(directory, bind, expected_source_coverage, expected_frames=None, original_directory=None):
    """Verify one complete detached session, optionally joined to original frames.

    A full original-frame conclusion requires expected_frames with exact bytes,
    Owner hashes and both family words independently obtained by the caller.
    The caller must authenticate original_directory before requesting relocation.
    """
    directory = canonical_prefix(directory)
    need(directory.resolve(strict=True) == directory and stat.S_ISDIR(directory.lstat().st_mode),
         'existing physical session directory')
    original = directory if original_directory is None else canonical_prefix(original_directory)
    identity(expected_source_coverage)
    need(callable(bind), 'complete-byte binding callback')
    own_path = Path(__file__).resolve(strict=True)
    own_raw = whole(own_path)
    need(bind(own_path) == own_raw, 'whole independent reader source binding')
    evidence = Evidence(directory, original, bind)
    report_raw = evidence.read('report.json')
    report = document(report_raw)
    keys(report, 'schema status case session_index target parent source_sha256 native_sha256 native_live_image '
         'source_coverage entry_virtual_address return_virtual_address original_request_response_and_parent_unchanged '
         'original_native_exit_verified frames trials initial_stop_status original_debug_registers ptrace_options '
         'events ptrace_calls attached closed pending_frame pending_trial events_pin ptrace_calls_pin '
         'detached_before_original_finish', 'complete final session report schema')
    same(report['schema'], 'heptatorch.resource-family-session.r152.v1', 'fixed actual observer schema')
    same(report['status'], 'PASS_OBSERVED_ORIGINAL_FRAME_FAMILY_WRITES', 'detached successful observation report')
    same(report['source_sha256'], SOURCE, 'exact actual a38 source')
    same(report['native_sha256'], IMAGE, 'exact actual a38 image')
    same(report['native_live_image'], dict(bytes=IMAGE_BYTES, sha256=IMAGE), 'whole actual live executable identity')
    same(report['source_coverage'], expected_source_coverage, 'fresh caller source/ABI coverage binding')
    same(report['entry_virtual_address'], ENTRY, 'actual entry machine address')
    same(report['return_virtual_address'], RETURN, 'actual unique caller return')
    same(report['ptrace_options'], OPTIONS, 'complete requested process/event coverage options')
    need(type(report['case']) is str and report['case'] and '\x00' not in report['case'], 'explicit case identity')
    uint(report['session_index'])
    for name in ('original_request_response_and_parent_unchanged', 'closed', 'detached_before_original_finish'):
        same(report[name], True, name)
    for name in ('original_native_exit_verified', 'attached'):
        same(report[name], False, name + ' exact scope')
    for name in ('pending_frame', 'pending_trial'):
        same(report[name], None, 'no unfinished native observation')
    keys(report['target'], 'pid ppid start_ticks', 'whole target incarnation')
    keys(report['parent'], 'pid ppid start_ticks uid gid', 'whole authenticated original parent incarnation')
    for value in report['target'].values():
        uint(value, 1)
    for name, value in report['parent'].items():
        uint(value, 0 if name in ('uid', 'gid') else 1)
    pid = report['target']['pid']
    same(report['target']['ppid'], report['parent']['pid'], 'original parent owns the observed native child')
    need(pid != report['parent']['pid'], 'distinct original parent and native child')
    frames, reported_trials = report['frames'], report['trials']
    need(type(frames) is list and frames and type(reported_trials) is list, 'complete frame and trial populations')
    joined = expected_frames is not None
    if joined:
        need(type(expected_frames) is list and len(expected_frames) == len(frames), 'exact independent frame population')
    event_raw = evidence.read('events.jsonl')
    call_raw = evidence.read('ptrace-calls.jsonl')
    same(report['events_pin'], pin(event_raw), 'whole event stream identity')
    same(report['ptrace_calls_pin'], pin(call_raw), 'whole ptrace stream identity')
    calls = Calls(json_lines(call_raw))
    events = Events(json_lines(event_raw), calls, pid)
    same(report['events'], len(events.rows), 'complete event count')
    same(report['ptrace_calls'], len(calls.rows), 'complete ptrace count')
    calls.take(SEIZE, 0, OPTIONS)
    calls.take(INTERRUPT)
    initial_status = stop_status(report['initial_stop_status'], 128)
    original_debug = calls.debug()
    same(original_debug, snapshot(report['original_debug_registers']), 'complete original debug registers')
    need(original_debug[7] & 255 == 0, 'no active breakpoint replaced')
    calls.entry()
    registered = events.take('registered', None, 'stop_status original_debug_registers')
    same(registered['stop_status'], initial_status, 'initial requested stop retained')
    same(snapshot(registered['original_debug_registers']), original_debug, 'original debug snapshot retained')
    calls.take(CONT)
    trials = []
    frame_results = []
    hardware_stops = writes = 0
    previous_owner = None
    for index, frame in enumerate(frames, 1):
        keys(frame, 'index pre_family pre_owner_sha256 request request_domain trial_indexes response '
             'response_status post_family post_owner_sha256', 'complete original frame record')
        same(frame['index'], index, 'complete frame order')
        pre = uint(frame['pre_family'])
        post = uint(frame['post_family'])
        need(pre in (0, 217, 220) and post == pre, 'complete original pre/post family domain')
        before = digest(frame['pre_owner_sha256'])
        after = digest(frame['post_owner_sha256'])
        if before == EMPTY:
            need(pre == 0, 'empty original Owner has zero family')
        if after == EMPTY:
            need(post == 0, 'empty resulting Owner has zero family')
        if previous_owner is not None:
            same(before, previous_owner, 'full original Owner continuity between announced frames')
        previous_owner = after
        request = evidence.record(frame['request'], 'frames/%06d.request.bin' % index)
        response = evidence.record(frame['response'], 'frames/%06d.response.bin' % index)
        domain = request_domain(request)
        same(frame['request_domain'], domain, 'independently decoded complete request domain')
        status = original_response(response)
        same(frame['response_status'], status, 'independently decoded whole original response')
        if joined:
            expected = expected_frames[index - 1]
            keys(expected, 'index pid request_bytes response_bytes pre_family post_family pre_owner_sha256 post_owner_sha256',
                 'complete independently captured original frame input')
            need(type(expected['request_bytes']) is bytes and type(expected['response_bytes']) is bytes,
                 'independent original transport bytes')
            need(expected['request_bytes'] == request and expected['response_bytes'] == response,
                 'every complete request/response byte joins the original capture')
            same({name: expected[name] for name in ('index', 'pid', 'pre_family', 'post_family',
                 'pre_owner_sha256', 'post_owner_sha256')},
                 dict(index=index, pid=pid, pre_family=pre, post_family=post,
                      pre_owner_sha256=before, post_owner_sha256=after),
                 'both full Owner hashes and family words join the original capture')
        begin = events.take('frame-begin', index, 'request pre_family pre_owner_sha256')
        same({name: begin[name] for name in ('request', 'pre_family', 'pre_owner_sha256')},
             dict(request=pin(request), pre_family=pre, pre_owner_sha256=before), 'exact original frame start')
        active = None
        frame_trials = []
        while events.peek() != 'frame-end':
            waited = events.take('wait-status', index, 'stop_status')
            status_word = stop_status(waited['stop_status'], 0)
            calls.take(GETSIGINFO, buffer=True)
            calls.take(GETREGS, buffer=True)
            actual_debug = calls.debug()
            stopped = events.take('hardware-stop', index, 'stop_status siginfo_hex registers_hex debug_registers')
            same(stopped['stop_status'], status_word, 'exact wait status at this hardware stop')
            signal_bytes = unhex(stopped['siginfo_hex'], 128)
            need(struct.unpack_from('<iii', signal_bytes) == (5, 0, 4), 'complete TRAP_HWBKPT signal identity')
            regs = dict(zip(REG_NAMES, struct.unpack('<27Q', unhex(stopped['registers_hex'], 216))))
            same(snapshot(stopped['debug_registers']), actual_debug, 'all hardware registers match actual ptrace reads')
            slot = actual_debug[6] & 15
            need(slot in (1, 2, 4) and actual_debug[6] & (7 << 13) == 0, 'one exact hardware cause and no alternate cause')
            hardware_stops += 1
            if slot == 1:
                need(active is None and domain['valid_tensor_frame'] is True, 'valid original frame enters without nesting')
                same(regs['rip'], ENTRY, 'actual entry instruction pointer')
                same({n: actual_debug[n] for n in (0, 1, 2, 3, 7)},
                     {0: ENTRY, 1: 0, 2: RETURN, 3: 0, 7: ENTRY_DR7}, 'exact active entry breakpoints')
                arguments = events.take('entry-arguments', index, 'stop_event stack_return arguments_hex')
                same(arguments['stop_event'], stopped['index'], 'actual argument observation belongs to this stop')
                same(arguments['stack_return'], RETURN, 'actual unique caller return read from the stack')
                raw_arguments = unhex(arguments['arguments_hex'], 64)
                request_ptr, request_len, reply_ptr, reply_len, state_ptr, state_len, rng_ptr, rng_len = \
                    struct.unpack('<8Q', raw_arguments)
                need(0 < regs['rsp'] <= MASK - 8 and 0 < regs['rdi'] <= MASK - 64,
                     'complete actual argument and stack locations')
                need(request_ptr > 0 and request_ptr + request_len <= MASK and request_len == len(request),
                     'whole actual original request address and length')
                need(reply_ptr > 0 and reply_len >= 32 and state_ptr > 0 and state_ptr % 8 == 0
                     and 139264 <= state_len <= 1110057104 and state_ptr + 4096 <= MASK,
                     'complete actual owned trial bounds and aligned family')
                trial_index = len(trials) + 1
                entry = events.take('entry', index, 'stop_event trial_index arguments_hex request_memory family_address family')
                same(entry['stop_event'], stopped['index'], 'entry belongs to exact machine stop')
                same(entry['trial_index'], trial_index, 'complete contiguous native trial order')
                same(entry['arguments_hex'], arguments['arguments_hex'], 'all eight actual ABI words preserved')
                same(entry['family_address'], state_ptr + 4088, 'actual complete eight-byte family address')
                same(entry['family'], pre, 'each initial or resized retry starts with the original complete family')
                actual_request = evidence.record(entry['request_memory'], 'trials/%06d.request.bin' % trial_index)
                need(actual_request == request, 'every actual entry request byte is the original complete frame')
                active = dict(index=trial_index, frame_index=index, state_pointer=state_ptr,
                    state_length=state_len, family_address=state_ptr + 4088, initial_family=pre,
                    entry_rsp=regs['rsp'], arguments_hex=arguments['arguments_hex'],
                    actual_request=entry['request_memory'], write_events=[], completed=False,
                    entry_event=entry['index'])
                trials.append(active)
                frame_trials.append(trial_index)
                calls.inside(active['family_address'])
            else:
                need(active is not None, 'write or return has one active original entry')
                same({n: actual_debug[n] for n in (0, 1, 2, 3, 7)},
                     {0: ENTRY, 1: active['family_address'], 2: RETURN, 3: 0, 7: INSIDE_DR7},
                     'complete eight-byte watchpoint stays active for this trial')
                kind = 'family-write' if slot == 2 else 'return'
                observed = events.take(kind, index, 'stop_event trial_index family_address family')
                same({name: observed[name] for name in ('stop_event', 'trial_index', 'family_address', 'family')},
                     dict(stop_event=stopped['index'], trial_index=active['index'],
                          family_address=active['family_address'], family=pre),
                     'every complete stopped family word equals the original frame family')
                if slot == 2:
                    writes += 1
                    active['write_events'].append(observed['index'])
                    calls.set(6, 0)
                else:
                    same(regs['rip'], RETURN, 'exact actual normal caller return')
                    same(regs['rsp'], active['entry_rsp'] + 8, 'actual entry stack balanced at return')
                    active.update(return_event=observed['index'], final_family=pre, completed=True)
                    active = None
                    calls.entry()
            calls.take(CONT)
        need(active is None, 'frame ends only after all native entries and retries return')
        end = events.take('frame-end', index, 'response response_status post_family post_owner_sha256')
        same({name: end[name] for name in ('response', 'response_status', 'post_family', 'post_owner_sha256')},
             dict(response=pin(response), response_status=status, post_family=post, post_owner_sha256=after),
             'exact original frame completion')
        same(frame['trial_indexes'], frame_trials, 'all original frame trials reconstructed from physical events')
        if domain['valid_tensor_frame'] is False:
            need(status == 100 and frame_trials == [], 'invalid original envelope never enters the runtime')
        elif status == 0:
            need(bool(frame_trials), 'successful original frame has a completely observed entry')
        frame_results.append(dict(index=index, request=pin(request), response=pin(response),
             pre_family=pre, post_family=post, pre_owner_sha256=before, post_owner_sha256=after,
             trial_indexes=frame_trials, original_response_status=status))
    same(reported_trials, trials, 'every reported trial independently rebuilt from complete machine evidence')
    calls.take(INTERRUPT)
    calls.set(7, 0)
    for number in DRS:
        calls.set(number, original_debug[number])
    restored = calls.debug()
    same(restored, original_debug, 'all original debug registers physically restored')
    calls.take(DETACH)
    final = events.take('unregistered', None, 'stop_status restored_debug_registers')
    stop_status(final['stop_status'], 128)
    same(snapshot(final['restored_debug_registers']), original_debug, 'complete final debug restoration snapshot')
    need(events.at == len(events.rows) and calls.at == len(calls.rows),
         'every event and ptrace call consumed exactly through EOF')
    need(all(trial['completed'] is True for trial in trials), 'no dropped retry or unfinished entry')
    files = evidence.census()
    need(whole(own_path) == own_raw and bind(own_path) == own_raw, 'independent reader source unchanged')
    return dict(schema='heptatorch.independent-family-trace-readback.r152.v1',
        status=('PASS_INDEPENDENT_ORIGINAL_FRAME_FAMILY_TRACE_READBACK' if joined
                else 'PASS_COMPLETE_FAMILY_TRACE_SESSION_READBACK'),
        source_sha256=SOURCE, native_sha256=IMAGE, source_coverage=expected_source_coverage,
        reader=pin(own_raw), session_report=pin(report_raw), session_directory=str(directory),
        original_directory=str(original), strict_prefix_relocation=(original != directory),
        case=report['case'], session_index=report['session_index'], target=report['target'],
        parent=report['parent'], frames=frame_results, trial_count=len(trials),
        retry_count=sum(max(0, len(frame['trial_indexes']) - 1) for frame in frame_results),
        hardware_stop_count=hardware_stops, full_family_write_count=writes,
        events_consumed=events.at, ptrace_calls_consumed=calls.at, complete_files=files,
        full_original_frames_joined=joined, every_entry_initial_family_equals_preframe=True,
        every_observed_full_family_write_equals_preframe=True, every_entry_return_observed=True,
        no_intermediate_family_change_in_recorded_trials=True,
        all_debug_registers_restored=True, detached_before_original_finish=True,
        original_native_exit_verified=False, original_native_exit_is_caller_requirement=True,
        server_authentication_is_caller_requirement=True,
        global_static_family_noninterference_proved=False, original35_qualified=False,
        full_pytorch_rewrite_complete=False)
