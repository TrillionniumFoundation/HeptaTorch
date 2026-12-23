#!/usr/bin/env python3
"""Apply or reverse the exact bounded Saved Version compatibility source transform."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import types

PHYSICAL=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
WATCH={}
HERE=Path(__file__).absolute().parent
def need(value,message):
    if not value:raise ValueError(message)
def encoded(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def relative(name):
    p=Path(name)
    need(isinstance(name,str)and name and not p.is_absolute()and p.as_posix()==name
         and all(x not in("","..",".")for x in p.parts)and "\\"not in name,"safe declared relative path")
    return p
def read(path,expected=None):
    path=Path(path)
    need(path.is_absolute()and not any(p.is_symlink()for p in(path,*path.parents)),"unlinked absolute input")
    with os.fdopen(os.open(path,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
        s=os.fstat(f.fileno());physical={k:str(getattr(s,k))for k in PHYSICAL}
        need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"one ordinary complete input file")
        raw=f.read();need(physical=={k:str(getattr(os.fstat(f.fileno()),k))for k in PHYSICAL},"stable open input")
    need(physical=={k:str(getattr(path.lstat(),k))for k in PHYSICAL},"stable input path")
    if expected is not None:
        wanted={"sha256":expected}if isinstance(expected,str)else expected
        need(all(pin(raw)[k]==wanted[k]for k in wanted if k in("bytes","sha256")),"pinned bytes "+str(path))
    WATCH[str(path)]={**pin(raw),"physical":physical}
    return raw
def unchanged():
    for name,wanted in list(WATCH.items()):
        read(name,wanted);need(WATCH[name]==wanted,"all accepted bytes and nine fields unchanged")
def inventory(root):
    files=[]
    for directory,dirs,names in os.walk(root,followlinks=False):
        for name in dirs:need(not(Path(directory)/name).is_symlink(),"no linked source directory")
        for name in names:
            p=Path(directory)/name
            need(not p.is_symlink()and stat.S_ISREG(p.lstat().st_mode),"regular source member")
            files.append(p.relative_to(root).as_posix())
    return sorted(files)
def write(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb")as f:
        need(f.write(raw)==len(raw),"complete output write");f.flush();os.fsync(f.fileno())
    need(path.read_bytes()==raw,"complete output readback")
    return {"path":str(path),**pin(raw)}
def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument("--basis",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--inputs-sha256",required=True)
    parser.add_argument("--reverse",action="store_true")
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "run with unoptimized python3 -I -S -B")
    basis=args.basis.absolute();out=args.output.absolute()
    need(basis.is_dir()and not any(p.is_symlink()for p in(basis,*basis.parents)),"complete unlinked source root")
    need(not out.exists()and out.parent.is_dir()and not any(p.is_symlink()for p in out.parents),"fresh output root")
    index_raw=read(HERE/"COMPAT_INPUTS.json",args.inputs_sha256)
    index=json.loads(index_raw);need(index["schema"]=="heptatorch.saved-error-compat.package-inputs.r40.v1","input index schema")
    package={name:read(HERE/relative(name),p)for name,p in index["files"].items()}
    contract=json.loads(package["CONTRACT.json"])
    need(contract["schema"]=="heptatorch.saved-error-compat.whole-source-contract.r40.v1","source contract schema")
    direction="reverse"if args.reverse else"forward"
    before_key,after_key=("after","before")if args.reverse else("before","after")
    expected=contract[before_key]["files"];target=contract[after_key]["files"]
    need(len(expected)==len(target)==60 and set(expected)==set(target),"complete same 60-source universe")
    members=inventory(basis)
    extras=set(members)-set(expected)
    need(set(expected)<=set(members)and extras<={"SOURCE_INPUTS.json","apply-report.json"},"exact source files and declared metadata")
    for name in extras:read(basis/relative(name))
    source={name:read(basis/relative(name),p)for name,p in expected.items()}
    builder_name="tools/current_runtime/build.py"
    builder=types.ModuleType("saved_error_exact_qualified_builder")
    builder.__file__=str(basis/builder_name)
    exec(compile(source[builder_name],builder.__file__,"exec"),builder.__dict__)
    need(builder.LIMITS==contract["limits"]and len(builder.LIMITS)==14,"all original fourteen limits")
    source_dir=basis/"tools/current_runtime/source"
    runtime,units,source_checks=builder.check_sources(json.loads(source["tools/current_runtime/source/manifest.json"]),source_dir,read)
    need(pin(runtime)==contract[before_key]["runtime"],"input source exact aggregate")
    original_owner={entry["name"]:list(parsed["definitions"])for entry,body,parsed in units}
    need(original_owner==contract["ownership"],"complete fixed capacity owner map and order")
    module_delta=json.loads(package["CLIENT_DERIVATION.json"])
    function_names=contract["changed_functions"]
    need(function_names==["partial_command","dtype_original_object_command"],"bounded two-function declaration")
    def derive(rows,reverse):
        from_key,to_key=("after","before")if reverse else("before","after")
        manifest_name="tools/current_runtime/source/manifest.json"
        runtime_name="tools/current_runtime/source/runtime.hepta"
        old=rows[runtime_name];olddefs=builder.parse_source(old)["definitions"];new=old
        for name in function_names:
            a=package[name+"."+from_key+".hepta"];b=package[name+"."+to_key+".hepta"]
            need(olddefs[name]==a and new.count(a)==1,"exact complete native function "+name)
            new=new.replace(a,b,1)
        parsed=builder.parse_source(new);defs=parsed["definitions"]
        need(list(defs)==list(olddefs)and len(defs)==3963,"all functions and aggregate order preserved")
        need({n for n in defs if defs[n]!=olddefs[n]}==set(function_names),"only two complete native functions changed")
        for name in defs:
            if name!="partial_command":
                need(builder.signature(builder.HEADER.match(defs[name]))==builder.signature(builder.HEADER.match(olddefs[name])),"all other function ABIs")
        need([name for name,body in defs.items()if b'"function":"partial_command"'in body]==["dtype_original_object_command"],"complete sole caller enumeration")
        result=dict(rows);result[runtime_name]=new
        manifest=json.loads(rows[manifest_name])
        expected_manifest=json.loads(package["manifest."+to_key+".json"])
        heads={};parsed_units=[]
        for entry in manifest["units"]:
            name="tools/current_runtime/source/"+entry["path"];body=rows[name];p=builder.parse_source(body,unit=True)
            parsed_units.append((entry,name,body,p))
            for fn in p["exports"]:heads[fn]=builder.HEADER.match(p["definitions"][fn])[0]
        heads.update({name:builder.HEADER.match(body)[0]for name,body in defs.items()})
        oldcalls=newcalls=0;declarations=[];changed_units=[]
        for entry,path,body,p in parsed_units:
            names=list(p["definitions"]);need(names==contract["ownership"][entry["name"]],"all exact owner memberships")
            oldcalls+=sum(c.decode()in p["imports"]for c in builder.CALL.findall(body));value=body
            if entry["name"]not in builder.SUPPORT and(any(name in function_names for name in names)or"partial_command"in p["imports"]):
                local=set(names);imports=sorted({c.decode()for name in names for c in builder.CALL.findall(defs[name])}-local)
                declarations_raw=[re.sub(rb"entry\([A-Za-z_]\w*\)\n$",b"external()\n",heads[name])for name in imports]
                need(all(x.endswith(b"external()\n")for x in declarations_raw),"complete regenerated imports")
                value=body.splitlines(keepends=True)[0]+b"exports("+",".join(names).encode()+b")\n"+b"".join(declarations_raw)+b"".join(defs[name]for name in names)
            np=builder.parse_source(value,unit=True)
            need(list(np["definitions"])==names,"per-unit definition order unchanged")
            if entry["name"]in builder.SUPPORT:need(value==body,"support and owners exactly unchanged")
            for line in value.splitlines(keepends=True):
                if line.startswith(b"fn partial_command("):
                    need(builder.signature(builder.HEADER.match(line))==builder.signature(builder.HEADER.match(defs["partial_command"])),"all internal declarations agree")
                    declarations.append({"unit":entry["name"],"header":line.decode()})
            newcalls+=sum(c.decode()in np["imports"]for c in builder.CALL.findall(value))
            if value!=body:changed_units.append(entry["name"])
            result[path]=value;entry["sha256"]=pin(value)["sha256"]
        need(oldcalls==contract[from_key]["external_calls"]and newcalls==contract[to_key]["external_calls"]and newcalls<=32768,"exact original and target source call census")
        need(changed_units==["scan3920v1_21"],"only original owning unit changes")
        manifest["name"]=expected_manifest["name"]
        for name in("functions","blocks","instructions"):manifest["runtime"][name]=parsed[name]
        manifest["runtime"]["sha256"]=pin(new)["sha256"]
        need(manifest==expected_manifest,"only fully declared manifest fields")
        result[manifest_name]=encoded(manifest)
        need(result[manifest_name]==package["manifest."+to_key+".json"],"complete exact manifest bytes")
        tensor_name="client/heptatorch/_tensor.py";text=rows[tensor_name].decode()
        need(text==module_delta[from_key],"entire original client module")
        changes=list(module_delta["functions"].values())
        if not reverse:changes=[module_delta["slots"]]+changes
        else:changes=list(reversed(changes))+[module_delta["slots"]]
        for edit in changes:
            a,b=edit[from_key],edit[to_key];need(text.count(a)==1,"unique complete client edit");text=text.replace(a,b,1)
        need(text==module_delta[to_key],"entire exact target client module")
        result[tensor_name]=text.encode()
        modules={Path(name).name:pin(raw)for name,raw in result.items()if name.startswith("client/heptatorch/")}
        need(len(modules)==13 and json.loads(rows["CLIENT_INPUTS.json"])==contract[from_key]["modules"]and modules==contract[to_key]["modules"],"complete selected13 module maps")
        result["CLIENT_INPUTS.json"]=encoded(modules)
        need({name for name in rows if rows[name]!=result[name]}==set(contract["changed_files"]),"only five declared source files change")
        for name,p in contract[to_key]["files"].items():need(pin(result[name])==p,"all60 target byte pins "+name)
        return result,{"from":from_key,"to":to_key,"external_before":oldcalls,"external_after":newcalls,"partial_declarations":declarations,"changed_units":changed_units,"changed_functions":function_names}
    result,proof=derive(source,args.reverse)
    inverse,inverse_proof=derive(result,not args.reverse)
    need(inverse==source,"entire sixty-file inverse equals every input byte")
    out.mkdir(mode=0o700);os.umask(0o077);outputs={}
    for name,raw in result.items():outputs[name]=write(out/relative(name),raw)
    current,_,checks=builder.check_sources(json.loads(result["tools/current_runtime/source/manifest.json"]),out/"tools/current_runtime/source",read)
    need(current==result["tools/current_runtime/source/runtime.hepta"],"actual output tree source checks")
    write(out/"SOURCE_INPUTS.json",encoded({"schema":"heptatorch.saved-error-compat.source-inputs.r40.v1","files":{name:pin(raw)for name,raw in result.items()}}))
    need(inventory(basis)==members,"complete original source membership unchanged")
    unchanged()
    report={"schema":"heptatorch.saved-error-compat.source-transform.r40.v1","status":"PASS_PORTABLE_WHOLE60_SOURCE_TRANSFORM","direction":direction,"basis":str(basis),"output":str(out),"package_inputs":pin(index_raw),"source_files":60,"output_files":outputs,"proof":proof,"inverse_proof":inverse_proof,"all60_whole_byte_inverse":True,"all_capacity_owner_memberships_and_per_unit_order_unchanged":True,"all_other3961_function_bodies_unchanged":True,"only_final_internal_u64_argument_changes":True,"only_client_module_changed":"_tensor.py","all_other12_client_modules_unchanged":True,"source_checks":checks,"limits":builder.LIMITS,"accepted_inputs":WATCH,"all_input_bytes_nine_fields_and_membership_unchanged":True,"native_executed":False,"runtime_qualified":False,"full_pytorch_rewrite_complete":False}
    rp=write(out/"apply-report.json",encoded(report))
    print(json.dumps({"status":report["status"],"report":rp,"source_files":60,"runtime":pin(current),"external_calls":contract[after_key]["external_calls"]}),flush=True)
if __name__=="__main__":main()
