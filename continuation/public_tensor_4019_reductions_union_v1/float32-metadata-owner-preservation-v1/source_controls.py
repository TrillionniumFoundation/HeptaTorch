#!/usr/bin/env python3
"""Full actual CPython SOURCE gate for the exact float32 Owner metadata repair."""
import argparse
import ast
import copy
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import struct
import sys
import tempfile
import traceback
import types

FIXED = json.loads("{\"predecessor_program\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/source_controls.py\",\"blob_sha\":\"6d1121705a767680ba8a705d87459af992685256\",\"bytes\":52841,\"sha256\":\"e0c066e793ce3329c78f945260ec7b7b92202d3f05848c45be9ec79bab149b4d\"},\"predecessor_input\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/source-input.json\",\"blob_sha\":\"d8936b9a927af27a507e4f8989b972cb529e5176\",\"bytes\":46727,\"sha256\":\"e770361ac1daaeb0a04ef33032157def4ed35b389ea2352a3b49b2d9cc47482b\"},\"predecessor_owner\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/owners.hepta\",\"blob_sha\":\"8438302f616cb34c2ff245ce0839422509a3fb73\",\"bytes\":49169,\"sha256\":\"97deafd2dd8161954ac4949247b48346d617e0ac929dc129d30791e6599a145e\"},\"candidate_owner\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/owners.hepta\",\"blob_sha\":\"00ea4f1eae4724c56de25c64774f6ed63fc43bb0\",\"bytes\":49592,\"sha256\":\"dbd819acf69733652080c4e2325fe55dbc092b511ed0c7515787ac0fb4472e7f\"},\"predecessor_units\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/complete-64-unit-inputs.json\",\"blob_sha\":\"ef86ee20a394baf1a5fe5c876ca7ede1884b05bf\",\"bytes\":152900,\"sha256\":\"c5be0a8852991322c5891abb1fee2ca344f99bf42aa783232db24e558b568e60\"},\"candidate_units\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/complete-64-unit-inputs.json\",\"blob_sha\":\"746b217187595d54a2db4aa83a940e3bdd0d7f5b\",\"bytes\":153001,\"sha256\":\"75a491d369891ef756328fe4c01ca6754a40fec524ce15e86ff10475d122a8f8\"},\"predecessor_portable\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/portable.py\",\"blob_sha\":\"9e4bb204b64dc15b5b0f96b6a3f0a2a6215c081a\",\"bytes\":18797,\"sha256\":\"28e7b820ed8aaddcf52a6f7c5b46686b9b51e8568826a77ba035c44044c9fd63\"},\"candidate_portable\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/portable.py\",\"blob_sha\":\"4dc5ec88003aa0d9bfeafc0032296293e152a8f6\",\"bytes\":18797,\"sha256\":\"156e54f0e13b93113afef9eca0f49ef8269589b59b7c6969fbebffd24ba29a56\"},\"predecessor_cases\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/f64-metadata-owner-preservation-v1/source-classifier-cases.json\",\"blob_sha\":\"85a40afcad69d5bd894d16d9085a63bfcce3c195\",\"bytes\":34351,\"sha256\":\"dfa94a6a45952088be46f81692d735bed7a584ec306d9f5b9c40fd09f54a5c6d\"},\"candidate_cases\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/source-classifier-cases.json\",\"blob_sha\":\"21ccb92b3a1852aaeada87b0bc8bdb659037c6bf\",\"bytes\":48123,\"sha256\":\"860d66cee2ee0a24ab2b3e3b32c8582df19e312ad092b2bfb6b00fad3b21d0d8\"},\"component\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/owner-metadata-component.json\",\"blob_sha\":\"737e48f1449c8499f2ccc926f09e4f25c0234c32\",\"bytes\":62485,\"sha256\":\"352ceeb86074aaa3f61c9a3a437c37936c9aada39db26ab49c4b8128519dc984\"},\"construction_input\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/construction-input.json\",\"blob_sha\":\"778ab7081a35882433f6511e5d3f8f532c8a8f92\",\"bytes\":3178,\"sha256\":\"b19a23d79fa67149a37c8a67962d11edd887b1ebfb4a6931de8a5e8ebf0fcfd5\"},\"constructor\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/construct-float32-owner-repair.js\",\"blob_sha\":\"3d1cc5594879eeccaef74d06e23ef168e541dcd9\",\"bytes\":12595,\"sha256\":\"aab6903451b4d68f47afe313e7d56348f1a418991afa2cd5b8e4dffeeaab8a10\"},\"construction_audit\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/hosted-source-construction-review.json\",\"blob_sha\":\"d5595fb2879980327812ee3aab17e1167f5df672\",\"bytes\":72383,\"sha256\":\"8af460d11f665abff40c5a72efe69c80a628167a23486b0f1d021fe01042888d\"},\"call_domain_review\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/audit/complete-call-domain-review.json\",\"blob_sha\":\"5b1aeaea6cac92910b6c25bbc21f8c2a657a239a\",\"bytes\":248571,\"sha256\":\"fff649a30f7a126c2a818ca2bb3a6a6e83896da429880f75dac9bca4d51abffb\"},\"provider_semantics\":{\"path\":\"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/complete-provider-semantics.json\",\"blob_sha\":\"4d5d3226bcd63e2721abac2840be3b6cdb66406e\",\"bytes\":125647,\"sha256\":\"ed15951e35fdc67ab06eaf734716aff0996db81505ce7d3ffbeb0b96d53925ed\"}}")
NAME = r"[A-Za-z_][A-Za-z_0-9]*"
PIN_FIELDS = ("path", "blob_sha", "bytes", "sha256")

