"""Whole original file custody, transport helpers and actual CodeType admission for typed2877 groups sessions."""
import ast
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FIXED = {
    "tests/rankn_expand_v1/run.py": {
        "bytes": 15155,
        "sha256": "46fc0e34d248edc292291507efd775c2204178b46f866dffa332d6eeca105bab"
    },
    "tests/rankn_expand_v1/fixed_cases.py": {
        "bytes": 4487,
        "sha256": "fe5ef6e001fa683905daa89af648309a2c7261383c323093bbb07d0aee027a2f"
    },
    "tests/differentiable_view_native_review/protocol.py": {
        "bytes": 4215,
        "sha256": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9"
    },
    "tests/differentiable_view_native_review/owner_client.py": {
        "bytes": 9780,
        "sha256": "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"
    },
    "tests/rankn_views/owner_cas.py": {
        "bytes": 3583,
        "sha256": "7399f07c393af45599670e59d6aa2aaa755743a489f36e022e65157c20dcb68b"
    },
    "tests/rankn_views/observer.py": {
        "bytes": 13429,
        "sha256": "8af3e34c5612c7663446b378952912f98735b151099928ae8b0f373bbbec2881"
    },
    "tests/rankn_tensor/observer.py": {
        "bytes": 6156,
        "sha256": "59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547"
    },
    "tests/current_runtime_process.py": {
        "bytes": 9586,
        "sha256": "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
    }
}
MODEL_INPUTS = {}
LOCAL_NAMES = ("common.py", "physical.py", "cold_binding.py", "native_admission.py", "binding.py", "plan.py", "native.py", "replay.py", "reference.py", "resources.py", "negative.py", "check.py", "launch.py", "qualify.py", "groups.py", "transport.py", "custody.py", "contract.json", "source-edits.json", "README.md")
STAT_FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")

