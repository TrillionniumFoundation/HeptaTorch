"""Observe an explicitly pinned, freshly launched HIA descendant's family word.

Linux x86-64 only. This observer never patches executable or data bytes. Its
debug-register writes install execution/data watchpoints in owned descendants.
An observation concerns these complete executions, not all possible programs.
"""
import argparse
import ctypes
import errno
import hashlib
import json
import os
from pathlib import Path
import platform
import signal
import struct
import time

# Hardware-only observation of an explicitly owned process tree.
TRACEME, PEEKDATA, PEEKUSER, POKEUSER, CONT = 0, 2, 3, 6, 7
GETREGS, SETREGS, GETSIGINFO, GETEVENTMSG = 12, 13, 0x4202, 0x4201
SEIZE, INTERRUPT, LISTEN = 0x4206, 0x4207, 0x4208
TRACEFORK, TRACEVFORK, TRACECLONE, TRACEEXEC, TRACEEXIT = 2, 4, 8, 16, 64
EXITKILL = 0x100000
OPTIONS = TRACEFORK | TRACEVFORK | TRACECLONE | TRACEEXEC | TRACEEXIT | EXITKILL
WALL = 0x40000000
U64 = (1 << 64) - 1
REG_NAMES = ('r15 r14 r13 r12 rbp rbx r11 r10 r9 r8 rax rcx rdx rsi rdi '
             'orig_rax rip cs eflags rsp ss fs_base gs_base ds es fs gs').split()


class Registers(ctypes.Structure):
    _fields_ = [(name, ctypes.c_ulonglong) for name in REG_NAMES]