def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    need(type(raw) is bytes, "whole immutable bytes")
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def wanted(pin):
    return {key: pin[key] for key in ("blob_sha", "bytes", "sha256")}


def decode(raw):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            need(key not in result, "unique JSON key")
            result[key] = value
        return result
    return json.loads(raw.decode("utf-8", "strict"), object_pairs_hook=unique,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))


def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")


def path_under(root, relative):
    need(type(relative) is str and relative and "\\" not in relative, "relative physical path")
    parts = Path(relative).parts
    need(not Path(relative).is_absolute() and Path(relative).as_posix() == relative
         and all(part not in ("", ".", "..") for part in parts), "normalized relative path")
    path = root
    for part in parts:
        path = path / part
        need(not path.is_symlink(), "no symlink in physical input")
    return path


def read_whole(root, pin):
    need(set(pin) == set(PIN_FIELDS) and type(pin["bytes"]) is int
         and 0 <= pin["bytes"] <= 1 << 20, "exact bounded physical pin")
    path = path_under(root, pin["path"])
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        need(stat.S_ISREG(before.st_mode) and before.st_size == pin["bytes"],
             "whole regular physical file has the declared size")
        raw = stream.read((1 << 20) + 1)
        need(stream.read(1) == b"", "physical input EOF")
        after = os.fstat(stream.fileno())
    fields = ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns")
    fact = {key: getattr(before, key) for key in fields}
    need(fact == {key: getattr(after, key) for key in fields}
         and identity(raw) == wanted(pin), "complete physical identity and stable read")
    return raw, fact


class Inputs:
    def __init__(self, root, pins, external=None):
        self.root, self.external = root, external
        self.registry, self.rows, self.raws = {}, {}, {}
        for pin in pins:
            need(set(pin) == set(PIN_FIELDS), "declared pin has exactly four fields")
            previous = self.registry.setdefault(pin["path"], pin)
            need(previous == pin, "one complete identity per declared path")

    def read(self, pin):
        need(type(pin) is dict and set(pin) == set(PIN_FIELDS)
             and self.registry.get(pin["path"]) == pin, "exact declared physical input")
        raw, physical = read_whole(self.root, pin)
        if self.external is not None:
            need(self.external(pin) == raw, "external custody reads the same complete bytes")
        row = dict(pin=pin, physical=physical)
        need(pin["path"] not in self.rows or self.rows[pin["path"]] == row,
             "repeated complete input remains unchanged")
        self.rows[pin["path"]], self.raws[pin["path"]] = row, raw
        return raw

    def finish(self):
        need(set(self.rows) == set(self.registry), "every declared complete input was read")
        before = copy.deepcopy(self.rows)
        for pin in self.registry.values():
            self.read(pin)
        need(self.rows == before, "all complete original inputs unchanged after source execution")
        return [self.rows[path] for path in sorted(self.rows)]


