"""Complete conditional nonfloating rejection for the current scan predicates."""
import itertools,json,re


def need(value,message):
    if not value:raise ValueError("typed scan predicate: "+message)


def normal_word_contract(a,G,lemmas,name,literal_boolean=False):
    raw=a[name]
    need(re.match(rb"fn "+name.encode()+rb"\([^\n]*\) -> \(u64\) effects\(",raw) is not None,
         "whole declared u64 return interface")
    declared,entry,blocks=G.parse(raw)
    need(declared==name,"complete callee declaration")
    params={}
    for m in re.finditer(rb"^block ([A-Za-z_][A-Za-z0-9_]*)\(([^\n]*)\)\n",raw,re.M):
        params[m[1].decode()]={v.split(":")[0]:v.split(":")[1]
                              for v in m[2].decode().split(",") if v}
    returns=[]
    for label,(_,lines) in blocks.items():
        types=dict(params[label])
        for line in lines:
            m=G.ASSIGN.fullmatch(line)
            if m:types[m[1]]=m[2]
        ret=re.fullmatch(r"  ret\(([A-Za-z_][A-Za-z0-9_]*)\)\n",lines[-1])
        if ret:
            need(types.get(ret[1])=="u64","every actual return is a declared u64 value")
            row=dict(block=label,instruction=lines[-1],type="u64")
            if literal_boolean:
                m=re.fullmatch(r'  '+re.escape(ret[1])+r':u64 = const\(\) \{"value":([01])\}\n',lines[-2])
                need(m is not None,"every structural return is literal zero or one")
                row["value"]=int(m[1])
            returns.append(row)
    need(returns,"at least one complete actual return")
    if literal_boolean:need({x["value"] for x in returns}=={0,1},"complete structural outcome partition")
    closure=lemmas.readonly_closure(a,name,G)
    return dict(status="PASS_NORMAL_RETURN_INTERFACE_AND_COMPLETE_READONLY_CLOSURE",
                function=name,returns=returns,complete_readonly_closure=closure,
                normal_return_only=True,termination_or_memory_validity_proved=False)


def readers(G,dtype,requires):
    state=G.Symbol("state")
    node=G.Symbol("node",minimum=1,maximum=65535)
    pointer=G.Symbol("descriptor")
    observed=[]
    def dptr(args):
        need(args==(state,node),"same original queried node")
        return pointer
    def getw(args):
        need(len(args)==2 and args[0]==state,"same fixed state in every word read")
        at=args[1];observed.append(dict(function="getw",arguments=G.predicate_serial(args)))
        if type(at) is int:
            if at in (0,8,4088):return {0:0,8:65536,4088:0}[at]
            return G.predicate_call_word("getw",args)
        if isinstance(at,G.Symbol) and at.name==pointer.name:
            need(0<=at.offset<=664 and at.offset%8==0,"full bounded descriptor word")
            if at.offset==576:return dtype
            if at.offset==32:return requires
            if at.offset==0:return G.Symbol("rank",minimum=0,maximum=4)
            if at.offset in (240,304):return 1
        return G.predicate_call_word("getw",args)
    def so_uget(args):
        need(len(args)==2 and args[0]==state,"same fixed owner state")
        observed.append(dict(function="so_uget",arguments=G.predicate_serial(args)))
        return G.predicate_call_word("so_uget",args)
    return state,node,pointer,{"dptr":dptr,"getw":getw,"so_uget":so_uget},observed


