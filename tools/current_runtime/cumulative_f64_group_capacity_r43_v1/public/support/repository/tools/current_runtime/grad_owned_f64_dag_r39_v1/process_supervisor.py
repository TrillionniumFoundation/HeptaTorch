"""Linux-only per-phase process supervision with complete owned-descendant cleanup.

The public API is supervise(argv, stdout_file_handle, stderr_file_handle,
timeout_seconds). It returns a receipt even on interruption or launch failure.
The caller owns its log file handles. No process-group or global PID killing is
used: a dedicated forked subreaper signals only verified direct/adopted children
through pidfds, and reaps them before returning a successful receipt.
"""
import ctypes
import errno
import hashlib
import json
import math
import os
from pathlib import Path
import select
import signal
import stat
import struct
import subprocess
import sys
import threading
import time

_SCHEMA = "heptatorch.linux-owned-phase-supervision.r39.v1"
_CLEANUP_SECONDS = 10.0
_RECEIPT_LIMIT = 32 * 1024 * 1024
_PR_SET_PDEATHSIG = 1
_PR_SET_CHILD_SUBREAPER = 36
_PR_GET_CHILD_SUBREAPER = 37


class _Stop(BaseException):
    pass


def _error(error):
    try:
        message = str(error)
    except BaseException:
        message = "<exception message unavailable>"
    return {"type": type(error).__name__, "message": message}


def _empty(argv, timeout):
    return {"schema": _SCHEMA, "implementation_revision": "r39.v2", "status": "FAIL", "argv": argv,
            "timeout_seconds": timeout, "started": False, "exit_code": None,
            "timed_out": False, "interrupted": False, "automatic_retry": False,
            "cleanup_complete": False, "all_owned_children_reaped": False,
            "supervisor_reaped": False, "supervisor_exit_code": None,
            "all_child_stream_descriptors_closed": False,
            "parent_signals": [], "parent_exceptions": [],
            "signals_received": [], "processes": [], "remaining": [],
            "residual_descendants_at_program_exit": False,
            "error": None, "errors": [], "signal_scope": "verified direct or adopted children via pidfd"}


def _identity(pid):
    raw = Path("/proc/%d/stat" % pid).read_bytes()
    end = raw.rfind(b")")
    fields = raw[end + 2:].split()
    if end < 0 or len(fields) < 20 or int(raw.split(b"(", 1)[0].strip()) != pid:
        raise RuntimeError("invalid proc identity")
    return {"pid": pid, "ppid": int(fields[1]), "process_group": int(fields[2]),
            "session": int(fields[3]), "start_time_ticks": fields[19].decode("ascii"),
            "state": fields[0].decode("ascii")}


def _prctl_library():
    library = ctypes.CDLL(None, use_errno=True)
    command = library.prctl
    command.argtypes = [ctypes.c_int, ctypes.c_ulong, ctypes.c_ulong,
                        ctypes.c_ulong, ctypes.c_ulong]
    command.restype = ctypes.c_int
    def call(option, value):
        ctypes.set_errno(0)
        if command(option, value, 0, 0, 0) != 0:
            number = ctypes.get_errno()
            raise OSError(number, os.strerror(number))
    return library, call


def _capabilities():
    if sys.platform != "linux" or threading.current_thread() is not threading.main_thread():
        raise RuntimeError("Linux main-thread execution is required")
    if threading.active_count() != 1:
        raise RuntimeError("fork supervision requires a single-threaded caller")
    required = ((os, "fork"), (os, "pidfd_open"), (os, "waitid"),
                (os, "P_ALL"), (os, "WNOWAIT"), (signal, "pidfd_send_signal"),
                (signal, "pthread_sigmask"), (signal, "setitimer"))
    if any(not hasattr(module, name) for module, name in required):
        raise RuntimeError("fork, prctl, pidfd, waitid and signal-mask support are required")
    if signal.getsignal(signal.SIGCHLD) != signal.SIG_DFL:
        raise RuntimeError("SIGCHLD must use its default disposition")
    library, prctl = _prctl_library()
    flag = ctypes.c_int()
    prctl(_PR_GET_CHILD_SUBREAPER, ctypes.addressof(flag))
    fd = os.pidfd_open(os.getpid(), 0)
    try:
        signal.pidfd_send_signal(fd, 0, None, 0)
    finally:
        os.close(fd)
    children = Path("/proc/self/task/%d/children" % os.getpid())
    children.read_text("ascii")
    return library, prctl