def module(inputs, pin, label):
    raw = inputs.read(pin)
    value = types.ModuleType(label)
    value.__file__ = str(path_under(inputs.root, pin["path"]))
    exec(compile(raw, value.__file__, "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def unit_pin(row, role):
    pin = row[role]
    need(type(pin) is dict and set(pin) in (set(PIN_FIELDS), set(PIN_FIELDS) | {"name"}),
         "only the complete fixed unit row may carry a name annotation")
    if "name" in pin:
        need(pin["name"] == row["name"], "whole unit name annotation agrees")
    return {key: pin[key] for key in PIN_FIELDS}


def definitions(raw):
    text = raw.decode("utf-8", "strict")
    parsed = ast.parse(text)
    return {node.name: "\n".join(text.splitlines()[node.lineno - 1:node.end_lineno]).encode("utf-8")
            for node in parsed.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}


def save_complete(path, value):
    raw = encode(value)
    need(len(raw) <= 1 << 24, "bounded complete supplementary SOURCE record")
    with path.open("xb") as stream:
        need(stream.write(raw) == len(raw), "complete SOURCE record write")
        stream.flush()
        os.fsync(stream.fileno())
    need(path.read_bytes() == raw, "complete SOURCE record readback")
    return dict(path=str(path), **identity(raw))


def verify(repository, input_pin, external_bind=None, controls=True, output=None):
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and __debug__ and type(controls) is bool, "actual isolated CPython3.12 with explicit control mode")
    root = Path(repository).resolve(strict=True)
    input_raw, unused = read_whole(root, input_pin)
    I = decode(input_raw)
    need(I["schema"] == "heptatorch.float32-metadata-owner-preservation.source-input.v1"
         and I["fixed"] == FIXED, "one complete fixed float32 repair SOURCE input")
    inputs = Inputs(root, I["files"], external_bind)
    compiled = []
    for pin in I["files"]:
        raw = inputs.read(pin)
        if pin["path"].endswith(".py"):
            compile(raw, pin["path"], "exec", dont_inherit=True, optimize=0)
            compiled.append(pin)
    need(I["program"] in I["files"]
         and Path(__file__).resolve(strict=True) == path_under(root, I["program"]["path"]),
         "the full pinned current SOURCE program actually executes")
    P = module(inputs, FIXED["predecessor_program"], "float32_owner_original_f64_source")
    old_input = decode(inputs.read(FIXED["predecessor_input"]))
    need(I["files"][:len(old_input["files"])] == old_input["files"]
         and I["plan_parts"] == old_input["plan_parts"],
         "entire ordered original115 input and seven aggregate-order parts are retained")
    previous_output = None
    if output is not None:
        output = Path(output).resolve(strict=True)
        need(output.is_dir() and root not in output.parents and output != root,
             "complete SOURCE output is outside the checkout")
        previous_output = output / "predecessor-source"
        previous_output.mkdir()
    previous = P.verify(root, FIXED["predecessor_input"], external_bind=inputs.read,
                        controls=controls, output=previous_output)
    need(previous["status"] == "PASS_ACTUAL_F64_METADATA_OWNER_CPYTHON_SOURCE_ONLY"
         and previous["source_classifier_control_count"] == (106 if controls else 0)
         and previous["source_classifier_positive_count"] == (15 if controls else 0)
         and previous["source_classifier_fallback_count"] == (91 if controls else 0)
         and previous["predecessor_source_classifier_control_count"] == (76 if controls else 0)
         and previous["portable_rejection_control_count"] == (10 if controls else 0)
         and previous["original_plan_pin_boundary_control_count"] == (10 if controls else 0)
         and previous["complete_source_input_count"] == 115
         and previous["actual_CPython"] is True
         and previous["actual_native"] is False
         and previous["native_qualification_granted"] is False
         and previous["primary_present"] is False
         and previous["complete_retention_errors"] == [],
         "all unchanged original actual SOURCE controls must pass before the successor")
    previous_file = save_complete(previous_output / "source-report.json", previous) if output is not None else None
    C = decode(inputs.read(FIXED["component"]))
    need(C["original_owner"] == FIXED["predecessor_owner"]
         and C["candidate_owner"] == FIXED["candidate_owner"]
         and C["complete_unit_inputs"] == FIXED["candidate_units"]
         and C["activation_permitted"] is False, "exact HELD Owner component")
    old_owner, owner = inputs.read(FIXED["predecessor_owner"]), inputs.read(FIXED["candidate_owner"])
    CI = decode(inputs.read(FIXED["construction_input"]))
    need(CI["parent_owner"] == FIXED["predecessor_owner"]
         and CI["candidate_owner"] == FIXED["candidate_owner"]
         and len(CI["ordered_literal_edits"]) == 1, "one exact semantic HIA edit")
    P.replay(old_owner, owner, CI["ordered_literal_edits"])
    old_B = module(inputs, FIXED["predecessor_portable"], "float32_owner_previous_portable")
    B = module(inputs, FIXED["candidate_portable"], "float32_owner_current_portable")
    need(definitions(inputs.read(FIXED["predecessor_portable"])) ==
         definitions(inputs.read(FIXED["candidate_portable"]))
         and B.LIMITS == old_B.LIMITS
         and {k: v for k, v in B.SUPPORT.items() if k != "owners"} ==
             {k: v for k, v in old_B.SUPPORT.items() if k != "owners"}
         and old_B.SUPPORT["owners"] == FIXED["predecessor_owner"]["sha256"]
         and B.SUPPORT["owners"] == FIXED["candidate_owner"]["sha256"],
         "every original portable function/limit unchanged, exact single Owner pin")
    old_U = decode(inputs.read(FIXED["predecessor_units"]))
    U = decode(inputs.read(FIXED["candidate_units"]))
    need(U["parent_complete_unit_inputs"] == FIXED["predecessor_units"]
         and U["core_component"] == old_U["core_component"]
         and len(old_U["complete_units"]) == len(U["complete_units"]) == 64,
         "the full original and current64 unit populations")
    bodies, old_bodies, core, records, old_records, routes = {}, {}, {}, [], [], []
    for before, after in zip(old_U["complete_units"], U["complete_units"]):
        name = before["name"]
        expected = copy.deepcopy(before)
        expected["parent_current"] = before["candidate"]
        expected["changed_from_current"] = name == "owners"
        if name == "owners":
            expected["candidate"] = dict(FIXED["candidate_owner"], name="owners")
            for flag in ("changed_from_typed", "changed_from_mean", "changed_from_union"):
                expected[flag] = True
        need(after == expected, "entire current unit row preserves all original ancestry")
        left, right = inputs.read(unit_pin(before, "candidate")), inputs.read(unit_pin(after, "candidate"))
        need((name == "owners" and left == old_owner and right == owner)
             or (name != "owners" and left == right), "only the complete Owner unit changes")
        relative = "units/" + name + ".hepta"
        parsed, old_parsed = B.parse_source(right, unit=True), old_B.parse_source(left, unit=True)
        bodies[relative], old_bodies[relative] = right, left
        records.append(dict(name=name, path=relative, raw=right, parsed=parsed))
        old_records.append(dict(name=name, path=relative, raw=left, parsed=old_parsed))
        if name not in B.SUPPORT:
            for function, body in parsed["definitions"].items():
                need(function not in core, "unique full core function")
                core[function] = body
        routes.append(dict(name=name, before=identity(left), after=identity(right), whole_equal=left == right))
    E = decode(inputs.read(P.FIXED["construction_parent"]))
    S = decode(inputs.read(P.FIXED["source_baseline"]))
    PM = decode(inputs.read(P.FIXED["plan_manifest"]))
    need(PM["complete_ordered_parts"] == I["plan_parts"]
         and S["complete_plan_manifest"] == P.FIXED["plan_manifest"], "whole original plan custody")
    plan_raw = b"".join(P.original_plan_part(inputs, PM["complete_ordered_parts"], pin) for pin in I["plan_parts"])
    need(identity(plan_raw) == wanted(S["complete_plan_identity"]), "whole original aggregate plan")
    order = decode(plan_raw)[E["aggregate_reconstruction"]["base_order_field"]]
    order += E["aggregate_reconstruction"]["appended_functions"]
    need(len(order) == len(set(order)) == len(core) == 4019 and set(order) == set(core),
         "original4019 whole function order")
    aggregate = E["aggregate_reconstruction"]["fixed_header"].encode("ascii") + b"".join(core[name] for name in order)
    need(identity(aggregate) == E["candidate_source"], "unchanged complete original core aggregate")
    bodies["runtime.hepta"] = old_bodies["runtime.hepta"] = aggregate
    old_manifest, manifest = copy.deepcopy(E["manifest"]), copy.deepcopy(E["manifest"])
    next(row for row in old_manifest["units"] if row["name"] == "owners")["sha256"] = FIXED["predecessor_owner"]["sha256"]
    next(row for row in manifest["units"] if row["name"] == "owners")["sha256"] = FIXED["candidate_owner"]["sha256"]
    old_positive = P.portable_check(old_B, old_manifest, old_bodies)
    positive = P.portable_check(B, manifest, bodies)
    Q = module(inputs, P.FIXED["probe_composer_candidate"], "float32_owner_original_probe_composer")
    A = types.SimpleNamespace(need=need, identity=identity)
    graph_limits = dict(functions=256, blocks=2560, instructions=8192)
    old_graph = Q.check_global(old_B, old_records, A, graph_limits, 32768)
    graph = Q.check_global(B, records, A, graph_limits, 32768)
    original_probe = inputs.read(P.FIXED["probe"])
    old_joint, old_joint_parsed, old_inverse = Q.compose_sources(old_B, old_owner, original_probe, A)
    joint, joint_parsed, inverse = Q.compose_sources(B, owner, original_probe, A)
    Q.check_inverse(old_joint, old_inverse, A)
    Q.check_inverse(joint, inverse, A)
    old_probe_graph = Q.check_global(old_B, old_records[:-1] + [dict(name="owners_probe",
        path="qualification/owners_probe.hepta", raw=old_joint, parsed=old_joint_parsed)], A, graph_limits, 32768)
    probe_graph = Q.check_global(B, records[:-1] + [dict(name="owners_probe",
        path="qualification/owners_probe.hepta", raw=joint, parsed=joint_parsed)], A, graph_limits, 32768)
    for row in (old_graph, graph):
        need(row["source_call_prediction"] == dict(all_calls=45478, external_calls=31889,
             strict_limit=32768, actual_ELF_rows_received=False)
             and row["global_exports"] == 4030 and row["total_native_defined_functions"] == 4047,
             "fixed complete original/current main counts31889")
    for row in (old_probe_graph, probe_graph):
        need(row["source_call_prediction"] == dict(all_calls=45486, external_calls=31896,
             strict_limit=32768, actual_ELF_rows_received=False)
             and row["global_exports"] == 4031 and row["total_native_defined_functions"] == 4048,
             "fixed complete original/current original/public probe counts31896")
    structure = module(inputs, P.FIXED["structure"], "float32_owner_original_structure")
    SSA = module(inputs, P.FIXED["SSA"], "float32_owner_original_SSA")
    typed = module(inputs, P.FIXED["typed_calls"], "float32_owner_original_typed_calls")
    modules = dict(aggregate=B.parse_source(aggregate))
    for record in records:
        if record["name"] in B.SUPPORT:
            modules[record["name"]] = record["parsed"]
    structure_rows = []
    for scope, parsed in modules.items():
        for name, body in parsed["definitions"].items():
            structure.check_function(name, body)
            header = B.HEADER.match(body)
            need(header is not None and header[1] == name.encode("ascii")
                 and header[5].startswith(b"entry("), "complete actual function header")
            prefix = b"block " + header[5][6:-1] + b"("
            entries = [line for line in body.splitlines() if line.startswith(prefix) and line.endswith(b")")]
            need(len(entries) == 1 and entries[0][len(prefix):-1] == header[2],
                 "complete function/entry names types and order")
            highest = SSA.highest_slot(body)
            need(highest <= 2047, "unchanged per-function SSA slot bound")
            structure_rows.append(dict(scope=scope, name=name, body=identity(body), highest_slot=highest))
    calls = typed.scoped_calls(modules)
    need(len(calls) == len(structure_rows) == 4047 and sum(row["calls"] for row in calls) == 45478,
         "entire structural/SSA/typed-call population")
    negative = []
    if controls:
        negative = [
            dict(name="previous-checker-rejects-float32-owner",
                 result=P.portable_check(old_B, manifest, bodies, "changed pinned support unit: owners")),
            dict(name="current-checker-rejects-previous-owner",
                 result=P.portable_check(B, old_manifest, old_bodies, "changed pinned support unit: owners"))]
        left = b'oq_sizes_zero:usize = const() {"value":0}'
        right = b'oq_sizes_zero:usize = const() {"value":1}'
        need(owner.count(left) == 1, "unique whole-Owner negative mutation")
        changed = owner.replace(left, right, 1)
        changed_bodies, changed_manifest = dict(bodies), copy.deepcopy(manifest)
        changed_bodies["units/owners.hepta"] = changed
        next(row for row in changed_manifest["units"] if row["name"] == "owners")["sha256"] = identity(changed)["sha256"]
        negative.append(dict(name="current-checker-rejects-mutated-whole-owner",
            result=P.portable_check(B, changed_manifest, changed_bodies, "changed pinned support unit: owners")))
    plan, old_plan = decode(inputs.read(FIXED["candidate_cases"])), decode(inputs.read(FIXED["predecessor_cases"]))
    need(len(plan["cases"]) == len({case["name"] for case in plan["cases"]}) == 138
         and plan["positive_count"] == 27 and plan["fallback_count"] == 111
         and plan["predecessor_plan"] == FIXED["predecessor_cases"]
         and plan["predecessor_case_count"] == 106 and plan["unchanged_predecessor_cases"] == 104
         and plan["additional_case_count"] == 32, "entire current138 SOURCE population")
    migrations = plan["versioned_predecessor_cases"]
    need([row["index"] for row in migrations] == [55, 94], "exact two float32 metadata migrations")
    for row in migrations:
        number = row["index"]
        need(row["before"] == old_plan["cases"][number] and row["after"] == plan["cases"][number]
             and row["before"]["expected"] == "commit" and row["after"]["expected"] == "preserve"
             and {k: v for k, v in row["before"].items() if k not in ("name", "expected")} ==
                 {k: v for k, v in row["after"].items() if k not in ("name", "expected")},
             "only the name and expected result change for the same complete fixture")
    need(all(before == after for number, (before, after) in
             enumerate(zip(old_plan["cases"], plan["cases"][:106])) if number not in (55, 94))
         and all(before == plan["cases"][number] for number, before in enumerate(old_plan["cases"])
                 if before["expected"] == "preserve"), "all104 unaffected cases and15 original positives unchanged")
    blocks = P.classifier_blocks(records[-1]["parsed"])
    current_cases = ([P.classifier_case(blocks, plan, case) for case in plan["cases"]]
                     if controls else [])
    if controls:
        for number in (55, 94):
            before, after = previous["complete_classifier_source_controls"][number], current_cases[number]
            need(before["selected"] == "commit" and after["selected"] == "preserve"
                 and all(before[key] == after[key] for key in ("packet", "original_fixture", "trial_fixture")),
                 "real source interpreter takes the different branch on identical complete fixtures")
    report = dict(schema="heptatorch.float32-metadata-owner-preservation.actual-source-admission.v1",
        status=("PASS_ACTUAL_FLOAT32_METADATA_OWNER_CPYTHON_SOURCE_ONLY" if controls else
                "PASS_COMPLETE_FLOAT32_OWNER_SOURCE_GRAPH_READBACK_ONLY"), source_input=input_pin,
        component=FIXED["component"], parent_owner=FIXED["predecessor_owner"], candidate_owner=FIXED["candidate_owner"],
        predecessor_candidate_owner=FIXED["predecessor_owner"],
        arithmetic_core_aggregate_changed=False, C11_execution_bridge_changed=False,
        complete_unit_routes_are_direct_F64_to_float32_successor=True,
        complete_original_SOURCE_report=previous, complete_original_SOURCE_report_file=previous_file,
        original106_and76_and10_and10_controls_reexecuted=bool(controls),
        controls_requested=controls, full_current_SOURCE_controls_completed=bool(controls),
        complete_unit_routes=routes, unchanged_units=sum(row["whole_equal"] for row in routes),
        original_portable_positive=old_positive, candidate_portable_positive=positive,
        complete_portable_rejections=negative, portable_rejection_control_count=len(negative),
        current_source_classifier_control_count=len(current_cases),
        current_source_classifier_positive_count=sum(row["selected"] == "preserve" for row in current_cases),
        current_source_classifier_fallback_count=sum(row["selected"] == "commit" for row in current_cases),
        complete_classifier_source_controls=current_cases, complete_case_migrations=migrations,
        source_helper_replies_are_explicit_fixtures=True,
        core_aggregate=identity(aggregate), complete_defined_functions=4047, complete_exported_functions=4030,
        original_global_source_counts=old_graph["source_call_prediction"],
        global_source_counts=graph["source_call_prediction"],
        original_probe_source_counts=old_probe_graph["source_call_prediction"],
        probe_source_counts=probe_graph["source_call_prediction"],
        original_probe_source=P.FIXED["probe"], previous_owner_probe=identity(old_joint),
        candidate_owner_probe=identity(joint), complete_structure_SSA=identity(encode(structure_rows)),
        complete_typed_calls=identity(encode(calls)), compiled_python_inputs=compiled,
        compiled_python_input_count=len(compiled), original_Bool_I64_F64_domains_unchanged=True,
        all_original_pointer_length_live_full_bytes_predicates_unchanged=True,
        actual_CPython=True, actual_HIA_source_control_flow_interpreted=bool(controls),
        actual_HIA_compiler=False, actual_native=False, actual_Torch=False,
        native_failure_case_reexecuted=False, native_qualification_granted=False,
        full_PyTorch_qualification=False, primary_present=False, complete_retention_errors=[])
    need(report["unchanged_units"] == 63 and len(negative) == (3 if controls else 0)
         and report["current_source_classifier_control_count"] == (138 if controls else 0)
         and report["current_source_classifier_positive_count"] == (27 if controls else 0)
         and report["current_source_classifier_fallback_count"] == (111 if controls else 0),
         "exact full-control or explicitly zero-control current SOURCE counts")
    if output is not None:
        saved = {}
        for name, value in (("main-graph.json", graph), ("previous-main-graph.json", old_graph),
                            ("probe-graph.json", probe_graph), ("previous-probe-graph.json", old_probe_graph),
                            ("owner-probe-inverse.json", inverse), ("previous-owner-probe-inverse.json", old_inverse),
                            ("structure-SSA.json", structure_rows), ("typed-calls.json", calls)):
            saved[name] = save_complete(output / name, value)
        report["complete_saved_outputs"] = saved
    report["complete_source_inputs"] = inputs.finish()
    report["complete_source_input_count"] = len(report["complete_source_inputs"])
    need(report["complete_source_input_count"] == I["source_contract"]["full_inputs"]
         and len(compiled) == I["source_contract"]["full_python"], "complete fixed current physical source closure")
    return report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repository", required=True)
    parser.add_argument("--input", required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    root = Path(args.repository).resolve(strict=True)
    output = Path(args.output).absolute()
    need(output == output.resolve() and not output.exists(), "fresh normalized source output directory")
    output.mkdir(parents=True)
    report = dict(schema="heptatorch.float32-metadata-owner-preservation.actual-source-admission.v1",
                  status="FAIL", actual_CPython=True, actual_HIA_compiler=False, actual_native=False,
                  actual_Torch=False, primary_present=False, complete_retention_errors=[])
    primary = None
    try:
        path = path_under(root, args.input)
        with path.open("rb") as stream:
            initial = os.fstat(stream.fileno())
            need(stat.S_ISREG(initial.st_mode) and 0 <= initial.st_size <= 1 << 20,
                 "bounded regular complete source input")
            raw = stream.read((1 << 20) + 1)
            need(stream.read(1) == b"" and len(raw) == initial.st_size,
                 "whole bounded source input and EOF")
            final = os.fstat(stream.fileno())
        fields = ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns")
        need(all(getattr(initial, key) == getattr(final, key) for key in fields)
             and identity(raw)["sha256"] == args.input_sha256,
             "stable whole source input and exact SHA")
        input_pin = dict(path=args.input, **identity(raw))
        report = verify(root, input_pin, controls=True, output=output)
    except BaseException as error:
        primary = error
        report["primary_present"] = True
        report["complete_failure"] = traceback.format_exc()
        raise
    finally:
        try:
            data = encode(report)
            need(len(data) <= 1 << 24, "bounded whole source report")
            path = output / "source-report.json"
            with path.open("xb") as stream:
                need(stream.write(data) == len(data), "complete source report write")
                stream.flush()
                os.fsync(stream.fileno())
            need(path.read_bytes() == data, "whole source report readback")
            summary = dict(status=report["status"], source_report=identity(data),
                primary_present=report["primary_present"], actual_CPython=True,
                actual_HIA_compiler=False, actual_native=False, actual_Torch=False)
            print(json.dumps(summary, sort_keys=True))
        except BaseException as retention:
            if primary is not None:
                primary.add_note("complete source retention also failed: " + repr(retention))
            else:
                raise



if __name__ == "__main__":
    main()
