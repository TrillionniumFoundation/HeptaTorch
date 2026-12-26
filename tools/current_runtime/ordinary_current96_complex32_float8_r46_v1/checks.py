"""Finite offline checks of the exact recorded cold products and authorities."""
import ast,hashlib,json,struct,types
from pathlib import Path
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def identity(p):return {k:p[k]for k in("bytes","sha256")}
def mod(raw,name,path):
    m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),"exec"),m.__dict__);return m
def pinned_links(x):
    if isinstance(x,dict):
        if isinstance(x.get("path"),str)and x["path"].startswith("/")and type(x.get("bytes"))is int and isinstance(x.get("sha256"),str):
            yield x
        else:
            for v in x.values():yield from pinned_links(v)
    elif isinstance(x,list):
        for v in x:yield from pinned_links(v)

def authority(read,path_pin,directory,exit_code=None):
    names=("request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json")
    six={n:path_pin(str(Path(directory)/n))for n in names}
    b={n:read(p)for n,p in six.items()}
    r,e,w=(json.loads(b[n])for n in("request.json","exit.json","exit.witness.json"))
    need(r["job_id"]==e["job_id"]==w["job_id"]and r["launch_nonce"]==e["launch_nonce"]==w["launch_nonce"],"same historical job/nonce")
    need(w["exit_sha256"]==pin(b["exit.json"])["sha256"],"witnessed complete exit")
    need(e["output_complete"]and e["output_durable"]and not e["cancelled"]and not e["timed_out"],"complete recorded terminal")
    need(all(e["log_truncated"][k]is False and e["log_synced"][k]is True and e["log_errors"][k]is None for k in("stdout","stderr")),"complete original logs")
    need(exit_code is None or e["exit_code"]==exit_code,"expected recorded exit")
    if exit_code==0:need(b["stderr.log"]==b"","successful original stderr")
    if r.get("stdin_path")is not None:need(r["stdin_path"]==str(Path(directory)/"stdin.bin"),"actual stdin path")
    return dict(job_id=r["job_id"],nonce=r["launch_nonce"],six=six,
        whole_six_utf8={n:v.decode()for n,v in b.items()},exit_code=e["exit_code"],
        resources={k:r.get(k)for k in("executable","args","cwd","env","nice","cpu_quota_percent","timeout_seconds","memory_max_bytes")})