def _write_all(fd, raw):
    offset = 0
    while offset < len(raw):
        try:
            count = os.write(fd, raw[offset:])
        except InterruptedError:
            continue
        if count <= 0:
            raise OSError("receipt write did not advance")
        offset += count


def _child_supervisor(argv, stdout_fd, stderr_fd, timeout, parent_pid, original_mask, start_fd):
    receipt = _empty(argv, timeout)
    receipt["supervisor"] = _identity(os.getpid())
    receipt["parent_pid"] = parent_pid
    receipt["cleanup_budget_seconds"] = _CLEANUP_SECONDS
    started_at = time.monotonic()
    cleaning = False
    process = None
    root_pid = None
    active = {}
    errors = receipt["errors"]
    child_path = Path("/proc/self/task/%d/children" % os.getpid())

    def received(number, frame):
        receipt["signals_received"].append({"number": number, "name": signal.Signals(number).name})
        if number == signal.SIGALRM:
            receipt["timed_out"] = True
        else:
            receipt["interrupted"] = True
        if not cleaning:
            raise _Stop()

    def claim(pid):
        first = _identity(pid)
        if first["ppid"] != os.getpid():
            raise RuntimeError("refused non-owned PID %d" % pid)
        if pid in active:
            row, fd = active[pid]
            if row["identity"]["start_time_ticks"] != first["start_time_ticks"]:
                raise RuntimeError("owned PID identity changed")
            return row, fd
        fd = os.pidfd_open(pid, 0)
        try:
            second = _identity(pid)
            if first["start_time_ticks"] != second["start_time_ticks"] or second["ppid"] != os.getpid():
                raise RuntimeError("ownership changed during pidfd acquisition")
            signal.pidfd_send_signal(fd, 0, None, 0)
        except BaseException:
            os.close(fd)
            raise
        row = {"identity": first, "verified_owner_pid": os.getpid(),
               "pidfd_identity_verified": True, "adopted_descendant": pid != root_pid,
               "signals_sent": [], "wait_status": None, "exit_code": None, "reaped": False}
        receipt["processes"].append(row)
        active[pid] = (row, fd)
        return row, fd

    def children():
        return [int(value) for value in child_path.read_text("ascii").split()]

    def discover():
        for pid in children():
            claim(pid)

    def reap():
        while True:
            try:
                event = os.waitid(os.P_ALL, 0, os.WEXITED | os.WNOHANG | os.WNOWAIT)
            except ChildProcessError:
                return True
            if event is None:
                return False
            row, fd = claim(event.si_pid)
            pid, status = os.waitpid(event.si_pid, os.WNOHANG)
            if pid != event.si_pid:
                raise RuntimeError("waitable child was not reaped")
            row["wait_status"] = status
            row["exit_code"] = os.waitstatus_to_exitcode(status)
            row["reaped"] = True
            os.close(fd)
            del active[pid]
            if pid == root_pid:
                receipt["exit_code"] = row["exit_code"]
                if process is not None:
                    process.returncode = row["exit_code"]

    def send(row, fd, number):
        if row["reaped"]:
            return
        try:
            signal.pidfd_send_signal(fd, number, None, 0)
            row["signals_sent"].append({"number": number, "name": signal.Signals(number).name,
                                        "via": "pidfd", "result": "SENT"})
        except ProcessLookupError:
            row["signals_sent"].append({"number": number, "name": signal.Signals(number).name,
                                        "via": "pidfd", "result": "ALREADY_EXITED"})

    try:
        os.setsid()
        signal.signal(signal.SIGCHLD, signal.SIG_DFL)
        for number in (signal.SIGINT, signal.SIGTERM, signal.SIGALRM):
            signal.signal(number, received)
        library, prctl = _prctl_library()
        prctl(_PR_SET_CHILD_SUBREAPER, 1)
        flag = ctypes.c_int()
        prctl(_PR_GET_CHILD_SUBREAPER, ctypes.addressof(flag))
        if flag.value != 1:
            raise RuntimeError("subreaper activation did not take effect")
        receipt["subreaper_verified"] = True
        prctl(_PR_SET_PDEATHSIG, int(signal.SIGTERM))
        if os.getppid() != parent_pid:
            receipt["interrupted"] = True
            raise _Stop()
        signal.pthread_sigmask(signal.SIG_SETMASK,
            set(original_mask) - {signal.SIGINT, signal.SIGTERM, signal.SIGALRM, signal.SIGCHLD})
        signal.setitimer(signal.ITIMER_REAL, 5.0)
        token = os.read(start_fd, 1)
        os.close(start_fd)
        if token != b"G":
            receipt["interrupted"] = True
            raise _Stop()
        signal.setitimer(signal.ITIMER_REAL, timeout)
        process = subprocess.Popen(argv, stdin=subprocess.DEVNULL,
            stdout=stdout_fd, stderr=stderr_fd, env={"PATH": ""},
            close_fds=True, start_new_session=True)
        root_pid = process.pid
        receipt["started"] = True
        receipt["program_pid"] = root_pid
        claim(root_pid)
        while True:
            discover()
            no_children = reap()
            if receipt["exit_code"] is not None:
                if not no_children:
                    receipt["residual_descendants_at_program_exit"] = True
                break
            if no_children:
                raise RuntimeError("program disappeared without a wait status")
            time.sleep(0.01)
    except _Stop:
        pass
    except BaseException as error:
        errors.append(_error(error))
    finally:
        cleaning = True
        signal.setitimer(signal.ITIMER_REAL, 0)
        cleanup_started = time.monotonic()
        deadline = cleanup_started + _CLEANUP_SECONDS
        complete = False
        while True:
            try:
                discover()
                if reap():
                    complete = True
                    break
                discover()
                for row, fd in list(active.values()):
                    send(row, fd, signal.SIGSTOP)
                for row, fd in list(active.values()):
                    send(row, fd, signal.SIGKILL)
                if reap():
                    complete = True
                    break
            except BaseException as error:
                errors.append(_error(error))
            if time.monotonic() >= deadline:
                break
            time.sleep(0.01)
        receipt["cleanup_seconds"] = time.monotonic() - cleanup_started
        receipt["cleanup_complete"] = complete
        receipt["all_owned_children_reaped"] = complete and all(row["reaped"] for row in receipt["processes"])
        if not complete:
            try:
                for pid in children():
                    receipt["remaining"].append(_identity(pid))
            except BaseException as error:
                errors.append(_error(error))
        for row, fd in list(active.values()):
            os.close(fd)
        active.clear()
        if process is not None and receipt["exit_code"] is not None:
            process.returncode = receipt["exit_code"]
        receipt["seconds"] = time.monotonic() - started_at
        passed = (receipt["started"] and receipt["exit_code"] == 0
                  and not receipt["timed_out"] and not receipt["interrupted"]
                  and not receipt["residual_descendants_at_program_exit"]
                  and receipt["cleanup_complete"] and receipt["all_owned_children_reaped"]
                  and not errors)
        receipt["status"] = "PASS" if passed else "FAIL"
        if errors:
            receipt["error"] = "; ".join(item["type"] + ": " + item["message"] for item in errors)
        elif receipt["timed_out"]:
            receipt["error"] = "phase timed out"
        elif receipt["interrupted"]:
            receipt["error"] = "phase interrupted"
        elif receipt["residual_descendants_at_program_exit"]:
            receipt["error"] = "program exited with live descendants"
        elif not receipt["started"]:
            receipt["error"] = "program was not started"
        elif receipt["exit_code"] != 0:
            receipt["error"] = "program exited nonzero"
        elif not complete:
            receipt["error"] = "owned descendant cleanup incomplete"
    return receipt

