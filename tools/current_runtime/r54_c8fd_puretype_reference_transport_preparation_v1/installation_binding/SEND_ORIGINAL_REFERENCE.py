import hashlib
import json
import os
import resource
import signal
import stat
import sys
import traceback

SOURCE = {
    "host": "desktop",
    "path": "/data/HeptaTorch_PureType16554_Complete_r130_v1.zip",
    "bytes": 11629329,
    "sha256": "6ca6140625b359e96c0f87061a7bde9a71668e863113cdfe1069f08fae227ef0",
    "version": "2067:55488:11629329:1797553273764159473:1797553273764159473",
    "mode": 420,
    "uid": 1000,
    "gid": 1000,
    "link_count": 1,
}


def need(ok, why):
    if not ok:
        raise ValueError(why)


def stable(st):
    return (st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns,
            st.st_ctime_ns, st.st_mode, st.st_uid, st.st_gid, st.st_nlink)


def read_version(st):
    return ":".join(str(x) for x in stable(st)[:5])


def plain_parent(path):
    need(path.startswith("/") and "//" not in path, "absolute plain source")
    parts = path.split("/")[1:]
    need(parts and all(x not in ("", ".", "..") for x in parts), "plain source components")
    fd = os.open("/", os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        for part in parts[:-1]:
            nxt = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
            os.close(fd)
            fd = nxt
        return fd, parts[-1]
    except BaseException:
        os.close(fd)
        raise


def expected_stat(st, expected):
    need(stat.S_ISREG(st.st_mode), "source is a regular file")
    need(st.st_nlink == expected["link_count"] == 1, "source has one link")
    need(st.st_size == expected["bytes"], "source whole size")
    need(stat.S_IMODE(st.st_mode) == expected["mode"], "source exact mode")
    need(st.st_uid == expected["uid"] and st.st_gid == expected["gid"], "source owner and group")
    need(read_version(st) == expected["version"], "source immutable-read version")


def read_pass(fd, expected, output=None):
    digest = hashlib.sha256()
    total = 0
    while True:
        block = os.read(fd, 65536)
        if not block:
            break
        total += len(block)
        need(total <= expected["bytes"], "source length did not grow")
        digest.update(block)
        if output is not None:
            view = memoryview(block)
            while view:
                n = output.write(view)
                need(type(n) is int and 0 < n <= len(view), "complete raw stream write")
                view = view[n:]
    result = {"bytes": total, "sha256": digest.hexdigest()}
    need(result == {k: expected[k] for k in ("bytes", "sha256")}, "complete original source bytes")
    return result


def send_original(expected, output):
    parent, name = plain_parent(expected["path"])
    fd = None
    try:
        before_path = os.stat(name, dir_fd=parent, follow_symlinks=False)
        expected_stat(before_path, expected)
        fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW, dir_fd=parent)
        before_fd = os.fstat(fd)
        need(stable(before_fd) == stable(before_path), "same opened original source")
        first = read_pass(fd, expected)
        middle = os.fstat(fd)
        need(stable(before_fd) == stable(middle) == stable(os.stat(name, dir_fd=parent, follow_symlinks=False)), "stable first complete source read")
        need(os.lseek(fd, 0, os.SEEK_SET) == 0, "rewind same source descriptor")
        second = read_pass(fd, expected, output)
        output.flush()
        after_fd = os.fstat(fd)
        after_path = os.stat(name, dir_fd=parent, follow_symlinks=False)
        need(stable(before_fd) == stable(after_fd) == stable(after_path), "stable second complete source read")
        current_parent, current_name = plain_parent(expected["path"])
        try:
            need(stable(os.stat(current_name, dir_fd=current_parent, follow_symlinks=False)) == stable(before_fd), "source path still resolves to the same original file")
        finally:
            os.close(current_parent)
        return {"schema": "r54.c8fd.puretype.original-reference-source-stream.v1",
                "status": "PASS_COMPLETE_ORIGINAL_BYTES_STREAMED_ONLY",
                "source": expected, "before": list(stable(before_fd)),
                "after": list(stable(after_fd)), "first_complete_read": first,
                "second_complete_stream": second, "both_reads_reached_EOF": True,
                "source_open_mode": "read_only", "archive_reconstructed": False,
                "oracle_executed": False, "native_qualification_transferred": False}
    finally:
        if fd is not None:
            os.close(fd)
        os.close(parent)


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (10, 10))
    resource.setrlimit(resource.RLIMIT_AS, (134217728, 134217728))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    os.setpriority(os.PRIO_PROCESS, 0, 19)
    signal.alarm(25)
    try:
        result = send_original(SOURCE, sys.stdout.buffer)
        sys.stderr.write(json.dumps(result, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n")
        sys.stderr.flush()
    except BaseException as exc:
        sys.stderr.write(json.dumps({"status": "FAIL_ORIGINAL_REFERENCE_SOURCE_STREAM",
                                    "error": {"type": type(exc).__name__, "text": str(exc)},
                                    "traceback": traceback.format_exc()}, sort_keys=True) + "\n")
        sys.stderr.flush()
        raise


if __name__ == "__main__":
    main()
