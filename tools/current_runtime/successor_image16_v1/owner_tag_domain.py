"""Prove the actual2831 state-header wrapper retains the original tag checker.

This is a source-only producer/checker relation.  It neither assumes that the
family word is valid nor transfers native, Owner, or original35 qualification.
The additional family rejection remains part of the actual production body.
"""
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys

ACTUAL = "b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963"
CANONICAL = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
GUARD = "573f3c072748c244a7217ec8046f94af053c85dd3b582f2c03199ca6510006e6"
U64_MAX = (1 << 64) - 1
FUNCTION = re.compile(rb"^(fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]* entry\([A-Za-z_][A-Za-z_0-9]*\)\n.*?^end\n)", re.M | re.S)
WRAPPER = b'''fn state_header(v0:mutbuf) -> (u64) effects(read,write,trap) entry(start)
block start(v0:mutbuf)
  v1:u64 = call(v0) {"function":"ua2019_state_header"}
  v2:u64 = const() {"value":0}
  v3:bool = compare.eq(v1,v2)
  branch v3 size(v0) previous(v1)
block previous(v4:u64)
  ret(v4)
block size(v5:mutbuf)
  v6:usize = buffer.len(v5)
  v7:u64 = int.cast(v6) {"mode":"wrap"}
  v8:u64 = const() {"value":0}
  v9:bool = compare.eq(v7,v8)
  branch v9 empty() family(v5)
block empty()
  v10:u64 = const() {"value":0}
  ret(v10)
block family(v11:mutbuf)
  v12:u64 = const() {"value":4088}
  v13:u64 = call(v11,v12) {"function":"getw"}
  v14:u64 = const() {"value":0}
  v15:bool = compare.eq(v13,v14)
  v16:u64 = const() {"value":217}
  v17:bool = compare.eq(v13,v16)
  v18:u64 = const() {"value":220}
  v19:bool = compare.eq(v13,v18)
  v20:bool = bool.or(v17,v19)
  v21:bool = bool.or(v15,v20)
  v22:u64 = const() {"value":0}
  v23:u64 = const() {"value":7}
  v24:u64 = select(v21,v22,v23)
  ret(v24)
end
'''
LENGTH_BEFORE = b'  v6:usize = buffer.len(v5)\n  v7:u64 = int.cast(v6) {"mode":"wrap"}\n'
LENGTH_AFTER = b'  v7:u64 = call(v5) {"function":"owner_tag_buffer_length_u64"}\n'
UNCHANGED = ("init_state", "so_state_init", "so_state_header", "getw", "object_address", "so_data_base", "so_uget")
PURE_OPS = frozenset(("bit.or", "bit.and", "buffer.load", "call", "compare.lt", "compare.ge",
                      "const", "int.add.wrap", "int.cast", "int.mul.wrap", "int.shl.checked"))


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError("original35 owner tag relation: " + message)


def parse(raw, count):
    rows = [(name.decode(), body) for body, name in FUNCTION.findall(raw)]
    need(len(rows) == len(dict(rows)) == count, "complete unique function population")
    return dict(rows)


