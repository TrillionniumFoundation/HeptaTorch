"""Complete unsigned input partitions for the low-rank integer argument fix.

This module proves the wrapper's ordered boundary-call contract. Descriptor
admission and prior argument handlers remain effectful opaque calls. It never
replaces the full argument compatibility proof, memory-domain proof or native
kernel tests. Source bytes and all pure reader bodies are bound independently.
"""
import hashlib
from pathlib import Path
import re

ROOT = "ranknmm_restore_v1_previous_argument"
U64 = (1 << 64) - 1

def need(value, message):
    if not value:
        raise ValueError("int64 argument complete boundary: " + message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def calls(body):
    return set(x.decode() for x in re.findall(rb'\{"function":"([A-Za-z_][A-Za-z0-9_]*)"\}', body))

def readonly_closure(actual, previous, expected):
    pending, seen = ["dptr", "getw", "tensor_dtype"], set()
    while pending:
        name = pending.pop()
        if name in seen:
            continue
        need(name in actual and name in previous, "complete original reader callee")
        need(actual[name] == previous[name] and pin(actual[name]) == expected[name],
             "whole unchanged rank-reader body " + name)
        seen.add(name)
        pending.extend(calls(actual[name]) - seen)
    need(seen == set(expected) and len(seen) == 6, "complete six-function reader closure")
    allowed = {"const", "call", "int.add.wrap", "int.mul.wrap", "int.shr.checked",
               "int.shl.checked", "int.cast", "bit.and", "bit.or", "buffer.load",
               "compare.eq", "compare.ne", "compare.lt", "compare.le", "compare.gt", "compare.ge"}
    rows = []
    for name in sorted(seen):
        operations = set(x.decode() for x in re.findall(rb"^  [^\n]* = ([A-Za-z0-9_.]+)\(", actual[name], re.M))
        need(operations <= allowed, "complete explicitly admitted read-only operations " + name)
        need("terror" not in calls(actual[name]) and "alloc" not in calls(actual[name]),
             "rank readers have no error-write or allocation delegate")
        rows.append(dict(name=name, identity=pin(actual[name]), operations=sorted(operations),
                         calls=sorted(calls(actual[name]))))
    return rows

def prove(actual, previous, partition, reader_pins):
    need(ROOT in actual and ROOT in previous, "complete actual and old wrapper")
    reader_rows = readonly_closure(actual, previous, reader_pins)
    g = partition.load_guard(Path(partition.__file__).with_name("bounded_guard.py"))
    S, H = g.Symbol("same-state"), g.Symbol("same-raw-handle")
    N = g.Symbol("successful-resolved-node", minimum=1, maximum=U64)
    D = g.Symbol("resolved-descriptor-address")
    TOKEN = g.Symbol("complete-previous-handler-result")
    VALID = g.Symbol("complete-effectful-descriptor-return")
    cells = []
    def span(name, lo, hi):
        return g.Symbol(name, minimum=lo, maximum=hi)
    for lo, hi in ((0, 31), (33, U64)):
        cells.append(dict(name="other-opcode-%s-%s" % (lo, hi), opcode=span("opcode",lo,hi),
                          position=span("position",0,U64), lookup=N,
                          dtype=span("dtype",0,U64), rank=span("rank",0,U64), kind="bypass"))
    for lo, hi in ((0,0), (3,U64)):
        cells.append(dict(name="matmul-other-position-%s-%s" % (lo,hi), opcode=32,
                          position=span("position",lo,hi), lookup=N,
                          dtype=span("dtype",0,U64), rank=span("rank",0,U64), kind="bypass"))
    for position in (1,2):
        cells.append(dict(name="matmul-position-%d-failed-lookup" % position,opcode=32,
                          position=position,lookup=0,dtype=span("dtype",0,U64),
                          rank=span("rank",0,U64),kind="failed"))
        for lo,hi in ((0,1),(3,U64)):
            cells.append(dict(name="matmul-position-%d-other-dtype-%d-%d" % (position,lo,hi),
                              opcode=32,position=position,lookup=N,dtype=span("dtype",lo,hi),
                              rank=span("rank",0,U64),kind="other-dtype"))
        for lo,hi,kind in ((0,4,"low"),(5,U64,"high")):
            cells.append(dict(name="matmul-position-%d-dtype2-rank-%d-%d" % (position,lo,hi),
                              opcode=32,position=position,lookup=N,dtype=2,
                              rank=span("rank",lo,hi),kind=kind))
    need(len(cells) == 14, "complete disjoint unsigned selector partition")
    proofs = []
    effect_names = {"rankn_previous_public_node", "rankn_descriptor_valid",
                    "int64mm_v1_previous_argument", "terror"}
    def effects(vm):
        return [row for row in vm.calls if row["function"] in effect_names]
    for cell in cells:
        OP, POS, DT, RANK, LOOK = (cell[k] for k in ("opcode","position","dtype","rank","lookup"))
        def lookup(args):
            need(args == (S,H), "unchanged exact lookup arguments")
            return LOOK
        def dtype(args):
            need(args == (S,N), "same successful node dtype read")
            return DT
        def descriptor_address(args):
            need(args == (S,N), "same successful node rank address")
            return D
        def read_rank(args):
            need(args == (S,D), "only the exact original rank word is read")
            return RANK
        def prior(args):
            need(args == (S,OP,POS,H), "entire original arguments reach unchanged previous handler")
            return TOKEN
        def validate(args):
            need(args == (S,N), "complete existing effectful descriptor call unchanged")
            return VALID
        def error(args):
            need(args == (S,9), "only original descriptor error9")
            return 0
        def make_vm(bodies=actual):
            return g.GuardVM(bodies, readers={"tensor_dtype":dtype,"dptr":descriptor_address,"getw":read_rank},
                             delegates={"rankn_previous_public_node":lookup,
                                        "rankn_descriptor_valid":validate,
                                        "int64mm_v1_previous_argument":prior,"terror":error},
                             max_steps=256)
        def check(value, vm):
            kind = cell["kind"]
            expected = []
            if kind != "bypass":
                expected.append(dict(function="rankn_previous_public_node",arguments=(S,H)))
            if kind in ("bypass","other-dtype","low"):
                expected.append(dict(function="int64mm_v1_previous_argument",arguments=(S,OP,POS,H)))
                need(value == TOKEN, "complete previous handler result is returned")
            elif kind == "failed":
                need(value == 0, "failed initial lookup returns0 with no further effect")
            else:
                expected.append(dict(function="rankn_descriptor_valid",arguments=(S,N)))
                if g.compare("eq",VALID,1):
                    need(value == N, "successful high-rank admission returns the same node")
                else:
                    expected.append(dict(function="terror",arguments=(S,9)))
                    need(value == 0, "failed high-rank admission preserves original error9 result")
            need(effects(vm) == expected, "exact ordered effectful boundary calls for " + kind)
            reads = [x["function"] for x in vm.calls if x["function"] not in effect_names]
            need(reads == ([] if kind in ("bypass","failed") else
                           ["tensor_dtype"] if kind=="other-dtype" else
                           ["tensor_dtype","dptr","getw"]), "only declared original metadata reads")
            proof = dict(contract=kind, ordered_effects=effects(vm),
                         previous_handler_is_effectful_opaque=True,
                         descriptor_result_preserves_all_u64_values=True)
            if kind != "low":
                old_vm = make_vm(previous)
                old_value = old_vm.run(ROOT,(S,OP,POS,H))
                need(old_value == value and effects(old_vm) == effects(vm),
                     "old/new entire wrapper ordered-effect and result equivalence")
                proof["complete_old_wrapper_replay"] = old_vm.evidence()
                proof["same_old_result_and_effect_order"] = True
            else:
                proof["intended_change"] = "full original previous-handler delegation replaces premature descriptor admission"
                proof["descriptor_not_evaluated_in_argument_wrapper"] = True
            return proof
        result = partition.complete(g,make_vm,ROOT,(S,OP,POS,H),check,
                                    maximum_leaves=64,maximum_attempts=255)
        proofs.append(dict(name=cell["name"],domain=partition.serial(cell,g),partition=result))
    return dict(schema="heptatorch.int64-lowrank-complete-u64-boundary.r150.v1",
                status="PASS_COMPLETE_UNSIGNED_WRAPPER_BOUNDARY_CONTRACT",
                actual=pin(actual[ROOT]),previous=pin(previous[ROOT]),cases=len(proofs),
                leaves=sum(p["partition"]["leaf_count"] for p in proofs),complete_cases=proofs,
                unsigned_opcode_position_dtype_rank_domains_exhausted=True,
                zero_and_all_nonzero_lookup_return_values=True,
                effectful_descriptor_returns_full_unsigned_range=True,
                effectful_previous_result_full_unsigned_range=True,
                every_non_lowrank_path_replayed_against_whole_original=True,
                unchanged_complete_rank_readers=reader_rows,
                unfinished_branches=0,discarded_branches=0,
                domain_premise="Resolved descriptor and original metadata reads must belong to the independently admitted original memory domain. Shared successful lookup/Owner observations are bound by the complete argument-domain proof; this wrapper proof does not invent them.",
                native_executed=False,Torch_executed=False,
                full_argument_domain_qualification=False)
