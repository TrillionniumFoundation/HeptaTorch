#!/usr/bin/env python3
"""SOURCE-only qualification of one first-self-seed routing correction.

Whole fixed source and recorded case files are read. This program never
constructs Tensor/Owner objects, calls a native image, imports Torch, or
reclassifies the old failed qualification. The routing controls interpret only
the sealed seed-function control flow with explicitly synthetic callee results.
"""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import traceback
import types

PREFIX = "continuation/f64_permute_gradient_layout_v1/self-seed-storage-v1/source-support-scope-fix-v1"
SCHEMA = "heptatorch.permute-self-seed-storage.source.v1"
PASS = "PASS_SELF_SEED_STORAGE_SOURCE_ONLY"
PIN_FIELDS = ("path", "blob_sha", "bytes", "sha256")
FUNCTION_NAME = "f64permute_seed_v1"
AGGREGATE_HEADER = b"hia-asm.v1 hepta.hia.program.v8 self_seed_storage_source_check\n"
MAX_OUTPUT_FILE = 16 << 20
MAX_OUTPUT_TOTAL = 64 << 20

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

def module(inputs, pin, label):
    raw = inputs.read(pin)
    value = types.ModuleType(label)
    value.__file__ = str(path_under(inputs.root, pin["path"]))
    exec(compile(raw, value.__file__, "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value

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



def error_record(error):
    return dict(module=type(error).__module__, type=type(error).__qualname__,
                message=str(error), representation=repr(error),
                traceback="".join(traceback.format_exception(error)))

class Output:
    def __init__(self, path):
        self.path = path
        self.rows = []
        self.total = 0

    def save(self, name, value):
        need(type(name) is str and re.fullmatch(r"[a-z][a-z0-9-]*[.]json", name),
             "closed derived report basename")
        raw = encode(value)
        need(len(raw) <= MAX_OUTPUT_FILE
             and self.total + len(raw) <= MAX_OUTPUT_TOTAL,
             "complete derived output fits its original fixed SOURCE budget")
        path = self.path / name
        with path.open("xb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        with path.open("rb") as stream:
            before = os.fstat(stream.fileno())
            saved = stream.read(MAX_OUTPUT_FILE + 1)
            need(stream.read(1) == b"", "complete derived output EOF")
            after = os.fstat(stream.fileno())
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
             and (before.st_dev, before.st_ino, before.st_size,
                  before.st_mtime_ns, before.st_ctime_ns) ==
                 (after.st_dev, after.st_ino, after.st_size,
                  after.st_mtime_ns, after.st_ctime_ns)
             and saved == raw, "whole stable derived output readback")
        row = dict(path=str(path), identity=identity(raw))
        self.rows.append(row)
        self.total += len(raw)
        return row

def exact_pin(value):
    need(type(value) is dict and set(value) == set(PIN_FIELDS),
         "one exact four-field physical pin")
    need(type(value["path"]) is str and type(value["bytes"]) is int
         and 0 <= value["bytes"] <= 1 << 20
         and re.fullmatch(r"[0-9a-f]{40}", value["blob_sha"]) is not None
         and re.fullmatch(r"[0-9a-f]{64}", value["sha256"]) is not None,
         "complete typed physical identity")
    return value

def original_manifest_pin(row):
    value = row["candidate"]
    need(type(value) is dict
         and set(value) in (set(PIN_FIELDS), set(PIN_FIELDS) | {"name"}),
         "complete original manifest physical fields")
    if "name" in value:
        need(value["name"] == row["name"], "original optional unit name matches")
    return exact_pin({key: value[key] for key in PIN_FIELDS})

def load_inputs(repository, input_path, expected_sha256):
    raw, physical = read_whole(repository, input_path)
    need(input_path["sha256"] == expected_sha256, "caller fixed SOURCE input")
    value = decode(raw)
    need(set(value) == {"schema", "roles", "files", "actual_cases", "expected",
                       "boundary"} and
         value["schema"] == "heptatorch.permute-self-seed-storage.source-input.v1",
         "closed SOURCE input")
    files = value["files"]
    need(type(files) is list and len(files) == len({pin["path"] for pin in files}),
         "unique complete fixed source paths")
    for pin in files:
        exact_pin(pin)
    inputs = Inputs(repository, files)
    roles = value["roles"]
    need(set(roles) == {"program", "parent_manifest", "candidate_manifest",
                       "derivation", "route_cases", "portable", "compose",
                       "structure", "ssa", "typed_calls", "comparator",
                       "case_plan", "suite", "native_input", "reference_input",
                       "native_driver", "reference_driver", "oracle_lock",
                       "handoff", "source_ancestry", "historical_fixture",
                       "historical_construction", "historical_build",
                       "historical_workflow"}, "all closed executable and evidence roles")
    for pin in roles.values():
        need(inputs.registry.get(pin["path"]) == exact_pin(pin),
             "every role is an exact registered physical input")
    need(path_under(repository, roles["program"]["path"]).resolve() ==
         Path(__file__).resolve(), "actual executable is the fixed program")
    need(value["boundary"] == dict(source_only=True, actual_native=False,
         actual_Torch=False, Owner_or_CAS_replay=False,
         native_activation_permitted=False, old_failure_reclassified=False,
         complete_old_comparison_report_read=False),
         "closed source-only qualification boundary")
    for pin in files:
        inputs.read(pin)
    compiled = []
    for pin in files:
        if pin["path"].endswith(".py"):
            code = compile(inputs.raws[pin["path"]], pin["path"], "exec",
                           dont_inherit=True, optimize=0)
            need(type(code).__name__ == "code", "entire declared Python compiles")
            compiled.append(pin)
    need(len(compiled) == value["expected"]["compiled_python"],
         "complete fixed Python population")
    return value, inputs, dict(pin=input_path, physical=physical), compiled

def literal_inverse(before, after, edits):
    current = before
    for edit in edits:
        need(set(edit) == {"role", "offset_bytes", "before", "after"},
             "closed exact literal edit")
        left, right = edit["before"].encode("ascii"), edit["after"].encode("ascii")
        offset = edit["offset_bytes"]
        need(type(offset) is int and offset >= 0
             and current.count(left) == 1
             and current[offset:offset + len(left)] == left,
             "complete exact forward literal")
        current = current[:offset] + right + current[offset + len(left):]
    need(current == after, "whole forward function endpoint")
    for edit in reversed(edits):
        left, right = edit["before"].encode("ascii"), edit["after"].encode("ascii")
        offset = edit["offset_bytes"]
        need(current.count(right) == 1
             and current[offset:offset + len(right)] == right,
             "complete exact inverse literal")
        current = current[:offset] + left + current[offset + len(right):]
    need(current == before, "whole inverse function endpoint")

def expect_rejected(name, action):
    try:
        action()
    except (ValueError, KeyError, TypeError) as error:
        return dict(name=name, status="REJECTED", error=error_record(error))
    raise ValueError("required SOURCE rejection did not occur: " + name)


def aggregate_boundary_controls(B, inputs, proof, before_records, records,
                                old_aggregate, aggregate, old_core, core):
    """Read every original module; local names are qualified by their module."""
    correction = proof["aggregate_boundary_correction"]
    scope = correction["scope_correction"]
    prior = decode(inputs.read(exact_pin(correction["parent_proof"])))
    restored = copy.deepcopy(proof)
    del restored["aggregate_boundary_correction"]
    for key in ("oldAggregate", "candidateAggregate"):
        restored["hosted_complete_source_metrics"][key] = prior["hosted_complete_source_metrics"][key]
    need(restored == prior, "only the two aggregate metric identities and explicit correction metadata differ")
    immediate_prior = decode(inputs.read(exact_pin(scope["parent_proof"])))
    scoped_restored = copy.deepcopy(proof)
    del scoped_restored["aggregate_boundary_correction"]["scope_correction"]
    need(scoped_restored == immediate_prior, "only explicit scoped-support correction metadata differs")
    need(set(B.SUPPORT) == {"rng03", "owners"}
         and correction["original_support_manifest_names"] == ["rng03", "owners"],
         "unchanged original support keys are manifest names, not HIA header labels")
    need([row["name"] for row in before_records] ==
         [row["name"] for row in records] == scope["complete_module_order"]
         and len(records) == 64, "all64 complete original modules in exact manifest order")
    support_rows, support_membership, support_bodies = [], [], {}
    core_providers, scoped_definitions, flat_seen, duplicate_names = {}, set(), set(), []
    for left, right in zip(before_records, records):
        need(left["name"] == right["name"], "unchanged complete module name")
        for name, body in right["parsed"]["definitions"].items():
            key = (right["name"], name)
            need(key not in scoped_definitions, "one complete module-qualified definition")
            scoped_definitions.add(key)
            if name in flat_seen:
                duplicate_names.append(name)
            else:
                flat_seen.add(name)
            if right["name"] not in B.SUPPORT:
                need(name not in core_providers, "one complete core provider")
                core_providers[name] = dict(unit=right["name"], body=body)
        if left["name"] in B.SUPPORT:
            need(left["raw"] == right["raw"]
                 and identity(left["raw"])["sha256"] == B.SUPPORT[left["name"]],
                 "both complete original support units are unchanged")
            lp = B.parse_source(left["raw"], unit=True)
            rp = B.parse_source(right["raw"], unit=True)
            need(lp["definitions"] == rp["definitions"], "all complete support bodies agree")
            header = re.fullmatch(rb"hia-asm.v1 hepta.hia.program.v8 ([A-Za-z_][A-Za-z0-9_]*)",
                                  left["raw"].splitlines()[0])
            need(header is not None, "whole original unit header")
            support_rows.append(dict(manifest_name=left["name"],
                header_name=header[1].decode("ascii"), functions=len(lp["definitions"]),
                identity=identity(left["raw"])))
            for name, body in lp["definitions"].items():
                key = (left["name"], name)
                need(key not in support_bodies, "one complete support module/name member")
                support_bodies[key] = body
                support_membership.append(dict(unit=left["name"], name=name, identity=identity(body)))
    def exact_support_membership(rows):
        need(type(rows) is list and len(rows) == 28
             and all(type(row) is dict and set(row) == {"unit", "name", "identity"}
                     and type(row["unit"]) is str and type(row["name"]) is str
                     and row["unit"] in B.SUPPORT
                     and (row["unit"], row["name"]) in support_bodies
                     and row["identity"] == identity(support_bodies[(row["unit"], row["name"])])
                     for row in rows)
             and len({(row["unit"], row["name"]) for row in rows}) == 28
             and rows == scope["complete_support_definition_membership"],
             "exact original module/name support membership and complete body identity")
    exact_support_membership(support_membership)
    support_keys = set(support_bodies)
    core_keys = {(provider["unit"], name) for name, provider in core_providers.items()}
    collisions = []
    for row in support_membership:
        name = row["name"]
        if name in core_providers:
            provider = core_providers[name]
            body = support_bodies[(row["unit"], name)]
            collisions.append(dict(name=name, support_unit=row["unit"], core_unit=provider["unit"],
                support_body=identity(body), core_body=identity(provider["body"]),
                whole_bodies_equal=body == provider["body"]))
    need(support_rows == correction["support_units"]
         and len(support_keys) == correction["complete_support_functions"] == 28
         and len(core_keys) == len(core) == len(old_core) == correction["complete_core_functions"] == 4019
         and not support_keys.intersection(core_keys)
         and scoped_definitions == support_keys | core_keys
         and len(scoped_definitions) == scope["complete_scoped_definitions"] == 4047
         and list(core) == list(old_core) == list(core_providers) == correction["complete_core_body_order"]
         and collisions == scope["complete_core_support_name_collisions"]
         and len(collisions) == scope["complete_shared_names"] == 6
         and len(flat_seen) == scope["complete_flat_unique_names"] == 4041
         and len(duplicate_names) == 6
         and duplicate_names[0] == scope["flat_aggregate_first_duplicate"] == "getr",
         "exact complete4019 core and28 scoped support definitions with six legal local-name overlaps")
    all_before = AGGREGATE_HEADER + b"".join(
        body for row in before_records for body in row["parsed"]["definitions"].values())
    all_after = AGGREGATE_HEADER + b"".join(
        body for row in records for body in row["parsed"]["definitions"].values())
    wrong = dict(oldAggregate=identity(all_before), candidateAggregate=identity(all_after))
    need(wrong == correction["original_failed_metrics"]
         and all(wrong[key] == prior["hosted_complete_source_metrics"][key]
                 for key in wrong),
         "whole old all4047 construction is reproduced, not relabeled as core")
    parsed_old, parsed_new = B.parse_source(old_aggregate), B.parse_source(aggregate)
    need(parsed_old["functions"] == parsed_new["functions"] == 4019
         and parsed_old["definitions"] == old_core and parsed_new["definitions"] == core
         and sum(len(row["parsed"]["definitions"]) for row in before_records) ==
             sum(len(row["parsed"]["definitions"]) for row in records) ==
             correction["complete_native_definitions"] == 4047
         and len(all_before) - len(old_aggregate) == len(all_after) - len(aggregate) ==
             correction["complete_support_body_bytes"] == 47927,
         "original parser distinguishes the complete core aggregate and64 separate complete modules")
    rows = [dict(name="original-parser-excludes-complete28-support-bodies",
                 status="PASS_SOURCE_SUPPORT_EXCLUSION_ONLY", core_functions=4019,
                 support_functions=28, whole_native_definitions=4047,
                 old_core_aggregate=identity(old_aggregate),
                 candidate_core_aggregate=identity(aggregate),
                 original_support_units=support_rows,
                 complete_support_definition_membership=support_membership,
                 complete_legal_local_name_collisions=collisions,
                 module_qualified_definitions=4047, flat_unique_names=4041)]
    metrics = proof["hosted_complete_source_metrics"]
    for key, raw in (("oldAggregate", all_before), ("candidateAggregate", all_after)):
        try:
            need(identity(raw) == metrics[key],
                 "whole source-check aggregate contains exactly the complete ordered core bodies")
        except ValueError as error:
            need(str(error) == "whole source-check aggregate contains exactly the complete ordered core bodies",
                 "the exact original aggregate assertion rejected support inclusion")
        else:
            raise ValueError("all4047 support-inclusive aggregate cannot satisfy the original core guard")
        try:
            B.parse_source(raw)
        except ValueError as error:
            need(str(error) == "duplicate function: " + scope["flat_aggregate_first_duplicate"],
                 "original parser rejects the exact duplicate local name in a flattened aggregate")
            parser_rejection = dict(module=type(error).__module__, type=type(error).__qualname__,
                                    message=str(error))
        else:
            raise ValueError("all4047 flattened definitions cannot form one valid core module")
        rows.append(dict(name="original-aggregate-guard-rejects-support-inclusion-" + key,
                         status="REJECTED", all_native_aggregate=identity(raw),
                         required_core_aggregate=metrics[key],
                         complete_original_parser_rejection=parser_rejection))
    mutated = []
    index = next(index for index, row in enumerate(support_membership) if row["name"] == "getr")
    for field in ("unit", "name"):
        bad = copy.deepcopy(support_membership)
        before = copy.deepcopy(bad[index])
        bad[index][field] = (core_providers["getr"]["unit"] if field == "unit"
                             else "self_seed_missing_support_member")
        try:
            exact_support_membership(bad)
        except ValueError as error:
            need(str(error) == "exact original module/name support membership and complete body identity",
                 "exact changed module/name membership rejection")
            mutated.append(dict(field=field, before=before, after=bad[index], status="REJECTED",
                                error_type=type(error).__qualname__, error_message=str(error)))
        else:
            raise ValueError("mutated support module/name membership was accepted")
    rows.append(dict(name="original-scoped-support-membership-rejects-module-and-name-mutations",
                     status="REJECTED", complete_mutations=mutated))
    need(len(rows) == 4 and len(mutated) == 2,
         "original three support controls and one exact scoped-membership rejection control")
    return rows

def complete_sources(value, inputs, output):
    roles = value["roles"]
    B = module(inputs, roles["portable"], "self_seed_original_portable")
    Q = module(inputs, roles["compose"], "self_seed_original_compose")
    structure = module(inputs, roles["structure"], "self_seed_original_structure")
    ssa = module(inputs, roles["ssa"], "self_seed_original_ssa")
    typed = module(inputs, roles["typed_calls"], "self_seed_original_typed_calls")
    old = decode(inputs.read(roles["parent_manifest"]))
    new = decode(inputs.read(roles["candidate_manifest"]))
    proof = decode(inputs.read(roles["derivation"]))
    need(new["schema"] == "heptatorch.permute-self-seed-storage.complete-64-source-inputs.v1"
         and new["parent"] == roles["parent_manifest"]
         and len(new["units"]) == len(old["complete_units"]) == 64
         and new["source_only"] is True
         and new["actual_native"] is False and new["actual_Torch"] is False
         and new["native_activation_permitted"] is False
         and new["Owner_candidate_included"] is False,
         "exact isolated complete 64-unit successor")
    need(proof["candidate_manifest"] == roles["candidate_manifest"]
         and proof["parent_manifest"] == roles["parent_manifest"]
         and proof["actual_evidence"] == roles["handoff"],
         "whole derivation binds the fixed source and evidence")
    before_records, records, changed, unchanged = [], [], [], []
    old_core, core = {}, {}
    for ordinal, (parent, current) in enumerate(zip(old["complete_units"], new["units"])):
        need(set(current) == {"ordinal", "name", "parent", "candidate", "changed"}
             and type(current["ordinal"]) is int and current["ordinal"] == ordinal
             and current["name"] == parent["name"]
             and current["parent"] == original_manifest_pin(parent)
             and type(current["changed"]) is bool,
             "complete ordered unit and exact original pin")
        old_pin = exact_pin(current["parent"])
        new_pin = exact_pin(current["candidate"])
        left, right = inputs.read(old_pin), inputs.read(new_pin)
        bp, ap = B.parse_source(left, unit=True), B.parse_source(right, unit=True)
        before_records.append(dict(name=current["name"], path=old_pin["path"], raw=left, parsed=bp))
        records.append(dict(name=current["name"], path=new_pin["path"], raw=right, parsed=ap))
        need(bp["imports"] == ap["imports"] and bp["exports"] == ap["exports"]
             and bp["signatures"] == ap["signatures"],
             "entire original external declarations, exports and function ABIs")
        if current["changed"]:
            need(current["name"] == "main_callforward_3908_v1_41"
                 and proof["changed_unit"] == dict(parent=old_pin, candidate=new_pin),
                 "only the specified complete unit may change")
            changed.append(current["name"])
            old_body, body = bp["definitions"][FUNCTION_NAME], ap["definitions"][FUNCTION_NAME]
            need(proof["function"]["before"].encode("ascii") == old_body
                 and proof["function"]["after"].encode("ascii") == body
                 and proof["function"]["identities"] ==
                     dict(before=identity(old_body), after=identity(body)),
                 "whole original and candidate function endpoints")
            literal_inverse(old_body, body, proof["function"]["literal_edits"])
            route = proof["whole_unit_route"]
            need(route["before"].encode("ascii") == old_body
                 and route["after"].encode("ascii") == body
                 and left.count(old_body) == right.count(body) == 1
                 and left.find(old_body) == route["offset_bytes"]
                 and left.replace(old_body, body, 1) == right
                 and right.replace(body, old_body, 1) == left,
                 "complete unit forward and inverse")
            preserved = [dict(name=name, whole_body=identity(raw))
                         for name, raw in bp["definitions"].items()
                         if name != FUNCTION_NAME]
            need(len(preserved) == 101
                 and preserved == proof["unchanged_function_bodies"]
                 and all(ap["definitions"][row["name"]] == bp["definitions"][row["name"]]
                         for row in preserved),
                 "all 101 other whole function bodies are unchanged")
        else:
            need(old_pin == new_pin and left == right, "every other complete unit remains unchanged")
            unchanged.append(current["name"])
        if current["name"] not in B.SUPPORT:
            need(set(bp["exports"]) == set(bp["definitions"])
                 and set(ap["exports"]) == set(ap["definitions"]),
                 "original complete core export coverage")
            for name, raw in bp["definitions"].items():
                need(name not in old_core, "one complete original core definition")
                old_core[name] = raw
            for name, raw in ap["definitions"].items():
                need(name not in core, "one complete candidate core definition")
                core[name] = raw
    need(changed == ["main_callforward_3908_v1_41"] and len(unchanged) == 63
         and len(core) == len(old_core) == 4019 and list(core) == list(old_core)
         and [name for name in core if core[name] != old_core[name]] == [FUNCTION_NAME],
         "one changed body among all 4019 original core functions")
    aggregate = AGGREGATE_HEADER + b"".join(core.values())
    old_aggregate = AGGREGATE_HEADER + b"".join(old_core.values())
    metrics = proof["hosted_complete_source_metrics"]
    need(identity(aggregate) == metrics["candidateAggregate"]
         and identity(old_aggregate) == metrics["oldAggregate"],
         "whole source-check aggregate contains exactly the complete ordered core bodies")
    aggregate_controls = aggregate_boundary_controls(
        B, inputs, proof, before_records, records, old_aggregate, aggregate, old_core, core)
    output.save("aggregate-boundary-controls.json", aggregate_controls)
    # This aggregate is reconstructed for the original SOURCE checkers only.
    # No candidate executable or historical aggregate identity is inferred.
    def portable_check(selected, aggregate_raw, mutation=None):
        bodies = {"runtime.hepta": aggregate_raw}
        manifest = dict(schema="heptatorch.complete-runtime-source.v1",
            name="self_seed_storage_source_only",
            runtime=dict(path="runtime.hepta", sha256=identity(aggregate_raw)["sha256"],
                         **{key: B.parse_source(aggregate_raw)[key]
                            for key in ("functions", "blocks", "instructions")}), units=[])
        for record in selected:
            path = "units/" + record["name"] + ".hepta"
            bodies[path] = record["raw"]
            manifest["units"].append(dict(name=record["name"], path=path,
                                           sha256=identity(record["raw"])["sha256"]))
        if mutation is not None:
            mutation(manifest, bodies)
        root = Path("/self-seed-source-memory")
        accessed = []
        def bind(path, sha256):
            key = path.relative_to(root).as_posix()
            need(key in bodies and identity(bodies[key])["sha256"] == sha256,
                 "original checker reads the complete constructed source")
            accessed.append(key)
            return bodies[key]
        checked = B.check_sources(manifest, root, bind)
        need(len(accessed) == len(set(accessed)) == 65, "all original 64 units and complete core checked")
        return checked[2]
    parent_portable = portable_check(before_records, old_aggregate)
    candidate_portable = portable_check(records, aggregate)
    adapter = types.SimpleNamespace(need=need, identity=identity)
    graph = Q.check_global(B, records, adapter,
                          dict(functions=256, blocks=2560, instructions=8192), 32768)
    need(graph["total_native_defined_functions"] == 4047
         and graph["global_exports"] == 4030
         and graph["source_call_prediction"] ==
             dict(all_calls=45458, external_calls=31868,
                  strict_limit=32768, actual_ELF_rows_received=False),
         "complete original strict graph and unchanged native packing limits")
    modules = dict(aggregate=B.parse_source(aggregate))
    for record in records:
        if record["name"] in B.SUPPORT:
            modules[record["name"]] = record["parsed"]
    structure_rows = []
    for scope, parsed in modules.items():
        for name, raw in parsed["definitions"].items():
            structure.check_function(name, raw)
            header = B.HEADER.match(raw)
            need(header is not None and header[1] == name.encode("ascii")
                 and header[5].startswith(b"entry("), "whole original defined function header")
            entry_prefix = b"block " + header[5][6:-1] + b"("
            entries = [line for line in raw.splitlines()
                       if line.startswith(entry_prefix) and line.endswith(b")")]
            need(len(entries) == 1 and entries[0][len(entry_prefix):-1] == header[2],
                 "whole exact function/entry parameter correspondence")
            highest = ssa.highest_slot(raw)
            need(highest <= 2047, "unchanged original per-function SSA limit")
            structure_rows.append(dict(scope=scope, name=name, whole_body=identity(raw),
                                       highest_slot=highest))
    calls = typed.scoped_calls(modules)
    need(len(calls) == len(structure_rows) == 4047
         and sum(row["calls"] for row in calls) == 45458,
         "complete actual structure, SSA, typed-call and DAG source population")
    for row in proof["unchanged_providers"]:
        raw = inputs.read(exact_pin(row["provider"]))
        body = B.parse_source(raw, unit=True)["definitions"][row["name"]]
        need(identity(body) == row["whole_body"], "entire original copy, layout, Version and ownership helper")
    output.save("complete-source-graph.json", graph)
    output.save("structure-ssa.json", structure_rows)
    output.save("typed-calls.json", calls)
    return dict(B=B, structure=structure, typed=typed, modules=modules,
                old_body=old_core[FUNCTION_NAME], body=core[FUNCTION_NAME],
                records=records, aggregate=aggregate, portable_check=portable_check,
                aggregate_boundary_controls=aggregate_controls,
                summary=dict(parent_portable=parent_portable,
                    candidate_portable=candidate_portable,
                    complete_defined_functions=4047, complete_core_functions=4019,
                    unchanged_units=63, unchanged_other_unit41_functions=101,
                    imports_exports_ABI_unchanged=True,
                    complete_literal_inverse=True,
                    aggregate_boundary_controls=len(aggregate_controls),
                    source_call_prediction=graph["source_call_prediction"],
                    maximum_highest_ssa_slot=max(row["highest_slot"] for row in structure_rows),
                    candidate_aggregate_identity=identity(aggregate),
                    original_helper_bodies_checked=len(proof["unchanged_providers"]),
                    actual_HIA_compiler=False, actual_native=False,
                    actual_ELF=False, native_activation_permitted=False))


def seed_blocks(body):
    lines = body.decode("ascii", "strict").splitlines()
    header = re.fullmatch(r"fn f64permute_seed_v1\(s:mutbuf,node:u64,seed:u64\) -> \(u64\) "
                          r"effects\(read,write,trap\) entry\(start\)", lines[0])
    need(header is not None and lines[-1] == "end", "whole original seed-function ABI")
    blocks, current = {}, None
    for line in lines[1:-1]:
        match = re.fullmatch(r"block ([A-Za-z_]\w*)\(([^()]*)\)", line)
        if match:
            name = match[1]
            need(name not in blocks, "unique source-interpreter block")
            params = [tuple(part.split(":")) for part in match[2].split(",")] if match[2] else []
            need(len(params) <= 16 and all(len(item) == 2 and item[1] in ("u64", "bool", "mutbuf")
                                          for item in params), "closed source block declarations")
            current = dict(parameters=params, lines=[])
            blocks[name] = current
        else:
            need(current is not None and line.startswith("  ") and line.strip(),
                 "complete closed seed-function source line")
            current["lines"].append(line[2:])
    need("start" in blocks and all(block["lines"] for block in blocks.values()),
         "all complete source blocks")
    return blocks

def route_one(body, case):
    fixture = case["fixture"]
    required = {"node", "seed", "node_kind", "node_tag", "seed_requires", "seed_operation",
                "seed_alias", "seed_gradient_binding", "view_base", "seed_storage",
                "view_storage", "copy_result", "detach_result"}
    need(type(fixture) is dict and set(fixture) == required
         and all(type(value) is int and 0 <= value < (1 << 64) for value in fixture.values()),
         "closed synthetic unsigned callee fixture")
    need(fixture["node"] > 0 and fixture["node"] != fixture["seed"],
         "distinct synthetic view and seed handles")
    node, seed = fixture["node"], fixture["seed"]
    words = {node * 4096 + 40: fixture["node_kind"],
             node * 4096 + 184: fixture["node_tag"],
             node * 4096 + 216: fixture["view_storage"]}
    for offset, key in ((32, "seed_requires"), (40, "seed_operation"),
                        (408, "seed_alias"), (216, "seed_storage")):
        words[seed * 4096 + offset] = fixture[key]
    blocks = seed_blocks(body)
    label, incoming = "start", [0, node, seed]
    trace, visited, terminal = [], [], None
    instructions = 0
    def typed(kind, result):
        if kind == "bool":
            need(type(result) is bool, "source boolean type")
        else:
            need(type(result) is int and 0 <= result < (1 << 64),
                 "source unsigned/state fixture type")
        return result
    for block_count in range(64):
        need(label in blocks, "source branch target exists")
        block = blocks[label]
        need(len(incoming) == len(block["parameters"]), "source branch argument arity")
        env = {name: typed(kind, result)
               for (name, kind), result in zip(block["parameters"], incoming)}
        visited.append(label)
        transferred = False
        def arguments(text):
            return [env[name] for name in text.split(",")] if text else []
        for position, line in enumerate(block["lines"]):
            instructions += 1
            need(instructions <= 512, "closed source-interpreter instruction bound")
            assignment = re.fullmatch(r"([A-Za-z_]\w*):(u64|bool) = "
                                      r"([A-Za-z_][A-Za-z_0-9.]*?)\(([^()]*)\)"
                                      r"(?: (\{.*\}))?", line)
            if assignment:
                name, kind, operation, raw_arguments, attributes = assignment.groups()
                need(name not in env, "source interpreter refuses redefinition")
                values = arguments(raw_arguments)
                attrs = decode(attributes.encode("ascii")) if attributes is not None else {}
                if operation == "const":
                    need(not values and set(attrs) == {"value"} and type(attrs["value"]) is int,
                         "closed unsigned literal")
                    result = attrs["value"]
                elif operation == "call":
                    need(set(attrs) == {"function"} and values and values[0] == 0,
                         "closed explicitly synthetic source call")
                    target, call_args = attrs["function"], values[1:]
                    trace.append(dict(function=target, arguments=call_args))
                    if target == "dptr":
                        need(len(call_args) == 1 and call_args[0] in (node, seed)
                             and call_args[0] > 0, "synthetic descriptor handle")
                        result = call_args[0] * 4096
                    elif target == "getw":
                        need(len(call_args) == 1 and call_args[0] in words,
                             "only explicitly declared synthetic metadata reads")
                        result = words[call_args[0]]
                    elif target == "gradient_binding":
                        need(call_args == [seed], "synthetic original seed binding")
                        result = fixture["seed_gradient_binding"]
                    elif target == "to_view_base_node":
                        need(call_args == [node], "synthetic validated retained view-base result")
                        result = fixture["view_base"]
                    elif target == "rankndetach3227_previous_detach":
                        need(call_args == [seed], "original detach call receives the original seed")
                        terminal = dict(name=target, arguments=call_args)
                        result = fixture["detach_result"]
                    elif target == "f64ad_seed":
                        need(call_args in ([node, seed], [seed, seed]), "closed original copy call")
                        terminal = dict(name=target, arguments=call_args)
                        result = fixture["copy_result"]
                    else:
                        raise ValueError("unmodeled source callee: " + target)
                else:
                    need(not attrs and len(values) == 2, "closed binary source operation")
                    left, right = values
                    if operation == "int.add.wrap":
                        result = (left + right) & ((1 << 64) - 1)
                    elif operation == "bit.or":
                        result = left | right
                    elif operation == "compare.eq":
                        result = left == right
                    elif operation == "compare.ne":
                        result = left != right
                    elif operation == "bool.and":
                        need(type(left) is bool and type(right) is bool, "whole boolean operands")
                        result = left and right
                    else:
                        raise ValueError("unmodeled source operation: " + operation)
                env[name] = typed(kind, result)
                continue
            need(position == len(block["lines"]) - 1, "only the complete terminal instruction transfers")
            returned = re.fullmatch(r"ret\(([A-Za-z_]\w*)\)", line)
            if returned:
                result = typed("u64", env[returned[1]])
                return dict(result=result, terminal_call=terminal, visited_blocks=visited,
                            complete_source_call_trace=trace, instructions=instructions,
                            synthetic_callees_only=True, actual_native=False, actual_Torch=False)
            branch = re.fullmatch(r"branch ([A-Za-z_]\w*) ([A-Za-z_]\w*)\(([^()]*)\) "
                                  r"([A-Za-z_]\w*)\(([^()]*)\)", line)
            if branch:
                condition = env[branch[1]]
                need(type(condition) is bool, "actual source branch has a boolean condition")
                label, values = (branch[2], branch[3]) if condition else (branch[4], branch[5])
                incoming = arguments(values)
            else:
                jump = re.fullmatch(r"jump ([A-Za-z_]\w*)\(([^()]*)\)", line)
                need(jump is not None, "closed complete source terminator")
                label, incoming = jump[1], arguments(jump[2])
            transferred = True
        need(transferred, "source block ends in a complete control transfer")
    raise ValueError("closed source-interpreter block bound")

def compare_route(actual, expected):
    need(set(expected) == {"terminal_call", "result"}
         and actual["terminal_call"] == expected["terminal_call"]
         and actual["result"] == expected["result"], "whole fixed source-route outcome")

def route_controls(inputs, roles, state):
    plan = decode(inputs.read(roles["route_cases"]))
    need(plan["schema"] == "heptatorch.permute-self-seed-storage.closed-source-route-cases.v1"
         and plan["route_count"] == len(plan["cases"]) == 16
         and len({row["name"] for row in plan["cases"]}) == 16
         and plan["actual_native"] is False and plan["actual_Torch"] is False,
         "all closed source-route controls")
    rows = []
    for case in plan["cases"]:
        need(set(case) == {"name", "fixture", "expected"}
             and set(case["expected"]) == {"parent", "candidate"},
             "whole fixed source-route case")
        parent = route_one(state["old_body"], case)
        candidate = route_one(state["body"], case)
        compare_route(parent, case["expected"]["parent"])
        compare_route(candidate, case["expected"]["candidate"])
        rows.append(dict(name=case["name"], parent=parent, candidate=candidate,
                         status="PASS_SOURCE_ROUTE_ONLY"))
    return plan, rows


def source_image_ancestry(value, inputs, handoff):
    roles = value["roles"]
    A = decode(inputs.read(roles["source_ancestry"]))
    historical = A["historical_4010"]
    selected = A["selected_current_4019"]
    need(A["schema"] == "heptatorch.permute-self-seed-storage.explicit-source-image-ancestry.v1"
         and A["failed_execution"] == dict(run=51314948843, job=158523389160,
             head="bf7f86961bbb897d2275b51d01e0082a70f91fad",
             handoff=roles["handoff"], native_pressure_input=roles["native_input"])
         and handoff["run"] == 51314948843 and handoff["job"] == 158523389160
         and handoff["head"] == A["failed_execution"]["head"],
         "exact failed execution remains separate from current source selection")
    for key, role in (("fixture", "historical_fixture"),
                      ("construction", "historical_construction"),
                      ("build", "historical_build"), ("workflow", "historical_workflow")):
        need(historical[key] == roles[role], "exact complete historical source role")
    pressure = decode(inputs.read(roles["native_input"]))
    fixture = decode(inputs.read(roles["historical_fixture"]))
    construction = decode(inputs.read(roles["historical_construction"]))
    build = inputs.read(roles["historical_build"])
    workflow = inputs.read(roles["historical_workflow"])
    need(pressure["roles"]["main_fixture"] == roles["historical_fixture"]
         and pressure["roles"]["source_construction"] == roles["historical_construction"]
         and fixture["source_construction"] == roles["historical_construction"]
         and fixture["programs"]["build"] == roles["historical_build"],
         "complete failed-run pressure-to-fixture-to-build/source ancestry")
    need(construction["main"] == historical["main"] ==
             dict(core_functions=4010, native_definitions=4038, global_exports=4021,
                  all_calls=45363, external_calls=31797, objects=64)
         and construction["candidate_source"] == historical["candidate_source"]
         and construction["manifest"] == historical["complete_runtime_manifest"]
         and construction["manifest"]["runtime"]["functions"] == 4010
         and len(construction["manifest"]["units"]) == 64
         and b'facts["functions"] == 4010' in build
         and roles["historical_fixture"]["sha256"].encode("ascii") in workflow
         and roles["historical_build"]["sha256"].encode("ascii") in workflow,
         "whole historical 4010/4038 manifest and original build guard")
    old_units = [row for row in fixture["candidate_units"]
                 if row["name"] == "main_callforward_3908_v1_41"]
    metrics = [row for row in construction["complete_unit_metrics"]
               if row["name"] == "main_callforward_3908_v1_41"]
    manifest_rows = [row for row in construction["manifest"]["units"]
                     if row["name"] == "main_callforward_3908_v1_41"]
    need(len(old_units) == len(metrics) == len(manifest_rows) == 1,
         "unique whole historical unit41 source roles")
    decorated = metrics[0]["pin"]
    need(set(decorated) == set(PIN_FIELDS) | {"name"}
         and decorated["name"] == metrics[0]["name"],
         "complete historical unit-metric pin has its exact one name annotation")
    physical = exact_pin({key: decorated[key] for key in PIN_FIELDS})
    proof = decode(inputs.read(roles["derivation"]))
    need(physical == old_units[0]["after"] == historical["shared_unit41"]
         == A["shared_seed_function"]["complete_unit"] == proof["changed_unit"]["parent"]
         and manifest_rows[0]["sha256"] == physical["sha256"]
         and A["shared_seed_function"]["whole_original_body"] ==
             proof["function"]["identities"]["before"]
         and proof["source_image_ancestry"] == roles["source_ancestry"],
         "entire historical unit41 and original seed body equal the current-parent unit41")
    inputs.read(physical)
    need(selected["manifest"] == roles["parent_manifest"]
         and selected["core_functions"] == 4019 and selected["native_definitions"] == 4047
         and handoff["root_source_observation"]["original_current_unit_manifest"] ==
             selected["manifest"],
         "root handoff current-manifest field is review context, not the historical image")
    need(A["boundaries"] == dict(complete_image_identity_equal=False,
             old_image_qualification_transferred=False, new_native_execution=False,
             original_ELF_bytes_read=False, complete_old_comparison_report_read=False,
             source_context_only=True),
         "shared function provenance does not transfer whole-image qualification")
    return dict(historical_core_functions=4010, historical_native_definitions=4038,
        historical_source=historical["candidate_source"],
        historical_fixture=roles["historical_fixture"],
        historical_build=roles["historical_build"],
        historical_construction=roles["historical_construction"],
        historical_workflow=roles["historical_workflow"],
        selected_current_manifest=roles["parent_manifest"],
        selected_core_functions=4019, selected_native_definitions=4047,
        shared_complete_unit41=physical,
        shared_original_seed_body=A["shared_seed_function"]["whole_original_body"],
        complete_images_equal=False, old_image_qualification_transferred=False,
        original_ELF_bytes_read=False, native_qualification=False)

def recorded_observations(value, inputs):
    roles = value["roles"]
    C = module(inputs, roles["comparator"], "self_seed_unchanged_actual_comparator")
    handoff = decode(inputs.read(roles["handoff"]))
    need(handoff["run"] == 51314948843
         and handoff["original_unchanged_comparator"] == roles["comparator"],
         "exact received failed-execution records and original comparator")
    ancestry = source_image_ancestry(value, inputs, handoff)
    case_plan = decode(inputs.read(roles["case_plan"]))
    need(len(case_plan["cases"]) == 16
         and case_plan["cases"][7]["name"] == "seed_equals_leaf_identity"
         and case_plan["cases"][13]["name"] == "scalar_seed_equals_leaf"
         and case_plan["expected_case_names"] == [row["name"] for row in case_plan["cases"]]
         and case_plan["original_54_cases_and_comparator_modified"] is False,
         "whole original sixteen-case plan remains unchanged")
    oracle = decode(inputs.read(roles["oracle_lock"]))
    need(oracle["oracle"]["git_commit"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and oracle["oracle"]["version"] == "2.15.0+cpu"
         and oracle["oracle"]["wheel"]["sha256"] ==
             "0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3",
         "exact original fixed Torch source and wheel lock")
    recorded = {}
    for row in handoff["complete_actual_case_files"]:
        need(type(row) is dict and set(row) == set(PIN_FIELDS) | {"role"},
             "complete root-published evidence row")
        need(row["role"] not in recorded, "unique original evidence role")
        recorded[row["role"]] = exact_pin({key: row[key] for key in PIN_FIELDS})
    need(len(value["actual_cases"]) == 8, "exact eight complete recorded case files")
    complete, projected, received = {}, {}, set()
    for row in value["actual_cases"]:
        need(set(row) == {"backend", "cold", "ordinal", "pin"}
             and row["backend"] in ("native", "torch") and row["cold"] in ("a", "b")
             and type(row["ordinal"]) is int and row["ordinal"] in (7, 13),
             "closed actual case coordinates")
        key = (row["backend"], row["cold"], row["ordinal"])
        need(key not in received, "unique complete recorded case")
        received.add(key)
        role = ("native16" if row["backend"] == "native" else "reference16")
        role += "-" + row["cold"] + "-case-" + format(row["ordinal"], "02d")
        need(recorded.get(role) == exact_pin(row["pin"]), "original evidence role has the exact complete physical body")
        case = decode(inputs.read(row["pin"]))
        C.keys(case, C.CASE_FIELDS, C.CASE_OPTIONAL, "complete selected original case")
        C.same(case["complete_case_plan"], case_plan["cases"][row["ordinal"]],
               "whole selected original plan")
        need(case["name"] == case_plan["cases"][row["ordinal"]]["name"]
             and case["status"] == "ACTUAL_OUTCOMES_RECORDED"
             and case["error"] is None
             and case["native_numeric_qualification"] is False
             and case["source_prediction_used_as_verdict"] is False,
             "complete original observation preserves its unqualified boundary")
        storage_classes = {}
        snapshots = [C.project_snapshot(item, row["backend"], storage_classes)
                     for item in case["snapshots"]]
        raw_snapshots = {item["label"]: item for item in case["snapshots"]}
        need(len(raw_snapshots) == len(case["snapshots"]), "original snapshot labels are unique")
        relations = [C.project_relation(item, raw_snapshots, row["backend"])
                     for item in case["relations"]]
        complete[key] = case
        projected[key] = dict(name=case["name"], snapshots=snapshots, relations=relations)
    need(received == {(backend, cold, ordinal) for backend in ("native", "torch")
                      for cold in ("a", "b") for ordinal in (7, 13)},
         "complete two-case two-cold two-backend record population")
    expected = [
        dict(path="/relations/1/same_storage", kind="value", left=True, right=False),
        dict(path="/snapshots/5/case_local_storage_equivalence_class",
             kind="value", left=0, right=1)]
    comparisons = []
    for cold in ("a", "b"):
        for ordinal in (7, 13):
            left, right = projected[("native", cold, ordinal)], projected[("torch", cold, ordinal)]
            observed = C.differences(left, right)
            C.same(observed, expected, "exact two recorded partial shared-field Storage differences")
            comparisons.append(dict(cold=cold, ordinal=ordinal, name=left["name"],
                                    original_partial_differences=observed,
                                    equal=False))
    cold_rows = []
    for backend in ("native", "torch"):
        for ordinal in (7, 13):
            C.same(projected[(backend, "a", ordinal)], projected[(backend, "b", ordinal)],
                   "recorded original partial fields agree between cold sides")
            cold_rows.append(dict(backend=backend, ordinal=ordinal, equal=True))
    result = dict(scope="unchanged original project_snapshot/project_relation only",
        source_image_ancestry=ancestry,
        complete_original_case_pins=value["actual_cases"],
        projected_cases=[dict(backend=key[0], cold=key[1], ordinal=key[2], value=projected[key])
                         for key in sorted(projected)],
        cross_backend_pairs=comparisons, cold_pairs=cold_rows,
        original_project_case_called=False, original_project_operation_called=False,
        NativeEvidence_called=False, Owner_or_CAS_replay=False,
        complete_old_comparison_report_read=False, old_failure_reclassified=False,
        new_native_execution=False, new_Torch_execution=False,
        native_qualification=False)
    return C, complete, result

def source_rejections(value, inputs, state, plan, C, cases):
    rows = []
    body, old_body, B = state["body"], state["old_body"], state["B"]
    unit = next(row for row in state["records"] if row["name"] == "main_callforward_3908_v1_41")
    candidate_pin = decode(inputs.read(value["roles"]["derivation"]))["changed_unit"]["candidate"]
    wrong_pin = dict(candidate_pin, sha256="0" * 64)
    rows.append(expect_rejected("whole-file-identity-mismatch",
        lambda: read_whole(inputs.root, wrong_pin)))
    rows.append(expect_rejected("annotated-role-is-not-an-exact-physical-pin",
        lambda: inputs.read(dict(candidate_pin, role="not a physical pin"))))
    duplicate = body.replace(b"self_zero:u64 = const()", b"self_one:u64 = const()", 1)
    need(duplicate != body, "one duplicate-SSA negative fixture")
    rows.append(expect_rejected("original-structure-rejects-duplicate-SSA",
        lambda: state["structure"].check_function(FUNCTION_NAME, duplicate)))
    wrong_edge = body.replace(
        b"first_self_candidate(ss,snode,sseed,requires,operation,binding)",
        b"first_self_candidate(ss,snode,sseed,requires,operation)", 1)
    need(wrong_edge != body, "one original block-arity negative fixture")
    rows.append(expect_rejected("original-structure-rejects-block-arity",
        lambda: state["structure"].check_function(FUNCTION_NAME, wrong_edge)))
    wrong_call = body.replace(b"call(root_s,root_node)", b"call(root_s)", 1)
    need(wrong_call != body, "one call-ABI negative fixture")
    def bad_abi():
        modules = dict(state["modules"])
        modules["aggregate"] = B.parse_source(state["aggregate"].replace(body, wrong_call, 1))
        state["typed"].scoped_calls(modules)
    rows.append(expect_rejected("original-typed-call-checker-rejects-call-ABI", bad_abi))
    missing_call = unit["raw"].replace(
        b'{"function":"to_view_base_node"}', b'{"function":"self_seed_missing_provider"}', 1)
    need(missing_call != unit["raw"], "one unknown-callee negative fixture")
    rows.append(expect_rejected("original-parser-rejects-unresolved-provider",
        lambda: B.parse_source(missing_call, unit=True)))
    def missing_export():
        def mutate(manifest, bodies):
            path = "units/main_callforward_3908_v1_41.hepta"
            raw = bodies[path]
            line = re.search(rb"^exports\(([^)]*)\)\n", raw, re.M)
            need(line is not None, "whole original export line")
            exports = line[1].decode("ascii").split(",")
            need(exports.count(FUNCTION_NAME) == 1, "exact selected original export")
            exports.remove(FUNCTION_NAME)
            bodies[path] = raw[:line.start()] + ("exports(" + ",".join(exports) + ")\n").encode("ascii") + raw[line.end():]
            next(item for item in manifest["units"] if item["path"] == path)["sha256"] = identity(bodies[path])["sha256"]
        state["portable_check"](state["records"], state["aggregate"], mutate)
    rows.append(expect_rejected("original-portable-checker-rejects-missing-export", missing_export))
    self_case = next(row for row in plan["cases"] if row["name"] == "first-self-leaf")
    rows.append(expect_rejected("old-seed-route-cannot-satisfy-required-owned-copy",
        lambda: compare_route(route_one(old_body, self_case), self_case["expected"]["candidate"])))
    same_storage = next(row for row in plan["cases"] if row["name"] == "same-storage-different-seed-handle")
    wrong_identity = body.replace(b"compare.eq(identity_seed,identity_root)",
                                  b"compare.eq(identity_seed,identity_seed)", 1)
    need(wrong_identity != body, "one exact seed-identity negative fixture")
    rows.append(expect_rejected("different-handle-Storage-alias-must-keep-original-route",
        lambda: compare_route(route_one(wrong_identity, same_storage),
                              same_storage["expected"]["candidate"])))
    corrupt = copy.deepcopy(cases[("native", "a", 7)]["snapshots"][-1])
    corrupt["complete_original_metadata"]["storage_id"] += 1
    rows.append(expect_rejected("original-snapshot-projector-rejects-Storage-mirror-difference",
        lambda: C.project_snapshot(corrupt, "native", {})))
    need(len(rows) == 10 and len({row["name"] for row in rows}) == 10,
         "exact necessary source rejection population")
    return rows


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--input-path", required=True)
    parser.add_argument("--input-blob-sha", required=True)
    parser.add_argument("--input-bytes", type=int, required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "actual CPython 3.12 -I -S -B SOURCE execution")
    repository = args.repository.resolve(strict=True)
    need(Path.cwd().resolve() == repository and repository.is_dir(),
         "SOURCE cwd is the exact physical repository")
    need(args.input_path == PREFIX + "/complete-input.json", "one closed complete SOURCE input path")
    input_pin = exact_pin(dict(path=args.input_path, blob_sha=args.input_blob_sha,
                               bytes=args.input_bytes, sha256=args.input_sha256))
    out = args.output.absolute()
    need(not out.exists() and not out.is_symlink() and repository not in out.parents,
         "fresh derived SOURCE output outside repository")
    out.mkdir(parents=True, exist_ok=False)
    need(out.resolve() == out, "no symlink in derived SOURCE output path")
    output = Output(out)
    inputs = None
    report = dict(schema=SCHEMA, status="FAIL_SELF_SEED_STORAGE_SOURCE_ONLY",
        source_only=True, actual_CPython=True,
        actual_HIA_compiler=False, actual_native=False, actual_Torch=False,
        actual_Owner_replay=False, actual_CAS_replay=False,
        native_activation_permitted=False, native_qualification=False,
        old_failure_reclassified=False, complete_old_comparison_report_read=False,
        complete_retention_errors=[], error=None)
    primary = None
    try:
        value, inputs, input_fact, compiled = load_inputs(
            repository, input_pin, args.input_sha256)
        report["source_input"] = input_fact
        report["compiled_python"] = compiled
        expected = value["expected"]
        need(set(expected) == {"physical_files", "physical_bytes", "compiled_python",
                               "route_controls", "rejection_controls", "recorded_cases",
                               "partial_cross_pairs", "partial_cold_pairs", "aggregate_boundary_controls"}
             and expected["physical_files"] == len(value["files"])
             and expected["physical_bytes"] == sum(pin["bytes"] for pin in value["files"])
             and all(type(number) is int and number >= 0 for number in expected.values()),
             "exact typed complete SOURCE population")
        source = complete_sources(value, inputs, output)
        report["complete_source_checks"] = source["summary"]
        route_plan, routes = route_controls(inputs, value["roles"], source)
        output.save("route-controls.json", routes)
        C, cases, observations = recorded_observations(value, inputs)
        output.save("recorded-partial-projections.json", observations)
        rejections = source_rejections(value, inputs, source, route_plan, C, cases)
        output.save("rejection-controls.json", rejections)
        need(len(routes) == expected["route_controls"] == 16
             and len(rejections) == expected["rejection_controls"] == 10
             and len(cases) == expected["recorded_cases"] == 8
             and len(observations["cross_backend_pairs"]) == expected["partial_cross_pairs"] == 4
             and len(observations["cold_pairs"]) == expected["partial_cold_pairs"] == 4
             and len(source["aggregate_boundary_controls"]) == expected["aggregate_boundary_controls"] == 4,
             "complete closed SOURCE control and original partial-record population")
        proof = decode(inputs.read(value["roles"]["derivation"]))
        for row in proof["reference_sources"]:
            need(row["repository"] == "pytorch/pytorch"
                 and row["ref"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
                 and row["original_git_blob"] == row["pin"]["blob_sha"],
                 "fixed complete original PyTorch source provenance")
            inputs.read(exact_pin(row["pin"]))
        report["counts"] = dict(physical_files=len(value["files"]),
            physical_bytes=sum(pin["bytes"] for pin in value["files"]),
            compiled_python=len(compiled), complete_units=64,
            complete_defined_functions=4047, complete_core_functions=4019,
            route_controls=len(routes), rejection_controls=len(rejections),
            complete_recorded_case_files=len(cases), original_partial_cross_pairs=4,
            original_partial_cold_pairs=4, aggregate_boundary_controls=4)
        report["source_route_controls"] = [
            dict(name=row["name"], status=row["status"]) for row in routes]
        report["source_rejection_controls"] = [
            dict(name=row["name"], status=row["status"]) for row in rejections]
        report["aggregate_boundary_controls"] = source["aggregate_boundary_controls"]
        report["source_image_ancestry"] = observations["source_image_ancestry"]
        report["original_partial_comparisons"] = observations["cross_backend_pairs"]
        report["original_partial_cold_comparisons"] = observations["cold_pairs"]
        report["complete_fixed_inputs"] = inputs.finish()
        final_input, final_physical = read_whole(repository, input_pin)
        need(decode(final_input) == value
             and final_physical == input_fact["physical"],
             "entire fixed SOURCE input unchanged")
        report["all_complete_inputs_unchanged"] = True
        report["status"] = PASS
    except BaseException as error:
        primary = error
        report["error"] = error_record(error)
        if inputs is not None:
            report["complete_fixed_inputs_read_before_failure"] = [
                inputs.rows[path] for path in sorted(inputs.rows)]
        traceback.print_exception(error, file=sys.stderr)
    report["complete_derived_outputs"] = list(output.rows)
    report["complete_derived_output_bytes_before_report"] = output.total
    try:
        fact = output.save("source-report.json", report)
        print(json.dumps(dict(schema=SCHEMA, status=report["status"],
             report=fact, source_only=True, actual_native=False,
             actual_Torch=False, native_activation_permitted=False),
             sort_keys=True, allow_nan=False), flush=True)
    except BaseException as retention:
        report["complete_retention_errors"].append(error_record(retention))
        traceback.print_exception(retention, file=sys.stderr)
        if primary is None:
            primary = retention
    return 1 if primary is not None else 0

if __name__ == "__main__":
    raise SystemExit(main())
