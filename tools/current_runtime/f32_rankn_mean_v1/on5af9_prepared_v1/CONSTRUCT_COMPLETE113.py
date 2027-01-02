#!/usr/bin/env python3
"""Create a new exact5af9 plus independent mean8e full113 candidate.
Only original source gates run; never compiler, linker, VM, Torch, or applications.
The enclosing supervisor must enforce10 CPU/15 wall/20 outer/256MiB.
"""
import argparse, ast, copy, gc, hashlib, json, os, re, resource, signal, stat, sys, time, types
from pathlib import Path, PurePosixPath
sys.dont_write_bytecode = True
LIMITS = {"CPU_seconds":10,"wall_seconds":15,"outer_seconds":20,"AS_bytes":268435456,"nice":19}
BASIS_PIN = {"bytes":69361,"sha256":"ee9d81ae8387eddd12bc180ebda67ed7d3843519ccd118b9cf38524af73740b9"}
PATCH_PIN = {"bytes":2315288,"sha256":"1acb898bae56dd65a01b88ce783d5cad69da188fa837fd00825b9fed10a6585b"}
def need(value, message):
    if not value: raise ValueError(message)
def rawjson(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False)+"\n").encode()
def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),
            "git_blob_sha":hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()}
def pair(p):
    return {k:p[k] for k in ("bytes","sha256")}
def parse(raw):
    def pairs(xs):
        out={}
        for k,v in xs:
            need(k not in out,"duplicate JSON key");out[k]=v
        return out
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))
def clean(path):
    p=Path(os.path.abspath(path))
    need(all(not x.is_symlink() for x in (p,*p.parents)),"symlink refused")
    return p
def version(st):
    return (st.st_dev,st.st_ino,st.st_mode,st.st_nlink,st.st_size,st.st_mtime_ns,st.st_ctime_ns)
def read(path, expected=None):
    p=clean(path);fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK|os.O_CLOEXEC)
    try:
        a=os.fstat(fd);need(stat.S_ISREG(a.st_mode),"regular input required")
        need(expected is None or a.st_size==expected["bytes"],"size mismatch "+str(p))
        blocks=[]
        while True:
            b=os.read(fd,65536)
            if not b:break
            blocks.append(b)
        raw=b"".join(blocks);b=os.fstat(fd)
        need(version(a)==version(b)==version(p.lstat()),"input changed "+str(p))
        actual=pin(raw)
        if expected:
            need(pair(actual)==pair(expected),"hash mismatch "+str(p))
            if "git_blob_sha" in expected:need(actual["git_blob_sha"]==expected["git_blob_sha"],"Git identity mismatch")
        return raw,version(b)
    finally:os.close(fd)
def rel(root,name):
    p=PurePosixPath(name)
    need(name and not p.is_absolute() and str(p)==name and ".." not in p.parts and "\\" not in name,"relative path")
    return root.joinpath(*p.parts)
def write(path,raw,mode=0o644):
    p=clean(path);p.parent.mkdir(parents=True,exist_ok=True)
    fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,mode)
    with os.fdopen(fd,"wb") as f:
        f.write(raw);f.flush();os.fsync(f.fileno())
    os.chmod(p,mode)
    need(read(p,pin(raw))[0]==raw,"write readback")
def module(raw,path,name):
    m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),"exec"),m.__dict__);return m
def one(raw,before,after,label):
    need(raw.count(before)==1,"unique old "+label)
    new=raw.replace(before,after)
    need(new.count(after)==1 and new.replace(after,before)==raw,"full inverse "+label)
    return new
FN=re.compile(rb"^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\nblock [\s\S]*?^end\n",re.M)
def census(raw):
    return {"functions":sum(1 for _ in FN.finditer(raw)),
            "blocks":len(re.findall(rb"^block ",raw,re.M)),"instructions":raw.count(b" = ")}
def fnmap(raw):
    out={}
    for m in FN.finditer(raw):
        n=m[1].decode();need(n not in out,"duplicate fn "+n)
        out[n]={"offset":m.start(),"end":m.end(),"content":pin(m[0]),"header":m[0].split(b"\n",1)[0].decode()}
    return out
def fresh(root):
    root=clean(root);need(not root.exists(),"create-only output required");root.mkdir(parents=True);return root
