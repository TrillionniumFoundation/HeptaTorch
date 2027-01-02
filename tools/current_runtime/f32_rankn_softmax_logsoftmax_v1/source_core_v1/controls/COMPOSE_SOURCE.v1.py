#!/usr/bin/env python3
"""Add bounded F32 rank-N Softmax and LogSoftmax to exact a834 full113.
Complete original low-rank math and all previous mean/clone/gradient paths remain.
Pure source preparation and original SOURCE gate; no VM, Torch or native tools.
"""
import argparse, ast, copy, gc, hashlib, json, os, re, resource, signal, stat, sys, time, types
from pathlib import Path, PurePosixPath
sys.dont_write_bytecode = True
LIMITS = {"CPU_seconds":10,"wall_seconds":15,"outer_seconds":20,"AS_bytes":268435456,"nice":19}
PATCH_PIN = {"bytes":2275914,"sha256":"7582fc99094cba7048b762152cef814526c3c33877eed42af68644296d8d9959","git_blob_sha":"9fcd0b8d15e6543e67066972eaa30bd77521d68f"}
EXPECTED_CHANGED_ORIGINALS = ["command"]
EXPECTED_ADDED_FUNCTIONS = ["softmax32_rankn_read_v1","softmax32_rankn_lane_v1","softmax32_rankn_reduce_v1","softmax32_rankn_fill_v1","softmax32_rankn_normalize_v1","softmax32_rankn_group_v1","softmax32_rankn_forward_group_v1","logsoftmax32_rankn_eligible_v1","logsoftmax32_rankn_forward_v1","softmax32_rankn_index_v1","softmax32_rankn_load_v1","logsoftmax32_rankn_lane_v1","softmax32_rankn_allocate_v1","softmax32_rankn_tensor_v1","softmax32_rankn_command_v1"]
EXPECTED_UNIT_NAMES = ["layernorm_interface_r46_v1","scan3920v1_28"]
EXPECTED_CANDIDATE_COUNTS = {"functions":4771,"blocks":46204,"instructions":220003,"units":64}
FINAL_SCOPE_BOUND = True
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

PROFILE_PIN = {"bytes":88877,"sha256":"22b74f8d548d7651bc669824413e88229593ffa3b3e0afef806f85af6630028a","git_blob_sha":"80cf0da5f96c688a6c1eb99f81e1c620caa8ee3e"}
ENTRY_PIN = {"bytes":11421,"sha256":"5485e911af119b50bb9ab7660e2d6e806e0a1c7451349719c6e675ec0023a7c2","git_blob_sha":"1397493e2ac5472908c4141de06879d84613e5c5"}
CLIENT_MANIFEST_PIN = {"bytes":3506,"sha256":"afd6534266063279cdb45745123f1f17734905f59e13078278a361e7c34f8f0b","git_blob_sha":"b5d0b808062ae8c0354c4d470cc60b4cfe13e437"}

def signature(raw):
    header=raw.split(b"\n",1)[0]
    need(b" entry(" in header,"ordinary definition header")
    return re.sub(rb" entry\([^)]+\)$",b" external()",header)+b"\n"


COMPILER_AUTHORING_PIN = {"bytes":105593,"sha256":"6e1833fc0d70649ea1406f2c1af29f5852c3a7f8ec69072fdecedcea9bfa688b","git_blob_sha":"a7807a93e9c5c7f01b0963feabab17d02551ca16"}
COMPILER_VALUE_NAMES_LIMIT = 2048
def compiler_value_names(body):
    names=re.findall(rb"(?<![A-Za-z_0-9])([A-Za-z_][A-Za-z_0-9]*):[A-Za-z_][A-Za-z_0-9]*",body)
    ordered=list(dict.fromkeys(names))
    need(len(ordered)<=COMPILER_VALUE_NAMES_LIMIT,"fixed compiler 2048 value-name bound")
    return {"value_name_count":len(ordered),"maximum_index":len(ordered)-1 if ordered else None,
            "ordered_value_names_sha256":hashlib.sha256(b"\n".join(ordered)+b"\n").hexdigest()}

def compiler_lexical_lines(raw):
    need(raw.endswith(b"\n"),"fixed compiler final LF required")
    lines=raw.split(b"\n")[:-1]
    empty=[i+1 for i,line in enumerate(lines) if not line.strip(b" ")]
    need(not empty,"fixed compiler does not accept empty source lines")
    return {"line_count":len(lines),"empty_or_ASCII_space_only_lines":empty,"source":pin(raw)}

