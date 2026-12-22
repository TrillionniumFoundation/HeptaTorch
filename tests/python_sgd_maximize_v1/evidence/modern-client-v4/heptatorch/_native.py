"""Public command encoding and persistent HIA process transport.

Tensor numerical work, gradients, aliases, allocation and mutation remain
native. This module requires only Python's standard library.
"""

from dataclasses import dataclass
import hashlib
import json
import math
import operator
import os
from pathlib import Path
import selectors
import struct
import subprocess
import threading
import time

MAX_BODY_BYTES = 1 << 20
_U64_MAX = (1 << 64) - 1
_MAX_COMMANDS = (MAX_BODY_BYTES - 32) // 64
_STATUS_NAMES = {
    1: "invalid or revoked handle",
    2: "shape, axis or range mismatch",
    3: "allocation, capacity or work limit",
    4: "unsupported operation",
    5: "gradient or optimizer-state mismatch",
    6: "stale Saved version or invalid lifetime operation",
    7: "invalid argument or incompatible native state",
    8: "reference, version or reset-counter exhaustion",
    9: "native object obligation inconsistency",
    10: "Saved data for this backward graph has already been released",
    100: "malformed native application request",
}


class NativeError(RuntimeError):
    """A rejected atomic frame. The native session remains usable."""

    def __init__(self, status):
        self.status = status
        super().__init__(f"HIA request rejected with status {status}: "
                         + _STATUS_NAMES.get(status, "native error"))


class ProtocolError(RuntimeError):
    """Invalid or incomplete transport response. The session is closed."""


class NativeTimeout(TimeoutError):
    """The request deadline expired. The request is never retried."""


@dataclass(frozen=True)
class Payload:
    """Packet data; the command field is replaced by its absolute offset."""

    data: bytes
    alignment: int = 8

    def __post_init__(self):
        if not isinstance(self.data, (bytes, bytearray, memoryview)):
            raise TypeError("payload must be bytes-like")
        if self.alignment not in (1, 2, 4, 8):
            raise ValueError("payload alignment must be 1, 2, 4 or 8")
        object.__setattr__(self, "data", bytes(self.data))


@dataclass(frozen=True)
class Response:
    opcode: int
    value: int
    payload: bytes


def _word(value):
    value = operator.index(value)
    if not -(1 << 63) <= value <= _U64_MAX:
        raise ValueError("command integer is outside the signed/unsigned 64-bit range")
    return value & _U64_MAX


def reference(ordinal):
    """Reference an earlier command's result in the same atomic frame."""
    ordinal = operator.index(ordinal)
    if not 1 <= ordinal <= _MAX_COMMANDS:
        raise ValueError("reference must be a positive in-frame ordinal")
    return 0xFE000000 | ordinal


def _commands(commands):
    result = []
    for command in commands:
        command = tuple(command)
        if not 1 <= len(command) <= 8:
            raise ValueError("a command has one opcode and at most seven fields")
        _word(command[0])
        result.append(command)
        if len(result) > _MAX_COMMANDS:
            raise ValueError("command records exceed the native frame bound")
    return tuple(result)


def _encode(commands):
    end = 32 + 64 * len(commands)
    data, records = bytearray(), bytearray()
    wide = inspect = storage = False
    for command in commands:
        opcode = _word(command[0])
        wide |= opcode in (71, 72, 79)
        if opcode == 96 and len(command) > 2:
            query = _word(command[2])
            inspect |= query == 2
            storage |= query == 3
        words = []
        for value in command:
            if isinstance(value, Payload):
                padding = (-(end + len(data))) % value.alignment
                if end + len(data) + padding + len(value.data) > MAX_BODY_BYTES:
                    raise ValueError("payload exceeds the native frame bound")
                data.extend(b"\0" * padding)
                words.append(end + len(data))
                data.extend(value.data)
            else:
                words.append(_word(value))
        records.extend(struct.pack("<8Q", *(words + [0] * (8 - len(words)))))
    versioned = wide or inspect or storage
    if versioned and len(commands) != 1:
        raise ValueError("a versioned command occupies one complete frame")
    magic = (b"HTOPT066" if wide else b"HTINSP01" if inspect
             else b"HTSTOR01" if storage else b"HTORCH03")
    return bytes(magic + struct.pack("<3Q", len(commands), end + len(data), int(versioned))
                 + records + data)


