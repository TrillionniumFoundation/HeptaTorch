#!/usr/bin/env python3
"""Execute a separate270 migration through the real same-run2090 admission.

Required predecessors are the existing complete original270 and owned-SGD
preparers. This entry keeps their namespaces and source contracts unchanged.
Only three default mathematical consumers receive a new state API.
"""
import argparse
import ast
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import stat
import sys
import traceback

HERE = Path(__file__).resolve().parent
SOURCE = "aa030e1fb2bdc341884dc773b2fa417aa162390ad5729e0607bf8244da5f81df"
INHERITED = "tests/successor2090_inherited270_v1"
OWNED = "tests/successor2090_owned_sgd_v1"


def need(value, rule):
    if not value:
        raise AssertionError(rule)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest())


def identity(state):
    return [state.st_dev, state.st_ino, state.st_size, state.st_mode,
            state.st_nlink, state.st_mtime_ns, state.st_ctime_ns]


def stable(path, expected=None):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path, "canonical ordinary source " + str(path))
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "single-link ordinary complete input")
    fd = os.open(path, os.O_RDONLY | os.O_CLOEXEC | os.O_NOFOLLOW)
    try:
        need(identity(os.fstat(fd)) == identity(before), "same opened source")
        parts = []
        while True:
            part = os.read(fd, 1 << 20)
            if not part:
                break
            parts.append(part)
        need(identity(os.fstat(fd)) == identity(before), "whole input through EOF")
    finally:
        os.close(fd)
    raw = b"".join(parts)
    need(len(raw) == before.st_size and identity(path.lstat()) == identity(before),
         "full unchanged pathname identity")
    result = dict(pin(raw), path=str(path), physical=identity(before))
    if expected is not None:
        wanted = {"sha256": expected} if isinstance(expected, str) else expected
        need(all(result[key] == value for key, value in wanted.items()), "whole fixed input " + str(path))
    return raw, result


def put(path, raw, mode=0o644):
    path = Path(path).absolute()
    need(path.parent.resolve(strict=True) == path.parent, "canonical output parent")
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, mode)
    try:
        os.fchmod(fd, mode)
        at = 0
        while at < len(raw):
            count = os.write(fd, raw[at:])
            need(count > 0, "whole exclusive output")
            at += count
        os.fsync(fd)
    finally:
        os.close(fd)
    check, result = stable(path)
    need(check == raw, "full exclusive output reread")
    return result


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def load(path, name, expected):
    raw, _ = stable(path, expected)
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    need(name not in sys.modules, "no cached alternate module " + name)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


OUTER = "tools/ci/public_sgd_default270_run_v1"
ADAPTER = "tools/ci/public_sgd_default270_v1"
WORKFLOW = ".github/workflows/public-sgd-default270-v1.yml"
CONFIG_SCHEMA = "heptatorch.public-state.default270.formal-execution.v1"


def fixed_config(repository, expected_sha256):
    repository = Path(repository).absolute()
    need(repository.resolve(strict=True) == repository and HERE == repository / OUTER,
         "actual independent supervisor source namespace")
    raw, record = stable(HERE / "config.json", expected_sha256)
    value = json.loads(raw)
    need(value["schema"] == CONFIG_SCHEMA and value["candidate_source"]["sha256"] == SOURCE
         and value["candidate_source"]["bytes"] == 6586178
         and value["formal"] == dict(functions=2090, units=38, per_cold_processes=39,
                                     dual_cold_processes=78, artifacts=120)
         and value["scope"] == dict(original_cases=270, unchanged_consumers=267,
            migrated_SGD_consumers=3, original_steps_each=6, original_refusals=14,
            legacy_frames=281, original_SGD_queries=21, original_SGD_values=63,
            Version_exceptions_allowed=0)
         and value["process_timeout_seconds"] == 1800
         and value["minimum_free_bytes"] == 512 << 20
         and value["actual_new_native"] is None and value["actual_new_Torch"] is None,
         "fixed actual-run admission and finite migrated scope")
    need("config.json" not in value["files"] and set(value["parents"]) == {"inherited", "owned"},
         "noncircular complete outer source contract and both unchanged ancestors")
    observed = set()
    for path in HERE.rglob("*"):
        state = path.lstat()
        need(not stat.S_ISLNK(state.st_mode), "no outer source aliases")
        if stat.S_ISDIR(state.st_mode):
            continue
        need(stat.S_ISREG(state.st_mode) and state.st_nlink == 1, "ordinary declared outer files")
        observed.add(path.relative_to(HERE).as_posix())
    need(observed == set(value["files"]) | {"config.json"},
         "entire outer package, including documentation, without undeclared members")
    for name, wanted in value["files"].items():
        relative = Path(name)
        need(not relative.is_absolute() and ".." not in relative.parts
             and relative.as_posix() == name, "canonical complete outer input")
        stable(HERE / relative, wanted)
    adapter_names = {name[len(ADAPTER) + 1:] for name in value["repository_inputs"]
                     if name.startswith(ADAPTER + "/")}
    observed_adapter = set()
    for path in (repository / ADAPTER).rglob("*"):
        state = path.lstat()
        need(not stat.S_ISLNK(state.st_mode), "no fixed adapter source aliases")
        if stat.S_ISDIR(state.st_mode):
            continue
        need(stat.S_ISREG(state.st_mode) and state.st_nlink == 1, "ordinary fixed adapter sources")
        observed_adapter.add(path.relative_to(repository / ADAPTER).as_posix())
    need(len(adapter_names) == 16 and observed_adapter == adapter_names,
         "entire unchanged sixteen-member adapter, without added runtime files")
    return value, raw, record