def verify_cold(read,path_pin,source,D,cold_pin,cold_job):
    R=json.loads(read(cold_pin));need(R["status"]=="PASS_REMAINING_DTYPE_ORIGINAL64_COLD_BUILD_ONLY","original cold status")
    B=json.loads(read(R["original65"]));I=json.loads(read(R["source_index"]))
    need({r:pin(b)for r,b in source.items()}=={r:identity(p)for r,p in I["source82"].items()},"all exact current82 cold inputs")
    need(len(source)==82 and B["status"]=="PASS_NATIVE_BUILD_ONLY"and B["objects_reused"]is False and B["all_inputs_unchanged"],"whole original cold records")
    M=D.builder(source[D.BUILDER],I["source82"][D.BUILDER]["path"])
    P,U,S,owners,counts=D.source_check(M,source,"recorded cold")
    need(counts==R["counts"]and M.LIMITS==D.LIMITS==B["limits"]==I["limits"]==R["all14limits"]and len(D.LIMITS)==14,"all counts/limits")
    need(B["compiler_sha256"]==M.COMPILER and B["linker_sha256"]==M.LINKER,"fixed tool identities")
    need(B["units_planned"]==len(U)==len(B["units"])==64 and len(B["processes"])==len(R["children"])==65,"all64+1")
    need(B["module_dependencies"]==S["module_dependencies"]and B["complete_core_bodies_matched"]==4415,"original complete DAG/bodies")
    for p,h in B["inputs"].items():read(dict(path=p,**h))
    root=Path(R["original65"]["path"]).parent
    need(read(path_pin(str(root/"manifest.json")))==source[D.MANIFEST]and read(path_pin(str(root/"runtime.hepta")))==source[D.RUNTIME],"complete saved cold source")
    inspector_raw=source["tools/stack_budget/inspect_stack.py"]
    need(pin(inspector_raw)["sha256"]==B["stack_inspector_sha256"]==M.INSPECTOR,"original stack inspector")
    V=mod(inspector_raw,"original_recorded_stack_inspector","<fixed-stack-inspector>")
    views=[];objects=[];allproducts={}
    for i,((entry,raw,parsed),unit,process)in enumerate(zip(U,B["units"],B["processes"])):
        name=entry["name"];need(unit["name"]==process["name"]==name,"fixed unit order")
        saved=path_pin(str(root/(name+".hepta")));objpin=path_pin(str(root/(name+".o")));errpin=path_pin(str(root/(name+".stderr")))
        need(read(saved)==raw and read(errpin)==b"","original compiler input/stderr")
        obj=read(objpin);need(obj[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<H",obj,16)[0]==1 and struct.unpack_from("<H",obj,18)[0]==62 and len(obj)<=D.LIMITS["object_bytes"],"full ET_REL")
        need(unit["source_sha256"]==pin(raw)["sha256"]and unit["object_sha256"]==pin(obj)["sha256"]and unit["object_bytes"]==len(obj),"object/source binding")
        need(all(unit[k]==parsed[k]for k in("functions","blocks","instructions"))and unit["compiler_exit"]==unit["compiler_stderr_bytes"]==0,"original unit record")
        need(process["input_sha256"]==pin(raw)["sha256"]and process["input_bytes"]==len(raw)and process["stdout_sha256"]==pin(obj)["sha256"]and process["stdout_bytes"]==len(obj),"original compiler payload/output")
        need(process["started"]and process["exit_code"]==0 and process["stdout_EOF"]and process["stderr_EOF"]and process["stderr_bytes"]==0 and process["stderr_sha256"]==pin(b"")["sha256"],"original compiler terminal")
        child=R["children"][i];tool=str(root/"toolchain/stack-module-compiler")
        need(child==dict(executable=tool,argv=[tool],cwd=str(root),env={"PATH":""}),"exact original compiler invocation")
        views.append(V.inspect(raw,obj));objects.append(obj)
        allproducts[name]=dict(source=saved,object=objpin,stderr=errpin)
    budget=V.longest(views);need({k:v for k,v in budget.items()if k!="per_function_path_bytes"}==B["stack"],"complete decoded stack/call graph")
    need(budget["maximum_path_bytes"]<=D.LIMITS["stack_path_bytes"]and budget["required_stack_bytes"]<=D.LIMITS["stack_bytes"],"original stack limits")
    payload=b"HIACGS01"+struct.pack("<3Q",64,4,0)+b"step"+b"".join(struct.pack("<Q",len(x))+x for x in objects)
    payload_pin=path_pin(str(root/"link.request.bin"));need(len(payload)<=D.LIMITS["link_bytes"]and read(payload_pin)==payload,"complete linker payload")
    native=read(R["native"]);need(native[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<H",native,16)[0]==2 and struct.unpack_from("<H",native,18)[0]==62 and len(native)<=D.LIMITS["image_bytes"],"full ET_EXEC")
    need(B["native_sha256"]==pin(native)["sha256"]and B["native_bytes"]==len(native)and B["link_exit"]==0,"original image record")
    lp=B["processes"][-1];need(lp["name"]=="link"and lp["input_sha256"]==pin(payload)["sha256"]and lp["input_bytes"]==len(payload)and lp["stdout_sha256"]==pin(native)["sha256"]and lp["stdout_bytes"]==len(native),"link record")
    need(lp["started"]and lp["exit_code"]==0 and lp["stdout_EOF"]and lp["stderr_EOF"]and lp["stderr_bytes"]==0,"complete original linker")
    err=path_pin(str(root/"link.stderr"));need(read(err)==b""and lp["stderr_sha256"]==pin(b"")["sha256"],"link stderr")
    tool=str(root/"toolchain/stack-linker-session");need(R["children"][-1]==dict(executable=tool,argv=[tool],cwd=str(root),env={"PATH":""}),"original linker invocation")
    for name,sha in(("stack-module-compiler",M.COMPILER),("stack-linker-session",M.LINKER)):
        p=path_pin(str(root/"toolchain"/name));need(pin(read(p))["sha256"]==sha,"exact recorded tool snapshot")
    a=authority(read,path_pin,cold_job,0);rq=json.loads(a["whole_six_utf8"]["stdin.bin"]);request=json.loads(a["whole_six_utf8"]["request.json"])
    need(request["args"][:4]==["-I","-S","-B","-c"]and request["timeout_seconds"]==600 and request["memory_max_bytes"]==4294967296 and request["env"]=={},"original cold outer resources")
    controller=request["args"][4].encode();functions=[n for n in ast.parse(source[D.BUILDER]).body if isinstance(n,ast.FunctionDef)and n.name=="main"];need(len(functions)==1,"original main")
    need(b"timeout=120"in source[D.BUILDER]and b"m.main("in controller,"unchanged original compiler child timeout/call")
    old=json.loads(read(rq["parent_build"]));changed=[]
    need(len(old["units"])==64,"whole parent object table")
    for oldrow,newrow in zip(old["units"],B["units"]):
        need(oldrow["name"]==newrow["name"],"parent unit order")
        if oldrow["object_sha256"]!=newrow["object_sha256"]:changed.append(newrow["name"])
    need(changed==R["changed_objects"]and R["unchanged_objects"]==64-len(changed)==59,"original five changed objects")
    return dict(native=identity(R["native"]),units=64,processes=65,all_original_ELF_and_link_bytes=True,
        full_decoded_stack=budget,complete_objects=allproducts,link_payload=payload_pin,
        original_authority=a,original_cold_report=cold_pin,changed_objects=changed,
        source_counts=counts,limits=D.LIMITS,compiler_executed=False,native_executed=False)

def verify_reference_only(read,handoff_pin):
    H=json.loads(read(handoff_pin))
    need(H["status"]=="PASS_FIXED_REFERENCE_AND_RECORDED_ANALYSIS"and H["new_conversion_observations"]==32190 and H["new_boundary_input_records"]==7724,"original reference population")
    summaries={}
    for name,p in H["references"].items():
        R=json.loads(read(p));need(len(R["eleven_checks"])==11 and all(R["eleven_checks"].values()),"all eleven fixed oracle checks")
        need(R["cpu"]["capability"]=="AVX2"and R["cpu"]["num_threads"]==R["cpu"]["interop_threads"]==1,"recorded AVX2 single thread")
        for e in pinned_links(R):read(e)
        total=0
        for dtype,g in R["groups"].items():
            rows=json.loads(read(g["cases"]));need(len(rows)==g["input_count"],"complete original numeric input count")
            for row in rows:
                need([o["operation"]for o in row["observations"]]==row["case"]["operations"],"whole ordered operation population")
                total+=len(row["observations"])
        need(total==R["counts"]["conversion_observations"],"whole reference observations")
        summaries[name]=dict(inputs=sum(g["input_count"]for g in R["groups"].values()),observations=total,report=p)
    need(sum(x["observations"]for x in summaries.values())==32190 and sum(x["inputs"]for x in summaries.values())==7724,"complete three recorded groups")
    return dict(groups=summaries,observations=32190,new_boundary_inputs=7724,
        reference_only=True,native_comparison_for_all32190=False,Torch_executed=False)
