#!/usr/bin/env python3
"""Replay unchanged finite allocation checks over this fresh job's complete files.

The original workflow owns every native process. This program performs no HTTP,
process launch, executable replay or live-memory read. Original archive failures
remain failures; local file admission is a separate, current-job contract.
"""
import argparse
import ast
import base64
import copy
import hashlib
import io
import itertools
import json
import math
import os
from pathlib import Path, PurePosixPath
import re
import signal
import stat
import struct
import sys
import time
import traceback
import types
import zlib

PREFIX = "continuation/f64_nested_sub_v1/allocation-followup-v1/fresh-local-finite-v1/"
REPOSITORY = "TrillionniumFoundation/HeptaTorch"
WORKFLOW_NAME = "Unified4005 F64 MSE scalar view44 native"
WORKFLOW_PATH = ".github/workflows/hia-private-allocation-fresh-local-finite.yml"
MAX_SOURCE = 1048576
MAX_SMALL = 16777216
MAX_FINITE = 67108864
MAX_REPORT = 536870912
MAX_STREAM = 2147483648
CONSOLE_LIMIT = 2097152
FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
REPLAY_NAMES = ("need", "identity", "encode", "decode", "same", "safe_relative",
                "regular", "save", "original_modules", "required_raw_members", "framed",
                "RecordedSession", "RecordedProbe", "original_outer_receipt", "replay_side")
CONTROL_NAMES = (
    "complete-file-three-identities",
    "complete-local-CAS-read-and-final-recheck",
    "wrong-whole-file-identity-refused",
    "relative-path-escape-refused",
    "wrong-raw-side-refused",
    "non-CAS-path-refused",
    "wrong-read-reference-refused",
    "unconsumed-CAS-member-refused",
    "same-length-CAS-rewrite-refused",
    "oversized-CAS-reference-refused",
    "symlink-refused",
    "multiple-links-refused",
    "different-run-scope-refused",
    "different-job-context-refused",
    "oversized-complete-file-index-only-without-partial-payload",
    "following-small-report-emitted-completely-within-total-budget",
    "annotated-original-workflow-role-refused",
    "complete-original-workflow-program-extraction",
    "under-indented-nonblank-workflow-line-refused",
    "unterminated-original-Python-heredoc-refused",
    "complete-original-module-receipts-with-physical-common-readback",
    "original-implicit-common-receipt-omission-refused",
    "changed-original-selected-symbol-identity-refused",
)

WORKFLOW_PARSER_EXPECTED = {
    "original_workflow": {
        "heredocs": [
            {
                "blob_sha": "77085180d110755acf72918a91b20a2ab22df3b3",
                "bytes": 2225,
                "sha256": "3eb6d7bba863b3d0a1258752266fa89e65107d4557858cd46feb031e1b18f279"
            },
            {
                "blob_sha": "58f2d03052e7442216fc2f0a0b11e2caaf22304b",
                "bytes": 3309,
                "sha256": "0314e23c094096deee017d739c31284c9c662185f9427a3cb54433d75d01da22"
            },
            {
                "blob_sha": "c874029e6173b5a9b533a73bf320a470f182d527",
                "bytes": 366,
                "sha256": "b16bb361e6c71c7ed1764ab06aa566f775d4199adc5dcc6604714a3ef10838d5"
            },
            {
                "blob_sha": "2bff7972b7471f7110a629fa0d0c7908038dc82d",
                "bytes": 905,
                "sha256": "4da83d3cfca498f16d0f45f8fe15f2285e56dd9dde9d9e7e609b997b1b534d76"
            },
            {
                "blob_sha": "955dba66d10185253c3dd89db22b92cd870d9033",
                "bytes": 2027,
                "sha256": "01be2207b61d69170f4645cc589a1bcf0d70f33dfa2be91338b1d3d80a11be5f"
            },
            {
                "blob_sha": "ab9686a50e92f20725f89ec7cf75eb6520637844",
                "bytes": 2383,
                "sha256": "b38b5756b16d31c77c2e4bc0192773db502c8b1b39ccce7776f8d83bcce3cf65"
            },
            {
                "blob_sha": "ace61e843a5f1d7e486b1b314f48498f4076faa6",
                "bytes": 14359,
                "sha256": "7725f5079a924a784da843bfd583669de357fa7638cc027b27d70340f1bc6a87"
            }
        ],
        "commands": [
            {
                "blob_sha": "2c74cfec8d4a2bd00d38d606dcac19c8345e131a",
                "bytes": 131,
                "sha256": "644165ba113b8e7078149ba150a43bed8da49cce01df2ddbcf0b257289ed0408"
            },
            {
                "blob_sha": "29ee8e9bf78b936ac7d1850a7ba912befb884677",
                "bytes": 108,
                "sha256": "59f1639871913a47927d43a8cf6e7cd210e57a851da57ec348d684512bfb162c"
            }
        ]
    },
    "emitter_workflow": {
        "heredocs": [
            {
                "blob_sha": "812159b3b516572c9fc9b299236e0360a3e40596",
                "bytes": 13224,
                "sha256": "a39223c8b9f76b99a0a5e59432b6aee82fd9a5f7eb10dff5f0df871a02102f41"
            }
        ],
        "commands": []
    }
}

def need(value, message):
    if not value:
        raise ValueError(message)

def identity(raw):
    need(type(raw) is bytes, "whole bytes")
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")

def decode(raw):
    def pairs(rows):
        value = {}
        for key, item in rows:
            need(key not in value, "no duplicate JSON key")
            value[key] = item
        return value
    return json.loads(raw.decode("utf-8", "strict"), object_pairs_hook=pairs,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))

def same(left, right):
    return encode(left) == encode(right)

def relative(root, name):
    need(type(name) is str and name and "\\" not in name, "nonempty relative path")
    path = PurePosixPath(name)
    need(not path.is_absolute() and path.as_posix() == name
         and all(part not in (".", "..") for part in path.parts), "normalized relative path")
    result = root
    for part in path.parts:
        result = result / part
        need(not result.is_symlink(), "no symlink path component")
    return result

def whole(path, expected=None, bound=MAX_SMALL):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path and not path.is_symlink(), "canonical whole file")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
         and type(bound) is int and 0 <= before.st_size <= bound, "bounded single-link regular file")
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        need(all(getattr(before, key) == getattr(opened, key) for key in FIELDS), "same opened file")
        raw = stream.read(before.st_size + 1)
        need(stream.read(1) == b"", "whole file EOF")
        after = os.fstat(stream.fileno())
    final = path.lstat()
    need(all(getattr(before, key) == getattr(after, key) == getattr(final, key) for key in FIELDS)
         and len(raw) == before.st_size <= bound, "stable complete physical read")
    pin = identity(raw)
    if expected is not None:
        need(type(expected) is dict and pin == {key:expected[key] for key in ("blob_sha", "bytes", "sha256")},
             "whole file three identities")
    return raw, dict(path=str(path), identity=pin,
                     physical={key:getattr(final, key) for key in FIELDS})