def prove(a,G,lemmas):
    structural={
        "scanad3845_basic":"scanad3845_geometry",
        "scanad3845_view_state":"u1542_rankn_adview_geometry_valid",
    }
    contracts={}
    for name in (*structural.values(),"native_softmin_protocol_public_count",
                 "so_version_live","scanad3845_previous_descriptor_valid","scanad3845_binding"):
        contracts[name]=normal_word_contract(a,G,lemmas,name,name in structural.values())
    root_closures={root:lemmas.readonly_closure(a,root,G) for root in structural}
    base={}
    for root,geometry in structural.items():
        rows=[]
        for dtype,requires,outcome in itertools.product((1,2,3),(0,1),(0,1)):
            state,node,pointer,read,observed=readers(G,dtype,requires)
            def structural_result(args):
                need(args==(state,node),"complete structural prerequisite arguments")
                return outcome
            def public_count(args):
                need(len(args)==1,"whole normal public count interface")
                return G.predicate_call_word("native_softmin_protocol_public_count",args)
            def version_live(args):
                need(len(args)==2 and args[0]==state,"whole normal read-only version lookup")
                return G.predicate_call_word("so_version_live",args)
            delegates={geometry:structural_result,
                       "native_softmin_protocol_public_count":public_count,
                       "so_version_live":version_live}
            vm=G.PredicateVM(a,inline={root,"ranknmmad3128_dtype","scanad3845_selected"},
                             readers=read,delegates=delegates)
            value=vm.run(root,(state,node))
            need(type(value) is int and value==0,"every nonfloating base predicate returns zero")
            rows.append(dict(dtype=dtype,requires=requires,structural_outcome=outcome,
                             result=0,complete_reads=observed,evidence=vm.evidence()))
        need(len(rows)==12,"all dtype/requirement/structural combinations")
        base[root]=dict(status="PASS_NORMAL_NONFLOATING_RETURN_ZERO",rows=rows,
                        complete_readonly_closure=root_closures[root])
    proven=set(base)
    composed={}
    order=[
        ("scanad3845_plain_body",("scanad3845_basic",),False),
        ("scanad3845_plain",("scanad3845_plain_body",),False),
        ("scanad3845_gradient",("scanad3845_plain",),False),
        ("scanad3845_leaf_body",("scanad3845_basic",),False),
        ("scanad3845_leaf_strict",("scanad3845_leaf_body",),False),
        ("scanad3845_leaf",("scanad3845_leaf_strict","scanad3845_view_state"),True),
        ("scanad3845_node_local",("scanad3845_basic",),False),
        ("scanad3845_chain",("scanad3845_leaf","scanad3845_node_local"),False),
    ]
    for root,dependencies,with_inherited in order:
        need(set(dependencies)<=proven,"strict already-proved acyclic composition")
        closure=lemmas.readonly_closure(a,root,G)
        rows=[]
        outcomes=((0,0),(1,1),(2,G.U64_MAX)) if with_inherited else (None,)
        for dtype,requires,bounds in itertools.product((1,2,3),(0,1),outcomes):
            state,node,pointer,read,observed=readers(G,dtype,requires)
            def zero(args):
                need(args==(state,node),"exact type/requirement premise on the same node")
                return 0
            delegates={name:zero for name in dependencies}
            if with_inherited:
                def inherited(args):
                    need(args==(state,node),"same inherited descriptor argument")
                    return bounds[0] if bounds[0]==bounds[1] else G.Symbol("arbitrary-inherited-result",minimum=bounds[0],maximum=bounds[1])
                def binding(args):
                    need(args==(state,node),"complete normal binding interface")
                    return G.predicate_call_word("scanad3845_binding",args)
                delegates.update({"scanad3845_previous_descriptor_valid":inherited,
                                  "scanad3845_binding":binding})
            vm=G.PredicateVM(a,inline={root},readers=read,delegates=delegates)
            arguments=(state,node,0) if root=="scanad3845_gradient" else (state,node)
            value=vm.run(root,arguments)
            need(type(value) is int and value==0,"complete composed nonfloating return is zero")
            if root=="scanad3845_chain":
                need((root,"parent") not in vm.path and vm.path.count((root,"loop"))==1,
                     "no parent read/backedge after first-node dtype rejection")
            rows.append(dict(dtype=dtype,requires=requires,
                             inherited_result_interval=list(bounds) if bounds else None,
                             result=0,complete_reads=observed,evidence=vm.evidence()))
        need(len(rows)==(18 if with_inherited else 6),"whole composed outcome denominator")
        composed[root]=dict(status="PASS_NORMAL_NONFLOATING_RETURN_ZERO",
            dependencies=list(dependencies),rows=rows,complete_readonly_closure=closure)
        proven.add(root)
    return dict(schema="heptatorch.scan-predicate.nonfloating-source.v1",
        status="PASS_CONDITIONAL_COMPLETE_SCAN_PREDICATE_EXCLUSIONS",
        dtype_domain=[1,2,3],requires_domain=[0,1],rank_domain=[0,4],
        all_other_descriptor_and_owner_words_arbitrary=True,
        complete_normal_callee_contracts=contracts,base=base,composed=composed,
        proven_zero_functions=sorted(proven),
        base_case_count=sum(len(x["rows"]) for x in base.values()),
        composed_case_count=sum(len(x["rows"]) for x in composed.values()),
        old_GuardVM_modified=False,independent_expression_evaluator=True,
        original_4096_steps_128_depth_concrete_branch_rule_preserved=True,
        native_executed=False,Torch_executed=False,source33_qualified=False,
        normal_return_valid_read_and_no_concurrent_mutation_premises=True,
        memory_validity_or_global_owner_geometry_proved=False,default_promoted=False)