def need(ok, reason):
    if not ok:
        raise AssertionError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def write_json(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")


class Inputs:
    def __init__(self):
        self.raw, self.facts = {}, {}

    def read(self, path, expected=None):
        path = Path(path).absolute()
        need(path == path.resolve(strict=True) and path.is_file() and not path.is_symlink(),
             "ordinary canonical complete input: " + str(path))
        opened = path.lstat()
        with path.open("rb") as stream:
            before = os.fstat(stream.fileno())
            raw = stream.read()
            after = os.fstat(stream.fileno())
        fields = {key:getattr(before, key) for key in STAT_FIELDS}
        need(stat.S_ISREG(before.st_mode) and len(raw) == before.st_size
             and fields == {key:getattr(after, key) for key in STAT_FIELDS}
             and fields == {key:getattr(opened, key) for key in STAT_FIELDS}
             and fields == {key:getattr(path.lstat(), key) for key in STAT_FIELDS},
             "entire input inode and bytes stable: " + str(path))
        fact = identity(raw)
        if isinstance(expected, str):
            need(fact["sha256"] == expected, "complete pinned digest: " + str(path))
        elif expected is not None:
            need(fact == expected, "complete pinned bytes and digest: " + str(path))
        need(path not in self.raw or (self.raw[path] == raw and self.facts[str(path)]["stat"] == fields),
             "previous complete input and inode unchanged: " + str(path))
        self.raw[path] = raw
        self.facts[str(path)] = dict(**fact, mode=stat.S_IMODE(before.st_mode), stat=fields)
        return raw

    def json(self, path):
        return json.loads(self.read(path))

    def finish(self):
        for path, raw in list(self.raw.items()):
            need(self.read(path) == raw, "all complete inputs unchanged")
        return self.facts


def load(path, name, expected=None):
    inputs = Inputs()
    raw = inputs.read(path, expected)
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    inputs.finish()
    return result


def framework():
    inputs = Inputs()
    for relative, fact in FIXED.items():
        inputs.read(ROOT / relative, fact)
    original = load(ROOT / "tests/rankn_expand_v1/run.py", "main2817_original_runner",
                    FIXED["tests/rankn_expand_v1/run.py"])
    cas = load(ROOT / "tests/rankn_views/owner_cas.py", "main2817_original_owner_cas",
               FIXED["tests/rankn_views/owner_cas.py"])
    supervisor = load(ROOT / "tests/current_runtime_process.py", "main2817_original_supervisor",
                      FIXED["tests/current_runtime_process.py"])
    inputs.finish()
    return original, original.wire, cas, supervisor


def source_inventory():
    inputs = Inputs()
    result = {}
    for relative, fact in FIXED.items():
        result[relative] = identity(inputs.read(ROOT / relative, fact))
    for fact in MODEL_INPUTS.values():
        result[fact["path"]] = identity(inputs.read(ROOT / fact["path"],
            {key:fact[key] for key in ("bytes", "sha256")}))
    contract = inputs.json(HERE / "contract.json")
    for relative, fact in contract["fixed_inputs"].items():
        current = identity(inputs.read(ROOT / relative, fact))
        need(relative not in result or result[relative] == current,
             "one exact identity for each complete fixed application dependency")
        result[relative] = current
    for name in LOCAL_NAMES:
        path = HERE / name
        expected = contract["local_inputs"].get(name)
        need(name == "contract.json" or expected is not None,
             "every complete current groups source has its explicit contract identity")
        result[path.relative_to(ROOT).as_posix()] = identity(inputs.read(path, expected))
    for relative in contract["workflow_paths"]:
        result[relative] = identity(inputs.read(ROOT / relative))
    inputs.finish()
    return result


def snapshot_sources(output):
    facts = source_inventory()
    root = output / "producer"
    root.mkdir(exist_ok=False)
    for relative, fact in facts.items():
        raw = Inputs().read(ROOT / relative, fact)
        target = root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
        target.chmod(0o400)
        need(Inputs().read(target, fact) == raw, "complete actual producer snapshot")
    return facts


def inventory(root):
    inputs, result = Inputs(), {}
    for path in sorted(root.rglob("*"), key=lambda item:item.as_posix()):
        need(not path.is_symlink(), "no evidence symlink")
        if path.is_file():
            raw = inputs.read(path)
            result[path.relative_to(root).as_posix()] = dict(**identity(raw), mode=stat.S_IMODE(path.stat().st_mode))
    inputs.finish()
    return result


def complete_receipt(directory, argv, timeout, cwd, inputs=None):
    inputs = Inputs() if inputs is None else inputs
    directory = Path(directory).resolve(strict=True)
    report = inputs.json(directory / "runner.json")
    need(report["argv"] == [str(value) for value in argv]
         and report["timeout_seconds"] == timeout
         and report["started"] is True and report["exit_code"] == 0
         and report.get("timed_out", False) is False
         and report["stdout_EOF"] is report["stderr_EOF"] is True
         and report["forced_cleanup"] is False
         and not report.get("execution_error")
         and report["cleanup_errors"] == []
         and report["running_descendants_after_cleanup"] == []
         and report["terminated_process_groups"] == []
         and report["termination_method"] == "exact-PID-starttime-and-pidfd-signals",
         "whole original supervised process completed with both EOFs and no cleanup")
    for name in ("stdout", "stderr"):
        raw = inputs.read(directory / ("runner." + name))
        need(identity(raw) == dict(bytes=report[name+"_bytes"],
                                  sha256=report[name+"_sha256"]),
             "complete actual unfiltered supervised stream")
    known = report["tracked_processes"]
    roots = [row for row in known if row["pid"] == report["pid"]]
    need(len(roots) == 1 and roots[0]["start_ticks"] > 0
         and roots[0]["session"] == roots[0]["process_group"] == report["pid"],
         "exact original supervisor root PID incarnation and owned session")
    need(len({(row["pid"],row["start_ticks"]) for row in known}) == len(known),
         "unique complete supervised process incarnations")
    need(Path(cwd).resolve(strict=True) == ROOT,
         "whole preserved process wrapper uses the physical repository cwd")
    return report


def code_value(code):
    fields = ("co_argcount", "co_posonlyargcount", "co_kwonlyargcount", "co_nlocals",
              "co_stacksize", "co_flags", "co_code", "co_names", "co_varnames",
              "co_filename", "co_name", "co_qualname", "co_firstlineno", "co_linetable",
              "co_exceptiontable", "co_freevars", "co_cellvars")
    return (tuple(getattr(code, name) for name in fields),
            tuple(code_value(value) if isinstance(value, types.CodeType) else value
                  for value in code.co_consts))


def actual_code(module, path, raw):
    compiled = compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
    expected = {}
    def collect(code):
        if code.co_name != "<module>":
            key = (code.co_qualname, code.co_firstlineno, code.co_name)
            expected.setdefault(key, []).append(code_value(code))
        for value in code.co_consts:
            if isinstance(value, types.CodeType):
                collect(value)
    collect(compiled)
    observed = {}
    for name, value in vars(module).items():
        if isinstance(value, types.FunctionType) and value.__module__ == module.__name__:
            observed[name] = value.__code__
        elif isinstance(value, type) and value.__module__ == module.__name__:
            for method_name, method in vars(value).items():
                if isinstance(method, (staticmethod, classmethod)):
                    method = method.__func__
                if isinstance(method, types.FunctionType):
                    observed[name+"."+method_name] = method.__code__
    tree = ast.parse(raw, filename=str(path))
    declared = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            declared.append(node.name)
        elif isinstance(node, ast.ClassDef):
            declared.extend(node.name+"."+method.name for method in node.body
                            if isinstance(method, (ast.FunctionDef, ast.AsyncFunctionDef)))
    need(set(observed) == set(declared), "every actual complete module/class function is accounted")
    for code in observed.values():
        key = (code.co_qualname, code.co_firstlineno, code.co_name)
        need(code_value(code) in expected.get(key, []),
             "entire actual CodeType including every nested code object equals complete physical source")
    return dict(path=str(path), source=identity(raw), actual_functions=sorted(observed),
                every_complete_actual_code_object_equal=True)

