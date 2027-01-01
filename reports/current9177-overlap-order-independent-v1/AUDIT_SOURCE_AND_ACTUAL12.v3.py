#!/usr/bin/env python3
"""Independent complete source/wire review. Never launches HIA, Torch or a model."""
import argparse,ast,copy,hashlib,json,os,re,resource,signal,stat,struct,time,traceback
from pathlib import Path
FIXED_INDEX=(148209,"a469106bbb96ca96b869840678bea3da8cccd3b85128dd0708b815d9820cfaa0")
OLD_RUNTIME=(15851173,"75f042c44e8a5de49429068dc3251fddf0ebc3cce9ed14be82b90386dbb0db46")
NEW_RUNTIME=(15856647,"9177c5fbfb5dae63905741c89c014d5a3f6079fc7510cf2b5545ebea430615fb")
IMAGE=(16773120,"5740d04417a92693426e1010660ebf3d6eac881c0be4c16309711a56f191369d")
LIMITS={"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096}
HELPER="r67_sgd_zero_stride_overlap_v4"
FOUR=("r56_sgd_rankn_node_valid_v4","r56_sgd_shared_add_loop_v1","r56_sgd_shared_command_v1","r56_sgd_shared_scale_loop_v1")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(x):return(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def same(a,b):return enc(a)==enc(b)
def need(x,m):
    global checks
    checks+=1
    if not x:raise AssertionError(m)
def matches(b,p):return all(pin(b)[k]==p[k] for k in ("bytes","sha256"))
def whole(p):
    s=p.lstat();need(stat.S_ISREG(s.st_mode) and not p.is_symlink(),"regular exact input")
    b=p.read_bytes();after=p.lstat()
    keys=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
    need(all(getattr(s,k)==getattr(after,k) for k in keys),"stable complete file identity excluding read-updated atime");return b
def defs(raw):
    ms=list(re.finditer(rb"^fn ([A-Za-z0-9_]+)\([^\n]*\n[\s\S]*?^end\n",raw,re.M))
    d={m[1].decode():m[0] for m in ms}
    need(len(d)==len(ms)==len(re.findall(rb"^fn ",raw,re.M)),"complete unique function population")
    return d
def replace_once(b,a,c):
    need(b.count(a)==1,"one complete source occurrence");return b.replace(a,c,1)
def blocks(b):
    ms=list(re.finditer(rb"^block ([A-Za-z0-9_]+)\(([^\n]*)\)\n([\s\S]*?)(?=^block |^end\n)",b,re.M))
    d={m[1].decode():(m[2],m[3]) for m in ms}
    need(len(d)==len(ms),"unique complete blocks");return d
def canonical_entry_restore(old,new):
    ob=blocks(old);nb=blocks(new)
    need(set(nb)==set(ob)|{"r67_overlap_check","r67_internal_overlap","r67_original_start"},"only three entry guard blocks added")
    orig_names=[x.split(b":")[0] for x in ob["start"][0].split(b",")]
    new_names=[x.split(b":")[0] for x in nb["r67_original_start"][0].split(b",")]
    need([x.split(b":")[1] for x in ob["start"][0].split(b",")]==[x.split(b":")[1] for x in nb["r67_original_start"][0].split(b",")],"entry parameter types preserved")
    restored=nb["r67_original_start"][1]
    for a,z in zip(new_names,orig_names):restored=re.sub(rb"\b"+re.escape(a)+rb"\b",z,restored)
    need(restored==ob["start"][1],"complete old entry operations and edge arguments alpha-identical")
    for name in ob:
        if name!="start":need(ob[name]==nb[name],"complete old body block unchanged "+name)
    expected=(b'  r67_version4:u64 = const() {"value":4}\n'
      +b"  r67_selected:bool = compare.eq("+orig_names[-1]+b",r67_version4)\n"
      +b"  branch r67_selected r67_overlap_check("+b",".join(orig_names)+b") r67_original_start("+b",".join(orig_names)+b")\n")
    need(nb["start"][1]==expected,"only mode4 enters overlap reads")
    check_names=[x.split(b":")[0] for x in nb["r67_overlap_check"][0].split(b",")]
    expected=(b"  r67_overlapping:u64 = call("+check_names[0]+b","+check_names[1]+b') {"function":"r67_sgd_zero_stride_overlap_v4"}\n'
       +b'  r67_zero:u64 = const() {"value":0}\n'
       +b"  r67_clear:bool = compare.eq(r67_overlapping,r67_zero)\n"
       +b"  branch r67_clear r67_original_start("+b",".join(check_names)+b") r67_internal_overlap("+check_names[0]+b")\n")
    need(nb["r67_overlap_check"][1]==expected,"read-only destination predicate before original writes")
    need(nb["r67_internal_overlap"]==(b"r67_failed_s:mutbuf",
       b'  r67_error:u64 = const() {"value":611304}\n  r67_failure:u64 = call(r67_failed_s,r67_error) {"function":"terror"}\n  ret(r67_failure)\n'),"specific new error; no data store or version bump on overlap")
    return dict(old_blocks=len(ob),new_blocks=len(nb),old_modes="all u64 modes except 4",preserved_old_call_order=True)
def semantic_gate(old,new):
    before=b"  semantic_failure_v4:bool = bool.or(semantic_failure_v1,semantic_failure_v3)\n"
    after=b'''  r67_previous_semantics:bool = bool.or(semantic_failure_v1,semantic_failure_v3)
  r67_internal_code:u64 = const() {"value":611304}
  r67_internal_error:bool = compare.eq(semantic_failure_p4,r67_internal_code)
  r67_semantic_version:u64 = const() {"value":4}
  r67_semantic_selected:bool = compare.eq(semantic_failure_mode,r67_semantic_version)
  r67_commit_internal:bool = bool.and(r67_internal_error,r67_semantic_selected)
  semantic_failure_v4:bool = bool.or(r67_previous_semantics,r67_commit_internal)
'''
    need(replace_once(new,after,before)==old,"complete command inverse; no ordinary status reclassification")
    cb=blocks(new)
    need(cb["semantic_commit"][1]==blocks(old)["semantic_commit"][1],"original clear-error, finish-command and result order retained")
    rows=[]
    for mode in (0,1,2,3,4,5,2**63,2**64-1):
        for status in (0,1,2,3,5,7,8,9,100,611302,611303,611304,611305,2**64-1):
            prior=status in (611302,611303)
            current=prior or(status==611304 and mode==4)
            need(current==prior or(mode==4 and status==611304),"only scoped new semantic commit")
            rows.append(dict(mode=str(mode),status=str(status),old=prior,new=current))
    return rows

def validation_gate(old,new,helper):
    ob=blocks(old);nb=blocks(new)
    need(set(nb)==set(ob)|{"old_invalid","old_overlap","old_original","deferred_layout"},"only four metadata/defer blocks added")
    for n in ob:
        if n not in ("old","layout"):need(ob[n]==nb[n],"all existing metadata/kind/error blocks retained "+n)
    need(nb["old"][1]==b'''  r67_reader_role:u64 = const() {"value":2}
  r67_metadata:u64 = call(os,on,od,r67_reader_role) {"function":"r43_sgd_node_valid_v2"}
  r67_one:u64 = const() {"value":1}
  r67_valid:bool = compare.eq(r67_metadata,r67_one)
  branch r67_valid old_overlap(os,on,od,orr) old_invalid(r67_metadata)
''',"original full low-rank metadata check before helper")
    need(nb["old_invalid"]==(b"r67_invalid:u64",b"  ret(r67_invalid)\n"),"metadata rejection preserved")
    need(nb["old_overlap"][1]==b'''  r67_overlap:u64 = call(r67_s,r67_node) {"function":"r67_sgd_zero_stride_overlap_v4"}
  r67_one_overlap:u64 = const() {"value":1}
  r67_defer:bool = compare.eq(r67_overlap,r67_one_overlap)
  branch r67_defer access(r67_s,r67_node,r67_role) old_original(r67_s,r67_node,r67_dtype,r67_role)
''',"deferral retains access/leaf/kind validation")
    need(nb["old_original"][1]==b'''  inherited:u64 = call(r67_os,r67_on,r67_od,r67_orr) {"function":"r43_sgd_node_valid_v2"}
  ret(inherited)
''',"non-overlap low-rank original validator remains")
    need(nb["layout"][1].replace(b"deferred_layout(ys,yn)",b"argument(ys)")==ob["layout"][1],"original layout checker remains first")
    need(nb["deferred_layout"][1]==b'''  r67_internal:u64 = call(r67_ls,r67_ln) {"function":"r67_sgd_zero_stride_overlap_v4"}
  r67_layout_one:u64 = const() {"value":1}
  r67_deferred:bool = compare.eq(r67_internal,r67_layout_one)
  branch r67_deferred yes() argument(r67_ls)
''',"other layout refusals remain ordinary argument status")
    need(pin(helper)["sha256"]=="36db562d08ef218a0dd982ce6e6aec39e1c177572c4d011baf1c733b96088ae9" and len(helper)==1693,"complete independently read helper body")
    hb=blocks(helper)
    need(set(hb)=={"start","metadata","loop","axis","next","yes","no"},"complete helper CFG")
    need(b"  branch empty no() metadata(s,node,pointer)\n" in hb["start"][1],"empty count returns no overlap before metadata loop")
    need(b"  repeated:bool = compare.gt(size,one_a)\n" in hb["axis"][1] and
         b"  zero_stride:bool = compare.eq(stride,zero_a)\n" in hb["axis"][1] and
         b"  overlap:bool = bool.and(repeated,zero_stride)\n" in hb["axis"][1],"size >1 and stride ==0 only")
    need(set(re.findall(rb'"function":"([^"]+)"',helper))=={b"dptr",b"getw",b"rankn_shape_base",b"rankn_stride_base"},"helper has only original metadata-reader calls")
    need(not re.search(rb"\b(store|putw|terror|bump_version)\b",helper),"helper cannot mutate data/version/error directly")
    rows=[]
    for rank in (0,1,4,5,64):
        for count in (0,1,2):
            for size in (0,1,2):
                for stride in (0,1,17,2**63-1):
                    shape=[1]*rank;strides=[1]*rank
                    if rank:shape[-1]=size;strides[-1]=stride
                    actual=(count!=0 and any(a>1 and z==0 for a,z in zip(shape,strides)))
                    expected=count!=0 and rank>0 and size>1 and stride==0
                    need(actual==expected,"derived finite predicate edge table")
                    rows.append(dict(rank=rank,count=count,last_size=size,last_stride=str(stride),result=actual))
    return rows
def parse_frames(raw,magic):
    rows=[];at=0
    while at<len(raw):
        need(at+16<=len(raw),"whole native envelope header")
        got,n=struct.unpack_from("<8sQ",raw,at);need(got==magic and 32<=n<=1048576,"exact owned envelope and original size bound")
        end=at+16+n;need(end<=len(raw),"whole native envelope body")
        rows.append(raw[at:end]);at=end
    need(at==len(raw),"entire original stream consumed");return rows
def response(frame):
    raw=frame[16:];magic,version,count,status=struct.unpack_from("<8s3Q",raw)
    need(magic==b"HTORSP03" and version==3,"original response magic/version")
    if status:
        need(count==0 and len(raw)==32,"atomic refusal has no trial results");return status,[]
    at=32;out=[]
    for _ in range(count):
        need(at+32<=len(raw),"complete response record")
        opcode,error,value,n=struct.unpack_from("<4Q",raw,at);at+=32
        need(error==0 and at+n<=len(raw),"complete response payload")
        out.append((opcode,value,raw[at:at+n]));at+=n
    need(at==len(raw),"response body complete EOF")
    return status,out
def compare_cohort(report,plan):
    need(report["status"]=="PASS_ALL12_REAL_NATIVE_AND_TORCH_OVERLAP_WRITE_ORDER" and report["completed_cases"]==12 and report["mismatches"]==[],"actual full12 reported success")
    need(len(report["cases"])==len(plan["cases"])==12,"fixed complete12 population")
    need(report["reference"]=={"torch":"2.15.0+cpu","git":"d0f2af8b66b20da4baa50644c0cd3f887a2eae2e","capability":"AVX2","threads":1},"fixed original Torch identity")
    need(report["native_HIA_executed"] is True and report["Torch_executed"] is True and report["source_VM_executed"] is False,"actual native/reference scope")
    need(report["aggregate_cgroup_qualification"] is False and report["full_PyTorch"] is False,"qualification remains bounded")
    comparisons=0;rows=[]
    for i,(r,c) in enumerate(zip(report["cases"],plan["cases"])):
        need(r["case"]==i and r["name"]==c["name"] and same(r["plan"],c),"independent original case plans")
        need(r["status"]=="PASS" and len(r["native"])==len(r["torch"])==1+len(c["actions"]),"all action rows")
        for j,(a,b) in enumerate(zip(r["torch"],r["native"])):
            need(same(a,b),"all nested state/error/closure fields type-sensitive equality");comparisons+=1
            need(a["action"]==("initial" if j==0 else c["actions"][j-1]),"exact action identity")
        rows.append(dict(case=i,name=c["name"],states=len(r["native"]),parameters=len(c["parameters"]),expected_errors=[x.get("error") for x in r["torch"][1:]]))
    for i in range(4,8):
        r=report["cases"][i]["native"];before=r[0]["state"][1];after=r[1]["state"][1]
        need(after["parameter_hex"]==before["parameter_hex"] and after["parameter_version"]==before["parameter_version"],"overlapping destination not written or version bumped")
        need(after["momentum_hex"]!=before["momentum_hex"] and after["momentum_version"]==before["momentum_version"]+2,"prior scale/add existing buffer writes retained")
        need(r[1]["error"]["type"]=="RuntimeError" and r[1]["closure_calls"]==[True],"actual overlap error and enabled closure")
    for i in range(8,12):
        r=report["cases"][i]["native"]
        need(same(r[0]["state"],r[1]["state"]),"overlapping existing buffer refused before scale write")
    return dict(action_rows=comparisons,cases=rows)
def verify_terminal(t,stdout,stderr,req,report):
    need(t["exit_code"]==0 and t["child_reaped"] is True and t["process_group_gone"] is True and t["timed_out"] is False and t["retry_count"]==0,"actual outer terminal success and no retry")
    need(t["stdout_eof"] is True and t["stderr_eof"] is True,"actual outer dual EOF")
    need(matches(stdout,t["stdout.original.log"]) and matches(stderr,t["stderr.original.log"]) and not stderr,"complete outer original streams")
    need(matches(req,t["request"]),"actual request pin")
    need(t["actual_child_CPU_seconds"]<=90 and t["actual_child_CPU_within_original_bound"] is True and t["elapsed_seconds"]<=150,"actual wait CPU and outer original bounds")
    need(report["CPU_seconds"]<=90 and report["wall_seconds"]<=120 and report["limits"]=={"CPU":90,"wall":120,"outer":150,"AS":2147483648,"nice":19},"inner original limits and actual observations")
    j=json.loads(stdout)
    need(matches(enc(report),j["report"]) and j["status"]==report["status"] and j["cases"]==12 and j["mismatches"]==0,"stdout binds complete report")
    return j

def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--inputs",type=Path,required=True);ap.add_argument("--original-optim",type=Path,required=True);ap.add_argument("--output",type=Path,required=True)
    a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
    signal.alarm(60);start=time.monotonic();cpu=time.process_time()
    global checks
    checks=0;report=dict(schema="heptatorch.owner-peer-overlap-order.source-wire-review.v1",status="FAIL",new_native_executed=False,new_Torch_executed=False,original_source_VM_executed=False,new_compiler_executed=False,aggregate_cgroup_qualification=False,full_SOURCE=False,global_Owner_equivalence=False)
    index_raw=whole(a.inputs);need((len(index_raw),pin(index_raw)["sha256"])==FIXED_INDEX,"pre-frozen 350-file index")
    index=json.loads(index_raw)["rows"];used=set()
    def get(k):
        p=index[k];b=whole(Path(p["path"]));need(matches(b,p) and pin(b)["git_blob_sha"]==p["git_blob_sha"],"whole independently frozen input "+k);used.add(k);return b
    def J(k):return json.loads(get(k))
    try:
        need(len(index)==350,"complete frozen input population")
        for k in sorted(index):get(k)
        parent=J("parent/PROFILE.json");candidate=J("candidate/PROFILE.json")
        need(parent["original14_limits"]==candidate["original14_limits"]==LIMITS,"exact original14 caps")
        need(parent["expected_native_sha256"]==candidate["expected_native_sha256"] and parent["runtime_qualified"] is False and candidate["runtime_qualified"] is False,"source profiles do not inherit native qualification")
        names=lambda p:set(p["files"])|{"PROFILE.json",p["builder"]["path"],p["stack_inspector"]["path"]}
        need(names(parent)==names(candidate) and len(names(parent))==113,"complete113 role set retained")
        changed=[]
        for n in sorted(names(parent)):
            old=get("parent/"+n);new=get("candidate/"+n)
            if n in parent["files"]:need(matches(old,parent["files"][n]) and matches(new,candidate["files"][n]),"complete profile source role binding")
            if old!=new:changed.append(n)
        need(changed==["PROFILE.json","source82/tools/current_runtime/source/manifest.json","source82/tools/current_runtime/source/runtime.hepta","source82/tools/current_runtime/source/units/scan3920v1_24.hepta"],"exact four changed members")
        old=get("parent/source82/tools/current_runtime/source/runtime.hepta");new=get("candidate/source82/tools/current_runtime/source/runtime.hepta")
        need((len(old),pin(old)["sha256"])==OLD_RUNTIME and (len(new),pin(new)["sha256"])==NEW_RUNTIME,"independent full parent/candidate runtime bodies")
        od=defs(old);nd=defs(new);need(len(od)==4525 and set(nd)==set(od)|{HELPER},"4525 originals plus sole new helper")
        changed_functions=[n for n in od if od[n]!=nd[n]]
        need(set(changed_functions)==set(FOUR),"exact four modified function bodies")
        for n in od:need(od[n].split(b"\n",1)[0]==nd[n].split(b"\n",1)[0],"all original ABI/effects/header bytes retained")
        proof=J("root/source-v3/COMPLETE_SOURCE_RELATION.json")
        need(matches(old,proof["parent_runtime"]) and matches(new,proof["candidate_runtime"]) and proof["original14_limits"]==LIMITS,"full relation fixed role pins")
        inverse=new
        need(inverse.endswith(nd[HELPER]) and nd[HELPER].decode()==proof["new_helper"]["text"],"one whole appended helper")
        inverse=inverse[:-len(nd[HELPER])]
        for n in FOUR:
            row=proof["changed_functions"][n]
            need(od[n].decode()==row["before_text"] and nd[n].decode()==row["after_text"] and matches(od[n],row["before"]) and matches(nd[n],row["after"]),"complete four source relation bodies")
            inverse=replace_once(inverse,nd[n],od[n])
        need(inverse==old,"independent whole runtime inverse")
        om=J("parent/"+parent["source_manifest"]);nm=J("candidate/"+candidate["source_manifest"])
        need(len(om["units"])==len(nm["units"])==64,"all64 units retained")
        unit_rows=[]
        for old_entry,new_entry,claimed in zip(om["units"],nm["units"],proof["all64_units"]):
            need(old_entry["name"]==new_entry["name"]==claimed["name"] and old_entry["path"]==new_entry["path"],"whole64 order/path binding")
            rel="source82/tools/current_runtime/source/"+new_entry["path"]
            ob=get("parent/"+rel);nb=get("candidate/"+rel)
            need(pin(ob)["sha256"]==old_entry["sha256"] and pin(nb)["sha256"]==new_entry["sha256"] and matches(ob,claimed["before"]) and matches(nb,claimed["after"]),"actual full unit pins")
            if old_entry["name"]=="scan3920v1_24":
                need(nb.endswith(nd[HELPER]),"unit helper appended")
                inv=nb[:-len(nd[HELPER])]
                for n in FOUR:inv=replace_once(inv,nd[n],od[n])
                export=re.search(rb"^exports\(([^\n]*)\)\n",inv,re.M)
                need(export is not None and export[1].endswith(b","+HELPER.encode()),"only new internal export")
                inv=inv[:export.start()]+b"exports("+export[1][:-len(HELPER)-1]+b")\n"+inv[export.end():]
                need(inv==ob,"complete unit24 inverse including export table")
            else:need(ob==nb,"all63 other complete units unchanged")
            population=dict(source_bytes=len(nb),functions=len(re.findall(rb"^fn ",nb,re.M)),blocks=len(re.findall(rb"^block ",nb,re.M)),instructions=nb.count(b" = "))
            for k,v in population.items():need(v<=LIMITS[k],"each original unit cap "+k)
            for ps in re.findall(rb"^block [^(]+\(([^\n]*)\)",nb,re.M):need((0 if not ps else len(ps.split(b",")))<=16,"block parameter cap16")
            unit_rows.append(dict(name=new_entry["name"],before=pin(ob),after=pin(nb),population=population))
        summary=dict(functions=len(nd),blocks=len(re.findall(rb"^block ",new,re.M)),instructions=new.count(b" = "),units_planned=64)
        need(summary==candidate["source_counts"]=={"functions":4526,"blocks":44616,"instructions":209865,"units_planned":64},"complete independent source counts")
        report["source"]=dict(parent=pin(old),candidate=pin(new),functions_unchanged=4521,headers_unchanged=4525,changed_members=changed,counts=summary,whole_runtime_inverse=True,all64_units=unit_rows)
        loops={}
        for n in ("r56_sgd_shared_add_loop_v1","r56_sgd_shared_scale_loop_v1"):loops[n]=canonical_entry_restore(od[n],nd[n])
        gates=semantic_gate(od[FOUR[2]],nd[FOUR[2]])
        domain=validation_gate(od[FOUR[0]],nd[FOUR[0]],nd[HELPER])
        for n in ("r56_sgd_shared_call_0_v1","r56_sgd_shared_call_10_v1","r56_sgd_shared_call_11_v1","r56_sgd_shared_step_v1","r43_sgd_node_valid_v2","rankn_descriptor_valid","private_hold"):
            need(od[n]==nd[n],"all reviewed original caller/validator/step context unchanged")
        report["static_scope"]=dict(loop_projection=loops,semantic_gate_cases=len(gates),derived_predicate_cases=len(domain),only_mode4_new_commit=True,ordinary7_kept=True,metadata_checks_before_deferral=True,invalid_descriptor_general_proof=False)
        (a.output/"FINITE_SOURCE_PREDICATES.json").write_bytes(enc(dict(scope="Derived finite expression checks only; no original VM/native execution",semantic_gate=gates,predicate=domain)))
        cr=J("root/CLIENT_SOURCE_RELATION.json");cp=whole(a.original_optim)
        need(pin(cp)["git_blob_sha"]=="1e86c6e9195a858ce2c600eb5634b80c0bc70bff" and cp.decode()==cr["complete_parent"],"complete original frontend from independently fetched Git blob")
        ca=get("root/client/heptatorch/optim.py");need(ca.decode()==cr["complete_candidate"],"complete actual new client")
        inv=ca.replace(b"semantic_error not in (0, 611302, 611303, 611304)",b"semantic_error not in (0, 611302, 611303)")
        addition=b'''                        if semantic_error == 611304:
                            raise RuntimeError(
                                "unsupported operation: more than one element of the written-to tensor refers "
                                "to a single memory location. Please clone() the tensor before performing "
                                "the operation.")
'''
        inv=replace_once(inv,addition,b"");need(inv==cp,"full frontend inverse: only accepted semantic value and exact error mapping")
        for r in cr["all14_files"]:
            actual=get("root/client/heptatorch/"+r["name"]);need(matches(actual,r["after"]),"all14 actual client bytes")
            if r["name"]!="optim.py":need(r["before"]==r["after"] and r["changed"] is False,"all13 other client bodies identical")
        report["frontend"]=dict(parent=pin(cp),candidate=pin(ca),complete_inverse=True,only_optim_changed=True,Adam_unchanged=ca[ca.index(b"class Adam"):]==cp[cp.index(b"class Adam"):])

        need(report["frontend"]["Adam_unchanged"],"Adam complete body unchanged")
        build=J("root/native9177c5fb-overlap-order-local-v1/cold/build.json");nr=J("root/native9177c5fb-overlap-order-local-v1/REPORT.json")
        image=get("root/native9177c5fb-overlap-order-local-v1/cold/heptatorch")
        need((len(image),pin(image)["sha256"])==IMAGE and build["native_bytes"]==len(image) and build["native_sha256"]==pin(image)["sha256"],"actual entire native image pin")
        need(build["status"]=="PASS_NATIVE_BUILD_ONLY" and build["source_sha256"]==NEW_RUNTIME[1] and build["limits"]==LIMITS,"complete actual build/source/limits binding")
        need(len(build["units"])==64 and len(build["processes"])==65 and build["objects_reused"] is False,"original fresh64 plus linker population")
        for i,u in enumerate(build["units"]):
            need(u["name"]==nm["units"][i]["name"] and u["source_sha256"]==nm["units"][i]["sha256"] and u["compiler_exit"]==0 and u["compiler_stderr_bytes"]==0 and u["object_bytes"]<=LIMITS["object_bytes"],"all64 compiler source/output constraints")
        for p in build["processes"]:
            need(p["started"] is True and p["exit_code"]==0 and p["stdout_EOF"] is True and p["stderr_EOF"] is True and p["stderr_bytes"]==0 and p["elapsed_seconds"]<=120,"65 original actual process terminal observations")
        need(nr["status"]=="PASS_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC_ONLY" and nr["exit_code"]==0 and nr["stdout_EOF"] is True and nr["stderr_EOF"] is True and nr["elapsed_seconds"]<=600 and nr["original_wall_seconds"]==600 and nr["original_per_tool_wall_seconds"]==120 and nr["requested_memory_bytes"]==4294967296,"original local native65 limits/terminal")
        need(nr["hard_resource_qualification"] is False and nr["aggregate_cgroup_enforced"] is False and nr["whole_machine_readback"] is False and nr["native_application_executed"] is False,"build-only scope preserved")
        report["native_build_record_review"]=dict(build=pin(get("root/native9177c5fb-overlap-order-local-v1/cold/build.json")),image=pin(image),file_cap=LIMITS["image_bytes"],file_size_margin=LIMITS["image_bytes"]-len(image),processes=65,new_native_executed=False,objects_independently_machine_decoded=False)
        sr=J("root/source-v3/REPORT.json");st=J("root/source-process-v3/TERMINAL.json");sq=J("root/source-process-v3/REQUEST.json")
        need(sr["status"]=="PASS_COMPLETE113_SGD_OVERLAP_WRITE_ORDER_SOURCE_ONLY" and sr["original14_limits"]==LIMITS and sr["limits"]=={"CPU":10,"wall":15,"AS":268435456,"nice":19},"original source pass/resource contract")
        need(st["status"]=="PASS" and st["exit_code"]==0 and st["wait_returned"] is True and st["stdout_EOF"] is True and st["stderr_EOF"] is True and st["total_child_CPU_seconds"]<=10 and st["elapsed_seconds"]<=15 and st["actual_resources_pass"] is True,"original source actual wait resources")
        need(sq["cpu_seconds"]==10 and sq["wall_seconds"]==15 and sq["RLIMIT_AS_bytes"]==268435456,"source request exact caps")
        for n in ("stdout","stderr"):need(matches(get("root/source-process-v3/"+n),st[n]),"complete original source stream")
        need(matches(get("root/source-process-v3/REQUEST.json"),st["request"]),"source request role binding")
        failed=[]
        for v,kind in ((1,"ValueError"),(2,"MemoryError")):
            t=J(f"root/source-process-v{v}/TERMINAL.json");r=J(f"root/source-v{v}/REPORT.json")
            need(t["exit_code"]==1 and t["status"]=="FAIL" and r["status"]=="FAIL" and r["error_type"]==kind,"original failed source identities retained")
            for n in ("stdout","stderr"):need(matches(get(f"root/source-process-v{v}/"+n),t[n]),"original source failure streams retained")
            need(matches(get(f"root/source-process-v{v}/REQUEST.json"),t["request"]),"original source failed request role")
            failed.append(dict(version=v,status=t["status"],error_type=r["error_type"],error=r["error"],terminal=pin(get(f"root/source-process-v{v}/TERMINAL.json"))))
        trees=[ast.parse(get("root/BUILD_SGD_OVERLAP_ORDER"+suffix+".py")) for suffix in ("",".v2",".v3")]
        def node(tree,name):
            xs=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name==name]
            need(len(xs)==1,"single source controller function");return ast.dump(xs[0],include_attributes=False)
        need(node(trees[0],"function_patch")==node(trees[1],"function_patch")==node(trees[2],"function_patch"),"HIA transform unchanged through source-controller fixes")
        for v in (2,3):
            rel=J(f"root/BUILDER_V{v}_SOURCE_RELATION.json")
            p=get("root/BUILD_SGD_OVERLAP_ORDER"+("" if v==2 else ".v2")+".py");q=get(f"root/BUILD_SGD_OVERLAP_ORDER.v{v}.py")
            need(rel["complete_before"].encode()==p and rel["complete_after"].encode()==q and matches(p,rel["before"]) and matches(q,rel["after"]),"whole source-controller fix relation")
        report["source_execution_history"]=dict(actual_wait_CPU=st["total_child_CPU_seconds"],actual_wall=st["elapsed_seconds"],source_limit_CPU=10,source_limit_wall=15,source_limit_AS=268435456,retained_failures=failed)
        cohort=J("root/actual-overlap12-v1/result/REPORT.json");plan=J("root/OVERLAP12_CASES.v1.json")
        need(matches(get("root/OVERLAP12_CASES.v1.json"),cohort["case_input"]),"complete predeclared case file")
        report["cohort"]=compare_cohort(cohort,plan)
        prior=J("root/basis/ORIGINAL_MIXED4_REPORT.json")["cases"]+J("root/basis/ORIGINAL_OVERLAP_STATE4_REPORT.json")["cases"]
        for i,r in enumerate(prior):
            need(same(r["torch"],cohort["cases"][i]["torch"]) and same(r["plan"],cohort["cases"][i]["plan"]),"all original8 Torch observations and plans retained")
        t=J("root/actual-overlap12-v1/TERMINAL.json");rq=get("root/actual-overlap12-v1/REQUEST.json")
        need(rq==get("root/OVERLAP12_REQUEST.v1.json"),"actual original request equals fixed plan")
        verify_terminal(t,get("root/actual-overlap12-v1/stdout.original.log"),get("root/actual-overlap12-v1/stderr.original.log"),rq,cohort)
        need(matches(get("root/CHECK_NATIVE_OVERLAP12.py"),json.loads(rq)["worker"]),"original executed worker")
        need(cohort["site_before"]==cohort["site_after"] and cohort["site_before"]["manifest"]["sha256"]=="87275efa6cea977c08150b11fca0136cc0db08a96ab09c6f0aec365920496352","actual full-site historical identity; no new Torch import")
        wire=[];total_frames=0;total_sgd=0
        expected_codes=[[0]*6,[0,611304,0],[0,0,611304,0,0],[0,0,0,611303]]+[[0,611304,0]]*4+[[611304]]*4
        for i in range(12):
            pre=f"root/actual-overlap12-v1/result/case-{i:02d}/";tr=J(pre+"transport.json")
            need(tr["exit_code"]==0 and tr["process_stopped"] is True and tr["clean_eof"] is True and tr["automatic_request_retry"] is False and tr["error"] is None and tr["cleanup_errors"]==[],"each original native session real terminal")
            need(tr["binary_before"]==tr["binary_after"]=={"bytes":IMAGE[0],"sha256":IMAGE[1]},"each session exact image before/after")
            req=get(pre+"requests.frames.bin");res=get(pre+"responses.frames.bin");events_raw=get(pre+"frames.jsonl")
            for n,b in (("requests.frames.bin",req),("responses.frames.bin",res),("frames.jsonl",events_raw)):need(matches(b,tr[n]),"complete original frame stream pin")
            need(get(pre+"stderr.bin")==get(pre+"stdout-after-responses.bin")==b"","original normal native streams empty at terminal")
            need(tr["stderr"]==tr["stdout_after_responses"]=={"bytes":0,"sha256":hashlib.sha256(b"").hexdigest()},"empty native terminal stream pins")
            rr=parse_frames(req,b"HTOWNR01");ss=parse_frames(res,b"HTOWNS01")
            ev=[json.loads(x) for x in events_raw.splitlines()]
            need(len(rr)==len(ss)==len(ev)==tr["attempted_frames"]==tr["completed_frames"],"complete frame populations no incomplete attempt")
            codes=[];sgd=[];opcounts={};fallbacks=[]
            for j,(r,s,e) in enumerate(zip(rr,ss,ev),1):
                need(e["frame"]==j and matches(r,e["request"]) and matches(s,e["response"]) and "transport_error" not in e,"all actual frame pins and sequential order")
                status,records=response(s);need(status==e["status"],"raw response matches recorded atomic status")
                body=r[16:];magic,count,extent,flags=struct.unpack_from("<8s3Q",body)
                need(magic in (b"HTORCH03",b"HTINSP01") and extent==len(body) and count==1 and len(body)>=96,"actual single complete public command body")
                words=struct.unpack_from("<8Q",body,32);opcode=words[0];opcounts[str(opcode)]=opcounts.get(str(opcode),0)+1
                if status:
                    need(status==7 and opcode in (13,41) and records==[] and words[2:]==(0,)*6,"only original client metadata/release atomic7 fallback")
                    need(j<len(rr),"complete following fallback frame")
                    following=rr[j][16:];fm,fc,fe,ff=struct.unpack_from("<8s3Q",following)
                    fw=struct.unpack_from("<8Q",following,32);sub=5 if opcode==41 else 2
                    need(fm==b"HTORCH03" and fc==1 and fe==len(following)==96 and ff==0 and fw==(147,1,sub,words[1],0,0,0,0),"exact rankN fallback with same handle")
                    fs,fr=response(ss[j])
                    need(fs==0 and len(fr)==1 and fr[0][0]==147,"following fallback actually succeeds")
                    if opcode==41:need(fr[0][1]==1 and fr[0][2]==b"","complete native public-reference release acknowledgement")
                    else:need(fr[0][1]==words[1] and len(fr[0][2])>=112 and len(fr[0][2])%8==0,"complete rankN metadata fallback")
                    fallbacks.append(dict(frame=j,opcode=opcode,status=status,next_frame=j+1,next_subcommand=sub,handle=str(words[1])))
                else:
                    need(len(records)==1 and records[0][0]==opcode,"original returned public opcode and success envelope")
                if opcode==61130:
                    need(status==0,"optimizer reply itself is successful semantic envelope")
                    need(words[1]==4 and magic==b"HTORCH03" and len(records[0][2])==16,"actual new version4 semantic protocol")
                    version,semantic=struct.unpack("<2Q",records[0][2]);need(version==4 and semantic in (0,611302,611303,611304),"actual semantic value")
                    if semantic:need(records[0][1]==0,"error does not publish momentum handle")
                    codes.append(semantic);sgd.append(dict(frame=j,semantic=semantic,request=pin(r),response=pin(s)))
            need(codes==expected_codes[i],"fixed per-case semantic reply sequence")
            total_frames+=len(rr);total_sgd+=len(codes);wire.append(dict(case=i,frames=len(rr),public_opcodes=opcounts,SGD=sgd,ordinary7_fallbacks=fallbacks,transport=pin(get(pre+"transport.json"))))
        need(total_frames==2037 and total_sgd==34,"complete actual native finite population")
        fallback_rows=[x for c in wire for x in c["ordinary7_fallbacks"]]
        need(len(fallback_rows)==56 and sum(x["opcode"]==41 for x in fallback_rows)==50 and sum(x["opcode"]==13 for x in fallback_rows)==6,"all original50 release and6 metadata atomic7 fallbacks retained")
        report["actual_wire_review"]=dict(native_sessions=12,frames=total_frames,SGD_commands=total_sgd,ordinary7_release_fallbacks=50,ordinary7_metadata_fallbacks=6,internal_overlap_replies=10,coefficient_overflow_replies=1,all_terminal_exit0_dual_EOF=True,whole_Owner_memory_snapshots_present=False,cases=wire)

        refusals=[]
        def reject(name,fn):
            try:fn()
            except AssertionError as e:refusals.append(dict(name=name,refused=True,reason=str(e)));return
            raise AssertionError("negative control incorrectly accepted: "+name)
        an="r56_sgd_shared_add_loop_v1";sn="r56_sgd_shared_scale_loop_v1";cn="r56_sgd_shared_command_v1";vn="r56_sgd_rankn_node_valid_v4"
        for n in (an,sn):
            reject(n+":mode3",lambda n=n:canonical_entry_restore(od[n],nd[n].replace(b'r67_version4:u64 = const() {"value":4}',b'r67_version4:u64 = const() {"value":3}',1)))
            reject(n+":ordinary7",lambda n=n:canonical_entry_restore(od[n],nd[n].replace(b'r67_error:u64 = const() {"value":611304}',b'r67_error:u64 = const() {"value":7}',1)))
        reject("old-element-read-operation",lambda:canonical_entry_restore(od[an],nd[an].replace(b'"function":"r56_sgd_shared_mode_get_v1"',b'"function":"r56_sgd_shared_mode_store_v1"',1)))
        reject("command-ordinary7-commit",lambda:semantic_gate(od[cn],nd[cn].replace(b'r67_internal_code:u64 = const() {"value":611304}',b'r67_internal_code:u64 = const() {"value":7}',1)))
        reject("command-remove-mode-guard",lambda:semantic_gate(od[cn],nd[cn].replace(b"bool.and(r67_internal_error,r67_semantic_selected)",b"bool.or(r67_internal_error,r67_semantic_selected)",1)))
        reject("helper-empty-count-inverted",lambda:validation_gate(od[vn],nd[vn],nd[HELPER].replace(b"compare.eq(count,zero)",b"compare.ne(count,zero)",1)))
        reject("helper-singleton-overlap",lambda:validation_gate(od[vn],nd[vn],nd[HELPER].replace(b"compare.gt(size,one_a)",b"compare.ge(size,one_a)",1)))
        reject("helper-positive-stride-overlap",lambda:validation_gate(od[vn],nd[vn],nd[HELPER].replace(b"compare.eq(stride,zero_a)",b"compare.gt(stride,zero_a)",1)))
        reject("lowrank-skip-reader-metadata",lambda:validation_gate(od[vn],nd[vn].replace(b'r67_reader_role:u64 = const() {"value":2}',b'r67_reader_role:u64 = const() {"value":0}',1),nd[HELPER]))
        mutant=copy.deepcopy(cohort);mutant["cases"][4]["native"][1]["state"][1]["momentum_version"]=0
        reject("report-lost-momentum-version",lambda:compare_cohort(mutant,plan))
        mutant2=copy.deepcopy(cohort);mutant2["cases"][4]["native"][1]["state"][1]["parameter_hex"]="00"
        reject("report-mutated-overlap-parameter",lambda:compare_cohort(mutant2,plan))
        changed_plan=copy.deepcopy(plan);changed_plan["cases"][4]["groups"][0]["options"]["weight_decay"]=0.0
        reject("changed-fixed-plan",lambda:compare_cohort(cohort,changed_plan))
        broken_terminal=copy.deepcopy(t);broken_terminal["stdout_eof"]=False
        stdout=get("root/actual-overlap12-v1/stdout.original.log");stderr=get("root/actual-overlap12-v1/stderr.original.log")
        reject("terminal-false-EOF",lambda:verify_terminal(broken_terminal,stdout,stderr,rq,cohort))
        over_cpu=copy.deepcopy(t);over_cpu["actual_child_CPU_seconds"]=90.000001
        reject("terminal-exceeded-original-CPU",lambda:verify_terminal(over_cpu,stdout,stderr,rq,cohort))
        raw_last=get("root/actual-overlap12-v1/result/case-11/responses.frames.bin")
        reject("truncated-last-native-response",lambda:parse_frames(raw_last[:-1],b"HTOWNS01"))
        reject("trailing-unparsed-native-byte",lambda:parse_frames(raw_last+b"\0",b"HTOWNS01"))
        need(len(refusals)==18,"complete independent18 refusal population")
        report["negative_controls"]=refusals
        report["qualification_boundaries"]=[
            "This review only rereads fixed original source, native records and wire bytes; it launches no model, Torch, compiler or native application.",
            "The original12 execution provides finite public state/error/lifecycle observations for its exact9177 image and fixed reference; no global numerical or Owner proof is claimed.",
            "The actual source v1 export-format failure and v2 MemoryError remain failures; v3 is a separate actual original10CPU/15wall/256MiB success.",
            "Native65 records are source/image/terminal checked here; new full MACHINE decoding and aggregate cgroup qualification are not granted.",
            "The introduced guard recognizes definite nonempty zero-stride destination overlap only; general internal overlap and every invalid descriptor remain outside this finite review.",
            "All old-mode projections are structural; no new modes1-3 native regression is claimed.",
            "The source count, original14 caps, image cap and existing error7 mapping remain unchanged in scope;611304 intentionally retains earlier completed mode4 writes."
        ]
        for k in sorted(index):get(k)
        report.update(status="PASS_INDEPENDENT_COMPLETE_SOURCE_AND_ACTUAL12_WIRE_REVIEW",fixed_input_index=pin(index_raw),input_files=len(index),input_total_bytes=sum(r["bytes"] for r in index.values()),all_inputs_whole_reread_unchanged=True,original_optim_independent_Git=pin(cp))
    except BaseException as e:
        report.update(failure=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()));raise
    finally:
        signal.alarm(0);report.update(independent_review_checks=checks,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,review_limits=dict(CPU=30,wall=60,AS=536870912))
        raw=enc(report);(a.output/"REPORT.json").write_bytes(raw)
        print(json.dumps(dict(status=report["status"],checks=checks,CPU_seconds=report["CPU_seconds"],wall_seconds=report["wall_seconds"],report=pin(raw),failure=report.get("failure")),sort_keys=True),flush=True)
if __name__=="__main__":main()
