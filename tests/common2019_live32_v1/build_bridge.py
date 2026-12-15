"""Admit the complete current2019 build for the unchanged live32 oracle."""
import hashlib
import importlib.util
from pathlib import Path
import sys

ROOT = None
SOURCE = "0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
IMAGE = "babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c"
BINDING_SHA = "20b4cd09a61762d81fcee61868288f4d73b50db3907ea6303188d9748f5508c6"

def need(ok, message):
    if not ok:
        raise ValueError(message)

def bind_repository(repository):
    global ROOT
    repository = Path(repository).resolve(strict=True)
    need(ROOT is None or ROOT == repository, "one fixed repository")
    ROOT = repository

def admit_build(directory, expected_build_sha256, binary, source):
    need(ROOT is not None and not sys.flags.optimize, "explicit repository and enabled assertions")
    directory = Path(directory).resolve(strict=True)
    need(Path(binary).resolve(strict=True) == directory / "heptatorch"
         and Path(source).resolve(strict=True) == directory / "runtime.hepta",
         "the exact complete build source and executable")
    path = ROOT / "tests/common2019_original35_v1/binding.py"
    raw = path.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == BINDING_SHA, "fixed whole current2019 binding")
    spec = importlib.util.spec_from_file_location("live32_complete2019_binding", path)
    binding = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), binding.__dict__)
    inputs = binding.Inputs()
    inputs.bind(path, BINDING_SHA)
    bridge = ROOT / "tests/common2019_live32_v1/build_bridge.py"
    need(inputs.bind(bridge) == inputs.bind(Path(__file__)), "the executed bridge is unchanged")
    built, bodies = binding.bind_build(directory, expected_build_sha256, inputs)
    need(built["source_sha256"] == SOURCE and built["native_sha256"] == IMAGE
         and built["functions"] == len(bodies) == 2019 and built["units"] == 37,
         "all current2019 bodies and all37 units")
    artifacts = built["complete_native_artifacts"]
    need(len(artifacts["artifacts"]) == 117, "all117 complete native artifacts")
    for name, row in artifacts["artifacts"].items():
        relative = Path(name)
        need(not relative.is_absolute() and ".." not in relative.parts, "exact relative artifact")
        raw = inputs.bind(directory / relative, row["sha256"])
        need(len(raw) == row["bytes"], "complete artifact bytes")
    for path, row in ((directory / "manifest.json", artifacts["manifest"]),
                      (directory / "build.json", built["build_report"]),
                      (directory.parent / "candidate.json", built["candidate"])):
        need(len(inputs.bind(path, row["sha256"])) == row["bytes"], "entire build manifest and receipts")
    for path, row in built["source_files"].items():
        need(len(inputs.bind(Path(path), row["sha256"])) == row["bytes"], "all actual build producer bytes")
    need(not inputs.recheck(), "all actual admitted inputs remain unchanged")
    return dict(schema="heptatorch.common2019.live32.complete-build-bridge.v1",
        source_sha256=SOURCE, native_sha256=IMAGE, functions=2019, units=37, artifacts=117,
        actual_build_sha256=expected_build_sha256, complete_current_build=built,
        files=inputs.records, native_executed=False, runtime_qualified=False,
        old701_admission_executed=False, full_pytorch_rewrite_complete=False)
