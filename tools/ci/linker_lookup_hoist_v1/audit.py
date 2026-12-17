"""Complete actual-process records for the HIA linker lookup experiment."""
import hashlib
import json
import os
from pathlib import Path
import signal
import stat
import subprocess
import time
import traceback

FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")


def need(ok, why):
    if not ok:
        raise ValueError(why)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def save(path, value):
    raw = (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    Path(path).write_bytes(raw)
    need(Path(path).read_bytes() == raw, "complete JSON output readback")


def read(path):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path, "canonical original input path")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "single-link regular input")
    raw = path.read_bytes()
    after = path.lstat()
    need(all(getattr(before, k) == getattr(after, k) for k in FIELDS), "whole input stable while read")
    return raw, dict(**identity(raw), mode=stat.S_IMODE(after.st_mode),
                     physical={k: getattr(after, k) for k in FIELDS})


class Audit:
    def __init__(self, output):
        self.output = Path(output).resolve()
        self.output.mkdir(parents=True, exist_ok=False)
        self.inputs = {}
        self.processes = []
        self.births = set()

    def bind(self, path, digest=None):
        path = Path(path).absolute()
        raw, fact = read(path)
        need(digest is None or fact["sha256"] == digest, "complete pinned input " + str(path))
        need(self.inputs.setdefault(str(path), fact) == fact, "entire repeated input identity")
        return raw

    def retain(self, name, raw, mode=0o600):
        path = self.output / name
        path.parent.mkdir(parents=True, exist_ok=True)
        need(not path.exists(), "fresh original output path: " + name)
        path.write_bytes(raw)
        path.chmod(mode)
        need(path.read_bytes() == raw, "whole retained original output")
        return path

    def stable(self):
        for name, original in list(self.inputs.items()):
            _, actual = read(name)
            need(actual == original, "complete original input unchanged: " + name)
        return True

    def native(self, label, tool, raw, deadline):
        need(type(deadline) is int and deadline in (30, 120), "declared original/native build deadline")
        directory = self.output / "processes" / label
        directory.mkdir(parents=True, exist_ok=False)
        tool = Path(tool).resolve(strict=True)
        tool_raw = self.bind(tool)
        request_path = directory / "input.bin"
        request_path.write_bytes(raw)
        request_path.chmod(0o400)
        self.bind(request_path, sha(raw))
        row = dict(label=label, argv=[str(tool)], environment={"PATH": ""},
                   shell=False, cwd=str(self.output), tool=identity(tool_raw),
                   input=identity(raw), deadline_seconds=deadline,
                   started=False, exit_code=None, stdout_EOF=False, stderr_EOF=False,
                   timed_out=False, actual_executable_observed=False)
        self.processes.append(row)
        save(directory / "request.json", row)
        started, child, stdout, stderr = time.monotonic(), None, b"", b""
        try:
            child = subprocess.Popen([str(tool)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                stderr=subprocess.PIPE, cwd=self.output, env={"PATH": ""}, start_new_session=True)
            row.update(started=True, pid=child.pid)
            birth = Path("/proc/%d/stat" % child.pid).read_bytes()
            fields = birth[birth.rfind(b")") + 2:].split()
            need(int(birth.split(b" ", 1)[0]) == child.pid
                 and int(fields[1]) == os.getpid(), "actual independent child birth and parent")
            start_ticks = int(fields[19])
            need((child.pid, start_ticks) not in self.births, "new actual process identity")
            self.births.add((child.pid, start_ticks))
            (directory / "birth.proc-stat.bin").write_bytes(birth)
            row.update(start_ticks=start_ticks, parent_pid=os.getpid(), birth=identity(birth))
            actual = Path("/proc/%d/exe" % child.pid).read_bytes()
            need(actual == tool_raw, "entire actual kernel-selected executable")
            (directory / "actual-exe.bin").write_bytes(actual)
            row.update(actual_executable_observed=True, actual_proc_exe=identity(actual))
            try:
                stdout, stderr = child.communicate(raw, timeout=deadline)
            except subprocess.TimeoutExpired:
                row["timed_out"] = True
                os.killpg(child.pid, signal.SIGKILL)
                stdout, stderr = child.communicate()
            row.update(exit_code=child.returncode, stdout_EOF=True, stderr_EOF=True)
            need(self.bind(tool) == tool_raw and request_path.read_bytes() == raw,
                 "whole executable and input unchanged after actual child terminal")
            return stdout, stderr, row
        except BaseException:
            row["error"] = traceback.format_exc()
            if child is not None:
                if child.poll() is None:
                    os.killpg(child.pid, signal.SIGKILL)
                    row["forced_cleanup"] = True
                stdout, stderr = child.communicate()
                row.update(exit_code=child.returncode, stdout_EOF=True, stderr_EOF=True)
            raise
        finally:
            (directory / "stdout.bin").write_bytes(stdout)
            (directory / "stderr.bin").write_bytes(stderr)
            row.update(stdout=identity(stdout), stderr=identity(stderr),
                       elapsed_seconds=time.monotonic() - started)
            save(directory / "terminal.json", row)

    def custody(self):
        rows = {}
        for path in sorted(self.output.rglob("*")):
            if path.is_dir():
                continue
            need(not path.is_symlink(), "no symlink in original output population")
            raw, fact = read(path)
            name = str(path.relative_to(self.output))
            need(name != "custody.json", "custody finalization happens once")
            rows[name] = fact
        for name, original in rows.items():
            _, fact = read(self.output / name)
            need(fact == original, "whole original output population stable during finalization")
        record = dict(schema="heptatorch.linker-lookup-hoist.complete-original-custody.v1",
            files=rows, file_count=len(rows), complete_bytes=sum(x["bytes"] for x in rows.values()),
            every_original_read_twice=True, self_exclusions=["custody.json"])
        save(self.output / "custody.json", record)
        return record
