#!/usr/bin/env python3
"""Actual current dispatch source audit, without native or Torch execution."""
import ast,hashlib,json,re,struct
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch"
SOURCE=B/"logsoftmax-private-nan1257-native-v2/source/runtime.hepta"
PIN="7b29179f6f56c95f7cc05a2090e3574ba12f927507cb4f1f9a9afc07871ff51e"
PHASE=B/"prelu-abi-model-inputs-v1/root-glu-draft/phase_model.py"
PPIN="6c586a52a5897962bcdc1b8107e04bba3d2977cb4c62f58eb8044b337663a6b9"
O=B/"logsoftmax1257-unregistered65535-route-source-v2"
sha=lambda b:hashlib.sha256(b).hexdigest()
def need(ok,s):
 if not ok:raise ValueError(s)
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def emit(p,x):
 with p.open("xb")as f:f.write(x if type(x)is bytes else enc(x))
raw=SOURCE.read_bytes();need(sha(raw)==PIN,"whole actual1257 source")
sources={m[1]:m[0]for m in re.finditer(r"^fn (\w+)\(.*?^end\n",raw.decode(),re.M|re.S)}
need(len(sources)==1257,"complete function census")
phase=PHASE.read_bytes();need(sha(phase)==PPIN,"original complete interpreter")
node=next(n for n in ast.parse(phase).body if isinstance(n,ast.FunctionDef)and n.name=="run")
code="".join(phase.decode().splitlines(keepends=True)[node.lineno-1:node.end_lineno])
functions={}
for name,body in sources.items():
 blocks={}
 for m in re.finditer(r"^block (\w+)\(([^)]*)\)\n(.*?)(?=^block |^end$)",body,re.M|re.S):
  blocks[m[1]]=([x.split(":")[0]for x in m[2].split(",")]if m[2]else[],[s.strip()for s in m[3].splitlines()if s.strip()])
 functions[name]=(re.search(r"entry\((\w+)\)",body)[1],blocks)
class Stop(Exception):
 def __init__(self,target,args):self.target=target;self.arguments=args
env=dict(re=re,json=json,MASK=(1<<64)-1,FUNCTIONS=functions)
exec(compile(code,str(PHASE)+"::exact-run-AST","exec",dont_inherit=True,optimize=0),env)
original=env["run"];events=[];request=b"";state={};reply={}
allowed={"command","softmin_protocol_previous_command","object_command","dtype_original_object_command","resolve_handle","terror"}
def invoke(name,args,memory):
 events.append([name,list(args)])
 if name=="getr":
  need(args[0]==1 and args[1]%8==0 and args[1]+8<=len(request),"bounded full request read")
  return struct.unpack_from("<Q",request,args[1])[0]
 if name=="getw":
  need(args[0]==3 and args[1]in state,"explicit known state word")
  return state[args[1]]
 if name=="putw":
  need(args[0]in(2,3)and args[1]%8==0,"modeled word write")
  need(args[0]==2 or args[1]in(0,88,104),"only original error/snapshot/record state")
  (reply if args[0]==2 else state)[args[1]]=args[2];return 0
 if name in("conv_bias_forward","conv_cpu_route","conv_bias_first","conv_fma_explicit","native_softmin_protocol_mode_command","native_softmin_protocol_targeted_command")or name=="command"and memory=="entry-only":raise Stop(name,list(args))
 need(name in allowed or name=="entry_dispatch","unknown operation boundary "+name)
 return original(name,args,memory)
env["run"]=invoke
functions["entry_dispatch"]=("b12",functions["entry"][1])
O.mkdir(exist_ok=False);(O/"bodies").mkdir();rows=[]
for opcode in(125,65535,140,141):
 for ordinal in(0,1):
  for fe in(False,True):
   if fe and ordinal==0:continue
   handle=4311744513;token=(0xfe<<24)|1 if fe else handle
   request=b"HTORCH03"+struct.pack("<3Q",ordinal+1,32+64*(ordinal+1),0)+bytes(64*ordinal)+struct.pack("<8Q",opcode,token,0,0,0,0,0,0)
   state={0:0,8:6,88:0,96:8192,104:ordinal,8192:handle};reply={};events=[]
   try:invoke("entry_dispatch",[1,2,3,4,ordinal+1,len(request),ordinal,32,0],"entry-only")
   except Stop as e:entry_route=dict(target=e.target,arguments=e.arguments)
   else:raise ValueError("entry did not delegate")
   need(entry_route==dict(target="command",arguments=[1,2,3,32+64*ordinal,32,len(request)]),"all original dispatch arguments")
   entry_events=list(events);events=[];state[0]=0
   try:terminal=dict(returned=invoke("command",entry_route["arguments"],"complete-command"),error=state[0],reply=reply)
   except Stop as e:terminal=dict(target=e.target,arguments=e.arguments)
   if opcode==65535:
    need(terminal==dict(returned=64,error=4,reply={32:65535,40:4,48:0,56:0}),"complete unknown65535 original status4")
    need(set(x[0]for x in events)<=allowed|{"getr","getw","putw"},"no unknown numerical/allocation calls")
    if fe:need(["getw",[3,8192]]in events,"actual FE24 indirection reads the existing table entry")
   elif opcode==125:need(terminal==dict(target="conv_bias_forward",arguments=[3,token,0,0,0,0,0,0]),"all registered125 raw arguments")
   elif opcode==140:need(terminal["target"]=="native_softmin_protocol_mode_command","known mode140 excluded")
   else:need(terminal["target"]=="native_softmin_protocol_targeted_command","known targeted141 excluded")
   rows.append(dict(opcode=opcode,ordinal=ordinal,same_frame_reference=fe,request_hex=request.hex(),entry_route=entry_route,entry_events=entry_events,terminal=terminal,command_events=events))
names=sorted(allowed|{"entry","frame_valid","getr","getw","putw","conv_bias_forward","public_f32"})
manifest={}
for name in names:
 body=sources[name].encode();emit(O/"bodies"/(name+".hepta"),body);manifest[name]=dict(bytes=len(body),sha256=sha(body))
report=dict(schema="heptatorch.actual1257.unregistered-suffix-source-route.v1",status="PASS_CURRENT_ENTRY_AND_FULL_COMMAND_UNKNOWN65535_SOURCE_ONLY",source_sha256=PIN,functions=1257,old_literal=125,new_unregistered_literal=65535,expected_error=4,rows=rows,complete_actual_bodies=manifest,interpreter_sha256=PPIN,unchanged_run_AST_sha256=sha(code.encode()),model_boundary="Actual entry dispatch starts at existing b12 after envelope/response capacity checks; complete direct command executes original resolve_handle/terror/response words. No tensor arithmetic or transaction allocator is modeled.",native_executed=False,Torch_executed=False,qualification_transferred=False)
emit(O/"report.json",report)
print(json.dumps(dict(status=report["status"],rows=len(rows),source_sha256=PIN,report_sha256=sha(enc(report))),sort_keys=True),flush=True)
