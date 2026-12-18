"""Ordinary stdin/stdout framing and exact replay for one owned service process."""
import json
import os
from pathlib import Path
import select
import signal
import struct
import subprocess
import time

from common import Inputs, NATIVE, NATIVE_BYTES, need, save, sha

MAX_FRAME = 1 << 20


def envelope(magic, body):
    need(type(body) is bytes and 32 <= len(body) <= MAX_FRAME, 'bounded complete public frame')
    return magic + struct.pack('<Q', len(body)) + body


class Live:
    def __init__(self, binary, directory, inputs, deadline):
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=False)
        self.inputs = inputs
        self.deadline = deadline
        self.frames = 0
        self.finished = False
        self.requests = (self.directory / 'requests.frames.bin').open('xb')
        self.responses = (self.directory / 'responses.frames.bin').open('xb')
        self.child = None
        self.row = dict(argv=[str(binary)], environment={'PATH': ''}, started=False,
                        stdout_EOF=False, stderr_EOF=False, exit_code=None, forced_cleanup=False,
                        public_stdio_only=True, raw_memory_access=False)
        try:
            executable = inputs.bind(binary, NATIVE)
            self.child = subprocess.Popen([str(binary)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                          stderr=subprocess.PIPE, env={'PATH': ''}, start_new_session=True)
            self.row.update(started=True, pid=self.child.pid)
            birth = Path('/proc/%d/stat' % self.child.pid).read_bytes()
            fields = birth[birth.rfind(b')')+2:].split()
            need(int(birth.split(b' ', 1)[0]) == self.child.pid and int(fields[1]) == os.getpid(),
                 'actual own child birth and parent')
            (self.directory / 'birth.proc-stat.bin').write_bytes(birth)
            self.row.update(parent_pid=os.getpid(), start_ticks=int(fields[19]),
                            birth=dict(bytes=len(birth), sha256=sha(birth)))
            actual = Path('/proc/%d/exe' % self.child.pid).read_bytes()
            need(actual == executable, 'complete actual child executable')
            self.row['actual_executable'] = dict(bytes=len(actual), sha256=sha(actual))
        except BaseException:
            self.finish(allow_failure=True)
            raise

    def exact(self, count):
        result = bytearray()
        limit = min(self.deadline, time.monotonic() + 120)
        while len(result) < count:
            left = limit - time.monotonic()
            need(left > 0, 'original 120-second public frame deadline')
            ready = select.select([self.child.stdout], [], [], left)[0]
            need(bool(ready), 'complete public response before deadline')
            part = os.read(self.child.stdout.fileno(), count-len(result))
            need(bool(part), 'no early public stdout EOF')
            result.extend(part)
        return bytes(result)

    def exchange(self, body):
        need(not self.finished and time.monotonic() < self.deadline, 'live public phase deadline')
        raw = envelope(b'HTOWNR01', body)
        self.requests.write(raw)
        self.requests.flush()
        self.child.stdin.write(raw)
        self.child.stdin.flush()
        header = self.exact(16)
        need(header[:8] == b'HTOWNS01', 'original public response envelope')
        size = struct.unpack_from('<Q', header, 8)[0]
        need(32 <= size <= MAX_FRAME, 'bounded whole public response extent')
        response = self.exact(size)
        self.responses.write(header + response)
        self.responses.flush()
        self.frames += 1
        return response

    def finish(self, allow_failure=False):
        if self.finished:
            return self.row
        self.finished = True
        stdout = stderr = b''
        child = self.child
        try:
            if child is not None:
                if child.stdin is not None:
                    child.stdin.close()
                    child.stdin = None
                try:
                    stdout, stderr = child.communicate(timeout=max(0.01, min(120, self.deadline-time.monotonic())))
                except subprocess.TimeoutExpired:
                    self.row['forced_cleanup'] = True
                    os.killpg(child.pid, signal.SIGKILL)
                    stdout, stderr = child.communicate()
                self.row.update(exit_code=child.returncode, stdout_EOF=True, stderr_EOF=True)
        finally:
            self.requests.close()
            self.responses.close()
            (self.directory / 'stdout.tail.bin').write_bytes(stdout)
            (self.directory / 'stderr.bin').write_bytes(stderr)
            self.row.update(frames=self.frames, streams={})
            for name in ('requests.frames.bin', 'responses.frames.bin', 'stdout.tail.bin', 'stderr.bin'):
                raw = (self.directory / name).read_bytes()
                self.row['streams'][name] = dict(bytes=len(raw), sha256=sha(raw))
            save(self.directory / 'transport.json', self.row)
        if not allow_failure:
            need(self.row['started'] and self.row['exit_code'] == 0 and self.row['stdout_EOF']
                 and self.row['stderr_EOF'] and not stdout and not stderr and not self.row['forced_cleanup'],
                 'actual child exit zero, complete dual EOF and empty final streams')
        return self.row


class Replay:
    def __init__(self, directory, inputs):
        self.directory = Path(directory)
        self.row = json.loads(inputs.bind(self.directory / 'transport.json'))
        need(self.row['started'] and self.row['exit_code'] == 0 and self.row['stdout_EOF']
             and self.row['stderr_EOF'] and not self.row['forced_cleanup']
             and self.row['public_stdio_only'] and self.row['raw_memory_access'] is False,
             'complete original public child receipt')
        need(self.row['actual_executable'] == dict(bytes=NATIVE_BYTES, sha256=NATIVE), 'actual whole ELF in every process')
        self.streams = {}
        for name, pin in self.row['streams'].items():
            raw = inputs.bind(self.directory / name, pin['sha256'])
            need(len(raw) == pin['bytes'], 'whole original public process stream')
            self.streams[name] = raw
        need(set(self.streams) == {'requests.frames.bin', 'responses.frames.bin', 'stdout.tail.bin', 'stderr.bin'}
             and self.streams['stdout.tail.bin'] == self.streams['stderr.bin'] == b'', 'exact complete stream census')
        birth = inputs.bind(self.directory / 'birth.proc-stat.bin', self.row['birth']['sha256'])
        fields = birth[birth.rfind(b')')+2:].split()
        need(len(birth) == self.row['birth']['bytes'] and int(birth.split(b' ', 1)[0]) == self.row['pid']
             and int(fields[1]) == self.row['parent_pid'] and int(fields[19]) == self.row['start_ticks'],
             'original actual child process identity')
        self.offsets = {'requests.frames.bin': 0, 'responses.frames.bin': 0}
        self.frames = 0

    def frame(self, name, magic):
        raw = self.streams[name]
        at = self.offsets[name]
        need(at + 16 <= len(raw) and raw[at:at+8] == magic, 'whole replay envelope')
        size = struct.unpack_from('<Q', raw, at+8)[0]
        need(32 <= size <= MAX_FRAME and at+16+size <= len(raw), 'complete replay frame extent')
        self.offsets[name] = at+16+size
        return raw[at+16:at+16+size]

    def exchange(self, body):
        need(self.frame('requests.frames.bin', b'HTOWNR01') == body, 'every original request byte and order')
        response = self.frame('responses.frames.bin', b'HTOWNS01')
        self.frames += 1
        return response

    def finish(self, allow_failure=False):
        need(all(at == len(self.streams[name]) for name, at in self.offsets.items())
             and self.frames == self.row['frames'], 'full request/response consumption and actual frame census')
        return self.row