def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("package","entry","client","client-manifest","patch","compiler-authoring","output"):
        ap.add_argument("--"+name,type=Path,required=True)
    a=ap.parse_args()
    need(FINAL_SCOPE_BOUND and PATCH_PIN is not None and EXPECTED_CHANGED_ORIGINALS is not None and EXPECTED_ADDED_FUNCTIONS is not None and EXPECTED_UNIT_NAMES is not None and EXPECTED_CANDIDATE_COUNTS is not None,"UNBOUND_FINAL_PATCH_REFUSED_BEFORE_SOURCE_OR_OUTPUT")
    apply_limits();started=time.monotonic()
    out=fresh(a.output)
    need(out!=clean(a.package) and clean(a.package) not in out.parents and out not in clean(a.package).parents,"independent output")
    own_raw,own_v=read(Path(__file__));own_pin=pin(own_raw)
    patch_raw,patch_v=read(a.patch,PATCH_PIN);P=parse(patch_raw)
    entry_raw,entry_v=read(a.entry,ENTRY_PIN);E=module(entry_raw,a.entry,"_meanback_parent_entry")
    need(E.EXPECTED_PROFILE==pair(PROFILE_PIN),"fixed parent ENTRY")
    old=E.load(a.package);need(len(old["data"])==113,"whole parent113")
    need(pin(old["data"]["PROFILE.json"])==PROFILE_PIN,"fixed profile")
    old_profile=old["profile"];old_check=E.check(old)
    compiler_raw,compiler_v=read(a.compiler_authoring,COMPILER_AUTHORING_PIN)
    need(old_profile["toolchain"]["compiler"]=={"bytes":729088,"sha256":"77eeb4121a19091d4e61b5572f3dfdffcfef8ea83e2635c2a997816fbae584de"},"same fixed REL8 compiler binary")
    need(b"if index >= 2048:\n                return fail(w, 37)" in compiler_raw and b"if v >= 2048 or t == 0 or t > 16:" in compiler_raw and b"if v >= 2048:\n        return fail(w, 39)" in compiler_raw,"whole fixed compiler parser boundaries")
    need(old_profile["source_counts"]=={"functions":4756,"blocks":46102,"instructions":219530,"units_planned":64},"frozen parent census")
    cm_raw,cm_v=read(a.client_manifest,CLIENT_MANIFEST_PIN);cm=parse(cm_raw)
    need(len(cm["files"])==16,"complete current client16")
    cr=clean(a.client);E.inventory(cr,"heptatorch",set(cm["files"]))
    client_data={};client_versions={};client_modes={}
    for n,p in cm["files"].items():
        client_data[n],client_versions[n]=read(rel(cr,n),p);client_modes[n]=rel(cr,n).stat().st_mode&0o777
    client_name="heptatorch/_functional.py"
    cb=client_data[client_name];ca=cb
    need(P["client"]["path"]==client_name and cb==P["client"]["before"].encode() and pin(cb)==P["client"]["before_pin"],"complete current functional client before")
    for e in P["client"]["edits"]:
        ca=one(ca,e["before"].encode(),e["after"].encode(),"client forward")
    need(ca==P["client"]["after"].encode() and pin(ca)==P["client"]["after_pin"],"complete prepared functional client after")
    inverse_client=ca
    for e in reversed(P["client"]["edits"]):
        inverse_client=one(inverse_client,e["after"].encode(),e["before"].encode(),"client inverse")
    need(inverse_client==cb,"whole functional client inverse")
    ast.parse(cb);ast.parse(ca);client_data[client_name]=ca
    manifest_name=old_profile["source_manifest"];manifest_before=old["data"][manifest_name];manifest=parse(manifest_before)
    source_prefix=str(PurePosixPath(manifest_name).parent)
    runtime_name=str(PurePosixPath(source_prefix)/manifest["runtime"]["path"])
    runtime_before=old["data"][runtime_name]
    need(pair(pin(runtime_before))==P["parent"]["runtime"],"exact forward-only runtime")
    original_functions=fnmap(runtime_before);need(len(original_functions)==4756,"4756 complete original bodies")
    changed=P["changed"];added=P["added"]
    need(sorted(changed)==sorted(EXPECTED_CHANGED_ORIGINALS) and sorted(added)==sorted(EXPECTED_ADDED_FUNCTIONS),"exact frozen merged function scope")
    need(P["expected_counts"]==EXPECTED_CANDIDATE_COUNTS,"exact frozen candidate census")
    runtime=runtime_before;runtime_edits=[]
    for name,e in changed.items():
        before=e["before"].encode();after=e["after"].encode()
        need(before.split(b"\n",1)[0]==after.split(b"\n",1)[0],"old complete ABI preserved "+name)
        need(pin(before)==e["before_pin"] and pin(after)==e["after_pin"],"body pins "+name)
        v=before
        for q in e["edits"]:v=one(v,q["before"].encode(),q["after"].encode(),"body/"+name)
        need(v==after,"body forward "+name)
        for q in reversed(e["edits"]):v=one(v,q["after"].encode(),q["before"].encode(),"body reverse/"+name)
        need(v==before,"body inverse "+name)
        runtime=one(runtime,before,after,"runtime/"+name)
        runtime_edits.append(e)
    appended=b"".join(x.encode() for x in added.values())
    need(runtime.endswith(b"\n"),"runtime final LF")
    for n,b in added.items():
        need(n not in original_functions and b.startswith("fn "+n+"(") and b.endswith("\n"),"fresh complete helper "+n)
        need(len(list(FN.finditer(b.encode())))==1,"single complete helper")
    runtime+=appended
    reverse=runtime[:-len(appended)] if appended else runtime
    for e in reversed(runtime_edits):reverse=one(reverse,e["after"].encode(),e["before"].encode(),"runtime inverse/"+e["name"])
    need(reverse==runtime_before,"whole runtime forward and inverse");del reverse
    current_functions=fnmap(runtime)
    need(len(current_functions)==EXPECTED_CANDIDATE_COUNTS["functions"] and list(current_functions)[:4756]==list(original_functions),"all original function order plus explicitly declared additions")
    function_rows=[]
    for n,x in original_functions.items():
        y=current_functions[n];need(x["header"]==y["header"],"all original headers preserved")
        same=x["content"]==y["content"]
        need(same or n in changed,"all undeclared old body bytes preserved "+n)
        function_rows.append({"name":n,"before":x["content"],"after":y["content"],"ABI_unchanged":True,"body_unchanged":same})
    for n,text in P["complete_preserved_providers"].items():
        b=text.encode();need(runtime_before.count(b)==1 and runtime.count(b)==1,"complete original provider unchanged "+n)
    for n in ("mean32_rankn_tensor_v1","mean32_rankn_command_v1","native_f32_owned_graph_query_r46_v1"):
        need(n in original_functions and original_functions[n]["content"]==current_functions[n]["content"],"original no-grad and graph-query body unchanged "+n)
    for n in ("mean32_rankn_scalar_seed_v2",):
        need(n in original_functions and original_functions[n]["content"]==current_functions[n]["content"],"complete validated F64 seed helper unchanged "+n)
    seed_caller=current_functions["mean32_rankn_backward_v1"]
    seed_caller_raw=runtime[seed_caller["offset"]:seed_caller["end"]]
    need(seed_caller_raw.count(b'{"function":"mean32_rankn_scalar_seed_v2"}')==1 and b'{"function":"normalization_cast_seed_r46_v1"}' not in seed_caller_raw,"existing F64 seed dispatch preserved")
    derivation_checks=[]
    for d in P["complete_kernel_derivations"]["clones"]:
        original=d["original_name"];candidate=d["name"]
        original_body=d["before"].encode();candidate_body=d["after"].encode()
        need(original in original_functions and original_functions[original]["content"]==pin(original_body),"complete original numerical kernel identity")
        need(candidate in added and added[candidate].encode()==candidate_body,"complete private derived kernel identity")
        need(runtime_before.count(original_body)==1 and runtime.count(original_body)==1,"old complete kernel unchanged")
        need(runtime.count(candidate_body)==1,"complete private kernel uniquely added")
        derivation_checks.append({"original":original,"candidate":candidate,"before":pin(original_body),"after":pin(candidate_body),"old_body_preserved":True})
    need(len(derivation_checks)==9,"all nine complete derived kernels bound")
    counts=census(runtime)
    need(counts=={k:P["expected_counts"][k] for k in ("functions","blocks","instructions")} and counts=={k:EXPECTED_CANDIDATE_COUNTS[k] for k in ("functions","blocks","instructions")},"exact prepared full candidate census")
    new_data=dict(old["data"]);new_data[runtime_name]=runtime
    unit_changes={};unit_function_map={};unit_local_definitions=[];old_unit_definition_count=0
    for u in manifest["units"]:
        path=str(PurePosixPath(source_prefix)/u["path"]);raw=old["data"][path]
        old_defs=fnmap(raw);old_unit_definition_count+=len(old_defs)
        for n,v in old_defs.items():
            if n in original_functions and v["content"]==original_functions[n]["content"]:
                unit_function_map.setdefault(n,[]).append(u["name"])
            else:
                unit_local_definitions.append({"unit":u["name"],"name":n,"content":v["content"],"header":v["header"]})
    need(set(unit_function_map)==set(original_functions),"all4756 exact complete core providers covered")
    unit_targets=P["unit_targets"]
    need(sorted(unit_targets)==sorted(EXPECTED_UNIT_NAMES),"exact frozen physical unit scope")
    need("scan3920v1_27" not in unit_targets,"whole core graph query unit remains unchanged")
    unit_changed=[name for names in unit_targets.values() for name in names]
    need(len(unit_changed)==len(set(unit_changed)) and set(unit_changed)==set(changed),"each declared changed body has exactly one fixed physical provider")
    seen_added=[]
    for uname,names in unit_targets.items():
        row=next(x for x in manifest["units"] if x["name"]==uname);path=str(PurePosixPath(source_prefix)/row["path"])
        prepared=P["complete_unit_relations"][uname]
        before=old["data"][path]
        need(before==prepared["complete_before"].encode() and pin(before)==prepared["before"],"complete exact old unit "+uname)
        after=before;unit_edits=[]
        for e in prepared["edits"]:
            after=one(after,e["before"].encode(),e["after"].encode(),"unit forward/"+uname)
            unit_edits.append(e)
        unit_added=prepared["appended_helpers"]
        need(len(unit_added)==len(set(unit_added)) and set(unit_added).issubset(added),"explicit new unit helpers")
        unit_append=b"".join(added[n].encode() for n in unit_added)
        after+=unit_append
        need(after==prepared["complete_after"].encode() and pin(after)==prepared["after"],"complete prepared new unit "+uname)
        inverse=after[:-len(unit_append)] if unit_append else after
        for e in reversed(unit_edits):inverse=one(inverse,e["after"].encode(),e["before"].encode(),"unit inverse/"+uname)
        need(inverse==before,"complete unit forward/inverse "+uname);del inverse
        old_defs=fnmap(before);new_defs=fnmap(after)
        need(set(old_defs).issubset(new_defs),"no original physical function removed or moved "+uname)
        for name,ob in old_defs.items():
            nb=new_defs[name]
            need(ob["header"]==nb["header"],"physical old ABI "+uname+"/"+name)
            need(ob["content"]==nb["content"] or (name in names and name in changed),"undeclared physical body changed "+uname+"/"+name)
            if name in changed:
                need(after[nb["offset"]:nb["end"]]==changed[name]["after"].encode(),"physical complete declared changed body "+name)
        need(set(new_defs)-set(old_defs)==set(unit_added),"exact physical helper additions "+uname)
        seen_added.extend(unit_added)
        parsed=old["builder"].parse_source(after,unit=True)
        need(len(parsed["signatures"])<=old_profile["original14_limits"]["functions"],"original256 declaration cap")
        if uname in ("scan3920v1_27","scan3920v1_28"):need(len(parsed["signatures"])==256,"exact occupied256 declaration boundary")
        unit_changes[path]={"name":uname,"before":pin(before),"after":pin(after),"complete_before":before.decode(),"complete_after":after.decode(),"edits":unit_edits,"appended_helpers":unit_added,"declarations":len(parsed["signatures"])}
        new_data[path]=after;row["sha256"]=pin(after)["sha256"];del parsed,old_defs,new_defs
    need(len(seen_added)==len(set(seen_added)) and set(seen_added)==set(added),"each new helper has exactly one physical provider")
    manifest["name"]="rankn-softmax-logsoftmax-f32-on-a834-v1"
    manifest["runtime"].update(counts);manifest["runtime"]["sha256"]=pin(runtime)["sha256"]
    manifest_after=rawjson(manifest);new_data[manifest_name]=manifest_after
    relation={"schema":"heptatorch.rankn-softmax-logsoftmax-f32.complete-runtime-declared-unit-relation.v1",
       "parent_runtime":pin(runtime_before),"candidate_runtime":pin(runtime),"generator":own_pin,"patch":pin(patch_raw),
       "changed_original_functions":runtime_edits,"added_functions":added,"all4756_original_functions":function_rows,
       "all_undeclared_other_complete_bodies_unchanged":True,"all_old_headers_and_function_order_unchanged":True,
       "complete_runtime_forward_inverse_equal":True,"units":unit_changes,"unchanged_unit_count":64-len(unit_targets),
       "manifest":{"path":manifest_name,"before":pin(manifest_before),"after":pin(manifest_after),"complete_before":manifest_before.decode(),"complete_after":manifest_after.decode()},
       "complete_clone_derivations":P["complete_kernel_derivations"],"clone_inverse_checks":derivation_checks,"complete_preserved_seed_and_conversion_providers":P["complete_preserved_providers"],
       "scope":P["scope"],"original14_limits":old_profile["original14_limits"],"native_tools_or_VM_or_Torch_executed":False}
    relation_raw=rawjson(relation);relation_pin=pin(relation_raw)
    write(out/"COMPLETE_RUNTIME_UNIT_RELATION.json",relation_raw)

    profile=copy.deepcopy(old_profile);profile["name"]=manifest["name"]
    profile["source_counts"]=dict(counts,units_planned=64)
    profile["expected_native_sha256"]=None;profile["runtime_qualified"]=False;profile["full_pytorch_rewrite_complete"]=False
    profile["source_derivation"]={"schema":"heptatorch.rankn-softmax-logsoftmax-f32.source-derivation.v1",
       "parent_profile":PROFILE_PIN,"parent_runtime":pin(runtime_before),"parent_source_derivation":old_profile["source_derivation"],
       "generator":own_pin,"patch":pin(patch_raw),"complete_runtime_unit_relation":relation_pin,
       "scope":P["scope"],"changed_original_functions":list(changed),"added_private_functions":list(added),
       "changed_units":list(unit_targets),"all_undeclared_other_complete_bodies_unchanged":True,"all_undeclared_other_units_unchanged":True,"unchanged_unit_count":64-len(unit_targets),
       "all_old_ABIs_unchanged":True,"original14_limits_unchanged":True,"forward_version3_two_helpers_preserved":True,"validated_F64_seed_helper_and_callee_preserved":True,"all_changed_bodies_explicit_in_complete_delta":True,"client15_unchanged":True,"client_changed":["heptatorch/_functional.py"],"core_graph_query_and_unit27_unchanged":True,
       "native_or_application_qualification_inherited":False}
    for name in profile["files"]:profile["files"][name]=pair(pin(new_data[name]))
    profile_raw=rawjson(profile);new_data["PROFILE.json"]=profile_raw
    expected=next(x for x in entry_raw.splitlines(keepends=True) if x.startswith(b"EXPECTED_PROFILE = "))
    replacement=("EXPECTED_PROFILE = "+json.dumps(pair(pin(profile_raw)),separators=(",",":"))+"\n").encode()
    new_entry=one(entry_raw,expected,replacement,"exact ENTRY profile binding only")
    package=out/"package";package.mkdir()
    all113=[];old_versions=dict(old["versions"]);old_input_pins={n:pin(r) for n,r in old["data"].items()}
    for name,raw in sorted(new_data.items()):
        mode=rel(old["package"],name).stat().st_mode&0o777
        write(rel(package,name),raw,mode)
        all113.append({"path":name,"before":old_input_pins[name],"after":pin(raw),"unchanged":old["data"][name]==raw,"mode":mode})
    need(len(all113)==113 and sum(not x["unchanged"] for x in all113)==len(unit_targets)+3,"exact changed113 members: runtime, declared units, manifest, PROFILE")
    write(out/"ENTRY.py",new_entry,clean(a.entry).stat().st_mode&0o777)
    client_rows=[]
    for n,raw in sorted(client_data.items()):
        write(rel(out/"client",n),raw,client_modes[n])
        client_rows.append({"path":n,"before":cm["files"][n],"after":pin(raw),"mode":client_modes[n],"unchanged":pin(raw)==cm["files"][n]})
    need(len(client_rows)==16 and [x["path"] for x in client_rows if not x["unchanged"]]==[client_name],"exact one functional client admission change; other15 byte-identical")
    client_manifest=rawjson({"schema":"heptatorch.client16.rankn-softmax-logsoftmax-f32.v1","files":{x["path"]:x["after"] for x in client_rows}})
    write(out/"CLIENT16_MANIFEST.json",client_manifest)
    E.recheck(old)
    del new_data,old,runtime,runtime_before,original_functions,current_functions,function_rows,relation,relation_raw,unit_changes,client_data
    gc.collect()
    N=module(new_entry,out/"ENTRY.py","_meanback_candidate_entry")
    current=N.load(package);new_check=N.check(current)
    need(new_check["source"]["complete_core_bodies_matched"]==EXPECTED_CANDIDATE_COUNTS["functions"],"all exact complete bodies in64")
    source_units=[];value_name_rows=[];lexical_rows=[]
    for row in manifest["units"]:
        path=str(PurePosixPath(source_prefix)/row["path"]);raw=current["data"][path]
        lexical_rows.append(dict(compiler_lexical_lines(raw),unit=row["name"],path=path))
        parsed=current["builder"].parse_source(raw,unit=True);imports=set(parsed["imports"])
        occurrences=sum(1 for m in re.finditer(rb' = call\([^\n]*\) \{"function":"([^"]+)"\}',raw) if m[1].decode() in imports)
        source_units.append({"name":row["name"],"path":path,"source":pin(raw),"declarations":len(parsed["signatures"]),
          "definitions":len(parsed["definitions"]),"imports":len(imports),"blocks":parsed["blocks"],
          "instructions":parsed["instructions"],"source_imported_call_occurrences":occurrences})
        for match in FN.finditer(raw):
            body=match[0];name=match[1].decode()
            row_names=compiler_value_names(body)
            value_name_rows.append(dict(row_names,unit=row["name"],function=name,body=pin(body)))
        del parsed
    need(sum(x["definitions"] for x in source_units)==old_unit_definition_count+len(added),"all original unit-local definitions plus exactly declared helpers")
    for x in source_units:
        if x["name"] in ("scan3920v1_27","scan3920v1_28"):need(x["declarations"]==256,"exact final256 declarations")
    need(len(value_name_rows)==sum(x["definitions"] for x in source_units),"complete64 definition-name census")
    query_names=[x for x in value_name_rows if x["function"]=="native_f32_owned_graph_query_r46_v1"]
    need(len(query_names)==1 and query_names[0]["value_name_count"]==2044,"fixed graph query2044 names")
    value_name_report={"schema":"heptatorch.fixed-rel8-complete64-value-name-bound.v1","status":"PASS_ALL_FUNCTION_NAMES_WITHIN_ORIGINAL2048","compiler_authoring":COMPILER_AUTHORING_PIN,"compiler_binary":profile["toolchain"]["compiler"],"limit":2048,"units":64,"definitions":len(value_name_rows),"maximum_names":max(x["value_name_count"] for x in value_name_rows),"rows":value_name_rows,"new_native_executed":False}
    value_name_raw=rawjson(value_name_report);value_name_pin=pin(value_name_raw)
    write(out/"COMPLETE64_COMPILER_VALUE_NAMES.json",value_name_raw)
    need(len(lexical_rows)==64,"complete64 original lexer line census")
    lexical_report={"schema":"heptatorch.fixed-rel8-complete64-no-empty-source-lines.v1","status":"PASS_ALL64_ORIGINAL_LEXER_EMPTY_LINE_CONSTRAINT","compiler_authoring":COMPILER_AUTHORING_PIN,"compiler_binary":profile["toolchain"]["compiler"],"rows":lexical_rows,"original93a_failure_preserved":True,"new_native_executed":False}
    lexical_raw=rawjson(lexical_report);lexical_pin=pin(lexical_raw)
    write(out/"COMPLETE64_COMPILER_LEXICAL_LINES.json",lexical_raw)
    N.recheck(current);del current,value_name_rows,value_name_raw,lexical_rows,lexical_raw;gc.collect()
    for name,p in old_input_pins.items():
        _,v=read(rel(clean(a.package),name),p);need(v==old_versions[name],"parent113 physical identity unchanged")
    for n,p in cm["files"].items():
        _,v=read(rel(cr,n),p);need(v==client_versions[n],"parent client16 unchanged")
    for path,p,v in ((a.patch,PATCH_PIN,patch_v),(a.entry,ENTRY_PIN,entry_v),(a.client_manifest,CLIENT_MANIFEST_PIN,cm_v),(Path(__file__),own_pin,own_v)):
        need(read(path,p)[1]==v,"fixed control unchanged")
    need(read(a.compiler_authoring,COMPILER_AUTHORING_PIN)[1]==compiler_v,"compiler authoring original physical identity unchanged")
    E.inventory(cr,"heptatorch",set(cm["files"]))
    full={"schema":"heptatorch.rankn-softmax-logsoftmax-f32.complete113-client16-inverse.v1",
       "runtime_declared_unit_relation":relation_pin,"all113":all113,
       "profile":{"before":PROFILE_PIN,"after":pin(profile_raw),"complete_before":read(clean(a.package)/"PROFILE.json",PROFILE_PIN)[0].decode(),"complete_after":profile_raw.decode()},
       "entry":{"before":ENTRY_PIN,"after":pin(new_entry),"complete_before":entry_raw.decode(),"complete_after":new_entry.decode(),"edits":[{"before":expected.decode(),"after":replacement.decode()}]},
       "client":{"all16":client_rows,"path":client_name,"completeFunctionalBefore":cb.decode(),"completeFunctionalAfter":ca.decode(),"edits":P["client"]["edits"]},
       "old_SOURCE_check":old_check,"new_SOURCE_check":new_check,"all64_unit_census":source_units,"complete64_compiler_value_names":value_name_pin,"complete64_compiler_lexical_lines":lexical_pin,
       "original14_limits":profile["original14_limits"],"all_original_limits_preserved":True,
       "complete_original_core_provider_map":unit_function_map,"original_unit_local_definitions":unit_local_definitions,"original_unit_definition_count":old_unit_definition_count,
       "native_tools_or_HIA_VM_or_Torch_executed":False,"runtime_qualified":False}
    full_raw=rawjson(full);write(out/"COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json",full_raw)
    cpu=time.process_time();wall=time.monotonic()-started
    need(cpu<10 and wall<15,"original source construction budget exceeded")
    result={"schema":"heptatorch.rankn-softmax-logsoftmax-f32.complete113-source-result.v1","status":"PASS_COMPLETE113_SOURCE_ONLY",
       "parent_profile":PROFILE_PIN,"profile":pin(profile_raw),"ENTRY":pin(new_entry),"runtime":profile["files"][runtime_name],
       "source":new_check["source"],"all64_units":source_units,
       "source_imported_call_occurrences":sum(x["source_imported_call_occurrences"] for x in source_units),
       "complete_relation":pin(full_raw),"runtime_unit_relation":relation_pin,"client_manifest":pin(client_manifest),"complete64_compiler_value_names":value_name_pin,"complete64_compiler_lexical_lines":lexical_pin,
       "generator":own_pin,"patch":pin(patch_raw),"limits":LIMITS,"CPU_seconds_before_final_output":cpu,"wall_seconds_before_final_output":wall,
       "outer_wait_CPU_and_terminal_required":True,"native_tools_executed":False,"HIA_VM_executed":False,"Torch_executed":False,
       "new_rankn_softmax_or_logsoftmax_numerical_qualification":False,"runtime_qualified":False,"full_pytorch_rewrite_complete":False}
    write(out/"REPORT.json",rawjson(result))
    print(json.dumps({"status":result["status"],"runtime":result["runtime"],"profile":result["profile"],"counts":profile["source_counts"],"imported_calls":result["source_imported_call_occurrences"],"CPU_seconds":cpu,"wall_seconds":wall},sort_keys=True))
    return 0

if __name__=="__main__":
    try:sys.exit(main())
    except Exception as exc:
        report={"status":"FAIL_SOURCE_PREPARATION","error_type":type(exc).__name__,"error":str(exc),"native_tools_executed":False,"HIA_VM_executed":False,"Torch_executed":False}
        if "--output" in sys.argv:
            out=Path(sys.argv[sys.argv.index("--output")+1])
            if out.is_dir() and not (out/"FAILURE.json").exists():
                try:write(out/"FAILURE.json",rawjson(report))
                except Exception:pass
        print(json.dumps(report,sort_keys=True),file=sys.stderr)
        raise
