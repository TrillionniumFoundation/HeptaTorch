#!/usr/bin/env python3
"""Ordinary, source-owned HIA intermediate components against already observed Torch."""
import argparse,gzip,hashlib,importlib.util,json,os,re,resource,signal,stat,struct,sys,time,traceback
from pathlib import Path,PurePosixPath
STEPS=20000000
VM_PIN=dict(bytes=7092,sha256="35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c")
PROFILE_PIN=dict(bytes=94435,sha256="e34eeb63596169a7c49cf62c4980d097485a3e6c7c90415335a63b19f4f2e8f2")
SOURCE_PIN=dict(bytes=15869839,sha256="3625a03be0d08625fca7ada37424ba972606e3f1ed75e9d31353c97510823547")
REF_PIN=dict(bytes=1216630,sha256="d5af9007359051d855e4299020e1d14bb36820387bde1e395c13097ce8f03503")
CASES_PIN=dict(bytes=60041,sha256="6df8c0547cedd5eaa084c1fc18fc61c8a8d2fe7ddbc4d107a43c6b811230707d")
ADMISSION_PIN=dict(bytes=86277,sha256="75e1721e4036bf6fd9af45b507f2067dff441fd3fdbb55a20445c97e9e95bf7d")
FIELDS=("dtype","rank","shape","strides","count","logical_bits","storage_words","version","requires_grad")
RP="source82/tools/current_runtime/source/runtime.hepta"
RNG="source82/tools/current_runtime/source/units/rng03.hepta"
def need(v,m):
    if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(p):
    s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink(),"regular immutable input")
    return{k:getattr(s,"st_"+k)for k in("dev","ino","size","mtime_ns","ctime_ns","mode","nlink")}
def read(p,w):
    before=physical(p);b=p.read_bytes();need(physical(p)==before,"stable input read");h=pin(b)
    for k in("bytes","sha256","git_blob_sha"):
        if k in w:need(h[k]==w[k],"whole input identity "+str(p)+" "+k)
    return b,dict(path=str(p),content=h,physical=before)
def bodies(raw,count):
    matches=list(re.finditer(rb"^fn (\w+)\([^\n]*\) -> [\s\S]*?^end\n",raw,re.M));d={m[1].decode():m[0].decode()for m in matches}
    need(len(d)==len(matches)==count,"entire full function population");return d
