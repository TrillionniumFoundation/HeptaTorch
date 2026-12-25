import ast,hashlib,json,re,sys,traceback,os
from pathlib import Path
q=json.loads(sys.stdin.buffer.read())
O=Path(q["output"]);assert not O.exists();O.mkdir(parents=True)
def audit(event,args):
    if event.startswith(("subprocess.","socket.","ctypes.","os.exec","os.spawn"))or event in("os.system","os.fork","os.posix_spawn"):
        raise RuntimeError(("static read only",event))
    if event=="open":
        p,m,f=args
        writing=(isinstance(m,str)and any(c in m for c in"wax+"))or(isinstance(f,int)and f&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND))
        if writing:
            assert isinstance(p,(str,bytes,os.PathLike))
            assert str(Path(os.fsdecode(p)).absolute()).startswith(str(O)+"/"),p
    if event in("os.mkdir","os.remove","os.rmdir","os.rename","os.replace","os.link","os.symlink"):
        p=Path(os.fsdecode(args[0])).absolute();assert str(p).startswith(str(O)+"/")or(event=="os.mkdir"and p==O)
sys.addaudithook(audit)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
inputs=[]
def rd(e):
    b=Path(e["path"]).read_bytes();assert pin(b)=={k:e[k]for k in("bytes","sha256")},e["path"]
    inputs.append(dict(e));return b
def put(rel,b):
    p=O/rel;p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb")as f:f.write(b)
    return dict(path=str(p),**pin(b))
def outj(rel,x):return put(rel,(json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False)+"\n").encode())
def js(e):return json.loads(rd(e))
def walk(x,p=()):
    if isinstance(x,dict):
        yield p,x
        for k,v in x.items():yield from walk(v,p+(k,))
    elif isinstance(x,list):
        for i,v in enumerate(x):yield from walk(v,p+(i,))
def defs(raw):
    ms=list(re.finditer(rb"(?ms)^fn (\w+)\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\(\w+\)\n.*?^end\n",raw))
    d={m[1].decode():m[0]for m in ms};assert len(d)==len(ms);return d
def frame(b,d):
    rows=[];p=0
    for n,t in d.items():
        i=b.find(t,p);assert i>=p;rows.append(dict(name=n,prefix=b[p:i].decode()));p=i+len(t)
    return dict(fragments=rows,tail=b[p:].decode())
def render(fr,d):return b"".join(x["prefix"].encode()+d[x["name"]]for x in fr["fragments"])+fr["tail"].encode()
def parser(raw,path):
    wanted={"SUPPORT","LIMITS","NAME","HEADER","CALL"};fns={"require","sha","signature","parse_source"};ns=[]
    for n in ast.parse(raw.decode()).body:
        if isinstance(n,ast.Assign)and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)and n.targets[0].id in wanted:ns.append(n)
        elif isinstance(n,ast.FunctionDef)and n.name in fns:ns.append(n)
    assert {n.targets[0].id for n in ns if isinstance(n,ast.Assign)}==wanted
    assert {n.name for n in ns if isinstance(n,ast.FunctionDef)}==fns
    e={"re":re,"hashlib":hashlib};exec(compile(ast.Module(body=ns,type_ignores=[]),path+"#pure-parser-only","exec"),e);return e


def module(raw,path):
    tr=ast.parse(raw.decode());assert all(isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef,ast.ClassDef,ast.Assign,ast.AnnAssign,ast.Expr))for n in tr.body)
    for n in tr.body:
        if isinstance(n,ast.Expr):assert isinstance(n.value,ast.Constant)and isinstance(n.value.value,str)
    e={};exec(compile(raw,path,"exec"),e);return e
