#!/usr/bin/env python3
"""Test hardware watchpoints only on this process's newly forked grandchild.

This capability probe does not execute HeptaTorch or change security settings.
It accepts no existing PID. Permission failure remains an explicit non-pass.
"""
import argparse
import ctypes
import errno
import hashlib
import json
import os
from pathlib import Path
import platform
import select
import signal
import struct
import sys
import time
import traceback

SEIZE, INTERRUPT, CONT, DETACH = 0x4206, 0x4207, 7, 17
PEEKDATA, PEEKUSER, POKEUSER, GETREGS, GETSIGINFO = 2, 3, 6, 12, 0x4202
DEBUG_OFFSET, DEBUG_STRIDE, WAIT_ALL = 848, 8, 0x40000000
WRITE_EIGHT_SLOT1 = 4 | (9 << 20)
MASK64 = (1 << 64) - 1


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def process(pid):
    fields = (Path('/proc') / str(pid) / 'stat').read_text().rsplit(')', 1)[1].split()
    return dict(pid=pid, ppid=int(fields[1]), start_ticks=int(fields[19]))


def receive(fd, limit, timeout=8):
    need(select.select([fd], [], [], timeout)[0] == [fd], 'bounded child message')
    raw = os.read(fd, limit + 1)
    need(0 < len(raw) <= limit, 'bounded complete child message')
    return raw


def wait(pid, timeout=8):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        found, status = os.waitpid(pid, os.WNOHANG | WAIT_ALL)
        if found:
            return status
        time.sleep(.001)
    raise TimeoutError('owned process did not produce a terminal or trace event')


class Trace:
    def __init__(self, target):
        self.pid, self.target, self.calls = target['pid'], target, []
        self.library = ctypes.CDLL(None, use_errno=True)
        self.library.ptrace.argtypes = [ctypes.c_ulong, ctypes.c_ulong,
                                       ctypes.c_void_p, ctypes.c_void_p]
        self.library.ptrace.restype = ctypes.c_long

    def call(self, request, address=0, data=0):
        need(process(self.pid) == self.target, 'same newly created target incarnation')
        ctypes.set_errno(0)
        value = self.library.ptrace(request, self.pid, address, data)
        error = ctypes.get_errno()
        self.calls.append(dict(request=request, address=address, data=data,
                               result=value, errno=error))
        if value == -1 and error:
            raise OSError(error, 'ptrace request ' + str(request))
        return value & MASK64

    def debug(self, number):
        return self.call(PEEKUSER, DEBUG_OFFSET + DEBUG_STRIDE * number)

    def set_debug(self, number, value):
        self.call(POKEUSER, DEBUG_OFFSET + DEBUG_STRIDE * number, value)

    def buffer(self, request, size):
        value = ctypes.create_string_buffer(size)
        self.call(request, 0, ctypes.addressof(value))
        return value.raw


