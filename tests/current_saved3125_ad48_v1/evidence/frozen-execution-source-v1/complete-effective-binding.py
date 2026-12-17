"""Actual2990 whole source, complete cold artifacts, and explicit source roots."""
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys
import types
import derive

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = "16456ce6bc379aca3f721c98f5e2fd059d9549bf3faa7d0d5641967ea38f14d5"
PARENT = "2f459dee64084f28ef26bacbb47f25bab8c6a634d96bb5e9a712372ae287a05d"
ELF = _CANDIDATE_PROFILE["native_first"]["ELF"]
NATIVE_REPORT = _CANDIDATE_PROFILE["native_first"]["report"]
COMPOSER = "tools/current_runtime/current_saved3125_v1/compose.py"
ORIGINAL = "tests/f64_clone_autograd_smoke_v1/binding.py"
ORIGINAL_SHA = "b1db8fec245232e136c06ba4e580bfcd383e4685c384412eb318489f80d79d9b"
OWN = ("binding.py", "derive.py", "reference.py", "model.py", "engine.py", "run.py", "gate_stage.py", "check.py", "source-lock.json")
_ARGS = None


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(path):
    path = Path(path)
    first = path.lstat()
    need(stat.S_ISREG(first.st_mode) and not path.is_symlink(), "ordinary complete file " + str(path))
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
        need(stream.read(1) == b"", "complete file EOF")
    last = path.lstat()
    need(all(getattr(first, k) == getattr(last, k) for k in
        ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")), "stable whole file")
    return dict(bytes=last.st_size, sha256=digest)


def read(path, expected=None):
    before = identity(path)
    raw = Path(path).read_bytes()
    need(identity(path) == before == derive.pin(raw), "whole unchanged read " + str(path))
    need(expected is None or before["sha256"] == expected, "fixed whole source " + str(path))
    return raw


def save(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x") as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")


def load(path, name):
    raw = read(path)
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    need(read(path) == raw, "whole import unchanged")
    return module


def arguments(parser):
    for name in ('binary', 'build-report', 'parent-source', 'build-repository', 'saved-donor', 'seed-parent', 'base3112', 'aggregate', 'paired-report'):
        parser.add_argument("--" + name, type=Path, required=True)


def configure(args):
    global _ARGS
    for key in ('binary', 'build_report', 'parent_source', 'build_repository', 'saved_donor', 'seed_parent', 'base3112', 'aggregate', 'paired_report'):
        setattr(args, key, Path(getattr(args, key)).absolute())
    _ARGS = args
    return args


def original_binding(repository):
    path = ROOT / ORIGINAL
    raw = read(path, ORIGINAL_SHA)
    edits = [
        ('SOURCE = "cb57878da14f37444766117239eae46ac10da86df6b7b69d56c32af6f43cf6ee"', 'SOURCE = "' + SOURCE + '"', 1),
        ('PARENT = "5dacf7e4e8d4b70ff6e24c5993843a4373c2f89d631fab194f2b2261c0559026"', 'PARENT = "' + PARENT + '"', 1),
        ('report["functions"]==2724', 'report["functions"]==3125', 1),
        ('functions=2724', 'functions=3125', 1),
        ('source=directory.parent/"aggregate.hepta"', 'source=ACTUAL_AGGREGATE', 1),
        ('composer=load(ROOT/"tools/current_runtime/f64_clone_autograd_v1/compose.py","f64clone_smoke_whole_composition")',
         'composer=load(BUILD_REPOSITORY/"' + COMPOSER + '","ad48_complete3125_composition")', 1),
        ('generated,proof=composer.compose(parent_source)',
         'generated,proof=composer.compose(parent_source,SAVED_DONOR,SEED_PARENT,BASE3112)', 1),
    ]
    effective, proof = derive.apply(raw, edits, "complete original cold reader with explicit four whole current3125 inputs")
    module = types.ModuleType("ad48_complete_original_current3125_cold")
    module.__file__ = str(path)
    module.BUILD_REPOSITORY = Path(repository)
    module.ACTUAL_AGGREGATE = _ARGS.aggregate
    module.SAVED_DONOR = _ARGS.saved_donor
    module.SEED_PARENT = _ARGS.seed_parent
    module.BASE3112 = _ARGS.base3112
    exec(compile(effective, str(path), "exec"), module.__dict__)
    return module, proof


def source_paths():
    lock = json.loads(read(HERE / "source-lock.json"))
    paths = {ROOT / name for name in lock["original_sources"]} | {HERE / name for name in OWN}
    for name, pin in lock["original_sources"].items():
        need(identity(ROOT / name) == pin, "entire fixed original source " + name)
    if _ARGS is not None:
        import reference
        paths.update(reference.custody_paths())
        paths.update(_CANDIDATE_EXTRA_PATHS(_ARGS))
    return sorted(paths)


_ORIGINAL_OBSERVER_SOURCE_PATHS = source_paths
def source_paths():
    return sorted(set(_ORIGINAL_OBSERVER_SOURCE_PATHS()) | set(_SUCCESSOR_SOURCE_PATHS()))

def capture_map():
    result = {}
    for path in source_paths():
        if path.is_relative_to(ROOT):
            name = "gate/" + str(path.relative_to(ROOT))
        elif _ARGS is not None and path.is_relative_to(_ARGS.build_repository):
            name = "builder/" + str(path.relative_to(_ARGS.build_repository))
        else:
            name = "physical/" + sha(str(path).encode())[:24] + "-" + path.name
        need(name not in result, "one exact source root mapping")
        result[name] = path
    return result


def native_modules():
    lock = json.loads(read(HERE / "source-lock.json"))
    for name, pin in lock["original_sources"].items():
        if name.startswith(("tests/numeric_predicates/", "tests/half_logical/", "tests/differentiable_view_native_review/")):
            need(identity(ROOT / name) == pin, "complete original transport and observer")
    sys.path.insert(0, str(ROOT / "tests"))
    from numeric_predicates import native
    for name, module in tuple(sys.modules.items()):
        if name.startswith(("numeric_predicates", "half_logical")) and getattr(module, "__file__", None):
            path = Path(module.__file__).resolve()
            need(path.is_relative_to(ROOT), "actual observer package root")
            relative = str(path.relative_to(ROOT))
            need(relative in lock["original_sources"] and identity(path) == lock["original_sources"][relative], "every actual observer imported input")
    return native, native.load_wire(ROOT, read)


def bind(args):
    configure(args)
    need(_CANDIDATE_PROFILE["status"] == "FROZEN_ACTUAL_COMPLETE_PAIRED_COLD_PROFILE",
         "real completed candidate reports must be frozen before native or replay")
    need(identity(args.binary) == ELF and identity(args.build_report) == NATIVE_REPORT,
         "actual whole current3125 first ELF and native report")
    module, inverse = original_binding(args.build_repository)
    value = module.bind(args.binary, args.build_report, args.parent_source)
    need(value["units"] == 59 and value["processes"] == 60,
         "actual complete59 fresh units and60 process streams")
    pair = _CANDIDATE_PAIRED_READBACK(args, module, value)
    value["complete_current3125_paired_cold_admission"] = pair
    value["whole_original_cold_reader_inverse"] = inverse
    value["all_actual_source_paths"] = {str(p): identity(p) for p in source_paths()}
    value["scope"] = "Actual3125 whole four-input composition and two complete59-unit cold builds; no inherited numerical qualification"
    value["complete_observer_source_contract"] = _SUCCESSOR_RUNTIME_CONTRACT(args)
    return value
