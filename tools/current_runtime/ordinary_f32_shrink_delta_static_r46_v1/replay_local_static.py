#!/usr/bin/env python3
"""Finite Shrink SSA-delta replay. Local static checks only; no compiler or native execution."""
import argparse,ast,copy,hashlib,json,os,re,stat,sys
from pathlib import Path
NAME="capacity_f32_elu_celu_gelu_forward_r46_v1"
LIMITS={"source_bytes":1048576,"object_bytes":1048576,"functions":256,"blocks":2560,"blocks_per_function":256,"instructions":8192,"parameters":16,"results":3,"objects":64,"link_bytes":33554432,"image_bytes":16777216,"stack_path_bytes":8384512,"stack_bytes":8388608,"stack_reserve_bytes":4096}
ROOT=Path(__file__).resolve().parent
def need(x,m):
    if not x:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode()
def unique(pairs):
    d={}
    for k,v in pairs:need(k not in d,"duplicate JSON key");d[k]=v
    return d
def js(b):return json.loads(b,object_pairs_hook=unique)
def read(p):
    need(not p.is_symlink(),"symlink")
    with p.open("rb")as f:
        a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular input")
        b=f.read();z=os.fstat(f.fileno())
    need((a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns),"input changed")
    return b
def pure_parser(raw):
    constants={"SUPPORT","LIMITS","NAME","HEADER","CALL"};functions={"require","sha","signature","parse_source"};nodes=[]
    for n in ast.parse(raw.decode()).body:
        if isinstance(n,ast.Assign)and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)and n.targets[0].id in constants:nodes.append(n)
        elif isinstance(n,ast.FunctionDef)and n.name in functions:nodes.append(n)
    need({n.targets[0].id for n in nodes if isinstance(n,ast.Assign)}==constants,"parser constants")
    need({n.name for n in nodes if isinstance(n,ast.FunctionDef)}==functions,"parser functions")
    e={"re":re,"hashlib":hashlib};exec(compile(ast.Module(body=nodes,type_ignores=[]),"<original-pure-parser>","exec"),e)
    need(e["LIMITS"]==LIMITS,"fourteen original limits");return e
def splices(before,after,rows):
    s=before
    for r in rows:
        i=r["start"];a=r["whole_before"];b=r["whole_after"]
        need(s[i:i+len(a)]==a,"forward splice");s=s[:i]+b+s[i+len(a):]
    need(s==after,"whole forward")
    for r in reversed(rows):
        i=r["start"];a=r["whole_before"];b=r["whole_after"]
        need(s[i:i+len(b)]==b,"reverse splice");s=s[:i]+a+s[i+len(b):]
    need(s==before,"whole reverse")
def leaves(before,after,rows):
    x=js(before.encode());y=js(after.encode());z=copy.deepcopy(x)
    def setone(p,a,b):
        q=z
        for k in p[:-1]:q=q[k]
        need(q[p[-1]]==a,"leaf preimage");q[p[-1]]=copy.deepcopy(b)
    for e in rows:setone(e["path"],e["before"],e["after"])
    need(z==y,"leaf forward")
    for e in reversed(rows):setone(e["path"],e["after"],e["before"])
    need(z==x,"leaf reverse")
