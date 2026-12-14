"""Fixed original populations and complete source/image identities for clone1888."""
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FROZEN_SHA = "e7a6a92421fedcd499908ab7fb3b697e1596adf06529b22aaf1a96f4d0e83c34"
PROFILE = "clone_common1888"
ENV = "tests/rankn_float_copysign_v1/reference_environment.py"
INV = "tests/rankn_half_arithmetic_v1/private_inventory.py"
PROCESS = "tests/current_runtime_process.py"


def need(value, message):
    if not value:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(),
         "ordinary single-link original: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    fields = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mode, s.st_mtime_ns, s.st_ctime_ns)
    need(fields(before) == fields(after) and len(raw) == before.st_size, "stable complete file")
    need(expected is None or sha(raw) == expected, "entire fixed source: " + str(path))
    return raw


def record(path):
    raw = read(path)
    return dict(bytes=len(raw), sha256=sha(raw))


def document(raw):
    return json.loads(raw)


def save(path, value):
    with Path(path).open("x") as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2) + "\n")


def load(path, label, expected=None):
    path = Path(path)
    raw = read(path, expected)
    need(not Path(importlib.util.cache_from_source(str(path))).exists(), "load original source without cached bytecode")
    value = types.ModuleType(label)
    value.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), value.__dict__)
    return value


def frozen():
    fixed = document(read(HERE / "frozen.json", FROZEN_SHA))
    need(fixed["schema"] == "heptatorch.clone-float-extended.frozen.v1"
         and len(fixed["original_sources"]) == 174, "complete unchanged original 37-stage source inventory")
    for group in ("original_sources", "additional_custody_sources"):
        for relative, expected in fixed[group].items():
            need(record(ROOT / relative) == expected, "frozen whole original file: " + relative)
    return fixed


def original(relative, label):
    fixed = frozen()
    expected = (fixed["original_sources"] | fixed["additional_custody_sources"])[relative]
    return load(ROOT / relative, label, expected["sha256"])


def source_paths(reference=False):
    fixed = frozen()
    paths = {ROOT / name for name in fixed["original_sources"] | fixed["additional_custody_sources"]}
    paths.add(HERE / "frozen.json")
    names = ("support.py", "reference.py", "worker.py") if reference else (
        "support.py", "reference.py", "worker.py", "adapters.py", "run.py", "matrix.py")
    paths.update(HERE / name for name in names)
    return sorted(paths)


def retain(output, reference=False, previous=None):
    paths = source_paths(reference)
    need(previous is None or set(previous) == {str(p.relative_to(ROOT)) for p in paths}, "whole producer set")
    result = {}
    for path in paths:
        name = str(path.relative_to(ROOT))
        raw = read(path)
        identity = dict(bytes=len(raw), sha256=sha(raw))
        destination = output / "producer" / name
        if previous is None:
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.open("xb").write(raw)
        else:
            need(identity == previous[name] and read(destination) == raw, "all producer source bytes unchanged")
        result[name] = identity
    return result


def binding():
    fixed = frozen()
    target = fixed["target"]
    production = load(ROOT / target["reader"], "extended_clone_strict_production_reader", target["reader_sha256"])
    need(production.PROFILE_SHA256 == target["profile_sha256"], "fixed complete new production profile")
    reader = production.reader(ROOT)
    need(reader.PROFILE_SHA256 == target["profile_sha256"] and reader.LIMITS["link_bytes"] == 33554432,
         "all original build gates with explicit clone profile and 32 MiB linker")
    return reader


def bind(report, binary):
    value = binding().bind_build(report, binary)
    target = frozen()["target"]
    for key in ("functions", "objects", "source_sha256", "native_sha256", "profile_sha256"):
        need(value[key] == target[key], "one complete fixed clone image: " + key)
    need(value["complete_common1877_inverse"] is True and value["parent_native_acceptance_inherited"] is False,
         "source inverse is not inherited numerical acceptance")
    return value
