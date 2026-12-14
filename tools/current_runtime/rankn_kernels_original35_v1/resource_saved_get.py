#!/usr/bin/env python3
"""Prove the original resource Saved-slot domain on the actual1466 getter.

The old getter remains a complete renamed body. The only new branch selects
slot2 on graph20/84. The original slot2 refusal is guarded by its real raw
Owner and then executes every original refusal and rollback predicate.
"""
import ast
import hashlib
import json
import lzma
from pathlib import Path
import re
import struct

SOURCE = "d764c800fd50f693ae33e65999eb9603399e2245952535eda51eaca0240ed180"
IMAGE = "aecf086a4ea89c4fc0f256f60639f2b5bd610dc9bf37122f7fb0e6ecd58096c0"
CANONICAL = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
ORIGINAL_GETTER = "118874c77e0b6f71474b62421087ad6735fb8370ea5ce3f9b88a589a403053fc"
ORIGINAL_CALLER = "e0286f135cc1296bb11a8544fbe9ba8f25bd64002223cec40707c29b55b2a960"
RECIPE = "tests/wrapped_scalar_resource_review/portable07b/test_wrapped_scalar_resources.py"
RECIPE_SHA = "9925244a326107793255fe8ea2681797e8f7bf00adf6d1b03022a94c6f3a3e72"
REFUSAL = "    c.refusal('107_bad_slot',[(107,y,2)],7)\n"
OWNER_BASE = 139264
MASK = (1 << 64) - 1
GETTER = b'''fn binary_saved_get(v0:mutbuf,v1:u64,v2:u64) -> (u64) effects(read,write,trap) entry(b0)
block b0(v0:mutbuf,v1:u64,v2:u64)
  v3:u64 = call(v0,v1) {"function":"dptr"}
  v4:u64 = const() {"value":40}
  v5:u64 = int.add.wrap(v3,v4)
  v6:u64 = call(v0,v5) {"function":"getw"}
  v7:u64 = const() {"value":2}
  v8:bool = compare.eq(v2,v7)
  v9:u64 = const() {"value":20}
  v10:bool = compare.eq(v6,v9)
  v11:u64 = const() {"value":84}
  v12:bool = compare.eq(v6,v11)
  v13:bool = bool.or(v10,v12)
  v14:bool = bool.and(v8,v13)
  branch v14 result(v0,v1) previous(v0,v1,v2)
block result(v15:mutbuf,v16:u64)
  v17:u64 = call(v15,v16) {"function":"native_softmin_saved_result_get"}
  ret(v17)
block previous(v18:mutbuf,v19:u64,v20:u64)
  v21:u64 = call(v18,v19,v20) {"function":"softmin_output_previous_saved_get"}
  ret(v21)
end
'''


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(ok, message):
    if not ok:
        raise ValueError("original resource Saved getter: " + message)


def functions(raw):
    matches = list(re.finditer(rb"^fn ([A-Za-z0-9_]+)\([^\n]*\n[\s\S]*?^end\n", raw, re.M))
    result = {m[1].decode(): m[0] for m in matches}
    need(len(result) == len(matches), "unique complete function declarations")
    return result


