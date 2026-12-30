import hashlib
import json
import os
import resource
import signal
import stat
import subprocess
import sys
import time
import traceback

H = "/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1"
ROOT = H + "/r54-c8fd-puretype-contract-v1"
CONTROLS = H + "/r54-c8fd-puretype-reference-transport-controls-v1"
OUTPUT = H + "/r54-c8fd-puretype-reference-transport-actual-v1"
SOURCE = {"host": "desktop", "path": "/data/HeptaTorch_PureType16554_Complete_r130_v1.zip",
          "bytes": 11629329, "sha256": "6ca6140625b359e96c0f87061a7bde9a71668e863113cdfe1069f08fae227ef0",
          "version": "2067:55488:11629329:1797553273764159473:1797553273764159473",
          "mode": 420, "uid": 1000, "gid": 1000, "link_count": 1}
SENDER = {"path": CONTROLS + "/SEND_ORIGINAL_REFERENCE.py", "bytes": 5364,
          "sha256": "dbd5731cd37f770975552d0c8a336b5dc085a02b572e98ae5eb359b307883393"}
TARGET = {"path": ROOT + "/reference-input/reference.zip", "bytes": SOURCE["bytes"], "sha256": SOURCE["sha256"]}
RESOURCES = {"cpu_seconds": 15, "wall_alarm_seconds": 30, "outer_timeout_seconds": 35,
             "memory_max_bytes": 268435456, "ssh_wait_seconds": 25, "cleanup_seconds": 3,
             "remote_cpu_seconds": 10, "remote_wall_seconds": 25, "remote_memory_bytes": 134217728}
SSH_ARGV = ["/usr/bin/ssh", "-oBatchMode=yes", "-oStrictHostKeyChecking=yes",
            "-oConnectTimeout=8", "-oServerAliveInterval=5", "-oServerAliveCountMax=2",
            "-T", "desktop-ts", "/usr/bin/python3 -I -S -B -"]


def need(ok, why):
    if not ok:
        raise ValueError(why)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")


def strict_json(raw):
    def pairs(items):
        out = {}
        for key, value in items:
            need(key not in out, "duplicate JSON key")
            out[key] = value
        return out
    def bad_constant(value):
        raise ValueError("nonfinite JSON: " + value)
    return json.loads(raw.decode("utf-8", "strict"), object_pairs_hook=pairs, parse_constant=bad_constant)


def stable(st):
    return (st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns,
            st.st_ctime_ns, st.st_mode, st.st_uid, st.st_gid, st.st_nlink)


def plain_dir(path):
    need(path.startswith("/") and "//" not in path, "absolute plain directory")
    parts = path.split("/")[1:]
    need(all(x not in ("", ".", "..") for x in parts), "plain directory components")
    fd = os.open("/", os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        for part in parts:
            nxt = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
            os.close(fd)
            fd = nxt
        return fd
    except BaseException:
        os.close(fd)
        raise


def plain_parent(path):
    parent, name = path.rsplit("/", 1)
    need(name not in ("", ".", ".."), "plain leaf")
    return plain_dir(parent), name


def absent(parent, name):
    try:
        os.stat(name, dir_fd=parent, follow_symlinks=False)
    except FileNotFoundError:
        return True
    return False


def read_complete(row, maximum=1048576):
    need(type(row) is dict and set(row) == {"path", "bytes", "sha256"}, "complete fixed row")
    need(type(row["bytes"]) is int and 0 <= row["bytes"] <= maximum, "bounded fixed whole read")
    parent, name = plain_parent(row["path"])
    fd = None
    try:
        before = os.stat(name, dir_fd=parent, follow_symlinks=False)
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "unique regular fixed input")
        need(before.st_size == row["bytes"], "fixed input size")
        fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW, dir_fd=parent)
        need(stable(before) == stable(os.fstat(fd)), "opened fixed input identity")
        chunks = []
        left = row["bytes"] + 1
        while left:
            block = os.read(fd, min(65536, left))
            if not block:
                break
            chunks.append(block)
            left -= len(block)
        raw = b"".join(chunks)
        need(pin(raw) == {k: row[k] for k in ("bytes", "sha256")}, "whole fixed input pin")
        after = os.fstat(fd)
        need(stable(before) == stable(after) == stable(os.stat(name, dir_fd=parent, follow_symlinks=False)), "stable whole fixed input")
        return raw, {"row": row, "before": list(stable(before)), "after": list(stable(after))}
    finally:
        if fd is not None:
            os.close(fd)
        os.close(parent)


