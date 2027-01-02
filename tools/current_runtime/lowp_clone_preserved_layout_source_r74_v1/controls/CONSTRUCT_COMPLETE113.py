#!/usr/bin/env python3
"""Compose scoped lowprecision clone leaf/layout support on exact2c2f.
Pure source preparation and original SOURCE gate; no VM, Torch or native tools.
"""
import argparse, ast, copy, gc, hashlib, json, os, re, resource, signal, stat, sys, time, types, zlib
from pathlib import Path, PurePosixPath
sys.dont_write_bytecode = True
LIMITS = {"CPU_seconds":10,"wall_seconds":15,"outer_seconds":20,"AS_bytes":268435456,"nice":19}
PATCH_PIN = {"bytes":155708,"sha256":"4a6905eca8a247e3d68e87d33a37477ff704e5f930932ed651fbf364d56b21ad","git_blob_sha":"17a07229006b0a8bef4061e0e918f651d004028e"}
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

PROFILE_PIN = {"bytes":72998,"sha256":"2e215b3efcaa0a13a10bf94535f328fa7679d90b291c6d3083ddcccf4f21a682","git_blob_sha":"fbfbab687bc6d13a3c37c28f746878a4142dec4d"}
ENTRY_PIN = {"bytes":11421,"sha256":"45deadf0aeaa95e51149ac288f275823a5727f196c83bc891a397044d77d5a25","git_blob_sha":"25b050c306742ef364b268b068ce7cfeb1d5c025"}
CLIENT_MANIFEST_PIN = {"bytes":3498,"sha256":"e34c839940ec3d48211000f261310a07c53ffafa460afb5e67b98d8d86461199","git_blob_sha":"9beef81cbc4eaabf519621aa9d2f1c1ac21cf099"}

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