def encode_packet(commands):
    """Encode ordinary, inspection and documented wide-optimizer commands.

    Negative axes use two's-complement u64. Payload offsets are absolute body
    offsets. NativeSession.exchange accepts explicit other versioned profiles.
    """
    return _encode(_commands(commands))


def _parse_response(raw):
    if len(raw) < 32:
        raise ProtocolError("incomplete native response header")
    magic, version, count, status = struct.unpack_from("<8s3Q", raw)
    if magic != b"HTORSP03" or version != 3:
        raise ProtocolError("unexpected native response magic or version")
    if status:
        if count != 0 or len(raw) != 32:
            raise ProtocolError("atomic native refusal exposed trial results")
        raise NativeError(status)
    if count > (len(raw) - 32) // 32:
        raise ProtocolError("response count exceeds complete record extent")
    rows, offset = [], 32
    for _ in range(count):
        if offset + 32 > len(raw):
            raise ProtocolError("incomplete native response record")
        opcode, error, value, length = struct.unpack_from("<4Q", raw, offset)
        offset += 32
        if error or length > len(raw) - offset:
            raise ProtocolError("invalid native record or payload extent")
        rows.append(Response(opcode, value, raw[offset:offset + length]))
        offset += length
    if offset != len(raw):
        raise ProtocolError("unconsumed bytes after native response records")
    return tuple(rows)


def _pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def _binary_pin(path):
    digest, size = hashlib.sha256(), 0
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
            size += len(block)
    return {"bytes": size, "sha256": digest.hexdigest()}


