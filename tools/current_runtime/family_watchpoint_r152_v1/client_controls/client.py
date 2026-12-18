"""Authenticate the ancestor trace server and transport complete observation messages.

This module does not trace, attach, alter Session methods, or classify family
invariance. A successful RPC is an acknowledgement from the pinned ancestor;
read_report returns complete file identities, never a compatibility proof.
"""
import hashlib
import json
import os
from pathlib import Path
import socket
import stat
import struct
import time

SCHEMA = "heptatorch.resource-family-trace-server.r152.v1"
SOURCE_SHA256 = "a38b5f15071959f8b092a04730012ce0266d1ab084c535908c036c7749305569"
NATIVE_SHA256 = "37a0ae3f3efbc56c7343628eefe16fc4e7feaa8ba4e0c40f97f25c65c7bd95b3"
MAX_MESSAGE = 4 * 1024 * 1024
_DIRECTORY_FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC
_FILE_FLAGS = os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC


def need(value, message):
    if not value:
        raise ValueError("family observation client: " + message)


def integer(value, minimum=0):
    need(type(value) is int and minimum <= value < (1 << 64), "unsigned integer field")
    return value


def digest(value):
    need(type(value) is str and len(value) == 64 and all(c in "0123456789abcdef" for c in value), "complete SHA256 field")
    return value


def byte_hex(value):
    need(type(value) is str and len(value) % 2 == 0 and all(c in "0123456789abcdef" for c in value), "canonical complete byte hex")
    return value


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def _json(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, "duplicate JSON key")
            result[key] = value
        return result
    def constant(value):
        raise ValueError("non-finite JSON constant: " + value)
    return json.loads(raw.decode("utf-8", errors="strict"), object_pairs_hook=pairs, parse_constant=constant)


def process_identity(pid):
    integer(pid, 1)
    need(pid < (1 << 31), "Linux PID range")
    path = Path("/proc") / str(pid)
    raw = (path / "stat").read_bytes()
    close = raw.rfind(b")")
    need(close >= 0 and raw[:raw.find(b" ")] == str(pid).encode(), "complete process stat identity")
    fields = raw[close + 2:].split()
    need(len(fields) >= 20, "complete process stat fields")
    return dict(pid=pid, ppid=int(fields[1]), start_ticks=int(fields[19]), uid=path.stat().st_uid)


def _ancestors(pid):
    rows, seen = [], set()
    for _ in range(512):
        row = process_identity(pid)
        need(pid not in seen, "acyclic process ancestry")
        seen.add(pid)
        rows.append(row)
        if row["ppid"] == 0:
            return rows
        pid = row["ppid"]
    raise ValueError("family observation client: ancestor chain exceeds explicit bound")


def _stable(info):
    return (info.st_dev, info.st_ino, info.st_mode, info.st_uid, info.st_gid,
            info.st_size, info.st_mtime_ns, info.st_ctime_ns)


def _private_directory(fd, uid):
    info = os.fstat(fd)
    need(stat.S_ISDIR(info.st_mode) and info.st_uid == uid and stat.S_IMODE(info.st_mode) == 0o700,
         "trace discovery directories must be owned by this UID and mode0700")


def _absolute(path):
    need(type(path) is str and path.startswith("/") and "\x00" not in path,
         "absolute file path")
    parts = path.split("/")[1:]
    need(bool(parts) and all(p and p not in (".", "..") for p in parts), "canonical absolute path components")
    return parts


def _open_absolute(path, directory=False):
    parts = _absolute(path)
    fd = os.open("/", _DIRECTORY_FLAGS)
    try:
        for index, part in enumerate(parts):
            flags = _DIRECTORY_FLAGS if directory or index < len(parts) - 1 else _FILE_FLAGS
            other = os.open(part, flags, dir_fd=fd)
            os.close(fd)
            fd = other
        return fd
    except BaseException:
        os.close(fd)
        raise


