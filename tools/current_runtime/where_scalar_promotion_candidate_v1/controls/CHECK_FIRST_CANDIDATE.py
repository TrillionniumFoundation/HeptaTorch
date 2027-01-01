#!/usr/bin/env python3
"""Actual changed command 200 on the complete HIA-created discovery state."""
import hashlib,importlib.util,json,os,re,resource,signal,struct,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def words(v):return struct.pack("<"+"Q"*len(v),*v)
started=time.monotonic();cpu=time.process_time()
resource.setrlimit(resource.RLIMIT_AS,(2147483648,)*2);resource.setrlimit(resource.RLIMIT_CPU,(90,90));signal.alarm(120);os.nice(19-os.nice(0))
raw=(ROOT/"candidate/source/runtime.hepta").read_bytes();assert pin(raw)["sha256"]=="0151913fa733f93d2b6c40aaa20d94d6e96d6b8fb4e784ca71875151b04665c0"
vp=ROOT/"controls/ORIGINAL_SOURCE_VM.py";assert pin(vp.read_bytes())["sha256"]=="35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"
sp=importlib.util.spec_from_file_location("vm",vp);M=importlib.util.module_from_spec(sp);sp.loader.exec_module(M)
defs={m[1]:m[0] for m in re.finditer(r"^fn ([A-Za-z0-9_]+)\([^\n]*\n.*?^end\n",raw.decode(),re.M|re.S)};assert len(defs)==4483
state=(ROOT/"actual/discovery-v2/before-state.bin").read_bytes();assert pin(state)["sha256"]=="2e9ea387ca013d156078dcd9cac13eee38db592dd53e45985e028825fad55883"
d=json.loads((ROOT/"actual/discovery-v2/DISCOVERY.json").read_bytes());r=bytes.fromhex(d["request_hex"]);s=bytearray(state);o=bytearray(4096)
vm=M.VM(defs);n=vm.run("command",[r,o,s,0,0,64]);reply=struct.unpack("<4Q",o[:32]);assert reply[0]==200 and reply[1]==0 and reply[2]!=0,reply
node=vm.run("rankn_lookup",[s,reply[2]]);p=vm.run("dptr",[s,node]);dtype=vm.run("tensor_dtype",[s,node]);count=vm.run("getw",[s,p+8]);data=vm.run("getw",[s,p+16]);width=vm.run("dtype_width",[dtype])
vals=[vm.run("typed_load",[s,data+i*width,width]) for i in range(count)]
assert dtype==0 and vals==[1067450368,1081081856],(dtype,vals)
q=bytearray(4096);qn=vm.run("command",[words([147,1,2,reply[2],0,0,0,0]),q,s,0,0,64])
out=ROOT/"actual/first-candidate";out.mkdir(exist_ok=False)
(out/"after-state.bin").write_bytes(s);(out/"reply.bin").write_bytes(o[:n]);(out/"query.bin").write_bytes(q[:qn])
report={"status":"PASS_FINITE_PUBLIC_SOURCE_VM","source":pin(raw),"input_state":pin(state),"where_response":list(reply),"query_hex":q[:qn].hex(),"dtype":dtype,"words":vals,"steps":vm.steps,"calls":dict(vm.calls),"wall_seconds":time.monotonic()-started,"cpu_seconds":time.process_time()-cpu,"resource_enforcement_qualification":False,"native_qualification":False}
(out/"REPORT.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps({k:report[k] for k in ["status","where_response","dtype","words","steps","wall_seconds","cpu_seconds"]},sort_keys=True))
