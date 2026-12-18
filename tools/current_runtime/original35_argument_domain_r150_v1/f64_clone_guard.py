"""Whole actual F64 clone guards on the original dtype0..3 source domain.
The immutable guard and complete partition reader are used unchanged. Read-only
callee return values are arbitrary U64, never selected as a convenient boolean.
The original valid descriptor/memory domain remains an explicit prerequisite;
this is not a numerical execution or an independent memory-safety certificate.
"""
import hashlib
import json
import re

def need(value,message):
    if not value: raise ValueError("original-domain F64 clone guard: "+message)

def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

READONLY_OPS=frozenset(("const","call","buffer.load","bit.and","bit.or","bit.xor","bool.and","bool.or","bool.not",
    "compare.eq","compare.ne","compare.lt","compare.le","compare.gt","compare.ge","int.add.wrap","int.sub.wrap",
    "int.mul.wrap","int.div.checked","int.rem.checked","int.shl.checked","int.shr.checked","int.cast","select"))

def readonly_closure(actual,roots,guard):
    pending=list(roots);seen=set();rows={}
    while pending:
        name=pending.pop()
        if name in seen: continue
        need(name in actual,"complete callee body "+name)
        seen.add(name);raw=actual[name];declared,entry,blocks=guard.parse(raw)
        need(declared==name,"complete declaration name "+name)
        calls=set();operations=set()
        for label,(_,lines) in blocks.items():
            need(lines,"nonempty complete block "+name+":"+label)
            for index,line in enumerate(lines):
                terminal=guard.EDGE.fullmatch(line) or re.fullmatch(r"  ret\([A-Za-z_][A-Za-z0-9_]*\)\n",line)
                if terminal:
                    need(index==len(lines)-1,"only final terminator "+name+":"+label)
                    continue
                match=guard.ASSIGN.fullmatch(line)
                need(match is not None and index<len(lines)-1,"every complete readonly instruction "+name+":"+label)
                op=match[3];need(op in READONLY_OPS,"no mutation or unknown operation "+name+":"+op)
                operations.add(op)
                extra=json.loads(match[5]) if match[5] else {}
                if op=="call":
                    need(set(extra)=={"function"},"one static callee "+name)
                    calls.add(extra["function"])
            need(guard.EDGE.fullmatch(lines[-1]) or re.fullmatch(r"  ret\([A-Za-z_][A-Za-z0-9_]*\)\n",lines[-1]),"complete block terminator")
        pending.extend(calls)
        rows[name]=dict(identity(raw),blocks=len(blocks),calls=sorted(calls),operations=sorted(operations))
    return dict(roots=list(roots),functions=len(rows),complete_function_bodies=rows,
        missing_callees=[],unparsed_instructions=0,mutation_instructions=0,
        all_callee_return_values_remain_unconstrained=True)

def prove_f64_rejection(actual,partition):
    guard=partition.load_guard()
    closure=readonly_closure(actual,("f64ad_node_valid","halfclone2806_selected"),guard)
    opaque_roots=("typed_autograd217_gradient_structure","so_version_live","getw","dptr")
    opaque_closure=readonly_closure(actual,opaque_roots,guard)
    inline=frozenset(("f64ad_node_valid","f64inplacead_previous_f64ad_node_valid",
        "f64mmad2806_previous_f64ad_node_valid","f64mmad2806_node_valid","f64mmad2806_clone_valid",
        "f64inplacead_node_valid","f64elementary3112_local_node_valid","f64ad_geometry",
        "halfclone2806_selected","f64binaryad_previous_f64ad_node_valid","f64binaryad_node_valid"))
    state=guard.Symbol("unchanged-original-state")
    node=guard.Symbol("original-resolved-node",minimum=1)
    pointer=guard.Symbol("original-complete-descriptor",minimum=1,maximum=guard.U64_MAX-672)
    dtype=guard.Symbol("original-dtype",minimum=0,maximum=3)
    rank=guard.Symbol("original-rank",minimum=0,maximum=4)
    words={0:rank,576:dtype,64:guard.Symbol("original-self-field"),
        320:guard.Symbol("original-incarnation"),32:guard.Symbol("original-requires-grad"),
        224:guard.Symbol("original-version-handle"),304:guard.Symbol("original-owned-field")}
    facts=[]
    for root in ("f64ad_geometry","f64ad_node_valid","halfclone2806_selected"):
        def make_vm():
            def dp(args):
                need(args==(state,node),"exact original descriptor origin")
                return pointer
            def get(args):
                need(args[0]==state,"original state identity")
                if args[1]==8: return guard.Symbol("original-next-index")
                for offset,value in words.items():
                    if args[1]==guard.add(pointer,offset): return value
                raise ValueError("unadmitted original descriptor word "+str(args))
            def structure(args):
                need(args==(state,node),"exact full typed geometry arguments")
                return guard.Symbol("complete-readonly-typed-geometry-return")
            def version(args):
                need(args==(state,words[224]),"exact descriptor Version field")
                return guard.Symbol("complete-readonly-Version-return")
            return guard.GuardVM(actual,readers={"dptr":dp,"getw":get,
                "typed_autograd217_gradient_structure":structure,"so_version_live":version},
                inline=inline,max_steps=4096)
        def check(value,vm):
            need(value==0,"every original dtype0..3 guard path returns zero")
            need(all(call["function"] in inline or call["function"] in opaque_roots for call in vm.calls),
                 "only whole inline bodies or completely checked readonly callees")
            return dict(returned=value,no_state_write_or_error_writer=True,
                no_selector_return_assumed_zero_or_one=True)
        proof=partition.complete(guard,make_vm,root,(state,node),check,maximum_leaves=128,maximum_attempts=1023)
        proof["root"]=root;facts.append(proof)
    return dict(schema="heptatorch.original3397-actual-F64-clone-rejection.r150.v1",
        status="PASS_COMPLETE_F64_GUARD_REJECTION_ON_ORIGINAL_DTYPE_DOMAIN",
        original_dtype_interval=[0,3],original_rank_interval=[0,4],
        complete_readonly_closure=closure,complete_opaque_reader_closure=opaque_closure,
        complete_guard_partitions=facts,completed_leaves=sum(x["leaf_count"] for x in facts),
        unfinished_branches=0,discarded_branches=0,shared_guard_changed=False,
        no_selector_return_assumed_zero_or_one=True,
        prerequisite="Original admitted descriptor and memory domain; opaque readonly calls retain their normal return semantics",
        independent_memory_safety_or_termination_certificate=False,
        numeric_execution_performed=False,native_executed=False,Torch_executed=False,
        complete_original480_argument_checks_still_required=True,original35_qualified=False)
