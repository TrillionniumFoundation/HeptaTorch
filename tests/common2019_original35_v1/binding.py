"""Bind inherited regressions to one actual complete native build."""
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat


ROOT = Path(__file__).resolve().parents[2]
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


SOURCE = "0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
IMAGE = "babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c"
ADMISSION = ROOT / "tests/common2019_runtime_regressions_v1/build_admission.py"
ADMISSION_SHA = "22f0972bd9307176fbba70d4d6ca96f972d59319f5277e3291008500554497d5"


def bind_build(directory, expected, inputs):
    """Recheck all actual117 artifacts, every complete child and parent inverse."""
    directory = Path(directory).resolve()
    inputs.bind(ADMISSION, ADMISSION_SHA)
    spec = importlib.util.spec_from_file_location("original35_complete2019_admission", ADMISSION)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    for relative, row in module.current_inventory().items():
        inputs.bind(ROOT / relative, row["sha256"])
    raw = inputs.bind(directory / "build.json", expected)
    admitted = module.bind_current(directory / "build.json", directory / "heptatorch")
    require(admitted["source_sha256"] == SOURCE and admitted["native_sha256"] == IMAGE
            and admitted["functions"] == 2019 and admitted["units"] == 37,
            "exact complete current2019 actual build")
    source = inputs.bind(directory / "runtime.hepta", SOURCE)
    inputs.bind(directory / "heptatorch", IMAGE)
    matches = FUNCTION.findall(source)
    bodies = {name.decode(): body for body, name in matches}
    require(len(bodies) == len(matches) == 2019, "all unique actual2019 source bodies")
    built = dict(admitted, units_planned=admitted["units"],
                 complete_core_bodies_matched=len(bodies), actual_build_sha256=sha(raw),
                 original35_runtime_qualified_by_build_admission=False)
    return built, bodies


def build_binding(directory, inputs):
    raw = inputs.bind(Path(directory) / "build.json")
    bind_build(directory, sha(raw), inputs)
    return sha(raw)
