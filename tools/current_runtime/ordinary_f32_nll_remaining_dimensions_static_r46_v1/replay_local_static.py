#!/usr/bin/env python3
"""Finite NLL dimension-helper replay. Static checks only; no compiler, link or native execution."""
import argparse,ast,copy,hashlib,json,os,re,stat,sys,types
from pathlib import Path
NAMES=["classnll3410_forward_none","classweight3471_forward_reduced"]
HELPER="capacity_f32_nll_dimensions_r46_v1"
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
def module(raw,label):
    tree=ast.parse(raw.decode())
    need(all(isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef,ast.ClassDef,ast.Assign,ast.AnnAssign,ast.Expr))for n in tree.body),"definition module")
    for n in tree.body:
        if isinstance(n,ast.Expr):need(isinstance(n.value,ast.Constant)and isinstance(n.value.value,str),"definition expression")
    m=types.ModuleType(label);exec(compile(raw,"<"+label+">","exec"),m.__dict__);return m
def complete_literals(before,after,rows):
    s=before
    for e in rows:
        i=e["old_offset"];a=e["whole_before"];b=e["whole_after"]
        need(s[i:i+len(a)]==a,"literal preimage");s=s[:i]+b+s[i+len(a):]
    need(s==after,"full literal forward")
    for e in reversed(rows):
        i=e["old_offset"];a=e["whole_before"];b=e["whole_after"]
        need(s[i:i+len(b)]==b,"reverse literal preimage");s=s[:i]+a+s[i+len(b):]
    need(s==before,"full literal reverse")