def whole_fd(fd, expected):
    need(os.lseek(fd, 0, os.SEEK_SET) == 0, "rewind owned destination")
    digest = hashlib.sha256()
    total = 0
    while True:
        block = os.read(fd, 65536)
        if not block:
            break
        total += len(block)
        need(total <= expected["bytes"], "destination cannot exceed original")
        digest.update(block)
    result = {"bytes": total, "sha256": digest.hexdigest()}
    need(result == {k: expected[k] for k in ("bytes", "sha256")}, "complete destination equals original bytes")
    return result


def put(parent, name, raw):
    need("/" not in name and name not in ("", ".", ".."), "owned artifact leaf")
    fd = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=parent)
    try:
        view = memoryview(raw)
        while view:
            n = os.write(fd, view)
            need(n > 0, "complete artifact write")
            view = view[n:]
        os.fsync(fd)
    finally:
        os.close(fd)
    os.fsync(parent)
    return {"path": OUTPUT + "/" + name, **pin(raw)}


def validate_request(q):
    need(type(q) is dict and q.get("ready") is True, "actual installation required before any transport")
    need(set(q) == {"schema", "ready", "controller", "sender", "source", "root", "installation_report", "target", "output", "resources"}, "exact transport request fields")
    need(q["schema"] == "r54.c8fd.puretype.original-reference-transport-request.v1", "transport request schema")
    need(q["source"] == SOURCE and q["sender"] == SENDER and q["target"] == TARGET, "exact original source, sender, and destination")
    need(q["root"] == ROOT and q["output"] == OUTPUT and q["resources"] == RESOURCES, "fixed roots and original small I/O budget")
    need(type(q["controller"]) is dict and q["controller"].get("path") == CONTROLS + "/TRANSFER_ORIGINAL_REFERENCE.py", "fixed controller location")
    need(type(q["installation_report"]) is dict and q["installation_report"].get("path") == ROOT + "/MATERIALIZATION_REPORT.json", "real installed report location")


def validate_installation(raw):
    report = strict_json(raw)
    need(report["schema"] == "r54.c8fd.puretype.complete-control-materialization.v1" and report["status"] == "PASS_EXACT_CURRENT_CONTROL_MATERIALIZATION_ONLY", "complete successful installation")
    need(report["root"] == ROOT and report["installed_fixed_files"] == 128 and report["paired_copies"] == 2, "exact installed route")
    need(report["all_launches_unbound"] is True and report["every_input_reread"] is True, "original installation complete readback")
    need(report["native_executed"] is False and report["full_contract_qualified"] is False and report["registry_changed"] is False, "installation-only boundary")
    need(type(report["python_AST_and_compile"]) is list and len(report["python_AST_and_compile"]) == 63, "all installed Python AST records")
    need(type(report["files"]) is dict and len(report["files"]) == 133, "all 128 files, two copies, two source documents, and request")
    return report


def validate_source_receipt(raw):
    need(len(raw) <= 1048576, "bounded complete remote receipt")
    value = strict_json(raw)
    need(type(value) is dict and set(value) == {"schema", "status", "source", "before", "after", "first_complete_read", "second_complete_stream", "both_reads_reached_EOF", "source_open_mode", "archive_reconstructed", "oracle_executed", "native_qualification_transferred"}, "exact complete remote receipt")
    need(value["schema"] == "r54.c8fd.puretype.original-reference-source-stream.v1" and value["status"] == "PASS_COMPLETE_ORIGINAL_BYTES_STREAMED_ONLY", "remote complete raw transfer result")
    need(value["source"] == SOURCE, "same original fixed source identity")
    need(type(value["before"]) is list and len(value["before"]) == 9 and all(type(x) is int for x in value["before"]), "complete lossless remote stat")
    need(value["before"] == value["after"], "remote original source unchanged")
    need(":".join(str(x) for x in value["before"][:5]) == SOURCE["version"], "same H fixed original read version")
    need(stat.S_ISREG(value["before"][5]) and stat.S_IMODE(value["before"][5]) == SOURCE["mode"] and value["before"][6:] == [SOURCE["uid"], SOURCE["gid"], 1], "same complete original metadata")
    expected = {k: SOURCE[k] for k in ("bytes", "sha256")}
    need(value["first_complete_read"] == value["second_complete_stream"] == expected and value["both_reads_reached_EOF"] is True, "two independent complete source passes")
    need(value["source_open_mode"] == "read_only" and value["archive_reconstructed"] is False and value["oracle_executed"] is False and value["native_qualification_transferred"] is False, "raw-copy-only source boundary")
    return value


