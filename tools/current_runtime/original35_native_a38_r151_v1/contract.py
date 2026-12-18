"""Whole-input binding for the actual a38 original35 qualification."""
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys

HERE = Path(__file__).resolve().parent
SOURCE = (11127081, "a38b5f15071959f8b092a04730012ce0266d1ab084c535908c036c7749305569")
NATIVE = (12533760, "37a0ae3f3efbc56c7343628eefe16fc4e7feaa8ba4e0c40f97f25c65c7bd95b3")
SUPERVISOR = (9586, "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
TOOL_BUILD = (52735, "877bcd13718edab5160d36fd4ab2da94c22078fa5301844c8f8d97c07ed7eeae")
STAT_FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")


def need(value, message):
    if not value:
        raise ValueError(message)


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "regular input: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    need(tuple(getattr(before, name) for name in STAT_FIELDS) ==
         tuple(getattr(after, name) for name in STAT_FIELDS) and len(raw) == after.st_size,
         "complete stable input: " + str(path))
    return raw


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def pinned(path, expected):
    raw = read(path)
    need(identity(raw) == {key: expected[key] for key in ("bytes", "sha256")},
         "whole input identity: " + str(path))
    if "mode" in expected:
        need(stat.S_IMODE(Path(path).stat().st_mode) == expected["mode"], "input mode: " + str(path))
    return raw


def fixed(path, value):
    return pinned(path, dict(bytes=value[0], sha256=value[1]))


def save(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_bytes(raw)
    temporary.replace(path)
    return identity(raw)


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[name] = value
    spec.loader.exec_module(value)
    return value


def check_inputs(config):
    need(config["schema"] == "heptatorch.original35-a38-native-execution.v1", "fixed execution schema")
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,
         "isolated assertion-enabled -I -S -B interpreter")
    for spelling, expected in config["fixed_inputs"].items():
        pinned(spelling, expected)
    scope = json.loads(read(HERE / "scope.json"))
    need(len(scope["cases"]) == 35 and sum(scope["cases"].values()) == 16365
         and len(scope["stages"]) == 33, "complete original denominators")
    candidate = Path(config["candidate"]).resolve(strict=True)
    build = Path(config["build"]).resolve(strict=True)
    need(str(candidate) == config["candidate"] and str(build) == config["build"], "actual canonical roots")
    fixed(build / "runtime.hepta", SOURCE)
    fixed(build / "heptatorch", NATIVE)
    raw = pinned(build / "build.json", config["build_report"])
    need(identity(raw)["sha256"] == config["build_sha256"], "one complete actual native receipt")
    preflight = json.loads(pinned(config["source33_report"], config["source33_report_pin"]))
    need(preflight["status"] == "PASS_SOURCE_ADMISSION_ONLY" and preflight["failures"] == []
         and preflight["repository"] == str(candidate)
         and preflight["source_sha256"] == SOURCE[1] and preflight["native_sha256"] == NATIVE[1],
         "actual complete source33 admission of this checkout and native image")
    need([row["name"] for row in preflight["stages"]] == scope["stages"]
         and all(row["status"] == "PASS_SOURCE_ADMISSION_ONLY" for row in preflight["stages"]),
         "all original33 ordered source stages")
    need((preflight["original_group_count"], preflight["original_case_count"],
          preflight["mandatory_f64_cases"], preflight["mandatory_f64_sessions"]) == (35, 16365, 1124, 1175),
         "original35 and mandatory F64 view population")
    need(preflight["numerical_execution_performed"] is False
         and preflight["native_executable_executed"] is False and preflight["original35_qualified"] is False,
         "source-only gate remains labelled")
    for spelling, expected in preflight["inputs"].items():
        pinned(spelling, expected)
    tool = Path(config["tool_build"]).resolve(strict=True)
    fixed(tool / "build.json", TOOL_BUILD)
    need(Path(config["stack_build"]).resolve(strict=True) == tool / "stack-build",
         "same independently built Generator tool bundle")
    fixed(config["supervisor"], SUPERVISOR)
    required = [HERE / name for name in ("contract.py", "scope.json", "run.py", "generator.py", "process.py")]
    required += [candidate / "tests/qualify_current_runtime.py", candidate / "tests/f64_view/run.py",
                 candidate / "tests/f64_view/qualify.py", Path(config["python"]).resolve(strict=True),
                 Path(config["torch_python"]).resolve(strict=True)]
    need(Path(config["supervisor"]) == HERE / "process.py", "fixed original adjacent supervisor")
    for path in required:
        need(str(path) in config["fixed_inputs"], "explicit execution input: " + str(path))
    return candidate, build, scope
