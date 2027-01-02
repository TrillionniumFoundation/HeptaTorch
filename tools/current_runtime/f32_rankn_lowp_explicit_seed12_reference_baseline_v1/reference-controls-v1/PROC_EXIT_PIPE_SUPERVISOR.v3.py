#!/usr/bin/env python3
"""One bounded native SGD20 cohort; true pipe EOF and all owned descendants, no retry."""
import argparse
import ctypes
import hashlib
import json
import os
from pathlib import Path
import resource
import selectors
import signal
import subprocess
import sys
import time
import traceback

LIMITS = dict(CPU_seconds=90, alarm_seconds=120, outer_seconds=150,
              AS_bytes=2147483648, nice=19, aggregate_cgroup_enforced=False)

def need(value, message):
    if not value:
        raise AssertionError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False)+'\n').encode()

def put(path, raw):
    with path.open('xb') as stream:
        need(stream.write(raw) == len(raw), 'complete create-only result write')
        stream.flush()
    need(path.read_bytes() == raw, 'whole result readback')

def identity(pid):
    try:
        raw = Path('/proc', str(pid), 'stat').read_text()
    except (FileNotFoundError, ProcessLookupError):
        return None
    end = raw.rfind(')')
    words = raw[end+2:].split()
    need(end >= 0 and len(words) > 19, 'complete process identity')
    return dict(pid=pid, ppid=int(words[1]), pgrp=int(words[2]),
                session=int(words[3]), start_ticks=int(words[19]), state=words[0], raw=raw)

def direct_children(pid):
    before = identity(pid)
    if before is None:
        raise FileNotFoundError('observed parent PID exited')
    # Kernels may omit task/children; fully read every numeric /proc stat instead.
    entries = sorted(int(p.name) for p in Path('/proc').iterdir() if p.name.isdigit())
    need(len(entries) == len(set(entries)), 'complete unique process inventory')
    rows = [identity(candidate) for candidate in entries]
    after = identity(pid)
    if after is None:
        raise FileNotFoundError('observed parent PID exited during full inventory')
    need(before['start_ticks'] == after['start_ticks'], 'same parent incarnation across inventory')
    need(pid in entries, 'complete visible parent/process inventory')
    return sorted(row['pid'] for row in rows if row is not None and row['ppid'] == pid)

def descendants():
    pending, found = [os.getpid()], {}
    while pending:
        parent = pending.pop()
        try:
            current = direct_children(parent)
        except FileNotFoundError:
            need(parent != os.getpid(), 'own children interface must remain readable')
            continue
        for pid in current:
            row = identity(pid)
            if row is not None and pid not in found:
                found[pid] = row
                pending.append(pid)
    return found

def subreaper():
    libc = ctypes.CDLL(None, use_errno=True)
    need(libc.prctl(36, 1, 0, 0, 0) == 0, 'actual Linux child-subreaper enable')
    observed = ctypes.c_int()
    need(libc.prctl(37, ctypes.byref(observed), 0, 0, 0) == 0 and observed.value == 1,
         'actual Linux child-subreaper readback')
    return True

def same_process(now, old):
    return now is not None and now['pid'] == old['pid'] and now['start_ticks'] == old['start_ticks']