def publish_verified(source_dir, temp_name, root, expected):
    need(absent(root, "reference-input"), "reference-input must be absent; never merge or overwrite")
    fd = os.open(temp_name, os.O_RDWR | os.O_NOFOLLOW, dir_fd=source_dir)
    reference = None
    try:
        before = os.fstat(fd)
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "owned unique raw destination")
        need(before.st_dev == os.fstat(root).st_dev, "same filesystem atomic no-replace publication")
        content = whole_fd(fd, expected)
        need(stable(before) == stable(os.fstat(fd)) == stable(os.stat(temp_name, dir_fd=source_dir, follow_symlinks=False)), "owned destination stable after full verification")
        os.fchmod(fd, 0o644)
        os.fsync(fd)
        os.mkdir("reference-input", 0o700, dir_fd=root)
        reference = os.open("reference-input", os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=root)
        need(os.listdir(reference) == [], "new reference directory is empty")
        os.link(temp_name, "reference.zip", src_dir_fd=source_dir, dst_dir_fd=reference, follow_symlinks=False)
        linked = os.stat("reference.zip", dir_fd=reference, follow_symlinks=False)
        need(linked.st_dev == before.st_dev and linked.st_ino == before.st_ino and linked.st_nlink == 2, "atomic link references exact verified bytes")
        os.unlink(temp_name, dir_fd=source_dir)
        final = os.fstat(fd)
        need(final.st_nlink == 1 and stable(final) == stable(os.stat("reference.zip", dir_fd=reference, follow_symlinks=False)), "published file has one path")
        need(whole_fd(fd, expected) == content, "complete published destination reread")
        need(stable(final) == stable(os.fstat(fd)), "published descriptor unchanged")
        os.fsync(reference)
        os.fsync(root)
        os.fsync(source_dir)
        return {"row": expected, "before": list(stable(before)), "after": list(stable(final)),
                "full_before_publish": content, "full_after_publish": content,
                "publication": "create-only hard link followed by removal of owned staging link"}
    finally:
        if reference is not None:
            os.close(reference)
        os.close(fd)


