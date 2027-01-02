#!/usr/bin/env python3
"""Construct exact 1d83 capacity candidate without native or HIA execution.
Construction is separate from the unchanged 10CPU/15wall complete source check.
"""
import argparse, copy, gc, hashlib, json, os, re, resource, signal, stat, sys, time, types
from pathlib import Path, PurePosixPath
sys.dont_write_bytecode = True
LIMITS = {"CPU_seconds":60,"wall_seconds":90,"outer_seconds":100,"AS_bytes":2147483648,"nice":19}
BASIS_PIN = {"bytes":3502,"sha256":"2edaeee10c879f3a9138363a07bff4b01890402c283445c6ee87e30e621bd046","git_blob_sha":"907fd988a0d55cd632458d6211cc1dd21961997e"}
PATCH_PIN = {"bytes":1132219,"sha256":"a574b687a7f7ef0f8abc91627dada1a8eeb84696e03c4aaa76c7b6c940b4ca63","git_blob_sha":"70386dbba035924b95fef3e26bbebc47f2365823"}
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


SHARED = "adam_scalar65_66_67_shared_ua_entry_v1"
CALL = re.compile(rb' = call\(([^)\n]*)\) \{"function":"([^"]+)"\}')
def apply_limits():
    resource.setrlimit(resource.RLIMIT_CPU,(60,60))
    resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
    signal.alarm(90)
    current=os.getpriority(os.PRIO_PROCESS,0)
    if current<19:os.nice(19-current)
    need(os.getpriority(os.PRIO_PROCESS,0)==19,"nice19 required")
def body(raw,item):
    return raw[item["offset"]:item["end"]]
def values(raw):
    names=set(re.findall(rb"\b([A-Za-z_][A-Za-z_0-9]*):[A-Za-z_][A-Za-z_0-9]*",raw))
    return len(names)
def fixed_callers(raw,expected):
    found={}
    for m in FN.finditer(raw):
        matches=[x for x in CALL.finditer(m[0]) if x[2].decode()==SHARED]
        if not matches:continue
        name=m[1].decode()
        need(name in expected and len(matches)==1,"unexpected shared caller "+name)
        args=matches[0][1].decode().split(",")
        need(args==["v0","v1","v2","v3","sh_fixed_mode"],"complete fixed wrapper arguments "+name)
        constants=re.findall(rb'^  sh_fixed_mode:u64 = const\(\) \{"value":([0-9]+)\}$',m[0],re.M)
        need(len(constants)==1 and int(constants[0])==expected[name],"fixed mode "+name)
        expected_body=("fn "+name+"(v0:readbuf,v1:mutbuf,v2:mutbuf,v3:mutbuf) -> (u32) effects(read,write,trap) entry(b0)\n"
          "block b0(v0:readbuf,v1:mutbuf,v2:mutbuf,v3:mutbuf)\n"
          '  sh_fixed_mode:u64 = const() {"value":'+str(expected[name])+'}\n'
          '  sh_public_result:u32 = call(v0,v1,v2,v3,sh_fixed_mode) {"function":"'+SHARED+'"}\n'
          "  ret(sh_public_result)\nend\n").encode()
        need(m[0]==expected_body,"complete fixed wrapper body "+name)
        found[name]={"mode":expected[name],"complete_body":m[0].decode(),"body":pin(m[0])}
    need(set(found)==set(expected),"complete shared caller census")
    return found
def abi_header(raw):
    return raw.split(b"\n",1)[0]