def source_relation(actual, historical):
    need(actual["binary_saved_get"] == GETTER, "entire read-only selector and exact old delegation")
    alias = actual["softmin_output_previous_saved_get"]
    original = alias.replace(b"fn softmin_output_previous_saved_get(", b"fn binary_saved_get(", 1)
    need(original == historical["binary_saved_get"] and sha(original) == ORIGINAL_GETTER,
         "every original getter byte retained after one header-name inverse")
    caller = actual["binary_saved_command"]
    need(caller == historical["binary_saved_command"] and sha(caller) == ORIGINAL_CALLER,
         "unchanged complete caller validates the public handle before reading descriptor")
    callers = sorted(name for name, body in actual.items()
                     if b'{"function":"binary_saved_get"}' in body)
    need(callers == ["binary_saved_command"], "only the original public107 caller reaches this getter")
    closure, todo = set(), ["dptr", "getw"]
    while todo:
        name = todo.pop()
        if name in closure:
            continue
        need(name in actual and actual[name] == historical[name], "complete unchanged read closure: " + name)
        closure.add(name)
        todo.extend(target.decode() for target in re.findall(rb'\{"function":"([A-Za-z0-9_]+)"\}', actual[name]))
    need(closure == {"dptr","getw","object_address","so_uget","so_data_base"}, "entire five-body read closure")
    permitted = {"const","int.shr.checked","int.mul.wrap","int.add.wrap","compare.lt","compare.ge",
                 "int.cast","int.shl.checked","bit.or","bit.and","buffer.load","call"}
    operations = {op.decode() for name in closure
                  for op in re.findall(rb"^  [A-Za-z0-9_]+:[A-Za-z0-9_]+ = ([A-Za-z0-9_.]+)\(", actual[name], re.M)}
    need(operations <= permitted and "buffer.load" in operations, "added closure has only reads and pure integer operations")
    return dict(actual_getter_sha256=sha(GETTER), original_getter_sha256=sha(original),
        retained_alias_sha256=sha(alias), complete_header_inverse_exact=True,
        unchanged_complete_caller_sha256=sha(caller), all_actual_callers=callers,
        complete_read_only_closure_sha256={name:sha(actual[name]) for name in sorted(closure)},
        complete_read_only_instruction_set=sorted(operations),
        selector=dict(slot_equals=2, graph_ops=[20,84], added_effects_before_old_body=["dptr","getw"]),
        all_other_slots_delegate_with_all_arguments_unchanged=True,
        slot2_original_resource_control_requires_actual_graph3=True,
        source_proof_only=True, native_executed=False, numerical_or_resource_PASS_granted=False)


def verify_source(source, canonical):
    need(sha(source) == SOURCE and sha(canonical) == CANONICAL, "complete actual and original source")
    actual, historical = functions(source), functions(canonical)
    need(len(actual) == 1466 and len(historical) == 800, "complete function populations")
    return source_relation(actual, historical)


def recipe_scope(raw):
    need(sha(raw) == RECIPE_SHA and raw.count(REFUSAL.encode()) == 1, "entire original resource recipe")
    slots, direct = [], []
    for node in ast.walk(ast.parse(raw)):
        if isinstance(node, ast.Tuple) and node.elts and isinstance(node.elts[0], ast.Constant) and node.elts[0].value == 107:
            need(len(node.elts) >= 3 and isinstance(node.elts[2], ast.Constant)
                 and type(node.elts[2].value) is int, "literal original107 slot at every tuple call site")
            slots.append(node.elts[2].value)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "one":
            if len(node.args) >= 2 and isinstance(node.args[1], ast.Constant) and node.args[1].value == 107:
                need(len(node.args) == 4 and isinstance(node.args[3], ast.Constant)
                     and node.args[3].value == 1, "direct original107 always requests slot1")
                direct.append(node.lineno)
    need(sorted(slots) == [1,1,1,2] and len(direct) == 1, "all five original107 source sites")
    return dict(recipe_sha256=sha(raw), tuple_slots=sorted(slots), direct_slot1_sites=len(direct),
        only_slot2_label="107_bad_slot", original_slot2_expected_status=7,
        all_original_recipe_bytes_bound=True, original_numeric_predicates_unchanged=True)


