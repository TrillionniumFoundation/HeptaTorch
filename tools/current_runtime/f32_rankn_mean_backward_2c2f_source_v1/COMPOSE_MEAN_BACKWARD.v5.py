#!/usr/bin/env python3
"""Compose tracked high-rank F32 mean from the frozen forward-only full113 parent.
Pure source preparation and original SOURCE gate; no VM, Torch or native tools.
"""
import argparse, ast, copy, gc, hashlib, json, os, re, resource, signal, stat, sys, time, types
from pathlib import Path, PurePosixPath
sys.dont_write_bytecode = True
LIMITS = {"CPU_seconds":10,"wall_seconds":15,"outer_seconds":20,"AS_bytes":268435456,"nice":19}
PATCH_PIN = {"bytes":812324,"sha256":"d62b04db9077e095c032572d7eb309139aeaa51e8c8ce794ca7562ae712e037b"}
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

PROFILE_PIN = {"bytes":68093,"sha256":"4c8679b556fe4ae32b803662438698739b77e24dd21ec6c467a4dff97a1240fd","git_blob_sha":"f3d77de28512969cc5dffe72fbcf2e122e082917"}
ENTRY_PIN = {"bytes":11421,"sha256":"606bc5b350851a67dd17941c7fc6a5b2d7391bfa2d938b25707bcfe308bcc4c2","git_blob_sha":"d0817d5d5a472d882cacd452caf5b135fe61743e"}
CLIENT_MANIFEST_PIN = {"bytes":3501,"sha256":"4c1ded7c4938fc672ceb6f0b6d8ce25f29651a6af17cf257afce358deb9a29be","git_blob_sha":"4deae9eefb85a4c58d6509db32ce0ab116fc2c6e"}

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
    a=ap.parse_args();apply_limits();started=time.monotonic()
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
    need(old_profile["source_counts"]=={"functions":4740,"blocks":45915,"instructions":218197,"units_planned":64},"frozen parent census")
    cm_raw,cm_v=read(a.client_manifest,CLIENT_MANIFEST_PIN);cm=parse(cm_raw)
    need(len(cm["files"])==16,"complete current client16")
    cr=clean(a.client);E.inventory(cr,"heptatorch",set(cm["files"]))
    client_data={};client_versions={};client_modes={}
    for n,p in cm["files"].items():
        client_data[n],client_versions[n]=read(rel(cr,n),p);client_modes[n]=rel(cr,n).stat().st_mode&0o777
    cb=P["client"]["before"].encode();ca=P["client"]["after"].encode()
    need(client_data["heptatorch/_tensor.py"]==cb,"complete current Tensor parent")
    check=cb
    for e in P["client"]["edits"]:check=one(check,e["before"].encode(),e["after"].encode(),"client forward")
    need(check==ca and pin(cb)==P["client"]["before_pin"] and pin(ca)==P["client"]["after_pin"],"client exact forward")
    for e in reversed(P["client"]["edits"]):check=one(check,e["after"].encode(),e["before"].encode(),"client inverse")
    need(check==cb,"client whole inverse");ast.parse(cb);ast.parse(ca)
    client_data["heptatorch/_tensor.py"]=ca
    manifest_name=old_profile["source_manifest"];manifest_before=old["data"][manifest_name];manifest=parse(manifest_before)
    source_prefix=str(PurePosixPath(manifest_name).parent)
    runtime_name=str(PurePosixPath(source_prefix)/manifest["runtime"]["path"])
    runtime_before=old["data"][runtime_name]
    need(pair(pin(runtime_before))==P["parent"]["runtime"],"exact forward-only runtime")
    original_functions=fnmap(runtime_before);need(len(original_functions)==4740,"4740 complete original bodies")
    changed=P["changed"];added=P["added"]
    need(set(changed)=={"command","backward_command","native_f32_owned_graph_query_r46_v1"} and len(added)==10,"exact three bodies and ten helpers")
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
    reverse=runtime[:-len(appended)]
    for e in reversed(runtime_edits):reverse=one(reverse,e["after"].encode(),e["before"].encode(),"runtime inverse/"+e["name"])
    need(reverse==runtime_before,"whole runtime forward and inverse");del reverse
    current_functions=fnmap(runtime)
    need(len(current_functions)==4750 and list(current_functions)[:4740]==list(original_functions),"all original function order plus ten")
    function_rows=[]
    for n,x in original_functions.items():
        y=current_functions[n];need(x["header"]==y["header"],"all original headers preserved")
        same=x["content"]==y["content"]
        need(same or n in changed,"all4737 other body bytes preserved "+n)
        function_rows.append({"name":n,"before":x["content"],"after":y["content"],"ABI_unchanged":True,"body_unchanged":same})
    for e in P["forward_dependency"]["complete_preserved_helpers"]:
        b=e["text"].encode();need(runtime_before.count(b)==1 and runtime.count(b)==1,"original no-grad helper unchanged "+e["name"])
    derivation_checks=[]
    for e in P["derivations"]:
        before=e["before"].encode();after=e["after"].encode()
        need(runtime_before.count(before)==1 and added[e["target"]].encode()==after,"complete original clone provider "+e["source"])
        v=before
        for q in e["edits"]:v=one(v,q["before"].encode(),q["after"].encode(),"clone "+e["target"])
        need(v==after,"clone forward")
        for q in reversed(e["edits"]):v=one(v,q["after"].encode(),q["before"].encode(),"clone inverse")
        need(v==before,"clone inverse complete")
        derivation_checks.append({"source":e["source"],"target":e["target"],"before":pin(before),"after":pin(after),"full_forward_and_inverse":True})
    counts=census(runtime)
    need(counts["functions"]==4750,"new full population")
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
    need(set(unit_function_map)==set(original_functions),"all4740 exact complete core providers covered")
    unit_targets={"layernorm_interface_r46_v1":["backward_command"],"scan3920v1_27":["native_f32_owned_graph_query_r46_v1"],"scan3920v1_28":["command"]}
    for uname,names in unit_targets.items():
        row=next(x for x in manifest["units"] if x["name"]==uname);path=str(PurePosixPath(source_prefix)/row["path"])
        before=old["data"][path];after=before;edits=[]
        def apply(b,a0,label):
            nonlocal after
            after=one(after,b,a0,uname+"/"+label);edits.append({"before":b.decode(),"after":a0.decode(),"label":label})
        for n in names:apply(changed[n]["before"].encode(),changed[n]["after"].encode(),"complete_body/"+n)
        if uname=="layernorm_interface_r46_v1":
            export=next(x for x in after.splitlines(keepends=True) if x.startswith(b"exports("))
            declared=set(re.findall(rb"^fn ([^(]+)",after,re.M))
            calls=set(re.findall(rb'"function":"([^"]+)"',appended));fresh_names={n.encode() for n in added}
            missing=sorted(calls-declared-fresh_names)
            imports=[]
            for n in missing:
                name=n.decode();need(name in original_functions,"known original external "+name)
                x=original_functions[name];imports.append(signature(runtime_before[x["offset"]:x["end"]]))
            new_export=export[:-2]+b","+b",".join(n.encode() for n in added)+b")\n"
            apply(export,new_export+b"".join(imports),"append exports and exact missing external headers")
            after+=appended
        elif uname=="scan3920v1_27":
            export=next(x for x in after.splitlines(keepends=True) if x.startswith(b"exports("))
            apply(export,export+signature(added["mean32_rankn_saved_reply_v1"].encode()),"one new exact saved-geometry import")
        else:
            declaration=next(x for x in after.splitlines(keepends=True) if x.startswith(b"fn mean32_rankn_command_v1(") and b" external()" in x)
            apply(declaration,signature(added["mean32_rankn_command_v2"].encode()),"single command external replacement")
        inverse=after[:-len(appended)] if uname=="layernorm_interface_r46_v1" else after
        for e in reversed(edits):inverse=one(inverse,e["after"].encode(),e["before"].encode(),"whole unit inverse "+uname)
        need(inverse==before,"complete unit inverse "+uname);del inverse
        parsed=old["builder"].parse_source(after,unit=True)
        need(len(parsed["signatures"])<=old_profile["original14_limits"]["functions"],"original256 declaration cap")
        if uname in ("scan3920v1_27","scan3920v1_28"):need(len(parsed["signatures"])==256,"exact occupied256 declaration boundary")
        unit_changes[path]={"name":uname,"before":pin(before),"after":pin(after),"complete_before":before.decode(),"complete_after":after.decode(),"edits":edits,"appended_helpers":list(added) if uname=="layernorm_interface_r46_v1" else [],"declarations":len(parsed["signatures"])}
        new_data[path]=after;row["sha256"]=pin(after)["sha256"];del parsed
    manifest["name"]="f32-rank5-to64-tracked-mean-backward-on4dcf-v1"
    manifest["runtime"].update(counts);manifest["runtime"]["sha256"]=pin(runtime)["sha256"]
    manifest_after=rawjson(manifest);new_data[manifest_name]=manifest_after
    relation={"schema":"heptatorch.f32-rankn-mean-backward.complete-runtime-three-unit-relation.v1",
       "parent_runtime":pin(runtime_before),"candidate_runtime":pin(runtime),"generator":own_pin,"patch":pin(patch_raw),
       "changed_original_functions":runtime_edits,"added_functions":added,"all4740_original_functions":function_rows,
       "all4737_other_complete_bodies_unchanged":True,"all_old_headers_and_function_order_unchanged":True,
       "complete_runtime_forward_inverse_equal":True,"units":unit_changes,"unchanged_unit_count":61,
       "manifest":{"path":manifest_name,"before":pin(manifest_before),"after":pin(manifest_after),"complete_before":manifest_before.decode(),"complete_after":manifest_after.decode()},
       "complete_clone_derivations":P["derivations"],"clone_inverse_checks":derivation_checks,"forward_dependency":P["forward_dependency"],
       "scope":P["scope"],"original14_limits":old_profile["original14_limits"],"native_tools_or_VM_or_Torch_executed":False}
    relation_raw=rawjson(relation);relation_pin=pin(relation_raw)
    write(out/"COMPLETE_RUNTIME_UNIT_RELATION.json",relation_raw)

    profile=copy.deepcopy(old_profile);profile["name"]=manifest["name"]
    profile["source_counts"]=dict(counts,units_planned=64)
    profile["expected_native_sha256"]=None;profile["runtime_qualified"]=False;profile["full_pytorch_rewrite_complete"]=False
    profile["source_derivation"]={"schema":"heptatorch.f32-rankn-tracked-mean-backward.source-derivation.v1",
       "parent_profile":PROFILE_PIN,"parent_runtime":pin(runtime_before),"parent_source_derivation":old_profile["source_derivation"],
       "generator":own_pin,"patch":pin(patch_raw),"complete_runtime_unit_relation":relation_pin,
       "scope":P["scope"],"changed_original_functions":list(changed),"added_private_functions":list(added),
       "changed_units":list(unit_targets),"all4737_other_complete_bodies_unchanged":True,"all61_other_units_unchanged":True,
       "all_old_ABIs_unchanged":True,"original14_limits_unchanged":True,"forward_version3_two_helpers_preserved":True,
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
    need(len(all113)==113 and sum(not x["unchanged"] for x in all113)==6,"six exact changed113 members")
    write(out/"ENTRY.py",new_entry,clean(a.entry).stat().st_mode&0o777)
    client_rows=[]
    for n,raw in sorted(client_data.items()):
        write(rel(out/"client",n),raw,client_modes[n])
        client_rows.append({"path":n,"before":cm["files"][n],"after":pin(raw),"mode":client_modes[n],"unchanged":pin(raw)==cm["files"][n]})
    need(len(client_rows)==16 and sum(not x["unchanged"] for x in client_rows)==1,"only current Tensor client changed")
    client_manifest=rawjson({"schema":"heptatorch.client16.rankn-tracked-mean.v1","files":{x["path"]:x["after"] for x in client_rows}})
    write(out/"CLIENT16_MANIFEST.json",client_manifest)
    E.recheck(old)
    del new_data,old,runtime,runtime_before,original_functions,current_functions,function_rows,relation,relation_raw,unit_changes,client_data
    gc.collect()
    N=module(new_entry,out/"ENTRY.py","_meanback_candidate_entry")
    current=N.load(package);new_check=N.check(current)
    need(new_check["source"]["complete_core_bodies_matched"]==4750,"all4750 complete bodies in64")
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
    need(sum(x["definitions"] for x in source_units)==old_unit_definition_count+10,"all original unit-local definitions plus ten new complete helpers")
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
    full={"schema":"heptatorch.f32-rankn-mean-backward.complete113-client16-inverse.v1",
       "runtime_three_unit_relation":relation_pin,"all113":all113,
       "profile":{"before":PROFILE_PIN,"after":pin(profile_raw),"complete_before":read(clean(a.package)/"PROFILE.json",PROFILE_PIN)[0].decode(),"complete_after":profile_raw.decode()},
       "entry":{"before":ENTRY_PIN,"after":pin(new_entry),"complete_before":entry_raw.decode(),"complete_after":new_entry.decode(),"edits":[{"before":expected.decode(),"after":replacement.decode()}]},
       "client":{"all16":client_rows,"completeTensorBefore":P["client"]["before"],"completeTensorAfter":P["client"]["after"],"edits":P["client"]["edits"]},
       "old_SOURCE_check":old_check,"new_SOURCE_check":new_check,"all64_unit_census":source_units,"complete64_compiler_value_names":value_name_pin,"complete64_compiler_lexical_lines":lexical_pin,
       "original14_limits":profile["original14_limits"],"all_original_limits_preserved":True,
       "complete_original_core_provider_map":unit_function_map,"original_unit_local_definitions":unit_local_definitions,"original_unit_definition_count":old_unit_definition_count,
       "native_tools_or_HIA_VM_or_Torch_executed":False,"runtime_qualified":False}
    full_raw=rawjson(full);write(out/"COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json",full_raw)
    cpu=time.process_time();wall=time.monotonic()-started
    need(cpu<10 and wall<15,"original source construction budget exceeded")
    result={"schema":"heptatorch.f32-rankn-mean-backward.complete113-source-result.v1","status":"PASS_COMPLETE113_SOURCE_ONLY",
       "parent_profile":PROFILE_PIN,"profile":pin(profile_raw),"ENTRY":pin(new_entry),"runtime":profile["files"][runtime_name],
       "source":new_check["source"],"all64_units":source_units,
       "source_imported_call_occurrences":sum(x["source_imported_call_occurrences"] for x in source_units),
       "complete_relation":pin(full_raw),"runtime_unit_relation":relation_pin,"client_manifest":pin(client_manifest),"complete64_compiler_value_names":value_name_pin,"complete64_compiler_lexical_lines":lexical_pin,
       "generator":own_pin,"patch":pin(patch_raw),"limits":LIMITS,"CPU_seconds_before_final_output":cpu,"wall_seconds_before_final_output":wall,
       "outer_wait_CPU_and_terminal_required":True,"native_tools_executed":False,"HIA_VM_executed":False,"Torch_executed":False,
       "new_mean_forward_or_backward_numerical_qualification":False,"runtime_qualified":False,"full_pytorch_rewrite_complete":False}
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