def _read_fd(fd, *, uid=None, limit=None, collect=True):
    before = os.fstat(fd)
    need(stat.S_ISREG(before.st_mode), "complete observation source must be a regular file")
    if uid is not None:
        need(before.st_uid == uid and not before.st_mode & 0o022, "observation file ownership and write permissions")
    result, count, hasher = [], 0, hashlib.sha256()
    while True:
        block = os.read(fd, 1024 * 1024)
        if not block:
            break
        count += len(block)
        need(limit is None or count <= limit, "complete file exceeds explicit protocol bound")
        hasher.update(block)
        if collect:
            result.append(block)
    need(_stable(before) == _stable(os.fstat(fd)) and count == before.st_size,
         "whole regular file remained unchanged through EOF")
    return (b"".join(result) if collect else None), dict(bytes=count, sha256=hasher.hexdigest())


def _whole(path, *, uid=None, collect=True):
    fd = _open_absolute(path)
    try:
        before = os.fstat(fd)
        result = _read_fd(fd, uid=uid, collect=collect)
        second = _open_absolute(path)
        try:
            need(_stable(before) == _stable(os.fstat(second)),
                 "same complete regular file remains at its bound path")
        finally:
            os.close(second)
        return result
    finally:
        os.close(fd)


class Client:
    """One authenticated ancestor endpoint; every operation uses a new socket."""
    def __init__(self, directory_fd, directory_path, descriptor_raw, expected_server_pin, timeout_seconds):
        self.directory_fd = directory_fd
        self.directory_path = directory_path
        self.descriptor_raw = descriptor_raw
        self.descriptor = _json(descriptor_raw)
        self.expected_server_pin = dict(expected_server_pin)
        need(type(timeout_seconds) in (int, float) and 0 < timeout_seconds <= 3600,
             "finite bounded RPC timeout")
        self.timeout_seconds = timeout_seconds
        self.uid = os.getuid()
        self.sessions, self.issued_reports = {}, set()
        self._validate()

    def close(self):
        if self.directory_fd is not None:
            os.close(self.directory_fd)
            self.directory_fd = None

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()

    def _descriptor_read(self):
        need(self.directory_fd is not None, "client remains open")
        _private_directory(self.directory_fd, self.uid)
        fd = os.open("descriptor.json", _FILE_FLAGS, dir_fd=self.directory_fd)
        try:
            return _read_fd(fd, uid=self.uid, limit=MAX_MESSAGE)[0]
        finally:
            os.close(fd)

    def _validate(self):
        d = self.descriptor
        need(type(d) is dict and d.get("schema") == SCHEMA, "exact trace descriptor schema")
        need(d.get("source_sha256") == SOURCE_SHA256 and d.get("native_sha256") == NATIVE_SHA256,
             "exact actual a38 source and native image")
        integer(d.get("pid"), 1); integer(d.get("start_ticks"), 1)
        need(type(d.get("uid")) is int and d["uid"] == self.uid, "trace descriptor UID")
        ancestor = next((row for row in _ancestors(os.getpid())[1:] if row["pid"] == d["pid"]), None)
        need(ancestor is not None and ancestor["start_ticks"] == d["start_ticks"] and ancestor["uid"] == self.uid,
             "live trace server is this process's exact ancestor incarnation")
        expected_directory = "/tmp/heptatorch-family-watch-r152-%d/%d-%d" % (self.uid, d["pid"], d["start_ticks"])
        need(self.directory_path == expected_directory, "ancestor-derived discovery directory")
        need(self._descriptor_read() == self.descriptor_raw, "entire immutable descriptor readback")
        source = d.get("server_source")
        need(type(source) is dict and set(source) == {"path", "bytes", "sha256"}, "complete server source pin")
        integer(source["bytes"], 1); digest(source["sha256"])
        need(set(self.expected_server_pin) == {"bytes", "sha256"}
             and {"bytes": source["bytes"], "sha256": source["sha256"]} == self.expected_server_pin,
             "explicit caller-bound complete server source identity")
        need(_whole(source["path"], collect=False)[1] == self.expected_server_pin,
             "entire frozen server source file readback")
        _absolute(d.get("socket")); _absolute(d.get("output"))
        need(str(Path(d["socket"]).parent) == self.directory_path, "socket remains in private ancestor directory")
        socket_info = os.stat(Path(d["socket"]).name, dir_fd=self.directory_fd, follow_symlinks=False)
        need(stat.S_ISSOCK(socket_info.st_mode) and socket_info.st_uid == self.uid,
             "owned regular Unix socket entry without symlink")
        output_fd = _open_absolute(d["output"], directory=True)
        try:
            output_info = os.fstat(output_fd)
            need(output_info.st_uid == self.uid and not output_info.st_mode & 0o022,
                 "trace output directory ownership and write permissions")
        finally:
            os.close(output_fd)
        return socket_info

    def _rpc(self, request):
        before_socket = self._validate()
        payload = json.dumps(request, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")
        need(0 < len(payload) <= MAX_MESSAGE, "complete request length within 4MiB")
        deadline = time.monotonic() + self.timeout_seconds
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as connection:
            def remaining():
                left = deadline - time.monotonic()
                need(left > 0, "RPC absolute deadline")
                connection.settimeout(left)
            remaining()
            connection.connect("/proc/self/fd/%d/%s" % (self.directory_fd, Path(self.descriptor["socket"]).name))
            peer_pid, peer_uid, peer_gid = struct.unpack("3i", connection.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, struct.calcsize("3i")))
            d = self.descriptor
            need(peer_pid == d["pid"] and peer_uid == d["uid"], "SO_PEERCRED exact ancestor PID and UID")
            need(process_identity(peer_pid)["start_ticks"] == d["start_ticks"], "SO_PEERCRED process incarnation")
            remaining(); connection.sendall(struct.pack("<I", len(payload)) + payload)
            def read_exact(count):
                result = bytearray()
                while len(result) < count:
                    remaining()
                    block = connection.recv(count - len(result))
                    need(bool(block), "complete response framing before EOF")
                    result.extend(block)
                return bytes(result)
            length, = struct.unpack("<I", read_exact(4))
            need(0 < length <= MAX_MESSAGE, "complete response length within 4MiB")
            response_raw = read_exact(length)
            remaining(); need(connection.recv(1) == b"", "one complete response and EOF per connection")
        after_socket = self._validate()
        need((before_socket.st_dev, before_socket.st_ino) == (after_socket.st_dev, after_socket.st_ino),
             "same socket entry throughout the authenticated RPC")
        response = _json(response_raw)
        need(type(response) is dict and response.get("ok") is True, "explicit successful complete server acknowledgement")
        session_directory, report_path = response.get("session_directory"), response.get("report_path")
        _absolute(session_directory); _absolute(report_path)
        need(Path(session_directory).is_relative_to(Path(self.descriptor["output"]))
             and Path(session_directory) != Path(self.descriptor["output"]), "session directory strictly within fixed output")
        need(Path(report_path).is_relative_to(Path(session_directory)) and Path(report_path) != Path(session_directory),
             "complete report remains within acknowledged session directory")
        self.issued_reports.add((session_directory, report_path))
        return response

    def register(self, *, pid, start_ticks, binary_sha256, source_sha256, case, session_index):
        integer(pid, 1); integer(start_ticks, 1); integer(session_index)
        need(pid not in self.sessions and type(case) is str and bool(case) and "\x00" not in case,
             "unique process session and explicit case")
        need(binary_sha256 == NATIVE_SHA256 and source_sha256 == SOURCE_SHA256, "registered actual source and image pins")
        before = process_identity(pid)
        need(before["uid"] == self.uid and before["start_ticks"] == start_ticks,
             "registered process incarnation and UID")
        need(any(row["pid"] == os.getpid() for row in _ancestors(pid)[1:]),
             "registered native process belongs to this client ancestry")
        # /proc/PID/exe is the kernel-owned image link, intentionally followed.
        fd = os.open("/proc/%d/exe" % pid, os.O_RDONLY | os.O_CLOEXEC)
        try:
            image_pin = _read_fd(fd, collect=False)[1]
        finally:
            os.close(fd)
        need(image_pin["sha256"] == NATIVE_SHA256 and process_identity(pid) == before,
             "complete actual running executable and unchanged process incarnation")
        response = self._rpc(dict(op="register", pid=pid, start_ticks=start_ticks,
                                  binary_sha256=binary_sha256, source_sha256=source_sha256,
                                  case=case, session_index=session_index))
        self.sessions[pid] = dict(start_ticks=start_ticks, active=None, last=None,
                                  directory=response["session_directory"])
        return response

    def _session(self, pid):
        integer(pid, 1)
        need(pid in self.sessions, "registered process session")
        row = self.sessions[pid]
        current = process_identity(pid)
        need(current["start_ticks"] == row["start_ticks"] and current["uid"] == self.uid,
             "same registered live process incarnation")
        return row

    def begin(self, *, pid, frame_index, request_hex, pre_family, pre_owner_sha256):
        row = self._session(pid)
        integer(frame_index); integer(pre_family); byte_hex(request_hex); digest(pre_owner_sha256)
        need(row["active"] is None and (row["last"] is None or frame_index > row["last"]),
             "one active frame and strictly increasing frame indexes")
        response = self._rpc(dict(op="begin", pid=pid, frame_index=frame_index, request_hex=request_hex,
                                  pre_family=pre_family, pre_owner_sha256=pre_owner_sha256))
        need(response["session_directory"] == row["directory"], "same registered session directory")
        row["active"] = frame_index
        return response

    def end(self, *, pid, frame_index, response_hex, post_family, post_owner_sha256):
        row = self._session(pid)
        integer(frame_index); integer(post_family); byte_hex(response_hex); digest(post_owner_sha256)
        need(row["active"] == frame_index, "matching active frame completion")
        response = self._rpc(dict(op="end", pid=pid, frame_index=frame_index, response_hex=response_hex,
                                  post_family=post_family, post_owner_sha256=post_owner_sha256))
        need(response["session_directory"] == row["directory"], "same registered session directory")
        row.update(active=None, last=frame_index)
        return response

    def unregister(self, *, pid):
        row = self._session(pid)
        need(row["active"] is None, "all frames ended before unregister and original finish")
        response = self._rpc(dict(op="unregister", pid=pid))
        need(response["session_directory"] == row["directory"], "same registered session directory")
        del self.sessions[pid]
        return response

    def read_report(self, acknowledgement, *, return_bytes=False):
        need(type(return_bytes) is bool and type(acknowledgement) is dict, "explicit complete report read")
        pair = (acknowledgement.get("session_directory"), acknowledgement.get("report_path"))
        need(pair in self.issued_reports, "report path from an authenticated successful acknowledgement")
        self._validate()
        raw, pin = _whole(pair[1], uid=self.uid, collect=return_bytes)
        self._validate()
        result = dict(path=pair[1], **pin, whole_file_readback=True,
                      family_invariance_classified=False, native_qualification_granted=False)
        if return_bytes:
            result["raw"] = raw
        return result


def discover(expected_server_pin, *, timeout_seconds=60):
    """Select only the nearest exact live ancestor's private descriptor."""
    uid = os.getuid()
    base = "/tmp/heptatorch-family-watch-r152-%d" % uid
    base_fd = _open_absolute(base, directory=True)
    try:
        _private_directory(base_fd, uid)
        for row in _ancestors(os.getpid())[1:]:
            name = "%d-%d" % (row["pid"], row["start_ticks"])
            try:
                directory_fd = os.open(name, _DIRECTORY_FLAGS, dir_fd=base_fd)
            except FileNotFoundError:
                continue
            try:
                _private_directory(directory_fd, uid)
                fd = os.open("descriptor.json", _FILE_FLAGS, dir_fd=directory_fd)
                try:
                    raw, _ = _read_fd(fd, uid=uid, limit=MAX_MESSAGE)
                finally:
                    os.close(fd)
                return Client(directory_fd, base + "/" + name, raw, expected_server_pin, timeout_seconds)
            except BaseException:
                os.close(directory_fd)
                raise
        raise ValueError("family observation client: no private descriptor on this process's ancestor chain")
    finally:
        os.close(base_fd)
