#!/usr/bin/env python3
"""Compare every original tensor field and complete literal trajectory; never run Torch/native."""
import argparse,hashlib,json,math,stat,struct,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
FIELDS=("dtype","element_size","shape","strides","numel","storage_bytes","storage_offset","version","requires_grad","is_leaf","is_view","retains_grad","logical_hex","storage_hex")
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("native","reference","reference-source","output"):ap.add_argument("--"+name,type=Path,required=True)
    a=ap.parse_args();need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated pure comparison")
    bound={}
    def get(p):
        p=Path(p);s=p.lstat();need(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not p.is_symlink(),"ordinary full input")
        raw=p.read_bytes();z=p.lstat();need(all(getattr(s,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable full input")
        v=pin(raw);need(str(p) not in bound or bound[str(p)]==v,"same complete input");bound[str(p)]=v;return raw
    def obj(p):return json.loads(get(p))
    plan_raw=get(HERE/"cases.json");plan=json.loads(plan_raw);need(plan_raw==get(a.reference_source/"cases.json"),"same literal reference/native matrix bytes")
    N=obj(a.native/"report.json");outer=obj(a.reference/"report.json");Rraw=get(a.reference/"actual-provenance/ce-optimizer-report.json");R=json.loads(Rraw)
    need(outer["status"]=="PASS_FIXED_TORCH_CE_OWNED_OPTIMIZER_E2E_AND_FULL_CUSTODY" and outer["all_inputs_unchanged"] and outer["entire_before_after_custody_equal"] and outer["lock_released_before_native_join"] and outer["private_files"]==17467 and outer["official_members"]==12567,"complete actual fixed Torch custody")
    need(pin(Rraw)==outer["actual_ce_optimizer_report"] and R["status"]=="OBSERVED_FIXED_TORCH_CE_OWNED_OPTIMIZER_E2E" and R["case_source"]==pin(plan_raw) and R["audit"]==R["original_audit"]=={"process_attempts":0},"same actual original reference process")
    terminal=outer["process"];need(terminal["exit_code"]==0 and terminal["stdout_EOF"] and terminal["stderr_EOF"] and terminal["stderr_bytes"]==0 and not terminal.get("timed_out") and not terminal["running_descendants_after_cleanup"],"complete original fixed child terminal")
    for channel in ("stdout","stderr"):need(pin(get(a.reference/"process"/("runner."+channel)))==dict(bytes=terminal[channel+"_bytes"],sha256=terminal[channel+"_sha256"]),"full fixed child stream")
    for p,want in outer["inputs"].items():
        raw=get(Path(p));need(pin(raw)=={k:want[k] for k in ("bytes","sha256")},"all frozen reference input bytes")
    need(N["status"]=="PASS_NATIVE_E2E_OBSERVATION_ONLY" and not N["failed"] and N["all_inputs_unchanged"] and N["case_source"]==pin(plan_raw),"complete actual native observation")
    for rel,want in N["artifact_manifest"].items():need(pin(get(a.native/rel))==want,"all full native frames/Owners and reports")
    for p,want in N["inputs"].items():need(pin(get(Path(p)))==want,"all actual image and source inputs reread")
    need(len(N["rows"])==len(R["rows"])==plan["expected_case_count"]==12 and N["cycles"]==R["cycles"]==96 and N["snapshots"]==R["snapshots"]==1044,"complete declared populations")
    policy=plan["tolerance"];need(policy==dict(absolute=1e-6,relative=1e-5,signed_zero_exact=True,nan_equal=False),"frozen finite-value policy")
    differences=[];count=dict(tensor_snapshots=0,field_comparisons=0,value_words=0,bit_exact=0,finite_within_tolerance=0)
    def tensor(n,r,where):
        if n is None or r is None:
            if n is not None or r is not None:differences.append(dict(where=where,reason="absent gradient",native=n,reference=r))
            return
        need(set(n)==set(FIELDS)|{"node_words"} and len(n["node_words"])==84 and set(r)==set(FIELDS),"all original fields and descriptor words")
        count["tensor_snapshots"]+=1
        for key in FIELDS:
            count["field_comparisons"]+=1
            if key not in ("logical_hex","storage_hex") or r["dtype"]!=0:
                if n[key]!=r[key]:differences.append(dict(where=where+"."+key,native=n[key],reference=r[key]))
                continue
            nb=bytes.fromhex(n[key]);rb=bytes.fromhex(r[key]);need(len(nb)==len(rb) and len(rb)%4==0,"complete physical/logical float words")
            for i in range(0,len(rb),4):
                nw=int.from_bytes(nb[i:i+4],"little");rw=int.from_bytes(rb[i:i+4],"little");count["value_words"]+=1
                if nw==rw:count["bit_exact"]+=1;continue
                x=struct.unpack("<f",rb[i:i+4])[0];y=struct.unpack("<f",nb[i:i+4])[0]
                ok=math.isfinite(x) and math.isfinite(y) and not(x==0.0 and y==0.0) and abs(y-x)<=policy["absolute"]+policy["relative"]*abs(x)
                if ok:count["finite_within_tolerance"]+=1
                else:differences.append(dict(where=where+"."+key+"["+str(i//4)+"]",native_word=nw,reference_word=rw))
    def group(n,r,where):
        need(set(n)==set(r),"whole tensor population "+where)
        for key in n:tensor(n[key],r[key],where+"/"+key)
    def phase(n,r,where):
        tensor(n["parameter"],r["parameter"],where+"/parameter");tensor(n["gradient"],r["gradient"],where+"/gradient");group(n["state"],r["state"],where+"/state")
    for i,(spec,n,r) in enumerate(zip(plan["cases"],N["rows"],R["rows"],strict=True)):
        need(n==obj(a.native/("%02d"%i)/"report.json") and n["spec"]==r["spec"]==spec and n["name"]==r["name"]==spec["name"],"same whole frozen case and actual individual native report")
        need(n["status"]=="PASS_COMPLETE_OBSERVATION_ONLY" and r["status"]=="PASS_COMPLETE_REFERENCE_OBSERVATION" and n["native_exit_code"]==0 and n["updates"]==r["updates"]==5 and n["final_complete_lifetime"]["counts"]==[0,1,0,0,0,1,0,0],"actual complete updates and full original release")
        opts=spec["options"];declared=[opts["lr"],*opts["betas"],opts["eps"],opts["weight_decay"]]
        words=[struct.unpack("<I",struct.pack("<f",x))[0] for x in declared]
        need(n["wire_config_words"]==words+[int(opts["amsgrad"]),int(opts["maximize"]),0],"all eight actual optimizer wire words")
        actual=r["actual_options"];observed=[actual["lr"],*actual["betas"],actual["eps"],actual["weight_decay"]]
        need(observed==[struct.unpack("<f",struct.pack("<I",w))[0] for w in words] and actual["amsgrad"]==opts["amsgrad"] and actual["maximize"]==opts["maximize"],"actual Torch scalars match the exact wire values")
        name=spec["name"];group(n["inputs"],r["inputs"],name+"/inputs")
        need(len(n["cycles"])==len(r["cycles"])==len(spec["cycles"])==8,"all original cycles")
        for cycle,nc,rc in zip(spec["cycles"],n["cycles"],r["cycles"],strict=True):
            where=name+"/cycle"+str(cycle["index"]);need(nc["index"]==rc["index"]==cycle["index"] and nc["action"]==rc["action"]==cycle["action"],"same complete action sequence")
            if cycle["action"]=="ce":group(nc["forward"],rc["forward"],where+"/forward")
            else:need(nc["forward"] is rc["forward"] is None,"None/zero actions execute no loss graph")
            phase(nc["before_step"],rc["before_step"],where+"/before");phase(nc["after_step"],rc["after_step"],where+"/after")
            if nc["gradient_same_as_previous"]!=rc["gradient_same_as_previous"]:differences.append(dict(where=where+"/gradient-identity",native=nc["gradient_same_as_previous"],reference=rc["gradient_same_as_previous"]))
        tensor(n["target_after"],r["target_after"],name+"/target-after")
        need(len(n["held_gradients"])==len(r["held_gradients"])==3,"three complete held gradient objects")
        for j,(ng,rg) in enumerate(zip(n["held_gradients"],r["held_gradients"],strict=True)):tensor(ng,rg,name+"/held-gradient"+str(j))
        group(n["held_states_after_optimizer_release"],r["held_states_after_optimizer_release"],name+"/states-after-close")
    need(count["tensor_snapshots"]==1044 and count["field_comparisons"]==14616,"all original fourteen fields in every frozen snapshot")
    for p,want in list(bound.items()):need(pin(get(Path(p)))==want,"all complete compared inputs unchanged")
    result=dict(schema="heptatorch.ce-optimizer-e2e.complete-field-comparison.v1",status="FAIL_E2E_FIELDS" if differences else "PASS_E2E_ORIGINAL14_FIELDS_AND_LIFECYCLE_ONLY",counters=count,differences=differences,policy=policy,inputs=bound,source=N["source"],native=N["native"],fixed_reference=pin(Rraw),fixed_reference_not_reexecuted=True,native_executed_here=False,Torch_executed_here=False,full_pytorch_rewrite_complete=False)
    a.output.mkdir(parents=True,exist_ok=False);(a.output/"report.json").write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n");print(json.dumps({"status":result["status"],"counters":count,"differences":len(differences)}),flush=True)
    return int(bool(differences))
if __name__=="__main__":raise SystemExit(main())
