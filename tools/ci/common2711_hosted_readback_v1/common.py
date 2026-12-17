"""Pinned pure transport and complete original-source custody helpers."""
import ast
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
HOST = Path("/home/runner/work/HeptaTorch/HeptaTorch/hia2711-fresh")
ORIGINAL_ROOT = HOST / "HeptaTorch"
EMPTY = hashlib.sha256(b"").hexdigest()
CHUNK = 1 << 20


def need(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(path):
    path = Path(path)
    before = path.stat()
    need(path.is_file() and not path.is_symlink(), "complete ordinary file: " + str(path))
    with path.open("rb") as source:
        digest = hashlib.file_digest(source, "sha256").hexdigest()
    after = path.stat()
    need((before.st_dev, before.st_ino, before.st_mode, before.st_size, before.st_mtime_ns)
         == (after.st_dev, after.st_ino, after.st_mode, after.st_size, after.st_mtime_ns),
         "whole input unchanged while read: " + str(path))
    return dict(bytes=before.st_size, sha256=digest)


def save(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()
    with path.open("xb") as target:
        target.write(raw)
        target.flush()
        os.fsync(target.fileno())


def load(path, name):
    path = Path(path)
    before = path.read_bytes()
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    need(path.read_bytes() == before, "entire imported Python source unchanged")
    return value


def lock():
    result = json.loads((HERE / "input-lock.json").read_bytes())
    need(result["schema"] == "heptatorch.common2711.hosted-readback.lock.v1",
         "one explicit read-only original run")
    for relative, pin in result["shared_sources"].items():
        need(identity(ROOT / relative) == pin, "entire original shared source: " + relative)
    need(identity(HERE / "original_preserve.py") == result["original_preserve"],
         "complete physically recovered original transport helper")
    return result


def whole_preserve():
    """Only the member-index capacity changes; every original function is exact."""
    raw = (HERE / "original_preserve.py").read_bytes()
    need(len(raw) == 29829 and sha(raw) ==
         "dd6e4b3982b18f320779932bfd2219c1e0918786d4fa2ddffb1a78a6733c0454",
         "entire original physical29,829-byte transport reader")
    before = b"SMALL_OUTPUT_CAP = 8 * 1024 * 1024"
    after = b"SMALL_OUTPUT_CAP = 16 * 1024 * 1024"
    need(raw.count(before) == 1 and after not in raw, "one explicit metadata-capacity assignment")
    derived = raw.replace(before, after)
    need(derived.replace(after, before) == raw, "entire original reader inverse")
    old = {n.name: ast.get_source_segment(raw.decode(), n)
           for n in ast.parse(raw).body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    new = {n.name: ast.get_source_segment(derived.decode(), n)
           for n in ast.parse(derived).body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    need(old == new, "every complete original reader function and class remains byte-identical")
    scope = {"__name__": "common2711_original_transport_capacity16",
             "__file__": str(HERE / "original_preserve.py")}
    exec(compile(derived, str(HERE / "derived_preserve.py"), "exec"), scope)
    proof = dict(original=dict(bytes=len(raw), sha256=sha(raw)),
                 derived=dict(bytes=len(derived), sha256=sha(derived)),
                 replacement=dict(before=before.decode(), after=after.decode(), occurrences=1),
                 complete_original_source_inverse=True,
                 complete_unchanged_definitions=list(old),
                 original_source_function_or_member_predicates_modified=False,
                 original_8MiB_index_capacity_not_claimed=True,
                 new_index_capacity_bytes=16 << 20)
    return scope, derived, proof


def safe_relative(name):
    path = PurePosixPath(name)
    need(isinstance(name, str) and name and not path.is_absolute()
         and name == path.as_posix() and ".." not in path.parts
         and "\\" not in name and "\x00" not in name and path.parts,
         "literal safe original relative path")
    return path


def source_paths():
    current = lock()
    result = {HERE / name for name in current["reader_files"]}
    result.update(ROOT / relative for relative in current["shared_sources"])
    result.add(ROOT / ".github/workflows/hia-common2711-hosted-readback.yml")
    return sorted(result)


def source_census():
    return {str(path.relative_to(ROOT)): identity(path) for path in source_paths()}