def main():
    cp=put("CONTROLLER.py",q["program"].encode())
    tp=put("TRANSFORM.py",q["transform"].encode());vp=put("INDEPENDENT_VERIFIER.py",q["verifier"].encode())
    qp=outj("REQUEST.json",{k:v for k,v in q.items()if k not in("program","transform","verifier")})
    F=q["fixed"];SH=js(F["static_handoff"]);PLAN=js(F["plan"]);D=js(F["direct_inverse"]);PS=js(F["actual_common_source"])
    assert SH["plan"]==F["plan"]and SH["complete_seven_direct_inverses"]==F["direct_inverse"]
    assert PLAN["functions"]==4402 and PLAN["final82"]==PLAN["stage"]["source82_after"]and PLAN["actual_common4392"]==F["actual_common_source"]
    matches=[(kp,x)for kp,x in walk(D)if x.get("source82")==PS["after"]and x.get("client14")==PS["client_after"]and {"changed_functions","added_functions","full_framing","whole_nonfunction_files"}<=set(x)]
    assert len(matches)==1
    kp,row=matches[0];assert row["complete_forward_and_inverse"]is True
    rr="tools/current_runtime/source/runtime.hepta";ur="tools/current_runtime/source/units/scan3920v1_19.hepta"
    oldruntime=rd(dict(path=str(Path(PS["candidate"])/rr),**PS["after"][rr]));oldunit=rd(dict(path=str(Path(PS["candidate"])/ur),**PS["after"][ur]))
    original=defs(oldruntime);current=dict(original)
    for n,e in row["changed_functions"].items():
        assert current[n]==e["whole_before"].encode()and pin(current[n])==e["before"]
        current[n]=e["whole_after"].encode();assert pin(current[n])==e["after"]
    for n,e in row["added_functions"].items():
        assert n not in current;current[n]=e["whole"].encode();assert pin(current[n])==e["pin"]
    rfr=frame(oldruntime,original);ufr=frame(oldunit,defs(oldunit))
    if rr in row["full_framing"]:assert row["full_framing"][rr]["before"]==rfr;rfr=row["full_framing"][rr]["after"]
    if ur in row["full_framing"]:assert row["full_framing"][ur]["before"]==ufr;ufr=row["full_framing"][ur]["after"]
    runtime=render(rfr,current);unit=render(ufr,current)
    assert pin(runtime)==PLAN["final82"][rr]and pin(unit)==PLAN["final82"][ur]and len(current)==4402
    back=dict(current)
    for n,e in row["added_functions"].items():assert back.pop(n)==e["whole"].encode()
    for n,e in row["changed_functions"].items():assert back[n]==e["whole_after"].encode();back[n]=e["whole_before"].encode()
    assert back==original
    assert render(row["full_framing"].get(rr,{"before":rfr})["before"],back)==oldruntime
    assert render(row["full_framing"].get(ur,{"before":ufr})["before"],back)==oldunit
    P=parser(rd(F["builder"]),F["builder"]["path"]);parsed=P["parse_source"](unit,unit=True)
    assert len(parsed["definitions"])==113 and len(parsed["signatures"])==225 and parsed["blocks"]==1029 and parsed["instructions"]==4820
    assert P["LIMITS"]==PLAN["all14_original_limits"]

    IN=js(q["intake"]);assert IN["current_unit"]==q["unit_before"]and rd(q["unit_before"])==unit
    assert IN["frozen_plan"]==F["plan"]and IN["selected_direct_inverse"]==F["direct_inverse"]
    parser_bytes=rd(q["typed_parser"]);Ip=put("READBUF_TYPED_PARSER.py",parser_bytes)
    import types
    I=types.ModuleType("original_bounded_typed_symbolic_parser");exec(compile(parser_bytes,Ip["path"],"exec"),I.__dict__)
    T=module(q["transform"].encode(),tp["path"]);V=module(q["verifier"].encode(),vp["path"])
    helper_name="capacity_f32_nll_dimensions_r46_v1"
    helper=rd(q["helper"]);assert current[helper_name]==helper==parsed["definitions"][helper_name]
    guard_bytes=rd(q["accepted_guard"]);guard=json.loads(guard_bytes)
    assert guard["status"]=="PASS_EXACT_SELF_F32_RANK0_TO4_GUARD_CLOSURE"
    assert len(guard["valid_f32_full_four_return_partitions"])==4 and len(guard["valid_full_eight_return_partitions"])==8 and len(guard["terror_all_status_zero_nonzero_cases"])==2
    for n,body in guard["whole_guards"].items():assert current[n]==body.encode(),(n,"existing guard changed")
    r16=guard["whole_guards"]["r43_local_getw_scan3920v1_16"]
    reader19=current["r43_local_getw_scan3920v1_19"]
    assert r16.replace("fn r43_local_getw_scan3920v1_16(","fn r43_local_getw_scan3920v1_19(",1).encode()==reader19
    targets=set(T["SITES"]);assert targets=={"classnll3410_forward_none","classweight3471_forward_reduced"}
    scope_names=targets|{
        "classnd3595_previous_classnll3410_nll","classnll3410_nll","classnll3410_admit",
        "classnd3595_previous_classweight3471_nll","classweight3471_nll","classweight3471_admit",
        "valid_f32","valid","r43_local_getw_scan3920v1_19"}
    scope={n:current[n].decode()for n in scope_names};callers={}
    for n in scope_names:
        pat=re.compile(r' = call\([^\n]*\) \{"function":"'+re.escape(n)+r'"\}')
        callers[n]={k:len(pat.findall(v.decode()))for k,v in current.items()if pat.search(v.decode())}
    sc=V["scope"](I,scope,callers,q["accepted_guard"])
    sc["complete_all_actual_callers"]={n:callers[n]for n in targets|{"classnd3595_previous_classnll3410_nll","classnd3595_previous_classweight3471_nll"}}
    sc["original14_guard_partitions_whole_bytes_preserved"]=q["accepted_guard"]
    sc["reader19_alpha_equal_original_guard_accessor"]=True
    newunit=unit;effects={};changes={};beforepins={};afterpins={}
    for name in sorted(targets):
        before=rd(q["targets"][name]);assert before==current[name]==parsed["definitions"][name]
        after,inv=T["transform"](I,name,before.decode());new=after.encode()
        proof=V["verify"](I,name,before.decode(),after,helper.decode(),parsed["signatures"])
        assert inv["whole_before"].encode()==before and inv["whole_after"].encode()==new
        assert newunit.count(before)==1;newunit=newunit.replace(before,new,1)
        beforepins[name]=put("functions/before/"+name+".hepta",before)
        afterpins[name]=put("functions/after/"+name+".hepta",new)
        effects[name]=proof;changes[name]=inv
    hpin=put("functions/existing/"+helper_name+".hepta",helper)
    afterparsed=P["parse_source"](newunit,unit=True)
    assert afterparsed["signatures"]==parsed["signatures"]and afterparsed["imports"]==parsed["imports"]and afterparsed["exports"]==parsed["exports"]
    assert set(afterparsed["definitions"])==set(parsed["definitions"])and {n for n,b in parsed["definitions"].items()if afterparsed["definitions"][n]!=b}==targets
    assert afterparsed["blocks"]==parsed["blocks"]==1029 and afterparsed["instructions"]==4790
    assert len(afterparsed["signatures"])==225 and len(afterparsed["definitions"])==113
    for n in targets:
        assert set(afterparsed["calls"][n])-set(parsed["calls"][n])=={helper_name}
    assert parsed["definitions"][helper_name]==afterparsed["definitions"][helper_name]
    backunit=newunit
    for name in reversed(sorted(targets)):
        a=changes[name]["whole_after"].encode();b=changes[name]["whole_before"].encode()
        assert backunit.count(a)==1;backunit=backunit.replace(a,b,1)
    assert backunit==unit
    updated=dict(current)
    for n,v in changes.items():updated[n]=v["whole_after"].encode()
    assert {n for n in current if updated[n]!=current[n]}==targets
    newruntime=render(rfr,updated);backruntime=newruntime
    for n in reversed(sorted(targets)):
        a=changes[n]["whole_after"].encode();b=changes[n]["whole_before"].encode()
        assert backruntime.count(a)==1;backruntime=backruntime.replace(a,b,1)
    assert backruntime==runtime
    assert newunit[:newunit.index(b"fn ")]==unit[:unit.index(b"fn ")]
    def imports_calls(b):
        return sum(n.decode()in parsed["imports"]for n in re.findall(rb' = call\([^\n]*\) \{"function":"(\w+)"\}',b))
    assert imports_calls(newunit)-imports_calls(unit)==-3
    scope_files={n:put("scope/"+n+".hepta",b.encode())for n,b in sorted(scope.items())}
    ub=put("units/before/scan3920v1_19.hepta",unit);ua=put("units/after/scan3920v1_19.hepta",newunit)
    scopep=outj("COMPLETE_CALLER_GUARDED_SCOPE.json",sc)
    ep=outj("FINITE_ALL_U64_FULL_FUNCTION_EFFECTS.json",effects)
    invp=outj("THREE_LITERAL_SPLICES_AND_WHOLE_FUNCTION_INVERSES.json",changes)
    up=outj("COMPLETE_OWNER19_INVERSE_AND_LIMITS.json",dict(before=ub,after=ua,whole_before=unit.decode(),whole_after=newunit.decode(),
        changed_functions=sorted(targets),whole_functions=changes,all111_other_bodies_equal=True,all_signatures_imports_exports_preserved=True,
        old_runtime=pin(runtime),new_runtime=pin(newruntime),full_unit_and_aggregate_reverse_exact=True,all14_limits=P["LIMITS"],
        owner_counts_before=dict(functions=113,signatures=225,blocks=1029,instructions=4820),
        owner_counts_after=dict(functions=113,signatures=225,blocks=1029,instructions=4790)))
    history=rd(IN["prior_failure_and_complete_repair"])
    historypin=put("ORIGINAL_INTAKE_FAILURE_AND_COMPLETE_REPAIR.json",history)
    guardpin=put("ORIGINAL_ACCEPTED14_PARTITION_GUARD_PROOF.json",guard_bytes)
    ip=outj("ALL_INPUTS.json",inputs)
    rp=outj("REPORT.json",dict(status="PASS_FINITE_TWO_NLL_THREE_EXISTING_DIMENSION_SITES",controller=cp,request=qp,
        transform=tp,verifier=vp,typed_parser=Ip,before=beforepins,after=afterpins,existing_helper=hpin,
        full_effects=ep,full_function_inverse=invp,full_owner_inverse=up,scope=scopep,complete_scope_functions=scope_files,
        accepted_guard=guardpin,unit_before=ub,unit_after=ua,original_static4402=F["plan"],
        previous_intake=q["intake"],prior_failure=historypin,all_inputs=ip,
        owner="scan3920v1_19",functions=4402,definitions=113,signatures=225,instructions_before=4820,instructions_after=4790,
        changed_whole_functions=sorted(targets),changed_regions=3,instruction_delta=-30,
        source_bytes_before=len(unit),source_bytes_after=len(newunit),source_byte_delta=len(newunit)-len(unit),
        external_call_site_delta=-3,no_new_helper_import_export_ABI=True,
        existing_cascade_nine_site_proposal_untouched=True,weighted_admit_unchanged=True,
        actual_source4402_untouched=True,no_source_cold_link_native_Torch=True,
        machine_text_delta=None,object_delta=None,image_delta=None,common_deficit_bytes_still=86016))
    print(json.dumps(dict(status="PASS_FINITE_TWO_NLL_THREE_EXISTING_DIMENSION_SITES",report=rp,controller=cp,request=qp,
      transform=tp,verifier=vp,typed_parser=Ip,before=beforepins,after=afterpins,effect=ep,scope=scopep,unit_before=ub,unit_after=ua,
      instruction_delta=-30,source_byte_delta=len(newunit)-len(unit),external_call_site_delta=-3),sort_keys=True),flush=True)
try:main()
except BaseException as e:
    outj("FAILURE.json",dict(error=repr(e),traceback=traceback.format_exc(),inputs=inputs));raise
