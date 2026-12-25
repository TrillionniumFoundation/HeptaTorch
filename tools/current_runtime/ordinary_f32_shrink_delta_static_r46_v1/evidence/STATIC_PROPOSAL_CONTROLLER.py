import ast,hashlib,json,re,sys,traceback
from pathlib import Path
q=json.loads(sys.stdin.buffer.read())
O=Path(q["output"]);assert not O.exists();O.mkdir(parents=True)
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
def main():
    C=put("CONTROLLER.py",q["program"].encode())
    Tpin=put("TRANSFORM.py",q["transform"].encode());Vpin=put("INDEPENDENT_VERIFIER.py",q["verifier"].encode())
    RQ=outj("REQUEST.json",{k:v for k,v in q.items()if k not in("program","transform","verifier")})
    T={};V={};exec(compile(q["transform"],Tpin["path"],"exec"),T);exec(compile(q["verifier"],Vpin["path"],"exec"),V)
    FIX=q["fixed"];SH=js(FIX["static_handoff"]);PLAN=js(FIX["plan"]);D=js(FIX["direct_inverse"]);PS=js(FIX["actual_common_source"])
    assert SH["plan"]==FIX["plan"]and SH["complete_seven_direct_inverses"]==FIX["direct_inverse"]
    assert PLAN["final82"]==PLAN["stage"]["source82_after"]and PLAN["functions"]==4402
    assert PLAN["actual_common4392"]==FIX["actual_common_source"]and PS["status"]=="PASS_SOURCE_ONLY"
    matches=[(kp,x)for kp,x in walk(D)if x.get("source82")==PS["after"]and x.get("client14")==PS["client_after"]and {"changed_functions","added_functions","full_framing","whole_nonfunction_files"}<=set(x)]
    assert len(matches)==1,[(p,list(x))for p,x in matches]
    rowpath,row=matches[0];assert row["complete_forward_and_inverse"]is True
    rr="tools/current_runtime/source/runtime.hepta";ur="tools/current_runtime/source/units/scan3920v1_16.hepta"
    old_runtime=rd(dict(path=str(Path(PS["candidate"])/rr),**PS["after"][rr]))
    old_unit=rd(dict(path=str(Path(PS["candidate"])/ur),**PS["after"][ur]))
    old_defs=defs(old_runtime);current=dict(old_defs)
    for n,e in row["changed_functions"].items():
        assert current[n]==e["whole_before"].encode()and pin(current[n])==e["before"]
        b=e["whole_after"].encode();assert pin(b)==e["after"];current[n]=b
    for n,e in row["added_functions"].items():
        assert n not in current;b=e["whole"].encode();assert pin(b)==e["pin"];current[n]=b
    rawfr=frame(old_runtime,old_defs);ufr=frame(old_unit,defs(old_unit))
    if rr in row["full_framing"]:assert row["full_framing"][rr]["before"]==rawfr;rawfr=row["full_framing"][rr]["after"]
    if ur in row["full_framing"]:assert row["full_framing"][ur]["before"]==ufr;ufr=row["full_framing"][ur]["after"]
    current_runtime=render(rawfr,current);unit=render(ufr,current)
    assert pin(current_runtime)==PLAN["final82"][rr]and pin(unit)==PLAN["final82"][ur]
    assert len(current)==4402 and len(defs(unit))==115
    # Restore the original complete aggregate and this owner solely from the same frozen row.
    back=dict(current)
    for n,e in row["added_functions"].items():assert back.pop(n)==e["whole"].encode()
    for n,e in row["changed_functions"].items():assert back[n]==e["whole_after"].encode();back[n]=e["whole_before"].encode()
    assert back==old_defs
    bfr=row["full_framing"].get(rr,{"before":rawfr})["before"];bufr=row["full_framing"].get(ur,{"before":ufr})["before"]
    assert render(bfr,back)==old_runtime and render(bufr,back)==old_unit
    name=T["NAME"];before=rd(FIX["function_before"]);assert current[name]==before and defs(unit)[name]==before
    screen_nan=rd(FIX["screen_nan"]);assert current["capacity_f32_nan_prelu_output_body_r46_v1"]==screen_nan
    scope_raw=rd(FIX["original_scope"]);scope=json.loads(scope_raw)
    scope_bodies={};expected_changes={"capacity_f32_elu_celu_gelu_forward_r46_v1","native_f32_shrink"}
    for n,e in scope["functions"].items():
        original=rd(e)
        if n not in expected_changes:assert current[n]==original,(n,"accepted guard/caller changed")
        scope_bodies[n]=current[n]
    shrink=rd(FIX["shrink_wrapper"]);assert scope_bodies["native_f32_shrink"]==shrink
    expected={"native_f32_celu","native_f32_gelu","native_parameterized_elu","native_f32_shrink"}
    callpattern=re.compile(r' = call\([^\n]*\) \{"function":"'+re.escape(name)+r'"\}')
    callers={n:len(callpattern.findall(b.decode()))for n,b in current.items()if callpattern.search(b.decode())}
    assert set(callers)==expected and set(callers.values())=={1}
    accepted_upstream={"native_f32_celu":"gelu_previous_parameterized_unary","native_f32_gelu":"rrelu_previous_parameterized_unary","native_parameterized_elu":"softplus_previous_parameterized_unary","native_f32_shrink":"native_parameterized_threshold_unary"}
    upstream={}
    for target,caller in accepted_upstream.items():
        pat=re.compile(r' = call\([^\n]*\) \{"function":"'+re.escape(target)+r'"\}')
        hits={n:len(pat.findall(b.decode()))for n,b in current.items()if pat.search(b.decode())}
        assert set(hits)=={caller}and hits[caller]==1,(target,hits)
        assert scope["paths"][target]["only_actual_caller"]==caller and scope["paths"][target]["real_valid_f32_success_required"]is True
        assert '"function":"valid_f32"'in current[caller].decode()
        upstream[target]=hits
    after,edits=T["transform"](before.decode());after=after.encode();proof=V["verify"](before.decode(),after.decode())
    assert len(before)==12138 and len(after)==12065 and len(edits)==3
    nan_screen=V["dead_parameters"](V["parse"](screen_nan.decode()));assert not nan_screen["dead"]and not proof["before_dead_parameter_screen"]["dead"]
    assert unit.count(before)==1;newunit=unit.replace(before,after)
    assert newunit.count(after)==1 and newunit.replace(after,before)==unit
    P=parser(rd(FIX["builder"]),FIX["builder"]["path"]);UB=P["parse_source"](unit,unit=True);UA=P["parse_source"](newunit,unit=True)
    assert UB["signatures"]==UA["signatures"]and UB["imports"]==UA["imports"]and UB["exports"]==UA["exports"]and UB["calls"]==UA["calls"]
    assert {n:b for n,b in UB["definitions"].items()if n!=name}=={n:b for n,b in UA["definitions"].items()if n!=name}
    assert UB["instructions"]==4097 and UA["instructions"]==4095 and UB["blocks"]==UA["blocks"]==1076
    assert len(UB["definitions"])==len(UA["definitions"])==115 and len(UB["signatures"])==len(UA["signatures"])==214
    assert P["LIMITS"]==PLAN["all14_original_limits"]and P["LIMITS"]["parameters"]==16
    bo=put("functions/before/"+name+".hepta",before);ao=put("functions/after/"+name+".hepta",after)
    ub=put("units/before/scan3920v1_16.hepta",unit);ua=put("units/after/scan3920v1_16.hepta",newunit)
    sb={n:put("scope/"+n+".hepta",b)for n,b in scope_bodies.items()}
    prior_scope=put("scope/ORIGINAL_F32_CALLER_SCOPE.json",scope_raw)
    ep=outj("FINITE_ALL_U64_EFFECT_PROOF.json",proof)
    inv=outj("WHOLE_FUNCTION_INVERSE.json",dict(before=bo,after=ao,whole_before=before.decode(),whole_after=after.decode(),three_sequential_exact_splices=edits,full_forward_and_reverse=True))
    facts=dict(static_final4402_plan=FIX["plan"],direct_inverse=FIX["direct_inverse"],selected_common_inverse_key_path=list(rowpath),
      original_common_source=FIX["actual_common_source"],current_runtime=pin(current_runtime),current_unit=pin(unit),runtime_and_owner_exact_static_pin=True,
      target_actual_callers=callers,complete_upstream_callers=upstream,original_scope=prior_scope,complete_current_scope_bodies=sb,
      accepted_original_guard_paths_preserved=True,all_other_current_functions_unchanged_by_proposal=True,screen_nan_unchanged=FIX["screen_nan"],
      nan_dead_parameter_screen=nan_screen,original_target_dead_parameter_screen=proof["before_dead_parameter_screen"],
      target_complete_body_from_frozen_current_runtime=True,all14_limits=P["LIMITS"],no_runtime_memory_or_new_gate_executed=True)
    sp=outj("CURRENT_PREIMAGE_AND_SCOPE.json",facts)
    report=dict(status="PASS_FINITE_STATIC_EXISTING_SHRINK_DELTA_REUSE_ONLY",controller=C,request=RQ,transform=Tpin,verifier=Vpin,
      function_before=bo,function_after=ao,unit_before=ub,unit_after=ua,effect=ep,whole_inverse=inv,scope=sp,
      instruction_delta=-2,source_byte_delta=-73,added_block_parameter_count=1,changed_block_count=2,unchanged_block_count=17,
      selected_block_parameters_before=13,selected_block_parameters_after=14,parameter_limit=16,
      owner="scan3920v1_16",owner_definitions=115,owner_signatures=214,owner_instructions_before=4097,owner_instructions_after=4095,owner_blocks=1076,
      no_new_import_export_helper_or_ABI=True,all_memory_calls_checked_FP_and_failures_preserved=True,
      machine_text_delta=None,object_delta=None,image_delta=None,source_admission_executed=False,cold_or_native_executed=False,
      actual4402_source_untouched=True,original_common_image_deficit_bytes=86016,input_pins=inputs)
    rp=outj("REPORT.json",report)
    print(json.dumps(dict(status=report["status"],report=rp,controller=C,request=RQ,transform=Tpin,verifier=Vpin,before=bo,after=ao,effect=ep,whole_inverse=inv,scope=sp,unit_before=ub,unit_after=ua),sort_keys=True),flush=True)
try:main()
except BaseException as e:
    outj("FAILURE.json",dict(exception=repr(e),traceback=traceback.format_exc(),input_pins=inputs,no_new_source_cold_native=True))
    raise