def forbid(event,args):
    if event in("subprocess.Popen","os.system","os.exec","os.posix_spawn")or event.startswith("socket."):raise PermissionError("component observer cannot start processes or network")
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for k in("package","admission","vm","reference","cases","output"):ap.add_argument("--"+k,type=Path,required=True)
    ap.add_argument("--reference-index",type=int,required=True);a=ap.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(120);os.nice(max(0,19-os.nice(0)))
    start,cpu=time.monotonic(),time.process_time();a.output.mkdir(parents=True,exist_ok=False)
    report=dict(schema="heptatorch.lowprecision-SGD.materialized-intermediate-source-component.v1",status="FAIL",reference_index=a.reference_index,files=[],phases=[],comparisons=[],snapshots=[],ordinary_valid_tensors_only=True,damaged_Owner_tests_executed=False,malformed_wire_tests_executed=False,original_VM_unchanged=True,host_callee_cuts=False,private_stage_component_only=True,complete_public_transaction_executed=False,actual_host_Owner_transaction_executed=False,Torch_reexecuted=False,native_HIA_executed=False,new_qualification=False,whole_Owner_qualification=False,atomic_constructor_resource_PASS=False,aggregate_cgroup_qualification=False,limits=dict(CPU=90,child_wall=120,outer_wall=150,AS=2147483648,nice=19,one_VM_cumulative_steps=STEPS),reference_fields=list(FIELDS))
    m=None;state=None;texts=None;bound=[]
    def emit(name,raw,compress=False):
        payload=gzip.compress(raw,mtime=0)if compress else raw
        if compress:need(gzip.decompress(payload)==raw,"complete gzip inverse")
        p=a.output/name
        with p.open("xb")as f:f.write(payload);f.flush();os.fsync(f.fileno())
        need(p.read_bytes()==payload,"whole output readback");row=dict(path=name,content=pin(payload))
        if compress:row["decoded"]=pin(raw)
        report["files"].append(row);return row
    def compare(actual,want,label,fields=FIELDS):
        differences=[dict(field=k,actual=actual[k],expected=want[k])for k in fields if enc(actual[k])!=enc(want[k])]
        report["comparisons"].append(dict(label=label,fields=list(fields),differences=differences));need(not differences,"fixed actual Torch mismatch "+label+" "+str(differences[:2]))
    def snap(owner,node,label):
        before=bytes(owner);stores=len(m.stores);descriptor=m.run("dptr",[owner,node]);rank=m.run("getw",[owner,descriptor]);count=m.run("getw",[owner,descriptor+8]);dtype=m.run("tensor_dtype",[owner,node])
        need(rank==2 and 0<count<=130 and dtype in(5,6),"frozen42 rank2 ordinary component domain")
        shape_at=m.run("rankn_shape_base",[owner,node]);stride_at=m.run("rankn_stride_base",[owner,node]);shape=[m.run("getw",[owner,shape_at+8*i])for i in range(rank)];strides=[m.run("getw",[owner,stride_at+8*i])for i in range(rank)]
        addresses=[m.run("u1524_rankn_fill_address",[owner,node,i])for i in range(count)];need(all(x!=0 for x in addresses),"original checked address for every element")
        logical=[m.run("typed_load",[owner,address,2])for address in addresses];unique=sorted(set(addresses));need(unique==list(range(unique[0],unique[-1]+2,2)),"complete gap-free storage in this frozen population")
        words=[m.run("typed_load",[owner,address,2])for address in unique]
        value=dict(node=node,descriptor=descriptor,dtype=dtype,rank=rank,shape=shape,strides=strides,count=count,logical_bits=logical,storage_words=words,version=m.run("tversion",[owner,node]),requires_grad=bool(m.run("getw",[owner,descriptor+32])),complete_checked_addresses=addresses,storage_address_begin=unique[0],storage_address_end=unique[-1]+2)
        need(bytes(owner)==before and len(m.stores)==stores,"complete snapshot is read-only");report["snapshots"].append(dict(label=label,value=value));return value
    def phase(label,owner,callback):
        nonlocal state
        state=owner;before=bytes(owner);step=m.steps;stores=len(m.stores);returns=len(m.returns);result=None;error=None
        try:result=callback()
        except BaseException as e:error=dict(type=type(e).__name__,message=str(e),hia_stack=getattr(e,"hia_stack",None));raise
        finally:
            after=bytes(owner);report["phases"].append(dict(label=label,result=result,error=error,step_range=[step,m.steps],store_range=[stores,len(m.stores)],return_range=[returns,len(m.returns)],before=emit(label+".state.before.gz",before,True),after=emit(label+".state.after.gz",after,True)))
        need(m.run("getw",[owner,0])==0,"clean status after ordinary phase "+label);return result
    try:
        pr,row=read(a.package/"PROFILE.json",PROFILE_PIN);bound.append(row);P=json.loads(pr)
        ar,row=read(a.admission,ADMISSION_PIN);bound.append(row);A=json.loads(ar);need(A["status"]=="PASS_INDEPENDENT_READONLY_COMPLETE4540_64_SOURCE_COMPONENT_ONLY"and A["old_constructor_atomic_resource_PASS"]is False,"independent component gate, old failure preserved")
        roles=dict(P["files"])
        for k in("builder","stack_inspector"):need(P[k]["path"]not in roles,"separate package role");roles[P[k]["path"]]=P[k]
        need(len(roles)==112 and {p.relative_to(a.package).as_posix()for p in a.package.rglob("*")if p.is_file()or p.is_symlink()}==set(roles)|{"PROFILE.json"},"whole exact113 population")
        for name,w in sorted(roles.items()):
            p=PurePosixPath(name);need(not p.is_absolute()and".."not in p.parts,"safe role");_,row=read(a.package/name,w);bound.append(row)
        need(enc(P["source_counts"])==enc(dict(functions=4540,blocks=44565,instructions=210296,units_planned=64)),"exact current4540 source")
        need(enc(P["original14_limits"])==enc(A["all_original14"]),"original14 limits retained")
        raw,_=read(a.package/RP,SOURCE_PIN);rng,_=read(a.package/RNG,roles[RNG]);texts=bodies(raw,4540);providers=bodies(rng,18)
        needed_providers={"round_f16","round_bf16"};need(needed_providers<=set(providers)and not(needed_providers&set(texts)),"both exact original external rounding providers");texts.update({name:providers[name]for name in needed_providers})
        vr,row=read(a.vm,VM_PIN);bound.append(row);rr,row=read(a.reference,REF_PIN);bound.append(row);cr,row=read(a.cases,CASES_PIN);bound.append(row)
        reference=json.loads(rr);cases=json.loads(cr);need(reference["status"]=="PASS_ACTUAL_FIXED_TORCH_ALL42_ORDINARY_MATERIALIZED_INTERMEDIATES_ONLY"and len(reference["cases"])==42,"all42 fixed actual reference")
        need(0<=a.reference_index<42,"fixed reference index");ref=reference["cases"][a.reference_index];case=ref["case"];stages=ref["stages"];config=cases["configs"]["decay-maximize-first"]
        need(case["dtype"]in(5,6)and len(case["shape"])==2 and ("rank"not in case or type(case["rank"])is int and case["rank"]==2)and case["shape"][0]==2 and 0<case["shape"][1]<=65,"entire ordinary fixture domain, fixed synthetic schema derives rank from complete shape")
        need(config==[4598175219545276416,4602678819172646912,0,4593671619917905920,0,1],"fixed optimizer scalar words preserved as Python integers")
        if ref["original_case"]is not None:need(case==cases["cases"][ref["original_case"]],"whole original case identity")
        report.update(name=ref["name"],case=case,source=pin(raw),profile=pin(pr),original42_reference=pin(rr),whole_package_before=bound,original14=P["original14_limits"],weight_decay_f64_word=config[3],fixed_flags=dict(maximize=1,decay=1,lowp_flags=3,operation=0))
        emit("FIXED_ORIGINAL_VM.py",vr);emit("EXACT_CASE_AND_REFERENCE.json",enc(ref))
        spec=importlib.util.spec_from_file_location("fixed_original_VM",a.vm);V=importlib.util.module_from_spec(spec);spec.loader.exec_module(V);sys.addaudithook(forbid);m=V.VM(texts,maximum_steps=STEPS)
        owner=bytearray(139264+m.run("so_state_size",[64,262144]));state=owner
        need(phase("initialize",owner,lambda:m.run("init_state",[owner,64,262144]))==1,"original owner init")
        nodes={}
        for role in("parameter","gradient"):
            values=[case["dtype"],2,0,len(case[role]["storage_bits"])]+case["shape"]+case[role]["strides"];geometry=struct.pack("<"+"Q"*len(values),*values);payload=struct.pack("<"+"H"*len(case[role]["storage_bits"]),*case[role]["storage_bits"]);wire=geometry+payload
            emit("fixture."+role+".ordinary-wire.gz",wire,True)
            node=phase("create-"+role,owner,lambda:m.run("rankn_create_from_wire",[wire,owner,0,len(geometry),len(geometry),len(payload),0]));need(node!=0,"original rankN creation")
            handle=phase("publish-"+role,owner,lambda:m.run("rankn_created_result",[owner,node,node]));need(handle!=0,"original public handle");nodes[role]=node
        p,g=nodes["parameter"],nodes["gradient"];report["nodes"]=nodes
        initial_p=snap(owner,p,"initial-parameter");initial_g=snap(owner,g,"initial-gradient");compare(initial_p,stages["parameter_before"],"initial-parameter");compare(initial_g,stages["gradient_before"],"initial-gradient")
        target=phase("allocate-effective-unary-layout",owner,lambda:m.run("r56_sgd_shared_call_1_v1",[owner,g,case["dtype"],1,g,g,5]));need(target not in(0,p,g),"distinct production effective tensor")
        allocated=bytes(owner);report["target"]=target
        unary=bytearray(allocated)
        need(phase("ordinary-negative-fill",unary,lambda:m.run("r56_sgd_shared_fill_loop_v1",[unary,target,g,p,case["dtype"],0,1,0,5]))==1,"original negative component")
        compare(snap(unary,target,"negative"),stages["negative"],"negative")
        decay=bytearray(allocated)
        need(phase("materialized-decay-layout",decay,lambda:m.run("r56_sgd_shared_call_2_v1",[decay,target,target,p,5]))==1,"original materialized layout caller")
        geometry_before=bytes(decay);start_stores=len(m.stores)
        report["geometry_inner_observations"]=dict(negative=m.run("r57_sgd_lowp_inner_v5",[decay,g,g,g,1]),binary_materialized=m.run("r57_sgd_lowp_inner_v5",[decay,target,target,p,0]),binary_old_broadcast_geometry=m.run("r57_sgd_lowp_inner_v5",[decay,target,g,p,0]))
        need(bytes(decay)==geometry_before and len(m.stores)==start_stores,"geometry diagnostics are read-only")
        alpha=m.run("r57_sgd_lowp_coefficient_v5",[case["dtype"],config[3]]);report["weight_decay_f32_word"]=alpha
        need(phase("fused-negative-and-decay-fill",decay,lambda:m.run("r56_sgd_shared_fill_loop_v1",[decay,target,g,p,case["dtype"],alpha,1,1,5]))==1,"fixed production fused fill")
        after=snap(decay,target,"decay");compare(after,stages["decay"],"decay");compare(after,stages["cloned"],"clone-equivalent-fields")
        compare(snap(decay,p,"final-parameter"),stages["parameter_before"],"input-parameter-unchanged");compare(snap(decay,g,"final-gradient"),stages["gradient_before"],"input-gradient-unchanged")
        compare(snap(unary,p,"unary-final-parameter"),stages["parameter_before"],"unary-input-parameter-unchanged");compare(snap(unary,g,"unary-final-gradient"),stages["gradient_before"],"unary-input-gradient-unchanged")
        need(m.steps<=STEPS and set(m.calls)<=set(texts),"one cumulative original VM and no missing provider")
        after_bind=[]
        for prior in bound:
            _,now=read(Path(prior["path"]),prior["content"]);need(now==prior,"whole physical input final re-read");after_bind.append(now)
        report["whole_package_after"]=after_bind;report["status"]="PASS_ORDINARY_MATERIALIZED_COMPONENT_AND_FIXED_TORCH_BITS_ONLY"
    except BaseException as e:
        report["failure"]=dict(type=type(e).__name__,message=str(e),hia_stack=getattr(e,"hia_stack",None),traceback=traceback.format_exc())
    finally:
        if state is not None:emit("final-current-state.gz",bytes(state),True)
        if m is not None:
            report["steps"]=m.steps;report["calls"]=dict(m.calls)
            emit("COMPLETE_ORIGINAL_VM_TRACE.json.gz",enc(dict(steps=m.steps,calls=dict(m.calls),blocks=[[n,b,v]for(n,b),v in sorted(m.blocks.items())],returns=m.returns,stores=m.stores,store_scope="Original VM has no buffer id in store rows. Phase range and complete before/after state identify each owner instance.")),True)
            called={n:dict(content=pin(texts[n].encode()),source=texts[n])for n in sorted(m.calls)};emit("COMPLETE_CALLED_SOURCE_BODIES.json.gz",enc(called),True)
        report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,configured_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),configured_AS=list(resource.getrlimit(resource.RLIMIT_AS)),nice=os.nice(0))
        if report["status"].startswith("PASS_")and(report["CPU_seconds"]>90 or report["wall_seconds"]>120):report["semantic_status"]=report["status"];report["status"]="FAIL_OBSERVED_ORIGINAL_RESOURCE_BOUND"
        payload=enc(report);(a.output/"REPORT.json").write_bytes(payload);print(json.dumps(dict(status=report["status"],reference_index=a.reference_index,name=report.get("name"),steps=report.get("steps"),CPU_seconds=report["CPU_seconds"],wall_seconds=report["wall_seconds"],failure=report.get("failure"),report=pin(payload))),flush=True)
    return 0 if report["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
