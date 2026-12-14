"""Identity-only adaptation of frozen fixed3 predicates to a current image."""
import ast
import hashlib
import json
from pathlib import Path
import re
import stat
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
FROZEN = HERE / "frozen"
MANIFEST_SHA = "b41310eff0e5f4dcec9adc8eb17021f0fb9fc1b864996e775a598452495d3117"
ORIGINAL_SOURCE = "0433ad83c6a84c62a2b9d25fb5835d06af13c1757ada8fa972ce883a1d072ec9"
OBSERVATIONS_SHA = "670e67e563f771746f15d97ffe37ae0154a163ac0e4562c5de2c77df9272ceaf"
DEFAULT_ADMISSION = "tests/native_extensions_v3/inherited_build.py"
DEFAULT_ADMISSION_SHA = "fc49213b0dc0283d92d8e1862e13ee36038d78f5779cb0f6b6fe18e0f3561ccd"


def need(value, message):
    if not value:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(),
         "ordinary singly-linked input: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, k) == getattr(after, k) for k in fields), "stable complete input")
    return raw


def identity(path):
    raw = read(path)
    return dict(bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(Path(path).stat().st_mode))


def unique(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON key")
        result[key] = value
    return result


def document(raw):
    return json.loads(raw, object_pairs_hook=unique)


def save(path, value):
    with Path(path).open("x") as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")


def load(path, name, expected=None, raw=None):
    path = Path(path)
    raw = read(path) if raw is None else raw
    need(expected is None or sha(raw) == expected, "whole producer pin: " + str(path))
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def frozen_inventory():
    raw = read(HERE / "frozen-origin.json")
    need(sha(raw) == MANIFEST_SHA, "complete frozen origin manifest")
    manifest = document(raw)
    need(manifest["repository"] == "TrillionniumFoundation/HeptaTorch"
         and manifest["ref"] == "2da292ac2fd80706cd7cdf8889141cf3e19b7738"
         and len(manifest["files"]) == 14, "original fixed3 source population")
    actual = {str(p.relative_to(HERE)) for p in FROZEN.rglob("*") if p.is_file()}
    need(actual == set(manifest["files"]), "no missing or additional frozen members")
    result = {}
    for name, row in manifest["files"].items():
        path = HERE / name
        body = read(path)
        git_sha = hashlib.sha1(b"blob " + str(len(body)).encode() + b"\0" + body).hexdigest()
        need(len(body) == row["bytes"] and sha(body) == row["sha256"]
             and git_sha == row["git_blob_sha1"], "every frozen byte unchanged: " + name)
        result[name] = identity(path)
    return result


def producer_inventory():
    frozen_inventory()
    return {str(p.relative_to(HERE)): identity(p) for p in sorted(HERE.rglob("*"))
            if p.is_file() and "__pycache__" not in p.parts}


def frozen_modules():
    frozen_inventory()
    common = load(FROZEN / "common.py", "current_data_alias_original_common")
    previous = sys.modules.get("common")
    sys.modules["common"] = common
    try:
        native = load(FROZEN / "native.py", "current_data_alias_original_native")
        driver = load(FROZEN / "driver.py", "current_data_alias_original_driver")
    finally:
        if previous is None:
            sys.modules.pop("common", None)
        else:
            sys.modules["common"] = previous
    return types.SimpleNamespace(common=common, native=native, driver=driver,
        case=load(FROZEN / "data_alias_case.py", "current_data_alias_original_case"),
        physical=load(FROZEN / "data_alias_owner.py", "current_data_alias_original_physical"))


def bound_owner(source_sha, native_sha, functions):
    need(re.fullmatch("[0-9a-f]{64}", source_sha) and re.fullmatch("[0-9a-f]{64}", native_sha)
         and type(functions) is int and functions >= 1493, "explicit selected image profile")
    frozen_inventory()
    original = read(FROZEN / "owner.py")
    edits = [
        (b"functions == 1493", ("functions == " + str(functions)).encode(), 2),
        (('F64_SOURCE_SHA256 = "' + ORIGINAL_SOURCE + '"').encode(),
         ('F64_SOURCE_SHA256 = "' + source_sha + '"').encode(), 1),
    ]
    adapted = original
    for old, new, count in edits:
        need(adapted.count(old) == count, "exact profile identity substitution population")
        adapted = adapted.replace(old, new)
    restored = adapted
    for old, new, count in reversed(edits):
        need(restored.count(new) == count, "unambiguous profile inverse")
        restored = restored.replace(new, old)
    need(restored == original, "complete byte inverse of identity-only owner adaptation")

    def predicates(raw):
        return [ast.dump(node, include_attributes=False) for node in ast.parse(raw).body
                if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name != "bind_profile"]
    need(predicates(original) == predicates(adapted), "all original semantic predicate bodies unchanged")
    owner = load(FROZEN / "owner.py", "current_data_alias_bound_owner", raw=adapted)
    owner.bind_profile(source_sha, native_sha, functions)
    return owner, dict(original_sha256=sha(original), adapted_sha256=sha(adapted),
        substitutions=[dict(before=old.decode(), after=new.decode(), occurrences=count)
                       for old, new, count in edits],
        complete_original_inverse=True, all_non_profile_predicates_unchanged=True)


def build_admission(repository, build_report, binary, admission=None, admission_sha=None):
    repository = Path(repository).resolve(strict=True)
    if admission is None:
        path, expected = repository / DEFAULT_ADMISSION, DEFAULT_ADMISSION_SHA
        need(admission_sha is None, "default admission has a fixed source pin")
    else:
        path, expected = Path(admission).resolve(strict=True), admission_sha
        need(path.is_relative_to(repository) and expected is not None
             and re.fullmatch("[0-9a-f]{64}", expected), "explicit current repository admission pin")
    module = load(path, "current_data_alias_build_admission", expected)
    before = module.current_inventory()
    bound = module.bind_current(Path(build_report), Path(binary))
    need(module.current_inventory() == before, "entire build admission inventory unchanged")
    source = Path(build_report).resolve(strict=True).parent / "runtime.hepta"
    raw = read(source)
    need(sha(raw) == bound["source_sha256"] and sha(read(binary)) == bound["native_sha256"],
         "actual selected complete source and ELF")
    matches = re.findall(rb"^(fn (\w+)\([^\n]*\n.*?^end\n)", raw, re.M | re.S)
    bodies = {name.decode(): body for body, name in matches}
    need(len(bodies) == len(matches) == bound["functions"], "whole current function population")
    need(bodies["data_alias"] == read(FROZEN / "data_alias.hepta"),
         "entire qualified data_alias HIA body remains unchanged")
    return bound, dict(module=str(path), module_identity=identity(path), sources=before,
                       current_build=bound, data_alias_body=identity(FROZEN / "data_alias.hepta")), raw


def original_case_runner(library, native_class):
    raw = read(FROZEN / "qualify.py")
    parsed = ast.parse(raw)
    matches = [node for node in parsed.body if isinstance(node, ast.FunctionDef) and node.name == "run_case"]
    need(len(matches) == 1, "one whole original fixed3 runner")
    source = ast.get_source_segment(raw.decode(), matches[0])
    namespace = dict(Native=native_class, Driver=library.driver.Driver,
                     require=library.common.require, parse=library.common.parse,
                     dump=library.common.dump, serial=library.driver.serial,
                     Path=Path, traceback=traceback)
    exec(compile(source, str(FROZEN / "qualify.py"), "exec", dont_inherit=True, optimize=0), namespace)
    return namespace["run_case"], sha(source.encode())
