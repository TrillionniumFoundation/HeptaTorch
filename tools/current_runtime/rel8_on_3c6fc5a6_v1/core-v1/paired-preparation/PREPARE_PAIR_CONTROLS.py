#!/usr/bin/env python3
"""Prepare immutable paired controls and check full original source inverses; execute no reviewed code."""
import ast, hashlib, json, os, resource, signal, stat, sys, time
from pathlib import Path
ROOT=Path("/home/qq/HeptaTorch-work/source-rel8-on-3c6fc5a6-r69-v1")
TARGET=ROOT/"paired-controls"
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):
    return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def dump(p,x):
    raw=(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    with p.open("xb")as f:need(f.write(raw)==len(raw),"whole write");f.flush();os.fsync(f.fileno())
    need(p.read_bytes()==raw,"whole readback")
    return pin(raw)
def functions(raw):
    text=raw.decode();lines=text.splitlines(keepends=True);tree=ast.parse(text)
    result={}
    for node in tree.body:
        if isinstance(node,(ast.FunctionDef,ast.ClassDef)):
            need(node.name not in result,"unique top-level definition")
            result[node.name]="".join(lines[node.lineno-1:node.end_lineno]).encode()
    return result
def alarm(s,f):raise TimeoutError("15-second source preparation")
def main():
    resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    need(os.getpriority(os.PRIO_PROCESS,0)==19,"source preparation nice19")
    signal.signal(signal.SIGALRM,alarm);signal.alarm(15)
    start=time.monotonic();raw=sys.stdin.buffer.read(1048577);need(len(raw)<=1048576,"bounded exact input")
    request=json.loads(raw);need(request["schema"]=="heptatorch.exact3c6-rel8-paired-control-stage.v1","fixed staging schema")
    need(request["target"]==str(TARGET)and not TARGET.exists(),"fresh exact isolated controls")
    need(not any(p.is_symlink()for p in(TARGET,*TARGET.parents)),"ordinary parent path")
    files={}
    for row in request["files"]:
        name=row["name"];need(Path(name).name==name and name not in files and not name.startswith("."),"flat distinct files")
        b=row["text"].encode();need(pin(b)==row["pin"],"whole input pin")
        files[name]=b
    old=files["ORIGINAL_FORMAL_PAIRED.py"];new=files["READ_COMPLETE_REL8_RELATION.py"]
    relation=json.loads(files["COMPLETE_CONTROLLER_RELATION.json"])
    need(relation["before"].encode()==old and relation["after"].encode()==new,"complete both source bodies")
    current=old
    for e in relation["edits"]:
        before=e["before"].encode();after=e["after"].encode()
        need(current.count(before)==e["count"],"exact forward edit count")
        current=current.replace(before,after)
    need(current==new,"complete forward relation")
    for e in reversed(relation["edits"]):
        before=e["before"].encode();after=e["after"].encode()
        need(current.count(after)==e["count"],"exact inverse edit count")
        current=current.replace(after,before)
    need(current==old,"complete inverse relation")
    compile(old,"original-formal-paired","exec");compile(new,"new-exact3c6-paired","exec")
    of=functions(old);nf=functions(new)
    changed={"bind_recovered_and_current_machine","mapped_original_role","bind_side","main"}
    need(set(nf)==set(of)-{"bind_recovered_and_current_machine"}|{"bind_actual_pair_and_current_machine"},"one explicit replaced admission helper")
    witnesses=[]
    for name,b in of.items():
        if name not in changed:
            need(nf[name]==b,"unchanged entire algorithm "+name)
            witnesses.append({"name":name,"pin":pin(b)})
    oldside=of["bind_side"];newside=nf["bind_side"]
    before=b'J["complete_core_bodies_matched"]==4671';after=b'J["complete_core_bodies_matched"]==4715'
    need(oldside.count(before)==newside.count(after)==1 and oldside.replace(before,after)==newside and newside.replace(after,before)==oldside,"bind_side only exact current population literal")
    for name in("LIMITS","DEPENDENCIES","LINKER","FIELDS"):
        def assignment(raw):
            nodes=[n for n in ast.parse(raw).body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id==name for t in n.targets)]
            need(len(nodes)==1,"one fixed original assignment")
            return ast.dump(nodes[0],include_attributes=False)
        need(assignment(old)==assignment(new),"unchanged exact policy "+name)
    binding=files["PAIR_INPUTS.json"];bp=pin(binding)
    needle=('binding_raw=read(binding_path,('+str(bp["bytes"])+',"'+bp["sha256"]+'"))').encode()
    need(nf["bind_actual_pair_and_current_machine"].count(needle)==1,"entire exact input-spec pin in new helper")
    TARGET.mkdir()
    written=[]
    for name,b in sorted(files.items()):
        p=TARGET/name
        with p.open("xb")as f:need(f.write(b)==len(b),"whole control write");f.flush();os.fsync(f.fileno())
        need(p.read_bytes()==b and stat.S_ISREG(p.lstat().st_mode),"complete control readback")
        written.append({"name":name,**pin(b)})
    report={"schema":"heptatorch.exact3c6-rel8-paired-control-stage.actual.v1","status":"PASS_COMPLETE_SOURCE_RELATION_AND_UNCHANGED_FULL_ALGORITHMS",
            "stdin":pin(raw),"all_controls":written,"unchanged_complete_definitions":witnesses,
            "new_admission":"same physical old116/new116 and actual new MACHINE/report/terminal/proof; no D7 recovery mapping",
            "original_caps_unchanged":True,"compiler_executed":False,"native_executed":False,"paired_executed":False,
            "CPU_seconds":time.process_time(),"wall_seconds":time.monotonic()-start}
    need(time.process_time()<=10 and time.monotonic()-start<=15,"original source preparation resources")
    rp=dump(ROOT/"paired-preparation-v1"/"REPORT.json",report);signal.alarm(0)
    print(json.dumps({"status":report["status"],"report":rp,"definitions_unchanged":len(witnesses),"controls":len(written)}),flush=True)
if __name__=="__main__":main()