def identity(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def source_paths():
    return [Path(__file__).absolute(), Path(__file__).with_name("bounded_guard.py").absolute()]


def guard(bind):
    path = source_paths()[1]
    raw = bind(path, GUARD)
    need(sha(raw) == GUARD, "the complete unchanged shared guard interpreter")
    name = "original35_owner_tag_bounded_guard"
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def readonly_family_word(actual, canonical):
    pending, reached = ["getw"], {}
    while pending:
        name = pending.pop()
        if name in reached:
            continue
        need(name in actual and name in canonical and actual[name] == canonical[name],
             "complete unchanged read primitive and every callee")
        body = actual[name]
        for line in body.decode("ascii").splitlines()[1:-1]:
            need(re.fullmatch(r"block [A-Za-z_][A-Za-z_0-9]*\([^\n]*\)", line) is not None
                 or re.fullmatch(r"  [A-Za-z_][A-Za-z_0-9]*:[A-Za-z_][A-Za-z_0-9]* = [a-z0-9_.]+\([^\n]*\)(?: \{[^\n]*\})?", line) is not None
                 or re.fullmatch(r"  (?:ret\([^\n]*\)|jump [A-Za-z_][A-Za-z_0-9]*\([^\n]*\)|branch [A-Za-z_][A-Za-z_0-9]* [A-Za-z_][A-Za-z_0-9]*\([^\n]*\) [A-Za-z_][A-Za-z_0-9]*\([^\n]*\))", line) is not None,
                 "every read-closure body line is an explicit assignment, block or terminator")
        assignments = re.findall(rb"^  [A-Za-z_][A-Za-z_0-9]*:[A-Za-z_][A-Za-z_0-9]* = ([a-z0-9_.]+)\([^\n]*\n", body, re.M)
        need(len(assignments) == len(re.findall(rb"^  .* = ", body, re.M)), "all primitive assignments parsed")
        operations = set(x.decode() for x in assignments)
        need(operations <= PURE_OPS, "no store, allocation or unknown primitive in complete read closure")
        calls = re.findall(rb'"function":"([A-Za-z_][A-Za-z_0-9]*)"', body)
        need(sum(x == b"call" for x in assignments) == len(calls), "every call target explicitly accounted")
        pending.extend(x.decode() for x in calls)
        reached[name] = dict(**identity(body), calls=[x.decode() for x in calls], operations=sorted(operations))
    need(set(reached) == {"getw", "object_address", "so_data_base", "so_uget"}, "complete four-function family-word read closure")
    return reached


def wrapper_relation(actual, vm):
    body = actual["state_header"]
    need(body == WRAPPER, "entire admitted wrapper, including all return and failure branches")
    need(body.count(LENGTH_BEFORE) == 1 and LENGTH_AFTER not in body,
         "one complete buffer-length/cast read projection")
    projected = body.replace(LENGTH_BEFORE, LENGTH_AFTER, 1)
    need(projected.count(LENGTH_AFTER) == 1 and projected.replace(LENGTH_AFTER, LENGTH_BEFORE, 1) == body,
         "whole wrapper inverse after the explicit pure length projection")
    parsed_name, entry, blocks = vm.parse(projected)
    need(parsed_name == "state_header" and entry == "start"
         and set(blocks) == {"start", "previous", "size", "empty", "family"},
         "complete finite five-block wrapper control flow")
    family_partitions = ((0,0,0),(1,216,7),(217,217,0),(218,219,7),(220,220,0),(221,U64_MAX,7))
    need(family_partitions[0][0] == 0 and family_partitions[-1][1] == U64_MAX
         and all(family_partitions[i][1] + 1 == family_partitions[i+1][0]
                 for i in range(len(family_partitions)-1)), "disjoint exhaustive unsigned family partition")
    partitions = [(1,U64_MAX,0,U64_MAX,0,U64_MAX,"same-original-status"),
                  (0,0,0,0,0,U64_MAX,0)]
    partitions += [(0,0,1,U64_MAX,lo,hi,result) for lo,hi,result in family_partitions]
    leaves = []
    for old_lo,old_hi,len_lo,len_hi,family_lo,family_hi,expected in partitions:
        owner = vm.Symbol("identical-original-owner-buffer")
        original_status = vm.Symbol("original-checker-return", minimum=old_lo, maximum=old_hi)
        length = vm.Symbol("buffer-length-after-original-usize-to-u64-wrap", minimum=len_lo, maximum=len_hi)
        family = vm.Symbol("actual-family-word-u64", minimum=family_lo, maximum=family_hi)
        def old(args):
            need(args == (owner,), "unconditional original checker on the identical buffer")
            return original_status
        def read_length(args):
            need(args == (owner,), "length of the identical buffer after the original check")
            return length
        def read_family(args):
            need(args == (owner,4088), "the sole added read retains the exact actual family address")
            return family
        machine = vm.GuardVM({"state_header":projected}, readers={"owner_tag_buffer_length_u64":read_length,"getw":read_family},
                             delegates={"ua2019_state_header":old}, max_steps=64)
        result = machine.run("state_header", (owner,))
        expected_result = original_status if expected == "same-original-status" else expected
        need(type(result) is type(expected_result) and result == expected_result, "all symbolic returns equal the declared original/family outcome")
        calls = [row["function"] for row in machine.calls]
        expected_calls = ["ua2019_state_header"]
        if old_lo == old_hi == 0:
            expected_calls += ["owner_tag_buffer_length_u64"]
            if len_lo == 1:
                expected_calls += ["getw"]
        need(calls == expected_calls, "every complete path preserves original call order and all read effects")
        evidence = machine.evidence()
        leaves.append(dict(original_status=[old_lo,old_hi],buffer_length_u64=[len_lo,len_hi],family=[family_lo,family_hi],
                           expected_return=expected,domain_is_exhaustive_symbolic_partition=True,
                           interpreter_body_is_explicit_read_projection=True,evidence=evidence))
    need(len(leaves) == 8, "all nonzero/empty/six family domains executed")
    return dict(actual_wrapper=identity(body), projected_wrapper=identity(projected), whole_projection_inverse_exact=True,
                projection=dict(before=LENGTH_BEFORE.decode(),after=LENGTH_AFTER.decode(),
                    meaning="the unsigned result of the original buffer.len followed by wrap-to-u64; treated as an arbitrary u64, without assuming a physical or tagged address bound"),
                complete_symbolic_leaves=leaves, all_original_nonzero_errors_returned_identically=True,
                actual_zero_requires_original_zero=True, additional_family_rejection_preserved=True,
                allowed_nonempty_family_values=[0,217,220], invalid_family_return=7,
                original_checker_invoked_once_before_every_added_read=True,
                opaque_owner_address_restricted=False, family_value_assumed=False)


def prove(bodies, actual_raw, canonical_raw, bind):
    bind(Path(__file__).absolute())
    need(type(actual_raw) is bytes and type(canonical_raw) is bytes
         and sha(actual_raw) == ACTUAL and sha(canonical_raw) == CANONICAL,
         "complete fixed actual2831 and historical800 sources")
    actual, canonical = parse(actual_raw,2831), parse(canonical_raw,800)
    need(actual == bodies, "every observed function is the same complete actual source")
    unchanged = {}
    for name in UNCHANGED:
        need(actual[name] == canonical[name], "complete unchanged original body: " + name)
        unchanged[name] = identity(actual[name])
    retained = actual["ua2019_state_header"]
    before,after = b"fn ua2019_state_header(", b"fn state_header("
    need(retained.startswith(before) and retained.count(before) == 1, "unique retained function declaration")
    restored = retained.replace(before,after,1)
    need(restored == canonical["state_header"] and restored.replace(after,before,1) == retained,
         "complete original state checker including every body byte and rejection")
    read_closure = readonly_family_word(actual,canonical)
    relation = wrapper_relation(actual,guard(bind))
    result = dict(schema="heptatorch.original35.actual2831-owner-tag-relation.v1",
        status="PASS_COMPLETE_SOURCE_TAG_CHECKER_RELATION_ONLY", actual_source_sha256=ACTUAL,
        canonical_source_sha256=CANONICAL, actual_functions=2831,canonical_functions=800,
        unchanged_complete_bodies=unchanged,
        original_state_checker=dict(retained_name="ua2019_state_header",canonical_name="state_header",
             actual=identity(retained),canonical=identity(restored),whole_body_inverse_exact=True,
             forward_roundtrip_exact=True,rename_before=before.decode(),rename_after=after.decode()),
        actual_wrapper_relation=relation, complete_readonly_family_word_closure=read_closure,
        producer_checker_pairs=[["init_state","ua2019_state_header"],["so_state_init","so_state_header"]],
        original_source_tag_predicate_unchanged=True, all_original_checker_failures_retained=True,
        family_runtime_condition_qualified=False, numerical_qualification_transferred=False,
        native_execution_performed=False, original35_qualified=False)
    return json.loads(json.dumps(result,sort_keys=True))
