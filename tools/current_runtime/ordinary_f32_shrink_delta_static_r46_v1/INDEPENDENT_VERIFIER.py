import json,re
def parse(text):
    ls=text.splitlines(keepends=True)
    assert ls and ls[-1]=="end\n"
    h=re.fullmatch(r"fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\((\w+)\)\n",ls[0]);assert h
    def params(s):
        out=[tuple(x.split(":"))for x in s.split(",")if x]
        assert all(len(x)==2 and re.fullmatch(r"\w+",x[0])and x[1]in("u64","bool","mutbuf","readbuf")for x in out)
        return out
    blocks={};order=[];i=1;allnames=set()
    while i<len(ls)-1:
        bh=re.fullmatch(r"block (\w+)\(([^)]*)\)\n",ls[i]);assert bh,ls[i]
        name=bh[1];assert name not in blocks;ps=params(bh[2]);start=i;i+=1;ops=[]
        for n,t in ps:assert n not in allnames;allnames.add(n)
        while not ls[i].startswith(("  jump ","  branch ","  ret(")):
            m=re.fullmatch(r"  (\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (.*))?\n",ls[i]);assert m,ls[i]
            n,t,op,args,at=m.groups();aa=args.split(",")if args else [];attrs=json.loads(at)if at else {}
            assert n not in allnames;allnames.add(n)
            ops.append(dict(name=n,type=t,op=op,args=aa,attrs=attrs,line=ls[i]));i+=1
        termline=ls[i];i+=1
        if termline.startswith("  branch "):
            m=re.fullmatch(r"  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)\n",termline);assert m
            term=("branch",m[1],[(m[2],m[3].split(",")if m[3]else[]),(m[4],m[5].split(",")if m[5]else[])])
        elif termline.startswith("  jump "):
            m=re.fullmatch(r"  jump (\w+)\(([^)]*)\)\n",termline);assert m
            term=("jump",[(m[1],m[2].split(",")if m[2]else[])])
        else:
            m=re.fullmatch(r"  ret\(([^)]*)\)\n",termline);assert m
            term=("ret",m[1].split(",")if m[1]else[])
        blocks[name]=dict(params=ps,ops=ops,term=term,termline=termline,whole="".join(ls[start:i]),header=ls[start])
        order.append(name)
    assert blocks[h[5]]["params"]==params(h[2])
    for name,b in blocks.items():
        ty=dict(b["params"]);assert len(ty)==len(b["params"])<=16
        for op in b["ops"]:
            assert all(a in ty for a in op["args"]),(name,op)
            if op["op"]=="const":assert not op["args"]and type(op["attrs"]["value"])is int and 0<=op["attrs"]["value"]<2**64 and op["type"]=="u64"
            elif op["op"] in("int.add.wrap","int.sub.wrap"):
                assert op["type"]=="u64"and len(op["args"])==2 and all(ty[a]=="u64"for a in op["args"])and op["attrs"]=={}
            elif op["op"].startswith("compare."):
                assert op["type"]=="bool"and len(op["args"])==2 and all(ty[a]=="u64"for a in op["args"])and op["attrs"]=={}
            else:assert op["op"]=="call"and set(op["attrs"])=={"function"}and op["type"]=="u64"
            ty[op["name"]]=op["type"]
        t=b["term"]
        if t[0]=="ret":assert [ty[x]for x in t[1]]==[x for x in h[3].split(",")if x]
        else:
            if t[0]=="branch":assert ty[t[1]]=="bool"
            for dest,args in t[-1]:
                assert dest in blocks and [ty[x]for x in args]==[z[1]for z in blocks[dest]["params"]],(name,dest,args)
    return dict(header=ls[0],entry=h[5],blocks=blocks,order=order)

def incoming(P,target):
    out=[]
    for n,b in P["blocks"].items():
        if b["term"][0]!="ret":
            for i,(dest,args)in enumerate(b["term"][-1]):
                if dest==target:out.append((n,i,args))
    return out

def symbolic(b,args,events):
    assert len(args)==len(b["params"]);env=dict(zip((p[0]for p in b["params"]),args))
    for row in b["ops"]:
        op=row["op"];a=tuple(env[x]for x in row["args"]);at=tuple(sorted(row["attrs"].items()));ty=row["type"]
        if op=="const":v=("const",ty,row["attrs"]["value"])
        elif op=="call":
            events.append((ty,op,a,at));v=("arbitrary_opaque_result",len(events)-1,ty)
        else:
            assert op in("int.add.wrap","int.sub.wrap","compare.eq","compare.ne","compare.gt","compare.lt","compare.le")
            v=(op,ty,a,at)
        env[row["name"]]=v
    t=b["term"]
    if t[0]=="ret":stop=("ret",tuple(env[x]for x in t[1]))
    elif t[0]=="jump":stop=("jump",tuple((d,tuple(env[x]for x in a))for d,a in t[1]))
    else:stop=("branch",env[t[1]],tuple((d,tuple(env[x]for x in a))for d,a in t[2]))
    return stop,env

