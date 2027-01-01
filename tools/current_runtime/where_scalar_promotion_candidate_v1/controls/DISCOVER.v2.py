#!/usr/bin/env python3
"""Discover one supported public where route using the unchanged integer HIA VM."""
import hashlib, importlib.util, json, os, re, resource, signal, struct, sys, time
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
SOURCE=Path("/tmp/heptatorch-empty-sgd-zero-native-cp156-v1/source-preflight-v1/sgd-source/runtime.hepta")
PIN="6e6f5e92532f2b72526d09a9d60b9f11d1323ba1d2bb311ebe482f14aa40defd"
VM_SHA="35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"
def pin(b): return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def words(v): return struct.pack("<"+"Q"*len(v),*v)
def u(b,a): return struct.unpack_from("<Q",b,a)[0]
(ROOT/"actual/discovery-v2").mkdir(exist_ok=False)
started=time.monotonic(); cpu=time.process_time()
resource.setrlimit(resource.RLIMIT_AS,(2*1024**3,)*2)
resource.setrlimit(resource.RLIMIT_CPU,(90,90))
signal.alarm(120)
if os.nice(0)<19: os.nice(19-os.nice(0))
raw=SOURCE.read_bytes(); assert hashlib.sha256(raw).hexdigest()==PIN
vm_path=ROOT/"controls/ORIGINAL_SOURCE_VM.py"; assert hashlib.sha256(vm_path.read_bytes()).hexdigest()==VM_SHA
spec=importlib.util.spec_from_file_location("original_source_vm",vm_path);M=importlib.util.module_from_spec(spec);spec.loader.exec_module(M)
defs={}
for m in re.finditer(r"^fn ([A-Za-z0-9_]+)\([^\n]*\n.*?^end\n",raw.decode(),re.M|re.S):
 assert m[1] not in defs
 defs[m[1]]=m[0]
assert len(defs)==4483
vm=M.VM(defs)
slots=64; capacity=262144
size=139264+vm.run("so_state_size",[slots,capacity]);s=bytearray(size)
assert vm.run("init_state",[s,slots,capacity])==1
init={"state":pin(s),"steps":vm.steps,"stores":len(vm.stores),"calls":dict(vm.calls)}
(ROOT/"actual/discovery-v2/init-state.bin").write_bytes(s)
vm.stores.clear();vm.returns.clear()
items=[]
for dtype,shape,strides,data in [(1,[2],[1],b"\x01\x00"),(0,[2],[1],struct.pack("<ff",1.25,2.5)),(4,[],[],struct.pack("<d",3.75))]:
 geom=words([dtype,len(shape),0,len(data)//{0:4,1:1,4:8}[dtype]]+shape+strides)
 request=geom+data;before=vm.steps
 node=vm.run("rankn_create_from_wire",[request,s,0,len(geom),len(geom),len(data),0])
 assert node!=0,(dtype,u(s,0))
 p=vm.run("dptr",[s,node]);handle=vm.run("getw",[s,p+192])
 assert vm.run("rankn_lookup",[s,handle])==node
 items.append({"dtype":dtype,"shape":shape,"strides":strides,"request_hex":request.hex(),"node":node,"handle":handle,"descriptor":p,"steps":vm.steps-before})
(ROOT/"actual/discovery-v2/before-state.bin").write_bytes(s)
record=words([200,1,1,*[x["handle"] for x in items],0,0])
o=bytearray(4096);pre=vm.steps;stores=len(vm.stores);result=vm.run("command",[record,o,s,0,0,64])
report={"scope":"actual original source VM, no native/cgroup qualification","source":pin(raw),"vm":pin(vm_path.read_bytes()),"init":init,"inputs":items,"request_hex":record.hex(),"command_result":result,"response_hex":o[:result].hex(),"response_words":list(struct.unpack("<"+"Q"*(result//8),o[:result])),"state_error":u(s,0),"command_steps":vm.steps-pre,"command_store_count":len(vm.stores)-stores,"total_steps":vm.steps,"calls":dict(vm.calls),"state_after":pin(s),"wall_seconds":time.monotonic()-started,"cpu_seconds":time.process_time()-cpu,"limits_readback":{"AS":resource.getrlimit(resource.RLIMIT_AS),"CPU":resource.getrlimit(resource.RLIMIT_CPU),"nice":os.nice(0)},"resource_enforcement_qualification":False}
(ROOT/"actual/discovery-v2/after-state.bin").write_bytes(s)
(ROOT/"actual/discovery-v2/DISCOVERY.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps({k:report[k] for k in ["scope","response_words","state_error","command_steps","total_steps","wall_seconds","cpu_seconds"]},sort_keys=True))
