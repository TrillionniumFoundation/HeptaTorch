#!/usr/bin/env python3
"""Prove the actual1009 preserve-marker path in the original resource domain.

Historical bytes are used only as the result of a checked conditional source
specialization. Every native child still executes the complete actual1009 ELF.
"""
import hashlib
import json
import lzma
from pathlib import Path
import re

SOURCE = "5bdff662d4e4b77d360f67c8e634d1c09430b42748c1a18924e31a21bb3acec7"
IMAGE = "5e8d7b44f4d7599c2c25ef60edde94ea4aec1042580a392be5e0c2ba132added"
CANONICAL = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
ALIAS = "scalar_previous_incoming_mark_preserve_targets"
ACTUAL_ALIAS = "32952891eb2aaeedade6261bf856d394b22e813361421d83ba7e997692a74840"
HISTORICAL_ALIAS = "c45e68298da075eb7d81533230b54e7f0b0340a007d5a35cbc57d0f05476d619"
WRAPPER = "incoming_mark_preserve_targets"
WRAPPER_SHA = "8c4c0237279b24a1ce676535fe8f81884b7951d15dc1df7760731f904ae55fa7"
OLD_PREDICATE = b"  v63:bool = compare.eq(v61,v62)\n"
ACTUAL_PREDICATE = (
    b"  elu_preserve_previous:bool = compare.eq(v61,v62)\n"
    b"  elu_preserve_graph:u64 = const() {\"value\":66}\n"
    b"  elu_preserve_selected:bool = compare.eq(v61,elu_preserve_graph)\n"
    b"  v63:bool = bool.or(elu_preserve_previous,elu_preserve_selected)\n"
)
OP_READ = (
    b"  v59:u64 = const() {\"value\":40}\n"
    b"  v60:u64 = int.add.wrap(v53,v59)\n"
    b"  v61:u64 = call(v49,v60) {\"function\":\"getw\"}\n"
    b"  v62:u64 = const() {\"value\":44}\n"
)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError("actual preserve-marker proof: " + message)


def dump(path, value):
    Path(path).write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")


def functions(raw):
    matches = list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n", raw, re.M | re.S))
    rows = {m[1].decode():m[0] for m in matches}
    need(len(rows) == len(matches), "unique complete HIA definitions")
    return rows


def specialize(actual, historical):
    need(sha(actual) == ACTUAL_ALIAS and sha(historical) == HISTORICAL_ALIAS,
         "both complete actual and canonical800 marker bodies")
    need(actual.count(OP_READ + ACTUAL_PREDICATE) == 1
         and historical.count(OP_READ + OLD_PREDICATE) == 1,
         "the predicate reads the descriptor graph operation at byte offset40")
    restored = actual.replace(ACTUAL_PREDICATE, OLD_PREDICATE, 1)
    need(restored == historical
         and restored.replace(OLD_PREDICATE, ACTUAL_PREDICATE, 1) == actual,
         "the entire actual marker differs only by the four pure predicate instructions")
    calls = lambda raw:re.findall(rb"call\([^\n]*", raw)
    need(calls(actual) == calls(historical),
         "all calls and their arguments, writes, allocation paths and order remain exact")
    return restored, dict(
        actual_function=ALIAS, actual_sha256=ACTUAL_ALIAS, historical_sha256=HISTORICAL_ALIAS,
        actual_predicate="graph_op == 44 or graph_op == 66",
        specialized_predicate="graph_op == 44",
        required_runtime_precondition="every scanned live descriptor has graph_op != 66",
        conditional_boolean_equivalence="for every unsigned64 op !=66, (op==44 or op==66) == (op==44)",
        graph_field_byte_offset=40, changed_instruction_classes=["compare.eq", "const", "bool.or"],
        changed_instructions_have_no_reads_writes_allocations_or_calls=True,
        complete_specialized_body_equals_canonical800=True,
        complete_actual_body_round_trip_exact=True, unchanged_call_arguments_and_order=True,
        historical_body_substituted_for_native_execution=False)


def validate_domain(facts, role, reachable=None):
    need(facts and role in ("backward", "r3"), "nonempty explicit actual allocation domain")
    nodes = [row["node"] for row in facts]
    need(len(nodes) == len(set(nodes)) and all(type(n) is int and n > 0 for n in nodes),
         "every observed descriptor is distinct")
    allowed = {0, 3} if role == "backward" else {0, 44}
    dtypes = {0, 3} if role == "backward" else {0}
    need(all(type(row["op"]) is int and row["op"] in allowed and row["dtype"] in dtypes
             for row in facts), "all actual scanned live descriptors exclude graph66")
    need(all(((row["op"] == 44) or (row["op"] == 66)) == (row["op"] == 44) for row in facts),
         "the actual predicate agrees at every scanned live descriptor")
    if reachable is not None:
        wanted = set(reachable)
        need(wanted and wanted <= set(nodes)
             and {row["node"] for row in facts if row["reachable"]} == wanted,
             "all original reachable nodes remain live")
    return dict(role=role, allowed_graph_ops=sorted(allowed), observed_graph_ops=sorted({x["op"] for x in facts}),
                graph66_absent=True, actual_predicate_results_unchanged=True,
                actual_live_descriptors=facts, actual_reachable_nodes=sorted(reachable or ()))


