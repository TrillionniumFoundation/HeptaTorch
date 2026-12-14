#!/usr/bin/env python3
"""Explicit clone1888 admission and opcode transport for the frozen where48 suite.

The historical numerical, full-Owner, alias, Version, noAD, release and protocol
predicates execute from whole retained source files. Only their source admission
and public opcode framing are redirected under this named, separately pinned
profile. This does not transfer any old native qualification to the new image.
"""
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat
import struct
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
VENDOR = HERE / "vendor/where48"
PROFILE_SHA256 = "a85544d368c8a617e0679c604fe0d5d8111691d8c14dd9dff04f7ee7d5b73369"
FROZEN_SHA256 = "b3a079cd5e4d2244a3992ea1990e945b4eeaf1035f453de84211a51a5dcc3c1a"
OLD_ARENA_LINE = 'ARENA_SOURCE=arena.verify_source(HERE.parent/"rankn_i64_count_nonzero_qualification_v1")'
NEW_ARENA_LINE = "ARENA_SOURCE=COMMON1888_ARENA_ADMISSION"
MAPPING = {i: i + 38 for i in range(152, 165)}
REVERSE = {value: key for key, value in MAPPING.items()}


def need(value, reason):
    if not value:
        raise AssertionError(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def git(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def document(raw):
    def unique(pairs):
        value = {}
        for key, item in pairs:
            need(key not in value, "duplicate JSON member: " + key)
            value[key] = item
        return value

    def nonfinite(value):
        raise AssertionError("non-finite JSON value: " + value)
    return json.loads(raw, object_pairs_hook=unique, parse_constant=nonfinite)


def save(path, value):
    with Path(path).open("x") as stream:
        stream.write(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def load(path, name, pin=None, injected=None, raw=None):
    path = Path(path)
    raw = path.read_bytes() if raw is None else raw
    need(pin is None or sha(raw) == pin, "whole module: " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    if injected:
        value.__dict__.update(injected)
    sys.modules[name] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def split_functions(raw):
    starts = list(re.finditer(rb"(?m)^fn ([A-Za-z0-9_]+)\(", raw))
    value = {}
    for i, match in enumerate(starts):
        name = match[1].decode()
        need(name not in value, "unique whole function")
        end = starts[i + 1].start() if i + 1 < len(starts) else len(raw)
        value[name] = raw[match.start():end]
    return value


def arena_admission(runtime, profile, historical):
    functions = split_functions(runtime)
    need(len(functions) == profile["functions"] == 1888 and sha(runtime) == profile["source_sha256"],
         "actual whole clone1888 aggregate")
    rule = profile["arena"]
    need(rule["roots"] == historical["roots"], "unchanged seven physical arena roots")
    reached, todo = set(), list(rule["roots"])
    while todo:
        name = todo.pop()
        if name in reached:
            continue
        need(name in functions, "complete actual arena call target: " + name)
        reached.add(name)
        todo.extend(re.findall(r'"function"\s*:\s*"([A-Za-z0-9_]+)"', functions[name].decode()))
    need(set(rule["current_complete_call_closure"]) == reached, "entire current arena transitive call closure")
    for name, expected in rule["current_complete_call_closure"].items():
        raw = functions[name]
        calls = sorted(set(re.findall(r'"function"\s*:\s*"([A-Za-z0-9_]+)"', raw.decode())))
        need(expected == dict(bytes=len(raw), sha256=sha(raw), calls=calls),
             "actual complete current arena function: " + name)
    unchanged, changed = [], {}
    for name, original in historical["files"].items():
        current = sha(functions[name])
        if current == original["sha256"]:
            unchanged.append(name)
        else:
            changed[name] = dict(original=original["sha256"], current=current)
    need(sorted(unchanged) == rule["original_unchanged_function_names"] and len(unchanged) == 41,
         "all forty-one whole unchanged historical arena functions")
    need(changed == rule["explicit_changed_validation_functions"]
         and set(changed) == {"rankn_descriptor_valid", "rankn_geometry_count", "rankn_geometry_hold_valid"},
         "three explicitly distinct current admission validators")
    need(rule["original_whole_1409_build_admission_reused"] is False
         and rule["actual_1888_whole_build_admission_required"] is True
         and rule["physical_inspect_function_unchanged"] is True,
         "historical physical invariants under explicit new source admission")
    return dict(schema="heptatorch.closure-common.actual-arena-admission.v1",
                source_sha256=sha(runtime), functions=1888,
                complete_current_closure_functions=len(reached),
                historical_identical_whole_functions=41,
                changed_validation_functions=changed,
                original_arena_inspect_body_unchanged=True,
                historical_whole_1409_build_admission_reused=False)


def bridge(wire):
    original_packet, original_parse = wire.packet, wire.parse

    def packet(commands):
        commands = list(commands)
        historical = original_packet(commands)
        migrated = [tuple([MAPPING.get(command[0], command[0]), *command[1:]]) for command in commands]
        actual = original_packet(migrated)
        wanted = bytearray(historical)
        for i, command in enumerate(commands):
            struct.pack_into("<Q", wanted, 32 + 64 * i, MAPPING.get(command[0], command[0]) & ((1 << 64) - 1))
        need(actual == bytes(wanted) and len(actual) == len(historical),
             "only each complete record opcode changes; payloads, offsets and all operands stay identical")
        return actual

    def parse(raw):
        status, records = original_parse(raw)
        for row in records:
            need(row["opcode"] not in MAPPING, "old closure opcode must not masquerade as a current response")
        return status, [dict(row, opcode=REVERSE.get(row["opcode"], row["opcode"])) for row in records]

    wire.original_packet, wire.original_parse = original_packet, original_parse
    wire.packet, wire.parse = packet, parse
    wire.closure_mapping = dict(MAPPING)
    return wire


class Admission:
    """The exact API consumed by original qualify.main, with explicit new identity."""
    def __init__(self, build_report, binary, reference=None):
        self.build_report = Path(build_report).resolve(strict=True)
        self.binary = Path(binary).resolve(strict=True)
        self.D = self.build_report.parent
        need(self.binary == self.D / "heptatorch", "complete selected original build and its actual binary")
        self.reference = Path(reference or HERE / "reference").resolve(strict=True)
        self.profile = document((HERE / "profile.json").read_bytes())
        need(sha((HERE / "profile.json").read_bytes()) == PROFILE_SHA256, "fixed common where48 profile")
        self.frozen = document((HERE / "frozen.json").read_bytes())
        need(sha((HERE / "frozen.json").read_bytes()) == FROZEN_SHA256 == self.profile["frozen_sha256"],
             "all whole historical source and reference identities")
        self.old = load(VENDOR / "admit.py", "closure_where_old_file_helpers",
                        self.pin(VENDOR / "admit.py"))
        self.need, self.sha, self.digest = need, sha, self.old.digest
        self.file_digest = self.old.file_digest
        self.ledger = {}
        self.old.read(HERE / "profile.json", PROFILE_SHA256, self.ledger)
        self.old.read(HERE / "frozen.json", FROZEN_SHA256, self.ledger)
        for relative, record in self.frozen["files"].items():
            path = HERE / relative
            raw = self.old.read(path, record["sha256"], self.ledger)
            need(len(raw) == record["bytes"] and git(raw) == record["git_blob_sha1"],
                 "whole retained historical file: " + relative)
        for path in sorted(HERE.glob("*.py")):
            self.old.read(path, ledger=self.ledger)
        reader_path = ROOT / self.profile["reader"]
        wrapper = load(reader_path, "closure_where_clone1888_build_reader", self.profile["reader_sha256"])
        self.reader = wrapper.reader(ROOT)
        self.build, _, fixed, self.build_inputs = self.reader._bind_build(self.build_report, self.binary)
        need(fixed["source_sha256"] == self.profile["source_sha256"]
             and fixed["native_sha256"] == self.profile["native_sha256"]
             and fixed["functions"] == 1888 and fixed["units"] == 35,
             "entire current build is the explicit common where48 candidate")
        self.old.read(reader_path, self.profile["reader_sha256"], self.ledger)
        for path, (digest, size, _) in self.build_inputs.records.items():
            self.old.read(path, digest, self.ledger)
        runtime = self.build_inputs.bind(self.D / "runtime.hepta", self.profile["source_sha256"])
        historical = document(self.old.read(VENDOR / "arena-source-manifest.json",
                                            self.pin(VENDOR / "arena-source-manifest.json"), self.ledger))
        self.arena_binding = arena_admission(runtime, self.profile, historical)
        self.contract = document(self.old.read(VENDOR / "source-contract.json",
                                               self.pin(VENDOR / "source-contract.json"), self.ledger))
        self.SOURCE, self.NATIVE, self.FUNCTIONS = fixed["source_sha256"], fixed["native_sha256"], 1888
        self.BUILD = sha(self.build_report.read_bytes())
        self.REF_REPORT, self.OBS_SHA = self.old.REF_REPORT, self.old.OBS_SHA
        self.cases = load(VENDOR / "cases.py", "closure_where_frozen_cases", self.pin(VENDOR / "cases.py"))
        self.gate = self.load_gate()
        self.qualify = load(VENDOR / "qualify.py", "closure_where_frozen_controller",
                            self.pin(VENDOR / "qualify.py"))
        self.qualify.load_admit = lambda: self

    def pin(self, path):
        return self.frozen["files"][Path(path).relative_to(HERE).as_posix()]["sha256"]

    def load_gate(self):
        path = VENDOR / "gate.py"
        raw = self.old.read(path, self.pin(path), self.ledger)
        text = raw.decode()
        need(text.count(OLD_ARENA_LINE) == 1 and NEW_ARENA_LINE not in text,
             "one explicit historical source admission line")
        derived = text.replace(OLD_ARENA_LINE, NEW_ARENA_LINE, 1)
        need(derived.replace(NEW_ARENA_LINE, OLD_ARENA_LINE, 1).encode() == raw,
             "whole original gate recovered byte-for-byte")
        result = load(path, "closure_where_frozen_semantic_gate",
                      injected={"COMMON1888_ARENA_ADMISSION": self.arena_binding}, raw=derived.encode())
        original_framework = result.native.framework
        def framework():
            wire, observe = original_framework()
            return bridge(wire), observe
        result.native.framework = framework
        self.gate_derivation = dict(original_sha256=sha(raw), executed_sha256=sha(derived.encode()),
                                    before=OLD_ARENA_LINE, after=NEW_ARENA_LINE, occurrences=1,
                                    entire_original_source_recovered=True,
                                    numerical_owner_protocol_predicates_changed=False,
                                    transport_mapping=dict(self.profile["opcode_mapping"]))
        return result

    def admit(self, expected_contract_sha256):
        need(expected_contract_sha256 == PROFILE_SHA256, "mandatory new named qualification profile")
        proof = dict(schema="heptatorch.closure-common.where48.source-proof.v1",
                     profile_sha256=PROFILE_SHA256, frozen_sha256=FROZEN_SHA256,
                     build=self.build, arena=self.arena_binding, gate_derivation=self.gate_derivation,
                     original_semantic_controller_sha256=self.pin(VENDOR / "qualify.py"),
                     original_where_suite_commit=self.frozen["source_commit"],
                     historical_native_qualification_transferred=False,
                     only_migrated_route_qualified_here={"old": 162, "new": 200})
        return proof, self.ledger, self.contract

    def module(self, path, name, pin=None, ledger=None):
        need(Path(path) == VENDOR / "gate.py" and pin == self.pin(path),
             "only the whole fixed gate is loaded by historical controller")
        self.old.read(path, pin, ledger)
        return self.gate

    def reference_binding(self, contract, ledger):
        binding = load(VENDOR / "reference_binding.py", "closure_where_original_reference_binding",
                       self.pin(VENDOR / "reference_binding.py"))
        local = {name: self.old.read(VENDOR / name, row["sha256"], ledger)
                 for name, row in binding.CONFIG["local"].items()}
        external = {}
        names = {"observer": "original-observer.py", "inputs": "original-inputs.json",
                 "derivation": "original-observer-derivation.json", "recipes": "frozen-recipes.py",
                 "intent": "original-intent.json"}
        for key, original_path in binding.CONFIG["original_C_paths"].items():
            external[original_path] = local["reference/" + names[key]]
        for original_path, filename in ((binding.CONFIG["observations_path"], "observations.jsonl"),
                                        (binding.CONFIG["report_path"], "report.json")):
            external[original_path] = self.old.read(self.reference / filename,
                binding.CONFIG["external"][original_path]["sha256"], ledger)
        proof = binding.verify_captured(local, external, run_record_controls=True)
        bound = self.cases.bind(external[binding.CONFIG["observations_path"]], verify_observation=True)
        expected = document(self.old.read(VENDOR / "fixed48-scope-plan.json",
                                          self.pin(VENDOR / "fixed48-scope-plan.json"), ledger))
        need(bound["plan"] == expected["plan"] and bound["entries"] == expected["entries"]
             and bound["measured_reference_counts"] == expected["measured_reference_counts"],
             "whole original fixed48 population, projection, 1587 snapshots and census unchanged")
        proof.update(schema="heptatorch.closure-common.where48.reference-binding.v1",
                     scope_plan=bound["plan"], all48_original_rows_retained=True,
                     no_fresh_torch_execution_claimed=True)
        return proof, bound

    def finish_inputs(self, ledger):
        self.build_inputs.recheck()
        self.old.finish_inputs(ledger)

    def capture_sources(self, output):
        inventory = {}
        for path in sorted(HERE.rglob("*")):
            if not path.is_file() or "__pycache__" in path.parts or path.parts[len(HERE.parts)] == "reports":
                continue
            relative = path.relative_to(HERE)
            raw = path.read_bytes()
            target = Path(output) / "producer" / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as stream:
                stream.write(raw)
            inventory[relative.as_posix()] = dict(bytes=len(raw), sha256=sha(raw))
        return inventory

