#!/usr/bin/env python3
"""Apply or reverse the fixed F32 Unbind gradient initialization delta; start no native process."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import types
import zlib

SCHEMA = "heptatorch.f32-unbind-gradient-init-source-carrier.r40.v1"
BUILDER = "7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"
INSPECTOR = "71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"
RUNTIME = {
    "basis": (12761548, "2d48a69702be460e2de1f7e004e7617fb6107234cf80af476983531d20d4bbca"),
    "candidate": (12763078, "ea20868ab100d41aaa82025a6a8e2b27e1b3eb9cb783f1cc333568412d8fbd9a"),
}
MANIFEST = {
    "basis": (7794, "e3a6f7f661e8e6a92efdc8dccb27a39bb767da1fc953cc05adad344199a29d75"),
    "candidate": (7831, "a375599242c1e3c541e86a06725dd7a65f91f2ea8bbfac1296e67c70640a4924"),
}
COUNTS = {"basis": (3903, 35, 3914, 32760), "candidate": (3903, 35, 3914, 32761)}
LIMITS = {"source_bytes":1048576,"object_bytes":1048576,"functions":256,
          "blocks":2560,"blocks_per_function":256,"instructions":8192,
          "parameters":16,"results":3,"objects":64,"link_bytes":33554432,
          "image_bytes":16777216,"stack_path_bytes":8384512,
          "stack_bytes":8388608,"stack_reserve_bytes":4096}
PHYSICAL = ("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
PACKAGE_FILES = {"apply.py","CONTRACT.json","FUNCTIONS.json.gz.b64","LAYOUT.json.gz.b64",
                 "basis-manifest.json","candidate-manifest.json"}
SOURCE = "tools/current_runtime/source/"

def need(value, message):
    if not value:
        raise ValueError(message)

def digest(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}

def pin(state):
    return {key:state[key] for key in ("bytes","sha256")}

def encode(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def parse(raw):
    def unique(pairs):
        result={}
        for key,value in pairs:
            need(key not in result,"duplicate JSON key: "+key)
            result[key]=value
        return result
    def constant(value):
        raise ValueError("nonfinite JSON constant: "+value)
    return json.loads(raw,object_pairs_hook=unique,parse_constant=constant)

def relative(text):
    need(isinstance(text,str) and text,"relative path required")
    path=PurePosixPath(text)
    need(not path.is_absolute() and ".." not in path.parts and str(path)==text,"noncanonical relative path")
    return path

def no_links(path):
    need(not any(p.is_symlink() for p in (path,*path.parents)),"symlink in path: "+str(path))

def read(path, expected=None):
    path=Path(path).absolute();no_links(path)
    fd=os.open(path,os.O_RDONLY|getattr(os,"O_NOFOLLOW",0))
    with os.fdopen(fd,"rb") as handle:
        info=os.fstat(handle.fileno())
        need(stat.S_ISREG(info.st_mode) and info.st_nlink==1,"single-link regular file required")
        before={key:str(getattr(info,key)) for key in PHYSICAL}
        raw=handle.read()
        need(before=={key:str(getattr(os.fstat(handle.fileno()),key)) for key in PHYSICAL},"open input changed")
    no_links(path)
    need(before=={key:str(getattr(path.lstat(),key)) for key in PHYSICAL},"path replaced")
    state={**digest(raw),"physical":before}
    if expected is not None:
        need(pin(state)==pin(expected),"complete file pin differs: "+str(path))
    return raw,state

def unchanged(states):
    for path,state in states.items():
        need(read(path,state)[1]==state,"nine-field file identity changed: "+path)

def write(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True);no_links(path.parent)
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    with os.fdopen(fd,"wb") as handle:
        need(handle.write(raw)==len(raw),"short write");handle.flush();os.fsync(handle.fileno())
    need(read(path)[0]==raw,"written bytes differ")

def unpack(raw,expected):
    compact=raw.replace(b"\n",b"")
    blob=base64.b64decode(compact,validate=True)
    canonical=b"\n".join(base64.b64encode(blob)[i:i+76] for i in range(0,len(compact),76))+b"\n"
    need(raw==canonical,"noncanonical base64 carrier")
    need(type(expected["bytes"]) is int and 0<expected["bytes"]<=33554432,"bounded decoded carrier required")
    decoder=zlib.decompressobj(16+zlib.MAX_WBITS)
    body=decoder.decompress(blob,expected["bytes"]+1)
    need(len(body)<=expected["bytes"] and not decoder.unconsumed_tail,"decoded carrier exceeds bound")
    body+=decoder.flush()
    need(decoder.eof and not decoder.unused_data and digest(body)==pin(expected),"single exact compressed member required")
    return parse(body)

def load_builder(path,raw):
    need(digest(raw)["sha256"]==BUILDER,"fixed builder required")
    module=types.ModuleType("fixed_fill_source_builder");module.__file__=str(path)
    exec(compile(raw,str(path),"exec"),module.__dict__)
    need(module.LIMITS==LIMITS,"all fourteen fixed limits required")
    return module

def source_check(B,root,bodies,summary):
    def bind(path,expected=None):
        text=str(path.relative_to(root));need(text in bodies,"undeclared source dependency")
        raw=bodies[text]
        if expected is not None:
            need(digest(raw)["sha256"]==expected,"manifest source SHA differs")
        return raw
    runtime,units,actual=B.check_sources(parse(bodies[SOURCE+"manifest.json"]),root/SOURCE,bind)
    need(actual==summary,"complete fixed source check differs")
    calls=sum(sum(1 for callee in B.CALL.findall(body)
                  if callee.decode("ascii") not in unit["definitions"])
              for _,_,unit in units for body in unit["definitions"].values())
    return runtime,units,calls

def reconstruct(parts,definitions):
    result=[]
    for part in parts:
        need(isinstance(part,dict) and len(part)==1,"exact one-part layout entry required")
        if "literal" in part:
            need(isinstance(part["literal"],str),"literal source bytes required")
            result.append(part["literal"].encode())
        else:
            need(set(part)=={"function"} and part["function"] in definitions,"unknown whole-function layout entry")
            result.append(definitions[part["function"]])
    return b"".join(result)

def main():
    need(not sys.flags.optimize,"optimized Python is unsupported")
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument("--basis",required=True,type=Path)
    parser.add_argument("--output",required=True,type=Path)
    parser.add_argument("--reverse",action="store_true")
    args=parser.parse_args()
    basis=args.basis.absolute();output=args.output.absolute()
    need(args.basis.is_absolute() and args.output.is_absolute(),"absolute paths required")
    need(str(basis)==os.path.normpath(str(basis)) and str(output)==os.path.normpath(str(output)),"canonical basis/output paths required")
    no_links(basis);no_links(output)
    need(basis.is_dir() and not output.exists(),"existing basis and absent output required")
    need(output!=basis and basis not in output.parents and output not in basis.parents,"disjoint basis/output required")
    package=Path(os.path.abspath(__file__)).parent;no_links(package)
    watched={}
    def bind(path,expected=None):
        raw,state=read(path,expected)
        if str(path) in watched:
            need(watched[str(path)]==state,"bound input changed")
        watched[str(path)]=state
        return raw
    index=parse(bind(package/"SOURCE_INPUTS.json"))
    need(index["schema"]==SCHEMA+".inputs" and set(index)=={"schema","files"},"fixed package index schema required")
    entries=index["files"]
    need(len(entries)==len(PACKAGE_FILES) and {row["path"] for row in entries}==PACKAGE_FILES,"complete six-file package closure required")
    package_bodies={}
    for row in entries:
        need(set(row)=={"path","bytes","sha256"},"unknown package index field")
        package_bodies[row["path"]]=bind(package/relative(row["path"]),row)
    contract=parse(package_bodies["CONTRACT.json"])
    need(contract["schema"]==SCHEMA and contract["limits"]==LIMITS,"fixed carrier contract required")
    layout=unpack(package_bodies["LAYOUT.json.gz.b64"],contract["decoded"]["layout"])
    delta=unpack(package_bodies["FUNCTIONS.json.gz.b64"],contract["decoded"]["functions"])
    need(layout["schema"]==SCHEMA+".layout" and delta["schema"]==SCHEMA+".functions","carrier member schema differs")
    left,right=("candidate","basis") if args.reverse else ("basis","candidate")
    for label in ("basis","candidate"):
        side=contract["sides"][label]
        need((side["runtime"]["bytes"],side["runtime"]["sha256"])==RUNTIME[label],"hard runtime identity differs")
        need((side["manifest"]["bytes"],side["manifest"]["sha256"])==MANIFEST[label],"hard manifest identity differs")
        need(side["functions"]==COUNTS[label][0] and side["units"]==COUNTS[label][1]
             and side["global_exports"]==COUNTS[label][2] and side["external_call_sites"]==COUNTS[label][3],"fixed side census differs")
        need(side["external_call_headroom"]==32768-side["external_call_sites"],"fixed relocation capacity differs")
        need(len(side["files"])==39 and len({row["path"] for row in side["files"]})==39,"complete source file set required")
        need(digest(package_bodies[label+"-manifest.json"])==side["manifest"],"whole side manifest differs")
    source=contract["sides"][left];target=contract["sides"][right]
    source_files={}
    for row in source["files"]:
        need(set(row)=={"path","bytes","sha256"},"unknown source pin field")
        name=str(relative(row["path"]));source_files[name]=bind(basis/name,row)
    need(source_files[SOURCE+"manifest.json"]==package_bodies[left+"-manifest.json"],"input complete manifest differs")
    builder_path=basis/"tools/current_runtime/build.py"
    B=load_builder(builder_path,source_files["tools/current_runtime/build.py"])
    need(digest(source_files["tools/stack_budget/inspect_stack.py"])["sha256"]==INSPECTOR,"fixed stack inspector required")
    runtime,units,calls=source_check(B,basis,source_files,source["source_check"])
    need(calls==source["external_call_sites"],"input source call census differs")
    definitions=dict(B.parse_source(runtime)["definitions"])
    old_definitions=dict(definitions)
    rows=delta["functions"]
    need(len(rows)==1 and len({row["name"] for row in rows})==1,"complete fixed function delta required")
    for row in rows:
        need(set(row)=={"name","basis","candidate"},"unknown function carrier field")
        name=row["name"]
        for label in ("basis","candidate"):
            body=row[label]
            if body is not None:
                need(isinstance(body,str) and body.startswith("fn "+name+"(") and body.endswith("\nend\n"),"complete named function body required")
                parsed=B.parse_source(b"hia-asm.v1 hepta.hia.program.v8 carrier_function\n"+body.encode())
                need(list(parsed["definitions"])==[name] and parsed["definitions"][name]==body.encode(),"exact whole function body required")
        expected=row[left]
        need(definitions.get(name)==(None if expected is None else expected.encode()),"whole input function differs: "+name)
        if row[right] is None:
            definitions.pop(name,None)
        else:
            definitions[name]=row[right].encode()
    need(len(definitions)==target["functions"],"complete target function count differs")
    modified=sum(row["basis"] is not None and row["candidate"] is not None and row["basis"]!=row["candidate"] for row in rows)
    added=sum(row["basis"] is None and row["candidate"] is not None for row in rows)
    removed=sum(row["basis"] is not None and row["candidate"] is None for row in rows)
    need((modified,added,removed)==(1,0,0),"fixed whole-function change census differs")
    layout_rows=layout["sides"][right]
    need(len(layout_rows)==39 and {row["path"] for row in layout_rows}=={row["path"] for row in target["files"]},"complete target layout required")
    target_pins={row["path"]:row for row in target["files"]}
    generated={}
    for row in layout_rows:
        name=str(relative(row["path"]))
        if row.get("copy") is True:
            need(set(row)=={"path","copy"} and name in source_files,"exact unchanged file copy required")
            raw=source_files[name]
        elif row.get("manifest") is True:
            need(set(row)=={"path","manifest"} and name==SOURCE+"manifest.json","manifest layout differs")
            raw=package_bodies[right+"-manifest.json"]
        else:
            need(set(row)=={"path","parts"},"unknown source layout member")
            raw=reconstruct(row["parts"],definitions)
        need(digest(raw)==pin(target_pins[name]),"complete reconstructed target differs: "+name)
        generated[name]=raw
    # Reconstruct the complete input before any output write: body inverse,
    # import headers, declarations, ordering, support units and tools are covered.
    restored=dict(definitions)
    for row in rows:
        body=row[left]
        if body is None:restored.pop(row["name"],None)
        else:restored[row["name"]]=body.encode()
    need(restored==old_definitions,"full function dictionary inverse differs")
    inverse_rows=layout["sides"][left]
    need(len(inverse_rows)==39 and {row["path"] for row in inverse_rows}==set(source_files),"complete inverse layout required")
    for row in inverse_rows:
        name=str(relative(row["path"]))
        if row.get("copy") is True:
            raw=generated[name]
        elif row.get("manifest") is True:
            raw=package_bodies[left+"-manifest.json"]
        else:
            raw=reconstruct(row["parts"],restored)
        need(raw==source_files[name],"complete original file inverse differs: "+name)
    unchanged(watched)
    output.mkdir()
    output_states={}
    for name,raw in generated.items():
        path=output/name;write(path,raw);output_states[str(path)]=read(path)[1]
    new_runtime,new_units,new_calls=source_check(B,output,generated,target["source_check"])
    need(digest(new_runtime)==target["runtime"] and new_calls==target["external_call_sites"],"generated source check differs")
    source_tree=output/"tools"
    need({str(p.relative_to(output)) for p in source_tree.rglob("*") if p.is_file()}==set(generated),"complete generated source tree membership differs")
    unchanged(watched);unchanged(output_states)
    report={
        "schema":SCHEMA+".report","status":"PASS_SOURCE_ONLY_COMPLETE_FORWARD_AND_INVERSE",
        "direction":"reverse" if args.reverse else "forward","basis_side":left,"target_side":right,
        "whole_source_files":39,"whole_function_bodies_modified":1,"whole_function_bodies_added":0,
        "original_function_bodies_unchanged":3902,"complete_original_file_inverse_identical":True,
        "exact_target_files_reconstructed":True,"support_and_tool_bytes_unchanged":True,
        "source_check":target["source_check"],"external_call_sites":new_calls,
        "external_call_headroom":32768-new_calls,"all_fourteen_limits":LIMITS,
        "all_inputs_and_outputs_full_bytes_and_nine_fields_unchanged":True,
        "input_states":watched,"output_states":output_states,"native_or_Torch_executed":False,
        "numerical_qualification_transferred":False,"full_pytorch_rewrite_complete":False,
    }
    write(output/"source-only-report.json",encode(report))
    print(json.dumps({key:report[key] for key in ("status","direction","whole_source_files","external_call_sites","external_call_headroom")},sort_keys=True))

if __name__=="__main__":
    main()
