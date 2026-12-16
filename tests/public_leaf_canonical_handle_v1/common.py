"""Pinned ordinary transport, strict leaf reader and complete-file custody helpers."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FIXED = {
    "tests/differentiable_view_native_review/protocol.py": (4215, "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9"),
    "tests/differentiable_view_native_review/owner_client.py": (9780, "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"),
    "tests/rankn_views/owner_cas.py": (3583, "7399f07c393af45599670e59d6aa2aaa755743a489f36e022e65157c20dcb68b"),
    "tests/rankn_clone_fill_v1/physical.py": (2360, "b94d0c9eedabe175795365d49a72ec51631e19335009d40da3a055ea262652d4"),
    "tests/rankn_views/observer.py": (13429, "8af3e34c5612c7663446b378952912f98735b151099928ae8b0f373bbbec2881"),
    "tests/rankn_tensor/observer.py": (6156, "59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547"),
}
STAT_FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")


def need(ok, reason):
    if not ok:
        raise AssertionError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def write_json(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")


class Inputs:
    def __init__(self):
        self.raw, self.facts = {}, {}

    def read(self, path, expected=None):
        path = Path(path).absolute()
        need(path == path.resolve(strict=True) and path.is_file() and not path.is_symlink(),
             "ordinary canonical complete input: " + str(path))
        with path.open("rb") as stream:
            before = os.fstat(stream.fileno())
            raw = stream.read()
            after = os.fstat(stream.fileno())
        fields = {key:getattr(before, key) for key in STAT_FIELDS}
        need(stat.S_ISREG(before.st_mode) and len(raw) == before.st_size
             and fields == {key:getattr(after, key) for key in STAT_FIELDS}
             and fields == {key:getattr(path.stat(), key) for key in STAT_FIELDS},
             "entire input inode and bytes stable: " + str(path))
        fact = identity(raw)
        if isinstance(expected, str):
            need(fact["sha256"] == expected, "complete pinned digest: " + str(path))
        elif expected is not None:
            need(fact == expected, "complete pinned bytes and digest: " + str(path))
        need(path not in self.raw or (self.raw[path] == raw and self.facts[str(path)]["stat"] == fields),
             "previous complete input and inode unchanged: " + str(path))
        self.raw[path] = raw
        self.facts[str(path)] = dict(**fact, mode=stat.S_IMODE(before.st_mode), stat=fields)
        return raw

    def json(self, path):
        return json.loads(self.read(path))

    def finish(self):
        for path, raw in list(self.raw.items()):
            need(self.read(path) == raw, "all complete inputs unchanged")
        return self.facts


def load(path, name, expected=None):
    inputs = Inputs()
    raw = inputs.read(path, expected)
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    inputs.finish()
    return result


def framework():
    inputs = Inputs()
    for path, (length, digest) in FIXED.items():
        inputs.read(ROOT / path, dict(bytes=length, sha256=digest))
    wire = load(ROOT / "tests/differentiable_view_native_review/protocol.py", "leaf_original_wire")
    physical = load(ROOT / "tests/rankn_clone_fill_v1/physical.py", "leaf_original_strict_reader")
    observer = physical.reader()
    cas = load(ROOT / "tests/rankn_views/owner_cas.py", "leaf_original_owner_cas")
    inputs.finish()
    return wire, observer, cas


def source_inventory():
    paths = [HERE / name for name in ("common.py", "cases.py", "admission.py", "native.py", "replay.py", "check.py", "helper-edits.json")]
    tool = ROOT / "tools/current_runtime/public_leaf_canonical_handle_v1"
    paths += [tool / name for name in ("compose.py", "leaf_enable.hepta", "source-edits.json",
                                      "build.py", "build-edits.json", "archive.py", "archive-edits.json")]
    paths += [ROOT / path for path in FIXED]
    inputs = Inputs()
    result = {path.relative_to(ROOT).as_posix():identity(inputs.read(path)) for path in paths}
    inputs.finish()
    return result


def snapshot_sources(output):
    facts = source_inventory()
    root = output / "producer"
    root.mkdir(exist_ok=False)
    for relative, fact in facts.items():
        raw = Inputs().read(ROOT / relative, fact)
        target = root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
        target.chmod(0o400)
        need(Inputs().read(target, fact) == raw, "complete actual producer snapshot")
    return facts


def inventory(root):
    inputs, result = Inputs(), {}
    for path in sorted(root.rglob("*"), key=lambda item:item.as_posix()):
        need(not path.is_symlink(), "no evidence symlink")
        if path.is_file():
            raw = inputs.read(path)
            result[path.relative_to(root).as_posix()] = dict(**identity(raw), mode=stat.S_IMODE(path.stat().st_mode))
    inputs.finish()
    return result


def preflight(path):
    report = json.loads(Inputs().read(path))
    need(report["schema"] == "heptatorch.public-leaf-canonical-handle.paired-source-preflight.v1"
         and report["status"] == "PASS_COMPLETE_PAIRED_SOURCE_PREFLIGHT"
         and report["sources"] == source_inventory()
         and report["Python_syntax_compiled"] is True
         and report["native_executed"] is False and report["runtime_qualified"] is False,
         "complete current producer source and syntax admission")
    checker_path = HERE / "check.py"
    checker = load(checker_path, "leaf_repeated_whole_source_check", report["sources"][checker_path.relative_to(ROOT).as_posix()])
    expected = checker.check()
    need(set(report) == set(expected) | {"complete_pins"}
         and all(report[key] == value for key,value in expected.items()),
         "all complete source inverses and syntax predicates independently rerun")
    for relative,fact in report["complete_pins"].items():
        raw = Inputs().read(ROOT / relative, {key:fact[key] for key in ("bytes","sha256")})
        snapshot = Path(path).parent / fact["snapshot"]
        need(Inputs().read(snapshot) == raw and stat.S_IMODE(snapshot.stat().st_mode) == 0o400,
             "complete source-preflight snapshot bytes and mode")
    need(set(report["complete_pins"]) == set(expected["pins"]), "entire source-preflight input census")
    return report