def save(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        need(stream.write(raw) == len(raw), "complete output write")
        stream.flush()
        os.fsync(stream.fileno())
    actual, fact = whole(path, bound=max(len(raw), 1))
    need(actual == raw, "complete saved bytes read back")
    return fact

def context(root, scope, environment):
    root, scope = root.absolute(), scope.absolute()
    need(root.resolve(strict=True) == root and root.is_dir(), "actual canonical repository")
    keys = ("GITHUB_REPOSITORY", "GITHUB_WORKFLOW", "GITHUB_JOB", "GITHUB_RUN_ID",
            "GITHUB_RUN_ATTEMPT", "GITHUB_SHA", "GITHUB_REF", "GITHUB_WORKSPACE")
    value = {key:environment.get(key) for key in keys}
    need(value["GITHUB_REPOSITORY"] == REPOSITORY and value["GITHUB_WORKFLOW"] == WORKFLOW_NAME
         and value["GITHUB_JOB"] == "native"
         and value["GITHUB_REF"] == "refs/heads/hia/continuation-20261215"
         and value["GITHUB_WORKSPACE"] == str(root), "same actual repository workflow job and checkout")
    need(type(value["GITHUB_RUN_ID"]) is str and re.fullmatch(r"[1-9][0-9]*", value["GITHUB_RUN_ID"])
         and type(value["GITHUB_RUN_ATTEMPT"]) is str and re.fullmatch(r"[1-9][0-9]*", value["GITHUB_RUN_ATTEMPT"])
         and type(value["GITHUB_SHA"]) is str and re.fullmatch(r"[0-9a-f]{40}", value["GITHUB_SHA"]),
         "actual run attempt and full commit identity")
    head, unused = whole(root / ".git" / "HEAD", bound=1024)
    need(head == (value["GITHUB_SHA"] + "\n").encode("ascii"), "exact current detached checkout HEAD")
    suffix = "unified4005-scalar-native/" + value["GITHUB_RUN_ID"] + "-" + value["GITHUB_RUN_ATTEMPT"]
    need(scope == root / "build" / suffix and scope.resolve() == scope
         and environment.get("MSE4005_SCOPE") == str(scope), "exact current job output scope")
    return dict(environment=value, repository=str(root), scope=str(scope), scope_relative_to_build=suffix,
                fresh_same_job_files=True, old_archive_read=False, HTTP_requests=0)

def source_segment(raw, node):
    return (ast.get_source_segment(raw.decode("utf-8"), node) + "\n").encode("utf-8")

def selected_module(raw, filename, names, namespace):
    tree = ast.parse(raw, filename=filename)
    selected, receipts = [], []
    definitions = {node.name:node for node in tree.body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
    need(len(definitions) == sum(isinstance(node, (ast.FunctionDef, ast.ClassDef)) for node in tree.body),
         "one original definition per name")
    for name in names:
        node = definitions[name]
        selected.append(node)
        receipts.append(dict(name=name, complete_body=identity(source_segment(raw, node))))
    selected.sort(key=lambda node:node.lineno)
    module = types.ModuleType("fresh_local_original_selected")
    module.__file__ = filename
    module.__dict__.update(namespace)
    exec(compile(ast.Module(body=selected, type_ignores=[]), filename, "exec", dont_inherit=True, optimize=0),
         module.__dict__)
    return module, receipts

def admit_fixed_roles(config, by_path):
    for pin in [config["program"], config["parent"], config["manifest"], config["original_workflow"],
                config["original_preflight"], config["emitter_workflow"], *config["original_fixed"].values()]:
        need(by_path.get(pin["path"]) == pin, "all executable and original roles belong to whole fixed closure")

def load_package(root, config_path, expected_sha256, scope, report):
    raw, fact = whole(config_path, bound=MAX_SOURCE)
    need(re.fullmatch(r"[0-9a-f]{64}", expected_sha256) and fact["identity"]["sha256"] == expected_sha256
         and config_path == root / PREFIX / "complete-input.json", "exact caller-bound package input")
    config = decode(raw)
    need(set(config) == {"schema", "status", "repository", "workflow_path", "program", "parent",
                         "manifest", "original_fixed", "original_workflow", "original_preflight",
                         "emitter_workflow", "complete_fixed_inputs", "source_controls",
                         "limits", "claim_boundary"}
         and config["schema"] == "heptatorch.private-allocation.fresh-local-finite-input.v1"
         and config["status"] == "PENDING_ACTUAL_SOURCE_FRESH_NATIVE_AND_LOCAL_REPLAY"
         and config["repository"] == REPOSITORY and config["workflow_path"] == WORKFLOW_PATH
         and config["program"]["path"] == PREFIX + "replay_fresh.py"
         and config["source_controls"] == list(CONTROL_NAMES)
         and config["limits"] == dict(source_bytes=MAX_SOURCE, small_member_bytes=MAX_SMALL,
             finite_raw_and_small_bytes=MAX_FINITE, complete_report_bytes=MAX_REPORT,
             complete_stdout_bytes=MAX_STREAM, complete_console_bytes=CONSOLE_LIMIT,
             original_high_address_bytes=536870912, original_owner_bytes=16777216,
             original_private_processes=48, original_process_seconds=120, original_child_seconds=600,
             fresh_replay_seconds=600, cleanup_seconds=30),
         "closed fresh package and unchanged original native limits")
    bound = context(root, scope, os.environ)
    report["actual_current_context"] = bound
    report["complete_package_input"] = fact
    pins = config["complete_fixed_inputs"]
    need(type(pins) is list and len({pin["path"] for pin in pins}) == len(pins)
         and pins == sorted(pins, key=lambda pin:pin["path"]), "complete sorted unique fixed inputs")
    by_path, bodies, before, compiled = {}, {}, [], []
    for pin in pins:
        need(set(pin) == {"path", "blob_sha", "bytes", "sha256"}, "closed complete source pin")
        body, observed = whole(relative(root, pin["path"]), pin, MAX_SOURCE)
        by_path[pin["path"]] = pin
        bodies[pin["path"]] = body
        before.append(dict(source=pin, fact=observed))
        if pin["path"].endswith(".py"):
            compile(body, str(root / pin["path"]), "exec", dont_inherit=True, optimize=0)
            compiled.append(dict(source=pin, complete_source_compiled=True))
    admit_fixed_roles(config, by_path)
    need(Path(__file__).resolve(strict=True) == root / config["program"]["path"]
         and whole(Path(__file__), config["program"], MAX_SOURCE)[0] == bodies[config["program"]["path"]],
         "entire actually executing program")
    report["complete_fixed_inputs"] = before
    report["compiled_python"] = compiled
    return config, bodies, before, bound

def complete_original_module_receipts(manifest, fixed, receipts):
    """Bind all loaded original bodies, including the separately loaded common module."""
    roles = ("common", "memory_observer", "observer", "wire", "native_run",
             "fixture_run", "driver", "original_outer_gate")
    need(type(manifest) is dict and set(manifest["modules"]) == set(roles),
         "closed original manifest module roles")
    expected, definition_count, constant_count = [], 0, 0
    for role in roles:
        spec = manifest["modules"][role]
        need(spec["pin"] == fixed[role], "exact original manifest module pin")
        if role in ("common", "memory_observer"):
            need(set(spec) == {"pin", "whole_module", "complete_original_source"}
                 and spec["whole_module"] is True,
                 "both original whole modules explicitly declared")
            expected.append(dict(role=role, whole_original_module=fixed[role]))
        else:
            need(set(spec) == {"pin", "constants", "definitions"},
                 "complete original selected-module declaration")
            definition_count += len(spec["definitions"])
            constant_count += len(spec["constants"])
            selected = spec["constants"] + spec["definitions"]
            need(len({item["name"] for item in selected}) == len(selected),
                 "no repeated original selected symbol")
            expected.append(dict(role=role, whole_original_source=fixed[role],
                complete_selected_bodies=[dict(name=item["name"], identity=item["identity"])
                                          for item in selected]))
    need(type(receipts) is list and receipts == expected,
         "complete original eight-module receipt roster and every selected symbol identity")
    counts = dict(definitions=sum(len(row.get("complete_selected_bodies", [])) for row in receipts),
                  whole_modules=sum("whole_original_module" in row for row in receipts))
    need(definition_count == 23 and constant_count == 16
         and counts == dict(definitions=39, whole_modules=2),
         "all original23 definitions16 constants and two complete original modules")
    return dict(original_native_definitions=definition_count,
                original_native_constants=constant_count, counts=counts,
                complete_module_receipts=copy.deepcopy(receipts))

def original_module_inventory(root, config, manifest, modules):
    """Read the two complete original modules before supplementing the legacy receipt list."""
    need(type(modules.C) is types.ModuleType
         and modules.C.__file__ == str(root / config["original_fixed"]["common"]["path"]),
         "original separately executed common module returned by the unchanged loader")
    whole_reads = []
    for role in ("common", "memory_observer"):
        pin = config["original_fixed"][role]
        raw, fact = whole(relative(root, pin["path"]), pin, MAX_SOURCE)
        spec = manifest["modules"][role]
        need(spec["pin"] == pin and spec["whole_module"] is True
             and raw == modules.bodies[role] == spec["complete_original_source"].encode("utf-8"),
             "complete actual original module agrees with loaded bytes and fixed manifest")
        checked, checked_fact = whole(relative(root, pin["path"]), pin, MAX_SOURCE)
        need(checked == raw and checked_fact == fact,
             "both complete original whole-module files remain unchanged")
        whole_reads.append(dict(role=role, source=pin, complete_actual_file=fact))
    common_receipt = dict(role="common", whole_original_module=config["original_fixed"]["common"])
    inventory = complete_original_module_receipts(
        manifest, config["original_fixed"], [common_receipt, *modules.source_receipts])
    inventory.update(
        original_loader_receipts=copy.deepcopy(modules.source_receipts),
        original_loader_receipt_counts=dict(
            definitions=sum(len(row.get("complete_selected_bodies", []))
                            for row in modules.source_receipts),
            whole_modules=sum("whole_original_module" in row for row in modules.source_receipts)),
        supplemental_common_receipt=common_receipt, complete_whole_module_files=whole_reads,
        original_loader_body_changed=False, original_loader_receipts_modified=False,
        separate_common_source_verified_by_original_loader=True)
    return inventory

def load_originals(root, config, bodies, bound, report):
    raw = bodies[config["parent"]["path"]]
    tree = ast.parse(raw)
    assignments = {node.targets[0].id:node for node in tree.body
                   if isinstance(node, ast.Assign) and len(node.targets) == 1
                   and isinstance(node.targets[0], ast.Name)}
    namespace = dict(ast=ast, base64=base64, copy=copy, hashlib=hashlib, itertools=itertools, json=json,
                     math=math, Path=Path, PurePosixPath=PurePosixPath, re=re, stat=stat, struct=struct,
                     sys=sys, time=time, traceback=traceback, types=types, zlib=zlib)
    names = ("FIXED", "MANIFEST_PIN", "MAX_OWNER", "MAX_MEMBER", "MAX_SELECTED", "MAX_TRANSFERRED", "HIGH_AS")
    exec(compile(ast.Module(body=[assignments[name] for name in names], type_ignores=[]),
                 str(root / config["parent"]["path"]), "exec", dont_inherit=True, optimize=0), namespace)
    need(namespace["FIXED"] == config["original_fixed"] and namespace["MANIFEST_PIN"] == config["manifest"],
         "original immutable manifest and exact original fixed sources")
    namespace.update(ORIGINAL_ROOT=str(root), ORIGINAL_SCOPE=bound["scope_relative_to_build"])
    original, receipts = selected_module(raw, str(root / config["parent"]["path"]), REPLAY_NAMES, namespace)
    def local_small_member(catalog, reader_report, role):
        need(type(catalog) is LocalCatalog and reader_report is catalog.report,
             "explicit local catalog adapter; no simulated ZIP reader report")
        return catalog.read(role)
    original.small_member = local_small_member
    modules = original.original_modules(root)
    manifest = decode(bodies[config["manifest"]["path"]])
    module_inventory = original_module_inventory(root, config, manifest, modules)
    counts = module_inventory["counts"]
    definition_count = module_inventory["original_native_definitions"]
    constant_count = module_inventory["original_native_constants"]
    need(definition_count == 23 and constant_count == 16 and counts == dict(definitions=39, whole_modules=2),
         "all original23 definitions16 constants and two complete original modules")
    rawstore = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == "RawStore")
    method = next(node for node in rawstore.body if isinstance(node, ast.FunctionDef) and node.name == "read")
    method_namespace = dict(original.__dict__)
    exec(compile(ast.Module(body=[method], type_ignores=[]), str(root / config["parent"]["path"]),
                 "exec", dont_inherit=True, optimize=0), method_namespace)
    LocalRawStore.read = method_namespace["read"]
    gate_raw = bodies[config["original_fixed"]["gate"]["path"]]
    gate_tree = ast.parse(gate_raw)
    gate_namespace = dict(C=modules.C, base64=base64, hashlib=hashlib, json=json, struct=struct)
    constants = [node for node in gate_tree.body if isinstance(node, ast.Assign)
                 and isinstance(node.targets[0], ast.Name) and node.targets[0].id in ("PASS", "RAW", "FINAL")]
    need(len(constants) == 3, "all original gate response constants")
    exec(compile(ast.Module(body=constants, type_ignores=[]), "<unchanged-gate-constants>", "exec"),
         gate_namespace)
    gate, gate_receipts = selected_module(gate_raw, str(root / config["original_fixed"]["gate"]["path"]),
        ("whole", "read_reference", "transport_readback", "admit_child"), gate_namespace)
    report["unchanged_original_sources"] = dict(
        parent=config["parent"], original_binding_variables=dict(
            ORIGINAL_ROOT=str(root), ORIGINAL_SCOPE=bound["scope_relative_to_build"]),
        complete_replay_definitions=receipts, complete_original_RawStore_read=identity(source_segment(raw, method)),
        original_native_definitions=definition_count, original_native_constants=constant_count,
        whole_original_modules=2, original_module_receipts=modules.source_receipts,
        complete_original_module_inventory=module_inventory,
        complete_original_gate_definitions=gate_receipts,
        old_consumer_source_changed=False, old_consumer_None_admissions_changed=False,
        archive_reader_called=False, live_process_or_memory_access=False)
    return original, modules, gate

def workflow_programs(raw):
    lines = raw.decode("utf-8").splitlines(keepends=True)
    blocks, commands, index = [], [], 0
    while index < len(lines):
        line = lines[index]
        match = re.fullmatch(r"( *)python3\.12[^\n]*<<'([A-Za-z_][A-Za-z_0-9]*)'\s*\n?", line)
        if match:
            indentation, delimiter = match.groups()
            index += 1
            body = []
            while index < len(lines) and lines[index].rstrip("\r\n") != indentation + delimiter:
                need(lines[index] in ("\n", "\r\n") or lines[index].startswith(indentation),
                     "complete unchanged workflow indentation")
                body.append(lines[index] if lines[index] in ("\n", "\r\n")
                            else lines[index][len(indentation):])
                index += 1
            need(index < len(lines), "closed complete Python heredoc")
            blocks.append("".join(body).encode("utf-8"))
        for command in re.finditer(r"\bpython3\.12\b[^\n]*?\s-c\s+'([^']*)'", line):
            commands.append(command.group(1).encode("utf-8"))
        index += 1
    return blocks, commands

def workflow_parser_regression(root, config):
    """Compile every complete fixed donor body, preserving the original empty line."""
    evidence, original_donor = [], None
    for role in ("original_workflow", "emitter_workflow"):
        pin = config[role]
        raw, fact = whole(relative(root, pin["path"]), pin, MAX_SOURCE)
        blocks, commands = workflow_programs(raw)
        expected = WORKFLOW_PARSER_EXPECTED[role]
        need([identity(body) for body in blocks] == expected["heredocs"]
             and [identity(body) for body in commands] == expected["commands"],
             "every complete original heredoc and single-quoted command body")
        compiled = []
        for index, body in enumerate(blocks + commands):
            compile(body, pin["path"] + ":parser-regression:" + str(index),
                    "exec", dont_inherit=True, optimize=0)
            compiled.append(identity(body))
        checked, checked_fact = whole(relative(root, pin["path"]), pin, MAX_SOURCE)
        need(checked == raw and checked_fact == fact, "complete original donor remains unchanged")
        evidence.append(dict(role=role, source=pin, complete_actual_file=fact,
                             heredoc_identities=expected["heredocs"],
                             command_identities=expected["commands"],
                             complete_compiled_programs=compiled))
        if role == "emitter_workflow":
            original_donor = raw
    need(original_donor is not None, "one complete original emitter donor")
    lines = original_donor.decode("utf-8").splitlines(keepends=True)
    need(lines[416] == "          python3.12 -I -S -B - <<'PY'\n"
         and lines[595] == "\n" and lines[596] == "          PY\n",
         "exact original observed command, literal empty line and closing delimiter")
    return dict(complete_original_workflows=evidence,
                complete_compiled_program_count=sum(len(row["complete_compiled_programs"])
                                                    for row in evidence),
                original_bare_empty_line_preserved=True,
                complete_original_multiline_bodies_preserved=True,
                original_native_program_count=9, original_emitter_program_count=1,
                actual_CPython_compile_only=True, actual_program_bodies_executed=False), lines


def workflow_binding(root, config, bodies, report):
    original = bodies[config["original_workflow"]["path"]]
    current, fact = whole(root / WORKFLOW_PATH, bound=MAX_SOURCE)
    old_blocks, old_commands = workflow_programs(original)
    blocks, commands = workflow_programs(current)
    need(len(blocks) == len(old_blocks) == 7 and len(commands) == len(old_commands) == 2
         and blocks == old_blocks and commands == old_commands, "all original7 inline and two command bodies unchanged")
    for index, raw in enumerate(blocks + commands):
        compile(raw, str(root / WORKFLOW_PATH) + ":original-inline:" + str(index),
                "exec", dont_inherit=True, optimize=0)
    need(current.startswith(("name: " + WORKFLOW_NAME + "\n").encode()), "original workflow display name")
    join = [raw for raw in old_blocks if b'heptatorch.nested-allocation.actual-two-cold-join.v1' in raw]
    need(len(join) == 1, "one complete original two-cold join program")
    tree = ast.parse(join[0])
    reports = [node for node in tree.body if isinstance(node, ast.Assign)
               and isinstance(node.targets[0], ast.Name) and node.targets[0].id == "report"]
    tries = [node for node in tree.body if isinstance(node, ast.Try)]
    need(len(reports) == len(tries) == 1 and len(tries[0].handlers) == 1 and tries[0].finalbody,
         "one unchanged original join validation body and retained original failure writer")
    nodes = [reports[0], *tries[0].body]
    report["original_workflow_binding"] = dict(
        original=config["original_workflow"], current=fact, complete_original_heredocs=[identity(x) for x in blocks],
        complete_original_command_bodies=[identity(x) for x in commands], complete_join_program=identity(join[0]),
        complete_unchanged_join_validation=identity(b"".join(source_segment(join[0], x) for x in nodes)),
        no_original_numeric_or_Owner_predicate_changed=True)
    return nodes, fact

def emitter_module(config, bodies):
    blocks, unused = workflow_programs(bodies[config["emitter_workflow"]["path"]])
    choices = [raw for raw in blocks if b"def emit_complete_or_index(" in raw]
    need(len(choices) == 1, "one whole fixed bounded-emitter source")
    module, receipts = selected_module(choices[0], config["emitter_workflow"]["path"],
        ("packet", "read_complete", "emit_complete_or_index", "save", "controls"),
        dict(base64=base64, hashlib=hashlib, io=io, json=json, os=os, stat=stat, sys=sys, Path=Path,
             PREFIX="HEPTATORCH-PRIVATE-FRESH-LOCAL-FINITE", LIMIT=CONSOLE_LIMIT, FIELDS=FIELDS))
    return module, receipts

class LocalCatalog:
    """Truthful local paths and physical facts; no ZIP/HTTP or historical reader fields."""
    def __init__(self, scope):
        self.scope = scope
        self.items, self.used, self.total = {}, set(), 0
        members = []
        def add(role, name, required):
            path = relative(scope, name)
            exists = path.exists() or path.is_symlink()
            need(exists or not required, "required fresh local file: " + role)
            members.append(dict(role=role, local_relative_path=name, present=exists, required=required))
            if exists:
                raw, fact = whole(path, bound=MAX_SMALL)
                self.total += len(raw)
                need(self.total <= MAX_FINITE, "complete finite small files within local total bound")
                self.items[role] = dict(raw=raw, fact=fact, path=path)
        add("private-capacity-build", "private-capacity-build/report.json", True)
        for side in ("a", "b"):
            base = "allocation-" + side + "/"
            for role, name in (
                ("setup-session", "application/setup/session.json"),
                ("setup-transport", "application/setup/transport/transport.json"),
                ("setup-requests", "application/setup/transport/requests.frames.bin"),
                ("setup-responses", "application/setup/transport/responses.frames.bin"),
                ("outer-process", "process/runner.json"),
                ("outer-stderr", "process/runner.stderr")):
                add(side + "-" + role, base + name, True)
            directory = relative(scope, base + "application/private-processes")
            need(directory.is_dir() and directory.resolve(strict=True) == directory, "whole private receipt directory")
            expected = {"%02d.json" % index for index in range(1, 49)}
            need({path.name for path in directory.iterdir()} <= expected, "no unplanned private receipt names")
            for index in range(1, 49):
                add(side + "-private-%02d" % index, base + "application/private-processes/%02d.json" % index, False)
        self.report = dict(schema="heptatorch.private-allocation.fresh-local-small-catalog.v1",
                           members=members, complete_present_members=len(self.items),
                           complete_present_bytes=self.total, archive_read=False, HTTP_requests=0)

    def read(self, role):
        need(role in self.items, "whole required local role present")
        self.used.add(role)
        row = self.items[role]
        return row["raw"], dict(schema=self.report["schema"], local_role=role, complete_file_fact=row["fact"])

    def finish(self):
        need(self.used == set(self.items), "all local small roles consumed")
        facts = []
        for role in sorted(self.items):
            item = self.items[role]
            raw, fact = whole(item["path"], item["fact"]["identity"], MAX_SMALL)
            need(raw == item["raw"] and fact == item["fact"], "all complete local small inputs unchanged")
            facts.append(dict(role=role, fact=fact))
        return dict(complete_local_catalog=self.report, complete_file_facts=facts,
                    all_members_consumed=True, all_complete_inputs_unchanged=True)

class LocalRawStore:
    def __init__(self, scope, planned, small_bytes):
        need(type(small_bytes) is int and 0 <= small_bytes <= MAX_FINITE, "true local small-file consumption")
        self.members, self.used, self.records = {}, set(), []
        self.selected_total = small_bytes
        for plan in planned:
            need(plan["side"] in ("a", "b") and plan["kind"] in ("setup-owner", "private-raw"),
                 "closed finite side and CAS kind")
            expected = plan["expected_identity"]
            need(type(expected) is dict and set(expected) in ({"bytes", "sha256"}, {"bytes", "sha256", "blob_sha"})
                 and type(expected["bytes"]) is int and 0 <= expected["bytes"] <= MAX_SMALL
                 and type(expected["sha256"]) is str and re.fullmatch(r"[0-9a-f]{64}", expected["sha256"]),
                 "bounded whole original CAS identity")
            prefix = "setup/owner-cas/" if plan["kind"] == "setup-owner" else "raw-cas/"
            name = plan["application_relative_path"]
            need(name == prefix + expected["sha256"] + ".bin", "exact same-side local CAS name")
            path = relative(scope, "allocation-" + plan["side"] + "/application/" + name)
            raw, fact = whole(path, bound=MAX_SMALL)
            need(all(fact["identity"][key] == value for key, value in expected.items()),
                 "complete original CAS reference equals actual local file")
            self.selected_total += len(raw)
            need(self.selected_total <= MAX_FINITE, "local finite small and CAS total never reset")
            key = (plan["side"], name)
            need(key not in self.members, "one exact local CAS member per side and path")
            self.members[key] = dict(raw=raw, pin=fact["identity"], path=path, fact=fact, plan=plan)
            self.records.append(dict(plan=plan, actual_complete_file=fact))
        # read() is installed from the exact original RawStore method, without edits.

    def finish(self):
        need(self.used == set(self.members), "all and only complete planned local CAS files consumed")
        for item in self.members.values():
            raw, fact = whole(item["path"], item["pin"], MAX_SMALL)
            need(raw == item["raw"] and fact == item["fact"], "all complete local raw inputs unchanged")
        return dict(complete_members=self.records, complete_member_count=len(self.records),
                    complete_finite_raw_and_small_bytes=self.selected_total,
                    all_members_consumed=True, all_complete_raw_inputs_unchanged=True,
                    archive_read=False, HTTP_requests=0, old_RangeFile_contract_claimed=False)

def source_controls(root, scope, output, emitter, config, modules):
    rows = []
    def passed(name, evidence):
        rows.append(dict(name=name, status="PASS", actual_CPython=True,
                         synthetic_source_fixture_only=True, evidence=evidence))
    def reject(name, operation):
        try:
            operation()
        except ValueError as error:
            passed(name, dict(actual_rejection=type(error).__name__, message=str(error)))
        else:
            raise AssertionError("source refusal accepted: " + name)
    fixture = output / "source-file-controls"
    fixture.mkdir()
    payload = b"complete local CAS source fixture\0\x01\xff"
    actual = save(fixture / "ordinary.bin", payload)
    passed(CONTROL_NAMES[0], dict(complete_actual_file=actual,
                                 complete_readback_equal=whole(fixture / "ordinary.bin")[0] == payload))
    def make(label):
        base = fixture / label
        base.mkdir()
        pin = identity(payload)
        name = "raw-cas/" + pin["sha256"] + ".bin"
        save(base / "allocation-a" / "application" / name, payload)
        plan = dict(side="a", kind="private-raw", expected_identity=pin, application_relative_path=name)
        return base, [plan], name
    base, plan, name = make("positive")
    store = LocalRawStore(base, plan, 0)
    need(store.read("a", name, identity(payload)) == payload, "actual original read method returns entire local bytes")
    passed(CONTROL_NAMES[1], store.finish())
    bad = dict(actual["identity"], sha256="0" * 64)
    reject(CONTROL_NAMES[2], lambda: whole(fixture / "ordinary.bin", bad))
    reject(CONTROL_NAMES[3], lambda: relative(fixture, "../escape"))
    base, plan, name = make("wrong-side")
    plan[0]["side"] = "c"
    reject(CONTROL_NAMES[4], lambda: LocalRawStore(base, plan, 0))
    base, plan, name = make("wrong-name")
    plan[0]["application_relative_path"] = "raw-cas/extra.bin"
    reject(CONTROL_NAMES[5], lambda: LocalRawStore(base, plan, 0))
    base, plan, name = make("wrong-read")
    store = LocalRawStore(base, plan, 0)
    reject(CONTROL_NAMES[6], lambda: store.read("a", name, bad))
    base, plan, name = make("unconsumed")
    store = LocalRawStore(base, plan, 0)
    reject(CONTROL_NAMES[7], store.finish)
    base, plan, name = make("changed")
    store = LocalRawStore(base, plan, 0)
    store.read("a", name, identity(payload))
    (base / "allocation-a" / "application" / name).write_bytes(b"x" * len(payload))
    reject(CONTROL_NAMES[8], store.finish)
    base, plan, name = make("oversized-reference")
    plan[0]["expected_identity"]["bytes"] = MAX_SMALL + 1
    reject(CONTROL_NAMES[9], lambda: LocalRawStore(base, plan, 0))
    os.symlink(fixture / "ordinary.bin", fixture / "symlink.bin")
    reject(CONTROL_NAMES[10], lambda: whole(fixture / "symlink.bin"))
    save(fixture / "hardlink-target.bin", payload)
    os.link(fixture / "hardlink-target.bin", fixture / "hardlink-copy.bin")
    reject(CONTROL_NAMES[11], lambda: whole(fixture / "hardlink-copy.bin"))
    reject(CONTROL_NAMES[12], lambda: context(root, scope.parent / "different-run", os.environ))
    bad_environment = dict(os.environ, GITHUB_JOB="other")
    reject(CONTROL_NAMES[13], lambda: context(root, scope, bad_environment))
    emitter.controls(output)
    raw, fact = whole(output / "emitter-source-controls" / "report.json")
    value = decode(raw)
    need(value["status"] == "PASS_ACTUAL_TWO_BOUNDED_FULL_FILE_EMITTER_SOURCE_CONTROLS"
         and value["passed_controls"] == 2 and value["actual_CPython"] is True
         and value["actual_file_IO"] is True and value["actual_native"] is False
         and value["actual_Torch"] is False and value["console_bytes_limit"] == CONSOLE_LIMIT
         and [row["name"] for row in value["controls"]] == list(CONTROL_NAMES[14:16])
         and all(row["status"] == "PASS" for row in value["controls"]),
         "actual two original complete-file emitter controls")
    for row in value["controls"]:
        passed(row["name"], row)
    by_path = {pin["path"]:pin for pin in config["complete_fixed_inputs"]}
    admit_fixed_roles(config, by_path)
    original_workflow = config["original_workflow"]
    original_raw, original_fact = whole(relative(root, original_workflow["path"]),
                                        original_workflow, MAX_SOURCE)
    need(original_fact["identity"] == {key:original_workflow[key]
         for key in ("blob_sha", "bytes", "sha256")} and original_raw == whole(
             relative(root, original_workflow["path"]), original_workflow, MAX_SOURCE)[0],
         "regression uses the complete actual original workflow and closed four-field role")
    annotated = copy.deepcopy(config)
    annotated["original_workflow"]["role"] = "workflow"
    reject(CONTROL_NAMES[16], lambda: admit_fixed_roles(annotated, by_path))
    rows[-1]["synthetic_source_fixture_only"] = False
    rows[-1]["evidence"].update(complete_actual_original_workflow=original_fact,
        admitted_closed_role=original_workflow,
        rejected_original_annotated_role=annotated["original_workflow"],
        exact_original_role_predicate_preserved=True)
    parser_evidence, donor_lines = workflow_parser_regression(root, config)
    need(parser_evidence["complete_compiled_program_count"] == 10,
         "all original7 heredocs/two commands and the complete emitter donor compiled")
    passed(CONTROL_NAMES[17], parser_evidence)
    rows[-1]["synthetic_source_fixture_only"] = False
    under_indented = list(donor_lines)
    under_indented[595] = " pass\n"
    reject(CONTROL_NAMES[18], lambda: workflow_programs("".join(under_indented).encode("utf-8")))
    need(rows[-1]["evidence"]["message"] == "complete unchanged workflow indentation",
         "nonblank under-indentation remains explicitly rejected")
    rows[-1]["evidence"].update(original_donor=config["emitter_workflow"],
                               changed_complete_input=identity("".join(under_indented).encode("utf-8")),
                               only_line_596_changed=True)
    truncated = "".join(donor_lines[:596]).encode("utf-8")
    reject(CONTROL_NAMES[19], lambda: workflow_programs(truncated))
    need(rows[-1]["evidence"]["message"] == "closed complete Python heredoc",
         "missing complete delimiter remains explicitly rejected")
    rows[-1]["evidence"].update(original_donor=config["emitter_workflow"],
                               deliberately_unclosed_input=identity(truncated))
    manifest_raw, manifest_fact = whole(relative(root, config["manifest"]["path"]),
                                         config["manifest"], MAX_SOURCE)
    manifest = decode(manifest_raw)
    inventory = original_module_inventory(root, config, manifest, modules)
    need(inventory["original_loader_receipt_counts"] == dict(definitions=39, whole_modules=1)
         and inventory["counts"] == dict(definitions=39, whole_modules=2),
         "actual original loader returns39 selected bodies and one of two whole-module receipts")
    passed(CONTROL_NAMES[20], dict(complete_actual_manifest=manifest_fact, inventory=inventory,
                                  original_loader_executed=True,
                                  original_loader_and_all_original_bodies_unchanged=True))
    rows[-1]["synthetic_source_fixture_only"] = False
    reject(CONTROL_NAMES[21], lambda: complete_original_module_receipts(
        manifest, config["original_fixed"], modules.source_receipts))
    need(rows[-1]["evidence"]["message"] ==
         "complete original eight-module receipt roster and every selected symbol identity",
         "the original common-receipt omission remains rejected by the complete boundary")
    rows[-1]["synthetic_source_fixture_only"] = False
    rows[-1]["evidence"].update(original_loader_receipts=copy.deepcopy(modules.source_receipts),
                                complete_actual_manifest=manifest_fact)
    changed = copy.deepcopy(inventory["complete_module_receipts"])
    changed[-2]["complete_selected_bodies"][0]["identity"]["sha256"] = "0" * 64
    reject(CONTROL_NAMES[22], lambda: complete_original_module_receipts(
        manifest, config["original_fixed"], changed))
    need(rows[-1]["evidence"]["message"] ==
         "complete original eight-module receipt roster and every selected symbol identity",
         "supplementing common cannot hide a changed original selected symbol")
    rows[-1]["evidence"].update(
        original_role=changed[-2]["role"],
        changed_selected_symbol=changed[-2]["complete_selected_bodies"][0],
        complete_actual_manifest=manifest_fact, only_one_identity_field_changed=True)
    need([row["name"] for row in rows] == list(CONTROL_NAMES) and len(rows) == 23,
         "all exact23 adapter/source controls passed")
    return dict(controls=rows, passed_controls=23, positive_controls=6, rejection_controls=17,
                complete_original_emitter_controls=fact, actual_file_IO=True)

def require_source(output, root, scope, config, before, current_context):
    expected = root / "build" / "unified4005-scalar-native-prerequisites" / scope.name / "fresh-local-source" / "report.json"
    raw, fact = whole(expected, bound=MAX_SOURCE)
    value = decode(raw)
    need(value["schema"] == "heptatorch.private-allocation.fresh-local-finite-source.v1"
         and value["status"] == "PASS_FRESH_LOCAL_FINITE_SOURCE_ONLY"
         and value["actual_current_context"] == current_context
         and value["complete_package_input"]["identity"] == whole(root / PREFIX / "complete-input.json")[1]["identity"]
         and value["actual_CPython"] is True and value["actual_native"] is False
         and value["actual_Torch"] is False and value["actual_HTTP"] is False
         and value["actual_finite_replay"] is False and value["fresh_native_qualification_granted"] is False
         and value["primary_present"] is False and value["retention_errors"] == []
         and value["all_complete_source_inputs_unchanged"] is True
         and value["complete_fixed_inputs"] == value["complete_fixed_inputs_after"] == before
         and len(value["compiled_python"]) == 19
         and value["source_controls"]["passed_controls"] == 23
         and value["source_controls"]["positive_controls"] == 6
         and value["source_controls"]["rejection_controls"] == 17
         and [row["name"] for row in value["source_controls"]["controls"]] == list(CONTROL_NAMES)
         and all(row["status"] == "PASS" and row["actual_CPython"] is True
                 for row in value["source_controls"]["controls"]), "same-job actual full SOURCE admission")
    return fact

def revalidate_original_side(side, scope, original_outer, modules, gate, config, replayed):
    directory = scope / ("allocation-" + side)
    application = directory / "application"
    outer_raw, outer_fact = whole(directory / "report.json", bound=MAX_REPORT)
    need(same(decode(outer_raw), original_outer), "complete local outer equals original join input")
    child_raw, child_whole = whole(application / "report.json", bound=MAX_REPORT)
    child_original_raw, child_original_fact = modules.C.regular(application / "report.json")
    need(child_original_raw == child_raw, "full child bytes read by both whole physical readers")
    child = modules.C.decode(child_raw)
    need(same(original_outer["complete_child_report"], dict(fact=child_original_fact, value=child)),
         "original whole child physical fact and full value, with original fact helper")
    stdout, stdout_fact = whole(directory / "process" / "runner.stdout", bound=MAX_STREAM)
    stderr, stderr_fact = whole(directory / "process" / "runner.stderr")
    receipt_raw, receipt_fact = whole(directory / "process" / "runner.json")
    receipt = decode(receipt_raw)
    need(stderr == b"" and receipt["stdout_bytes"] == len(stdout)
         and receipt["stdout_sha256"] == identity(stdout)["sha256"]
         and receipt["stderr_bytes"] == 0 and receipt["stderr_sha256"] == identity(stderr)["sha256"],
         "complete original process streams match complete actual receipt")
    need(same(replayed["original_outer_process"]["complete_original_receipt"], receipt),
         "unchanged original require_success already checked this full original receipt")
    transport = gate.transport_readback(stdout, application, child)
    triples = gate.admit_child(child, application, modules.W,
                              {key:config["original_fixed"]["allocation_input"][key]
                               for key in ("blob_sha", "bytes", "sha256")}, side)
    need(same(transport, original_outer["complete_raw_transport"])
         and same(triples, original_outer["independent_raw_triple_readback"]),
         "unchanged original full transport and triple gates reproduce entire original returns")
    need(same(replayed["source_replayed_setup"], child["setup"])
         and same(replayed["entire_original_setup_session"], child["setup_session"])
         and same(replayed["original_search_replayed"], child["search"])
         and same(replayed["complete_original_private_processes"], child["complete_private_processes"]),
         "full finite setup/session/search and process list exactly equal complete original child")
    need(triples["actual_confirming_processes"] == 6
         and len(replayed["complete_confirming_records"]) == 6,
         "six original confirming records per fresh side")
    for fact in (outer_fact, child_whole, stdout_fact, stderr_fact, receipt_fact):
        limit = MAX_STREAM if fact is stdout_fact else MAX_REPORT
        need(whole(Path(fact["path"]), fact["identity"], limit)[1] == fact,
             "whole original reports and streams unchanged after original gate revalidation")
    return dict(side=side, full_outer=outer_fact, full_child=child_whole, full_original_stdout=stdout_fact,
                full_original_stderr=stderr_fact, complete_original_process=receipt_fact,
                complete_transport_return=transport, complete_original_triple_return=triples,
                entire_setup_session_search_and_process_list_equal=True,
                complete_original_gate_functions_called=True,
                original_whole_stdout_is_read_here=True,
                record_adapter_historical_stdout_marker_does_not_describe_this_full_gate_read=True)

def replay(root, scope, output, config, before, bound, original, modules, gate, join_nodes, report):
    report["same_job_actual_SOURCE"] = require_source(output, root, scope, config, before, bound)
    need(scope.resolve(strict=True) == scope and scope.is_dir(), "completed canonical fresh native scope")
    join_raw, join_fact = whole(scope / "allocation-two-cold-join.json", bound=MAX_REPORT)
    environment = dict(scope=scope, hashlib=hashlib, json=json, os=os, pathlib=__import__("pathlib"),
                       traceback=traceback)
    exec(compile(ast.Module(body=join_nodes, type_ignores=[]), "<unchanged-original-join-validation>",
                 "exec", dont_inherit=True, optimize=0), environment)
    joined = environment["report"]
    need(encode(joined) == join_raw
         and joined["status"] == "PASS_TWO_COLD_ACTUAL_NESTED_ALLOCATION3_ROLLBACK_ONLY"
         and joined["actual_native"] is True and joined["actual_Torch"] is False
         and joined["error"] is None and joined["confirmed_triples"] == 4
         and joined["confirmed_private_processes"] == 12
         and [row["side"] for row in joined["complete_sides"]] == ["a", "b"],
         "whole original join bytes reproduced by its complete unchanged validation body")
    report["complete_original_two_cold_join"] = join_fact
    catalog = LocalCatalog(scope)
    planned, sessions, private = original.required_raw_members(catalog, catalog.report)
    report["complete_derived_local_raw_plan"] = save(output / "complete-required-local-raw-plan.json", encode(planned))
    store = LocalRawStore(scope, planned, catalog.total)
    report["complete_local_small_catalog"] = save(output / "complete-local-small-catalog.json", encode(catalog.report))
    build_raw, build_member = catalog.read("private-capacity-build")
    build = decode(build_raw)
    need(build["schema"] == "heptatorch.f64.nested-sub.private-output.actual-build.v1"
         and build["status"] == "PASS_NEW_SOURCE_PRIVATE_CAPACITY_AND_PROJECT_RELINK"
         and build["error"] is None and build["actual_Torch"] is False
         and build["actual_allocation3_qualified"] is False
         and build["maximum_complete_output_bytes"] == 16777304
         and build["project_relink"]["actual_relocations"] == 31789
         and build["project_relink"]["project_entry_executed"] is False
         and build["project_relink"]["actual_allocation3_qualified"] is False,
         "whole unchanged private build record, separately admitted by original fresh gates")
    report["complete_private_build_report"] = build_member
    report["replayed_sides"] = []
    for side, outer_row in zip(("a", "b"), joined["complete_sides"]):
        outer_raw, outer_fact = whole(scope / ("allocation-" + side) / "report.json", bound=MAX_REPORT)
        need({key:outer_fact["identity"][key] for key in ("bytes", "sha256")} == outer_row["identity"]
             and same(decode(outer_raw), outer_row["complete_outer_report"]),
             "whole original outer bytes match the complete original join identity")
        value = original.replay_side(side, output / side, catalog, catalog.report,
                                     sessions[side], private[side], store, modules, build)
        fact = save(output / (side + "-complete-finite-replay.json"), encode(value))
        full = revalidate_original_side(side, scope, outer_row["complete_outer_report"],
                                        modules, gate, config, value)
        full_fact = save(output / (side + "-complete-original-gate-revalidation.json"), encode(full))
        report["replayed_sides"].append(dict(side=side, complete_finite_replay=fact,
            complete_original_gate_revalidation=full_fact,
            complete_frozen_Owner=value["complete_frozen_Owner"],
            complete_independent_successful_Owner=value["complete_independent_successful_Owner"],
            original_private_processes=len(value["complete_original_private_processes"]),
            complete_confirmed_private_processes=full["complete_original_triple_return"]["complete_confirmed_native_processes"],
            original_low_limit_bytes=full["complete_original_triple_return"]["actual_low_address_bytes"],
            entire_setup_session_search_and_process_list_equal=True,
            full_original_stdout_and_gate_read=True))
    closure = store.finish()
    small = catalog.finish()
    report["complete_local_raw_closure"] = save(output / "complete-local-raw-closure.json", encode(closure))
    report["complete_local_small_readback"] = save(output / "complete-local-small-readback.json", encode(small))
    report["complete_raw_member_count"] = closure["complete_member_count"]
    report["complete_finite_raw_and_small_bytes"] = closure["complete_finite_raw_and_small_bytes"]
    need(whole(scope / "allocation-two-cold-join.json", join_fact["identity"], MAX_REPORT)[1] == join_fact,
         "entire original join remains physically unchanged after all replays")
    need(len(report["replayed_sides"]) == 2
         and sum(len(row["complete_confirmed_private_processes"]) for row in report["replayed_sides"]) == 12,
         "two complete fresh sides and original twelve confirming private processes")
    report.update(status="PASS_FRESH_NATIVE_AND_SAME_JOB_ORIGINAL_FINITE_REPLAY",
                  actual_finite_replay=True, fresh_native_qualification_granted=True,
                  fresh_original_two_cold_join_passed=True,
                  complete_original_gate_revalidated=True,
                  whole_original_join_reconstructed_and_equal=True,
                  full_original_small_and_raw_inputs_unchanged=True,
                  replayed_original_sides=2, original_confirming_triples=4,
                  original_confirming_private_processes=12,
                  old_archive_failure_reclassified=False, old_archive_limits_reset=False)

def recheck_sources(root, config, before):
    after = []
    for row in before:
        raw, fact = whole(relative(root, row["source"]["path"]), row["source"], MAX_SOURCE)
        need(fact == row["fact"], "all whole fixed source facts unchanged")
        after.append(dict(source=row["source"], fact=fact))
    need(after == before, "complete fixed input inventory unchanged")
    return after

def emit_current(root, scope, output, config, bodies):
    emitter, receipts = emitter_module(config, bodies)
    aux = root / "build" / "unified4005-scalar-native-prerequisites" / scope.name
    roles = [
        ("fresh-SOURCE", str((aux / "fresh-local-source/report.json").relative_to(root))),
        ("fresh-local-finite-replay", str((scope / "fresh-local-finite/report.json").relative_to(root))),
        ("fresh-SOURCE-stdout", str((aux / "fresh-local-source.stdout").relative_to(root))),
        ("fresh-SOURCE-stderr", str((aux / "fresh-local-source.stderr").relative_to(root))),
        ("fresh-replay-stdout", str((aux / "fresh-local-replay.stdout").relative_to(root))),
        ("fresh-replay-stderr", str((aux / "fresh-local-replay.stderr").relative_to(root))),
        ("original-python-preflight", str((aux / "private-python-source-preflight/report.json").relative_to(root))),
        ("original31-SOURCE", str((aux / "allocation-source-controls/report.json").relative_to(root))),
        ("original17-capacity-build", str((scope / "private-capacity-build/report.json").relative_to(root))),
        ("original-private-build-process", str((scope / "private-capacity-build-gate/process/runner.json").relative_to(root))),
        ("original-private-build-stderr", str((scope / "private-capacity-build-gate/process/runner.stderr").relative_to(root))),
        ("original-private-build-stdout", str((scope / "private-capacity-build-gate/process/runner.stdout").relative_to(root))),
        ("original-private-build-outer", str((scope / "private-capacity-build-gate/report.json").relative_to(root))),
        ("original-whole-two-cold-join", str((scope / "allocation-two-cold-join.json").relative_to(root))),
        ("complete-local-raw-closure", str((scope / "fresh-local-finite/complete-local-raw-closure.json").relative_to(root))),
        ("complete-local-small-readback", str((scope / "fresh-local-finite/complete-local-small-readback.json").relative_to(root))),
    ]
    for side in ("a", "b"):
        base = scope / ("allocation-" + side)
        for role, name in (
            ("process", "process/runner.json"), ("stderr", "process/runner.stderr"),
            ("stdout", "process/runner.stdout"), ("whole-outer", "report.json"),
            ("whole-child", "application/report.json"), ("whole-setup-session", "application/setup/session.json"),
            ("whole-setup-transport", "application/setup/transport/transport.json")):
            roles.append(("original-" + side + "-" + role, str((base / name).relative_to(root))))
        roles.append(("complete-finite-" + side, str((scope / "fresh-local-finite" /
                                                     (side + "-complete-finite-replay.json")).relative_to(root))))
        roles.append(("complete-original-gate-" + side, str((scope / "fresh-local-finite" /
                                    (side + "-complete-original-gate-revalidation.json")).relative_to(root))))
        for index in range(1, 49):
            path = base / "application/private-processes" / ("%02d.json" % index)
            if path.exists() or path.is_symlink():
                roles.append(("original-" + side + "-private-%02d" % index, str(path.relative_to(root))))
    need(len(roles) <= 130 and len({row[0] for row in roles}) == len(roles), "closed bounded output role set")
    value = emitter.emit_complete_or_index(root, roles, sys.stdout.buffer)
    value.update(schema="heptatorch.private-allocation.fresh-local-bounded-console.v1",
                 complete_emitter_functions=receipts, partial_original_JSON_emitted=False,
                 all_full_original_files_retained_by_unchanged_artifact_step=True,
                 index_only_does_not_reclassify_any_original_result=True)
    emitter.save(output / "bounded-console-index.json", encode(value))
    return value

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--scope", type=Path, required=True)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--source", action="store_true")
    modes.add_argument("--replay", action="store_true")
    modes.add_argument("--emit", action="store_true")
    args = parser.parse_args()
    need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.executable == "/usr/bin/python3.12" and os.sysconf("SC_PAGE_SIZE") == 4096,
         "isolated actual system CPython3.12 -I -S -B, original argv and4096-byte page")
    root, scope, output = args.repository.absolute(), args.scope.absolute(), args.output.absolute()
    bound = context(root, scope, os.environ)
    aux = root / "build" / "unified4005-scalar-native-prerequisites" / scope.name
    expected = aux / "fresh-local-source" if args.source else (
        scope / "fresh-local-finite" if args.replay else aux / "fresh-local-console")
    need(output == expected and output.resolve() == output and not output.exists(),
         "one fresh exact local output directory")
    output.mkdir(parents=True)
    def interrupted(signum, unused_frame):
        raise TimeoutError("bounded fresh local reader received termination signal " + str(signum))
    signal.signal(signal.SIGTERM, interrupted)
    signal.signal(signal.SIGINT, interrupted)
    mode = "source" if args.source else ("replay" if args.replay else "emit")
    report = dict(schema="heptatorch.private-allocation.fresh-local-finite-" + mode + ".v1",
                  status="FAIL_FRESH_LOCAL_" + mode.upper(), actual_CPython=True,
                  actual_native=False, actual_Torch=False, actual_HTTP=False,
                  actual_finite_replay=False, fresh_native_qualification_granted=False,
                  original_native_and_Owner_predicates_unchanged=True,
                  old_archive_failure_reclassified=False, old_archive_limits_reset=False,
                  error=None, retention_errors=[])
    primary, config, bodies, before, workflow_fact = None, None, None, [], None
    try:
        config, bodies, before, bound = load_package(root, args.input.absolute(), args.input_sha256,
                                                    scope, report)
        need(len(before) == 25 and len(report["compiled_python"]) == 19, "complete25 sources and19 Python files")
        if args.emit:
            report["bounded_emission"] = emit_current(root, scope, output, config, bodies)
            report["status"] = "PASS_COMPLETE_FILES_RETAINED_WITH_BOUNDED_CONSOLE"
        else:
            original, modules, gate = load_originals(root, config, bodies, bound, report)
            need(not hasattr(modules.W, "Session") and not hasattr(modules.D, "Probe")
                 and not hasattr(modules.D, "original_limits") and not hasattr(modules.D, "main"),
                 "no original process-launching entry point loaded")
            join_nodes, workflow_fact = workflow_binding(root, config, bodies, report)
            emitter, emitter_receipts = emitter_module(config, bodies)
            report["unchanged_bounded_emitter_functions"] = emitter_receipts
            if args.source:
                report["source_controls"] = source_controls(root, scope, output, emitter, config, modules)
                report.update(status="PASS_FRESH_LOCAL_FINITE_SOURCE_ONLY",
                              complete_original_native_definitions=23,
                              complete_original_native_constants=16, complete_original_modules=2,
                              complete_original_gate_functions=4, complete_original_inline_programs=7,
                              complete_original_inline_commands=2,
                              actual_finite_replay=False)
            else:
                replay(root, scope, output, config, before, bound, original, modules, gate, join_nodes, report)
    except BaseException as error:
        primary = error
        report["error"] = traceback.format_exc()
    finally:
        try:
            if config is not None:
                report["complete_fixed_inputs_after"] = recheck_sources(root, config, before)
                report["all_complete_source_inputs_unchanged"] = True
                config_after, unused = whole(args.input.absolute(), report["complete_package_input"]["identity"], MAX_SOURCE)
                need(decode(config_after) == config, "whole package input unchanged")
            if workflow_fact is not None:
                unused, observed = whole(root / WORKFLOW_PATH, workflow_fact["identity"], MAX_SOURCE)
                need(observed == workflow_fact, "whole executed workflow unchanged")
        except BaseException as error:
            report["retention_errors"].append(traceback.format_exc())
            primary = primary or error
        if primary is not None:
            report["status"] = "FAIL_FRESH_LOCAL_" + mode.upper()
            report["fresh_native_qualification_granted"] = False
        report["primary_present"] = primary is not None
        save(output / "report.json", encode(report))
        if not args.emit:
            print(json.dumps(dict(status=report["status"], primary_present=primary is not None,
                                  complete_report=identity(encode(report)),
                                  actual_native_executed_by_this_program=False,
                                  actual_HTTP=False), sort_keys=True), flush=True)
    if primary is not None:
        raise primary

if __name__ == "__main__":
    main()
