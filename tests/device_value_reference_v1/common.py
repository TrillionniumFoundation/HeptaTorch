"""Whole original native-reference byte, process and mapped-library helpers."""
import hashlib
import importlib.util
import json
from pathlib import Path
import stat


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def dump(path, value):
    with Path(path).open("x") as stream:
        stream.write(canonical(value) + "\n")


class Inputs:
    def __init__(self):
        self.files = {}

    def read(self, path, expected=None):
        path = Path(path).resolve(strict=True)
        before = path.stat()
        need(stat.S_ISREG(before.st_mode), "complete ordinary reference input")
        raw = path.read_bytes()
        after = path.stat()
        fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns",
                  "st_ctime_ns", "st_nlink")
        fact = identity(raw)
        need(len(raw) == before.st_size
             and all(getattr(before, key) == getattr(after, key) for key in fields),
             "complete reference input remains stable through read: " + str(path))
        need(expected is None or all(fact[key] == value for key, value in expected.items()),
             "complete pinned reference input: " + str(path))
        need(str(path) not in self.files or self.files[str(path)] == fact,
             "repeated whole reference input remains unchanged: " + str(path))
        self.files[str(path)] = fact
        return raw

    def json(self, path, expected=None):
        return json.loads(self.read(path, expected))

    def recheck(self):
        for path, fact in list(self.files.items()):
            self.read(path, fact)
        return dict(self.files)


def module(path, expected, inputs, name):
    raw = inputs.read(path, expected)
    specification = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(specification)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    need(inputs.read(path, expected) == raw, "whole original support source stable during load")
    return result


def completed(receipt, directory, inputs, empty_stderr):
    directory = Path(directory).resolve(strict=True)
    need(receipt["started"] is True and receipt["exit_code"] == 0
         and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
         and receipt["forced_cleanup"] is False and not receipt.get("timed_out")
         and not receipt.get("execution_error")
         and not receipt["cleanup_errors"] and not receipt["running_descendants_after_cleanup"]
         and not receipt["terminated_process_groups"],
         "complete owned reference process ended with both EOFs and no cleanup")
    for channel in ("stdout", "stderr"):
        inputs.read(directory / ("runner." + channel),
                    dict(bytes=receipt[channel + "_bytes"], sha256=receipt[channel + "_sha256"]))
    if empty_stderr:
        need(inputs.read(directory / "runner.stderr") == b"", "complete successful reference stderr")
    need(inputs.json(directory / "runner.json") == receipt, "whole original process receipt")
    return identity(inputs.read(directory / "runner.json"))


def mapped_libraries(directory, torch_root, anchor, inputs):
    reports = []
    for label in ("before", "after"):
        raw = inputs.read(directory / ("maps-" + label + ".txt"))
        mappings, official = [], {}
        for line in raw.decode().splitlines():
            parts = line.split(maxsplit=5)
            need(len(parts) >= 5, "complete actual process map line")
            if len(parts) != 6 or not parts[5].startswith("/"):
                continue
            name = parts[5]
            need(not name.endswith(" (deleted)"), "mapped reference file remains present")
            path = Path(name).resolve(strict=True)
            need(str(path) == name, "ordinary canonical actual reference map path")
            fact = identity(inputs.read(path))
            member = None
            if path.is_relative_to(torch_root):
                member = "torch/" + path.relative_to(torch_root).as_posix()
                need(member in anchor["members"] and anchor["members"][member]["kind"] == "file"
                     and all(fact[key] == anchor["members"][member][key] for key in ("bytes", "sha256")),
                     "actual mapped official library equals the complete private wheel anchor")
                official[member] = fact
            elif path.name.startswith(("libtorch", "libc10")):
                raise ValueError("Torch library mapped outside the complete private installation")
            mappings.append(dict(line=line, path=str(path), member=member, **fact))
        need({"torch/lib/libtorch_cpu.so", "torch/lib/libc10.so"} <= set(official),
             "both actual fixed ATen implementation and c10 library are mapped")
        reports.append(dict(phase=label, maps=identity(raw), mappings=mappings, official=official))
    need(reports[0]["official"] == reports[1]["official"],
         "same complete official native libraries before and after all calls")
    return reports