def transfer(q):
    validate_request(q)
    controller_raw, controller_before = read_complete(q["controller"])
    need(os.path.abspath(__file__) == q["controller"]["path"], "executed fixed controller")
    sender_raw, sender_before = read_complete(q["sender"])
    installed_raw, installed_before = read_complete(q["installation_report"])
    validate_installation(installed_raw)
    root = plain_dir(ROOT)
    host_root = plain_dir(H)
    out = None
    process = None
    started = time.monotonic()
    report = {"schema": "r54.c8fd.puretype.original-reference-transport-report.v1", "status": "FAIL_ORIGINAL_REFERENCE_RAW_COPY_ONLY",
              "request": q, "resources": RESOURCES, "native_executed": False, "oracle_executed": False,
              "reference_modified_or_reconstructed": False, "full_contract_qualified": False}
    try:
        root_before = os.fstat(root)
        need(absent(root, "reference-input"), "reference input absent before source transfer")
        output_name = OUTPUT.rsplit("/", 1)[1]
        need(absent(host_root, output_name), "transport evidence root is create-only")
        os.mkdir(output_name, 0o700, dir_fd=host_root)
        out = os.open(output_name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=host_root)
        put(out, "REQUEST.json", enc(q))
        partial = os.open("ARCHIVE.partial", os.O_RDWR | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=out)
        stderr = os.open("SOURCE.stderr", os.O_RDWR | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=out)
        timed_out = False
        try:
            process = subprocess.Popen(SSH_ARGV, stdin=subprocess.PIPE, stdout=partial, stderr=stderr,
                                       cwd=H, env={"PATH": "/usr/bin:/bin", "LANG": "C", "LC_ALL": "C"},
                                       close_fds=True, start_new_session=True)
            try:
                process.communicate(input=sender_raw, timeout=RESOURCES["ssh_wait_seconds"])
            except subprocess.TimeoutExpired:
                timed_out = True
                os.killpg(process.pid, signal.SIGKILL)
                process.communicate(timeout=RESOURCES["cleanup_seconds"])
            report["child"] = {"argv": SSH_ARGV, "cwd": H, "env": {"PATH": "/usr/bin:/bin", "LANG": "C", "LC_ALL": "C"},
                               "pid": process.pid, "exit_code": process.returncode, "timed_out": timed_out,
                               "stdin": pin(sender_raw), "stdout_destination": OUTPUT + "/ARCHIVE.partial",
                               "stderr_destination": OUTPUT + "/SOURCE.stderr"}
            os.fsync(partial)
            os.fsync(stderr)
            need(os.fstat(stderr).st_size <= 1048576, "bounded complete source stderr")
            os.lseek(stderr, 0, os.SEEK_SET)
            receipt_raw = os.read(stderr, 1048577)
            need(os.read(stderr, 1) == b"", "complete source stderr EOF")
            report["source_receipt"] = {"path": OUTPUT + "/SOURCE.stderr", **pin(receipt_raw)}
            need(not timed_out and process.returncode == 0, "one complete original-source reader child exited zero")
            report["source"] = validate_source_receipt(receipt_raw)
            report["target_full_prepublication"] = whole_fd(partial, TARGET)
        finally:
            if process is not None and process.poll() is None:
                os.killpg(process.pid, signal.SIGKILL)
                process.wait(timeout=RESOURCES["cleanup_seconds"])
            os.close(stderr)
            os.close(partial)
        inputs = [(q["controller"], controller_raw, controller_before),
                  (q["sender"], sender_raw, sender_before),
                  (q["installation_report"], installed_raw, installed_before)]
        report["complete_control_and_installation_rereads"] = []
        for row, expected, first in inputs:
            raw, last = read_complete(row)
            need(raw == expected and first["before"] == last["after"], "whole control and installation unchanged")
            report["complete_control_and_installation_rereads"].append({"initial": first, "final": last})
        checked_root = plain_dir(ROOT)
        try:
            need((os.fstat(checked_root).st_dev, os.fstat(checked_root).st_ino) == (root_before.st_dev, root_before.st_ino), "same installed root before publication")
        finally:
            os.close(checked_root)
        report["destination"] = publish_verified(out, "ARCHIVE.partial", root, TARGET)
        target_raw, target_read = read_complete(TARGET, SOURCE["bytes"])
        need(pin(target_raw) == {k: SOURCE[k] for k in ("bytes", "sha256")}, "full final target read through its exact path")
        report["destination_complete_final_read"] = target_read
        report["elapsed_seconds"] = time.monotonic() - started
        report["status"] = "PASS_COMPLETE_ORIGINAL_REFERENCE_RAW_COPY_ONLY"
        rr = put(out, "REPORT.json", enc(report))
        print(json.dumps({"status": report["status"], "report": rr, "target": TARGET,
                          "full_contract_qualified": False}, sort_keys=True), flush=True)
        return report
    except BaseException as exc:
        report["error"] = {"type": type(exc).__name__, "text": str(exc), "traceback": traceback.format_exc()}
        report["elapsed_seconds"] = time.monotonic() - started
        if out is not None and absent(out, "FAILURE.json"):
            put(out, "FAILURE.json", enc(report))
        raise
    finally:
        if out is not None:
            os.close(out)
        os.close(host_root)
        os.close(root)


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (RESOURCES["cpu_seconds"], RESOURCES["cpu_seconds"]))
    resource.setrlimit(resource.RLIMIT_AS, (RESOURCES["memory_max_bytes"], RESOURCES["memory_max_bytes"]))
    resource.setrlimit(resource.RLIMIT_FSIZE, (SOURCE["bytes"] + 1048576, SOURCE["bytes"] + 1048576))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    def alarm(signum, frame):
        raise TimeoutError("original small I/O wall alarm")
    signal.signal(signal.SIGALRM, alarm)
    signal.alarm(RESOURCES["wall_alarm_seconds"])
    raw = sys.stdin.buffer.read(65537)
    need(len(raw) <= 65536, "bounded explicit request")
    transfer(strict_json(raw))


if __name__ == "__main__":
    main()