def supervise(argv, directory, *, outer_seconds=150, CPU_seconds=90):
    """The test harness may shorten synthetic fixture deadlines; main fixes 150/90."""
    need(outer_seconds > 0 and CPU_seconds > 0, 'positive process protocol bounds')
    need(direct_children(os.getpid()) == [], 'isolated supervisor has no prior children')
    started = time.monotonic()
    deadline = started + outer_seconds
    cleanup_deadline = None
    initial_usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    row = dict(argv=argv, retry_count=0, started=False, timed_out=False,
               stdout_EOF=False, stderr_EOF=False, native_or_model_fixture=False,
               subreaper_verified=subreaper(), owned_processes={}, cleanup=[], adopted_waits=[],
               original_outer_seconds=outer_seconds, CPU_seconds=CPU_seconds)
    process = None
    streams = {}
    errors = []
    selector = selectors.DefaultSelector()

    def begin_cleanup(reason):
        nonlocal cleanup_deadline
        if cleanup_deadline is None:
            cleanup_deadline = min(deadline + 5, time.monotonic() + 5)
            row['cleanup_reason'] = reason
            row['cleanup_deadline_monotonic'] = cleanup_deadline

    def observe_and_kill(kill=False):
        actual = descendants()
        for pid, observed in actual.items():
            key = '%d:%d' % (pid, observed['start_ticks'])
            row['owned_processes'].setdefault(key, observed)
            if kill:
                now = identity(pid)
                if same_process(now, observed):
                    try:
                        os.kill(pid, signal.SIGKILL)
                        row['cleanup'].append(dict(pid=pid, start_ticks=now['start_ticks'],
                                                   signal='SIGKILL', owned_descendant=True))
                    except ProcessLookupError:
                        pass
        return actual

    def reap_adopted():
        if process is None or process.poll() is None:
            return
        while True:
            try:
                pid, status, usage = os.wait4(-1, os.WNOHANG)
            except ChildProcessError:
                return
            if not pid:
                return
            row['adopted_waits'].append(dict(pid=pid, wait_status=status,
                 CPU_seconds=usage.ru_utime+usage.ru_stime, maxrss_KiB=usage.ru_maxrss))

    try:
        for role in ('stdout', 'stderr'):
            streams[role] = (directory / (role + '.original.log')).open('xb')
        process = subprocess.Popen(argv, cwd=directory, stdin=subprocess.DEVNULL,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   start_new_session=True, close_fds=True)
        row.update(started=True, pid=process.pid, pgid=os.getpgid(process.pid))
        for role, pipe in (('stdout', process.stdout), ('stderr', process.stderr)):
            os.set_blocking(pipe.fileno(), False)
            selector.register(pipe, selectors.EVENT_READ, role)
        while True:
            now = time.monotonic()
            if cleanup_deadline is None and now >= deadline:
                row['timed_out'] = True
                begin_cleanup('original outer wall deadline')
            status = process.poll()
            actual = observe_and_kill(cleanup_deadline is not None)
            if status is not None:
                reap_adopted()
                actual = observe_and_kill(cleanup_deadline is not None)
                if status != 0 and cleanup_deadline is None:
                    begin_cleanup('worker nonzero exit')
                if actual and cleanup_deadline is None:
                    begin_cleanup('worker exited with remaining descendants')
            if status is not None and not selector.get_map() and not actual:
                break
            if cleanup_deadline is not None and now >= cleanup_deadline:
                row['cleanup_incomplete'] = True
                break
            stop = cleanup_deadline if cleanup_deadline is not None else deadline
            events = selector.select(max(0, min(0.05, stop-time.monotonic())))
            for key, _ in events:
                try:
                    raw = os.read(key.fd, 65536)
                except BlockingIOError:
                    continue
                if raw:
                    need(streams[key.data].write(raw) == len(raw), 'full original pipe write')
                else:
                    row[key.data + '_EOF'] = True
                    selector.unregister(key.fileobj)
                    key.fileobj.close()
        row['exit_code'] = process.poll()
    except BaseException as error:
        errors.append(dict(type=type(error).__name__, message=str(error),
                           traceback=traceback.format_exc()))
        begin_cleanup('supervisor exception')
    finally:
        if process is not None and (process.poll() is None or descendants() or selector.get_map()):
            begin_cleanup('final cleanup for unfinished worker or pipes')
            while time.monotonic() < cleanup_deadline:
                observe_and_kill(True)
                process.poll()
                reap_adopted()
                for key, _ in selector.select(min(0.02, max(0, cleanup_deadline-time.monotonic()))):
                    try:
                        raw = os.read(key.fd, 65536)
                    except BlockingIOError:
                        continue
                    if raw:
                        need(streams[key.data].write(raw) == len(raw), 'complete failure stream drain')
                    else:
                        row[key.data + '_EOF'] = True
                        selector.unregister(key.fileobj)
                        key.fileobj.close()
                if process.poll() is not None and not descendants() and not selector.get_map():
                    break
        if process is not None:
            row['exit_code'] = process.poll()
            row['child_reaped'] = process.returncode is not None
            try:
                os.killpg(process.pid, 0)
            except ProcessLookupError:
                row['process_group_gone'] = True
            else:
                row['process_group_gone'] = False
        row['remaining_owned_descendants'] = descendants()
        row['all_owned_process_identities_gone'] = all(
            not same_process(identity(v['pid']), v) for v in row['owned_processes'].values())
        row['cleanup_complete'] = (not row['remaining_owned_descendants']
                                  and row['all_owned_process_identities_gone']
                                  and row.get('child_reaped') is True
                                  and row.get('process_group_gone') is True
                                  and row['stdout_EOF'] and row['stderr_EOF'])
        for key in list(selector.get_map().values()):
            selector.unregister(key.fileobj)
            key.fileobj.close()
        selector.close()
        for stream in streams.values():
            stream.flush()
            stream.close()
        final_usage = resource.getrusage(resource.RUSAGE_CHILDREN)
        row['actual_child_CPU_seconds'] = (final_usage.ru_utime + final_usage.ru_stime
                                          - initial_usage.ru_utime - initial_usage.ru_stime)
        row['actual_child_CPU_within_original_bound'] = row['actual_child_CPU_seconds'] <= CPU_seconds
        for role in ('stdout', 'stderr'):
            path = directory / (role + '.original.log')
            if path.exists():
                row[role + '.original.log'] = pin(path.read_bytes())
        row['elapsed_seconds'] = time.monotonic()-started
        row['supervisor_errors'] = errors
        row['protocol_pass'] = (
            row.get('exit_code') == 0 and row['cleanup_complete'] and
            not row['timed_out'] and not errors and cleanup_deadline is None
            and row['actual_child_CPU_within_original_bound']
            and row['elapsed_seconds'] <= outer_seconds)
    return row

