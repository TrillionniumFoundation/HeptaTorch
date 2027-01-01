#!/usr/bin/env python3
"""Repair version-4 SGD's observable internal-overlap write ordering."""
import argparse,copy,hashlib,json,os,re,resource,signal,stat,time,types
from pathlib import Path
PARENT_PROFILE=(72238,"e02a0ada181e596b540914407566f8146b37f9ee7eee324718ae850976766d54")
PARENT_RUNTIME=(15851173,"75f042c44e8a5de49429068dc3251fddf0ebc3cce9ed14be82b90386dbb0db46")
BUILDER=(18797,"e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c")
HELPER_NAME="r67_sgd_zero_stride_overlap_v4"
HELPER=b'''fn r67_sgd_zero_stride_overlap_v4(s:mutbuf,node:u64) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,node:u64)
  pointer:u64 = call(s,node) {"function":"dptr"}
  offset8:u64 = const() {"value":8}
  count_at:u64 = int.add.wrap(pointer,offset8)
  count:u64 = call(s,count_at) {"function":"getw"}
  zero:u64 = const() {"value":0}
  empty:bool = compare.eq(count,zero)
  branch empty no() metadata(s,node,pointer)
block metadata(ms:mutbuf,mn:u64,mp:u64)
  rank:u64 = call(ms,mp) {"function":"getw"}
  shape:u64 = call(ms,mn) {"function":"rankn_shape_base"}
  strides:u64 = call(ms,mn) {"function":"rankn_stride_base"}
  first:u64 = const() {"value":0}
  jump loop(ms,rank,shape,strides,first)
block loop(ls:mutbuf,lr:u64,lp:u64,lt:u64,li:u64)
  remaining:bool = compare.lt(li,lr)
  branch remaining axis(ls,lr,lp,lt,li) no()
block axis(as:mutbuf,ar:u64,ap:u64,at:u64,ai:u64)
  width:u64 = const() {"value":8}
  offset:u64 = int.mul.wrap(ai,width)
  size_at:u64 = int.add.wrap(ap,offset)
  stride_at:u64 = int.add.wrap(at,offset)
  size:u64 = call(as,size_at) {"function":"getw"}
  stride:u64 = call(as,stride_at) {"function":"getw"}
  one_a:u64 = const() {"value":1}
  zero_a:u64 = const() {"value":0}
  repeated:bool = compare.gt(size,one_a)
  zero_stride:bool = compare.eq(stride,zero_a)
  overlap:bool = bool.and(repeated,zero_stride)
  branch overlap yes() next(as,ar,ap,at,ai)
block next(ns:mutbuf,nr:u64,np:u64,nt:u64,ni:u64)
  one_n:u64 = const() {"value":1}
  following:u64 = int.add.wrap(ni,one_n)
  jump loop(ns,nr,np,nt,following)
block yes()
  yes_value:u64 = const() {"value":1}
  ret(yes_value)
block no()
  no_value:u64 = const() {"value":0}
  ret(no_value)
end
'''
def need(ok,message):
    if not ok:raise ValueError(message)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(j):return (json.dumps(j,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def put(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
    need(p.read_bytes()==b,"complete output readback")
def physical(p):
    s=p.lstat();need(stat.S_ISREG(s.st_mode) and not p.is_symlink(),"regular nonsymlink file")
    return {k:getattr(s,"st_"+k) for k in ("dev","ino","mode","size","mtime_ns","ctime_ns")}
def replace_once(body,old,new):
    need(body.count(old)==1,"one exact replacement fragment");return body.replace(old,new,1)
def function_patch(B,body,name):
    if name=="r56_sgd_rankn_node_valid_v4":
        before=b'''block old(os:mutbuf,on:u64,od:u64,orr:u64)
  inherited:u64 = call(os,on,od,orr) {"function":"r43_sgd_node_valid_v2"}
  ret(inherited)
'''
        after=b'''block old(os:mutbuf,on:u64,od:u64,orr:u64)
  r67_reader_role:u64 = const() {"value":2}
  r67_metadata:u64 = call(os,on,od,r67_reader_role) {"function":"r43_sgd_node_valid_v2"}
  r67_one:u64 = const() {"value":1}
  r67_valid:bool = compare.eq(r67_metadata,r67_one)
  branch r67_valid old_overlap(os,on,od,orr) old_invalid(r67_metadata)
block old_invalid(r67_invalid:u64)
  ret(r67_invalid)
block old_overlap(r67_s:mutbuf,r67_node:u64,r67_dtype:u64,r67_role:u64)
  r67_overlap:u64 = call(r67_s,r67_node) {"function":"r67_sgd_zero_stride_overlap_v4"}
  r67_one_overlap:u64 = const() {"value":1}
  r67_defer:bool = compare.eq(r67_overlap,r67_one_overlap)
  branch r67_defer access(r67_s,r67_node,r67_role) old_original(r67_s,r67_node,r67_dtype,r67_role)
block old_original(r67_os:mutbuf,r67_on:u64,r67_od:u64,r67_orr:u64)
  inherited:u64 = call(r67_os,r67_on,r67_od,r67_orr) {"function":"r43_sgd_node_valid_v2"}
  ret(inherited)
'''
        body=replace_once(body,before,after)
        body=replace_once(body,b"  branch layout_ok yes() argument(ys)\n",b'''  branch layout_ok yes() deferred_layout(ys,yn)
block deferred_layout(r67_ls:mutbuf,r67_ln:u64)
  r67_internal:u64 = call(r67_ls,r67_ln) {"function":"r67_sgd_zero_stride_overlap_v4"}
  r67_layout_one:u64 = const() {"value":1}
  r67_deferred:bool = compare.eq(r67_internal,r67_layout_one)
  branch r67_deferred yes() argument(r67_ls)
''')
    elif name in ("r56_sgd_shared_add_loop_v1","r56_sgd_shared_scale_loop_v1"):
        m=re.search(rb"^block start\(([^\n]*)\)\n([\s\S]*?)(?=^block )",body,re.M)
        need(m is not None,"complete original entry block")
        args=[v.split(b":") for v in m[1].split(b",")]
        declarations=m[1].decode();names=[v[0].decode() for v in args]
        oldnames=["r67_original_a"+str(i) for i in range(len(args))]
        checknames=["r67_check_a"+str(i) for i in range(len(args))]
        olddecl=",".join(n+":"+a[1].decode() for n,a in zip(oldnames,args))
        checkdecl=",".join(n+":"+a[1].decode() for n,a in zip(checknames,args))
        inner=m[2].decode()
        mapping=dict(zip(names,oldnames))
        inner=re.sub(r"\b("+ "|".join(map(re.escape,names))+r")\b",lambda x:mapping[x[0]],inner)
        entry=f'''block start({declarations})
  r67_version4:u64 = const() {{"value":4}}
  r67_selected:bool = compare.eq({names[-1]},r67_version4)
  branch r67_selected r67_overlap_check({",".join(names)}) r67_original_start({",".join(names)})
block r67_overlap_check({checkdecl})
  r67_overlapping:u64 = call({checknames[0]},{checknames[1]}) {{"function":"r67_sgd_zero_stride_overlap_v4"}}
  r67_zero:u64 = const() {{"value":0}}
  r67_clear:bool = compare.eq(r67_overlapping,r67_zero)
  branch r67_clear r67_original_start({",".join(checknames)}) r67_internal_overlap({checknames[0]})
block r67_internal_overlap(r67_failed_s:mutbuf)
  r67_error:u64 = const() {{"value":611304}}
  r67_failure:u64 = call(r67_failed_s,r67_error) {{"function":"terror"}}
  ret(r67_failure)
block r67_original_start({olddecl})
{inner}'''
        body=body[:m.start()]+entry.encode()+body[m.end():]
    elif name=="r56_sgd_shared_command_v1":
        before=b'''  semantic_failure_v4:bool = bool.or(semantic_failure_v1,semantic_failure_v3)
'''
        after=b'''  r67_previous_semantics:bool = bool.or(semantic_failure_v1,semantic_failure_v3)
  r67_internal_code:u64 = const() {"value":611304}
  r67_internal_error:bool = compare.eq(semantic_failure_p4,r67_internal_code)
  r67_semantic_version:u64 = const() {"value":4}
  r67_semantic_selected:bool = compare.eq(semantic_failure_mode,r67_semantic_version)
  r67_commit_internal:bool = bool.and(r67_internal_error,r67_semantic_selected)
  semantic_failure_v4:bool = bool.or(r67_previous_semantics,r67_commit_internal)
'''
        body=replace_once(body,before,after)
    else:raise ValueError("unexpected function")
    return body
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--package",type=Path,required=True);ap.add_argument("--output",type=Path,required=True)
    a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
    os.nice(max(0,19-os.nice(0)));signal.alarm(15);start=time.monotonic();cpu=time.process_time()
    report=dict(schema="heptatorch.sgd-overlap-order.complete-source.v1",status="FAIL",native_executed=False,Torch_executed=False,source_session11116="UNKNOWN",full_PyTorch=False,aggregate_cgroup_qualification=False)
    inputs={}
    def read(p,expected=None):
        p=p.resolve();st=physical(p);b=p.read_bytes();need(physical(p)==st,"stable whole input")
        if expected:need((len(b),hashlib.sha256(b).hexdigest())==tuple(expected),"exact frozen input "+str(p))
        row=dict(pin=pin(b),physical=st)
        if str(p) in inputs:need(inputs[str(p)]==row,"unchanged reread")
        inputs[str(p)]=row;return b
    try:
        profile_raw=read(a.package/"PROFILE.json",PARENT_PROFILE);profile=json.loads(profile_raw)
        names=set(profile["files"])|{"PROFILE.json",profile["builder"]["path"],profile["stack_inspector"]["path"]}
        need(len(names)==113 and {str(p.relative_to(a.package)) for p in a.package.rglob("*") if p.is_file()}==names,"exact113 paths")
        for n,w in profile["files"].items():read(a.package/n,(w["bytes"],w["sha256"]))
        builder_raw=read(a.package/profile["builder"]["path"],BUILDER)
        w=profile["stack_inspector"];read(a.package/w["path"],(w["bytes"],w["sha256"]))
        B=types.ModuleType("fixed_original_builder");B.__file__=str(a.package/profile["builder"]["path"])
        exec(compile(builder_raw,B.__file__,"exec"),B.__dict__)
        need(B.LIMITS==profile["original14_limits"] and len(B.LIMITS)==14,"all14 original caps")
        manifest_path=a.package/profile["source_manifest"];manifest_raw=read(manifest_path);manifest=json.loads(manifest_raw)
        def bind(p,expected=None):
            b=read(p)
            if expected:need(pin(b)["sha256"]==expected,"whole builder binding")
            return b
        runtime,old_units,old_summary=B.check_sources(manifest,manifest_path.parent,bind)
        need((len(runtime),hashlib.sha256(runtime).hexdigest())==PARENT_RUNTIME,"complete75f042 runtime")
        aggregate=B.parse_source(runtime)
        selected=["r56_sgd_rankn_node_valid_v4","r56_sgd_shared_command_v1","r56_sgd_shared_add_loop_v1","r56_sgd_shared_scale_loop_v1"]
        pairs={n:(aggregate["definitions"][n],function_patch(B,aggregate["definitions"][n],n)) for n in selected}
        need(HELPER_NAME not in aggregate["definitions"],"new unique helper")
        owners=[entry["name"] for entry,raw,parsed in old_units if set(selected)<=parsed["definitions"].keys()]
        need(owners==["scan3920v1_24"],"all four repairs have one original unit owner")
        def rewrite(raw):
            changed=[]
            for n,(old,new) in pairs.items():
                if old in raw:raw=replace_once(raw,old,new);changed.append(n)
            return raw,changed
        candidate=a.output/"package";candidate.mkdir()
        for name in sorted(names):put(candidate/name,read(a.package/name))
        runtime_rel=str((manifest_path.parent/manifest["runtime"]["path"]).relative_to(a.package))
        new_runtime,changed=rewrite(runtime);need(set(changed)==set(pairs),"all four runtime bodies")
        new_runtime+=HELPER
        (candidate/runtime_rel).write_bytes(new_runtime)
        new_manifest=copy.deepcopy(manifest);new_manifest["name"]="current4526-sgd-overlap-write-order-v4"
        unit_rows=[]
        for i,(entry,raw,parsed) in enumerate(old_units):
            new,changed=rewrite(raw)
            if entry["name"]==owners[0]:
                line=re.search(rb"^exports\(([^\n]*)\)\n",new,re.M);need(line is not None,"whole unit export list")
                new=new[:line.start()]+b"exports("+line[1]+b","+HELPER_NAME.encode()+b")\n"+new[line.end():]+HELPER
            rel=str((manifest_path.parent/entry["path"]).relative_to(a.package));(candidate/rel).write_bytes(new)
            new_manifest["units"][i]["sha256"]=pin(new)["sha256"]
            unit_rows.append(dict(name=entry["name"],path=rel,before=pin(raw),after=pin(new),changed_functions=changed))
        parsed_new=B.parse_source(new_runtime)
        new_manifest["runtime"].update(sha256=pin(new_runtime)["sha256"],**{k:parsed_new[k] for k in ("functions","blocks","instructions")})
        (candidate/profile["source_manifest"]).write_bytes(enc(new_manifest))
        def outbind(p,sha=None):
            b=p.read_bytes()
            if sha:need(pin(b)["sha256"]==sha,"candidate whole source binding")
            return b
        checked,new_units,new_summary=B.check_sources(new_manifest,(candidate/profile["source_manifest"]).parent,outbind)
        need(checked==new_runtime and new_summary["functions"]==4526 and new_summary["units_planned"]==64,"new whole64 gate")
        for n,old in aggregate["definitions"].items():
            new=parsed_new["definitions"][n]
            need(aggregate["signatures"][n]==parsed_new["signatures"][n],"all4525 original ABIs/effects")
            need(old.split(b"\n",1)[0]==new.split(b"\n",1)[0],"all4525 complete original function headers")
            if n not in pairs:need(old==new,"all4521 unchanged function bodies")
        inverse=new_runtime[:-len(HELPER)]
        for old,new in pairs.values():inverse=replace_once(inverse,new,old)
        need(inverse==runtime,"whole runtime exact inverse")
        proof=dict(schema="heptatorch.sgd-overlap-order.complete-source-relation.v1",parent_runtime=pin(runtime),candidate_runtime=pin(new_runtime),semantic_change="defer definite nonempty zero-stride destination overlap to the actual write; retain completed existing momentum updates with version-4 semantic status611304",mode_scope=4,old_versions123_write_paths_unchanged=True,ordinary_status7_not_reclassified=True,all4525_original_ABIs_and_headers_unchanged=True,all4521_other_bodies_unchanged=True,complete_runtime_inverse=True,new_helper=dict(name=HELPER_NAME,pin=pin(HELPER),text=HELPER.decode()),changed_functions={n:dict(before=pin(old),after=pin(new),before_text=old.decode(),after_text=new.decode()) for n,(old,new) in pairs.items()},all64_units=unit_rows,original14_limits=B.LIMITS)
        proof_raw=enc(proof);put(a.output/"COMPLETE_SOURCE_RELATION.json",proof_raw)
        new_profile=copy.deepcopy(profile);new_profile.update(name=new_manifest["name"],source_counts={k:new_summary[k] for k in ("functions","blocks","instructions","units_planned")})
        new_profile["files"]={n:pin((candidate/n).read_bytes()) for n in profile["files"]}
        new_profile["source_derivation"]=dict(schema="heptatorch.sgd-overlap-order.complete113.v1",parent_profile=pin(profile_raw),parent_source_derivation=profile["source_derivation"],complete_source_relation=pin(proof_raw),changed_functions=selected,new_helpers=[HELPER_NAME],runtime_qualified=False,original14_limits_unchanged=True)
        new_profile_raw=enc(new_profile);(candidate/"PROFILE.json").write_bytes(new_profile_raw)
        allowed={"name","source_counts","files","source_derivation"}
        need({k:v for k,v in profile.items() if k not in allowed}=={k:v for k,v in new_profile.items() if k not in allowed},"all other profile fields identical")
        put(a.output/"COMPLETE_PROFILE_RELATION.json",enc(dict(before=pin(profile_raw),after=pin(new_profile_raw),before_text=profile_raw.decode(),after_text=new_profile_raw.decode(),allowed_fields=sorted(allowed))))
        new_runtime_pin=pin(new_runtime)
        del runtime,aggregate,new_runtime,checked,old_units,new_units,parsed_new,inverse
        import gc
        gc.collect()
        inventory=[]
        for n in sorted(names):
            old=read(a.package/n);new=(candidate/n).read_bytes();inventory.append(dict(path=n,before=pin(old),after=pin(new),changed=old!=new))
        need(sum(r["changed"] for r in inventory)==4,"only runtime, one unit, manifest and profile change")
        need({str(p.relative_to(candidate)) for p in candidate.rglob("*") if p.is_file()}==names,"same complete113 paths")
        for p,w in list(inputs.items()):need(read(Path(p)) is not None and inputs[p]==w,"all inputs unchanged")
        report.update(status="PASS_COMPLETE113_SGD_OVERLAP_WRITE_ORDER_SOURCE_ONLY",candidate_profile=pin(new_profile_raw),candidate_runtime=new_runtime_pin,parent_profile=pin(profile_raw),source_relation=pin(proof_raw),all113_files=inventory,all64_units=unit_rows,old_summary=old_summary,new_summary=new_summary,original14_limits=B.LIMITS,inputs=inputs)
    except BaseException as e:
        report.update(error_type=type(e).__name__,error=str(e));raise
    finally:
        signal.alarm(0);report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU=10,wall=15,AS=268435456,nice=19))
        put(a.output/"REPORT.json",enc(report))
    print(json.dumps({k:report[k] for k in ("status","candidate_profile","candidate_runtime","new_summary","CPU_seconds","wall_seconds")},sort_keys=True))
if __name__=="__main__":main()

