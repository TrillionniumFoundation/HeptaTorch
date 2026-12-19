"""Shared bounded source admission and original process-tree supervision."""
import hashlib
import json
import os
from pathlib import Path
import platform
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = ROOT / "tools/current_runtime/linker_image16_object_stream_v1"
CONFIG = HERE / "contract.json"
MIB = 1 << 20


def need(ok, why):
    if not ok:
        raise ValueError(why)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def physical(info):
    return {key: getattr(info, key) for key in
            ("st_dev", "st_ino", "st_mode", "st_size", "st_nlink", "st_mtime_ns", "st_ctime_ns")}


def read(path, maximum=32 << 20):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path, "canonical complete input path")
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        before = os.fstat(fd)
        need(stat.S_ISREG(before.st_mode) and 0 <= before.st_size <= maximum,
             "bounded ordinary complete input")
        chunks, total = [], 0
        while True:
            block = os.read(fd, min(65536, maximum + 1 - total))
            if not block:
                break
            total += len(block)
            need(total <= maximum, "entire input byte bound")
            chunks.append(block)
        need(physical(os.fstat(fd)) == physical(before)
             and physical(path.lstat()) == physical(before), "stable input through EOF")
        raw = b"".join(chunks)
        need(len(raw) == before.st_size, "entire regular input EOF")
        return raw, physical(before)
    finally:
        os.close(fd)


def duplicate_free(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON object key")
        result[key] = value
    return result


def parse(raw):
    return json.loads(raw, object_pairs_hook=duplicate_free,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))


def config():
    raw, _ = read(CONFIG, MIB)
    value = parse(raw)
    need(value["schema"] == "heptatorch.linker-image16.object-stream-native-contract.v1",
         "isolated native contract schema")
    return value


def save(path, value):
    path = Path(path)
    raw = (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    with path.open("xb") as stream:
        stream.write(raw)
    return identity(raw)


def fixed(path, pin):
    raw, facts = read(path)
    need(identity(raw) == pin, "whole fixed input identity: " + str(path))
    return raw, facts


def load(path, pin, name):
    raw, _ = fixed(path, pin)
    module = types.ModuleType(name)
    module.__file__ = str(Path(path).resolve(strict=True))
    exec(compile(raw, module.__file__, "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def environment():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "CPython -I -S -B with assertions")
    need(platform.python_implementation() == "CPython" and sys.version_info[:2] == (3, 12)
         and sys.platform == "linux" and platform.machine() == "x86_64",
         "fixed CPython3.12 Linux x86_64 execution environment")


def verify(baseline, upstream):
    cfg = config()
    baseline, upstream = Path(baseline).resolve(strict=True), Path(upstream).resolve(strict=True)
    groups = (("baseline", baseline, cfg["baseline_inputs"]),
              ("current", ROOT, cfg["current_inputs"]))
    records = {}
    for label, base, pins in groups:
        for relative, pin in sorted(pins.items()):
            raw, facts = fixed(base / relative, pin)
            records[label + "/" + relative] = dict(path=str(base / relative), identity=identity(raw),
                                                    physical=facts)
    raw, facts = read(CONFIG, MIB)
    records["current-contract"] = dict(path=str(CONFIG), identity=identity(raw), physical=facts)
    workflow = ROOT / cfg["workflow_path"]
    raw, facts = read(workflow, MIB)
    records["current-workflow"] = dict(path=str(workflow), identity=identity(raw), physical=facts,
                                       binding="published GitHub head; no circular contract/workflow pin")
    up_contract = upstream / "docs/HIA_SELFHOST_CORE_SUPPORT.json"
    raw, facts = fixed(up_contract, cfg["upstream_contract"])
    records["upstream-contract"] = dict(path=str(up_contract), identity=identity(raw), physical=facts)
    return records


def supervise(baseline, label, command, output, timeout=1800):
    cfg = config()
    module = load(Path(baseline) / "tests/current_runtime_process.py",
                  cfg["baseline_inputs"]["tests/current_runtime_process.py"],
                  "stream_linker_original_process_tree")
    destination = Path(output) / "processes" / label
    destination.mkdir(parents=True, exist_ok=False)
    receipt = module.execute([str(part) for part in command], destination, timeout,
                             cwd=ROOT, mirror_stderr=False)
    need(receipt["started"] and receipt["exit_code"] == 0
         and receipt["stdout_EOF"] and receipt["stderr_EOF"]
         and not receipt["forced_cleanup"] and not receipt.get("timed_out", False)
         and not receipt.get("execution_error") and not receipt["cleanup_errors"]
         and not receipt["running_descendants_after_cleanup"],
         "complete successful original supervised phase: " + label)
    return receipt


def python(script, *args):
    return [sys.executable, "-I", "-S", "-B", str(script), *[str(arg) for arg in args]]