class NativeSession:
    """A persistent HIA process with serialized atomic public requests.

    Use a context manager or close(). NativeError leaves the session usable.
    I/O, framing and timeout failures close it because commit may be unknown.
    Requests are never retried.
    """

    def __init__(self, binary, *, timeout=120, expected_sha256=None, trace_directory=None):
        self._timeout = float(timeout)
        if not math.isfinite(self._timeout) or self._timeout <= 0:
            raise ValueError("timeout must be finite and positive")
        self.binary = Path(binary).expanduser().resolve(strict=True)
        self.identity = _binary_pin(self.binary)
        if expected_sha256 is not None and self.identity["sha256"] != expected_sha256:
            raise ValueError("native executable does not match expected_sha256")
        self._lock = threading.RLock()
        self._runtime_capability_cache = None
        self._closed = True
        self._stderr_open = True
        self._stderr = bytearray()
        self._attempted = self._completed = 0
        self.cleanup_errors = []
        self._trace = None
        self._trace_files = {}
        try:
            if trace_directory is not None:
                self._trace = Path(trace_directory)
                self._trace.mkdir(parents=True, exist_ok=False)
                for name in ("requests.frames.bin", "responses.frames.bin", "frames.jsonl"):
                    self._trace_files[name] = (self._trace / name).open("xb")
            self._process = subprocess.Popen(
                [str(self.binary)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                stderr=subprocess.PIPE, env={"PATH": ""}, bufsize=0,
                close_fds=True, start_new_session=True,
            )
            for pipe in (self._process.stdin, self._process.stdout, self._process.stderr):
                os.set_blocking(pipe.fileno(), False)
            self._closed = False
        except BaseException:
            for stream in self._trace_files.values():
                stream.close()
            process = getattr(self, "_process", None)
            if process is not None:
                process.kill()
                process.communicate()
            raise

    @property
    def closed(self):
        return self._closed

    @property
    def pid(self):
        return self._process.pid

    def _record(self, name, raw):
        stream = self._trace_files.get(name)
        if stream is not None:
            stream.write(raw)
            stream.flush()

    def _event(self, event):
        self._record("frames.jsonl",
                     (json.dumps(event, sort_keys=True, allow_nan=False) + "\n").encode())

    def _wait(self, deadline, *, writing):
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise NativeTimeout("native request deadline expired; no request retry")
        with selectors.DefaultSelector() as selector:
            if writing:
                selector.register(self._process.stdin, selectors.EVENT_WRITE, "ready")
            else:
                selector.register(self._process.stdout, selectors.EVENT_READ, "ready")
            if self._stderr_open:
                selector.register(self._process.stderr, selectors.EVENT_READ, "stderr")
            events = selector.select(remaining)
        if not events:
            raise NativeTimeout("native request deadline expired; no request retry")
        ready = False
        for key, _ in events:
            if key.data == "stderr":
                chunk = os.read(self._process.stderr.fileno(), 65536)
                if chunk:
                    self._stderr.extend(chunk)
                    raise ProtocolError("native process produced unexpected stderr")
                self._stderr_open = False
            else:
                ready = True
        return ready

    def _write(self, raw, deadline):
        offset = 0
        while offset < len(raw):
            if not self._wait(deadline, writing=True):
                continue
            try:
                count = os.write(self._process.stdin.fileno(), raw[offset:offset + 65536])
            except BlockingIOError:
                continue
            if count <= 0:
                raise ProtocolError("native request write did not advance")
            self._record("requests.frames.bin", raw[offset:offset + count])
            offset += count

    def _read(self, count, deadline):
        result = bytearray()
        while len(result) < count:
            if not self._wait(deadline, writing=False):
                continue
            try:
                chunk = os.read(self._process.stdout.fileno(), min(65536, count - len(result)))
            except BlockingIOError:
                continue
            if not chunk:
                raise ProtocolError(f"native stdout ended after {len(result)} of {count} bytes")
            self._record("responses.frames.bin", chunk)
            result.extend(chunk)
        return bytes(result)

    def exchange(self, body, *, expected_opcodes=None):
        """Send one explicit application body; return complete public records."""
        if not isinstance(body, (bytes, bytearray, memoryview)):
            raise TypeError("application body must be bytes-like")
        body = bytes(body)
        if len(body) > MAX_BODY_BYTES:
            raise ValueError("application body exceeds the native frame bound")
        expected = None if expected_opcodes is None else tuple(map(_word, expected_opcodes))
        with self._lock:
            if self._closed:
                raise ProtocolError("native session is closed")
            self._attempted += 1
            request = b"HTOWNR01" + struct.pack("<Q", len(body)) + body
            event = {"frame": self._attempted, "request": _pin(request)}
            try:
                deadline = time.monotonic() + self._timeout
                self._write(request, deadline)
                header = self._read(16, deadline)
                magic, length = struct.unpack("<8sQ", header)
                if magic != b"HTOWNS01" or not 32 <= length <= MAX_BODY_BYTES:
                    raise ProtocolError("invalid owned-session response envelope")
                raw = self._read(length, deadline)
                event["response"] = _pin(header + raw)
                responses = _parse_response(raw)
                if expected is not None and tuple(r.opcode for r in responses) != expected:
                    raise ProtocolError("responses do not match all requested opcodes")
                self._completed += 1
                event["status"] = 0
                self._event(event)
                return responses
            except NativeError as error:
                self._completed += 1
                event["status"] = error.status
                try:
                    self._event(event)
                except BaseException:
                    self._abort()
                    raise
                raise
            except BaseException as error:
                event["transport_error"] = type(error).__name__ + ": " + str(error)
                try:
                    self._event(event)
                finally:
                    self._abort()
                raise

    def request(self, commands):
        """Execute one atomic frame with the caller's thread-local gradient mode."""
        from ._grad_mode import is_grad_enabled
        commands = _commands(commands)
        body = _encode(commands)
        opcodes = tuple(c[0] for c in commands)
        if is_grad_enabled():
            return self.exchange(body, expected_opcodes=opcodes)

        from ._runtime_info import query
        if query(self).get("native_grad_mode") is not True:
            raise NotImplementedError("no_grad requires the advertised native_grad_mode capability")

        def set_native_mode(enabled):
            rows = self.exchange(_encode([(60130, int(enabled))]),
                                 expected_opcodes=(60130,))
            if len(rows) != 1 or rows[0].payload or rows[0].value != int(enabled):
                self._abort()
                raise ProtocolError("invalid native gradient-mode response")

        # Separate control frames preserve every literal/payload offset. The
        # reentrant transport lock excludes another thread until restoration.
        with self._lock:
            changed_mode = False
            try:
                set_native_mode(False)
                changed_mode = True
                return self.exchange(body, expected_opcodes=opcodes)
            finally:
                if changed_mode and not self._closed:
                    try:
                        set_native_mode(True)
                    except BaseException as error:
                        self._abort()
                        raise ProtocolError("native gradient-mode restoration failed; session closed") from error

    def command(self, opcode, *fields):
        """Execute one command and return its Response."""
        return self.request([(opcode, *fields)])[0]

    def _finish_trace(self, *, clean_eof, extra=b"", error=None, binary_after=None):
        for stream in self._trace_files.values():
            stream.close()
        if self._trace is None:
            return
        (self._trace / "stderr.bin").write_bytes(self._stderr)
        (self._trace / "stdout-after-responses.bin").write_bytes(extra)
        report = {
            "pid": self.pid, "exit_code": self._process.returncode,
            "process_stopped": self._process.poll() is not None,
            "clean_eof": clean_eof, "binary_before": self.identity,
            "binary_after": binary_after, "attempted_frames": self._attempted,
            "completed_frames": self._completed, "cleanup_errors": self.cleanup_errors,
            "stderr": _pin(self._stderr), "stdout_after_responses": _pin(extra),
            "automatic_request_retry": False, "error": error,
        }
        for name in self._trace_files:
            report[name] = _binary_pin(self._trace / name)
        (self._trace / "transport.json").write_text(
            json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n",
            encoding="utf-8",
        )

    def _abort(self):
        if self._closed:
            return
        self._closed = True
        extra = b""
        try:
            if self._process.poll() is None:
                self._process.terminate()
            try:
                extra, error = self._process.communicate(timeout=2)
            except subprocess.TimeoutExpired:
                self._process.kill()
                extra, error = self._process.communicate(timeout=2)
            self._stderr.extend(error)
        except Exception as error:
            self.cleanup_errors.append(type(error).__name__ + ": " + str(error))
        finally:
            for pipe in (self._process.stdin, self._process.stdout, self._process.stderr):
                if pipe is not None:
                    pipe.close()
            try:
                self._finish_trace(clean_eof=False, extra=extra,
                                   error="session aborted; request not retried")
            except Exception as error:
                self.cleanup_errors.append(type(error).__name__ + ": " + str(error))

    def close(self):
        """Close stdin, consume both EOFs and require clean native exit zero."""
        with self._lock:
            if self._closed:
                return
            extra, after, failure = b"", None, None
            try:
                self._process.stdin.close()
                self._process.stdin = None
                extra, error = self._process.communicate(timeout=min(15, self._timeout))
                self._stderr.extend(error)
                if self._process.returncode != 0 or extra or self._stderr:
                    raise ProtocolError("native close requires clean streams and exit zero")
                after = _binary_pin(self.binary)
                if after != self.identity:
                    raise ProtocolError("native executable bytes changed during session")
            except BaseException as error:
                failure = type(error).__name__ + ": " + str(error)
                self._abort()
                raise
            finally:
                if not self._closed:
                    self._closed = True
                    self._finish_trace(clean_eof=failure is None, extra=extra,
                                       error=failure, binary_after=after)

    def __enter__(self):
        if self._closed:
            raise ProtocolError("native session is closed")
        return self

    def __exit__(self, kind, error, traceback):
        if kind is None:
            self.close()
        else:
            with self._lock:
                self._abort()
        return False