CLIENT_PATCH_PIN = {"bytes":4039,"sha256":"ebb3d4f0d7a3d9f921ee837bc40504ece965988c0717dbc58c2df7a561f0b26d","git_blob_sha":"3ecc982e840a6d5cb1789d7357187c9a07b82d7b"}
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("package","entry","client","client-manifest","client-patch","patch","legacy-runtime","compiler-authoring","output"):
        ap.add_argument("--"+name,type=Path,required=True)
    a=ap.parse_args();apply_limits();started=time.monotonic()
    out=fresh(a.output)
    need(out!=clean(a.package) and clean(a.package) not in out.parents and out not in clean(a.package).parents,"independent output")
    own_raw,own_v=read(Path(__file__));own_pin=pin(own_raw)
    patch_raw,patch_v=read(a.patch,PATCH_PIN);P=parse(patch_raw)
    entry_raw,entry_v=read(a.entry,ENTRY_PIN);E=module(entry_raw,a.entry,"_clone74_parent_entry")
    need(E.EXPECTED_PROFILE==pair(PROFILE_PIN),"fixed parent ENTRY")
    old=E.load(a.package);need(len(old["data"])==113,"whole parent113")
    need(pin(old["data"]["PROFILE.json"])==PROFILE_PIN,"fixed2c2f profile")
    old_profile=old["profile"];old_check=E.check(old)
    need(old_profile["source_counts"]=={"functions":4750,"blocks":45989,"instructions":218539,"units_planned":64},"frozen2c2f census")
    compiler_raw,compiler_v=read(a.compiler_authoring,COMPILER_AUTHORING_PIN)
    need(old_profile["toolchain"]["compiler"]=={"bytes":729088,"sha256":"77eeb4121a19091d4e61b5572f3dfdffcfef8ea83e2635c2a997816fbae584de"},"fixed REL8 producer")
    need(b"if index >= 2048:\n                return fail(w, 37)" in compiler_raw and b"if v >= 2048 or t == 0 or t > 16:" in compiler_raw and b"if v >= 2048:\n        return fail(w, 39)" in compiler_raw,"whole fixed compiler parser boundaries")
    manifest_name=old_profile["source_manifest"];manifest_before=old["data"][manifest_name];manifest=parse(manifest_before)
    source_prefix=str(PurePosixPath(manifest_name).parent)
    runtime_name=str(PurePosixPath(source_prefix)/manifest["runtime"]["path"])
    runtime_before=old["data"][runtime_name]
    need(pair(pin(runtime_before))==P["parent"]["runtime"],"exact2c2f runtime")
    original_functions=fnmap(runtime_before);need(len(original_functions)==4750,"all4750 original bodies")
    changed={e["name"]:e for e in P["changed"]};added={e["name"]:e for e in P["added"]}
    need(set(changed)=={"native_half_contiguous_view_graph_r70_v1","normalization_cast_backward_r46_v1"} and len(added)==4,"two exact old bodies and four private clones")
    legacy,legacy_v=read(a.legacy_runtime,P["parent"]["legacy_runtime"])
    comparison=[]
    for e in P["changed"]:
        b=e["before"].encode();need(legacy.count(b)==1 and runtime_before.count(b)==1,"complete old changed body same in4dcf and2c2f")
        comparison.append({"name":e["name"],"content":pin(b),"whole_body_equal_in4dcf_and2c2f":True})
    for e in P["added"]:
        b=e["source_before"].encode();need(legacy.count(b)==1 and runtime_before.count(b)==1,"complete private provider same in4dcf and2c2f")
        comparison.append({"name":e["source_function"],"content":pin(b),"whole_body_equal_in4dcf_and2c2f":True})
    del legacy
    runtime=runtime_before
    for n,e in changed.items():
        before=e["before"].encode();after=e["after"].encode()
        need(before.split(b"\n",1)[0]==after.split(b"\n",1)[0],"unchanged exact old ABI")
        need(pin(before)==e["before_pin"] and pin(after)==e["after_pin"],"complete body pins")
        v=before
        for q in e["edits"]:v=one(v,q["before"].encode(),q["after"].encode(),"body forward")
        need(v==after,"body forward exact")
        for q in reversed(e["edits"]):v=one(v,q["after"].encode(),q["before"].encode(),"body inverse")
        need(v==before,"body inverse exact")
        runtime=one(runtime,before,after,"runtime/"+n)
    appended=b""
    clone_relations=[]
    for n,e in added.items():
        b=e["source_before"].encode();body=e["text"].encode();v=b
        need(pin(b)==e["source_pin"] and pin(body)==e["pin"],"clone whole pins")
        for q in e["edits"]:v=one(v,q["before"].encode(),q["after"].encode(),"clone forward")
        need(v==body,"clone forward exact")
        for q in reversed(e["edits"]):v=one(v,q["after"].encode(),q["before"].encode(),"clone inverse")
        need(v==b and n not in original_functions and len(list(FN.finditer(body)))==1,"complete clone inverse/fresh single body")
        appended+=body;clone_relations.append({"name":n,"original_function":e["source_function"],"all_edits_forward_and_reverse":True})
    runtime+=appended
    inverse=runtime[:-len(appended)]
    for e in reversed(P["changed"]):inverse=one(inverse,e["after"].encode(),e["before"].encode(),"whole runtime inverse")
    need(inverse==runtime_before,"whole runtime inverse");del inverse
    current_functions=fnmap(runtime)
    need(len(current_functions)==4754 and list(current_functions)[:4750]==list(original_functions),"all4750 order and four appended bodies")
    function_rows=[]
    for n,x in original_functions.items():
        y=current_functions[n];same=x["content"]==y["content"]
        need(x["header"]==y["header"] and (same or n in changed),"old ABI and all4748 other bodies")
        function_rows.append({"name":n,"before":x["content"],"after":y["content"],"ABI_unchanged":True,"body_unchanged":same})
    for e in P["added"]:
        need(runtime.count(e["source_before"].encode())==1,"all original global provider bodies remain")
    counts=census(runtime)
    need(counts=={"functions":4754,"blocks":46086,"instructions":219439},"exact expected new census")
    new_data=dict(old["data"]);new_data[runtime_name]=runtime
    unit_changes={};unit_function_map={}
    for u in manifest["units"]:
        path=str(PurePosixPath(source_prefix)/u["path"])
        for n,x in fnmap(old["data"][path]).items():
            if n in original_functions and x["content"]==original_functions[n]["content"]:unit_function_map.setdefault(n,[]).append(u["name"])
    need(set(unit_function_map)==set(original_functions),"all4750 complete original providers")
    unit_targets={"normalization_cast_low_r46_v1":["native_half_contiguous_view_graph_r70_v1"],"normalization_cast_high_r46_v1":["normalization_cast_backward_r46_v1"]}
    for uname,names in unit_targets.items():
        row=next(x for x in manifest["units"] if x["name"]==uname)
        path=str(PurePosixPath(source_prefix)/row["path"]);before=old["data"][path];after=before;edits=[]
        def apply(b,a0,label):
            nonlocal after
            after=one(after,b,a0,uname+"/"+label);edits.append({"before":b.decode(),"after":a0.decode(),"label":label})
        for n in names:
            need(unit_function_map[n]==[uname],"exact sole old unit provider "+n)
            apply(changed[n]["before"].encode(),changed[n]["after"].encode(),"complete body "+n)
        new_import_names=[]
        if uname=="normalization_cast_low_r46_v1":
            exported=next(x for x in after.splitlines(keepends=True) if x.startswith(b"exports("))
            declared=set(re.findall(rb"^fn ([^(]+)",after,re.M));fresh_names={n.encode() for n in added}
            required=set(re.findall(rb'"function":"([^"]+)"',appended))
            missing=sorted(required-declared-fresh_names);imports=[]
            for n in missing:
                name=n.decode();need(name in original_functions,"exact old import provider")
                x=original_functions[name];imports.append(signature(runtime_before[x["offset"]:x["end"]]));new_import_names.append(name)
            replacement=exported[:-2]+b","+b",".join(n.encode() for n in added)+b")\n"+b"".join(imports)
            apply(exported,replacement,"new helper exports and exact original external headers")
            after+=appended
        undo=after[:-len(appended)] if uname=="normalization_cast_low_r46_v1" else after
        for e in reversed(edits):undo=one(undo,e["after"].encode(),e["before"].encode(),"whole unit inverse")
        need(undo==before,"whole unit inverse");del undo
        parsed=old["builder"].parse_source(after,unit=True)
        need(len(parsed["signatures"])<=old_profile["original14_limits"]["functions"],"original256 declarations")
        unit_changes[path]={"name":uname,"before":pin(before),"after":pin(after),"complete_before":before.decode(),"complete_after":after.decode(),"edits":edits,"appended_helpers":list(added) if uname=="normalization_cast_low_r46_v1" else [],"added_original_imports":new_import_names,"declarations":len(parsed["signatures"])}
        new_data[path]=after;row["sha256"]=pin(after)["sha256"];del parsed
    manifest["name"]="lowp-clone-preserve-leaf-layout-on2c2f-r74-v1"
    manifest["runtime"].update(counts);manifest["runtime"]["sha256"]=pin(runtime)["sha256"]
    manifest_after=rawjson(manifest);new_data[manifest_name]=manifest_after
    relation={"schema":"heptatorch.lowp-clone-preserve.complete-runtime-unit-inverse.r74.v1","parent_runtime":pin(runtime_before),"candidate_runtime":pin(runtime),"patch":P,"patch_pin":pin(patch_raw),"generator":own_pin,"all4750_original_functions":function_rows,"all4748_other_original_bodies_unchanged":True,"all_old_headers_and_order_unchanged":True,"runtime_inverse_equal":True,"complete_4dcf_and2c2f_provider_equality":comparison,"clone_relations":clone_relations,"units":unit_changes,"unchanged_unit_count":62,"manifest":{"path":manifest_name,"before":pin(manifest_before),"after":pin(manifest_after),"complete_before":manifest_before.decode(),"complete_after":manifest_after.decode()},"all_original14_limits":old_profile["original14_limits"],"native_or_application_qualification_inherited":False}
    relation_raw=rawjson(relation);write(out/"COMPLETE_RUNTIME_UNIT_RELATION.json",relation_raw)
    profile=copy.deepcopy(old_profile)
    profile["name"]="lowp-clone-preserve-leaf-layout-on2c2f-r74-v1"
    profile["source_counts"]={**counts,"units_planned":64}
    profile["expected_native_sha256"]=None;profile["runtime_qualified"]=False;profile["full_pytorch_rewrite_complete"]=False
    profile["source_derivation"]={"schema":"heptatorch.lowp-clone-preserve.source-derivation.r74.v1","parent_profile":PROFILE_PIN,"parent_runtime":pin(runtime_before),"parent_source_derivation":old_profile["source_derivation"],"generator":own_pin,"patch":pin(patch_raw),"complete_runtime_unit_relation":pin(relation_raw),"changed_original_functions":list(changed),"added_private_functions":list(added),"changed_units":list(unit_targets),"all4748_other_original_bodies_unchanged":True,"all62_other_units_unchanged":True,"all_original14_limits_unchanged":True,"scope":P["scope"],"native_or_application_qualification_inherited":False}
    for name in profile["files"]:profile["files"][name]=pair(pin(new_data[name]))
    profile_raw=rawjson(profile);new_data["PROFILE.json"]=profile_raw
    bind=next(x for x in entry_raw.splitlines(keepends=True) if x.startswith(b"EXPECTED_PROFILE = "))
    binding=("EXPECTED_PROFILE = "+json.dumps(pair(pin(profile_raw)),separators=(",",":"))+"\n").encode()
    new_entry=one(entry_raw,bind,binding,"single ENTRY binding")
    all113=[];package=out/"package";package.mkdir()
    for n,b in sorted(new_data.items()):
        mode=rel(old["package"],n).stat().st_mode&0o777;write(rel(package,n),b,mode)
        all113.append({"path":n,"before":pin(old["data"][n]),"after":pin(b),"unchanged":old["data"][n]==b,"mode":mode})
    need(len(all113)==113 and sum(not x["unchanged"] for x in all113)==5,"exact five changed113 members")
    write(out/"ENTRY.py",new_entry,clean(a.entry).stat().st_mode&0o777)
    cm_raw,cm_v=read(a.client_manifest,CLIENT_MANIFEST_PIN);cm=parse(cm_raw)
    cp_raw,cp_v=read(a.client_patch,CLIENT_PATCH_PIN);CP=parse(cp_raw)
    need(len(cm["files"])==16 and len(CP["edits"])==1 and CP["edits"][0]["method"]=="Tensor.clone","current16 and exact clone-only client edit")
    cr=clean(a.client);E.inventory(cr,"heptatorch",set(cm["files"]))
    client_data={};client_versions={};client_rows=[]
    for n,p in cm["files"].items():
        b,v=read(rel(cr,n),p);client_versions[n]=v;after=b
        if n=="heptatorch/_tensor.py":
            e=CP["edits"][0];after=one(b,e["before"].encode(),e["after"].encode(),"exact same clone method")
            ast.parse(b);ast.parse(after)
            bt=ast.parse(b);at=ast.parse(after)
            def remove_clone(tree):
                cls=next(x for x in tree.body if isinstance(x,ast.ClassDef) and x.name=="Tensor")
                oldcount=len(cls.body);cls.body=[x for x in cls.body if not(isinstance(x,ast.FunctionDef) and x.name=="clone")]
                need(len(cls.body)==oldcount-1,"one complete clone method");return ast.dump(tree,include_attributes=False)
            need(remove_clone(bt)==remove_clone(at),"all other current Tensor AST unchanged")
            client_relation={"before":pin(b),"after":pin(after),"complete_before":b.decode(),"complete_after":after.decode(),"exact_original_clone_edit":e,"all_other_ast_unchanged":True,"whole_forward_and_inverse_equal":True}
        mode=rel(cr,n).stat().st_mode&0o777;write(rel(out/"client",n),after,mode);client_data[n]=after
        client_rows.append({"path":n,"before":pin(b),"after":pin(after),"unchanged":b==after,"mode":mode})
    need(sum(not x["unchanged"] for x in client_rows)==1,"only Tensor file changed")
    client_manifest=rawjson({"schema":"heptatorch.client16.tracked-mean-and-lowp-clone.r74.v1","files":{r["path"]:r["after"] for r in client_rows}})
    write(out/"CLIENT16_MANIFEST.json",client_manifest)
    value_rows=[];lexical_rows=[];unit_census=[];imported_calls=0
    for u in manifest["units"]:
        path=str(PurePosixPath(source_prefix)/u["path"]);b=new_data[path];fm=fnmap(b)
        lexical_rows.append({"unit":u["name"],**compiler_lexical_lines(b)})
        for n,x in fm.items():value_rows.append({"unit":u["name"],"function":n,**compiler_value_names(b[x["offset"]:x["end"]])})
        declared=re.findall(rb"^fn ([A-Za-z_][A-Za-z_0-9]*)\(",b,re.M)
        externals=set(re.findall(rb"^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]* external\(\)$",b,re.M))
        calls=re.findall(rb'"function":"([^"]+)"',b);imports=sum(x in externals for x in calls);imported_calls+=imports
        unit_census.append({"unit":u["name"],"source":pin(b),"declarations":len(declared),"definitions":len(fm),"externals":len(externals),"imported_call_sites":imports,"blocks":census(b)["blocks"],"instructions":census(b)["instructions"]})
    value_report={"schema":"heptatorch.clone74.fixed-rel8-complete64-value-name-bound.v1","status":"PASS_ALL_FUNCTION_VALUE_NAMES_WITHIN_ORIGINAL2048","compiler_authoring":COMPILER_AUTHORING_PIN,"compiler_binary":profile["toolchain"]["compiler"],"limit":2048,"units":64,"definitions":len(value_rows),"maximum_names":max(x["value_name_count"] for x in value_rows),"rows":value_rows,"all64_lexical_lines":lexical_rows,"new_native_executed":False}
    write(out/"COMPILER_VALUE_NAME_AND_LINES_REPORT.json",rawjson(value_report))
    census_report={"schema":"heptatorch.clone74.complete64-source-import-census.v1","source_counts":profile["source_counts"],"units":unit_census,"total_unit_definitions":sum(x["definitions"] for x in unit_census),"total_imported_call_sites":imported_calls,"all14_limits_unchanged":True,"native_calls_qualified":False}
    write(out/"COMPLETE64_CENSUS.json",rawjson(census_report))
    gc.collect()
    N=module(new_entry,out/"ENTRY.py","_clone74_new_entry")
    candidate=N.load(package);need(len(candidate["data"])==113,"fresh full113")
    check=N.check(candidate)
    for n,b in new_data.items():need(candidate["data"][n]==b,"all113 output complete readback")
    E.recheck(old)
    need(read(a.legacy_runtime,P["parent"]["legacy_runtime"])[1]==legacy_v,"legacy complete source immutable")
    for n,p in cm["files"].items():need(read(rel(cr,n),p)[1]==client_versions[n],"parent current16 immutable")
    E.inventory(cr,"heptatorch",set(cm["files"]))
    for path,p,v in ((a.patch,PATCH_PIN,patch_v),(a.entry,ENTRY_PIN,entry_v),(a.client_manifest,CLIENT_MANIFEST_PIN,cm_v),(a.client_patch,CLIENT_PATCH_PIN,cp_v),(a.compiler_authoring,COMPILER_AUTHORING_PIN,compiler_v),(Path(__file__),own_pin,own_v)):
        need(read(path,p)[1]==v,"complete immutable control")
    full={"schema":"heptatorch.clone74.complete113-client16-inverse.v1","parent_package":str(clean(a.package)),"candidate_package":str(package),"all113":all113,"complete_runtime_unit_relation":relation,"profile":{"before":PROFILE_PIN,"after":pin(profile_raw),"complete_before":old["data"]["PROFILE.json"].decode(),"complete_after":profile_raw.decode()},"ENTRY":{"before":ENTRY_PIN,"after":pin(new_entry),"complete_before":entry_raw.decode(),"complete_after":new_entry.decode(),"only_expected_profile_changed":True},"client16":client_rows,"client_tensor":client_relation,"parent_client_manifest":CLIENT_MANIFEST_PIN,"candidate_client_manifest":pin(client_manifest),"source_gate":check,"compiler_value_names_report":pin(rawjson(value_report)),"complete64_census":census_report,"all_original14_limits_unchanged":True,"native_or_application_qualification_inherited":False}
    full_raw=rawjson(full);write(out/"COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json",full_raw)
    compressed=zlib.compress(full_raw,9);dec=zlib.decompressobj();restored=dec.decompress(compressed)+dec.flush()
    need(restored==full_raw and dec.eof and not dec.unused_data and not dec.unconsumed_tail,"complete compressed relation inverse")
    write(out/"COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json.zlib",compressed)
    cpu=time.process_time();wall=time.monotonic()-started
    need(cpu<=10 and wall<=15,"original source resource bounds")
    result={"schema":"heptatorch.lowp-clone-preserve.source-gate.r74.v1","status":"PASS_COMPLETE113_AND_ORIGINAL64_SOURCE_ONLY","parent_source_check":old_check,"source_check":check,"runtime":pin(runtime),"profile":pin(profile_raw),"ENTRY":pin(new_entry),"complete_relation":pin(full_raw),"complete_relation_zlib":pin(compressed),"client_manifest":pin(client_manifest),"census":pin(rawjson(census_report)),"source_counts":profile["source_counts"],"complete64_unit_definitions":census_report["total_unit_definitions"],"imported_call_sites":imported_calls,"all64_value_names_maximum":value_report["maximum_names"],"all64_blank_lines":0,"generator":own_pin,"patch":pin(patch_raw),"limits":LIMITS,"cpu_seconds_before_final_output":cpu,"wall_seconds_before_final_output":wall,"native_tools_executed":False,"HIA_VM_executed":False,"Torch_executed":False,"runtime_qualified":False,"full_pytorch_rewrite_complete":False}
    write(out/"REPORT.json",rawjson(result));print(json.dumps({"status":result["status"],"runtime":result["runtime"],"profile":result["profile"],"ENTRY":result["ENTRY"],"REPORT":pin(rawjson(result)),"census":result["census"],"source_counts":result["source_counts"],"imported_call_sites":imported_calls,"complete_relation":pin(full_raw),"compressed_relation":pin(compressed),"client_manifest":result["client_manifest"]},sort_keys=True),flush=True)
    return 0
if __name__=="__main__":
    try:sys.exit(main())
    except Exception as exc:
        print(json.dumps({"status":"FAIL","error_type":type(exc).__name__,"error":str(exc),"native_tools_executed":False},sort_keys=True),file=sys.stderr)
        raise