def physical_slot2(state, target):
    raw = bytes(state.raw)
    need(raw[64:72] == b"HTSINT02" and raw[OWNER_BASE:OWNER_BASE+8] == b"HTOSIN02",
         "actual complete state and Owner tags")
    def q(at):
        need(type(at) is int and 0 <= at <= len(raw)-8, "bounded complete raw u64")
        return struct.unpack_from("<Q", raw, at)[0]
    slots, pool = q(OWNER_BASE+16), q(OWNER_BASE+24)
    data = OWNER_BASE + 144 + 552*slots
    need(slots > 0 and len(raw) == data+pool
         and (slots,pool,data) == (state.slots,state.pool,state.data), "same complete Owner extent")
    need(type(target) is int and 0 < target <= MASK and (target >> 24)&255 == 1, "original public Tensor")
    slot = target & 0xffffff
    need(1 <= slot <= slots, "bounded Tensor table slot")
    row_at = OWNER_BASE + 128 + (slot-1)*64
    row = struct.unpack_from("<8Q", raw, row_at)
    node, next_id = row[6], q(8)
    need(row[0] == target >> 32 and row[1] == 1 and 1 <= node < next_id <= 65536,
         "actual live generation and bounded descriptor")
    page = q(4096+8*(node>>8))
    need(page >> 63 == 1, "actual tagged descriptor page")
    base = data + (page & ((1<<63)-1))
    at = base + (node&255)*672
    need(data <= base and base+256*672 <= len(raw) and at+672 <= len(raw), "complete84Q descriptor")
    words = struct.unpack_from("<84Q", raw, at)
    need(words == tuple(state.node(node)) and state.tensor_node(target) == (node,words),
         "raw descriptor and Tensor row agree with unchanged original decoder")
    need(words[24] == target and words[38] == 1 and words[0] == 1 and words[1] == 4
         and words[4] == 1 and words[5] == 3 and words[72] == 0,
         "actual original requiring F32 four-element Mul root excludes graph20/84")
    need(bytes(state.raw) == raw, "one unchanged physical snapshot")
    return raw, dict(target=target, node=node, slot=2, graph_op=words[5], raw84Q=list(words),
        tensor_row=list(row), tensor_row_byte_offset=row_at, descriptor_byte_offset=at,
        owner_bytes=len(raw), owner_sha256=sha(raw), added_branch_taken=False,
        all_original_request_arguments_and_expected_status_unchanged=True)


class SavedGetProof:
    def __init__(self, adapter, admission):
        self.adapter = adapter
        self.directory = adapter.out / "actual-original-saved-get-source"
        self.directory.mkdir()
        self.checks = []
        source = adapter.bind(adapter.build / "runtime.hepta", SOURCE)
        adapter.bind(adapter.build / "heptatorch", IMAGE)
        canonical, inverse = admission.restore_canonical(source, adapter.bind)
        need(inverse == adapter.actual_current_inverse, "same complete actual-to-original source inverse")
        self.source = verify_source(source, canonical)
        self.recipe = recipe_scope(adapter.bind(adapter.repo / RECIPE, RECIPE_SHA))

    def obligation(self, parsed, name, pin):
        need(name == "binary_saved_get" and parsed == self.adapter.hia and pin == ORIGINAL_GETTER,
             "exact original resource obligation against actual full source")
        need(sha(parsed[name]) == self.source["actual_getter_sha256"], "actual executed complete getter")
        return dict(name=name, actual_sha256=sha(parsed[name]), original_sha256=pin,
            relation="complete old body after read-only slot/graph selector",
            complete_source_relation=self.source, exact_original_recipe=self.recipe,
            original_slot2_refusal_requires_physical_graph3=True)

    def refusal(self, case, label, commands, code):
        need(label == "107_bad_slot" and code == 7 and isinstance(commands,list)
             and len(commands) == 1 and isinstance(commands[0],tuple) and len(commands[0]) == 3
             and commands[0][0] == 107 and commands[0][2] == 2,
             "only the exact unchanged original slot2 refusal")
        raw, observed = physical_slot2(case.state(), commands[0][1])
        target = self.directory / ("owner-" + sha(raw) + ".xz")
        if not target.exists():
            with target.open("xb") as stream:
                stream.write(lzma.compress(raw,preset=1))
        packed = target.read_bytes()
        need(lzma.decompress(packed) == raw, "complete lossless physical Owner custody")
        result = case.refusal(label, commands, code)
        need(bytes(case.state().raw) == raw, "original refusal still preserves every Owner byte")
        observed.update(label=label, expected_status=code, original_refusal_completed=True,
            entire_owner_rollback=True, case_directory=str(case.out),
            owner=dict(path=str(target), bytes=len(raw), sha256=sha(raw),
                       compressed_bytes=len(packed), compressed_sha256=sha(packed)))
        self.checks.append(observed)
        return result

    def finish(self):
        report = dict(schema="heptatorch.original-resource.saved-get-domain.v1",
            source_sha256=SOURCE, source_relation=self.source, original_recipe=self.recipe,
            actual_physical_slot2_checks=self.checks, actual_physical_slot2_check_count=len(self.checks),
            original_numeric_expectations_modified=False, original_resource_thresholds_modified=False,
            original_owner_equations_modified=False, native_or_resource_PASS_granted_by_source_proof=False)
        path = self.directory / "proof.json"
        with path.open("x") as stream:
            stream.write(json.dumps(report,sort_keys=True,indent=2)+"\n")
        return report

