"""Complete fixed inputs and isolated imports for the bounded truth-value tests."""
import ast
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import types

PREFIX = "continuation/public_tensor_truth_value_v1/"
STAT = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
PIN = {"path", "blob_sha", "bytes", "sha256"}
WATCH = {}


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(raw):
    need(type(raw) is bytes, "complete bytes")
    return {"blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
            "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def encode(value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    need(decode(raw) == value, "report is JSON native")
    return raw


def decode(raw):
    def pairs(items):
        value = {}
        for key, item in items:
            need(key not in value, "duplicate JSON key")
            value[key] = item
        return value
    def constant(value):
        raise ValueError("nonfinite JSON number")
    return json.loads(raw.decode("utf-8", "strict"), object_pairs_hook=pairs,
                      parse_constant=constant)


def checked_pin(pin):
    need(type(pin) is dict and set(pin) == PIN, "exact four-field pin")
    p = PurePosixPath(pin["path"])
    need(type(pin["path"]) is str and not p.is_absolute() and ".." not in p.parts
         and p.as_posix() == pin["path"] and bool(p.parts), "canonical relative path")
    need(type(pin["bytes"]) is int and 0 < pin["bytes"] <= 1048576, "bounded complete source")
    for key, width in (("blob_sha", 40), ("sha256", 64)):
        need(type(pin[key]) is str and len(pin[key]) == width
             and all(c in "0123456789abcdef" for c in pin[key]), "lowercase complete digest")
    return pin


def physical(path, expected=None, *, limit=67108864, track=True):
    path = Path(path)
    need(path.is_absolute() and path == path.resolve(strict=True)
         and not any(p.is_symlink() for p in (path, *path.parents)), "canonical physical input")
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        before = os.fstat(fd)
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
             and 0 <= before.st_size <= limit, "one complete regular file")
        with os.fdopen(fd, "rb", closefd=False) as stream:
            raw = stream.read(limit + 1)
        facts = {k: str(getattr(before, k)) for k in STAT}
        need(len(raw) == before.st_size and len(raw) <= limit
             and facts == {k: str(getattr(os.fstat(fd), k)) for k in STAT}
             == {k: str(getattr(path.lstat(), k)) for k in STAT}, "unchanged whole physical read")
    finally:
        os.close(fd)
    ident = identity(raw)
    if expected is not None:
        need(ident == {k: expected[k] for k in ("blob_sha", "bytes", "sha256")},
             "complete source identity: " + str(path))
    fact = {"path": str(path), "identity": ident, "stat": facts}
    if track:
        need(str(path) not in WATCH or WATCH[str(path)] == fact, "input physical identity remained stable")
        WATCH[str(path)] = fact
    return raw, fact


def put(path, value, *, raw=False):
    data = value if raw else encode(value)
    need(type(data) is bytes, "complete output bytes")
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        need(stream.write(data) == len(data), "complete output write")
        stream.flush()
        os.fsync(stream.fileno())
    actual, fact = physical(path, track=False)
    need(actual == data, "complete output readback")
    return fact


def stable():
    for name, fact in list(WATCH.items()):
        physical(Path(name), fact["identity"])


def load_module(name, path, pin):
    need(name not in sys.modules, "fresh auxiliary module name")
    raw, _ = physical(path, pin)
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def load_inputs(repository, input_path, input_sha256):
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and __debug__ and sys.flags.isolated == 1 and sys.flags.no_site == 1
         and sys.dont_write_bytecode, "actual CPython 3.12 -I -S -B")
    root = Path(repository)
    need(root.is_absolute() and root == root.resolve(strict=True)
         and Path.cwd() == root, "actual canonical repository cwd")
    path = Path(input_path)
    need(path == root / PREFIX / "input.json", "fixed input path")
    raw, own = physical(path, limit=1048576)
    need(type(input_sha256) is str and identity(raw)["sha256"] == input_sha256, "CLI complete input binding")
    value = decode(raw)
    need(type(value) is dict and value["schema"] == "heptatorch.tensor-truth-value.inputs.v1",
         "exact truth-value input schema")
    files = value["files"]
    need(type(files) is list and 20 <= len(files) <= 40, "bounded exact input registry")
    seen = {}
    for pin in files:
        checked_pin(pin)
        need(pin["path"].startswith(PREFIX) and pin["path"] not in seen,
             "unique scoped fixed source")
        body, _ = physical(root / pin["path"], pin)
        if pin["path"].endswith(".py"):
            compile(body, str(root / pin["path"]), "exec", dont_inherit=True, optimize=0)
        seen[pin["path"]] = pin
    need(value["programs"].keys() == {"common", "suite", "source", "native", "emitter"},
         "complete executable roles")
    for pin in list(value["programs"].values()) + list(value["client"].values()) + [
            value["baseline_tensor"], value["cases"], value["derivation"],
            value["owner_observer"], value["owner_client"]]:
        need(pin == seen.get(pin["path"]), "whole role in exact registry")
    need(len(value["client"]) == 14, "complete fourteen-file public package")
    expected = {Path(pin["path"]).name for pin in value["client"].values()}
    client = root / PREFIX / "client/heptatorch"
    actual = {p.name for p in client.iterdir()}
    need(actual == expected and all(p.is_file() and not p.is_symlink() for p in client.iterdir()),
         "exact package directory without shadow modules")
    return root, value, own


def load_package(root, inputs):
    name = "_heptatorch_truth_candidate"
    need(not any(n == name or n.startswith(name + ".") for n in sys.modules),
         "fresh actual candidate namespace")
    directory = root / PREFIX / "client/heptatorch"
    old_path = list(sys.path)
    spec = importlib.util.spec_from_file_location(name, directory / "__init__.py",
            submodule_search_locations=[str(directory)])
    need(spec is not None and spec.loader is not None, "actual complete package import")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    try:
        spec.loader.exec_module(module)
        for child_name, child in list(sys.modules.items()):
            if child_name == name or child_name.startswith(name + "."):
                child_file = Path(child.__file__)
                need(child_file.parent == directory and child_file.name in inputs["client"],
                     "all candidate imports remain in fixed package")
                physical(child_file, inputs["client"][child_file.name])
        need(sys.path == old_path, "package import does not alter sys.path")
    except BaseException:
        for child_name in list(sys.modules):
            if child_name == name or child_name.startswith(name + "."):
                del sys.modules[child_name]
        raise
    return module, name, old_path


def unload_package(name, old_path):
    need(sys.path == old_path, "sys.path remains unchanged")
    for child_name in list(sys.modules):
        if child_name == name or child_name.startswith(name + "."):
            del sys.modules[child_name]
    need(not any(n == name or n.startswith(name + ".") for n in sys.modules),
         "complete candidate namespace cleanup")


def error(exc):
    return {"type": type(exc).__name__, "message": str(exc)}


def primitive_metadata(meta):
    return {"shape": list(meta.shape), "strides": list(meta.strides), "numel": meta.numel,
            "dtype": meta.dtype.name, "requires_grad": meta.requires_grad, "is_leaf": meta.is_leaf,
            "incarnation": str(meta.incarnation), "storage_id": str(meta.storage_id),
            "version_id": str(meta.version_id), "version": str(meta.version),
            "storage_offset_bytes": meta.storage_offset_bytes, "storage_bytes": meta.storage_bytes}


def output_directory(root, value):
    path = Path(value)
    need(path.is_absolute() and not path.exists() and not path.is_symlink(), "fresh absolute output")
    parent = path.parent.resolve(strict=True)
    need(path == parent / path.name and root != parent and root not in parent.parents,
         "output outside repository")
    path.mkdir(mode=0o700)
    return path
