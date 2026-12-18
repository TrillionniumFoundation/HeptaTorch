"""Complete original binary source-domain proof through actual HIA wrappers.

No tensor kernel executes here. Original numeric, error, resource and Owner
tests remain required on the same independently built native image.
"""
import hashlib
import itertools
import json
from pathlib import Path
import re
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
SOURCE = "97bb8f85f8a969287740d79619f76ae28a9ddccd8d38ecb53111063a59b5585c"
CANONICAL = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
BASIS = "75cffaf9d44a16b22e582a5141d74d86f995f5c4dd3d48cc77d3298bb5d834f9"
GUARD = "573f3c072748c244a7217ec8046f94af053c85dd3b582f2c03199ca6510006e6"
U64_MAX = (1 << 64) - 1
RETAINED = "halfscalar2975_previous_binary"
WRAPPERS = ("binary", "f64binaryad_previous_binary", "f64inplacead_previous_binary", RETAINED)

def need(ok, message):
    if not ok:
        raise ValueError("actual3485 binary domain: " + message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def identity(raw):
    return dict(bytes=len(raw), sha256=sha(raw))

def functions(raw):
    rows = list(re.finditer(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n', raw, re.M|re.S))
    result = {m[1].decode():m[0] for m in rows}
    need(rows and len(rows) == len(result), "all complete unique function bodies")
    return result

def rename(raw, current, previous):
    a, b = ("fn "+current+"(").encode(), ("fn "+previous+"(").encode()
    need(raw.startswith(a) and raw.count(a) == 1, "one complete alias declaration")
    changed = b + raw[len(a):]
    need(a + changed[len(b):] == raw, "whole alias header inverse")
    return changed

def helper(name, digest, module_name):
    path = HERE/name
    raw = path.read_bytes()
    need(sha(raw) == digest, "entire frozen original helper: "+name)
    module = types.ModuleType(module_name)
    module.__file__ = str(path)
    sys.modules[module_name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(path.read_bytes() == raw, "original helper unchanged through import")
    return module

def readonly_closure(actual, old, basis, guard):
    allowed = {"const", "int.add.wrap", "int.sub.wrap", "int.mul.wrap",
        "int.shl.checked", "int.shr.checked", "int.cast", "bit.and", "bit.or",
        "compare.eq", "compare.ne", "compare.lt", "compare.le", "compare.gt",
        "compare.ge", "bool.and", "bool.or", "select", "buffer.load", "buffer.len"}
    pending = ["getw", "dptr", "tensor_dtype"]
    checked = {}
    while pending:
        name = pending.pop()
        if name in checked:
            continue
        need(name in old and actual[name] == old[name], "entire unchanged read primitive: "+name)
        declared, entry, blocks = guard.parse(actual[name])
        need(declared == name, "actual read primitive name")
        calls, operations = set(), set()
        for label, (params, lines) in blocks.items():
            for position, line in enumerate(lines):
                edge = guard.EDGE.fullmatch(line)
                ret = re.fullmatch(r'  ret\(([A-Za-z_][A-Za-z0-9_]*)\)\n', line)
                if edge or ret:
                    need(position == len(lines)-1, "one read primitive terminator")
                    continue
                _, _, op, _, extra = basis.instruction(line)
                operations.add(op)
                if op == "call":
                    need(set(extra) == {"function"}, "explicit read closure target")
                    calls.add(extra["function"])
                    pending.append(extra["function"])
                else:
                    need(op in allowed, "no unreviewed write/allocation in read closure: "+name+"/"+op)
        checked[name] = dict(actual=identity(actual[name]), complete_calls=sorted(calls),
            complete_operations=sorted(operations), whole_canonical_body_equal=True)
    return checked

def control_flow(body, basis, guard):
    name, first, parsed = guard.parse(body)
    result = {}
    for label, (params, lines) in parsed.items():
        instructions = [basis.instruction(line) for line in lines[:-1]]
        edge = guard.EDGE.fullmatch(lines[-1])
        ret = re.fullmatch(r'  ret\(([A-Za-z_][A-Za-z0-9_]*)\)\n', lines[-1])
        need(edge or ret, "complete control-flow terminator")
        successors = [] if ret else ([edge[1]] if edge[1] else [edge[4],edge[6]])
        need(all(target in parsed for target in successors), "every control-flow target exists")
        result[label] = dict(instructions=instructions, successors=successors,
            returned=None if ret is None else ret[1])
    return name, first, result

def original_validity_contract(actual, old, basis, guard, reads):
    need(rename(actual["rankn_previous_valid"], "rankn_previous_valid", "valid") == old["valid"],
        "entire original valid alias")
    need(actual["terror"] == old["terror"], "entire original error writer")
    _, _, errors = control_flow(actual["terror"], basis, guard)
    need(set(errors) == {"b0","b1","b3"}, "entire original error writer block set")
    error_returns = []
    for label, row in errors.items():
        if row["returned"] is not None:
            definitions = {i[0]:i for i in row["instructions"]}
            inst = definitions.get(row["returned"])
            need(inst and inst[1:] == ("u64","const",[],{"value":0}),
                "every original error writer exit returns literal zero")
            error_returns.append(label)
    need(error_returns == ["b3"], "one complete original error exit")
    _, entry, rows = control_flow(actual["rankn_previous_valid"], basis, guard)
    need(entry == "b0" and set(rows) == {"b0","b1","b2","b3","b4","b5","b6","b7","b8"},
        "complete original validity decision tree")
    exits = {}
    for label, row in rows.items():
        if row["returned"] is None:
            continue
        definitions = {i[0]:i for i in row["instructions"]}
        inst = definitions.get(row["returned"])
        need(inst is not None, "validity return has a complete local definition")
        if inst[2] == "const":
            need(inst[1] == "u64" and inst[3] == [] and inst[4].get("value") in (0,1),
                "only original zero/one validity result")
            exits[label] = inst[4]["value"]
        else:
            need(inst[2] == "call" and inst[4] == {"function":"terror"}, "only the original zero-return error")
            exits[label] = 0
    need(exits == {"b1":0,"b5":0,"b7":0,"b8":1}, "all validity return alternatives")
    ancestors = {"b8"}
    while True:
        more = ancestors | {label for label,row in rows.items() if set(row["successors"]) & ancestors}
        if more == ancestors:
            break
        ancestors = more
    need(ancestors == {"b0","b2","b3","b4","b6","b8"}, "all paths that can reach successful validity")
    successful_calls = set()
    for label in ancestors:
        for _, _, op, _, extra in rows[label]["instructions"]:
            if op == "call":
                need(extra["function"] in reads, "every call on a successful validity path is read-only")
                successful_calls.add(extra["function"])
            else:
                need(op in ("const","compare.ne","compare.eq","compare.ge","int.add.wrap"),
                    "successful validity path contains only complete original pure guards")
    state, node = guard.Symbol("valid-state"), guard.Symbol("valid-node")
    pointer = guard.Symbol("valid-descriptor-pointer")
    witnesses = []
    for prior in (0,1):
        def original(args):
            need(args == (state,node), "unchanged original valid arguments")
            return prior
        def dptr(args):
            need(prior == 1 and args == (state,node), "descriptor read follows original validity success")
            return pointer
        def getw(args):
            need(prior == 1 and args == (state,pointer), "only the successful original node rank")
            return guard.Symbol("old-rank",minimum=0,maximum=4)
        vm = guard.GuardVM(actual, readers={"dptr":dptr,"getw":getw},
            delegates={"rankn_previous_valid":original}, max_steps=128)
        result = vm.run("valid",(state,node))
        need(result == prior and sum(c["function"]=="rankn_previous_valid" for c in vm.calls)==1,
            "actual valid preserves the entire original zero/one result at rank0..4")
        witnesses.append(dict(original_result=prior, actual=vm.evidence()))
    return dict(actual_original_alias=identity(actual["rankn_previous_valid"]),
        actual_valid=identity(actual["valid"]), original_valid=identity(old["valid"]),
        actual_error_writer=identity(actual["terror"]), complete_return_values=exits,
        all_success_ancestors=sorted(ancestors), success_calls=sorted(successful_calls),
        successful_original_validity_cannot_write=True, success_requires_original_status_zero=True,
        repeated_successful_calls_on_unchanged_state_are_readonly=True,
        first_failed_validity_retains_the_original_error_effects=True,
        actual_lowrank_paths=witnesses, original_rank_interval=[0,4])

def prove_bodies(actual, old, basis, guard):
    reads = readonly_closure(actual, old, basis, guard)
    valid = original_validity_contract(actual, old, basis, guard, reads)
    alias = rename(actual[RETAINED], RETAINED, "binary")
    retained_map = dict(actual)
    retained_map["binary"] = alias
    retained_proof = basis.resource_binary_path(retained_map, old)
    retained = dict(actual_retained_name=RETAINED, actual=identity(actual[RETAINED]),
        normalized_header_only=identity(alias), complete_header_forward_inverse=True,
        source_predicate=retained_proof, normalized_alias_is_not_actual_root=True)
    for name in WRAPPERS:
        guard.parse(actual[name])
    state = guard.Symbol("binary-state")
    left, right = guard.Symbol("left-node"), guard.Symbol("right-node")
    lp, rp = guard.Symbol("left-descriptor"), guard.Symbol("right-descriptor")
    result = guard.Symbol("original-binary-result")
    facts = []
    def one_case(operation, ld, rd, lf, rf, failure):
        args = (state,operation,left,right)
        candidates = []
        for label,bodies,root,inline in (
            ("actual",actual,"binary",WRAPPERS),
            ("canonical",old,"binary",("binary",))):
            validity_calls = []
            delegated = []
            def is_valid(operands):
                need(operands in ((state,left),(state,right)), "actual unchanged validity node")
                validity_calls.append(operands)
                if failure == "left" and operands[1] == left:
                    return 0
                if failure == "right" and operands[1] == right:
                    return 0
                return 1
            def dptr(operands):
                need(failure is None and operands in ((state,left),(state,right)),
                    "only successfully validated original descriptors")
                return lp if operands[1] == left else rp
            def getw(operands):
                allowed = {(state,guard.add(lp,576)):ld, (state,guard.add(rp,576)):rd,
                    (state,guard.add(lp,32)):lf,(state,guard.add(rp,32)):rf}
                need(failure is None and operands in allowed,
                    "all additional reads are only the exact original dtype/requires-grad fields")
                return allowed[operands]
            def dtype(operands):
                need(failure is None and operands in ((state,left),(state,right)),
                    "only exact original dtype arguments")
                return ld if operands[1] == left else rd
            def original(operands):
                need(failure is None and operands == args,
                    "all four original arithmetic arguments and their order")
                delegated.append(operands)
                return result
            vm = guard.GuardVM(bodies,
                readers={"dptr":dptr,"getw":getw,"tensor_dtype":dtype},
                delegates={"valid":is_valid,"public_f64_binary":original},
                inline=inline,max_steps=1024)
            returned = vm.run(root,args)
            if failure:
                wanted = [(state,left)] if failure=="left" else [(state,left),(state,right)]
                need(returned == 0 and validity_calls == wanted and not delegated,
                    "first failed validity has exactly the old calls, error effects and zero result")
                need(all(c["function"]=="valid" for c in vm.calls),
                    "no added field reads or error/allocation calls on any failed validity path")
            else:
                count = 4 if label=="actual" else 1
                need(validity_calls == [(state,left),(state,right)]*count,
                    "complete original validity prefix followed only by redundant successful reads")
                need(returned == result and delegated == [args],
                    "exactly one complete original arithmetic call and unchanged opaque result")
                need(vm.calls[-1]["function"]=="public_f64_binary",
                    "original computation is the final call with no later validity/read/write")
            candidates.append(dict(label=label,actual=vm.evidence(),
                validity_calls=len(validity_calls), original_computations=len(delegated)))
        return dict(operation=operation if type(operation) is int else [operation.minimum,operation.maximum],left_dtype=ld,right_dtype=rd,
            left_requires_grad_class=0 if lf==0 else 1 if lf==1 else [2,U64_MAX],
            right_requires_grad_class=0 if rf==0 else 1 if rf==1 else [2,U64_MAX],
            first_failed_validity=failure, paths=candidates)
    for failure in ("left","right"):
        facts.append(one_case(guard.Symbol("all-original-operations",minimum=1,maximum=4),0,0,0,0,failure))
    for operation, ld, rd, lfclass, rfclass in itertools.product(range(1,5),range(4),range(4),range(3),range(3)):
        lf = lfclass if lfclass<2 else guard.Symbol("left-requires-not01",minimum=2)
        rf = rfclass if rfclass<2 else guard.Symbol("right-requires-not01",minimum=2)
        facts.append(one_case(operation,ld,rd,lf,rf,None))
    need(len(facts)==578, "complete 576 successful cells plus two first-failure paths")
    return dict(schema="heptatorch.f64-factory3485.original-binary-domain.v1",
        status="PASS_CONDITIONAL_ORIGINAL_BINARY_SOURCE_DOMAIN_ONLY",
        actual_root=identity(actual["binary"]),
        actual_complete_wrappers={name:identity(actual[name]) for name in WRAPPERS},
        retained_body_inverse=retained, complete_unchanged_read_closure=reads,
        original_validity_contract=valid, cells=facts, complete_cells=len(facts),
        original_operations=[1,2,3,4], original_left_and_right_dtypes=[0,1,2,3],
        requires_grad_complete_partitions=[[0,0],[1,1],[2,U64_MAX]],
        original_rank_interval=[0,4], successful_fields_require_original_live_Owner=True,
        native_executed=False,Torch_executed=False, full_original35_qualified=False,
        numerical_resource_and_Owner_execution_still_required=True,
        new_f64_and_half_arithmetic_domains_not_qualified_here=True)

def prove(source,canonical):
    need(sha(source)==SOURCE and sha(canonical)==CANONICAL,"both complete pinned source images")
    actual, old = functions(source), functions(canonical)
    need(len(actual)==3485 and len(old)==800,"all actual and original functions")
    basis = helper("command_routes_basis.py",BASIS,"_factory3485_binary_basis")
    guard = helper("bounded_guard.py",GUARD,"_factory3485_binary_guard")
    result = prove_bodies(actual,old,basis,guard)
    result.update(source_sha256=SOURCE,canonical_sha256=CANONICAL,
        actual_functions=3485,canonical_functions=800)
    return result

def snapshot(path):
    before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"single regular source input")
    raw=path.read_bytes()
    after=path.lstat()
    fields=("st_dev","st_ino","st_size","st_mode","st_nlink","st_mtime_ns","st_ctime_ns")
    need(all(getattr(before,n)==getattr(after,n) for n in fields),"stable complete input read")
    return dict(path=str(path),**identity(raw),physical={n:getattr(after,n) for n in fields})

def main():
    import argparse
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    p.add_argument("--source",type=Path,required=True)
    p.add_argument("--canonical",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    args=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
        and sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12),
        "asserted isolated CPython3.12")
    need(not args.output.exists(),"new complete source-only report")
    paths=[args.source,args.canonical,Path(__file__),HERE/"command_routes_basis.py",HERE/"bounded_guard.py"]
    before={str(path):snapshot(path) for path in paths}
    result=prove(args.source.read_bytes(),args.canonical.read_bytes())
    after={str(path):snapshot(path) for path in paths}
    need(before==after,"all complete inputs unchanged through source proof")
    result.update(whole_inputs_before=before,whole_inputs_after=after,all_inputs_unchanged=True,
        interpreter=dict(path=sys.executable,version=sys.version))
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(result,sort_keys=True,indent=2)+"\n")
    print(json.dumps(dict(status=result["status"],complete_cells=result["complete_cells"],
        actual_functions=result["actual_functions"],report=snapshot(args.output)),sort_keys=True))

if __name__=="__main__":
    main()