def function_texts(raw):
    return {n.name:ast.get_source_segment(raw,n)for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--output",type=Path,required=True);args=ap.parse_args()
    need(not sys.flags.optimize,"assertions required")
    out=args.output.resolve();need(out!=ROOT and ROOT not in out.parents and not out.exists(),"fresh output outside package required")
    lock=js(read(ROOT/"LOCK.json"));need(lock["schema"]=="heptatorch.shrink.delta.local-static-package.v1","schema")
    got=set()
    for p in ROOT.rglob("*"):
        need(not p.is_symlink(),"symlink member")
        if p.is_file():got.add(p.relative_to(ROOT).as_posix())
    need(got==set(lock["files"])|{"LOCK.json"},"complete package inventory")
    raws={}
    for rel,e in lock["files"].items():
        p=Path(rel);need(not p.is_absolute()and ".."not in p.parts and str(p)==rel,"relative member")
        b=read(ROOT/p);need(pin(b)==e,"member pin: "+rel);raws[rel]=b
    need(lock["limits"]==LIMITS,"limits")
    T={};V={};exec(compile(raws["TRANSFORM.py"],"<original-transform>","exec"),T);exec(compile(raws["INDEPENDENT_VERIFIER.py"],"<original-verifier>","exec"),V)
    before=raws["functions/before/"+NAME+".hepta"];after=raws["functions/after/"+NAME+".hepta"]
    need(pin(before)==dict(bytes=12138,sha256="e2846c22caef59e19200fce046d0d1ff9dcdb0e1ead9e0711f2c025ca87b9d35"),"whole before")
    need(pin(after)==dict(bytes=12065,sha256="fd76345834be3b97dd74440dbe84fd37293a3035e20f0142d513fa79a25078f8"),"whole after")
    new,edits=T["transform"](before.decode());need(new.encode()==after,"transform replay")
    effect=V["verify"](before.decode(),after.decode());need(enc(effect)==raws["FINITE_ALL_U64_EFFECT_PROOF.json"],"entire original proof bytes")
    inverse=js(raws["evidence/WHOLE_FUNCTION_INVERSE.json"])
    need(inverse["whole_before"].encode()==before and inverse["whole_after"].encode()==after,"whole inverse endpoints")
    need(inverse["three_sequential_exact_splices"]==edits and len(edits)==3,"three exact edits");splices(before.decode(),after.decode(),edits)
    need(effect["fixed_kind_assumption_used"]is False and effect["read_stability_assumption_used"]is False,"no extra assumptions")
    need(effect["all_u64_inputs_arbitrary"]and effect["all_opaque_results_arbitrary"],"arbitrary values")
    need(effect["maximum_parameters"]==14 and effect["parameter_limit"]==16,"parameter limit")
    need(effect["external_call_instruction_count_unchanged"]==21 and len(effect["original_and_new_ordered_events"])==5,"ordered effects")
    UB=raws["units/before/scan3920v1_16.hepta"];UA=raws["units/after/scan3920v1_16.hepta"]
    need(UB.count(before)==UA.count(after)==1 and UB.replace(before,after)==UA and UA.replace(after,before)==UB,"whole unit two-way inverse")
    P=pure_parser(raws["reference/build.py"]);B=P["parse_source"](UB,unit=True);A=P["parse_source"](UA,unit=True)
    for k in("signatures","imports","exports","calls"):need(B[k]==A[k],"unchanged "+k)
    need(list(B["signatures"])==list(A["signatures"])and list(B["imports"])==list(A["imports"]),"ordinals")
    need({n:b for n,b in B["definitions"].items()if n!=NAME}=={n:b for n,b in A["definitions"].items()if n!=NAME},"other 114 bodies")
    need(B["definitions"][NAME]==before and A["definitions"][NAME]==after,"target body")
    need(len(B["definitions"])==len(A["definitions"])==115 and len(B["signatures"])==len(A["signatures"])==214,"owner counts")
    need(B["blocks"]==A["blocks"]==1076 and B["instructions"]==4097 and A["instructions"]==4095,"block/instruction counts")
    ct=js(raws["evidence/SOURCE_CONTRACT.json"]);need(ct["helper"]is None and ct["target"]==NAME and ct["limits"]==LIMITS,"existing helper contract")
    for label,raw,p in(("before",UB,B),("after",UA,A)):
        need(ct[label]["whole"]==pin(raw),"whole unit contract")
        need(ct[label]["counts"]==dict(functions=p["functions"],signatures=len(p["signatures"]),blocks=p["blocks"],instructions=p["instructions"],source_bytes=len(raw)),"unit counts")
    scope=js(raws["evidence/CURRENT_PREIMAGE_AND_SCOPE.json"]);oldscope=js(raws["evidence/ORIGINAL_F32_CALLER_SCOPE.json"])
    need(scope["all14_limits"]==LIMITS and len(scope["complete_current_scope_bodies"])==14,"current scope")
    bodies={}
    for n,e in scope["complete_current_scope_bodies"].items():
        b=raws["scope/"+n+".hepta"];need(pin(b)=={k:e[k]for k in("bytes","sha256")},"scope pin");bodies[n]=b
        if n in B["definitions"]:need(b==B["definitions"][n],"scope owner")
        if n not in(NAME,"native_f32_shrink"):need(pin(b)=={k:oldscope["functions"][n][k]for k in("bytes","sha256")},"accepted unchanged scope")
    def callers(target):
        p=re.compile(rb' = call\([^\n]*\) \{"function":"'+target.encode()+rb'"\}')
        return {n:len(p.findall(b))for n,b in B["definitions"].items()if p.search(b)}
    need(callers(NAME)==scope["target_actual_callers"],"owner-local helper callers")
    for target,hits in scope["complete_upstream_callers"].items():
        need(callers(target)==hits and len(hits)==1 and next(iter(hits.values()))==1,"owner-local upstream")
        caller=next(iter(hits));need(oldscope["paths"][target]["only_actual_caller"]==caller and oldscope["paths"][target]["real_valid_f32_success_required"],"accepted guard contract")
        need(b'"function":"valid_f32"'in bodies[caller],"unchanged actual guard")
    mi=js(raws["evidence/COMPLETE_CONTROLLER_REQUEST_LAUNCH_INVERSE.json"]);m=mi["controller"]
    need(len(m["sequential_edits"])==7,"measurement seven adaptations");splices(m["whole_original"],m["whole_adapted"],m["sequential_edits"])
    bf=function_texts(m["whole_original"]);af=function_texts(m["whole_adapted"])
    need(set(bf)==set(af)==set(mi["all_original_functions_whole_equal"]),"eleven utilities")
    for n,e in mi["all_original_functions_whole_equal"].items():need(bf[n]==af[n]and pin(bf[n].encode())==e,"utility bytes: "+n)
    for k,count in(("request",20),("launch",3)):
        v=mi[k];need(len(v["leaf_edits"])==count,"complete metadata edits");leaves(v["whole_original"],v["whole_adapted"],v["leaf_edits"])
    need(m["whole_adapted"].encode()==raws["evidence/MEASUREMENT_CONTROLLER.py"],"measurement controller endpoint")
    mq=js(mi["request"]["whole_adapted"].encode());need(mq["limits"]==LIMITS and mq["timeout_seconds_per_tool"]==120,"original measurement limits")
    history=js(raws["HISTORY.json"]);need(history["original_job_count"]==3 and history["original_failure_count"]==0,"complete finite history")
    for row in history["jobs"]:
        req=js(raws[row["files"]["request.json"]]);ex=js(raws[row["files"]["exit.json"]]);w=js(raws[row["files"]["exit.witness.json"]]);api=js(raws[row["api_status"]])
        need(req["job_id"]==ex["job_id"]==api["job_id"]and req["launch_nonce"]==ex["launch_nonce"]==api["launch_nonce"],"consistent public identity")
        need(api["state"]=="succeeded"and api["exit_code"]==ex["exit_code"]==0,"original success")
        need(api["output_complete"]and api["output_durable"]and api["terminal_publication_confirmed"]and not api["timed_out"]and not api["cancelled"],"complete original terminal")
        need(len(raws[row["files"]["stdout.log"]])==row["stdout_bytes"]and len(raws[row["files"]["stderr.log"]])==row["stderr_bytes"]==0,"complete original streams")
        need(isinstance(w,dict)and w,"complete witness retained")
    measured=js(raws["OBJECT_MEASUREMENTS.json"])
    need(measured["kind"]=="HISTORICAL_TWO_OBJECT_MEASUREMENT_INDEPENDENTLY_READ"and measured["original14_limits"]==LIMITS,"measurement boundary")
    need(measured["text_bytes_delta"]==measured["object_bytes_delta"]==-24,"independent measured deltas")
    need(measured["before"]["object"]["bytes"]==458496 and measured["after"]["object"]["bytes"]==458472,"object sizes")
    need(measured["before"]["elf"]["text_bytes"]==362515 and measured["after"]["elf"]["text_bytes"]==362491,"text sizes")
    need(measured["before"]["elf"]["relocations"]==measured["after"]["elf"]["relocations"]==432,"relocations")
    need(measured["link_image_delta"]is None and measured["behavior_qualification"]is False,"no link/behavior inference")
    original=js(raws["evidence/ORIGINAL_MEASUREMENT_REPORT.json"])
    need(original["text_bytes_delta"]==original["object_bytes_delta"]==-24,"original result")
    for side in("before","after"):
        need({k:original["products"][side]["object"][k]for k in("bytes","sha256")}==measured[side]["object"],"original whole object pin")
        need(original["products"][side]["elf"]["text_bytes"]==measured[side]["elf"]["text_bytes"],"independent ELF size")
    origins=js(raws["ORIGIN_INDEX.json"])
    for rel,e in origins["members"].items():
        need(pin(raws[rel])==e["public_pin"],"origin correspondence")
        if e["byte_identity_preserved"]:need(e["original_content_pin"]==e["public_pin"],"raw code/proof identity")
    report=dict(schema="heptatorch.shrink.delta.local-static-result.v1",status="PASS_LOCAL_STATIC_SHRINK_DELTA_REPLAY",
      whole_function_three_splices_both_directions=True,whole_owner16_inverse_both_directions=True,
      original_effect_entire_bytes_reproduced=True,arbitrary_u64_and_opaque_results=True,
      scope_body_count=14,owner_definitions=115,owner_signatures=214,owner_blocks=1076,
      owner_instructions_before=4097,owner_instructions_after=4095,selected_block_parameters=14,
      original14_limits=LIMITS,original_eleven_measurement_utilities_byte_identical=True,
      historical_object_text_delta=-24,historical_object_file_delta=-24,historical_measurement_reexecuted=False,
      original_common_image_deficit_bytes=86016,image_delta=None,new_source_admission=False,new_cold_build=False,
      new_native_or_Torch=False,behavior_qualification=False,complete_82_14_ancestor_gate_replayed=False,
      scope="local finite helper and owner16 checks only")
    out.mkdir(parents=True,exist_ok=False);(out/"FINITE_ALL_U64_EFFECT_PROOF.json").write_bytes(enc(effect));(out/"REPORT.json").write_bytes(enc(report))
    for rel,e in lock["files"].items():need(pin(read(ROOT/rel))==e,"input changed after replay")
    print(json.dumps(dict(status=report["status"],report=pin(enc(report)),original_effect_bytes_reproduced=True,actual_objects_recompiled=False),sort_keys=True))
if __name__=="__main__":main()
