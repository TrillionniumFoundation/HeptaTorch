#!/usr/bin/env python3
"""Read complete saved public traffic and fixed-reference data; execute neither backend."""
import sys
AUDIT=dict(process_attempts=0,Torch_import_attempts=0)
def audit(event,args):
    if event=="import" and args and str(args[0]).split(".")[0]=="torch":
        AUDIT["Torch_import_attempts"]+=1;raise RuntimeError("pure reader cannot import Torch")
    if event in ("subprocess.Popen","os.system","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp") or event.startswith(("os.exec","os.spawn")):
        AUDIT["process_attempts"]+=1;raise RuntimeError("pure reader cannot launch a process")
sys.addaudithook(audit)
import argparse,collections,hashlib,json,math,stat,struct
from pathlib import Path
FIELDS=("dtype","element_size","shape","strides","numel","storage_bytes","storage_offset","version","requires_grad","is_leaf","retains_grad","logical_hex")
FULL=FIELDS+("is_view","storage_hex")
STATES=("step","square_avg","grad_avg","momentum_buffer")
OPTIONS=("lr","alpha","eps","weight_decay","momentum","centered","maximize")
BAD=("timed_out","error","execution_error","resource_violation","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for n in ("source","native","reference","output"):ap.add_argument("--"+n,type=Path,required=True)
    ap.add_argument("--manifest-sha256",required=True);a=ap.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated complete pure reader")
    inputs={}
    def get(path,want=None):
        p=Path(path);before=p.lstat();need(stat.S_ISREG(before.st_mode) and before.st_nlink==1 and not p.is_symlink(),"ordinary complete input")
        raw=p.read_bytes();after=p.lstat()
        need(len(raw)==before.st_size and all(getattr(before,k)==getattr(after,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable full input")
        value=pin(raw)
        if want is not None:need(value=={k:want[k] for k in ("bytes","sha256")},"complete expected input "+str(p))
        key=str(p);need(key not in inputs or inputs[key]==value,"one input identity");inputs[key]=value;return raw
    def obj(p,want=None):return json.loads(get(p,want))
    def terminal(t,directory,timeout):
        need(t["started"] and t["exit_code"]==0 and t["stdout_EOF"] and t["stderr_EOF"] and t["stderr_bytes"]==0 and t["timeout_seconds"]==timeout and not any(t.get(k) for k in BAD),"complete actual process terminal")
        for s in ("stdout","stderr"):get(directory/("runner."+s),dict(bytes=t[s+"_bytes"],sha256=t[s+"_sha256"]))
    manifest_raw=get(a.source/"source-manifest.json");need(pin(manifest_raw)["sha256"]==a.manifest_sha256,"whole frozen application source manifest")
    manifest=json.loads(manifest_raw)
    for rel,want in manifest["files"].items():get(a.source/rel,want)
    plan_raw=get(a.source/"cases.json");plan=json.loads(plan_raw)
    need(plan["expected_case_count"]==48 and plan["expected_cycle_count"]==384 and plan["expected_snapshot_count"]==3936,"complete frozen matrix")
    policy=plan["tolerance"];need(policy==dict(absolute=1e-6,relative=1e-5,signed_zero_exact=True,nan_equal=False),"original frozen finite tolerance")
    Nouter=obj(a.native/"report.json");Nraw=get(a.native/"native/report.json",Nouter["native_report"]);N=json.loads(Nraw)
    need(Nouter["status"]=="PASS_RESOURCE_OBSERVED_PUBLIC_NATIVE_ONLY" and Nouter["original_resource_limits_unchanged"] and Nouter["whole_original_supervisor_preserved"],"actual original resource gate")
    terminal(Nouter["process"],a.native/"control",1200)
    resource=obj(a.native/"control/resource-report.json",Nouter["resource_report"])
    need(resource["sample_count"]>0 and resource["final_resource_violation"] is None and resource["actual_process_resource_violation"] is None,"complete actual resource observations")
    need(N["status"]=="PASS_ALL_PUBLIC_NATIVE_OBSERVATIONS" and N["cases"]==48 and N["cycles"]==384 and N["snapshots"]==3936 and not N["failed_cases"] and N["only_public_protocol_used"] and not N["process_memory_accessed"],"all actual public observations")
    need(N["cases_file"]==pin(plan_raw) and Nouter["source"]==N["source"] and Nouter["native"]==N["native"],"same exact plan and runtime")
    for ledger in (N["inputs"],Nouter["inputs"]):
        for p,want in ledger.items():get(p,want)
    outer=obj(a.reference/"report.json")
    need(outer["status"]=="PASS_FIXED_TORCH_WEIGHTED_CE_RMSPROP_E2E_AND_FULL_CUSTODY" and outer["all_inputs_unchanged"] and outer["entire_before_after_custody_equal"] and outer["lock_released_before_native_join"] and outer["private_files"]==17467 and outer["official_members"]==12567,"complete actual fixed reference custody")
    terminal(outer["process"],a.reference/"process",1200)
    get(a.reference/"complete-private-before.json",outer["before"]);get(a.reference/"complete-private-after.json",outer["after"])
    need({k:outer["before"][k] for k in ("bytes","sha256")}=={k:outer["after"][k] for k in ("bytes","sha256")},"same whole original custody files")
    provenance=obj(a.reference/"actual-provenance/report.json",outer["actual_eleven_report"])
    Rraw=get(a.reference/"actual-provenance/weighted-rmsprop-report.json",outer["actual_ce_optimizer_report"]);R=json.loads(Rraw)
    need(provenance["status"]=="PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES" and R["actual_process"]==provenance["actual_process"] and R["original_eleven_report"]==outer["actual_eleven_report"],"same original eleven predicates in actual reference worker")
    need(R["status"]=="OBSERVED_FIXED_TORCH_WEIGHTED_CE_RMSPROP_E2E" and R["cases"]==48 and R["cycles"]==384 and R["snapshots"]==3936 and R["case_source"]==pin(plan_raw) and R["audit"]==R["original_audit"]=={"process_attempts":0},"all exact actual reference cases")
    for ledger in (outer["inputs"],outer["fixed_sources"],R["inputs"],provenance["inputs"]):
        for p,want in ledger.items():get(p,want)
    differences=[];counts=dict(snapshots=0,field_comparisons=0,float32_words=0,exact_float32_words=0,within_frozen_tolerance_words=0,exact_float64_step_words=0,exact_i64_words=0,replayed_frames=0,replayed_snapshots=0)
    def tensor(n,r,where):
        if n is None or r is None:
            need(n is None and r is None,"same actual absent gradient "+where);return
        need(set(n)==set(FIELDS) and set(r)==set(FULL),"whole declared public and original reference fields")
        counts["snapshots"]+=1
        for f in FIELDS:
            counts["field_comparisons"]+=1
            if f!="logical_hex":
                if n[f]!=r[f]:differences.append(dict(where=where+"/"+f,native=n[f],reference=r[f]))
                continue
            nb=bytes.fromhex(n[f]);rb=bytes.fromhex(r[f]);width=r["element_size"]
            need(len(nb)==len(rb)==r["numel"]*width,"complete declared logical extent")
            if r["dtype"]!=0:
                need(r["dtype"] in (2,4) and width==8,"only declared integral or scalar-F64 roles")
                if r["dtype"]==4:need(r["shape"]==[],"F64 scope is scalar step only")
                counts["exact_i64_words" if r["dtype"]==2 else "exact_float64_step_words"]+=r["numel"]
                if nb!=rb:differences.append(dict(where=where+"/"+f,native=n[f],reference=r[f]))
                continue
            need(width==4,"F32 width")
            for i in range(0,len(nb),4):
                counts["float32_words"]+=1;nn=nb[i:i+4];rr=rb[i:i+4]
                x,y=struct.unpack("<f",nn)[0],struct.unpack("<f",rr)[0];need(math.isfinite(x) and math.isfinite(y),"finite declared comparison")
                if nn==rr:counts["exact_float32_words"]+=1
                elif not(x==0.0 and y==0.0) and abs(x-y)<=policy["absolute"]+policy["relative"]*abs(y):counts["within_frozen_tolerance_words"]+=1
                else:differences.append(dict(where=where+"/"+f+"/"+str(i//4),native_hex=nn.hex(),reference_hex=rr.hex()))
    def group(n,r,where):
        need(set(n)==set(r),"same complete tensor population")
        for name in n:tensor(n[name],r[name],where+"/"+name)
    def phase(n,r,where):
        need(n["state_mask"]==r["state_mask"],"same state mask")
        tensor(n["parameter"],r["parameter"],where+"/parameter");tensor(n["gradient"],r["gradient"],where+"/gradient");group(n["state"],r["state"],where+"/state")
    def replay(directory,row,spec):
        t=row["transport"];need(t["exit_code"]==0 and t["stdin_closed_normally"] and t["stdout_EOF"] and t["stderr_EOF"] and t["only_public_protocol_used"] and not t["process_memory_accessed"] and t["native"]==N["native"],"normal actual public transport")
        req=get(directory/"requests.frames.bin",t["requests"]);res=get(directory/"responses.frames.bin",t["responses"])
        need(not get(directory/"stderr.bin",t["stderr"]) and not get(directory/"stdout-after-eof.bin",t["stdout_after_final_response"]),"both actual public EOFs clean")
        saved=obj(directory/"frames.json");need(len(saved)==t["frames"]==row["frames"],"complete frame ledger")
        at=bt=0;pending=None;snapshots=[];ids={};hist=collections.Counter();factories=[];commands_all=[]
        allowed={53,60080,60081,97,71,13,96,94,98,74,75,76,77,91,73,63271,57,58,41,72,78}
        for index,frame in enumerate(saved):
            rstart,bstart=at,bt;need(at+16<=len(req) and bt+16<=len(res),"complete outer envelopes")
            rm,rn=struct.unpack_from("<8sQ",req,at);sm,sn=struct.unpack_from("<8sQ",res,bt);at+=16;bt+=16
            need(rm==b"HTOWNR01" and sm==b"HTOWNS01" and 32<=rn<=1<<20 and 32<=sn<=1<<20,"public outer envelopes")
            body=req[at:at+rn];reply=res[bt:bt+sn];at+=rn;bt+=sn
            need(len(body)==rn and len(reply)==sn,"whole actual request and response")
            magic,ncmd,total,flags=struct.unpack_from("<8s3Q",body);magic2,version,nresponse,status=struct.unpack_from("<8s3Q",reply)
            need(magic==b"HTORCH03" and total==rn and flags==0 and 32+64*ncmd<=rn and magic2==b"HTORSP03" and version==3 and nresponse==ncmd and status==0,"complete public framing")
            commands=[struct.unpack_from("<8Q",body,32+64*i) for i in range(ncmd)];responses=[];pos=32
            for c in commands:
                need(c[0] in allowed and pos+32<=len(reply),"only normal public operations")
                op,error,value,size=struct.unpack_from("<4Q",reply,pos);pos+=32;payload=reply[pos:pos+size];pos+=size
                need(op==c[0] and error==0 and len(payload)==size,"successful complete normal response")
                responses.append((value,payload));hist[op]+=1;commands_all.append((c,value,payload,body))
                if op==97:factories.append(value)
            need(pos==len(reply),"every response byte consumed")
            need(frame["frame"]==index+1 and frame["pid"]==t["pid"] and frame["opcodes"]==[c[0] for c in commands] and frame["request"]==pin(req[rstart:at]) and frame["response"]==pin(res[bstart:bt]),"whole actual frame record")
            if [c[0] for c in commands]==[13,96,94]:
                need(pending is None and commands[0][1]==commands[1][1]==commands[2][1],"one metadata group")
                need(len(responses[0][1])==128 and len(responses[1][1])==32 and responses[2][1]==b"","complete public metadata")
                w=struct.unpack("<16Q",responses[0][1]);dtype,width,generation,leaf=struct.unpack("<4Q",responses[1][1])
                rank,numel,requires=w[:3];shape=list(w[3:3+rank]);strides=list(w[7:7+rank]);storage,version_id,version,offset,storage_bytes=w[11:]
                retained=responses[2][0];token=commands[0][1]
                need(rank<=4 and (dtype,width) in ((0,4),(2,8),(4,8)) and generation>0 and requires in (0,1) and leaf in (0,1) and retained in (0,1) and math.prod(shape)==numel and offset%width==0,"complete actual Tensor fields")
                identity=(storage,version_id,generation)
                need(token not in ids or ids[token]==identity,"stable public Tensor identity");ids[token]=identity
                pending=(token,dict(dtype=dtype,element_size=width,shape=shape,strides=strides,numel=numel,storage_bytes=storage_bytes,storage_offset=offset//width,version=version,requires_grad=bool(requires),is_leaf=bool(leaf),retains_grad=bool(retained)))
            elif pending is not None:
                token,snapshot=pending;need(len(commands)==1 and commands[0]==(98,token,0,snapshot["numel"],0,0,0,0),"exact next full logical read")
                value,payload=responses[0];need(value==snapshot["numel"] and len(payload)==value*snapshot["element_size"],"complete actual logical values")
                snapshot["logical_hex"]=payload.hex();snapshots.append(snapshot);pending=None
        need(at==len(req) and bt==len(res) and pending is None,"both full traffic files at EOF")
        need(hist[63271]==3 and hist[57]==2 and hist[58]==1 and hist[72]==8 and hist[71]==hist[78]==1 and hist[97]==6 and hist[53]==2,"all fresh graphs, backwards, updates and releases")
        parameter,target,weight=factories[:3]
        expected_options=[struct.unpack("<Q",struct.pack("<d",spec["options"][k]))[0] for k in OPTIONS[:5]]+[int(spec["options"][k]) for k in OPTIONS[5:]]+[0]
        for c,value,payload,body in commands_all:
            if c[0]==63271:need(c==(63271,2,parameter,target,spec["reduction"],spec["ignore_index"]&((1<<64)-1),weight,0),"actual weighted CE inputs and complete parameters")
            if c[0]==71:
                need(c[1]==4 and struct.unpack_from("<8Q",body,c[2])==tuple(expected_options),"actual complete RMSprop scalar payload")
                need(struct.unpack_from("<12Q",body,c[3])==tuple([1,1,0]+[0]*8+[parameter]),"actual one-group one-parameter membership")
        expected=[row["inputs"][k] for k in ("parameter","target","weight")]
        for event in row["cycles"]:
            if event["forward"] is not None:expected.extend(event["forward"][k] for k in ("loss","seed"))
            for name in ("before_step","after_step"):
                p=event[name];expected.extend(p["state"][k] for k in STATES if k in p["state"]);expected.append(p["parameter"])
                if p["gradient"] is not None:expected.append(p["gradient"])
        expected.extend([row["target_after"],row["weight_after"]]);expected.extend(row["held_gradients"])
        expected.extend(row["held_states_after_optimizer_release"][k] for k in STATES if k in row["held_states_after_optimizer_release"])
        need(expected==snapshots and len(snapshots)==spec["expected_snapshot_count"],"every reported snapshot reconstructed in actual execution order")
        counts["replayed_snapshots"]+=len(snapshots);counts["replayed_frames"]+=len(saved)
    need(len(N["rows"])==len(R["rows"])==len(plan["cases"])==48,"all actual row populations")
    for i,(spec,n,r) in enumerate(zip(plan["cases"],N["rows"],R["rows"],strict=True)):
        directory=a.native/"native"/f"{i:02d}"
        need(n==obj(directory/"report.json") and n["spec"]==r["spec"]==spec and n["name"]==r["name"]==spec["name"],"whole literal case and actual individual report")
        need(n["status"]=="PASS_PUBLIC_NATIVE_OBSERVATION" and r["status"]=="PASS_COMPLETE_REFERENCE_OBSERVATION" and n["updates"]==r["updates"]==5 and n["snapshot_count"]==r["snapshot_count"]==spec["expected_snapshot_count"] and n["normal_public_releases_complete"],"complete actual training outcomes")
        need(n["default_dtype_trace"]==r["default_dtype_trace"]==[0]+[spec["default_scalar_dtype"]]*18,"all real default-scalar queries")
        need(n["wire_config_words"]==r["wire_config_words"] and r["actual_options"]==spec["options"],"same actual optimizer options")
        replay(directory,n,spec);name=spec["name"];group(n["inputs"],r["inputs"],name+"/inputs")
        need(len(n["cycles"])==len(r["cycles"])==len(spec["cycles"])==8,"every declared training cycle")
        for wanted,nc,rc in zip(spec["cycles"],n["cycles"],r["cycles"],strict=True):
            where=name+"/cycle"+str(wanted["index"])
            need(nc["index"]==rc["index"]==wanted["index"] and nc["action"]==rc["action"]==wanted["action"] and nc["option_words"]==rc["option_words"]==n["wire_config_words"],"same actual actions and scalar inventory")
            if wanted["action"]=="ce":group(nc["forward"],rc["forward"],where+"/forward")
            else:need(nc["forward"] is rc["forward"] is None,"no artificial forward for None or zero")
            phase(nc["before_step"],rc["before_step"],where+"/before");phase(nc["after_step"],rc["after_step"],where+"/after")
            if nc["gradient_same_as_previous"]!=rc["gradient_same_as_previous"]:differences.append(dict(where=where+"/gradient-identity",native=nc["gradient_same_as_previous"],reference=rc["gradient_same_as_previous"]))
        tensor(n["target_after"],r["target_after"],name+"/target-after");tensor(n["weight_after"],r["weight_after"],name+"/weight-after")
        need(len(n["held_gradients"])==len(r["held_gradients"])==3,"three actual retained gradient objects")
        for j,(ng,rg) in enumerate(zip(n["held_gradients"],r["held_gradients"],strict=True)):tensor(ng,rg,name+"/held"+str(j))
        group(n["held_states_after_optimizer_release"],r["held_states_after_optimizer_release"],name+"/states-after-release")
    need(counts["snapshots"]==counts["replayed_snapshots"]==3936 and counts["field_comparisons"]==47232 and counts["replayed_frames"]==N["frames"],"entire public-field and traffic populations")
    for p,want in list(inputs.items()):get(p,want)
    need(AUDIT==dict(process_attempts=0,Torch_import_attempts=0),"pure reader attempted no backend execution")
    result=dict(schema="heptatorch.weighted-ce-rmsprop3595.public-e2e-join.v1",status="FAIL_PUBLIC_E2E_COMPARISON" if differences else "PASS_WEIGHTED_CE_RMSPROP48_PUBLIC_FIELDS_AND_COMPLETE_TRAFFIC",
        cases=48,cycles=384,counters=counts,difference_count=len(differences),differences=differences,policy=policy,source=N["source"],native=N["native"],cases_file=pin(plan_raw),fixed_reference=pin(Rraw),native_observation=pin(Nraw),inputs=inputs,audit=AUDIT,native_executed_here=False,Torch_executed_here=False,process_memory_accessed=False,original_14_field_CE_E2E_matrix_replaced=False,full_PyTorch_rewrite_complete=False)
    a.output.mkdir(parents=True,exist_ok=False);(a.output/"report.json").write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n")
    print(json.dumps({k:result[k] for k in ("status","cases","cycles","counters","difference_count")}),flush=True);return int(bool(differences))
if __name__=="__main__":raise SystemExit(main())