class MarkerProof:
    def __init__(self, adapter, admission):
        self.adapter = adapter
        self.directory = adapter.out / "actual-preserve-marker-source"
        self.directory.mkdir()
        self.checks = []
        raw = adapter.bind(adapter.build / "runtime.hepta", SOURCE)
        actual = functions(raw)
        need(actual == adapter.hia and len(actual) == 1009, "complete actual1009 function inventory")
        canonical, inverse = admission.restore_canonical(raw, adapter.bind)
        need(sha(canonical) == CANONICAL and inverse == adapter.actual_current_inverse,
             "complete physical actual1009-to-original800 source inverse")
        historical = functions(canonical)
        need(len(historical) == 800 and actual[WRAPPER] == historical[WRAPPER]
             and sha(actual[WRAPPER]) == WRAPPER_SHA, "the complete outer marker wrapper is unchanged")
        self.specialized, self.relation = specialize(actual[ALIAS], historical[ALIAS])
        self.actual = actual
        self.historical = historical
        domain = adapter.fusion_source_path_proof
        need(domain["source_sha256"] == SOURCE and domain["functions"] == 1009
             and domain["original_resource_requests_must_exclude_unary_opcode"] == 3
             and domain["historical_bodies_substituted_for_actual_bodies"] is False
             and domain["original_numeric_or_resource_assertions_modified"] is False,
             "the actual original7 command-domain proof remains a separately checked input")
        for name, data in (("actual-marker.hepta", actual[ALIAS]),
                           ("canonical800-marker.hepta", historical[ALIAS]),
                           ("conditional-specialization-proof-only.hepta", self.specialized),
                           ("actual-outer-wrapper.hepta", actual[WRAPPER])):
            (self.directory / name).write_bytes(data)
        self.proof = dict(schema="heptatorch.successor.resource7.actual-marker-specialization.v1",
            actual_source_sha256=SOURCE, actual_native_sha256=IMAGE, canonical_source_sha256=CANONICAL,
            actual_current_source_inverse=inverse, marker=self.relation,
            unchanged_outer_wrapper_sha256=WRAPPER_SHA,
            original_resource_command_domain=domain,
            original_recipe_commands_must_exclude_unary_opcode=3,
            native_execution_source_is_complete_actual1009=True,
            historical_specialization_is_source_proof_only=True,
            allocation_budgets_or_resource_assertions_changed=False)
        dump(self.directory / "source-proof.json", self.proof)

    def backward_obligation(self, parsed, name, pin):
        need(name in parsed and parsed[name] == self.actual[name],
             "the allocation obligation names the actual executed source body")
        if name == ALIAS:
            need(pin == HISTORICAL_ALIAS, "unchanged original backward obligation pin")
            specialized, relation = specialize(parsed[name], self.historical[name])
            need(sha(specialized) == pin, "entire original backward marker conditionally recovered")
            row = dict(name=name, actual_sha256=sha(parsed[name]), original_sha256=pin,
                       relation="complete conditional source specialization, under the original recipe domain",
                       conditional_source_proof=relation)
        else:
            need(sha(parsed[name]) == pin, "every other original backward allocation function is byte-identical")
            row = dict(name=name, actual_sha256=sha(parsed[name]), original_sha256=pin,
                       relation="byte-identical")
        self.adapter.obligations.append(row)

    def observed_domain(self, case, state, role, reachable=None):
        facts = []
        for node in range(1, state.next):
            words = state.node(node)
            if words[38]:
                facts.append(dict(node=node, op=words[5], dtype=words[72], epoch=words[21],
                    numel=words[1], reachable=node in set(reachable or ()), raw84Q=list(words)))
        result = validate_domain(facts, role, reachable)
        raw = bytes(state.raw)
        digest = sha(raw)
        target = self.directory / ("owner-" + digest + ".xz")
        if not target.exists():
            with target.open("xb") as stream:
                stream.write(lzma.compress(raw, preset=1))
        packed = target.read_bytes()
        need(lzma.decompress(packed) == raw, "complete actual physical owner capture")
        result.update(owner=dict(path=str(target), bytes=len(raw), sha256=digest,
            compressed_bytes=len(packed), compressed_sha256=sha(packed)),
            case_directory=str(case.out), state_next=state.next,
            predicate=self.relation, no_native_command_added=True,
            original_numeric_budget_unchanged=True)
        self.checks.append(result)
        dump(self.directory / ("actual-domain-%03d.json" % len(self.checks)), result)
        return result

    def backward_domain(self, case, state):
        return self.observed_domain(case, state, "backward")

    def backward_geometry(self, original, case, x, y, seed, count):
        state, proof = original(case, x, y, seed, count)
        self.backward_domain(case, state)
        return state, proof

    def r3_alias(self, parsed, alias, expected_alias, case, state, nodes):
        need(alias in parsed and parsed[alias] == self.actual[alias],
             "every R3 alias still names the actual native body")
        if alias != ALIAS:
            need(sha(parsed[alias]) == expected_alias, "unchanged complete original R3 alias")
            return parsed[alias], None
        need(expected_alias == HISTORICAL_ALIAS, "the original R3 historical alias pin remains unchanged")
        observed = self.observed_domain(case, state, "r3", nodes)
        specialized, relation = specialize(parsed[alias], self.historical[alias])
        return specialized, dict(**relation, actual_domain_check=len(self.checks),
            actual_owner_sha256=observed["owner"]["sha256"])

    def finish(self):
        summary = dict(**self.proof, actual_domain_checks=self.checks,
            actual_domain_check_count=len(self.checks),
            domain_check_roles={role:sum(x["role"] == role for x in self.checks) for role in ("backward", "r3")},
            source_only_when_actual_domain_check_count_is_zero=True,
            native_execution_or_resource_PASS_granted_by_source_proof=False)
        dump(self.directory / "complete-proof.json", summary)
        return summary