def _fork_entry(argv, stdout_fd, stderr_fd, timeout, parent_pid, original_mask,
                read_fd, write_fd, start_read, start_write):
    # Never return. The fork branch also has an independent _exit boundary.
    receipt = _empty(argv, timeout)
    entered_supervisor = False
    exit_status = 125
    try:
        receipt["supervisor"] = _identity(os.getpid())
        receipt["parent_pid"] = parent_pid
        os.close(read_fd)
        os.close(start_write)
        keep = {0, 1, 2, stdout_fd, stderr_fd, write_fd, start_read}
        for item in os.listdir("/proc/self/fd"):
            descriptor = int(item)
            if descriptor not in keep:
                try:
                    os.close(descriptor)
                except OSError as error:
                    if error.errno != errno.EBADF:
                        raise
        entered_supervisor = True
        receipt = _child_supervisor(argv, stdout_fd, stderr_fd, timeout, parent_pid,
                                    original_mask, start_read)
    except BaseException as error:
        receipt["status"] = "FAIL"
        receipt["error"] = "supervisor failure before complete receipt: " + _error(error)["message"]
        receipt["errors"].append(_error(error))
        if not entered_supervisor:
            # No descendant creation precedes this boundary.
            receipt["cleanup_complete"] = True
            receipt["all_owned_children_reaped"] = True
        if "supervisor" not in receipt:
            try:
                receipt["supervisor"] = _identity(os.getpid())
            except BaseException as nested:
                receipt["supervisor"] = {"pid": os.getpid(), "ppid": parent_pid}
                receipt["errors"].append(_error(nested))
    try:
        streams_closed = True
        for descriptor in {stdout_fd, stderr_fd}:
            try:
                os.close(descriptor)
            except BaseException as error:
                streams_closed = False
                receipt["errors"].append(_error(error))
                receipt["status"] = "FAIL"
        receipt["all_child_stream_descriptors_closed"] = bool(
            streams_closed and receipt["cleanup_complete"]
            and receipt["all_owned_children_reaped"])
        raw = json.dumps(receipt, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")
        if len(raw) > _RECEIPT_LIMIT:
            raise RuntimeError("complete supervisor receipt exceeds framing bound")
        _write_all(write_fd, struct.pack("<Q", len(raw)) + raw)
        exit_status = 0
    except BaseException:
        exit_status = 125
    finally:
        try:
            os.close(write_fd)
        except BaseException:
            pass
        os._exit(exit_status)


def _decode_receipt(data, total_received, supervisor_pid, supervisor_identity):
    """Every receive path retains payload evidence, including rejected data."""
    retained = bytes(data)
    evidence = {
        "receipt_bytes_received": total_received,
        "receipt_framed_retained_pin": {
            "bytes": len(retained), "sha256": hashlib.sha256(retained).hexdigest()},
        "receipt_framed_complete": total_received == len(retained),
        "receipt_payload_identity_validated": False,
    }
    if len(retained) < 8:
        evidence["receipt_framed_hex"] = retained.hex()
        return None, evidence, "incomplete supervisor receipt header"
    declared = struct.unpack_from("<Q", retained)[0]
    evidence["receipt_declared_payload_bytes"] = declared
    payload = retained[8:]
    evidence["supervisor_receipt_pin"] = {
        "bytes": len(payload), "sha256": hashlib.sha256(payload).hexdigest(),
        "complete_declared_payload": declared == len(payload) and total_received == len(retained)}
    try:
        text = payload.decode("utf-8")
        evidence["supervisor_receipt_utf8"] = text
    except UnicodeError:
        evidence["supervisor_receipt_hex"] = payload.hex()
        return None, evidence, "supervisor receipt is not UTF-8"
    if declared > _RECEIPT_LIMIT or len(payload) != declared or total_received != len(retained):
        return None, evidence, "supervisor receipt framing differs"
    try:
        decoded = json.loads(text)
    except (ValueError, TypeError) as error:
        return None, evidence, "supervisor receipt JSON differs: " + _error(error)["message"]
    if not isinstance(decoded, dict):
        return None, evidence, "supervisor receipt is not an object"
    child_identity = decoded.get("supervisor")
    if not isinstance(child_identity, dict):
        return None, evidence, "supervisor receipt lacks process identity"
    if (decoded.get("schema") != _SCHEMA or child_identity.get("pid") != supervisor_pid
            or supervisor_identity is None
            or child_identity.get("start_time_ticks") != supervisor_identity["start_time_ticks"]):
        evidence["unvalidated_supervisor_receipt"] = decoded
        return None, evidence, "supervisor receipt identity/schema differs"
    evidence["receipt_payload_identity_validated"] = True
    return decoded, evidence, None


def supervise(argv, stdout_file_handle, stderr_file_handle, timeout_seconds):
    """Run one phase and return its receipt; caller retains the log handles."""
    started_at = time.monotonic()
    normalized = []
    timeout = None
    receipt = _empty(normalized, timeout)
    read_fd = write_fd = supervisor_fd = start_read = start_write = reserved_fd = None
    supervisor_pid = None
    supervisor_identity = None
    original_mask = None
    old_handlers = {}
    parent_signals = []
    parent_exceptions = []
    exception_index = {}
    data = bytearray()
    total_received = 0
    eof = False
    wait_status = None
    forwarded = False
    parent_error = None
    cancellation_deadline = None
    receiver_complete = False
    parent_pid = os.getpid()

    def interrupted(number, frame):
        parent_signals.append({"number": number, "name": signal.Signals(number).name})

    def remember(error, phase):
        nonlocal parent_error, cancellation_deadline
        item = _error(error)
        key = (phase, item["type"], item["message"])
        if key in exception_index:
            exception_index[key]["occurrences"] += 1
        else:
            item.update({"phase": phase, "occurrences": 1})
            parent_exceptions.append(item)
            exception_index[key] = item
        if parent_error is None:
            parent_error = "parent " + phase + " failure: " + item["message"]
        if cancellation_deadline is None:
            cancellation_deadline = time.monotonic() + _CLEANUP_SECONDS + 5.0

    def forward():
        nonlocal forwarded, cancellation_deadline
        if cancellation_deadline is None:
            cancellation_deadline = time.monotonic() + _CLEANUP_SECONDS + 5.0
        if supervisor_fd is not None and not forwarded:
            try:
                signal.pidfd_send_signal(supervisor_fd, signal.SIGTERM, None, 0)
            except ProcessLookupError:
                pass
            forwarded = True

    def close_slot(name, descriptor):
        if descriptor is not None:
            try:
                os.close(descriptor)
            except BaseException as error:
                remember(error, "close " + name)

    try:
        if not isinstance(argv, (tuple, list)) or not argv:
            raise ValueError("argv must be a nonempty sequence")
        normalized = [os.fspath(value) for value in argv]
        if any(not isinstance(value, str) or "\x00" in value for value in normalized):
            raise ValueError("argv must contain NUL-free strings")
        if not os.path.isabs(normalized[0]):
            raise ValueError("argv[0] must be an absolute executable path")
        timeout = float(timeout_seconds)
        if not math.isfinite(timeout) or timeout <= 0:
            raise ValueError("timeout must be finite and positive")
        receipt = _empty(normalized, timeout)
        _capabilities()
        stdout_file_handle.flush()
        stderr_file_handle.flush()
        stdout_fd, stderr_fd = stdout_file_handle.fileno(), stderr_file_handle.fileno()
        out_info, err_info = os.fstat(stdout_fd), os.fstat(stderr_fd)
        if (not stat.S_ISREG(out_info.st_mode) or not stat.S_ISREG(err_info.st_mode)
                or (out_info.st_dev, out_info.st_ino) == (err_info.st_dev, err_info.st_ino)):
            raise ValueError("distinct regular stdout/stderr file handles required")
        blocked = set(signal.valid_signals()) - {signal.SIGKILL, signal.SIGSTOP}
        original_mask = signal.pthread_sigmask(signal.SIG_BLOCK, blocked)
        for number in (signal.SIGINT, signal.SIGTERM):
            old_handlers[number] = signal.getsignal(number)
            signal.signal(number, interrupted)
        read_fd, write_fd = os.pipe2(os.O_CLOEXEC)
        start_read, start_write = os.pipe2(os.O_CLOEXEC)
        reserved_fd = os.open("/dev/null", os.O_RDONLY | os.O_CLOEXEC)
        supervisor_pid = os.fork()
        if supervisor_pid == 0:
            try:
                _fork_entry(normalized, stdout_fd, stderr_fd, timeout, parent_pid,
                            original_mask, read_fd, write_fd, start_read, start_write)
            except BaseException:
                pass
            finally:
                os._exit(126)
        os.close(write_fd)
        write_fd = None
        os.close(start_read)
        start_read = None
        os.close(reserved_fd)
        reserved_fd = None
        supervisor_fd = os.pidfd_open(supervisor_pid, 0)
        supervisor_identity = _identity(supervisor_pid)
        if supervisor_identity["ppid"] != parent_pid:
            raise RuntimeError("supervisor parent identity differs")
        os.set_blocking(read_fd, False)
        signal.pthread_sigmask(signal.SIG_SETMASK, original_mask)
        if parent_signals:
            forward()
        else:
            _write_all(start_write, b"G")
    except BaseException as error:
        remember(error, "setup")
        if supervisor_pid is None:
            receipt["status"] = "REJECTED"
            receipt["error"] = _error(error)["message"]
            receipt["cleanup_complete"] = True
            receipt["all_owned_children_reaped"] = True
            receipt["all_child_stream_descriptors_closed"] = True
    finally:
        close_slot("start-write", start_write)
        start_write = None
        if supervisor_pid is not None:
            close_slot("receipt-write", write_fd)
            write_fd = None
            close_slot("start-read", start_read)
            start_read = None
            close_slot("reserved", reserved_fd)
            reserved_fd = None
        if original_mask is not None:
            try:
                signal.pthread_sigmask(signal.SIG_SETMASK, original_mask)
            except BaseException as error:
                remember(error, "restore mask before receive")

    if supervisor_pid is not None:
        deadline = started_at + timeout + _CLEANUP_SECONDS + 15.0
        poller = None
        try:
            if supervisor_fd is None:
                supervisor_fd = os.pidfd_open(supervisor_pid, 0)
            if read_fd is not None:
                os.set_blocking(read_fd, False)
                poller = select.poll()
                poller.register(read_fd, select.POLLIN | select.POLLHUP | select.POLLERR)
        except BaseException as error:
            remember(error, "receiver setup")
        while True:
            # Independent boundaries ensure poll/read failure cannot skip
            # identity capture, waitpid, or the monotonic deadline.
            try:
                if parent_signals or parent_exceptions:
                    forward()
            except BaseException as error:
                remember(error, "forward")
            if supervisor_identity is None and wait_status is None:
                try:
                    supervisor_identity = _identity(supervisor_pid)
                    if supervisor_identity["ppid"] != parent_pid:
                        supervisor_identity = None
                        raise RuntimeError("supervisor ownership differs during receive")
                except BaseException as error:
                    remember(error, "supervisor identity")
            if not eof and read_fd is not None:
                try:
                    block = os.read(read_fd, 65536)
                    if block:
                        total_received += len(block)
                        retain = min(len(block), max(0, _RECEIPT_LIMIT + 8 - len(data)))
                        data.extend(block[:retain])
                        if retain != len(block):
                            remember(RuntimeError("receipt exceeded framing bound"), "read")
                    else:
                        eof = True
                except BlockingIOError:
                    pass
                except BaseException as error:
                    remember(error, "read")
            if wait_status is None:
                try:
                    pid, status = os.waitpid(supervisor_pid, os.WNOHANG)
                    if pid == supervisor_pid:
                        wait_status = status
                except BaseException as error:
                    remember(error, "reap")
            if eof and wait_status is not None:
                receiver_complete = True
                break
            now = time.monotonic()
            active_deadline = min(deadline, cancellation_deadline) if cancellation_deadline else deadline
            if now >= active_deadline:
                parent_error = parent_error or "supervisor exceeded timeout and cleanup budget"
                try:
                    forward()
                except BaseException as error:
                    remember(error, "deadline forward")
                break
            try:
                if poller is not None:
                    poller.poll(20)
                else:
                    time.sleep(0.02)
            except BaseException as error:
                remember(error, "poll")
                try:
                    time.sleep(0.02)
                except BaseException as nested:
                    remember(nested, "poll recovery")

    # Normal and exceptional setup paths share the same final decoder.
    if supervisor_pid is not None:
        try:
            decoded, evidence, decode_error = _decode_receipt(
                data, total_received, supervisor_pid, supervisor_identity)
            if decoded is not None:
                receipt = decoded
            receipt.update(evidence)
            if decode_error:
                parent_error = parent_error or decode_error
            if not receiver_complete:
                parent_error = parent_error or "incomplete supervisor receipt or terminal state"
        except BaseException as error:
            remember(error, "decode")

    if original_mask is not None:
        try:
            signal.pthread_sigmask(signal.SIG_BLOCK, {signal.SIGINT, signal.SIGTERM})
        except BaseException as error:
            remember(error, "block restore")
    for name, descriptor in (("receipt-read", read_fd), ("receipt-write", write_fd),
                             ("supervisor-pidfd", supervisor_fd),
                             ("start-read", start_read), ("start-write", start_write),
                             ("reserved", reserved_fd)):
        close_slot(name, descriptor)
    if original_mask is not None:
        try:
            pending = signal.sigpending() & {signal.SIGINT, signal.SIGTERM}
            while pending:
                number = signal.sigwait(pending)
                parent_signals.append({"number": int(number), "name": signal.Signals(number).name})
                pending = signal.sigpending() & {signal.SIGINT, signal.SIGTERM}
            for number, handler in old_handlers.items():
                signal.signal(number, handler)
            signal.pthread_sigmask(signal.SIG_SETMASK, original_mask)
        except BaseException as error:
            remember(error, "restore caller signals")
    receipt["parent_signals"] = parent_signals
    receipt["parent_exceptions"] = parent_exceptions
    receipt["parent_signal_forwarded_to_supervisor"] = forwarded
    receipt["supervisor_pid"] = supervisor_pid
    receipt["supervisor_identity_seen_by_parent"] = supervisor_identity
    receipt["supervisor_reaped"] = wait_status is not None
    receipt["supervisor_exit_code"] = None if wait_status is None else os.waitstatus_to_exitcode(wait_status)
    receipt["receipt_pipe_eof"] = eof
    receipt["parent_seconds"] = time.monotonic() - started_at
    receipt["interrupted"] = bool(receipt.get("interrupted") or parent_signals
                                  or (supervisor_pid is not None and parent_exceptions))
    if parent_error:
        receipt["error"] = parent_error
    if receipt["status"] != "REJECTED":
        passed = (receipt["status"] == "PASS" and not parent_error
                  and not receipt["interrupted"] and not parent_exceptions
                  and receipt["supervisor_reaped"] and receipt["supervisor_exit_code"] == 0
                  and eof and receipt["cleanup_complete"] and receipt["all_owned_children_reaped"]
                  and receipt["all_child_stream_descriptors_closed"])
        receipt["status"] = "PASS" if passed else "FAIL"
    return receipt