def apply_limits():
    resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
    signal.alarm(15)
    current=os.getpriority(os.PRIO_PROCESS,0)
    if current<19:os.nice(19-current)
    need(os.getpriority(os.PRIO_PROCESS,0)==19,"nice19 required")

def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("package","entry","client","basis","patch","output","mean-package","mean-entry","graph-relation"):ap.add_argument("--"+name,type=Path,required=True)
    a=ap.parse_args();apply_limits();started=time.monotonic()
    out=fresh(a.output);need(out!=clean(a.package) and clean(a.package) not in out.parents and out not in clean(a.package).parents,"output separate")
    basis_raw,basis_v=read(a.basis,BASIS_PIN);B=parse(basis_raw)
    patch_raw,patch_v=read(a.patch,PATCH_PIN);P=parse(patch_raw)
    entry_raw,entry_v=read(a.entry,B["parent_ENTRY"]);E=module(entry_raw,a.entry,"_exact_mean_parent_entry")
    own_raw,own_v=read(Path(__file__));own_pin=pin(own_raw)
    need(E.EXPECTED_PROFILE==pair(B["parent_profile"]),"frozen entry profile")
    need(P["original14_limits"]==B["original14_limits"],"all14 frozen limits")
    old=E.load(a.package);need(len(old["data"])==113,"complete parent113")
    need(pin(old["data"]["PROFILE.json"])==B["parent_profile"],"exact5af9 profile")
    old_check=E.check(old)
    need(old_check["source"]==B["parent_source_check"]["source"],"complete parent actual source contract")
    old_profile=old["profile"];need(old_profile["source_counts"]=={"functions":4738,"blocks":45900,"instructions":218093,"units_planned":64},"exact parent population")
    for row in B["parent_all113"]:
        need(pin(old["data"][row["path"]])=={k:row[k] for k in ("bytes","sha256","git_blob_sha")},"parent113 frozen "+row["path"])
    client_root=clean(a.client);client_data={};client_versions={};client_modes={}
    tracked={"heptatorch/"+r["path"] for r in B["parent_client16"]}
    E.inventory(client_root,"heptatorch",tracked)
    for row in B["parent_client16"]:
        name="heptatorch/"+row["path"];client_data[name],client_versions[name]=read(rel(client_root,name),row)
        client_modes[name]=rel(client_root,name).stat().st_mode&0o777
    need(len(client_data)==16,"client16")
    tensor_name="heptatorch/_tensor.py";client_before=client_data[tensor_name]
    need(client_before==P["client"]["before"].encode(),"whole current Tensor client")
    client_after=client_before
    for e in P["client"]["edits"]:client_after=one(client_after,e["before"].encode(),e["after"].encode(),"client")
    need(client_after==P["client"]["after"].encode(),"whole new client")
    ast.parse(client_before);ast.parse(client_after)
    client_data[tensor_name]=client_after
    manifest_name=old_profile["source_manifest"];manifest_before=old["data"][manifest_name];manifest=parse(manifest_before)
    source_prefix=str(PurePosixPath(manifest_name).parent)
    runtime_name=str(PurePosixPath(source_prefix)/manifest["runtime"]["path"])
    runtime_before=old["data"][runtime_name];runtime=runtime_before
    original_functions=fnmap(runtime_before)
    need(len(original_functions)==4738,"all4738 current functions")
    unit_changes={};runtime_edits=[]
    for change in P["changed"]:
        before=change["before"].encode();after=change["after"].encode()
        need(before.split(b"\n",1)[0]==after.split(b"\n",1)[0],"unchanged old ABI")
        runtime=one(runtime,before,after,"runtime/"+change["name"])
        runtime_edits.append({"name":change["name"],"before":pin(before),"after":pin(after),
                              "complete_before":change["before"],"complete_after":change["after"]})

    appended=b""
    for add in P["added"]:
        name=add["name"];body=add["text"].encode()
        need(name not in original_functions and not re.search(rb"^fn "+name.encode()+rb"\(",runtime,re.M),"new global name absent")
        need(body.endswith(b"\n") and body.startswith(b"fn "+name.encode()+b"("),"new complete body")
        appended+=body
    need(runtime.endswith(b"\n"),"aggregate exact final LF")
    runtime+=appended
    reversed_runtime=runtime[:-len(appended)]
    for e in reversed(runtime_edits):reversed_runtime=one(reversed_runtime,e["complete_after"].encode(),e["complete_before"].encode(),"reverse/"+e["name"])
    need(reversed_runtime==runtime_before,"complete runtime forward/inverse equality");del reversed_runtime
    candidate_functions=fnmap(runtime)
    need(len(candidate_functions)==4740 and list(candidate_functions)[:4738]==list(original_functions),"old function order plus2")
    body_rows=[]
    changed_names={x["name"] for x in P["changed"]}
    for name,r in original_functions.items():
        n=candidate_functions[name]
        need(r["header"]==n["header"],"all original ABI "+name)
        if name not in changed_names:need(r["content"]==n["content"],"all other body bytes "+name)
        body_rows.append({"name":name,"before":r["content"],"after":n["content"],"ABI_unchanged":True,"body_unchanged":r["content"]==n["content"]})
    counts=census(runtime);need(counts=={k:B["new_counts"][k] for k in counts},"new exact source counts")
    unit05_name=source_prefix+"/units/scan3920v1_05.hepta"
    need(pin(old["data"][unit05_name])==B["actual_math_unit05"],"whole current provider unit")
    for name,body in B["actual_math_providers"].items():
        b=body.encode();need(old["data"][unit05_name].count(b)==1 and runtime_before.count(b)==1 and runtime.count(b)==1,"full reused math provider "+name)
    new_data=dict(old["data"]);new_data[runtime_name]=runtime
    for name,u in P["units"].items():
        row=next(x for x in manifest["units"] if x["name"]==name)
        path=str(PurePosixPath(source_prefix)/row["path"]);before=u["before"].encode();after=u["after"].encode()
        need(old["data"][path]==before,"whole old unit "+name)
        need(pin(before)==u["before_pin"] and pin(after)==u["after_pin"],"full unit pins "+name)
        new_data[path]=after;row["sha256"]=pin(after)["sha256"]
        unit_changes[path]={"before":pin(before),"after":pin(after),"complete_before":u["before"],"complete_after":u["after"]}
    need(len(unit_changes)==2,"only2 changed units")
    manifest["name"]="f32-rank5-to64-nograd-mean-on5af9-v1"
    manifest["runtime"].update(counts);manifest["runtime"]["sha256"]=pin(runtime)["sha256"]
    need("expected_native_sha256" not in manifest or manifest["expected_native_sha256"] is None,"no expected old native image")
    manifest_after=rawjson(manifest);new_data[manifest_name]=manifest_after
    relation={"schema":"heptatorch.f32-rankn-mean.complete-runtime-unit-relation.v1","parent_runtime":pin(runtime_before),"candidate_runtime":pin(runtime),
      "generator":own_pin,"patch":pin(patch_raw),"changed_original_functions":runtime_edits,"added_functions":P["added"],
      "all4738_original_ABIs_and_order":body_rows,"all4737_other_complete_bodies_unchanged":True,
      "whole_runtime_forward_inverse_equal":True,"units":unit_changes,
      "manifest":{"path":manifest_name,"before":pin(manifest_before),"after":pin(manifest_after),"complete_before":manifest_before.decode(),"complete_after":manifest_after.decode()},
      "scope":P["scope"],"original14_limits":B["original14_limits"],"old_native_qualification_inherited":False,
      "actual_reused_provider_bodies":B["actual_math_providers"]}
    relation_raw=rawjson(relation);relation_pin=pin(relation_raw)
    write(out/"COMPLETE_RUNTIME_UNIT_RELATION.json",relation_raw)

    profile=copy.deepcopy(old_profile)
    profile["name"]="f32-rank5-to64-nograd-mean-on5af9-v1"
    profile["source_counts"]=dict(B["new_counts"])
    profile["expected_native_sha256"]=None
    profile["runtime_qualified"]=False;profile["full_pytorch_rewrite_complete"]=False
    profile["source_derivation"]={"schema":"heptatorch.f32-rankn-mean.source-derivation.v1",
        "parent_profile":B["parent_profile"],"parent_runtime":pin(runtime_before),
        "other_mean_parent":B["other_mean_parent"],
        "parent_source_derivation":old_profile["source_derivation"],"generator":own_pin,
        "complete_runtime_unit_relation":relation_pin,"patch":pin(patch_raw),"scope":P["scope"],
        "changed_original_functions":["command"],"added_private_functions":[x["name"] for x in P["added"]],
        "changed_units":list(P["units"]),"all_original_ABIs_unchanged":True,
        "all4737_other_complete_bodies_unchanged":True,"all62_other_units_unchanged":True,
        "original14_limits_unchanged":True,"native_or_application_qualification_inherited":False}
    for name in profile["files"]:
        profile["files"][name]=pair(pin(new_data[name]))
    profile_raw=rawjson(profile);new_data["PROFILE.json"]=profile_raw
    expected=next(x for x in entry_raw.splitlines(keepends=True) if x.startswith(b"EXPECTED_PROFILE = "))
    replacement=("EXPECTED_PROFILE = "+json.dumps(pair(pin(profile_raw)),separators=(",",":"))+"\n").encode()
    new_entry=one(entry_raw,expected,replacement,"ENTRY profile binding")
    package=out/"package";package.mkdir()
    all113=[];old_versions=dict(old["versions"]);old_input_pins={n:pin(r) for n,r in old["data"].items()}
    for name,raw in sorted(new_data.items()):
        mode=E.relative(old["package"],name).stat().st_mode&0o777
        write(rel(package,name),raw,mode)
        all113.append({"path":name,"before":old_input_pins[name],"after":pin(raw),"unchanged":old["data"][name]==raw,"mode":mode})
    need(len(all113)==113 and sum(not r["unchanged"] for r in all113)==5,"five exact changed113 members")
    write(out/"ENTRY.py",new_entry,clean(a.entry).stat().st_mode&0o777)
    client_rows=[]
    for name,raw in sorted(client_data.items()):
        write(rel(out/"client",name),raw,client_modes[name])
        prev=next(x for x in B["parent_client16"] if "heptatorch/"+x["path"]==name)
        client_rows.append({"path":name,"before":{k:prev[k] for k in ("bytes","sha256","git_blob_sha")},"after":pin(raw),"mode":client_modes[name],"unchanged":pin(raw)["sha256"]==prev["sha256"]})
    need(sum(not r["unchanged"] for r in client_rows)==1,"onlyTensor client changes")
    client_manifest=rawjson({"schema":"heptatorch.client16.frozen-mean-candidate.v1","files":{r["path"]:r["after"] for r in client_rows}})
    write(out/"CLIENT16_MANIFEST.json",client_manifest)
    E.recheck(old)
    del new_data,old,runtime,runtime_before,original_functions,candidate_functions,body_rows,relation,relation_raw,client_data
    gc.collect()
    N=module(new_entry,out/"ENTRY.py","_exact_mean_candidate_entry")
    current=N.load(package);new_check=N.check(current)
    need(new_check["source"]["module_dependencies"]==old_check["source"]["module_dependencies"],"no changed module dependency edge")
    need(new_check["source"]["complete_core_bodies_matched"]==4740,"all4740 complete bodies")
    # The complete113 loader and original builder have just rechecked all64 sources.
    source_units=[]
    for row in manifest["units"]:
        path=str(PurePosixPath(source_prefix)/row["path"]);raw=current["data"][path]
        parsed=current["builder"].parse_source(raw,unit=True)
        imports=set(parsed["imports"])
        occurrences=sum(1 for m in re.finditer(rb' = call\([^\n]*\) \{"function":"([^"]+)"\}',raw) if m[1].decode() in imports)
        source_units.append({"name":row["name"],"path":path,"source":pin(raw),"declarations":len(parsed["signatures"]),
            "definitions":len(parsed["definitions"]),"imports":len(imports),"blocks":parsed["blocks"],"instructions":parsed["instructions"],
            "source_imported_call_occurrences":occurrences})
        del parsed
    two_parent=verify_other_mean_parent(a,B,N,current,runtime_name,manifest_name)
    two_parent_raw=rawjson(two_parent);two_parent_pin=pin(two_parent_raw)
    write(out/"COMPLETE_TWO_PARENT_RELATION.json",two_parent_raw)
    del two_parent,two_parent_raw
    N.recheck(current);del current;gc.collect()
    for name,p in old_input_pins.items():
        _,v=read(rel(clean(a.package),name),p);need(v==old_versions[name],"original source physical identity changed")
    for row in B["parent_client16"]:
        name="heptatorch/"+row["path"];_,v=read(rel(client_root,name),row);need(v==client_versions[name],"original client physical identity changed")
    for path,p,v in ((a.basis,BASIS_PIN,basis_v),(a.patch,PATCH_PIN,patch_v),(a.entry,B["parent_ENTRY"],entry_v),(Path(__file__),own_pin,own_v)):
        need(read(path,p)[1]==v,"frozen control changed")
    E.inventory(client_root,"heptatorch",tracked)
    full={"schema":"heptatorch.f32-rankn-mean.complete113-client16-inverse.v1","runtime_unit_relation":relation_pin,
        "complete_two_parent_relation":two_parent_pin,
        "all113":all113,"profile":{"before":B["parent_profile"],"after":pin(profile_raw),"complete_before":load_profile_text(a.package,B["parent_profile"]),"complete_after":profile_raw.decode()},
        "entry":{"before":B["parent_ENTRY"],"after":pin(new_entry),"complete_before":entry_raw.decode(),"complete_after":new_entry.decode(),
                 "edits":[{"before":expected.decode(),"after":replacement.decode()}]},
        "client":{"all16":client_rows,"completeTensorBefore":P["client"]["before"],"completeTensorAfter":P["client"]["after"],"edits":P["client"]["edits"]},
        "old_SOURCE_check":old_check,"new_SOURCE_check":new_check,"all64_unit_census":source_units,"original14_limits":B["original14_limits"],
        "native_tools_or_HIA_VM_or_Torch_executed":False,"runtime_qualified":False}
    full_raw=rawjson(full);write(out/"COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json",full_raw)
    cpu=time.process_time();wall=time.monotonic()-started
    need(cpu<10 and wall<15,"source construction exceeded original budget")
    result={"schema":"heptatorch.f32-rankn-mean.complete113-source-result.v1","status":"PASS_COMPLETE113_SOURCE_ONLY",
        "parent_profile":B["parent_profile"],"profile":pin(profile_raw),"ENTRY":pin(new_entry),
        "runtime":profile["files"][runtime_name],"source":new_check["source"],"all64_units":source_units,
        "source_imported_call_occurrences":sum(x["source_imported_call_occurrences"] for x in source_units),
        "complete_relation":pin(full_raw),"runtime_unit_relation":relation_pin,"client_manifest":pin(client_manifest),
        "complete_two_parent_relation":two_parent_pin,
        "generator":own_pin,"basis":pin(basis_raw),"patch":pin(patch_raw),"limits":LIMITS,
        "CPU_seconds_before_final_output":cpu,"wall_seconds_before_final_output":wall,
        "outer_wait_CPU_and_terminal_required":True,"native_tools_executed":False,"HIA_VM_executed":False,"Torch_executed":False,
        "new_mean_numerical_qualification":False,"runtime_qualified":False,"full_pytorch_rewrite_complete":False}
    write(out/"REPORT.json",rawjson(result))
    print(json.dumps({"status":result["status"],"runtime":result["runtime"],"profile":result["profile"]},sort_keys=True))
    return 0