def original_parent(target_word, ids_r, ids_w, trigger_r, trigger_w, result_r, result_w):
    """Keep the ordinary parent waitpid(WNOHANG) semantics under observation."""
    try:
        os.close(ids_r); os.close(trigger_w); os.close(result_r)
        target_pid = os.fork()
        if target_pid == 0:
            os.close(ids_w); os.close(result_w)
            need(os.read(trigger_r, 1) == b'G', 'one explicit observation start')
            os.close(trigger_r)
            target_word.value = 217
            target_word.value = 0
            os._exit(0)
        os.close(trigger_r)
        os.write(ids_w, (str(target_pid) + '\n').encode())
        os.close(ids_w)
        observed = []
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline:
            found, status = os.waitpid(target_pid, os.WNOHANG)
            if found:
                observed.append(status)
                if os.WIFEXITED(status) or os.WIFSIGNALED(status):
                    break
            time.sleep(.001)
        else:
            raise TimeoutError('original parent did not observe its own child exit')
        value = dict(pid=os.getpid(), child_pid=target_pid, statuses=observed,
            normal_wait_flags=os.WNOHANG, exit_code=os.waitstatus_to_exitcode(observed[-1]))
        raw = (json.dumps(value, sort_keys=True) + '\n').encode()
        need(os.write(result_w, raw) == len(raw), 'complete parent result')
        os.close(result_w)
        os._exit(0)
    except BaseException:
        os._exit(90)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and not sys.flags.optimize, 'isolated assertion-enabled interpreter')
    need(platform.machine() == 'x86_64' and sys.platform == 'linux'
         and ctypes.sizeof(ctypes.c_void_p) == ctypes.sizeof(ctypes.c_long) == 8,
         'explicit Linux x86_64 user/debug-register ABI')
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    report = dict(schema='heptatorch.ancestor-family-watchpoint-probe.r152.v1',
        status='FAIL_PRESERVED', source=pin(Path(__file__).read_bytes()),
        own_new_processes_only=True, permission_changes=False,
        native_heptatorch_executed=False, original35_qualified=False,
        family_source_proof_complete=False, events=[], cleanup_errors=[])
    target_word = ctypes.c_uint64(0)
    address = ctypes.addressof(target_word)
    need(address % 8 == 0, 'aligned complete eight-byte observation')
    ids_r, ids_w = os.pipe()
    trigger_r, trigger_w = os.pipe()
    result_r, result_w = os.pipe()
    parent_pid = target_pid = parent_identity = target_identity = trace = None
    attached = parent_reaped = False
    started = time.monotonic()
    try:
        parent_pid = os.fork()
        if parent_pid == 0:
            original_parent(target_word, ids_r, ids_w, trigger_r, trigger_w, result_r, result_w)
        os.close(ids_w); os.close(trigger_r); os.close(result_w)
        parent_identity = process(parent_pid)
        need(parent_identity['ppid'] == os.getpid(), 'new direct child parent')
        target_pid = int(receive(ids_r, 64))
        os.close(ids_r); ids_r = -1
        target_identity = process(target_pid)
        need(target_identity['ppid'] == parent_pid, 'new grandchild is the only trace target')
        report.update(parent=parent_identity, target=target_identity, target_word_address=address,
                      target_initial_value=0)
        trace = Trace(target_identity)
        try:
            trace.call(SEIZE)
            attached = True
        except OSError as error:
            if error.errno not in (errno.EPERM, errno.EACCES, errno.ENOSYS):
                raise
            report.update(status='UNSUPPORTED_NO_PERMISSION_CHANGE',
                          attach_error=dict(errno=error.errno, message=str(error)))
        if attached:
            trace.call(INTERRUPT)
            status = wait(target_pid)
            need(os.WIFSTOPPED(status) and os.WSTOPSIG(status) == signal.SIGTRAP
                 and status >> 16 == 128, 'exact requested PTRACE_EVENT_STOP')
            original = {number: trace.debug(number) for number in (0, 1, 2, 3, 6, 7)}
            report.update(initial_stop_status=status, initial_debug_registers=original)
            need(original[7] & 255 == 0, 'no preexisting hardware breakpoint is replaced')
            need(trace.call(PEEKDATA, address) == 0, 'actual initial eight-byte value')
            trace.set_debug(7, 0)
            trace.set_debug(1, address)
            trace.set_debug(6, 0)
            trace.set_debug(7, WRITE_EIGHT_SLOT1)
            need(trace.debug(1) == address and trace.debug(7) == WRITE_EIGHT_SLOT1,
                 'complete requested watchpoint register readback')
            trace.call(CONT)
        need(os.write(trigger_w, b'G') == 1, 'one complete child start byte')
        os.close(trigger_w); trigger_w = -1
        if attached:
            for expected in (217, 0):
                status = wait(target_pid)
                need(os.WIFSTOPPED(status) and os.WSTOPSIG(status) == signal.SIGTRAP
                     and status >> 16 == 0, 'hardware breakpoint stop only')
                siginfo = trace.buffer(GETSIGINFO, 128)
                need(struct.unpack_from('<iii', siginfo) == (signal.SIGTRAP, 0, 4),
                     'TRAP_HWBKPT signal identity')
                dr6 = trace.debug(6)
                need(dr6 & 15 == 2 and dr6 & (7 << 13) == 0,
                     'exact data slot with no single-step or other debug cause')
                value = trace.call(PEEKDATA, address)
                regs = trace.buffer(GETREGS, 216)
                report['events'].append(dict(status=status, dr6=dr6, value=value,
                    registers_hex=regs.hex(), siginfo_hex=siginfo.hex()))
                need(value == expected, 'each actual transient value observed in order')
                trace.set_debug(6, 0)
                if expected == 217:
                    trace.call(CONT)
            trace.set_debug(7, 0)
            for number in (0, 1, 2, 3, 6, 7):
                trace.set_debug(number, original[number])
            trace.call(DETACH)
            attached = False
        parent_raw = receive(result_r, 4096)
        parent = json.loads(parent_raw)
        status = wait(parent_pid)
        parent_reaped = True
        need(os.WIFEXITED(status) and os.WEXITSTATUS(status) == 0, 'original parent exits normally')
        need(parent['pid'] == parent_pid and parent['child_pid'] == target_pid
             and parent['statuses'] == [0] and parent['exit_code'] == 0,
             'original parent WNOHANG observes only child exit0')
        report.update(original_parent=parent, original_parent_full_output=pin(parent_raw),
                      parent_exit_code=0, all_children_exited=True,
                      final_value_observed=bool(report['events']))
        (output / 'parent.json').write_bytes(parent_raw)
        if report['status'] != 'UNSUPPORTED_NO_PERMISSION_CHANGE':
            need([event['value'] for event in report['events']] == [217, 0],
                 'transient write and restoration both observed')
            report['final_value'] = 0
            report['status'] = 'PASS_NEW_CHILD_ANCESTOR_EIGHT_BYTE_WATCHPOINT'
    except BaseException:
        report.update(status='FAIL_PRESERVED', error=traceback.format_exc())
    finally:
        if not parent_reaped:
            for observed in (target_identity, parent_identity):
                if observed is None:
                    continue
                descriptor = None
                try:
                    descriptor = os.pidfd_open(observed['pid'])
                    need(process(observed['pid']) == observed, 'same owned cleanup incarnation')
                    signal.pidfd_send_signal(descriptor, signal.SIGKILL)
                    report.setdefault('forced_owned_cleanup', []).append(observed)
                except (FileNotFoundError, ProcessLookupError, ChildProcessError):
                    pass
                except BaseException as error:
                    report['cleanup_errors'].append(repr(error))
                finally:
                    if descriptor is not None:
                        os.close(descriptor)
            for pid in (target_pid, parent_pid):
                if pid is not None:
                    try:
                        wait(pid, 2)
                    except ChildProcessError:
                        pass
                    except BaseException as error:
                        report['cleanup_errors'].append(repr(error))
        for descriptor in (ids_r, trigger_w, result_r):
            if descriptor != -1:
                try:
                    os.close(descriptor)
                except OSError:
                    pass
        report.update(elapsed_seconds=time.monotonic() - started,
                      ptrace_calls=[] if trace is None else trace.calls)
        raw = (json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()
        (output / 'report.json').write_bytes(raw)
    print(json.dumps(dict(status=report['status'], report=pin(raw),
                         native_heptatorch_executed=False), sort_keys=True), flush=True)
    return 0 if report['status'] == 'PASS_NEW_CHILD_ANCESTOR_EIGHT_BYTE_WATCHPOINT' else 2


if __name__ == '__main__':
    raise SystemExit(main())
