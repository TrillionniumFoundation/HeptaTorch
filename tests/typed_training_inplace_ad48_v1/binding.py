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
SOURCE = "48078592e676b9673b46dbb5f773282c3fd9733ff055933245b3ddfda840f462"
PARENT = "239be01e53e46e86c33fe15bfee5587e7bd60d14ae0664b568c2f2e8c36b7dc2"
ELF = dict(bytes=11182080, sha256="b46dbb662dd15713b10dae593a158b4325db28ab90a7dc7f8fe77b23b49eeb5d")
NATIVE_REPORT = dict(bytes=93568, sha256="480ab5907365e33ad6d7f5ada1d293f3240b64113d199567a913279ef782c81d")
COMPOSER = "tools/current_runtime/typed_training_half_gradient_version_v1/compose.py"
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
    for name in ("binary", "build-report", "parent-source", "build-repository"):
        parser.add_argument("--" + name, type=Path, required=True)


def configure(args):
    global _ARGS
    for key in ("binary", "build_report", "parent_source", "build_repository"):
        setattr(args, key, Path(getattr(args, key)).absolute())
    _ARGS = args
    return args


def original_binding(repository):
    path = ROOT / ORIGINAL
    raw = read(path, ORIGINAL_SHA)
    edits = [
        ('SOURCE = "cb57878da14f37444766117239eae46ac10da86df6b7b69d56c32af6f43cf6ee"', 'SOURCE = "' + SOURCE + '"', 1),
        ('PARENT = "5dacf7e4e8d4b70ff6e24c5993843a4373c2f89d631fab194f2b2261c0559026"', 'PARENT = "' + PARENT + '"', 1),
        ('report["functions"]==2724', 'report["functions"]==2990', 1),
        ('functions=2724', 'functions=2990', 1),
        ('composer=load(ROOT/"tools/current_runtime/f64_clone_autograd_v1/compose.py","f64clone_smoke_whole_composition")',
         'composer=load(BUILD_REPOSITORY/"' + COMPOSER + '","ad48_complete2990_composition")', 1),
        ('generated,proof=composer.compose(parent_source)',
         'generated,proof=composer.compose(parent_source,repository=BUILD_REPOSITORY)', 1),
    ]
    text, proof = derive.apply(raw, edits, "complete original cold reader on actual2990")
    module = types.ModuleType("ad48_complete_original_cold")
    module.__file__ = str(path)
    module.BUILD_REPOSITORY = Path(repository)
    exec(compile(text, str(path), "exec"), module.__dict__)
    return module, proof


def source_paths():
    lock = json.loads(read(HERE / "source-lock.json"))
    paths = {ROOT / name for name in lock["original_sources"]} | {HERE / name for name in OWN}
    for name, pin in lock["original_sources"].items():
        need(identity(ROOT / name) == pin, "entire fixed original source " + name)
    if _ARGS is not None:
        import reference
        paths.update(reference.custody_paths())
        paths.update((_ARGS.binary, _ARGS.build_report, _ARGS.parent_source,
                      _ARGS.build_report.parent.parent / "aggregate.hepta"))
        report = json.loads(read(_ARGS.build_report))
        paths.update(Path(p) for p in report["inputs"])
        folder = _ARGS.build_repository / Path(COMPOSER).parent
        paths.update(folder / n for n in ("compose.py", "emit.py", "kernels.hepta", "emission.json", "inputs-lock.json", "build.py", "freeze.py", "source-lock.json", "build-derivation.json"))
        paths.update(_ARGS.build_repository / p for p in json.loads(read(folder / "inputs-lock.json"))["files"])
    return sorted(paths)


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
    need(identity(args.binary) == ELF and identity(args.build_report) == NATIVE_REPORT, "actual complete2990 cold ELF and native report")
    module, inverse = original_binding(args.build_repository)
    value = module.bind(args.binary, args.build_report, args.parent_source)
    need(value["units"] == 57 and value["processes"] == 58, "actual complete57 fresh units and58 process streams")
    value["whole_original_cold_reader_inverse"] = inverse
    value["all_actual_source_paths"] = {str(p): identity(p) for p in source_paths()}
    value["scope"] = "Actual2990 whole composition and57-unit cold artifacts; no inherited numerical qualification"
    return value