def inputs(repository, expected_sha256):
    config, raw, config_record = fixed_config(repository, expected_sha256)
    expected = dict(config["repository_inputs"])
    for name, wanted in config["files"].items():
        path = OUTER + "/" + name
        need(path not in expected, "disjoint outer and ancestor source roles")
        expected[path] = wanted
    need(OUTER + "/config.json" not in expected and WORKFLOW not in expected,
         "noncircular config and actual workflow binding")
    expected[OUTER + "/config.json"] = pin(raw)
    workflow, workflow_record = stable(repository / WORKFLOW)
    expected[WORKFLOW] = pin(workflow)
    need(len(expected) == config["complete_fixed_input_count"], "entire frozen input census")
    records, parsed = {}, []
    for name, wanted in sorted(expected.items()):
        relative = Path(name)
        need(not relative.is_absolute() and ".." not in relative.parts
             and relative.as_posix() == name, "canonical complete source role")
        body, records[name] = stable(repository / relative, wanted)
        if relative.suffix == ".py":
            ast.parse(body, filename=name)
            compile(body, name, "exec", dont_inherit=True, optimize=0)
            parsed.append(name)
    need(records[OUTER + "/config.json"] == config_record
         and records[WORKFLOW] == workflow_record, "full config and workflow identity")
    return config, dict(schema="heptatorch.public-state.default270.fixed-inputs.v1",
        complete_records=records, source_count=len(records), Python_AST_and_compile_only=parsed,
        native_executed=False, Torch_executed=False)


def checked_module(repository, relative, name, config):
    wanted = config["repository_inputs"].get(relative)
    if relative.startswith(OUTER + "/"):
        wanted = config["files"].get(relative[len(OUTER) + 1:])
    need(wanted is not None, "only a declared whole module may be loaded")
    return load(repository / relative, name, wanted)


def source_admission(repository, expected_config_sha256, inherited_sha, owned_sha):
    config, frozen = inputs(repository, expected_config_sha256)
    entry = checked_module(repository, ADAPTER + "/entry.py", "public_state_fixed_entry", config)
    own_table, own_records = entry.source_contract(config["adapter_contract"]["sha256"])
    for kind, expected in (("inherited", inherited_sha), ("owned", owned_sha)):
        path = repository / config["parents"][kind]["package"] / "source-contract.json"
        stable(path, expected)
    inherited = repository / config["parents"]["inherited"]["package"]
    sys.path.insert(0, str(inherited))
    raw, _ = stable(inherited / "source-contract.json", inherited_sha)
    inherited_table = json.loads(raw)
    gate = load(inherited / "qualify270.py", "public_state_original_270_gate",
                inherited_table["runtime_files"]["qualify270.py"])
    need(gate.ROOT == repository and gate.HERE == inherited,
         "unchanged inherited gate in its actual generated namespace")
    bound = gate.Inputs()
    need(gate.contract(inherited_sha, bound) == inherited_table,
         "all original generated and inherited source predicates")
    return config, frozen, entry, own_table, own_records, gate, bound


def authority(repository, config, entry, directory, built, inputs):
    inherited = repository / config["parents"]["inherited"]["package"]
    owned = repository / config["parents"]["owned"]["package"]
    one = json.loads(inputs.bind(inherited / "candidate-binding.json"))
    two = json.loads(inputs.bind(owned / "candidate-binding.json"))
    value = entry.same_authority(one, two, repository, directory)
    need(built["source_sha256"] == SOURCE and built["functions"] == 2090
         and built["units_planned"] == len(built["units"]) == 38
         and built["native_sha256"] == value["actual_elf"]["sha256"]
         and built["native_bytes"] == value["actual_elf"]["bytes"],
         "this run's exact first native image and both complete original admissions")
    return value


def command(repository, config, torch_python, directory, build_sha, inherited_sha, owned_sha, group):
    return [str(torch_python), "-B", str(repository / ADAPTER / "entry.py"),
        "--repository", str(repository), "--build-directory", str(directory),
        "--expected-build-sha256", build_sha,
        "--expected-inherited-contract-sha256", inherited_sha,
        "--expected-owned-contract-sha256", owned_sha,
        "--expected-contract-sha256", config["adapter_contract"]["sha256"],
        "--output", str(group)]


def rebind_record_sets(report, entry, gate_inputs, owned_inputs):
    for name, expected in report["inputs"].items():
        need(entry.stable(Path(name))[1] == expected, "whole actual entry input identity: " + name)
    for label, tracker in (("inherited_inputs", gate_inputs), ("owned_inputs", owned_inputs)):
        for name, expected in report[label].items():
            tracker.bind(Path(name), expected["sha256"])
            need(tracker.records[name] == expected, "all original actual " + label + ": " + name)
    need(gate_inputs.recheck() == [] and owned_inputs.recheck() == [],
         "both complete original input trackers remain unchanged")