def no_empty_source(raw,label):
    need(raw.endswith(b"\n") and b"\r" not in raw and b"\n\n" not in raw,
         "nonempty canonical source lines "+label)
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("package","entry","client","client-manifest","basis","patch","output"):
        ap.add_argument("--"+name,type=Path,required=True)
    a=ap.parse_args()
    apply_limits();started=time.monotonic()
    out=fresh(a.output)
    parent_package=clean(a.package)
    need(parent_package not in out.parents and out not in parent_package.parents,"independent candidate")
    basis_raw,basis_v=read(a.basis,BASIS_PIN);B=parse(basis_raw)
    patch_raw,patch_v=read(a.patch,PATCH_PIN);P=parse(patch_raw)
    own_raw,own_v=read(Path(__file__));own_pin=pin(own_raw)
    entry_raw,entry_v=read(a.entry,B["parent_ENTRY"])
    client_manifest_raw,client_manifest_v=read(a.client_manifest,B["parent_client_manifest"])
    CM=parse(client_manifest_raw)
    need(len(CM["files"])==16 and all(n.startswith("heptatorch/") for n in CM["files"]),"exact client16 manifest")
    E=module(entry_raw,a.entry,"_capacity_exact_parent_entry")
    need(E.EXPECTED_PROFILE==pair(B["parent_profile"]),"exact parent ENTRY")
    old=E.load(parent_package)
    need(len(old["data"])==113 and pin(old["data"]["PROFILE.json"])==B["parent_profile"],"all113 exact parent")
    old_profile=old["profile"]
    need(old_profile["source_counts"]==B["parent_counts"]=={"functions":4771,"blocks":46204,"instructions":220003,"units_planned":64},"exact parent population")
    need(old_profile["original14_limits"]==B["original14_limits"] and old_profile["toolchain"]==B["toolchain"]
      and old_profile["builder"]==B["builder"] and old_profile["stack_inspector"]==B["stack_inspector"],"all frozen toolchain and14")
    need(P["no_new_function_or_import_or_export"] is True and len(P["changes"])==5,"exact five body patch")
    manifest_name=old_profile["source_manifest"];manifest_before=old["data"][manifest_name]
    manifest=parse(manifest_before);source_prefix=str(PurePosixPath(manifest_name).parent)
    runtime_name=str(PurePosixPath(source_prefix)/manifest["runtime"]["path"])
    unit_row=next(x for x in manifest["units"] if x["name"]==B["affected_unit"])
    unit_name=str(PurePosixPath(source_prefix)/unit_row["path"])
    runtime_before=old["data"][runtime_name];runtime=runtime_before
    need(pair(pin(runtime_before))==B["parent_runtime"],"complete parent runtime")
    before_unit=old["data"][unit_name]
    need(before_unit==P["complete_before_unit"].encode() and pin(before_unit)==P["before_unit"],"complete old unit28")
    after_unit=before_unit
    om=fnmap(runtime_before);need(len(om)==4771,"all4771 old functions")
    changes=[]
    for ch in P["changes"]:
        name=ch["name"];before=ch["before"].encode();after=ch["after"].encode()
        need(abi_header(before)==abi_header(after)==om[name]["header"].encode(),"unchanged complete ABI "+name)
        need(body(runtime_before,om[name])==before,"whole original function "+name)
        runtime=one(runtime,before,after,"aggregate/"+name)
        after_unit=one(after_unit,before,after,"unit28/"+name)
        changes.append({"name":name,"before":pin(before),"after":pin(after),"complete_before":ch["before"],"complete_after":ch["after"]})
    need(after_unit==P["complete_after_unit"].encode() and pin(after_unit)==P["after_unit"],"complete changed unit")
    reverse_runtime=runtime;reverse_unit=after_unit
    for ch in reversed(changes):
        reverse_runtime=one(reverse_runtime,ch["complete_after"].encode(),ch["complete_before"].encode(),"reverse runtime")
        reverse_unit=one(reverse_unit,ch["complete_after"].encode(),ch["complete_before"].encode(),"reverse unit")
    need(reverse_runtime==runtime_before and reverse_unit==before_unit,"complete two forward inverse equalities")
    del reverse_runtime,reverse_unit
    nm=fnmap(runtime);need(list(om)==list(nm),"all original function names and order")
    selected={x["name"] for x in changes};rows=[]
    for name,x in om.items():
        y=nm[name]
        need(x["header"]==y["header"],"all original ABI "+name)
        if name not in selected:need(x["content"]==y["content"],"all4766 unchanged complete bodies "+name)
        rows.append({"name":name,"before":x["content"],"after":y["content"],"ABI_unchanged":True,"body_unchanged":x["content"]==y["content"]})
    old_callers=fixed_callers(runtime_before,B["parent_shared_callers"])
    new_callers=fixed_callers(runtime,B["candidate_shared_callers"])
    need(len(old_callers)==3 and len(new_callers)==7,"old/new whole program caller population")
    no_empty_source(runtime,"runtime");no_empty_source(after_unit,"unit28")
    old_exports=before_unit.splitlines()[:2];new_exports=after_unit.splitlines()[:2]
    need(old_exports==new_exports,"module name and full exports unchanged")
    old_extern=[x for x in before_unit.splitlines() if x.endswith(b" external()")]
    new_extern=[x for x in after_unit.splitlines() if x.endswith(b" external()")]
    need(old_extern==new_extern and len(old_extern)==160,"all160 external declarations unchanged")
    counts=census(runtime)
    need(counts=={"functions":4771,"blocks":46010,"instructions":218940},"exact capacity candidate population")
    need(len(runtime_before)-len(runtime)==76903,"exact aggregate byte reduction")
    data=dict(old["data"]);data[runtime_name]=runtime;data[unit_name]=after_unit
    all64=[];name_rows=[];old_unit_calls={};new_unit_calls={}
    for unit in manifest["units"]:
        path=str(PurePosixPath(source_prefix)/unit["path"])
        before=old["data"][path];after=data[path]
        no_empty_source(after,unit["name"])
        if path!=unit_name:need(before==after,"all63 other units exact")
        else:unit["sha256"]=pin(after)["sha256"]
        parsed=old["builder"].parse_source(after,unit=True)
        imported=set(parsed["imports"])
        calls=sum(1 for m in CALL.finditer(after) if m[2].decode() in imported)
        for m in FN.finditer(after):
            count=values(m[0]);need(count<=2048,"original value-name cap "+m[1].decode())
            need(len(re.findall(rb"^block ",m[0],re.M))<=256,"original block-per-function cap")
            name_rows.append({"unit":unit["name"],"function":m[1].decode(),"names":count,"body":pin(m[0])})
        old_shared=sum(1 for m in CALL.finditer(before) if m[2].decode()==SHARED)
        new_shared=sum(1 for m in CALL.finditer(after) if m[2].decode()==SHARED)
        if old_shared:old_unit_calls[unit["name"]]=old_shared
        if new_shared:new_unit_calls[unit["name"]]=new_shared
        all64.append({"name":unit["name"],"path":path,"before":pin(before),"after":pin(after),"unchanged":before==after,
          "declarations":len(parsed["signatures"]),"definitions":len(parsed["definitions"]),"imports":len(imported),
          "blocks":parsed["blocks"],"instructions":parsed["instructions"],"source_imported_call_occurrences":calls})
        del parsed
    need(len(all64)==64 and sum(x["unchanged"] for x in all64)==63,"complete64 exact delta")
    need(old_unit_calls=={"scan3920v1_28":3} and new_unit_calls=={"scan3920v1_28":7},"all64 shared calls confined")
    need(len(name_rows)==4801 and max(x["names"] for x in name_rows)==2044,"full original name population and maximum")
    affected=next(x for x in all64 if x["name"]=="scan3920v1_28")
    need(affected["declarations"]==256 and affected["definitions"]==96 and affected["imports"]==160,"unit28 declaration limits unchanged")
    manifest["name"]="capacity-four-ua-entries-on1d83-v1"
    manifest["runtime"].update(counts);manifest["runtime"]["sha256"]=pin(runtime)["sha256"]
    manifest_after=rawjson(manifest);data[manifest_name]=manifest_after
    reln={"schema":"heptatorch.capacity.complete-runtime-unit-five-body-inverse.v1","parent_runtime":pin(runtime_before),
      "candidate_runtime":pin(runtime),"patch":pin(patch_raw),"generator":own_pin,"basis":pin(basis_raw),
      "complete_changed_functions":changes,"all4771_original_ABIs_and_order":rows,"all4766_other_bodies_unchanged":True,
      "unit":{"path":unit_name,"before":pin(before_unit),"after":pin(after_unit),
        "complete_before":before_unit.decode(),"complete_after":after_unit.decode()},
      "all64":all64,"manifest":{"path":manifest_name,"before":pin(manifest_before),"after":pin(manifest_after),
        "complete_before":manifest_before.decode(),"complete_after":manifest_after.decode()},
      "old_shared_callers":old_callers,"new_shared_callers":new_callers,"old_unit_call_census":old_unit_calls,"new_unit_call_census":new_unit_calls,
      "full_runtime_and_unit_forward_inverse_equal":True,"new_shared_modes_only_new_fixed_callers":True,
      "old_shared_mode0_1_2_and_default7plus_exact_specialization":B["specialization_report"],
      "unreachable_mode3_to6_on_original_complete_runtime":True,
      "arbitrary_external_direct_helper_mode_semantics_preserved":False,
      "original14_limits":B["original14_limits"],"client_changed":False,"native_or_machine_executed":False}
    reln_raw=rawjson(reln);reln_pin=pin(reln_raw)
    write(out/"COMPLETE_RUNTIME_UNIT_RELATION.json",reln_raw)
    profile=copy.deepcopy(old_profile)
    profile["name"]="capacity-four-ua-entries-on1d83-v1"
    profile["source_counts"]={**counts,"units_planned":64}
    profile["expected_native_sha256"]=None;profile["runtime_qualified"]=False;profile["full_pytorch_rewrite_complete"]=False
    profile["source_derivation"]={"schema":"heptatorch.capacity.ua-entry-sharing.source-derivation.v1",
      "parent_profile":B["parent_profile"],"parent_runtime":pin(runtime_before),
      "parent_source_derivation":old_profile["source_derivation"],"generator":own_pin,"patch":pin(patch_raw),
      "complete_runtime_unit_relation":reln_pin,"specialization_report":B["specialization_report"],
      "changed_original_functions":list(B["changed_complete_functions"]),"added_private_functions":[],
      "changed_units":["scan3920v1_28"],"all4766_other_complete_bodies_unchanged":True,"all63_other_units_unchanged":True,
      "original14_limits_unchanged":True,"no_new_function_or_import_or_export":True,
      "client16_unchanged":True,"native_or_application_qualification_inherited":False,
      "source_bytes_reduced":76903,"new_native_image_bytes_measured":False,"max_value_names_unchanged":2044}
    for name in profile["files"]:profile["files"][name]=pair(pin(data[name]))
    profile_raw=rawjson(profile);data["PROFILE.json"]=profile_raw
    old_expected=next(x for x in entry_raw.splitlines(keepends=True) if x.startswith(b"EXPECTED_PROFILE = "))
    new_expected=("EXPECTED_PROFILE = "+json.dumps(pair(pin(profile_raw)),separators=(",",":"))+"\n").encode()
    new_entry=one(entry_raw,old_expected,new_expected,"complete ENTRY profile binding")
    package=out/"package";package.mkdir()
    all113=[]
    for name,raw in sorted(data.items()):
        mode=E.relative(parent_package,name).stat().st_mode&0o777
        write(rel(package,name),raw,mode)
        all113.append({"path":name,"before":pin(old["data"][name]),"after":pin(raw),"unchanged":old["data"][name]==raw,"mode":mode})
    need(len(all113)==113 and sum(not x["unchanged"] for x in all113)==4,"only runtime/unit28/manifest/PROFILE")
    write(out/"ENTRY.py",new_entry,clean(a.entry).stat().st_mode&0o777)
    client_root=clean(a.client);E.inventory(client_root,"heptatorch",CM["files"])
    client_rows=[]
    for name,p in sorted(CM["files"].items()):
        raw,v=read(rel(client_root,name),p);mode=rel(client_root,name).stat().st_mode&0o777
        write(rel(out/"client",name),raw,mode)
        need(read(rel(client_root,name),p)[1]==v,"client original immutable "+name)
        client_rows.append({"path":name,"content":pin(raw),"unchanged":True,"mode":mode})
    E.inventory(client_root,"heptatorch",CM["files"]);E.inventory(out/"client","heptatorch",CM["files"])
    write(out/"CLIENT16_MANIFEST.json",client_manifest_raw)
    names_report={"schema":"heptatorch.capacity.complete64-value-names.v1","definitions":len(name_rows),
      "max_names":max(x["names"] for x in name_rows),"compiler_value_name_cap":2048,"all64":name_rows,
      "native_compiler_executed":False}
    names_raw=rawjson(names_report);write(out/"COMPLETE64_COMPILER_VALUE_NAMES.json",names_raw)
    E.recheck(old)
    for path,p,v in ((a.basis,BASIS_PIN,basis_v),(a.patch,PATCH_PIN,patch_v),(a.entry,B["parent_ENTRY"],entry_v),
        (a.client_manifest,B["parent_client_manifest"],client_manifest_v),(Path(__file__),own_pin,own_v)):
        need(read(path,p)[1]==v,"control changed "+str(path))
    full={"schema":"heptatorch.capacity.complete113-client16-source-relationship.v1",
      "runtime_unit_relation":reln_pin,"all113":all113,"all64_units":all64,"client_all16":client_rows,
      "profile":{"before":pin(old["data"]["PROFILE.json"]),"after":pin(profile_raw),
        "complete_before":old["data"]["PROFILE.json"].decode(),"complete_after":profile_raw.decode()},
      "entry":{"before":pin(entry_raw),"after":pin(new_entry),"complete_before":entry_raw.decode(),
        "complete_after":new_entry.decode(),"edits":[{"before":old_expected.decode(),"after":new_expected.decode()}]},
      "client_manifest":{"before":pin(client_manifest_raw),"after":pin(client_manifest_raw),"unchanged":True},
      "all113_reloaded_pins":{name:pin(read(rel(package,name),pin(raw))[0]) for name,raw in sorted(data.items())},
      "complete_names_census":pin(names_raw),"original14_limits":B["original14_limits"],
      "toolchain":B["toolchain"],"builder":B["builder"],"stack_inspector":B["stack_inspector"],
      "complete_SOURCE_gate_executed":False,"native_tools_executed":False,"HIA_VM_executed":False,"Torch_executed":False,
      "runtime_qualified":False}
    full_raw=rawjson(full);write(out/"COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json",full_raw)
    cpu=time.process_time();wall=time.monotonic()-started
    need(cpu<60 and wall<90,"construction resource bound")
    report={"schema":"heptatorch.capacity.construct-complete113.v1","status":"PASS_CONSTRUCT_COMPLETE113_ONLY",
      "runtime":pin(runtime),"profile":pin(profile_raw),"ENTRY":pin(new_entry),"source_counts":profile["source_counts"],
      "all64_units":all64,"source_imported_call_occurrences":sum(x["source_imported_call_occurrences"] for x in all64),
      "complete_runtime_unit_relation":reln_pin,"complete_source_relationship":pin(full_raw),"complete_names_census":pin(names_raw),
      "client_manifest":pin(client_manifest_raw),"parent_profile":B["parent_profile"],"generator":own_pin,
      "patch":pin(patch_raw),"basis":pin(basis_raw),"limits":LIMITS,"CPU_seconds_before_final_output":cpu,
      "wall_seconds_before_final_output":wall,"SOURCE_gate_pending":True,"native_tools_executed":False,
      "new_native_image_size_measured":False,"original14_limits_unchanged":True}
    write(out/"REPORT.json",rawjson(report))
    print(json.dumps({k:report[k] for k in ("status","runtime","profile","source_counts","source_imported_call_occurrences")},sort_keys=True))
    return 0
if __name__=="__main__":
    try:sys.exit(main())
    except Exception as exc:
        print(json.dumps({"status":"FAIL","error_type":type(exc).__name__,"error":str(exc),
          "native_tools_executed":False,"SOURCE_gate_executed":False},sort_keys=True),file=sys.stderr)
        raise