def dead_parameters(P):
    live={n:{x for x,t in b["params"]if n==P["entry"]}for n,b in P["blocks"].items()}
    for n,b in P["blocks"].items():
        roots={x for r in b["ops"]for x in r["args"]}
        t=b["term"]
        if t[0]=="ret":roots.update(t[1])
        if t[0]=="branch":roots.add(t[1])
        live[n].update(x for x,ty in b["params"]if x in roots)
    rounds=[]
    while True:
        changes=0
        for n,b in P["blocks"].items():
            t=b["term"]
            if t[0]=="ret":continue
            for dest,args in t[-1]:
                for (dst,ty),arg in zip(P["blocks"][dest]["params"],args):
                    if dst in live[dest]and any(p[0]==arg for p in b["params"])and arg not in live[n]:
                        live[n].add(arg);changes+=1
        rounds.append(changes)
        if not changes:break
    return {"dead":[[n,x,t]for n,b in P["blocks"].items()for x,t in b["params"]if x not in live[n]],"fixed_point_changes":rounds}

def verify(before,after):
    B=parse(before);A=parse(after);assert B["header"]==A["header"]and B["order"]==A["order"]and len(B["blocks"])==19
    changed=[n for n in B["order"]if B["blocks"][n]["whole"]!=A["blocks"][n]["whole"]]
    assert changed==["cap_element","cap_shrink_math"]
    ob,ab=B["blocks"]["cap_element"],A["blocks"]["cap_element"]
    os,ns=B["blocks"]["cap_shrink_math"],A["blocks"]["cap_shrink_math"]
    assert ob["params"]==ab["params"]and ob["ops"]==ab["ops"]
    assert ns["params"]==os["params"]+[("shr_original_kind","u64")]and len(ns["params"])==14
    assert os["ops"][6]["line"]=='  shr_graph_base:u64 = const() {"value":67}\n'
    assert os["ops"][7]["line"]=='  shr_original_kind:u64 = int.sub.wrap(shr_element_kind,shr_graph_base)\n'
    assert ns["ops"]==os["ops"][:6]+os["ops"][8:]and ns["termline"]==os["termline"]
    ib=incoming(B,"cap_shrink_math");ia=incoming(A,"cap_shrink_math")
    assert len(ib)==len(ia)==1 and ib[0][:2]==ia[0][:2]==("cap_element",0)
    assert ia[0][2]==ib[0][2]+["element_shrink_delta"]
    assert ob["term"][0:2]==ab["term"][0:2]and ob["term"][2][1]==ab["term"][2][1]
    assert ob["term"][2][0][0]==ab["term"][2][0][0]=="cap_shrink_math"
    assert ob["ops"][3]["op"]=="int.sub.wrap"and ob["ops"][3]["args"]==["element_kind","element_shrink_base"]
    assert ob["ops"][1]["attrs"]=={"value":67}
    assert ib[0][2][11]=="element_kind"and os["params"][11]==("shr_element_kind","u64")
    values=[("arbitrary_parameter",i,t)for i,(n,t)in enumerate(ob["params"])]
    be=[];ae=[];bt,benv=symbolic(ob,values,be);at,aenv=symbolic(ab,values,ae)
    assert be==ae and bt[:2]==at[:2]and bt[2][1]==at[2][1]
    assert at[2][0][1]==bt[2][0][1]+(benv["element_shrink_delta"],)
    bs,bsenv=symbolic(os,list(bt[2][0][1]),be);ass,asenv=symbolic(ns,list(at[2][0][1]),ae)
    assert bsenv["shr_original_kind"]==asenv["shr_original_kind"]==benv["element_shrink_delta"]
    assert bs==ass and be==ae and len(be)==5
    old_calls=[r["line"]for b in B["blocks"].values()for r in b["ops"]if r["op"]=="call"]
    new_calls=[r["line"]for b in A["blocks"].values()for r in b["ops"]if r["op"]=="call"]
    assert old_calls==new_calls
    for n in B["order"]:
        b,a=B["blocks"][n],A["blocks"][n]
        if n!="cap_shrink_math":assert b["params"]==a["params"]
        if n!="cap_element":assert b["termline"]==a["termline"]
    return dict(
      schema="heptatorch.shrink.private.existing.delta.reuse.finite.v1",
      all_u64_inputs_arbitrary=True,all_opaque_results_arbitrary=True,fixed_kind_assumption_used=False,
      read_stability_assumption_used=False,entry_ABI_same=True,all_17_other_blocks_whole_same=True,
      single_incoming_edge={"source":"cap_element","edge":0,"target":"cap_shrink_math","old_arity":13,"new_arity":14,"new_argument":"element_shrink_delta","new_parameter":"shr_original_kind:u64"},
      exact_modulo_2_to_64_expression=benv["element_shrink_delta"],
      original_and_new_ordered_events=be,original_and_new_successor=bs,
      branch_condition=bt[1],unchanged_false_edge=bt[2][1],
      old_instruction_count=sum(len(b["ops"])for b in B["blocks"].values()),
      new_instruction_count=sum(len(b["ops"])for b in A["blocks"].values()),
      external_call_instruction_count_unchanged=len(old_calls),maximum_parameters=max(len(b["params"])for b in A["blocks"].values()),parameter_limit=16,
      blocks_before=len(B["blocks"]),blocks_after=len(A["blocks"]),before_dead_parameter_screen=dead_parameters(B),
      all_call_read_write_checked_FP_order_and_arguments_same=True,control_destinations_and_boolean_conditions_same=True,
      reason="The only incoming edge binds the old kind SSA value and its already-computed total wrap subtraction. The callee block uses exactly that same subtraction value after arbitrary opaque results. All other blocks are byte-identical."
    )
