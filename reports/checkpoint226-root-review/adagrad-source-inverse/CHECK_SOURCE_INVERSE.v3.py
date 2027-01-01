#!/usr/bin/env python3
"""Read complete immutable RMSprop source/client relations without executing native code."""
import ast, hashlib, json, os, re, resource, signal, sys, time, traceback
from pathlib import Path

BASE = Path("/workspace/library-files/heptatorch-execution-cp175")
SOURCE = BASE / "precision/adagrad-public-f32-v1/source-candidate-v1"
CLIENT = BASE / "precision/adagrad-public-f32-v1/client-candidate-v1"
OUT = BASE / "root-adagrad-review-cp226"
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
    need(pin(relraw)["git_blob_sha"]=="7345cdfd6c494d32a737a254d20bc73b70bef958","exact original source relation")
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
    declared=json.loads((SOURCE/"package/source82/tools/current_runtime/source/manifest.json").read_bytes())["units"]
    available={}
    for entry in declared:
        provider_name="package/source82/tools/current_runtime/source/"+entry["path"]
        provider=(SOURCE/provider_name).read_bytes()
        exported=set(re.search(rb"^exports\(([^)]*)\)\n",provider,re.M)[1].decode().split(","))
        for name, definition in body_map(provider).items():
            if name not in exported: continue
            need(name not in available,"unique complete global provider "+name)
            available[name]=(provider_name,definition)
    parent=BASE/"precision/rmsprop-public-f32-v1/numeric-component-v1/source-candidate-v1"
    for x in r["imports"]:
        provider_name,b=available[x["name"]]
        parent_provider=(parent/provider_name).read_bytes()
        need(body_map(parent_provider)[x["name"]]==b,"whole original provider definition unchanged")
        need(b.splitlines()[0].decode()==x["header"],"whole provider ABI")
        providers.append({"name":x["name"],"provider":provider_name,"pin":pin(b),"complete_parent_body_identical":True})
    runtime=(SOURCE/"package/source82/tools/current_runtime/source/runtime.hepta").read_bytes()
    need({k:pin(runtime)[k] for k in ("bytes","sha256")}==d["runtime_after"],"whole runtime identity")
    need(runtime.endswith(b"".join(additions)),"complete appended runtime bodies")
    original=unique(runtime[:-sum(map(len,additions))],r["route_after"].encode(),r["route_before"].encode())
    need({k:pin(original)[k] for k in ("bytes","sha256")}==d["runtime_before"],"whole original runtime inverse")
    a,b=body_map(original),body_map(runtime)
    need(len(a)==4543 and len(b)==4547 and set(b)-set(a)==set(names),"complete function population")
    changed=[n for n in a if a[n]!=b[n]]
    need(changed==["adam_scalar64_previous_owned_optimizer_command"],"only original route body changes")
    need(all(a[n].splitlines()[0]==b[n].splitlines()[0] for n in a),"all4543 original ABI headers")
    need(all(b[n]==s for n,s in zip(names,additions)),"allfour complete appended definitions")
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
    need(pin(cpraw)["git_blob_sha"]=="07cb150d69bf9402a571355900b041d4ce2a8ec6","exact original client relation")
    c=json.loads(cpraw);old=c["before"];new=c["after"]
    need(new==old+c["append"],"entire original optimizer prefix and complete append")
    need(all(pin(old.encode())[k]==c["before_pin"][k] for k in ("bytes","sha256")),"old complete optimizer pin")
    need(all(pin(new.encode())[k]==c["after_pin"][k] for k in ("bytes","sha256")),"new complete optimizer pin")
    old_ast=ast.parse(old);new_ast=ast.parse(new)
    need(ast.dump(ast.Module(body=new_ast.body[:len(old_ast.body)],type_ignores=[]))==ast.dump(old_ast),"entire original optimizer AST unchanged")
    parent=BASE/"precision/rmsprop-public-f32-v1/reconnected-prepared-v1/client-candidate-v1"
    previous_raw=(parent/"COMPLETE_CLIENT_RELATION.json").read_bytes()
    need(pin(previous_raw)["git_blob_sha"]=="d005eef8dcc1dd943c2fbfd0ec2e29633df788ac","complete RMSprop parent client relation")
    previous=json.loads(previous_raw)
    need(len(previous["new14"])==14,"complete actual client14")
    for name, expected in previous["new14"].items():
        parent_raw=(parent/"client/heptatorch"/name).read_bytes()
        need(all(pin(parent_raw)[k]==expected[k] for k in ("bytes","sha256")),"complete parent client identity")
        actual=(CLIENT/"client/heptatorch"/name).read_bytes()
        if name=="optim.py":
            need(parent_raw==old.encode() and actual==new.encode(),"complete actual optimizer before and after")
        else:
            need(actual==parent_raw,"complete unchanged original client body "+name)
    report={"schema":"heptatorch.root.adagrad.complete_source_client_inverse.v1","status":"PASS_COMPLETE_SOURCE_UNIT_PROVIDERS_RUNTIME_ENTRY_AND_CLIENT_INVERSES","source_relation":pin(relraw),"client_relation":pin(cpraw),"whole_original_runtime":pin(original),"whole_new_runtime":pin(runtime),"whole_original_unit":pin(inv),"whole_new_unit":pin(unit),"new_names":names,"changed_original_bodies":changed,"all4543_ABI_headers_unchanged":True,"all4542_other_complete_bodies_unchanged":True,"complete_providers":providers,"whole_original_client_prefix_unchanged":True,"all13_other_client_files_unchanged":True,"original_optimizer_AST_unchanged":True,"new_optim":pin(new.encode()),"source_VM_executed":False,"native_executed":False,"Torch_executed":False,"full_SOURCE_admission":False,"aggregate_cgroup_qualification":False,"original14_limits_unchanged":True,"CPU_seconds":time.process_time()-before_cpu,"wall_seconds":time.monotonic()-before_wall,"limits":{"CPU_seconds":60,"alarm_seconds":90,"AS_bytes":536870912,"nice":19}}
    dest=OUT/"REPORT.v3.json";need(not dest.exists(),"fresh root report")
    dest.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:report[k] for k in ("status","CPU_seconds","wall_seconds","changed_original_bodies","new_names")}))
try:
    run()
except BaseException:
    (OUT/"FAILURE.v3.txt").write_text(traceback.format_exc())
    raise