def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument('--request', type=Path, required=True)
    ap.add_argument('--request-sha256', required=True)
    ap.add_argument('--directory', type=Path, required=True)
    a = ap.parse_args()
    raw = a.request.read_bytes()
    need(pin(raw)['sha256'] == a.request_sha256, 'complete explicitly fixed request')
    request = json.loads(raw)
    need(request['schema'] == 'heptatorch.native-lowprecision-public20.request.v1'
         and request['limits'] == LIMITS and request['native_execution_requested'] is True
         and request['Torch_execution_requested'] is False
         and request['source_VM_execution_requested'] is False, 'exact original scope and all limits')
    worker = Path(request['worker']['path'])
    code = worker.read_bytes()
    need(pin(code) == request['worker']['content'], 'whole pinned derived worker')
    image_binding = Path(request['image_binding']['path'])
    need(pin(image_binding.read_bytes()) == request['image_binding']['content'],
         'whole pinned new source/image lineage')
    need(request['cohort'] == dict(cases=20, states_per_case=7, states=140,
                                   fresh_groups_per_case=4), 'single complete original cohort')
    os.nice(max(0, 19-os.nice(0)))
    a.directory.mkdir(parents=True, exist_ok=False)
    put(a.directory/'REQUEST.json', raw)
    argv = [sys.executable, '-I', '-S', '-B', str(worker)] + request['arguments']
    overall_start = time.monotonic()
    result = supervise(argv, a.directory, outer_seconds=150, CPU_seconds=90)
    result['request'] = pin(raw)
    result['whole_worker_after_equal'] = worker.read_bytes() == code
    result['whole_request_after_equal'] = a.request.read_bytes() == raw
    result['whole_image_binding_after_equal'] = pin(image_binding.read_bytes()) == request['image_binding']['content']
    worker_report_path = Path(request['worker_report_path'])
    if worker_report_path.exists():
        worker_report_raw = worker_report_path.read_bytes()
        worker_report = json.loads(worker_report_raw)
        result['worker_report'] = pin(worker_report_raw)
        result['worker_status'] = worker_report.get('status')
        result['complete140_worker_pass'] = (
            worker_report.get('status') == 'PASS_ACTUAL_NATIVE_LOWP_SGD20_ALL140_FIXED_TORCH_STATES'
            and worker_report.get('completed_cases') == worker_report.get('passed_cases') == 20
            and worker_report.get('completed_states') == 140
            and worker_report.get('actual_version5_commands') == 120
            and worker_report.get('public53_successes') == 300
            and worker_report.get('observed_original_resource_bounds') is True
            and worker_report.get('final_direct_children') == [])
    else:
        result['complete140_worker_pass'] = False
    result['complete_final_readback_elapsed_seconds'] = time.monotonic() - overall_start
    result['final_readback_within_original_outer_bound'] = result['complete_final_readback_elapsed_seconds'] <= 150
    result['status'] = ('PASS_NATIVE_LOWP_SGD20_COMPLETE140_AND_TERMINAL'
                       if result['protocol_pass'] and result['complete140_worker_pass']
                       and result['whole_worker_after_equal'] and result['whole_request_after_equal']
                       and result['whole_image_binding_after_equal']
                       and result['final_readback_within_original_outer_bound'] else 'FAIL')
    result['native_application_qualification_scope'] = 'Only this explicitly fixed new image and complete finite cohort.'
    result['aggregate_cgroup_qualification'] = False
    put(a.directory/'TERMINAL.json', enc(result))
    print(json.dumps({k:result.get(k) for k in ('status','exit_code','elapsed_seconds',
                     'actual_child_CPU_seconds','stdout_EOF','stderr_EOF',
                     'cleanup_complete','worker_status')}, sort_keys=True), flush=True)
    return int(result['status'] != 'PASS_NATIVE_LOWP_SGD20_COMPLETE140_AND_TERMINAL')

if __name__ == '__main__':
    raise SystemExit(main())
