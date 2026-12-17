"""Derive a registered-PID wait collector while retaining complete v4 semantics."""
import ast
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parent / 'monitor-support'


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def derive(name, expected, replacements):
    original = (BASE / name).read_bytes()
    assert digest(original) == expected
    current = original.decode()
    applied = []
    for before, after in replacements:
        assert before != after and current.count(before) == 1, (name, before[:100])
        current = current.replace(before, after, 1)
        applied.append(dict(before=before, after=after))
    result = current.encode()
    inverse = current
    for item in reversed(applied):
        assert inverse.count(item['after']) == 1
        inverse = inverse.replace(item['after'], item['before'], 1)
    assert inverse.encode() == original
    ast.parse(current)
    (ROOT / name).write_bytes(result)
    return dict(name=name, original_bytes=len(original), original_sha256=digest(original),
                bytes=len(result), sha256=digest(result), replacements=applied,
                complete_original_inverse=True)


COLLECTOR = '''    def record_wait(self, pid, status, selected_pid):
        need(pid == selected_pid and pid in self.live,
             'waitpid returned exactly one registered owned PID')
        self.wait_sequence += 1
        self.waits.write(json.dumps(dict(sequence=self.wait_sequence, pid=pid,
            status=status, selected_pid=selected_pid,
            identity={k:self.live[pid][k] for k in ('pid','start_ticks','parent_pid')},
            next_event_sequence=self.sequence + 1), sort_keys=True) + '\\n')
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
        (self.output/'failure.json').write_text(json.dumps(value,indent=2,sort_keys=True)+'\\n')

'''


WAIT_CONSUMER = '''def verify_kernel_waits(files, root, report, event_raw):
    need(report.get('wait_collection') == 'registered-pids-fair-wnohang-v1' and
         report.get('kernel_terminal_drain') == 'ECHILD',
         'registered PID collection and complete kernel child exhaustion')
    observer = identity(report['observer_identity'])
    need(report['root_identity']['parent_pid'] == observer['pid'],
         'original root was created by this observer')
    raw = files.read(root / 'kernel-waits.jsonl')
    need(raw and raw.endswith(b'\\n') and sha(raw) == report['kernel_wait_stream_sha256'],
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


'''


def main():
    observer = derive('family_watchpoint.py',
        '82281a62b19b422e3b3b55a4e4634741cb7bbf1193274a1cd91590389bcecc2d', [
        ("        self.events = (self.output / 'events.jsonl').open('x', buffering=1)\n",
         "        self.events = (self.output / 'events.jsonl').open('x', buffering=1)\n"
         "        self.waits = (self.output / 'kernel-waits.jsonl').open('x', buffering=1)\n"
         "        self.wait_sequence = 0\n        self.wait_cursor = 0\n"
         "        self.observer_identity = self.process_identity(os.getpid())\n"),
        ('    def run(self, argv, cwd=None):\n', COLLECTOR+'    def run(self, argv, cwd=None):\n'),
        ("        self.event('root-created', pid, identity=self.root_identity, argv=list(argv), cwd=cwd)\n",
         "        self.record_wait(waited, status, pid)\n"
         "        self.event('root-created', pid, identity=self.root_identity, argv=list(argv), cwd=cwd)\n"),
        ('            pid, status = os.waitpid(-1, WALL)\n', '            pid, status = self.wait_registered()\n'),
        ("                self.live[child] = dict(self.process_identity(child), matched=False, active=None, newborn=True)\n",
         "                need(child not in self.live and all(r['pid'] != child for r in self.records),\n"
         "                     'new fork event introduces one fresh descendant identity')\n"
         "                self.live[child] = dict(self.process_identity(child), matched=False, active=None, newborn=True)\n"),
        ('        self.events.close()\n', '        self.verify_kernel_drained()\n        self.events.close()\n        self.waits.close()\n'),
        ('            complete_event_count=self.sequence,\n',
         "            complete_event_count=self.sequence,\n"
         "            observer_identity=self.observer_identity,\n"
         "            wait_collection='registered-pids-fair-wnohang-v1',\n"
         "            kernel_wait_count=self.wait_sequence, kernel_terminal_drain=self.kernel_drain,\n"
         "            kernel_wait_stream_sha256=digest((self.output/'kernel-waits.jsonl').read_bytes()),\n"),
        ('    result=trace.run(command,args.cwd)\n',
         '    try:\n        result=trace.run(command,args.cwd)\n'
         '    except BaseException as error:\n        trace.failure_snapshot(error)\n        raise\n')])
    consumer = derive('family_observation.py',
        'e111aaffbe5df4060ab6330ee0f65aad9531015bdeb956f1e15526e68e5516c0', [
        ('def verify_trace(trace_directory, *, profile_path, observer_source_path,\n',
         WAIT_CONSUMER+'def verify_trace(trace_directory, *, profile_path, observer_source_path,\n'),
        ('    for path in list(files.reads):\n',
         '    kernel_replay = verify_kernel_waits(files, root, report, event_raw)\n    for path in list(files.reads):\n'),
        ('        whole_file_reads=files.reads)\n', '        whole_file_reads=files.reads, **kernel_replay)\n')])
    value = dict(schema='heptatorch.family-watchpoint.registered-wait-source-derivation.v1',
        status='PASS_COMPLETE_V4_SOURCE_INVERSE', rows=[observer,consumer],
        original_hardware_debug_memory_entry_return_methods_unchanged=True,
        original_independent_semantic_checks_unchanged=True,
        old_failure_unknown_pid_was_not_recorded=True,
        root_cause_of_old_missing_pid_not_claimed=True, native_executed=False,
        full_pytorch_rewrite_complete=False)
    (ROOT/'source-derivation.json').write_text(json.dumps(value,sort_keys=True,indent=2)+'\n')
    print(json.dumps(dict(status=value['status'], rows=[{k:r[k] for k in
        ('name','bytes','sha256','complete_original_inverse')} for r in value['rows']])))


if __name__ == '__main__':
    main()