def complete_leaves(before,after,rows):
    x=js(before.encode());y=js(after.encode())
    def apply(z,forward):
        z=copy.deepcopy(z)
        for e in rows:
            a,b=(e["whole_before"],e["whole_after"])if forward else(e["whole_after"],e["whole_before"]);p=e["key_path"]
            if not p:need(z==a,"root preimage");z=copy.deepcopy(b);continue
            t=z
            for k in p[:-1]:t=t[k]
            need(t[p[-1]]==a,"leaf preimage");t[p[-1]]=copy.deepcopy(b)
        return z
    need(apply(x,True)==y and apply(y,False)==x,"full metadata inverse")
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--output",type=Path,required=True);args=ap.parse_args()
    need(not sys.flags.optimize,"assertions required")
    out=args.output.resolve();need(out!=ROOT and ROOT not in out.parents and not out.exists(),"fresh output outside package required")
    lock=js(read(ROOT/"LOCK.json"));need(lock["schema"]=="heptatorch.nll.remaining.dimensions.local-static-package.v1","schema")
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
    I=module(raws["READBUF_TYPED_PARSER.py"],"original-typed-parser")
    T=module(raws["TRANSFORM.py"],"original-transform");V=module(raws["INDEPENDENT_VERIFIER.py"],"original-verifier")
    UB=raws["units/before/scan3920v1_19.hepta"];UA=raws["units/after/scan3920v1_19.hepta"]
    need(pin(UB)==dict(bytes=419478,sha256="60b39adea340158b6810fc461bb9ed107d5e78580fa206a69a71c7690f14ed9d"),"complete owner before")
    need(pin(UA)==dict(bytes=418310,sha256="28b701f94520447db47f73d54ffc4609b498da770f366be5a68e4e979c08b647"),"complete owner after")
    P=pure_parser(raws["reference/build.py"]);B=P["parse_source"](UB,unit=True);A=P["parse_source"](UA,unit=True)
    for k in("signatures","imports","exports"):need(B[k]==A[k],"unchanged "+k)
    need(list(B["signatures"])==list(A["signatures"])and list(B["imports"])==list(A["imports"]),"ordinals")
    need(set(B["definitions"])==set(A["definitions"]),"no new definitions")
    need({n for n,b in B["definitions"].items()if A["definitions"][n]!=b}==set(NAMES),"exact changed bodies")
    need(all(A["calls"].get(n,[])==v for n,v in B["calls"].items()if n not in NAMES),"other calls")
    helper=raws["functions/existing/"+HELPER+".hepta"]
    need(pin(helper)==dict(bytes=1094,sha256="b9df84e31fff8864fd0ef56c3a04b66a5133606caccbeadcd24fa33770254c0f"),"existing helper")
    need(B["definitions"][HELPER]==A["definitions"][HELPER]==helper,"unchanged helper")
    inverse=js(raws["THREE_LITERAL_SPLICES_AND_WHOLE_FUNCTION_INVERSES.json"]);effects={};unit=UB;regions=0
    for name in NAMES:
        before=raws["functions/before/"+name+".hepta"];after=raws["functions/after/"+name+".hepta"]
        need(B["definitions"][name]==before and A["definitions"][name]==after,"whole target")
        new,inv=T.transform(I,name,before.decode());need(new.encode()==after and inv==inverse[name],"original transform/inverse")
        effects[name]=V.verify(I,name,before.decode(),after.decode(),helper.decode(),B["signatures"])
        need(effects[name]["duplicate96_calls_separate"]and effects[name]["no_read_stability_or_fixed_rank_assumption"],"independent arbitrary reads")
        need(effects[name]["all_checked_FP_read_write_Saved_and_errors_same_order"],"ordered whole-body effects")
        need(set(A["calls"][name])-set(B["calls"][name])=={HELPER},"only existing helper call")
        regions+=len(inv["edits"]);need(unit.count(before)==1,"whole function preimage");unit=unit.replace(before,after,1)
    need(regions==3 and unit==UA,"three regions and whole owner forward")
    for name in reversed(NAMES):
        before=B["definitions"][name];after=A["definitions"][name];need(unit.count(after)==1,"whole function inverse preimage");unit=unit.replace(after,before,1)
    need(unit==UB,"whole owner reverse")
    need(enc(effects)==raws["FINITE_ALL_U64_FULL_FUNCTION_EFFECTS.json"],"entire original effect bytes")
    need(sum(len(e["blocks"])for e in effects.values())==11,"eleven full blocks")
    need(sum(e["old_instructions"]for e in effects.values())==108 and sum(e["new_instructions"]for e in effects.values())==78,"full-body instruction counts")
    need(len(B["definitions"])==len(A["definitions"])==113 and len(B["signatures"])==len(A["signatures"])==225,"owner counts")
    need(B["blocks"]==A["blocks"]==1029 and B["instructions"]==4820 and A["instructions"]==4790,"owner counts")
    scope=js(raws["evidence/COMPLETE_CALLER_GUARDED_SCOPE.json"]);sb={}
    for rel,b in raws.items():
        if rel.startswith("scope/")and rel.endswith(".hepta"):sb[Path(rel).stem]=b.decode()
    need(len(sb)==11,"complete finite scope")
    replay=V.scope(I,sb,scope["complete_all_actual_callers"],scope["accepted_original_guard_receipt"])
    for k,v in replay.items():need(js(enc(v))==scope[k],"original caller contract: "+k)
    need(scope["not_self_guarded_callees"]and scope["original_Long_target_and_weight_contracts_unchanged"],"bounded original caller route")
    for n,t in sb.items():
        if n in B["definitions"]:need(t.encode()==B["definitions"][n],"scope current body")
    for target,hits in scope["complete_all_actual_callers"].items():
        p=re.compile(rb' = call\([^\n]*\) \{"function":"'+target.encode()+rb'"\}')
        local={n:len(p.findall(b))for n,b in B["definitions"].items()if p.search(b)}
        need(local==hits,"actual owner-local caller closure")
    guard=js(raws["ORIGINAL_ACCEPTED14_PARTITION_GUARD_PROOF.json"])
    need(guard["status"]=="PASS_EXACT_SELF_F32_RANK0_TO4_GUARD_CLOSURE","accepted original guard")
    need(len(guard["valid_f32_full_four_return_partitions"])==4 and len(guard["valid_full_eight_return_partitions"])==8 and len(guard["terror_all_status_zero_nonzero_cases"])==2,"all fourteen original partitions")
    for n in("valid","valid_f32"):need(guard["whole_guards"][n]==sb[n],"original complete guard body")
    need(guard["whole_guards"]["r43_local_getw_scan3920v1_16"].replace("fn r43_local_getw_scan3920v1_16(","fn r43_local_getw_scan3920v1_19(",1)==sb["r43_local_getw_scan3920v1_19"],"identical word-accessor body")

    ct=js(raws["evidence/SOURCE_CONTRACT.json"]);need(ct["targets"]==NAMES and ct["helper"]==HELPER and ct["limits"]==LIMITS,"existing helper contract")
    for side,raw,p in(("before",UB,B),("after",UA,A)):
        need(ct[side]["whole"]==pin(raw),"unit contract")
        need(ct[side]["counts"]==dict(functions=p["functions"],signatures=len(p["signatures"]),blocks=p["blocks"],instructions=p["instructions"],source_bytes=len(raw)),"unit counts")
        need(ct[side]["target_calls"]=={n:sorted(p["calls"][n])for n in NAMES},"reversible call sets")
        calls=sum(n.decode()in p["imports"]for n in re.findall(rb' = call\([^\n]*\) \{"function":"(\w+)"\}',raw))
        need(calls==ct["external_call_sites"][side],"external call count")
    need(ct["external_call_sites"]=={"before":772,"after":769},"exact relocation counts")
    mi=js(raws["evidence/COMPLETE_CONTROLLER_REQUEST_CONTRACT_LAUNCH_INVERSES.json"]);m=mi["controller"]
    need(len(m["edits"])==9,"nine exact controller changes");complete_literals(m["whole_original"],m["whole_current"],m["edits"])
    bf=function_texts(m["whole_original"]);af=function_texts(m["whole_current"])
    need(bf==af and len(bf)==11 and set(bf)==set(mi["unchanged_whole_functions"]),"eleven unchanged functions")
    for n,e in mi["unchanged_whole_functions"].items():need(bf[n]==e["whole_original"]==e["whole_current"]and pin(bf[n].encode())=={k:e[k]for k in("bytes","sha256")},"utility bytes "+n)
    need(m["whole_current"].encode()==raws["evidence/MEASUREMENT_CONTROLLER.py"],"controller endpoint")
    for k in("request","contract","launch"):
        e=mi[k];complete_leaves(e["whole_original"],e["whole_current"],e["edits"])
    need(len(mi["request"]["edits"])==20 and len(mi["launch"]["edits"])==3,"twenty request and three launch changes")
    mq=js(mi["request"]["whole_current"].encode());ml=js(mi["launch"]["whole_current"].encode())
    need(mq["limits"]==LIMITS and mq["timeout_seconds_per_tool"]==120,"compiler limits")
    need(ml["stdin"]==mi["request"]["whole_current"]and ml["timeout_seconds"]==330 and ml["memory_max_bytes"]==4294967296,"exact stdin/resources")
    need(all(x["timeout_seconds"]==120 and x["env"]=={"PATH":""}for x in mq["requests"]),"both compiler contracts")
    failure=js(raws["evidence/PRESERVED_PREPARATION_FAILURE_AND_COMPLETE_REPAIR.json"]);pc=failure["controller"];s=pc["whole_original"]
    for e in pc["edits"]:need(s.count(e["before"])==1,"preparation repair preimage");s=s.replace(e["before"],e["after"],1)
    need(s==pc["whole_current"],"preparation repair forward")
    for e in reversed(pc["edits"]):need(s.count(e["after"])==1,"preparation repair reverse");s=s.replace(e["after"],e["before"],1)
    need(s==pc["whole_original"]and len(pc["edits"])==7,"seven preparation repairs")
    mm=failure["measurement_controller"];e=mm["edit"]
    need(mm["whole_original"].replace(e["before"],e["after"],1)==mm["whole_current"]and mm["whole_current"].replace(e["after"],e["before"],1)==mm["whole_original"],"call-set representation repair")
    need(mm["whole_current"]==m["whole_current"],"final measurement identity")
    intake=js(raws["evidence/ORIGINAL_INTAKE_FAILURE_AND_COMPLETE_REPAIR.json"]);ic=intake["whole_original_controller"]
    need(len(intake["controller_edits"])==3,"three intake corrections")
    for e in intake["controller_edits"]:need(ic.count(e["before"])==1,"intake preimage");ic=ic.replace(e["before"],e["after"],1)
    need(ic==intake["whole_current_controller"],"complete intake forward")
    for e in reversed(intake["controller_edits"]):need(ic.count(e["after"])==1,"intake reverse preimage");ic=ic.replace(e["after"],e["before"],1)
    need(ic==intake["whole_original_controller"]and intake["products_unchanged"]and intake["excluded_target_kept_as_current_scope"],"complete intake reverse")
    need(intake["original_status"]["exit_code"]==1 and intake["whole_current_request"]["excluded_imported_targets"]==["classweight3471_forward_none"],"preserved original intake failure")
    history=js(raws["HISTORY.json"]);need(history["original_job_count"]==6 and history["original_failure_count"]==2,"complete finite history")
    for row in history["jobs"]:
        arc=js(raws[row["archive"]]);files={n:t.encode()for n,t in arc["six_original_files_utf8"].items()}
        need(set(files)=={"request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"},"six original records")
        req=js(files["request.json"]);ex=js(files["exit.json"]);wi=js(files["exit.witness.json"]);api=arc["api_status"]
        need(req["job_id"]==ex["job_id"]==wi["job_id"]==api["job_id"],"consistent public job")
        need(req["launch_nonce"]==ex["launch_nonce"]==wi["launch_nonce"]==api["launch_nonce"],"consistent public nonce")
        need(api["exit_code"]==ex["exit_code"]==row["exit_code"]and api["state"]==("succeeded"if row["exit_code"]==0 else"failed"),"original outcome")
        need(api["output_complete"]and api["output_durable"]and api["terminal_publication_confirmed"]and not api["timed_out"]and not api["cancelled"],"full terminal")
        for stream in("stdout","stderr"):need(len(files[stream+".log"])==row[stream+"_bytes"]==ex["log_bytes"][stream]["stored"]==ex["log_bytes"][stream]["seen"],"full stream")
    measured=js(raws["OBJECT_MEASUREMENTS.json"]);original=js(raws["evidence/ORIGINAL_MEASUREMENT_REPORT.json"])
    need(measured["text_bytes_delta"]==-1299 and measured["object_bytes_delta"]==-1368,"actual object improvement")
    need(measured["before"]["object"]["bytes"]==567480 and measured["after"]["object"]["bytes"]==566112,"object sizes")
    need(measured["before"]["elf"]["text_bytes"]==459728 and measured["after"]["elf"]["text_bytes"]==458429,"text sizes")
    need(measured["before"]["elf"]["relocations"]==772 and measured["after"]["elf"]["relocations"]==769,"actual relocations")
    need(measured["link_image_delta"]is None and measured["behavior_qualification"]is False,"no image/behavior inference")
    need(original["text_bytes_delta"]==-1299 and original["object_bytes_delta"]==-1368,"original result")
    for side in("before","after"):
        need({k:original["products"][side]["object"][k]for k in("bytes","sha256")}==measured[side]["object"],"whole object pin")
        need(original["products"][side]["elf"]["text_bytes"]==measured[side]["elf"]["text_bytes"],"independent measured text")
    origins=js(raws["ORIGIN_INDEX.json"])
    for rel,e in origins["members"].items():
        need(pin(raws[rel])==e["public_pin"],"origin correspondence")
        if e["byte_identity_preserved"]:need(e["original_content_pin"]==e["public_pin"],"raw code/proof identity")
    report=dict(schema="heptatorch.nll.remaining.dimensions.local-static-result.v1",status="PASS_LOCAL_STATIC_NLL_REMAINING_DIMENSIONS_REPLAY",
      changed_functions=NAMES,three_regions_eleven_whole_blocks=True,whole_functions_and_owner19_inverse_both_directions=True,
      complete_original_effect_bytes_reproduced=True,three_times_five_ordered_calls=True,two_offset96_reads_independent=True,
      no_read_stability_or_fixed_rank_assumption=True,scope_body_count=11,original_caller_guarded_F32_rank_le2=True,
      owner_definitions=113,owner_signatures=225,owner_blocks=1029,owner_instructions_before=4820,owner_instructions_after=4790,
      original14_limits=LIMITS,original_eleven_measurement_utilities_byte_identical=True,
      historical_object_text_delta=-1299,historical_object_file_delta=-1368,original_jobs=6,original_failures=2,
      historical_measurement_reexecuted=False,original_common_image_deficit_bytes=86016,image_delta=None,
      new_source_admission=False,new_cold_build=False,new_native_or_Torch=False,behavior_qualification=False,
      complete_82_14_ancestor_gate_replayed=False,scope="finite two-function/owner19 static replay and historical object records only")
    out.mkdir(parents=True,exist_ok=False);(out/"FINITE_ALL_U64_FULL_FUNCTION_EFFECTS.json").write_bytes(enc(effects));(out/"REPORT.json").write_bytes(enc(report))
    for rel,e in lock["files"].items():need(pin(read(ROOT/rel))==e,"input changed after replay")
    print(json.dumps(dict(status=report["status"],report=pin(enc(report)),original_effect_bytes_reproduced=True,actual_objects_recompiled=False),sort_keys=True))
if __name__=="__main__":main()