def verify_other_mean_parent(a,B,N,current,runtime_name,manifest_name):
    fixed=B["other_mean_parent"]
    graph_raw,graph_version=read(a.graph_relation,fixed["graph_relation"]);G=parse(graph_raw)
    need(G["profile"]["after"]==B["parent_profile"],"graph proof exact primary parent")
    R=G["complete_runtime_unit_relation"]
    edits=R["patch"]["changed_functions"]
    need(len(edits)==1 and edits[0]["name"]=="half_dtype_audit","one original graph function")
    e=edits[0];before=e["before"]["text"].encode();after=e["after"]["text"].encode()
    need(pin(before)=={k:e["before"][k] for k in ("bytes","sha256","git_blob_sha")} and pin(after)=={k:e["after"][k] for k in ("bytes","sha256","git_blob_sha")},"whole graph function pins")
    mean_entry,mean_entry_version=read(a.mean_entry,fixed["ENTRY"])
    mean_profile_raw,mean_profile_version=read(a.mean_package/"PROFILE.json",fixed["profile"])
    mean_profile=parse(mean_profile_raw)
    need(mean_profile["source_derivation"]["parent_profile"]==G["profile"]["before"],"two exact common8e parents")
    need(mean_profile["source_counts"]=={"functions":4740,"blocks":45913,"instructions":218191,"units_planned":64},"other mean parent population")
    rows=dict(mean_profile["files"])
    for key in ("builder","stack_inspector"):
        item=mean_profile[key];need(item["path"] not in rows,"no duplicate helper")
        rows[item["path"]]=pair(item)
    rows["PROFILE.json"]=fixed["profile"]
    need(len(rows)==113 and set(rows)==set(current["data"]),"same complete113 membership")
    for folder in mean_profile["source_roots"].values():N.inventory(clean(a.mean_package),folder,mean_profile["files"])
    differences=[];files=[];versions={}
    body_relation=[]
    for name,p in sorted(rows.items()):
        raw,v=read(rel(clean(a.mean_package),name),p);versions[name]=v
        candidate=current["data"][name];same=raw==candidate
        files.append({"path":name,"other_mean_parent":pin(raw),"candidate":pin(candidate),"unchanged":same})
        if same:continue
        differences.append(name)
        if name==runtime_name:
            transformed=one(raw,before,after,"other mean graph function")
            need(transformed==candidate,"whole other-mean runtime forward relation")
            del transformed
            om=fnmap(raw);cm=fnmap(candidate)
            need(len(om)==len(cm)==4740 and list(om)==list(cm),"all4740 complete function order")
            for fn,x in om.items():
                y=cm[fn];need(x["header"]==y["header"],"all other-parent ABI")
                if fn!="half_dtype_audit":need(x["content"]==y["content"],"all4739 other mean bodies unchanged")
                body_relation.append({"name":fn,"before":x["content"],"after":y["content"],"ABI_unchanged":True,"body_unchanged":x["content"]==y["content"]})
            del om,cm
        elif name==R["unit11"]["path"]:
            need(raw==R["unit11"]["complete_before"].encode() and candidate==R["unit11"]["complete_after"].encode(),"whole exact graph unit11")
        elif name==manifest_name:
            left=parse(raw);right=parse(candidate)
            need(len(left["units"])==len(right["units"])==64,"both full64 manifests")
            for u,vv in zip(left["units"],right["units"]):
                need(u["name"]==vv["name"] and u["path"]==vv["path"],"all64 unit order")
                if u["name"]!="scan3920v1_11":need(u==vv,"other63 manifest units unchanged")
            left["name"]=right["name"]
            left["runtime"]=right["runtime"]
            for i,u in enumerate(left["units"]):
                if u["name"]=="scan3920v1_11":left["units"][i]=right["units"][i]
            need(left==right,"manifest only unit11/runtime/name")
        else:need(name=="PROFILE.json","only four other-parent files may differ")
    need(set(differences)=={"PROFILE.json",manifest_name,runtime_name,R["unit11"]["path"]},"four exact other-parent file changes")
    del raw,candidate
    other_client=clean(a.mean_package).parent/"client"
    client_files=[]
    for name in sorted(x["path"] for x in B["parent_client16"]):
        relative_name="heptatorch/"+name
        x,v=read(rel(other_client,relative_name));y,yv=read(rel(clean(a.output)/"client",relative_name))
        need(x==y,"all16 mean client bytes retained")
        need(read(rel(other_client,relative_name),pin(x))[1]==v,"other mean client immutable")
        client_files.append({"path":relative_name,"content":pin(x),"unchanged":True})
    for name,p in sorted(rows.items()):
        need(read(rel(clean(a.mean_package),name),p)[1]==versions[name],"other mean113 physical identities immutable")
    need(read(a.mean_entry,fixed["ENTRY"])[1]==mean_entry_version,"other mean ENTRY immutable")
    need(read(a.graph_relation,fixed["graph_relation"])[1]==graph_version,"graph full relation immutable")
    return {"schema":"heptatorch.mean-on5af9.complete-second-parent-relation.v1","graph_full_relation":pin(graph_raw),
        "other_mean_profile":pin(mean_profile_raw),"other_mean_ENTRY":pin(mean_entry),
        "all113":files,"all4740_ABI_order_and_body_comparisons":body_relation,
        "all16_clients_unchanged":client_files,"changed_complete_function":e,
        "whole_runtime_forward_inverse_equal":True,"graph_unit11_exact":True,
        "all4739_other_mean_bodies_unchanged":True,"original14_limits_unchanged":True,
        "native_or_application_qualification_inherited":False}

def load_profile_text(package,p):
    return read(clean(package)/"PROFILE.json",p)[0].decode()
if __name__=="__main__":
    try:sys.exit(main())
    except Exception as exc:
        print(json.dumps({"status":"FAIL","error_type":type(exc).__name__,"error":str(exc),"native_tools_executed":False},sort_keys=True),file=sys.stderr)
        raise
