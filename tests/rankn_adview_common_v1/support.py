#!/usr/bin/env python3
"""Fixed original gates and transparent common-runtime opcode mapping."""
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
MANIFEST_SHA = "d656497b0ce88a428407499feb7e43d322eb25961d8adcc33054fb2b56334daa"
BUILD_READER_SHA = "d877a17477bd8f268bfcdb31e03127f327934d6cbf537e2c11c2bce54bc336fd"
SOURCE_SHA = "958c40ceb7b00375969383b07f8d493b83082687b0a1926989bd3376f91f834a"
NATIVE_SHA = "e14f453f038d1eefac99f7f2f0ed2260a622b1ae782400106e6a5943743e5ae9"
OPCODES = {163: 201, 164: 202, 165: 211}


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(path):
    path = Path(path)
    need(path.is_file() and not path.is_symlink(), "ordinary complete input: " + str(path))
    before = path.stat()
    raw = path.read_bytes()
    after = path.stat()
    fields = lambda row: (row.st_dev, row.st_ino, row.st_size, row.st_mode,
                          row.st_mtime_ns, row.st_ctime_ns, row.st_nlink)
    need(fields(before) == fields(after), "stable complete file: " + str(path))
    return dict(bytes=len(raw), sha256=sha(raw))


def original_inventory():
    raw = (HERE / "original-manifest.json").read_bytes()
    need(sha(raw) == MANIFEST_SHA, "entire fixed original-source manifest")
    manifest = json.loads(raw)
    rows = manifest["files"]
    root = HERE / "original"
    need(set(str(path.relative_to(root)) for path in root.rglob("*") if path.is_file()) == set(rows),
         "complete original source and reference population")
    for name, expected in rows.items():
        path = root / name
        need(identity(path) == {key: expected[key] for key in ("bytes", "sha256")},
             "whole unchanged original source: " + name)
        content = path.read_bytes()
        blob = b"blob " + str(len(content)).encode() + b"\0" + content
        need(hashlib.sha1(blob).hexdigest() == expected["git_blob_sha1"],
             "complete original repository Git blob: " + name)
    return manifest


def load(path, name):
    path = Path(path)
    result = types.ModuleType(name)
    result.__file__ = str(path)
    sys.modules[name] = result
    exec(compile(path.read_bytes(), str(path), "exec", dont_inherit=True, optimize=0),
         result.__dict__)
    return result


def framework():
    original_inventory()
    sys.path.insert(0, str(HERE / "original"))
    import native
    import cases
    import gate
    import adview_observer
    wire, _ = native.framework()
    return types.SimpleNamespace(native=native, cases=cases, gate=gate,
                                 observe=adview_observer, wire=WireAdapter(wire))


class WireAdapter:
    """Only wire opcode words change; original packet payloads and predicates do not."""
    def __init__(self, original):
        self.original = original
        self.reverse = {target: source for source, target in OPCODES.items()}

    def __getattr__(self, name):
        return getattr(self.original, name)

    def packet(self, commands):
        remapped = [(OPCODES.get(command[0], command[0]), *command[1:])
                    for command in commands]
        return self.original.packet(remapped)

    def parse(self, raw):
        status, records = self.original.parse(raw)
        return status, [{**record, "opcode": self.reverse.get(record["opcode"], record["opcode"])}
                        for record in records]


def bind(repository, build_report, binary):
    path = Path(repository) / "tests/rankn_adview_common_v1/build_binding.py"
    need(identity(path)["sha256"] == BUILD_READER_SHA, "whole current complete build reader")
    module = load(path, "common_adview_complete_build_binding")
    result = module.bind_current(build_report, binary)
    need(result["source_sha256"] == SOURCE_SHA and result["native_sha256"] == NATIVE_SHA
         and result["functions"] == 1972, "exact common runtime under test")
    return result


def file_record(path):
    path = Path(path)
    expected = identity(path)
    s = path.stat()
    need(stat.S_ISREG(s.st_mode) and s.st_nlink == 1, "ordinary single-link raw evidence")
    return dict(**expected, mode=stat.S_IMODE(s.st_mode),
                physical_metadata=[s.st_dev, s.st_ino, s.st_size, s.st_mode,
                                   s.st_mtime_ns, s.st_ctime_ns, s.st_nlink])


def dump(path, value):
    path = Path(path)
    with path.open("x") as stream:
        stream.write(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")
