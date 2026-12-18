#!/usr/bin/env python3
"""Observe complete family-word writes in this command's new native children.

The original parent retains its unmodified transport and exit handling. Each
entry and retry gets an eight-byte watchpoint through the actual caller return.
Permission failure and every unexpected trace event remain retained failures.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import select
import signal
import socket
import stat
import struct
import subprocess
import sys
import time
import traceback
import types

SOURCE = 'a38b5f15071959f8b092a04730012ce0266d1ab084c535908c036c7749305569'
IMAGE = '37a0ae3f3efbc56c7343628eefe16fc4e7feaa8ba4e0c40f97f25c65c7bd95b3'
PROBE = '0a2476a30f7255456cf66bfbb514485b73ec1876feb713f151d82b0a8e5010bb'
PROCESS = '36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'
ENTRY, RETURN = 0xeeae84, 0xfee5f7
MAX_MESSAGE = 4 * 1024 * 1024
TRACE_OPTIONS = 2 | 4 | 8 | 16 | 64 | 0x100000
ENTRY_DR7, INSIDE_DR7 = 1, 20 | (9 << 20)
REG_NAMES = ('r15 r14 r13 r12 rbp rbx r11 r10 r9 r8 rax rcx rdx rsi rdi '
             'orig_rax rip cs eflags rsp ss fs_base gs_base ds es fs gs').split()
STAT_FIELDS = ('st_dev', 'st_ino', 'st_mode', 'st_nlink', 'st_size', 'st_mtime_ns', 'st_ctime_ns')


def need(value, message):
    if not value:
        raise ValueError('family write observation: ' + message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def encoded(value):
    return (json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False) + '\n').encode()


def decode(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, 'duplicate JSON key')
            result[key] = value
        return result
    def constant(value):
        raise ValueError('non-finite JSON constant: ' + value)
    return json.loads(raw.decode('utf-8', errors='strict'), object_pairs_hook=pairs, parse_constant=constant)


def integer(value, minimum=0):
    need(type(value) is int and minimum <= value < (1 << 64), 'unsigned integer field')
    return value


def digest(value):
    need(type(value) is str and len(value) == 64 and all(c in '0123456789abcdef' for c in value), 'whole SHA256')
    return value


def unhex(value):
    need(type(value) is str and len(value) % 2 == 0
         and all(c in '0123456789abcdef' for c in value), 'canonical complete byte hex')
    return bytes.fromhex(value)


def whole(path):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path, 'canonical complete file path')
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, 'single-link regular file: ' + str(path))
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC)
    try:
        first = os.fstat(fd)
        need(tuple(getattr(first, n) for n in STAT_FIELDS) == tuple(getattr(before, n) for n in STAT_FIELDS), 'same opened file')
        blocks = []
        while True:
            part = os.read(fd, 1024 * 1024)
            if not part:
                break
            blocks.append(part)
        raw = b''.join(blocks)
        after = os.fstat(fd)
    finally:
        os.close(fd)
    need(len(raw) == before.st_size and all(tuple(getattr(row, n) for n in STAT_FIELDS)
         == tuple(getattr(before, n) for n in STAT_FIELDS) for row in (after, path.lstat())),
         'whole file unchanged through EOF: ' + str(path))
    return raw


def write(path, raw, *, replace=False):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    target = path.with_name(path.name + '.next') if replace else path
    with target.open('xb') as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    if replace:
        os.replace(target, path)
    need(whole(path) == raw, 'complete output readback')
    return dict(path=str(path), **pin(raw))


def load_module(path, bind, name):
    raw = bind(path)
    value = types.ModuleType(name)
    value.__file__ = str(path)
    sys.modules[name] = value
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), value.__dict__)
    need(bind(path) == raw, 'whole imported module unchanged')
    return value


def packet_domain(raw):
    valid = 32 <= len(raw) <= 1048576
    if valid:
        magic, count, size, reserved = struct.unpack_from('<8s3Q', raw)
        valid = (magic == b'HTORCH03' and size == len(raw) and reserved == 0
                 and count <= (len(raw) - 32) // 64)
    if not valid:
        return dict(valid_tensor_frame=False, expected_envelope_status=100, opcodes=[])
    opcodes = [struct.unpack_from('<Q', raw, 32 + 64 * index)[0] for index in range(count)]
    need(all(op <= 119 for op in opcodes) and not set(opcodes).intersection((3, 115, 116, 117, 118, 119)),
         'original resource full64 opcode domain and exclusions')
    return dict(valid_tensor_frame=True, records=count, opcodes=opcodes,
                complete_table_bytes=64 * count, payload_bytes=len(raw) - 32 - 64 * count)


def response_status(raw):
    need(32 <= len(raw) <= 1048576, 'complete bounded original response')
    magic, version, count, status = struct.unpack_from('<8s3Q', raw)
    need(magic == b'HTORSP03' and version == 3, 'original response envelope')
    if status:
        need(count == 0 and len(raw) == 32, 'complete original error response')
    else:
        at = 32
        for _ in range(count):
            need(at + 32 <= len(raw), 'complete original response record')
            opcode, error, value, size = struct.unpack_from('<4Q', raw, at)
            at += 32
            need(error == 0 and at + size <= len(raw), 'complete original response payload')
            at += size
        need(at == len(raw), 'original response consumed through EOF')
    return status


class Session:
    def __init__(self, server, message, peer):
        self.server, self.peer = server, peer
        self.pid = integer(message['pid'], 1)
        self.target = server.probe.process(self.pid)
        need(self.target['ppid'] == peer['pid'] and self.target['start_ticks'] == message['start_ticks'],
             'registered native is the exact new child of its original parent')
        need(message['binary_sha256'] == IMAGE and message['source_sha256'] == SOURCE, 'actual a38 registration')
        need(type(message['case']) is str and message['case'] and '\x00' not in message['case'], 'explicit original case')
        integer(message['session_index'])
        need(server.is_descendant(self.pid), 'registered native belongs to the new command tree')
        need(Path('/proc', str(self.pid)).stat().st_uid == os.getuid(), 'same native process UID')
        with open('/proc/%d/exe' % self.pid, 'rb') as stream:
            native = stream.read()
        need(pin(native) == server.native_pin, 'complete actual live native executable')
        self.directory = server.output / 'sessions' / ('%06d' % (len(server.sessions) + 1))
        self.directory.mkdir(parents=True, exist_ok=False)
        self.trace = server.probe.Trace(self.target)
        self.attached = self.closed = False
        self.memory = self.original = self.frame = self.active = None
        self.frames, self.trials = [], []
        self.events = self.call_count = 0
        self.event_file = (self.directory / 'events.jsonl').open('xb')
        self.call_file = (self.directory / 'ptrace-calls.jsonl').open('xb')
        self.report = dict(schema='heptatorch.resource-family-session.r152.v1', status='REGISTERING',
            case=message['case'], session_index=message['session_index'], target=self.target, parent=peer,
            source_sha256=SOURCE, native_sha256=IMAGE, native_live_image=pin(native),
            source_coverage=server.coverage_pin, entry_virtual_address=ENTRY, return_virtual_address=RETURN,
            original_request_response_and_parent_unchanged=True, original_native_exit_verified=False,
            frames=self.frames, trials=self.trials)

    def start(self):
        # Server tracks this object before any attachment can fail.
        self.trace.call(self.server.probe.SEIZE, 0, TRACE_OPTIONS)
        self.attached = True
        self.trace.call(self.server.probe.INTERRUPT)
        status = self.server.probe.wait(self.pid)
        need(os.WIFSTOPPED(status) and os.WSTOPSIG(status) == signal.SIGTRAP and status >> 16 == 128,
             'exact initial requested PTRACE_EVENT_STOP')
        self.single_thread()
        self.original = {n: self.trace.debug(n) for n in (0, 1, 2, 3, 6, 7)}
        need(self.original[7] & 255 == 0, 'no existing hardware breakpoint is replaced')
        self.memory = os.open('/proc/%d/mem' % self.pid, os.O_RDONLY | os.O_CLOEXEC)
        self.report.update(initial_stop_status=status, original_debug_registers=self.original,
                           ptrace_options=TRACE_OPTIONS, status='OBSERVING')
        self.arm_entry()
        self.event('registered', stop_status=status, original_debug_registers=self.original)
        self.trace.call(self.server.probe.CONT)
        return self.ack()

    def single_thread(self):
        need(self.server.probe.process(self.pid) == self.target, 'same target incarnation')
        need(sorted(int(p.name) for p in Path('/proc', str(self.pid), 'task').iterdir()) == [self.pid],
             'one actual native execution thread throughout observation')

    def memory_read(self, address, count):
        integer(address, 1); integer(count)
        need(address + count < (1 << 64) and count <= 1048576, 'bounded complete native memory read')
        need(self.server.probe.process(self.pid) == self.target, 'same process before memory read')
        raw = os.pread(self.memory, count, address)
        need(len(raw) == count and self.server.probe.process(self.pid) == self.target, 'whole native memory bytes')
        return raw

    def word(self, address):
        return struct.unpack('<Q', self.memory_read(address, 8))[0]

    def debug(self):
        return {n: self.trace.debug(n) for n in (0, 1, 2, 3, 6, 7)}

    def arm_entry(self):
        self.trace.set_debug(7, 0)
        for n, value in ((0, ENTRY), (1, 0), (2, RETURN), (3, 0), (6, 0), (7, ENTRY_DR7)):
            self.trace.set_debug(n, value)
        actual = self.debug()
        need(all(actual[n] == value for n, value in ((0, ENTRY), (1, 0), (2, RETURN), (3, 0), (7, ENTRY_DR7))),
             'whole entry breakpoint readback')

    def arm_inside(self, address):
        self.trace.set_debug(7, 0)
        self.trace.set_debug(1, address)
        self.trace.set_debug(6, 0)
        self.trace.set_debug(7, INSIDE_DR7)
        actual = self.debug()
        need(actual[0] == ENTRY and actual[1] == address and actual[2] == RETURN
             and actual[3] == 0 and actual[7] == INSIDE_DR7, 'whole data and return breakpoint readback')

    def event(self, kind, **values):
        self.events += 1
        self.event_file.write(encoded(dict(index=self.events, kind=kind, pid=self.pid,
            frame_index=None if self.frame is None else self.frame['index'],
            ptrace_calls_through=len(self.trace.calls), **values)))
        return self.events

    def flush(self):
        for index in range(self.call_count, len(self.trace.calls)):
            self.call_file.write(encoded(dict(index=index + 1, **self.trace.calls[index])))
        self.call_count = len(self.trace.calls)
        for stream in (self.event_file, self.call_file):
            if not stream.closed:
                stream.flush()
                os.fsync(stream.fileno())

    def save(self):
        self.flush()
        self.report.update(events=self.events, ptrace_calls=self.call_count, attached=self.attached, closed=self.closed,
            pending_frame=self.frame, pending_trial=self.active,
            events_pin=pin(whole(self.directory / 'events.jsonl')),
            ptrace_calls_pin=pin(whole(self.directory / 'ptrace-calls.jsonl')))
        write(self.directory / 'report.json', encoded(self.report), replace=(self.directory / 'report.json').exists())

    def ack(self):
        self.save()
        return dict(ok=True, session_directory=str(self.directory), report_path=str(self.directory / 'report.json'),
            report_pin=pin(whole(self.directory / 'report.json')), events_path=str(self.directory / 'events.jsonl'),
            events_pin=self.report['events_pin'], ptrace_calls_path=str(self.directory / 'ptrace-calls.jsonl'),
            ptrace_calls_pin=self.report['ptrace_calls_pin'], session_status=self.report['status'])

    def begin(self, message):
        need(not self.closed and self.frame is None and self.active is None, 'one original frame at a time')
        index = integer(message['frame_index'], 1)
        need(index == len(self.frames) + 1, 'contiguous complete original frame indexes')
        family = integer(message['pre_family'])
        need(family in (0, 217, 220), 'original complete family word')
        request = unhex(message['request_hex'])
        domain = packet_domain(request)
        self.frame = dict(index=index, pre_family=family, pre_owner_sha256=digest(message['pre_owner_sha256']),
            request=write(self.directory / 'frames' / ('%06d.request.bin' % index), request),
            request_domain=domain, trial_indexes=[])
        self.event('frame-begin', request=pin(request), pre_family=family,
                   pre_owner_sha256=self.frame['pre_owner_sha256'])
        return self.ack()

    def stop(self, status):
        self.event('wait-status', stop_status=status)
        need(self.attached and not self.closed, 'trace stop belongs to an attached registered native')
        self.single_thread()
        need(os.WIFSTOPPED(status) and os.WSTOPSIG(status) == signal.SIGTRAP and status >> 16 == 0,
             'hardware breakpoint only; all signals, fork, clone, exec and premature exit reject')
        siginfo = self.trace.buffer(self.server.probe.GETSIGINFO, 128)
        registers = self.trace.buffer(self.server.probe.GETREGS, 216)
        regs = dict(zip(REG_NAMES, struct.unpack('<27Q', registers)))
        debug = self.debug()
        evidence = dict(stop_status=status, siginfo_hex=siginfo.hex(), registers_hex=registers.hex(),
                        debug_registers=debug)
        stop_event = self.event('hardware-stop', **evidence)
        need(struct.unpack_from('<iii', siginfo) == (signal.SIGTRAP, 0, 4), 'TRAP_HWBKPT signal identity')
        slot = debug[6] & 15
        need(debug[6] & (7 << 13) == 0 and slot in (1, 2, 4), 'one exact hardware slot with no other debug cause')
        need(self.frame is not None, 'every entry and write is within an announced original frame')
        if slot == 1:
            need(self.active is None and regs['rip'] == ENTRY and debug[7] == ENTRY_DR7
                 and debug[0] == ENTRY and debug[1] == 0 and debug[2] == RETURN and debug[3] == 0,
                 'exact entry stop and complete breakpoint state')
            need(self.frame['request_domain']['valid_tensor_frame'] is True, 'only valid original frames reach entry')
            stack_return = self.word(regs['rsp'])
            arguments = self.memory_read(regs['rdi'], 64)
            request_ptr, request_len, reply_ptr, reply_len, state_ptr, state_len, rng_ptr, rng_len = struct.unpack('<8Q', arguments)
            self.event('entry-arguments', stop_event=stop_event, stack_return=stack_return, arguments_hex=arguments.hex())
            need(stack_return == RETURN, 'exact original caller return address on actual stack')
            expected = whole(Path(self.frame['request']['path']))
            need(request_len == len(expected), 'complete original request length at actual entry')
            actual = self.memory_read(request_ptr, request_len)
            need(actual == expected, 'every actual entry request byte equals the original announced frame')
            need(reply_ptr > 0 and reply_len >= 32 and state_ptr > 0 and state_ptr % 8 == 0
                 and 139264 <= state_len <= 1110057104, 'actual reply and owned trial argument bounds')
            address = state_ptr + 4088
            value = self.word(address)
            trial_index = len(self.trials) + 1
            actual_file = write(self.directory / 'trials' / ('%06d.request.bin' % trial_index), actual)
            trial = dict(index=trial_index, frame_index=self.frame['index'], state_pointer=state_ptr,
                state_length=state_len, family_address=address, initial_family=value, entry_rsp=regs['rsp'],
                arguments_hex=arguments.hex(), actual_request=actual_file, write_events=[], completed=False)
            trial['entry_event'] = self.event('entry', stop_event=stop_event, trial_index=trial_index,
                arguments_hex=arguments.hex(), request_memory=actual_file, family_address=address, family=value)
            self.active = trial
            self.trials.append(trial)
            self.frame['trial_indexes'].append(trial_index)
            need(value == self.frame['pre_family'], 'every initial or resized retry trial starts with the complete original family')
            self.arm_inside(address)
        else:
            need(self.active is not None, 'write or return within an observed original entry')
            trial = self.active
            need(debug[0] == ENTRY and debug[1] == trial['family_address'] and debug[2] == RETURN
                 and debug[3] == 0 and debug[7] == INSIDE_DR7, 'continuous complete eight-byte watchpoint and return breakpoint')
            value = self.word(trial['family_address'])
            event = self.event('family-write' if slot == 2 else 'return', stop_event=stop_event,
                trial_index=trial['index'], family_address=trial['family_address'], family=value)
            if slot == 2:
                trial['write_events'].append(event)
            need(value == self.frame['pre_family'], 'no transient change of the complete family word')
            if slot == 2:
                self.trace.set_debug(6, 0)
            else:
                need(regs['rip'] == RETURN and regs['rsp'] == trial['entry_rsp'] + 8,
                     'exact original caller return before owner commit, drop, or retry')
                trial.update(return_event=event, final_family=value, completed=True)
                self.active = None
                self.arm_entry()
        self.trace.call(self.server.probe.CONT)

    def end(self, message):
        need(self.frame is not None and self.active is None and message['frame_index'] == self.frame['index'],
             'whole original response follows every complete entry and retry')
        family = integer(message['post_family'])
        need(family == self.frame['pre_family'], 'original committed Owner has the same full family word')
        response = unhex(message['response_hex'])
        status = response_status(response)
        if not self.frame['request_domain']['valid_tensor_frame']:
            need(status == 100 and self.frame['trial_indexes'] == [], 'invalid envelope has zero native entries')
        elif status == 0:
            need(bool(self.frame['trial_indexes']), 'successful valid original frame has an actual native entry')
        self.frame.update(response=write(self.directory / 'frames' / ('%06d.response.bin' % self.frame['index']), response),
            response_status=status, post_family=family, post_owner_sha256=digest(message['post_owner_sha256']))
        self.event('frame-end', response=pin(response), response_status=status, post_family=family,
                   post_owner_sha256=self.frame['post_owner_sha256'])
        self.frames.append(self.frame)
        self.frame = None
        return self.ack()

    def unregister(self):
        need(not self.closed and self.frame is None and self.active is None and bool(self.frames),
             'all original frames complete before detach and unchanged EOF handling')
        self.trace.call(self.server.probe.INTERRUPT)
        status = self.server.probe.wait(self.pid)
        need(os.WIFSTOPPED(status) and os.WSTOPSIG(status) == signal.SIGTRAP and status >> 16 == 128,
             'exact final requested PTRACE_EVENT_STOP')
        self.single_thread()
        self.trace.set_debug(7, 0)
        for n in (0, 1, 2, 3, 6, 7):
            self.trace.set_debug(n, self.original[n])
        restored = self.debug()
        need(restored == self.original, 'every original debug register restored')
        self.trace.call(self.server.probe.DETACH)
        self.attached = False
        self.closed = True
        os.close(self.memory)
        self.memory = None
        self.event('unregistered', stop_status=status, restored_debug_registers=restored)
        self.report.update(status='PASS_OBSERVED_ORIGINAL_FRAME_FAMILY_WRITES',
                           original_native_exit_verified=False, detached_before_original_finish=True)
        result = self.ack()
        self.event_file.close()
        self.call_file.close()
        return result

    def close_files(self):
        if self.memory is not None:
            os.close(self.memory)
            self.memory = None
        self.flush()
        self.event_file.close()
        self.call_file.close()


class Server:
    def __init__(self, config_path):
        self.config_path = config_path.resolve(strict=True)
        self.config_raw = whole(self.config_path)
        self.config = decode(self.config_raw)
        c = self.config
        need(c['schema'] == 'heptatorch.resource-family-observer-config.r152.v1', 'fixed server configuration schema')
        self.repository = Path(c['repository']).resolve(strict=True)
        self.build = Path(c['build']).resolve(strict=True)
        self.output = Path(c['output'])
        need(self.output.is_absolute() and self.output.resolve() == self.output
             and all(self.output != p and not self.output.is_relative_to(p) for p in (self.repository, self.build)),
             'fresh observer output outside source and build')
        self.output.mkdir(parents=True, exist_ok=False)
        self.bound, self.sessions = {}, {}
        self.listener = self.child = self.tree = None
        self.child_status = None
        self.rpc_count = 0
        self.rpc_file = (self.output / 'rpc.jsonl').open('xb')
        self.report = dict(schema='heptatorch.resource-family-observer-execution.r152.v1', status='RUNNING',
            source_sha256=SOURCE, native_sha256=IMAGE, config=pin(self.config_raw),
            source_file=pin(whole(Path(__file__).resolve(strict=True))), command=c['command'],
            original35_qualified=False, full_pytorch_rewrite_complete=False, default_runtime_promoted=False,
            permission_changes=False, original_parent_transport_and_exit_handling_unchanged=True,
            sessions=[], forced_cleanup=False, cleanup_errors=[])
        self.save()

    def save(self):
        write(self.output / 'report.json', encoded(self.report), replace=(self.output / 'report.json').exists())

    def bind(self, path):
        path = Path(path).resolve(strict=True)
        raw = whole(path)
        identity = dict(**pin(raw), mode=stat.S_IMODE(path.stat().st_mode))
        expected = self.config['fixed_inputs'].get(str(path))
        if expected is not None:
            need(identity == expected, 'complete configured input: ' + str(path))
        if str(path) in self.bound:
            need(identity == self.bound[str(path)], 'complete bound input unchanged')
        else:
            self.bound[str(path)] = identity
        return raw

    def setup(self):
        c = self.config
        need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,
             'isolated assertion-enabled interpreter')
        need(platform.machine() == 'x86_64' and sys.platform == 'linux', 'actual Linux x86_64 trace ABI')
        integer(c['timeout_seconds'], 1)
        need(c['timeout_seconds'] <= 172800, 'finite outer command deadline')
        command = c['command']
        need(type(command) is list and len(command) >= 5 and all(type(v) is str and '\x00' not in v for v in command),
             'explicit command and arguments without a shell')
        need(command[:4] == [c['python'], '-I', '-S', '-B']
             and Path(c['python']).resolve(strict=True) == Path(sys.executable).resolve(strict=True),
             'same fixed isolated physical interpreter')
        coverage_path = self.repository / 'tools/current_runtime/resource_frame_domain_r151_v1/family_source.py'
        abi_path = self.repository / 'tools/current_runtime/family_entry_abi_r152_v1/abi_binding.py'
        for path in (Path(__file__).resolve(), Path(c['trace_probe']), Path(c['supervisor']), coverage_path,
                     abi_path, Path(c['python']), Path(command[4]), self.build / 'runtime.hepta', self.build / 'heptatorch'):
            need(str(path) in c['fixed_inputs'], 'core executable input configured before execution: ' + str(path))
        for path in c['fixed_inputs']:
            self.bind(Path(path))
        need(pin(self.bind(self.build / 'runtime.hepta')) == dict(bytes=11127081, sha256=SOURCE), 'whole actual a38 source')
        self.native_pin = pin(self.bind(self.build / 'heptatorch'))
        need(self.native_pin == dict(bytes=12533760, sha256=IMAGE), 'whole actual a38 native image')
        need(pin(self.bind(Path(c['trace_probe'])))['sha256'] == PROBE
             and pin(self.bind(Path(c['supervisor'])))['sha256'] == PROCESS, 'published probe and original supervision primitives')
        self.probe = load_module(Path(c['trace_probe']), self.bind, 'family_watchpoint_original_probe')
        self.supervisor = load_module(Path(c['supervisor']), self.bind, 'family_watchpoint_original_process')
        producer = load_module(coverage_path, self.bind, 'family_watchpoint_source_coverage')
        coverage = producer.verify(self.repository, self.build, self.bind)
        need(coverage['status'] == 'PASS_ORIGINAL_RESOURCE_FAMILY_TRACE_SOURCE_COVERAGE'
             and coverage['source_sha256'] == SOURCE and coverage['runtime_family_trace_required'] is True
             and coverage['no_intermediate_new_family_for_original_frames'] is False
             and coverage['fresh_owner_family_zero'] is True
             and coverage['every_entry_state_minimum_4096'] is True
             and coverage['clone_and_resize_preserve_family'] is None
             and coverage['same_capacity_clone_copies_complete_original'] is True
             and coverage['resize_clone_copies_first_139264_bytes_before_migration'] is True
             and coverage['runtime_entry_initial_family_equals_preframe_required'] is True
             and coverage['entry_state_base_stable'] is True
             and coverage['no_untraced_external_state_alias'] is True
             and coverage['single_entry_owner_call'] is True
             and coverage['original_opcode_domain'] == [0, 119]
             and coverage['entry_virtual_address'] == ENTRY and coverage['return_virtual_address'] == RETURN,
             'complete source and actual ABI conditions for finite runtime observation')
        self.coverage_pin = pin(encoded(coverage))
        write(self.output / 'source-coverage.json', encoded(coverage))
        self.report['source_coverage'] = self.coverage_pin
        identity = self.probe.process(os.getpid())
        base = Path('/tmp') / ('heptatorch-family-watch-r152-%d' % os.getuid())
        try:
            base.mkdir(mode=0o700)
        except FileExistsError:
            pass
        info = base.lstat()
        need(stat.S_ISDIR(info.st_mode) and info.st_uid == os.getuid() and stat.S_IMODE(info.st_mode) == 0o700,
             'owned private non-symlink discovery root')
        self.discovery = base / ('%d-%d' % (identity['pid'], identity['start_ticks']))
        self.discovery.mkdir(mode=0o700, exist_ok=False)
        socket_path = self.discovery / 'server.sock'
        need(len(os.fsencode(socket_path)) < 108, 'bounded Linux Unix socket path')
        self.listener = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.listener.bind(str(socket_path))
        os.chmod(socket_path, 0o600)
        self.listener.listen(16)
        descriptor = dict(schema='heptatorch.resource-family-trace-server.r152.v1',
            source_sha256=SOURCE, native_sha256=IMAGE, pid=identity['pid'], start_ticks=identity['start_ticks'], uid=os.getuid(),
            server_source=dict(path=str(Path(__file__).resolve()), **pin(self.bind(Path(__file__).resolve()))),
            socket=str(socket_path), output=str(self.output), config=dict(path=str(self.config_path), **pin(self.config_raw)))
        write(self.discovery / 'descriptor.json', encoded(descriptor))
        write(self.output / 'descriptor.json', encoded(descriptor))
        self.report['descriptor'] = descriptor
        self.child = subprocess.Popen(command, stdin=subprocess.DEVNULL, cwd=self.repository,
            start_new_session=True, env={'PATH': os.defpath, 'LANG': 'C.UTF-8', 'LC_ALL': 'C.UTF-8'})
        self.tree = self.supervisor.ProcessTree(self.child.pid)
        self.report['child'] = self.probe.process(self.child.pid)
        self.save()

    def is_descendant(self, pid):
        seen = set()
        for _ in range(512):
            if pid == os.getpid():
                return True
            if pid <= 1 or pid in seen:
                return False
            seen.add(pid)
            pid = self.probe.process(pid)['ppid']
        return False

    def events(self):
        while True:
            try:
                pid, status = os.waitpid(-1, os.WNOHANG | self.probe.WAIT_ALL)
            except ChildProcessError:
                return
            if not pid:
                return
            if self.child is not None and pid == self.child.pid:
                need(os.WIFEXITED(status) or os.WIFSIGNALED(status), 'original command terminal event')
                self.child_status = status
                self.child.returncode = os.waitstatus_to_exitcode(status)
                self.report.update(child_wait_status=status, child_exit_code=self.child.returncode)
            else:
                need(pid in self.sessions, 'every native trace event has an original registration')
                self.sessions[pid].stop(status)

    def handle(self, connection):
        connection.settimeout(60)
        peer_pid, peer_uid, peer_gid = struct.unpack('3i', connection.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, 12))
        need(peer_uid == os.getuid() and peer_pid != os.getpid() and self.is_descendant(peer_pid),
             'SO_PEERCRED same-UID original command descendant')
        peer = dict(**self.probe.process(peer_pid), uid=peer_uid, gid=peer_gid)
        def receive(count):
            out = bytearray()
            deadline = time.monotonic() + 60
            while len(out) < count:
                connection.settimeout(max(.001, deadline - time.monotonic()))
                need(time.monotonic() < deadline, 'bounded complete RPC receive')
                part = connection.recv(count - len(out))
                need(bool(part), 'complete observation RPC')
                out.extend(part)
            return bytes(out)
        size, = struct.unpack('<I', receive(4))
        need(0 < size <= MAX_MESSAGE, 'complete bounded RPC')
        message = decode(receive(size))
        need(type(message) is dict and message.get('op') in ('register', 'begin', 'end', 'unregister'), 'explicit operation')
        self.rpc_count += 1
        self.rpc_file.write(encoded(dict(index=self.rpc_count, peer=peer, request=message)))
        self.rpc_file.flush()
        os.fsync(self.rpc_file.fileno())
        pid = integer(message['pid'], 1)
        if message['op'] == 'register':
            need(pid not in self.sessions, 'one registration per native incarnation')
            session = Session(self, message, peer)
            self.sessions[pid] = session
            response = session.start()
        else:
            need(pid in self.sessions and self.sessions[pid].peer == peer, 'same registered original parent and native')
            session = self.sessions[pid]
            response = (session.begin(message) if message['op'] == 'begin' else
                        session.end(message) if message['op'] == 'end' else session.unregister())
        response_raw = encoded(response)
        need(len(response_raw) <= MAX_MESSAGE, 'whole bounded acknowledgement')
        connection.sendall(struct.pack('<I', len(response_raw)) + response_raw)

    def cleanup(self):
        if self.tree is None:
            return
        if self.tree.running():
            self.report['forced_cleanup'] = True
            self.tree.stop()
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline:
            progressed = False
            while True:
                try:
                    pid, status = os.waitpid(-1, os.WNOHANG | self.probe.WAIT_ALL)
                except ChildProcessError:
                    pid = 0
                if not pid:
                    break
                progressed = True
                if self.child is not None and pid == self.child.pid and (os.WIFEXITED(status) or os.WIFSIGNALED(status)):
                    self.child.returncode = os.waitstatus_to_exitcode(status)
                elif pid in self.sessions and os.WIFSTOPPED(status):
                    try:
                        self.sessions[pid].trace.call(self.probe.CONT, 0, signal.SIGKILL)
                    except (ProcessLookupError, FileNotFoundError):
                        pass
                    except BaseException as error:
                        self.report['cleanup_errors'].append(repr(error))
            if not self.tree.running():
                break
            if not progressed:
                time.sleep(.01)
        remaining = self.tree.running()
        self.report.update(running_descendants_after_cleanup=sorted(remaining),
                           tracked_processes=[dict(pid=pid, **row) for pid, row in sorted(self.tree.known.items())])
        self.report['cleanup_errors'].extend(self.tree.cleanup_errors)
        if remaining:
            self.report['cleanup_errors'].append(dict(remaining_running_processes=sorted(remaining)))

    def run(self):
        started = time.monotonic()
        try:
            self.setup()
            deadline = time.monotonic() + self.config['timeout_seconds']
            next_track = 0
            while self.child_status is None:
                need(time.monotonic() < deadline, 'original command outer deadline')
                if time.monotonic() >= next_track:
                    self.tree.track()
                    next_track = time.monotonic() + .25
                self.events()
                if self.child_status is not None:
                    break
                if select.select([self.listener], [], [], .01)[0]:
                    with self.listener.accept()[0] as connection:
                        self.handle(connection)
            self.events()
            need(self.child.returncode == 0, 'unchanged original command exits zero')
            need(self.sessions and all(s.closed and not s.attached and s.frame is None and s.active is None
                                       for s in self.sessions.values()), 'every original session complete and detached')
            need(not self.tree.running(), 'no remaining original command descendants')
            for path in list(self.bound):
                self.bind(Path(path))
            need(whole(self.config_path) == self.config_raw, 'whole original configuration unchanged')
            self.report.update(status='PASS_COMPLETE_ORIGINAL_RESOURCE_FAMILY_WRITE_OBSERVATION',
                               all_bound_inputs_unchanged=True)
        except BaseException:
            self.report.update(status='FAIL_PRESERVED', error=traceback.format_exc())
        finally:
            try:
                self.cleanup()
            except BaseException:
                self.report['cleanup_errors'].append(traceback.format_exc())
            for session in self.sessions.values():
                try:
                    if not session.closed:
                        session.report.update(status='FAIL_PRESERVED', execution_error=self.report.get('error'))
                        session.save()
                    session.close_files()
                    self.report['sessions'].append(dict(pid=session.pid, directory=str(session.directory),
                        report=pin(whole(session.directory / 'report.json'))))
                except BaseException:
                    self.report['cleanup_errors'].append(traceback.format_exc())
            if self.listener is not None:
                self.listener.close()
            self.rpc_file.flush()
            os.fsync(self.rpc_file.fileno())
            self.rpc_file.close()
            self.report.update(elapsed_seconds=time.monotonic() - started, rpc_count=self.rpc_count,
                rpc=pin(whole(self.output / 'rpc.jsonl')), bound_inputs=self.bound)
            if self.report['cleanup_errors'] or self.report['forced_cleanup']:
                self.report['status'] = 'FAIL_PRESERVED'
            self.save()
        print(json.dumps({key: self.report[key] for key in ('status', 'elapsed_seconds', 'original35_qualified', 'error')
                          if key in self.report}), flush=True)
        return 0 if self.report['status'] == 'PASS_COMPLETE_ORIGINAL_RESOURCE_FAMILY_WRITE_OBSERVATION' else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', type=Path, required=True)
    args = parser.parse_args()
    return Server(args.config).run()


if __name__ == '__main__':
    raise SystemExit(main())
