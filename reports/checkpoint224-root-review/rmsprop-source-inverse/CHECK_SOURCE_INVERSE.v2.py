#!/usr/bin/env python3
"""Read complete immutable RMSprop source/client relations without executing native code."""
import ast, hashlib, json, os, re, resource, signal, sys, time, traceback
from pathlib import Path

BASE = Path("/workspace/library-files/heptatorch-execution-cp175")
SOURCE = BASE / "precision/rmsprop-public-f32-v1/reconnected-prepared-v1/source-candidate-v1"
CLIENT = BASE / "precision/rmsprop-public-f32-v1/reconnected-prepared-v1/client-candidate-v1"
OUT = BASE / "root-rmsprop-review-cp224"
def need(ok, label):
    if not ok: raise AssertionError(label)
def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()}
def unique(raw, before, after):
    need(raw.count(before)==1, "unique complete edit")
    return raw.replace(before,after,1)
def body_map(raw):
    result={}
    for m in re.finditer(rb"^fn ([A-Za-z0-9_]+)\([^\n]* entry\([^\n]*\)\n",raw,re.M):
        end=raw.index(b"\nend\n",m.end())+5
        name=m[1].decode()
        need(name not in result,"unique complete body "+name)
        result[name]=raw[m.start():end]
    return result
def run():
    before_cpu=time.process_time();before_wall=time.monotonic()
    resource.setrlimit(resource.RLIMIT_CPU,(60,60))
    resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
    os.nice(max(0,19-os.getpriority(os.PRIO_PROCESS,0)))
    signal.alarm(90)
    relraw=(SOURCE/"COMPLETE_SOURCE_AND_PROFILE_RELATIONS.json").read_bytes()
    need(pin(relraw)["git_blob_sha"]=="00c847f745508f299ba4bb2479859b3d44bd5b09","exact original source relation")
    d=json.loads(relraw); r=d["unit_recipe"]
    additions=[s.encode() for s in r["additions"]]
    names=[re.match(rb"fn ([A-Za-z0-9_]+)\(",s)[1].decode() for s in additions]
    unit=r["before"].encode()
    unit=unique(unit,r["route_before"].encode(),r["route_after"].encode())
    old_exports=re.search(rb"^exports\(([^)]*)\)\n",unit,re.M)[0]
    new_exports=old_exports[:-2]+b","+(",".join(names)).encode()+b")\n"
    unit=unique(unit,old_exports,new_exports)
    first=re.search(rb"^fn [^\n]* entry\([^\n]*\)\n",unit,re.M)
    need(first is not None,"first actual definition")
    external=b"".join((re.sub(r" entry\(\w+\)$"," external()",x["header"])+"\n").encode() for x in r["imports"])
    unit=unit[:first.start()]+external+unit[first.start():]+b"".join(additions)
    actual_unit=(SOURCE/"package/source82/tools/current_runtime/source/units/scan3920v1_26.hepta").read_bytes()
    need(unit==d["unit_after"].encode()==actual_unit,"whole independent unit reconstruction")
    inv=unit[:-sum(map(len,additions))]
    inv=unique(inv,external,b"")
    inv=unique(inv,new_exports,old_exports)
    inv=unique(inv,r["route_after"].encode(),r["route_before"].encode())
    need(inv==r["before"].encode(),"whole unit inverse")
    providers=[]
    for x in r["imports"]:
        provider=(SOURCE/x["provider"]).read_bytes()
        b=body_map(provider)[x["name"]]
        need(pin(b)==x["complete_provider_pin"],"whole provider definition "+x["name"])
        need(b.splitlines()[0].decode()==x["header"],"whole provider ABI")
        providers.append({"name":x["name"],"provider":x["provider"],"pin":pin(b)})
    runtime=(SOURCE/"package/source82/tools/current_runtime/source/runtime.hepta").read_bytes()
    need({k:pin(runtime)[k] for k in ("bytes","sha256")}==d["runtime_after"],"whole runtime identity")
    need(runtime.endswith(b"".join(additions)),"complete appended runtime bodies")
    original=unique(runtime[:-sum(map(len,additions))],r["route_after"].encode(),r["route_before"].encode())
    need({k:pin(original)[k] for k in ("bytes","sha256")}==d["runtime_before"],"whole original runtime inverse")
    a,b=body_map(original),body_map(runtime)
    need(len(a)==4540 and len(b)==4543 and set(b)-set(a)==set(names),"complete function population")
    changed=[n for n in a if a[n]!=b[n]]
    need(changed==["adagrad_previous_owned_optimizer_command"],"only original route body changes")
    need(all(a[n].splitlines()[0]==b[n].splitlines()[0] for n in a),"all4540 original ABI headers")
    need(all(b[n]==s for n,s in zip(names,additions)),"allthree complete appended definitions")
    actual_profile=(SOURCE/"package/PROFILE.json").read_bytes()
    need(actual_profile==d["profile_after"].encode(),"whole actual profile")
    before_profile=json.loads(d["profile_before"]);after_profile=json.loads(actual_profile)
    need(before_profile["original14_limits"]==after_profile["original14_limits"]==d["original14_limits"],"all14 caps")
    need((SOURCE/"ENTRY.py").read_bytes()==d["entry_after"].encode(),"whole actual entry")
    ast.parse(d["entry_after"])
    before_entry=d["entry_before"];after_entry=d["entry_after"]
    need(len([1 for a,b in zip(before_entry.splitlines(),after_entry.splitlines()) if a!=b])==1,"only entry profile binding changes")
    need(after_entry.replace(next(x for x in after_entry.splitlines() if x.startswith("EXPECTED_PROFILE =")),next(x for x in before_entry.splitlines() if x.startswith("EXPECTED_PROFILE =")),1)==before_entry,"complete entry inverse")
    cpraw=(CLIENT/"COMPLETE_CLIENT_RELATION.json").read_bytes()
    need(pin(cpraw)["git_blob_sha"]=="d005eef8dcc1dd943c2fbfd0ec2e29633df788ac","exact original client relation")
    c=json.loads(cpraw);old=c["before"]["source"];new=c["after"]["source"]
    need(new==old+c["appended_source"],"entire original optimizer prefix and complete append")
    need({k:pin(old.encode())[k] for k in ("bytes","sha256")}==c["before"]["pin"],"old complete optimizer pin")
    need({k:pin(new.encode())[k] for k in ("bytes","sha256")}==c["after"]["pin"],"new complete optimizer pin")
    old_ast=ast.parse(old);new_ast=ast.parse(new)
    need(ast.dump(ast.Module(body=new_ast.body[:len(old_ast.body)],type_ignores=[]))==ast.dump(old_ast),"entire original optimizer AST unchanged")
    for name, before_pin in c["original14"].items():
        actual=(CLIENT/"client/heptatorch"/name).read_bytes()
        actual_pin=pin(actual)
        expected=c["new14"][name]
        need(all(actual_pin[k]==expected[k] for k in ("bytes","sha256")),"complete actual client file "+name)
        if name!="optim.py":
            need(all(actual_pin[k]==before_pin[k] for k in ("bytes","sha256","git_blob_sha")),"complete original unchanged client file "+name)
    report={"schema":"heptatorch.root.rmsprop.complete_source_client_inverse.v1","status":"PASS_COMPLETE_SOURCE_UNIT_PROVIDERS_RUNTIME_ENTRY_AND_CLIENT_INVERSES","source_relation":pin(relraw),"client_relation":pin(cpraw),"whole_original_runtime":pin(original),"whole_new_runtime":pin(runtime),"whole_original_unit":pin(inv),"whole_new_unit":pin(unit),"new_names":names,"changed_original_bodies":changed,"all4540_ABI_headers_unchanged":True,"all4539_other_complete_bodies_unchanged":True,"complete_providers":providers,"whole_original_client_prefix_unchanged":True,"all13_other_client_files_unchanged":True,"original_optimizer_AST_unchanged":True,"new_optim":pin(new.encode()),"source_VM_executed":False,"native_executed":False,"Torch_executed":False,"full_SOURCE_admission":False,"aggregate_cgroup_qualification":False,"original14_limits_unchanged":True,"CPU_seconds":time.process_time()-before_cpu,"wall_seconds":time.monotonic()-before_wall,"limits":{"CPU_seconds":60,"alarm_seconds":90,"AS_bytes":536870912,"nice":19}}
    dest=OUT/"REPORT.v2.json";need(not dest.exists(),"fresh root report")
    dest.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:report[k] for k in ("status","CPU_seconds","wall_seconds","changed_original_bodies","new_names")}))
try:
    run()
except BaseException:
    (OUT/"FAILURE.v2.txt").write_text(traceback.format_exc())
    raise
