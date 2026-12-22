#!/usr/bin/env python3
"""Replay the fixed F32 plainleaf no_grad fill source delta or its full inverse."""
import argparse,hashlib,json,os,re,stat,sys,types
from pathlib import Path
if not(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):
    raise SystemExit("use isolated unoptimized Python: python3 -I -S -B")
CONTRACT_SHA256="a0e580208f2324d6b1dc626c6d015e432f165b8e304ab55e188f2363c631baf6"
P=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
R="tools/current_runtime/source/"
watched={}
def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def js(value):return(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def unique(pairs):
    out={}
    for k,v in pairs:
        need(k not in out,"duplicate JSON key");out[k]=v
    return out
def no_links(path):
    need(path.is_absolute()and".."not in path.parts and not any(p.is_symlink()for p in(path,*path.parents)),"absolute normalized nonsymlink path")
def physical(st):return{k:str(getattr(st,k))for k in P}
def read(path,expected=None):
    path=Path(path);no_links(path);fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
    with os.fdopen(fd,"rb")as stream:
        st=os.fstat(stream.fileno());before=physical(st)
        need(stat.S_ISREG(st.st_mode)and st.st_nlink==1,"single regular file")
        raw=stream.read();need(before==physical(os.fstat(stream.fileno())),"open file changed")
    need(before==physical(path.lstat()),"path changed")
    if expected:need(pin(raw)=={k:expected[k]for k in("bytes","sha256")},"complete fixed input pin "+str(path))
    state={**pin(raw),"physical":before};need(str(path)not in watched or watched[str(path)]==state,"bound input changed");watched[str(path)]=state
    return raw
def write(path,raw):
    no_links(path);path.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    with os.fdopen(fd,"wb")as stream:
        need(stream.write(raw)==len(raw),"complete write");stream.flush();os.fsync(stream.fileno())
    need(read(path)==raw,"whole write/readback");return watched[str(path)]
def relative(root,name):
    p=Path(name);need(name and not p.is_absolute()and".."not in p.parts and p.as_posix()==name and "\\"not in name,"normalized relative path")
    return root/p
def members(source):
    found=[]
    for p in source.rglob("*"):
        need(not p.is_symlink(),"symlinked tree member")
        if p.is_file():found.append(str(p.relative_to(source)))
        else:need(p.is_dir(),"special tree member")
    return sorted(found)
def materialize(files,contract,artifacts,direction):
    old=artifacts["before.hepta"]if direction=="forward"else artifacts["after.hepta"]
    new=artifacts["after.hepta"]if direction=="forward"else artifacts["before.hepta"]
    target_manifest=artifacts["target-manifest.json"]if direction=="forward"else artifacts["parent-manifest.json"]
    source_manifest=artifacts["parent-manifest.json"]if direction=="forward"else artifacts["target-manifest.json"]
    need(files[R+"manifest.json"]==source_manifest,"entire expected manifest")
    out=dict(files)
    for name in(R+"runtime.hepta",contract["changed_unit"]):
        need(out[name].count(old)==1,"unique exact full function "+name);out[name]=out[name].replace(old,new)
    out[R+"manifest.json"]=target_manifest
    need({k for k in files if out[k]!=files[k]}=={R+"runtime.hepta",R+"manifest.json",contract["changed_unit"]},"only three complete source files change")
    return out
def inspect(module,raw,units):
    runtime=module.parse_source(raw);external=0;unit_records=[]
    for entry,data,unit in units:
        count=sum(target.decode("ascii")in unit["imports"]for body in unit["definitions"].values()for target in module.CALL.findall(body))
        external+=count
        unit_records.append({"name":entry["name"],"source":pin(data),"external_calls":count})
    for name,body in runtime["definitions"].items():
        head=module.HEADER.match(body);need(head is not None,"complete function header")
        entry=re.fullmatch(rb"entry\(([A-Za-z_][A-Za-z_0-9]*)\)",head[5]);need(entry is not None,"defined function entry")
        block=re.search(rb"^block "+entry[1]+rb"\(([^\n]*)\)$",body,re.M)
        need(block is not None and head[2]==block[1],"function header/entry parameter names and types "+name)
    return runtime,external,unit_records
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--basis",type=Path,required=True);parser.add_argument("--output",type=Path,required=True);parser.add_argument("--direction",choices=("forward","reverse"),default="forward");a=parser.parse_args()
    source=a.basis;out=a.output;no_links(source);no_links(out);need(not out.exists(),"output must be absent")
    need(source.name=="source"and source.parent.name=="current_runtime"and source.parent.parent.name=="tools","exact source-root layout")
    base_root=source.parents[2];need(out!=base_root and base_root not in out.parents and out not in base_root.parents,"isolated output location")
    package=Path(__file__).absolute().parent;read(Path(__file__).absolute())
    raw=read(package/"CONTRACT.json");need(pin(raw)["sha256"]==CONTRACT_SHA256,"fixed complete contract")
    c=json.loads(raw,object_pairs_hook=unique);need(c["schema"]=="heptatorch.f32-plainleaf-fixed-source.r40.v1","contract schema")
    need(set(c["base"])==set(c["target"])and len(c["base"])==44,"complete 44-file source closure")
    artifacts={name:read(relative(package,name),row)for name,row in c["artifacts"].items()}
    expected=c["base"]if a.direction=="forward"else c["target"];target=c["target"]if a.direction=="forward"else c["base"]
    files={name:read(relative(base_root,name),row)for name,row in expected.items()}
    initial_members=members(source)
    need(initial_members==sorted(name[len(R):]for name in expected if name.startswith(R)),"complete source tree membership")
    before_manifest=json.loads(files[R+"manifest.json"],object_pairs_hook=unique)
    module=types.ModuleType("fixed_complete_source_builder");module.__file__=str(base_root/"tools/current_runtime/build.py")
    exec(compile(files["tools/current_runtime/build.py"],module.__file__,"exec"),module.__dict__)
    need(module.LIMITS==c["limits"],"all fourteen original compiler/linker limits")
    def bind(path,sha=None):
        b=read(path);need(sha is None or pin(b)["sha256"]==sha,"manifest full input pin");return b
    before_runtime,before_units,before_summary=module.check_sources(before_manifest,source,bind)
    result=materialize(files,c,artifacts,a.direction)
    need(all(pin(result[k])==target[k]for k in target),"all 44 target file pins")
    reverse=materialize(result,c,artifacts,"reverse"if a.direction=="forward"else"forward")
    need(reverse==files,"complete 44-file full inverse")
    target_manifest=json.loads(result[R+"manifest.json"],object_pairs_hook=unique)
    def virtual_bind(path,sha=None):
        name=R+str(path.relative_to(source));need(name in result,"unexpected virtual source input")
        data=result[name];need(sha is None or pin(data)["sha256"]==sha,"constructed manifest full input pin");return data
    after_runtime,after_units,after_summary=module.check_sources(target_manifest,source,virtual_bind)
    before,old_calls,old_units=inspect(module,before_runtime,before_units)
    after,new_calls,new_units=inspect(module,after_runtime,after_units)
    need(before["definitions"].keys()==after["definitions"].keys()and len(after["definitions"])==c["functions"]==3935,"entire function domain")
    changed=[name for name in before["definitions"]if before["definitions"][name]!=after["definitions"][name]]
    need(changed==[c["function"]],"exact single modified function")
    need(module.CALL.findall(before["definitions"][c["function"]])==module.CALL.findall(after["definitions"][c["function"]]),"complete ordered call sequence unchanged")
    need(old_calls==new_calls==c["external_calls"]==32765 and new_calls<=32768,"all units including support external call limit")
    need(len(before_units)==len(after_units)==c["units"]==40,"complete forty units")
    need(all(before_summary[k]==after_summary[k]for k in("functions","blocks","instructions","units_planned","complete_core_bodies_matched","global_exports","module_dependencies")),"counts and complete import DAG unchanged")
    os.umask(0o077);out.mkdir(mode=0o700)
    emitted={name:write(relative(out/"candidate",name),data)for name,data in result.items()}
    output_source=out/"candidate"/R
    need(members(source)==initial_members and members(output_source)==initial_members,"input/output tree membership unchanged")
    for path,record in list(watched.items()):
        need(pin(read(path))=={k:record[k]for k in("bytes","sha256")}and watched[path]==record,"final full bytes and nine physical fields")
    report={"schema":"heptatorch.f32-plainleaf-fixed-source-replay.r40.v1","status":"PASS_SOURCE_ONLY","direction":a.direction,
            "source_files":44,"full_inverse_files":44,"functions":3935,"unchanged_functions":3934,"units":40,
            "modified_functions":changed,"external_calls_before":old_calls,"external_calls_after":new_calls,"external_limit":32768,
            "limits":module.LIMITS,"before_summary":before_summary,"after_summary":after_summary,
            "units_before":old_units,"units_after":new_units,"all_header_entry_parameters_exact":True,
            "all_inputs_and_outputs_unchanged":True,"watched":watched,"outputs":emitted,
            "native_executed":False,"numerical_qualification_transferred":False,"full_pytorch_rewrite_complete":False}
    write(out/"report.json",js(report))
    print(json.dumps({"status":report["status"],"source_files":44,"full_inverse_files":44,"functions":3935,"units":40,"external_calls":32765,"report":str(out/"report.json"),"native_executed":False}))
if __name__=="__main__":main()
