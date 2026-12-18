"""Source proofs for the original-rank parameter-routing repair."""
import hashlib
import itertools
import re
def need(value,message):
    if not value:raise ValueError("argument rank relations: "+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def ident(raw):return dict(bytes=len(raw),sha256=sha(raw))
def funcs(raw):
    rows=_explicit_full_bytes_parse_cache.matches(
        "guard_relations.funcs:e8c6a97435f1e6734dff346c0256850081eca34c87a9957b22d4baccf5ab73bf", raw,
        lambda: ((m[0], m[1]) for m in re.finditer(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n',raw,re.M|re.S)))
    result={m[1].decode():m[0] for m in rows}
    need(rows and len(result)==len(rows),"complete unique functions")
    return result
def readonly(actual,parent,basis,guard):
    pending=["dptr","getw"];done={}
    allowed={"const","int.add.wrap","int.sub.wrap","int.mul.wrap","int.shl.checked",
        "int.shr.checked","int.cast","bit.and","bit.or","compare.eq","compare.ne",
        "compare.lt","compare.le","compare.gt","compare.ge","bool.and","bool.or",
        "select","buffer.load","buffer.len"}
    while pending:
        name=pending.pop()
        if name in done:continue
        need(actual[name]==parent[name],"complete unchanged read primitive "+name)
        _,_,blocks=guard.parse(actual[name]);calls=set();ops=set()
        for _,lines in blocks.values():
            for line in lines[:-1]:
                _,_,op,_,extra=basis.instruction(line);ops.add(op)
                if op=="call":
                    need(set(extra)=={"function"},"one explicit read call")
                    calls.add(extra["function"]);pending.append(extra["function"])
                else:need(op in allowed,"read closure excludes mutations "+name+"/"+op)
            need(guard.EDGE.fullmatch(lines[-1]) or re.fullmatch(r'  ret\([A-Za-z_][A-Za-z0-9_]*\)\n',lines[-1]),"complete read terminator")
        done[name]=dict(actual=ident(actual[name]),calls=sorted(calls),operations=sorted(ops))
    return done

def local_rank_necessity(actual,basis,guard):
    name="ranknf64suffix_local";_,start,blocks=guard.parse(actual[name])
    params,lines=blocks["fields"]
    need(params==["fields_s","fields_node"],"whole local fields arguments")
    definitions={}
    for line in lines[:-1]:
        instruction=basis.instruction(line)
        need(instruction[0] not in definitions,"unique local SSA")
        definitions[instruction[0]]=instruction
    need(definitions["v7"]==("v7","u64","call",["fields_s","fields_node"],{"function":"dptr"})
         and definitions["v8"]==("v8","u64","call",["fields_s","v7"],{"function":"getw"})
         and definitions["v66"]==("v66","u64","const",[],{"value":4})
         and definitions["v67"]==("v67","bool","compare.gt",["v8","v66"],{}),
         "rank threshold comes from the exact node's rank field")
    def boolean(variable,visiting=frozenset()):
        if variable=="v67":return False
        need(variable not in visiting,"acyclic boolean dependency")
        if variable not in definitions:return None
        _,kind,op,args,extra=definitions[variable]
        if op not in ("bool.and","bool.or"):return None
        need(kind=="bool" and len(args)==2 and extra=={},"pure boolean closure")
        a,b=(boolean(x,visiting|{variable}) for x in args)
        if op=="bool.and":
            if a is False or b is False:return False
            if a is True and b is True:return True
        else:
            if a is True or b is True:return True
            if a is False and b is False:return False
        return None
    edge=guard.EDGE.fullmatch(lines[-1])
    need(edge and edge[3]=="v98" and edge[4]=="parent" and edge[6]=="zero"
         and boolean("v98") is False,"rank0..4 excludes the full positive fields edge")
    pending=[start];seen=set();exits=[]
    while pending:
        label=pending.pop()
        if label in seen:continue
        seen.add(label)
        _,bodylines=blocks[label]
        term=bodylines[-1];e=guard.EDGE.fullmatch(term)
        if label=="fields":pending.append("zero")
        elif e:pending.extend([e[1]] if e[1] else [e[4],e[6]])
        else:
            returned=re.fullmatch(r'  ret\(([A-Za-z_][A-Za-z0-9_]*)\)\n',term)
            need(returned is not None,"complete local terminal")
            definitions={i[0]:i for i in map(basis.instruction,bodylines[:-1])}
            inst=definitions.get(returned[1])
            need(inst and inst[1:]==("u64","const",[],{"value":0}),"all lowrank exits return zero")
            exits.append(label)
    need(exits==["zero"] and "parent" not in seen and "identity" not in seen,
         "all over-approximated lowrank paths terminate at zero")
    return dict(function=name,actual=ident(actual[name]),rank_interval=[0,4],
        exact_rank_field_and_gt4_test=True,entire_positive_boolean_edge_false=True,
        complete_reachable_blocks=sorted(seen),all_completed_returns_zero=True,
        removed_precheck_calls_not_claimed_readonly=True)

def graph_error_writes(actual,basis,guard):
    allowed={"const","int.add.wrap","int.sub.wrap","int.mul.wrap","int.div.checked",
        "int.rem.checked","int.shl.checked","int.shr.checked","int.cast","bit.and","bit.or",
        "compare.eq","compare.ne","compare.lt","compare.le","compare.gt","compare.ge",
        "bool.and","bool.or","select","buffer.load"}
    pending=["ranknf64suffix_graph"];rows={};callers=[]
    while pending:
        name=pending.pop()
        if name in rows:continue
        _,_,blocks=guard.parse(actual[name]);calls=set();ops=set()
        for _,lines in blocks.values():
            for line in lines[:-1]:
                if name=="putw" and line=='  _ = buffer.store(v11,v23,v24)\n':
                    ops.add("buffer.store")
                    continue
                _,_,op,_,extra=basis.instruction(line);ops.add(op)
                if op=="call":
                    need(set(extra)=={"function"},"one explicit precheck call")
                    calls.add(extra["function"]);pending.append(extra["function"])
                elif name=="putw" and op=="buffer.store":pass
                else:need(op in allowed,"all graph effects are explicitly classified "+name+"/"+op)
        if "putw" in calls:callers.append(name)
        rows[name]=dict(actual=ident(actual[name]),calls=sorted(calls),operations=sorted(ops))
    need(callers==["terror"] and len(rows)==58,"complete graph write-call inventory")
    need(sha(actual["terror"])=="ca2fb5ca86e859a3557392147009ee27974dbb7232ffa77ab448759f205e8837"
         and sha(actual["putw"])=="ad1771458252263f6f203cbf0780f949bba9288de5f367b088b908d6b851ba19",
         "entire original error-word writer and byte-store primitive")
    need(b'  v9:u64 = const() {"value":0}\n  v10:u64 = call(v5,v9,v6) {"function":"putw"}\n'
         in actual["terror"],"sole graph write targets the original error word")
    return dict(whole_call_closure=rows,only_write_caller="terror",only_logical_write_offset=0,
        graph_prechecks_may_write_error_state=True,rank_field_cannot_be_written=True,
        requires_original_live_descriptor_not_aliasing_error_word=True)

def graph_rank_necessity(actual,basis,guard):
    local=local_rank_necessity(actual,basis,guard)
    effects=graph_error_writes(actual,basis,guard)
    inline={"ranknf64suffix_graph","ranknf64prefix_previous_ranknf64suffix_graph",
        "ranknf64prefix_leaf","ranknf64suffix_chain",
        "ranknf64prefix_previous_ranknf64suffix_chain","ranknf64prefix_chain"}
    state=guard.Symbol("original-state");node=guard.Symbol("resolved-original-node",minimum=1)
    pointer=guard.Symbol("original-descriptor")
    rank=guard.Symbol("original-rank",minimum=0,maximum=4)
    outcomes=[0,1,guard.Symbol("predicate-non01-result",minimum=2)]
    dtypes=[0,guard.Symbol("dtype1-through3",minimum=1,maximum=3),4,
        guard.Symbol("dtype5-through-max",minimum=5)]
    facts=[]
    for matmul,leaf,dtype in itertools.product(outcomes,outcomes,dtypes):
        def dptr(args):
            need(args==(state,node),"same original graph node pointer")
            return pointer
        def getw(args):
            if args==(state,pointer):return rank
            need(args==(state,guard.add(pointer,576)),"only original graph dtype/rank")
            return dtype
        def predicate(value):
            def call(args):
                need(args==(state,node),"unchanged graph precheck arguments")
                return value
            return call
        vm=guard.GuardVM(actual,readers={"dptr":dptr,"getw":getw},
            delegates={"ranknmmad3128_node":predicate(matmul),"ranknmmad3128_leaf":predicate(leaf),
                "ranknf64suffix_local":predicate(0)},inline=inline,max_steps=1024)
        value=vm.run("ranknf64suffix_graph",(state,node))
        need(value==0,"all completed graph selections are zero at rank0..4")
        facts.append(vm.evidence())
    need(len(facts)==36,"complete U64 precheck-result and dtype partitions")
    return dict(local_rank_requirement=local,graph=ident(actual["ranknf64suffix_graph"]),
        complete_wrapper_bodies={n:ident(actual[n]) for n in sorted(inline)},
        complete_cases=len(facts),cases=facts,original_rank_interval=[0,4],
        all_completed_graph_returns_zero=True,complete_graph_effects=effects,
        arbitrary_precheck_returns_partitioned_as=[[0,0],[1,1],[2,(1<<64)-1]],
        arbitrary_dtypes_partitioned_as=[[0,0],[1,3],[4,4],[5,(1<<64)-1]],
        original_graph_precheck_side_effects_not_assumed_absent=True)

def retained_blocks(parent,actual,basis):
    before=parent["command_argument"];after=actual["command_argument"]
    old_entry,old=basis.blocks(before);new_entry,new=basis.blocks(after)
    need(old_entry==new_entry=="start" and before.splitlines()[0]==after.splitlines()[0],
         "complete original public function header and entry")
    need(set(new)==set(old)|{"original_rank"},"one additional rank block")
    original=b"  branch v8 graph(lookup_s,lookup_opcode,lookup_position,lookup_handle,v6) zero()\n"
    replaced=original.replace(b"v8 graph(",b"v8 original_rank(")
    for name in old:
        body=new[name]["raw"]
        if name=="lookup":
            need(body.count(replaced)==1,"single successful lookup edge")
            body=body.replace(replaced,original,1)
        need(body==old[name]["raw"],"every original block complete and unchanged: "+name)
    restored=after.replace(new["original_rank"]["raw"],b"",1).replace(replaced,original,1)
    need(restored==before,"entire function reverse transformation")
    return dict(original=ident(before),actual=ident(after),original_blocks=sorted(old),
        added_block=ident(new["original_rank"]["raw"]),whole_function_inverse=True,
        original_lookup_failure_entry_and_highrank_blocks_unchanged=True)

def rank_prefix(parent,actual,basis,guard):
    state=guard.Symbol("parameter-state")
    opcode=guard.Symbol("original-opcode")
    position=guard.Symbol("original-position")
    handle=guard.Symbol("original-public-handle")
    node=guard.Symbol("resolved-original-node",minimum=1)
    pointer=guard.Symbol("original-descriptor")
    args=(state,opcode,position,handle,node)
    previous=guard.Symbol("unchanged-original-argument-result")
    graph_values=[0,1,guard.Symbol("graph-result-non01",minimum=2)]
    proofs=[]
    for high in (False,True):
        for graph_result in graph_values if high else (None,):
            observations=[]
            alternatives=(("actual",actual,"original_rank"),("parent",parent,"graph")) if high else (("actual",actual,"original_rank"),)
            for label,bodies,entry in alternatives:
                def dptr(values):
                    need(values==(state,node),"rank gate reads resolved original descriptor")
                    return pointer
                def getw(values):
                    need(values==(state,pointer),"rank gate reads exact rank field")
                    return guard.Symbol("rank5-through-max",minimum=5) if high else guard.Symbol("rank0-through4",maximum=4)
                def graph(values):
                    need(high and values==(state,node),"complete graph only on unchanged highrank arguments")
                    return graph_result
                def legacy(values):
                    need(values==args[:4],"unchanged four original fallback arguments")
                    return previous
                vm=guard.GuardVM(bodies,readers={"dptr":dptr,"getw":getw},
                    delegates={"ranknf64suffix_graph":graph,"ranknf64legacy3_previous_command_argument":legacy},
                    max_steps=256)
                value=vm.run("command_argument",args,entry=entry)
                expected=node if high and graph_result==1 else previous
                need(value==expected,"opaque original result identity")
                observations.append(dict(label=label,returned_node=bool(high and graph_result==1),actual=vm.evidence()))
            if high:
                a=observations[0]["actual"]["calls"];b=observations[1]["actual"]["calls"]
                need([c["function"] for c in a[:2]]==["dptr","getw"] and a[2:]==b,
                    "highrank calls/effects/arguments exactly ordered after two reads")
            else:
                need([c["function"] for c in observations[0]["actual"]["calls"]]==
                    ["dptr","getw","ranknf64legacy3_previous_command_argument"],
                    "lowrank has only two reads then one original fallback")
            proofs.append(dict(highrank=high,paths=observations))
    return dict(cases=proofs,complete_cases=4,complete_unsigned_rank_partitions=[[0,4],[5,(1<<64)-1]],
        original_highrank_arguments_returns_and_effect_order_unchanged=True,
        original_lowrank_delegated_once_without_graph_precheck=True)

def prove(parent_source,candidate_source,basis,guard):
    parent,actual=funcs(parent_source),funcs(candidate_source)
    need(len(parent)==len(actual)==3485 and list(parent)==list(actual),"full function populations and order")
    changed=[n for n in parent if parent[n]!=actual[n]]
    need(changed==["command_argument"],"single actual function change")
    return dict(schema="heptatorch.argument-rank-source-relations.v1",
        status="PASS_RANK_ROUTING_SOURCE_RELATIONS_ONLY",parent_sha256=sha(parent_source),
        source_sha256=sha(candidate_source),changed_functions=changed,
        complete_retained_blocks=retained_blocks(parent,actual,basis),
        unchanged_read_closure=readonly(actual,parent,basis,guard),
        original_graph_rank_requirement=graph_rank_necessity(parent,basis,guard),
        actual_rank_prefix=rank_prefix(parent,actual,basis,guard),
        native_executed=False,Torch_executed=False,full_original35_qualified=False,
        complete_original_parameter_domain_and_numeric_execution_still_required=True)

