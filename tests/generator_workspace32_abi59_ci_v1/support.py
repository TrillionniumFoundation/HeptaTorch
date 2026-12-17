"""Whole source, product and physical-input custody for the bounded ABI59 CI."""
import ast
import contextlib
import hashlib
import json
from pathlib import Path
import stat
import sys
import types

SOURCE = "7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853"
IMAGE = "631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de"
BUILD = "c86c1ce1324a3ba4d39aade55c161b157aa3df47392c52a8fe7df6245fdfb93b"
MANIFEST = "353216f1672e722d5fca9dcbd86d244425c48afbb120a8a1554fb003a7435aff"
COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKER = "63ccc847f9e0ae61f2642922d8023e3e75b71ae5a37d66d7a994ee009947fc68"
RUNTIME_LINKER = "083667843c5ff479e5a282c0fc5053c75257c696291a4c9baf4f2ad0de2bee89"
OLD_LINKER = "c7f152c0d10368b6ad891c5af34334ab41f2e83726b635fe931236e2d25f66bb"
CAPSULE = "9cd0daea5d731495962fa0ae9784e81fc42aac465e321efde977a7248e52dfc2"
ORIGINAL_QUALIFIER = "e0a9f338adfafe2aac4e0fafa9786616640d5a5d24f3c187eba333af3c7ed70f"
FIXTURES = "a8c00f1958bf9166d1e36c012bec95b29333a6cd434a19b2296c5ce4434c175b"
GENERATOR_FIXTURES = "eb282d3d61386201d84f6264be31a47a1a73ab4842cf837ad964499a6e89868a"
ORIGINAL_READER = "aa62ed395d9b7744f9779e859d9f930f28d7072bc841f4de9c880fd62dfadec8"
PROBE_REQUEST = "9972f53d3252c7b005d284f6b7ce3553c4b7979e182fcf4273cc9dd516d6d8c4"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def pin(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def save(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(encoded(value))


class Inputs:
    def __init__(self):
        self.rows = {}

    def bind(self, path, expected=None):
        path = Path(path).absolute()
        need(path.resolve(strict=True) == path, "canonical whole input: " + str(path))
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
             "one regular physical input: " + str(path))
        raw = path.read_bytes()
        after = path.lstat()
        fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
        physical = {key: getattr(after, key) for key in fields}
        need(physical == {key: getattr(before, key) for key in fields}, "stable complete input")
        row = dict(pin(raw), mode=stat.S_IMODE(after.st_mode), physical=physical)
        need(expected is None or row["sha256"] == expected, "complete fixed SHA: " + str(path))
        need(self.rows.setdefault(str(path), row) == row, "whole input and physical identity unchanged")
        return raw

    def finish(self):
        for path in list(self.rows):
            self.bind(path)
        return dict(self.rows)


def fixed_members(root, members, inputs, *, extras=()):
    root = Path(root).resolve(strict=True)
    actual = set()
    for path in root.rglob("*"):
        need(not path.is_symlink(), "no source or evidence symlinks")
        if path.is_file():
            actual.add(path.relative_to(root).as_posix())
        else:
            need(path.is_dir(), "ordinary source directory")
    need(actual == set(members) | set(extras), "complete physical member census: " + str(root))
    for name, wanted in members.items():
        need(not Path(name).is_absolute() and ".." not in Path(name).parts,
             "safe exact relative member")
        path = root / name
        raw = inputs.bind(path, wanted["sha256"])
        need(len(raw) == wanted["bytes"] and stat.S_IMODE(path.stat().st_mode) == wanted["mode"],
             "original complete bytes and mode: " + name)
    for name in extras:
        inputs.bind(root / name)


def capsule(root, inputs):
    root = Path(root).resolve(strict=True)
    raw = inputs.bind(root / "capsule-manifest.json", CAPSULE)
    manifest = json.loads(raw)
    need(len(manifest["members"]) == 207 and manifest["functions"] == 2662
         and manifest["units"] == 51, "complete exact2662 capsule")
    fixed_members(root, manifest["members"], inputs, extras=("capsule-manifest.json", "restore-report.json"))
    restored = json.loads(inputs.bind(root / "restore-report.json"))
    need(restored["status"] == "PASS_COMPLETE_PINNED_CAPSULE_RESTORE"
         and restored["files"] == 207 and restored["all_bytes_and_modes_restored"] is True
         and restored["manifest"] == pin(raw), "complete actual capsule restoration")
    build = root / "native"
    for leaf, expected in (("runtime.hepta", SOURCE), ("heptatorch", IMAGE),
                           ("build.json", BUILD), ("manifest.json", MANIFEST),
                           ("toolchain/stack-module-compiler", COMPILER),
                           ("toolchain/stack-linker-session", LINKER)):
        inputs.bind(build / leaf, expected)
    return dict(manifest=pin(raw), original_members=207, common_source_sha256=SOURCE,
                common_native_sha256=IMAGE, historical_full20_source_lineage_replayed=False,
                original35_admission_complete=False, full_pytorch_rewrite_complete=False)


def module(path, name, inputs, expected=None):
    path = Path(path)
    raw = inputs.bind(path, expected)
    value = types.ModuleType(name)
    value.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


@contextlib.contextmanager
def fixture_modules(support, inputs):
    names = ("current_runtime_fixtures", "current_runtime_generator_fixtures")
    previous = {name: sys.modules.get(name) for name in names}
    try:
        result = {}
        for name, expected in zip(names, (FIXTURES, GENERATOR_FIXTURES)):
            value = module(Path(support) / "tests" / (name + ".py"), name, inputs, expected)
            result[name] = sys.modules[name] = value
        yield result
    finally:
        for name, value in previous.items():
            if value is None:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = value


@contextlib.contextmanager
def qualifier_modules(package, inputs):
    names = ("admission", "observe", "processes", "controls", "client")
    previous = {name: sys.modules.get(name) for name in names}
    try:
        result = {}
        for name in names[:-1]:
            value = module(Path(package) / (name + ".py"), name, inputs)
            result[name] = sys.modules[name] = value
        result["run"] = module(Path(package) / "run.py", "exact2662_original_entry59", inputs)
        yield result
    finally:
        for name, value in previous.items():
            if value is None:
                sys.modules.pop(name, None)
            else:
                sys.modules[name] = value


def definitions(raw):
    return {node.name: ast.dump(node, include_attributes=False)
            for node in ast.parse(raw).body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}


def edited(raw, changes, allowed):
    original = raw
    rows = []
    for before, after, count in changes:
        before, after = before.encode(), after.encode()
        need(before and after and raw.count(before) == count and after not in raw,
             "exact complete source edit")
        raw = raw.replace(before, after)
        rows.append(dict(before=before.decode(), after=after.decode(), count=count))
    inverse = raw
    for row in reversed(rows):
        before, after = row["before"].encode(), row["after"].encode()
        need(inverse.count(after) == row["count"], "exact complete inverse edit count")
        inverse = inverse.replace(after, before)
    need(inverse == original, "whole original source recovered byte for byte")
    a, b = definitions(original), definitions(raw)
    need(a.keys() == b.keys() and {n for n in a if a[n] != b[n]} == set(allowed),
         "only explicitly declared original function changes")
    return raw, dict(original=pin(original), derived=pin(raw), changes=rows,
                     changed_function_ASTs=sorted(allowed), whole_original_inverse=True)


def pure_audit(event, args):
    if event in {"subprocess.Popen", "os.system", "os.exec", "os.posix_spawn", "os.posix_spawnp",
                 "os.fork", "os.forkpty", "pty.spawn"}:
        raise RuntimeError("zero-process ABI59 replay rejects " + event)
    if event == "import" and args and isinstance(args[0], str):
        if args[0] == "torch" or args[0].startswith("torch."):
            raise RuntimeError("zero-Torch ABI59 replay")


def flags():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "real -I -S -B with assertions enabled")