def need(value, message):
    if not value:
        raise ValueError('family watchpoint: ' + message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def admitted_profiles(profile):
    rows = profile.get('profiles', [profile])
    if 'profiles' in profile:
        need(profile.get('schema') == 'heptatorch.family-watchpoint.profile-bundle.v1',
             'explicit immutable profile bundle')
    need(type(rows) is list and rows, 'at least one complete image profile')
    result = {}
    for row in rows:
        sha = row['native_sha256']
        need(len(sha) == 64 and bytes.fromhex(sha).hex() == sha and sha not in result,
             'unique complete executable SHA256 profiles')
        need(row['debug_register_offset'] == 848 and row['debug_word_bytes'] == 8,
             'independently compiled host USER layout')
        need(row['family_offset'] == 4088, 'the exact reserved eight-byte family word')
        need(type(row['native_bytes']) is int and row['native_bytes'] > 0,
             'whole native image byte count')
        need(type(row['entry_address']) is int and row['entry_address'] > 0,
             'actual linked entry address')
        need(len(bytes.fromhex(row['entry_prefix_hex'])) >= 16, 'complete bound entry prefix')
        result[sha] = row
    return result


class Trace:
    def __init__(self, profile, output):
        need(platform.machine() == 'x86_64' and platform.system() == 'Linux',
             'verified Linux x86-64 host')
        self.profile = profile
        self.profiles = admitted_profiles(profile)
        self.output = Path(output)
        self.output.mkdir(parents=True, exist_ok=False)
        (self.output / 'wire').mkdir()
        self.producer_path = Path(__file__).resolve()
        self.producer_bytes = self.producer_path.read_bytes()
        (self.output / 'producer.py').write_bytes(self.producer_bytes)
        (self.output / 'profile.json').write_text(json.dumps(profile, sort_keys=True, indent=2) + '\n')
        self.libc = ctypes.CDLL(None, use_errno=True)
        self.libc.ptrace.argtypes = [ctypes.c_uint, ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p]
        self.libc.ptrace.restype = ctypes.c_long
        self.live = {}
        self.records = []
        self.frames = []
        self.failures = []
        self.sequence = 0
        self.events = (self.output / 'events.jsonl').open('x', buffering=1)
        self.waits = (self.output / 'kernel-waits.jsonl').open('x', buffering=1)
        self.wait_sequence = 0
        self.wait_cursor = 0
        self.observer_identity = self.process_identity(os.getpid())

    def event(self, kind, pid, **data):
        self.sequence += 1
        self.events.write(json.dumps(dict(sequence=self.sequence, kind=kind, pid=pid, **data),
                                    sort_keys=True) + '\n')

    def request(self, request, pid, address=0, value=0):
        ctypes.set_errno(0)
        address = ctypes.c_void_p(address) if isinstance(address, int) else address
        value = ctypes.c_void_p(value) if isinstance(value, int) else value
        result = self.libc.ptrace(request, pid, address, value)
        error = ctypes.get_errno()
        if result == -1 and error:
            raise OSError(error, os.strerror(error), f'ptrace {request} pid {pid}')
        return result & U64

    def registers(self, pid):
        result = Registers()
        self.request(GETREGS, pid, 0, ctypes.byref(result))
        return result

    def debug_read(self, pid, index):
        return self.request(PEEKUSER, pid, 848 + 8 * index)

    def debug_write(self, pid, index, value):
        need(index in (0, 1, 2, 3, 6, 7), 'only defined hardware debug registers')
        self.request(POKEUSER, pid, 848 + 8 * index, value)

    def configure(self, pid, entry, address=0, returned=0):
        need(not address or address % 8 == 0, 'whole aligned family watchpoint')
        self.debug_write(pid, 7, 0)
        for i, value in enumerate((entry, address, returned, 0)):
            self.debug_write(pid, i, value)
        self.debug_write(pid, 6, 0)
        control = (1 if entry else 0) | (16 if returned else 0)
        if address:
            control |= 4 | (1 << 20) | (2 << 22)  # DR1: writes, length eight bytes.
        self.debug_write(pid, 7, control)
        observed = [self.debug_read(pid, i) for i in (0, 1, 2, 3, 7)]
        need(observed == [entry, address, returned, 0, control], 'exact debug-register readback')
        return observed

    @staticmethod
    def memory(pid, address, size):
        need(type(size) is int and 0 <= size <= (1 << 30) + (1 << 26), 'bounded complete memory read')
        if not size:
            return b''
        fd = os.open(f'/proc/{pid}/mem', os.O_RDONLY | os.O_CLOEXEC)
        try:
            pieces, offset = [], 0
            while offset < size:
                part = os.pread(fd, min(1024 * 1024, size - offset), address + offset)
                need(part, 'memory stream reaches its complete declared byte count')
                pieces.append(part)
                offset += len(part)
            return b''.join(pieces)
        finally:
            os.close(fd)

    def word(self, pid, address):
        return struct.unpack('<Q', self.memory(pid, address, 8))[0]

    @staticmethod
    def process_identity(pid):
        fields = Path(f'/proc/{pid}/stat').read_text().rsplit(')', 1)[1].split()
        return dict(pid=pid, start_ticks=int(fields[19]), parent_pid=int(fields[1]))

    def image(self, pid):
        path = Path(f'/proc/{pid}/exe')
        before = path.stat()
        raw = path.read_bytes()
        after = path.stat()
        need((before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns) ==
             (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns), 'stable whole executable')
        sha = digest(raw)
        row = self.live[pid]
        if row.get('matched'):
            self.failures.append(dict(pid=pid, reason='matched native image executed another image'))
        if row.get('active') is not None:
            self.failures.append(dict(pid=pid,reason='exec occurred before observed entry returned',
                                      active_frame=row['active']))
        row.update(image_sha256=sha, image_bytes=len(raw), matched=False, active=None)
        self.event('exec', pid, image_sha256=sha, image_bytes=len(raw), image_path=str(path.resolve()))
        if sha not in self.profiles:
            return
        profile = self.profiles[sha]
        need(len(raw) == profile['native_bytes'], 'whole matched executable byte count')
        need(raw[:7] == b'\x7fELF\x02\x01\x01' and struct.unpack_from('<HH', raw, 16) == (2, 62),
             'whole pinned ELF64 ET_EXEC EM_X86_64')
        entry = profile['entry_address']
        phoff = struct.unpack_from('<Q', raw, 32)[0]
        size, count = struct.unpack_from('<HH', raw, 54)
        need(size == 56, 'complete ELF64 program-header records')
        loads, executable_loads = [], []
        for i in range(count):
            kind, flags, offset, address, physical, file_size, memory_size, alignment = struct.unpack_from(
                '<IIQQQQQQ', raw, phoff + i * size)
            if kind == 1 and flags & 1:
                need(not flags & 2, 'executable LOADs are not writable')
                expected=raw[offset:offset+file_size]
                need(len(expected)==file_size and self.memory(pid,address,file_size)==expected,
                     'every byte of every complete executable LOAD matches the fixed file')
                executable_loads.append(dict(address=address,file_offset=offset,bytes=file_size,
                                             sha256=digest(expected),flags=flags))
                if address <= entry < address + file_size:
                    loads.append((offset, address, file_size))
        need(len(loads) == 1, 'entry is inside exactly one pinned executable LOAD')
        offset, address, file_size = loads[0]
        prefix = bytes.fromhex(profile['entry_prefix_hex'])
        need(len(prefix) >= 16 and raw[offset + entry - address:offset + entry - address + len(prefix)] == prefix,
             'source-bound entire entry prefix in the fixed ELF')
        need(self.memory(pid, entry, len(prefix)) == prefix, 'actual executable memory is unchanged')
        need(len(list(Path(f'/proc/{pid}/task').iterdir())) == 1, 'single-threaded native entry owner')
        row.update(matched=True, entry=entry, frame_count=0, write_count=0,
                   profile_sha256=digest(json.dumps(profile, sort_keys=True).encode()),
                   executable_loads=executable_loads,executable_loads_verified_at_exec=True)
        observed = self.configure(pid, entry)
        self.event('matched-image', pid, registers=observed, entry=entry,
                   image_sha256=sha, image_bytes=len(raw), executable_loads=executable_loads,
                   profile_sha256=row['profile_sha256'], executable_loads_verified_at_exec=True,
                   **{k:v for k,v in self.process_identity(pid).items() if k != 'pid'})

    def start_frame(self, pid, regs):
        row = self.live[pid]
        need(row['active'] is None, 'no nested unobserved native entry')
        need(regs.rip == row['entry'], 'actual entry execution address')
        packed = self.memory(pid, regs.rdi, 64)
        args = struct.unpack('<8Q', packed)
        wire, wire_length, reply, reply_length, state, length, scratch, scratch_length = args
        need(length >= 4096, 'the declared original family-state domain')
        need(wire_length <= 1048576 and reply_length <= 1048576, 'original complete frame/reply capacity')
        family = self.word(pid, state + 4088)
        returned = self.word(pid, regs.rsp)
        profile = self.profiles[row['image_sha256']]
        if 'expected_return_address' in profile:
            need(returned==profile['expected_return_address'], 'whole-linked actual owners call site')
        need(returned != row['entry'], 'distinct original entry and return boundaries')
        row['frame_count'] += 1
        wire_bytes = self.memory(pid, wire, wire_length)
        wire_sha = digest(wire_bytes)
        wire_path = 'wire/' + wire_sha + '.bin'
        capsule = self.output / wire_path
        if capsule.exists():
            need(capsule.read_bytes() == wire_bytes, 'complete identical content-addressed wire')
        else:
            capsule.write_bytes(wire_bytes)
        frame = dict(pid=pid, process_start_ticks=row['start_ticks'], frame=row['frame_count'],
            args=list(args), packed_arguments_address=regs.rdi, return_values_address=regs.rsi,
            stack_pointer=regs.rsp, return_address=returned, initial_family=family,
            wire_sha256=wire_sha, wire_bytes=wire_length, wire_path=wire_path,
            image_sha256=row['image_sha256'],
            owner_before_sha256=digest(self.memory(pid, state, length)), writes=[], violations=[])
        if family not in (0, 217, 220):
            frame['violations'].append(dict(reason='outside original family domain', value=family))
        row['active'] = frame
        observed = self.configure(pid, row['entry'], state + 4088, returned)
        self.event('frame-enter', pid, registers=observed, **{k:v for k,v in frame.items() if k != 'pid'})

    def wrote(self, pid, regs):
        row = self.live[pid]
        frame = row['active']
        need(frame is not None, 'data event belongs to an entered active frame')
        value = self.word(pid, frame['args'][4] + 4088)
        item = dict(instruction_after=regs.rip, value=value, unchanged=value == frame['initial_family'])
        frame['writes'].append(item)
        row['write_count'] += 1
        if not item['unchanged']:
            frame['violations'].append(dict(reason='observed intermediate family change', **item))
        self.event('family-write', pid, frame=frame['frame'], **item)

    def end_frame(self, pid, regs):
        row = self.live[pid]
        frame = row['active']
        need(frame is not None and regs.rip == frame['return_address'], 'complete original entry return')
        need(regs.rsp == frame['stack_pointer'] + 8, 'original native return-stack boundary')
        wire, wire_length, reply, reply_length, state, length, scratch, scratch_length = frame['args']
        final = self.word(pid, state + 4088)
        if final != frame['initial_family']:
            frame['violations'].append(dict(reason='returned family change', value=final))
        reply_bytes = self.memory(pid, reply, reply_length)
        result_bytes = self.memory(pid, frame['return_values_address'], 8)
        frame.update(final_family=final, owner_after_sha256=digest(self.memory(pid, state, length)),
                     reply_capacity_sha256=digest(reply_bytes),
                     reply_header_hex=reply_bytes[:32].hex(),
                     reply_header_status=struct.unpack_from('<Q', reply_bytes, 24)[0] if reply_length >= 32 else None,
                     return_packet_hex=result_bytes.hex(), return_packet_word=struct.unpack('<Q', result_bytes)[0],
                     returned=True, source_domain_family_preserved=not frame['violations'])
        self.frames.append(frame)
        row['active'] = None
        observed = self.configure(pid, row['entry'])
        self.event('frame-return', pid, registers=observed,
                   **{k:v for k,v in frame.items() if k != 'pid'})

    def hardware(self, pid):
        row = self.live[pid]
        info = (ctypes.c_byte * 128)()
        self.request(GETSIGINFO, pid, 0, ctypes.byref(info))
        signum, error, code = struct.unpack_from('iii', bytes(info))
        debug = self.debug_read(pid, 6)
        if code != 4:
            return False
        need(row.get('matched') and debug & 7 and not debug & 8, 'owned admitted hardware event')
        regs = self.registers(pid)
        if debug & 1:
            self.start_frame(pid, regs)
        if debug & 2:
            self.wrote(pid, regs)
        if debug & 4:
            self.end_frame(pid, regs)
        self.debug_write(pid, 6, 0)
        return True

    def record_wait(self, pid, status, selected_pid):
        need(pid == selected_pid and pid in self.live,
             'waitpid returned exactly one registered owned PID')
        self.wait_sequence += 1
        self.waits.write(json.dumps(dict(sequence=self.wait_sequence, pid=pid,
            status=status, selected_pid=selected_pid,
            identity={k:self.live[pid][k] for k in ('pid','start_ticks','parent_pid')},
            next_event_sequence=self.sequence + 1), sort_keys=True) + '\n')
        return pid, status

    def wait_registered(self):
        # A newly traced child's initial stop may be available before its parent's
        # fork event is consumed. Do not consume that child's status until the
        # parent's authenticated GETEVENTMSG has registered the birth.
        need(self.live, 'at least one registered process to wait for')
        while True:
            pids = tuple(self.live)
            start = self.wait_cursor % len(pids)
            for step in range(len(pids)):
                index = (start + step) % len(pids)
                selected = pids[index]
                pid, status = os.waitpid(selected, WALL | os.WNOHANG)
                need(pid in (0, selected), 'named wait never consumes an unregistered PID')
                if pid:
                    self.wait_cursor = index + 1
                    return self.record_wait(pid, status, selected)
            time.sleep(0.0001)

    def verify_kernel_drained(self):
        need(not self.live, 'every registered descendant already reached terminal state')
        try:
            pid, status = os.waitpid(-1, WALL | os.WNOHANG)
        except ChildProcessError as error:
            need(error.errno == errno.ECHILD, 'kernel confirms no remaining owned waitable child')
            self.kernel_drain = 'ECHILD'
            return
        raise ValueError('family watchpoint: unaccounted kernel child at terminal drain: ' +
                         json.dumps(dict(pid=pid, status=status), sort_keys=True))

    def failure_snapshot(self, error):
        if not self.events.closed:
            self.events.flush()
        if not self.waits.closed:
            self.waits.flush()
        value = dict(schema='heptatorch.family-watchpoint.failure-snapshot.v1',
            status='FAIL_NO_QUALIFICATION', error_type=type(error).__name__, error=str(error),
            observer_identity=self.observer_identity, registered_live=self.live,
            complete_processes=self.records, complete_frames=self.frames, failures=self.failures,
            event_count=self.sequence, kernel_wait_count=self.wait_sequence,
            event_stream_sha256=digest((self.output/'events.jsonl').read_bytes()),
            kernel_wait_stream_sha256=digest((self.output/'kernel-waits.jsonl').read_bytes()),
            full_pytorch_rewrite_complete=False)
        (self.output/'failure.json').write_text(json.dumps(value,indent=2,sort_keys=True)+'\n')

    def run(self, argv, cwd=None):
        ready_read, ready_write = os.pipe2(os.O_CLOEXEC)
        pid = os.fork()
        if pid == 0:
            os.close(ready_write)
            try:
                need(os.read(ready_read, 1) == b'G', 'parent tracing handshake')
                os.close(ready_read)
                if cwd:
                    os.chdir(cwd)
                os.execvpe(argv[0], argv, dict(os.environ))
            except BaseException:
                os._exit(125)
        os.close(ready_read)
        self.root_pid = pid
        self.live[pid] = dict(self.process_identity(pid), matched=False, active=None)
        self.root_identity = self.process_identity(pid)
        self.request(SEIZE, pid, 0, OPTIONS)
        self.request(INTERRUPT, pid)
        waited, status = os.waitpid(pid, WALL)
        need(waited == pid and os.WIFSTOPPED(status) and status >> 16 == 128,
             'only the newly spawned child initial interrupt')
        self.record_wait(waited, status, pid)
        self.event('root-created', pid, identity=self.root_identity, argv=list(argv), cwd=cwd)
        os.write(ready_write, b'G')
        os.close(ready_write)
        self.request(CONT, pid)
        root_exit = None
        while self.live:
            pid, status = self.wait_registered()
            need(pid in self.live, 'every traced PID descends from this launch')
            row = self.live[pid]
            if os.WIFEXITED(status) or os.WIFSIGNALED(status):
                code = os.WEXITSTATUS(status) if os.WIFEXITED(status) else -os.WTERMSIG(status)
                row['exit_code'] = code
                if row.get('active') is not None:
                    self.failures.append(dict(pid=pid, reason='entry terminated without original return',
                                              active_frame=row['active']))
                self.records.append(row)
                del self.live[pid]
                self.event('exit', pid, exit_code=code)
                if pid == self.root_pid:
                    root_exit = code
                continue
            need(os.WIFSTOPPED(status), 'complete ptrace stop state')
            sig, event = os.WSTOPSIG(status), status >> 16
            if event in (1, 2, 3):
                child = ctypes.c_ulonglong()
                self.request(GETEVENTMSG, pid, 0, ctypes.byref(child))
                child = child.value
                need(child not in self.live and all(r['pid'] != child for r in self.records),
                     'new fork event introduces one fresh descendant identity')
                self.live[child] = dict(self.process_identity(child), matched=False, active=None, newborn=True)
                if row.get('matched'):
                    self.failures.append(dict(pid=pid, reason='native target created a concurrent descendant', child=child))
                self.event('fork', pid, child=child, event=event,
                           child_identity=self.process_identity(child))
                self.request(CONT, pid)
            elif event == 4:
                self.image(pid)
                self.request(CONT, pid)
            elif event == 6:
                if row.get('matched'):
                    for load in row['executable_loads']:
                        observed=self.memory(pid,load['address'],load['bytes'])
                        need(digest(observed)==load['sha256'], 'all executable bytes unchanged at exit')
                    need(digest(Path(f'/proc/{pid}/exe').read_bytes())==row['image_sha256'],
                         'whole pinned ELF unchanged at process exit')
                    row['executable_loads_verified_at_exit']=True
                self.event('exit-stop', pid, matched=bool(row.get('matched')),
                           executable_loads_verified_at_exit=bool(row.get('executable_loads_verified_at_exit')))
                self.request(CONT, pid)
            elif event == 128:
                if row.pop('newborn', False):
                    self.configure(pid, 0)
                    self.event('inherited-stop', pid, signal=sig)
                    self.request(CONT, pid)
                elif sig in (signal.SIGSTOP, signal.SIGTSTP, signal.SIGTTIN, signal.SIGTTOU):
                    self.event('group-stop', pid, signal=sig)
                    self.request(LISTEN, pid)
                else:
                    self.event('inherited-or-interrupt-stop', pid, signal=sig)
                    self.request(CONT, pid)
            elif sig == signal.SIGTRAP and self.hardware(pid):
                self.request(CONT, pid)
            else:
                self.event('forward-signal', pid, signal=sig)
                self.request(CONT, pid, 0, sig)
        self.verify_kernel_drained()
        self.events.close()
        self.waits.close()
        matched=[r for r in self.records if r.get('matched')]
        need(sum(r['frame_count']for r in matched)==len(self.frames)+sum(
             bool(r.get('active')) for r in matched),'no omitted frame entry or original return')
        need(all(r.get('executable_loads_verified_at_exit') for r in matched),
             'every exact matched process reached a verified native exit stop')
        qualified = (root_exit == 0 and bool(self.frames) and not self.failures and
                     all(f['source_domain_family_preserved'] for f in self.frames))
        need(self.producer_path.read_bytes() == self.producer_bytes,
             'complete observer source unchanged for the entire execution')
        result = dict(schema='heptatorch.original-family-word.complete-hardware-observation.v2',
            status='PASS_COMPLETE_OBSERVED_FAMILY_DOMAIN' if qualified else 'OPEN_OR_OBSERVED_FAMILY_VIOLATION',
            profile=self.profile, argv=list(argv), cwd=cwd, root_exit_code=root_exit,
            root_identity=self.root_identity,
            observer_source_sha256=digest(self.producer_bytes), observer_source_bytes=len(self.producer_bytes),
            observer_source_unchanged=True, observer_source_path=str(self.producer_path),
            source_domain_family_preserved=qualified, complete_frames=len(self.frames),
            complete_hardware_write_events=sum(len(f['writes']) for f in self.frames),
            processes=self.records, frames=self.frames, failures=self.failures,
            event_stream_sha256=digest((self.output/'events.jsonl').read_bytes()),
            complete_event_count=self.sequence,
            observer_identity=self.observer_identity,
            wait_collection='registered-pids-fair-wnohang-v1',
            kernel_wait_count=self.wait_sequence, kernel_terminal_drain=self.kernel_drain,
            kernel_wait_stream_sha256=digest((self.output/'kernel-waits.jsonl').read_bytes()),
            executable_or_data_bytes_modified=False, original_signal_and_exit_status_forwarding=True,
            universal_source_noninterference_proved=False, full_pytorch_rewrite_complete=False)
        (self.output/'report.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
        return result


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--profile',required=True)
    parser.add_argument('--output',required=True)
    parser.add_argument('--cwd')
    parser.add_argument('command',nargs=argparse.REMAINDER)
    args=parser.parse_args()
    command=args.command[1:] if args.command and args.command[0]=='--' else args.command
    need(command,'an explicit owned root command')
    trace=Trace(json.loads(Path(args.profile).read_bytes()),args.output)
    try:
        result=trace.run(command,args.cwd)
    except BaseException as error:
        trace.failure_snapshot(error)
        raise
    print(json.dumps({k:result[k]for k in ['status','root_exit_code','complete_frames',
          'complete_hardware_write_events','source_domain_family_preserved']}),flush=True)
    code=result['root_exit_code']
    if code<0:
        wanted=-code
        if wanted not in (signal.SIGKILL,signal.SIGSTOP):
            signal.signal(wanted,signal.SIG_DFL)
        signal.pthread_sigmask(signal.SIG_UNBLOCK,{wanted})
        os.kill(os.getpid(),wanted)
        raise SystemExit(128+wanted)
    raise SystemExit(code)


if __name__=='__main__':
    main()
