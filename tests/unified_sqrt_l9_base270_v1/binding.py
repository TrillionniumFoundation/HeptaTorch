"""Bind inherited regressions to one actual complete native build."""
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat


ROOT = Path('/data/heptatorch-26f138-original35-remaining-source-v1/repository')
FUNCTION = re.compile(rb"^(fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]* entry\([A-Za-z_][A-Za-z_0-9]*\)\n.*?^end\n)", re.M | re.S)


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def dump(path, value):
    path = Path(path)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")
    temporary.replace(path)


class Inputs:
    def __init__(self):
        self.records = {}

    def bind(self, path, expected=None):
        path = Path(path).absolute()
        require(not path.is_symlink(), "symlinked input: " + str(path))
        before = path.stat()
        require(stat.S_ISREG(before.st_mode), "nonregular input: " + str(path))
        raw = path.read_bytes()
        after = path.stat()
        fields = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
        require(fields(before) == fields(after), "input changed while read: " + str(path))
        row = dict(bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(after.st_mode))
        require(expected is None or row["sha256"] == expected, "input SHA mismatch: " + str(path))
        require(str(path) not in self.records or self.records[str(path)] == row,
                "bound input changed: " + str(path))
        self.records[str(path)] = row
        return raw

    def recheck(self):
        errors = []
        for path, row in list(self.records.items()):
            try:
                self.bind(path, row["sha256"])
            except BaseException as error:
                errors.append(dict(path=path, error=repr(error)))
        return errors


SOURCE = "7297311e3b25100760c316b68fc5a7d5d0247bb0157f2239eac9ab0885165853"
IMAGE = "631187656ed6e9cc1e592199cb1d3bfbb1020912a57a74de3919b4b92809d5de"
ADMISSION = Path(__file__).with_name("build_admission.py")
ADMISSION_SHA = "943e151cd3705e4cca18b5e1b3996b79168b1ca98ec510a8c595ae91bc9e973a"


def bind_build(directory, expected, inputs):
    """Run the full common2662 twenty-layer admission on every original request."""
    directory = Path(directory).resolve()
    inputs.bind(ADMISSION, ADMISSION_SHA)
    if '_complete_admission_module' not in globals():
        spec = importlib.util.spec_from_file_location("original270_complete2662_admission", ADMISSION)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        globals()['_complete_admission_module'] = module
    built = globals()['_complete_admission_module'].admit(directory, expected, inputs)
    source = inputs.bind(directory / "runtime.hepta", SOURCE)
    inputs.bind(directory / "heptatorch", IMAGE)
    matches = FUNCTION.findall(source)
    bodies = {name.decode(): body for body, name in matches}
    require(len(bodies) == len(matches) == 2662, "all unique actual2662 source bodies")
    return built, bodies


def build_binding(directory, inputs):
    raw = inputs.bind(Path(directory) / "build.json")
    bind_build(directory, sha(raw), inputs)
    return sha(raw)
