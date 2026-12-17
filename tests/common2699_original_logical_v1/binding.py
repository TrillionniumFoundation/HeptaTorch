"""Complete actual2699/2678/2671 admission for the original logical147 gate."""
import ast
import hashlib
import json
from pathlib import Path
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = ROOT / "tests/logical_reductions"
SOURCE = "0521a8013d721af4965831331d06ad29433d5fd67c9c75b06fadd6a827745503"
IMAGE = "021c12e443ff88a63fcd1e683ededc72d94353053539ffc48dc280d4d33a92a5"
PINS = json.loads((HERE / "original-inputs.json").read_text())["files"]


def need(value, label):
    if not value:
        raise ValueError(label)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def read(path, expected=None):
    path = Path(path)
    need(not path.is_symlink(), "ordinary complete input: " + str(path))
    before = path.stat()
    raw = path.read_bytes()
    after = path.stat()
    fields = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
    need(stat.S_ISREG(before.st_mode) and fields(before) == fields(after), "stable whole input")
    need(expected is None or sha(raw) == expected, "complete SHA: " + str(path))
    return raw


def original(relative):
    raw = read(ROOT / relative)
    actual = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
    need(actual == PINS[relative]["git_blob"], "complete fixed Git object: " + relative)
    if "sha256" in PINS[relative]:
        need(sha(raw) == PINS[relative]["sha256"], "complete fixed SHA256: " + relative)
    return raw


def dump(path, value):
    raw = (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    with Path(path).open("xb") as stream:
        stream.write(raw)
    return dict(path=str(Path(path).resolve()), **identity(raw))


def module(raw, path, name, extra=None):
    result = types.ModuleType(name)
    result.__file__ = str(path)
    result.__dict__.update(extra or {})
    sys.modules[name] = result
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


image_path = ROOT / "tests/common2699_original35_v1/image.py"
image = module(original(str(image_path.relative_to(ROOT))), image_path, "logical147_exact2699_image")
u = image.base


def source_paths():
    own = ("binding.py", "derive.py", "capture.py", "entry.py", "native.py",
           "read.py", "run.py", "check.py", "original-inputs.json", "README.md")
    binder = module(original("tests/unified_retained_leaf_layout_v1/binding.py"),
                    image.BINDER_PATH, "logical147_complete_current_source_census")
    return sorted({*(HERE / name for name in own), *(ROOT / name for name in PINS),
                   *image.producer_paths(), *binder.source_paths(),
                   ROOT / "tools/current_runtime/qualification.py",
                   ROOT / "tools/current_runtime/source/runtime.hepta",
                   *(ROOT / "validation/logical-reductions-reference" / name for name in
                     ("manifest.json", "report.json.xz", "execution.json",
                      "previous-138-report.json.xz", "previous-138-execution.json"))})


def source_census():
    for relative in PINS:
        original(relative)
    return {str(path): identity(read(path)) for path in source_paths()}


class Inputs:
    def __init__(self):
        self.rows = {}

    def bind(self, path, expected=None):
        path = Path(path).resolve(strict=True)
        raw = read(path, expected if isinstance(expected, str) else None)
        pin = identity(raw)
        if isinstance(expected, dict):
            need(pin == {k: expected[k] for k in ("bytes", "sha256")}, "complete declared input")
        need(self.rows.setdefault(str(path), pin) == pin, "whole input unchanged")
        return raw

    def recheck(self):
        for path, pin in list(self.rows.items()):
            self.bind(path, pin)


def make_build_config(output, outer, parent, common, donor):
    config = dict(schema=image.CONFIG_SCHEMA, image_admission=image.KIND,
        original_repository=str(ROOT), build_directory=str(outer.parent / "native"),
        derivations_directory=str(output / "derivations"),
        build_inputs=dict(schema=image.BUILD_CONFIG_SCHEMA,
            outer_reports={"2699": str(outer), "2678": str(parent), "2671": str(common)},
            donor_parent_source=str(donor)), producers=source_census())
    path = output / "build-inputs.json"
    dump(path, config)
    return path


class Context:
    def __init__(self, path):
        self.path = Path(path).resolve(strict=True)
        self.raw = read(self.path)
        self.value = json.loads(self.raw)
        need(self.value["schema"] == "heptatorch.common2699.logical147.context.v1",
             "explicit logical147 current image context")
        self.outer = Path(self.value["outer_build_report"]["path"]).resolve(strict=True)
        self.build = self.outer.parent / "native"
        self.proof_path = Path(self.value["complete_build_before"]["path"])
        for name in ("outer_build_report", "complete_build_before", "build_inputs"):
            pin = self.value[name]
            need(identity(read(pin["path"])) == {k: pin[k] for k in ("bytes", "sha256")},
                 "whole original context input: " + name)
        self.proof = json.loads(read(self.proof_path))
        self.linker_sha256 = json.loads(read(self.build / "build.json"))["linker_sha256"]
        for p, pin in self.value["producers"].items():
            need(identity(read(p)) == pin, "complete actual logical147 producer: " + p)
        need(self.value["source_sha256"] == SOURCE and self.value["native_sha256"] == IMAGE,
             "actual complete2699 source and native image")

    def paths(self):
        return sorted({self.path, self.outer, self.proof_path,
                       Path(self.value["build_inputs"]["path"]),
                       *(Path(p) for p in self.value["producers"])})

    def admit_build(self, directory, bind, expected=None):
        need(Path(directory).resolve(strict=True) == self.build, "same complete2699 native directory")
        for p in self.paths():
            bind(p)
        need(bind(self.path) == self.raw, "unchanged complete execution context")
        for p, pin in self.value["producers"].items():
            need(identity(bind(Path(p), pin["sha256"])) == pin, "complete execution source census")
        image.validate(self.proof, self.outer, bind)
        built = json.loads(bind(self.build / "build.json", expected))
        need(built["source_sha256"] == SOURCE and built["native_sha256"] == IMAGE
             and built["linker_sha256"] == self.linker_sha256,
             "same actual linker already admitted by every original artifact predicate")
        return built


def span(raw, name):
    nodes = [n for n in ast.parse(raw).body if isinstance(n, ast.FunctionDef) and n.name == name]
    need(len(nodes) == 1, "one complete original definition: " + name)
    n = nodes[0]
    return b"".join(raw.splitlines(keepends=True)[n.lineno - 1:n.end_lineno])


def final_qualifier(report, build_sha, directory, inputs):
    path = ROOT / "tests/qualify_current_runtime.py"
    raw = original(str(path.relative_to(ROOT)))
    selected = span(raw, "require") + b"\n\n" + span(raw, "qualify_logical") + b"\n"
    owner = module(selected, path, "logical147_whole_original_final_qualifier",
                   dict(json=json, SOURCE=SOURCE, IMAGE=IMAGE))
    result = owner.qualify_logical(report, build_sha, directory, inputs)
    return result, dict(original=identity(raw), complete_functions=identity(selected),
        function_names=["require", "qualify_logical"], original_function_bytes_unchanged=True,
        only_globals_changed=["SOURCE", "IMAGE"], prior_qualification_transferred=False)

