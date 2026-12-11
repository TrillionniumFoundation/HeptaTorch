#!/usr/bin/env python3
"""Decode every original child frame and complete rollback Owner for Expm1 case4082; execute no native code."""
import hashlib,json,lzma,pathlib,struct,sys,types
B=pathlib.Path("/home/qq/heptatorch-work/20261210-96be4b2d");T=B/"HeptaTorch/tools/current_runtime"
N=B/"expm1-native6394-and-lifecycle42-v1/native";D=N/"native-255";O=B/"expm1-first-native4082-diagnosis-v1/physical-v1"
def sha(x):return hashlib.sha256(x).hexdigest()
def guard(event,args):
 if event in ("subprocess.Popen","os.system","os.posix_spawn","os.fork","resource.prlimit","resource.setrlimit"):raise RuntimeError("read-only physical diagnosis")
 if event=="import" and args and (args[0]=="torch" or args[0].startswith("torch.")):raise RuntimeError("no Torch")
sys.addaudithook(guard)
def load(path,name,pin):
 raw=path.read_bytes();assert sha(raw)==pin
 m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def dump(p,x):
 with p.open("x") as f:json.dump(x,f,sort_keys=True,indent=2);f.write("\n")
q=load(T/"empty_saved_view_lifetime/qualify.py","expm4082_frozen_physical_helpers","9f5996a4020a146b441ecdc4340f3c9b88ffca2bb3abca42f421cfed359496e7")
ctx=q.helpers();wire=ctx["wire"]
def frames(path,magic,pin):
 raw=path.read_bytes();assert sha(raw)==pin;rows=[];at=0
 while at<len(raw):
  assert raw[at:at+8]==magic and at+16<=len(raw)
  n=struct.unpack_from("<Q",raw,at+8)[0];assert n<=67108864 and at+16+n<=len(raw)
  rows.append(raw[at+16:at+16+n]);at+=16+n
 assert at==len(raw);return rows
requests=frames(D/"requests.frames.bin",b"HTOWNR01","55d06347685ac838a7571ed2d5c05057416568e48a2180c734167436c74fcf98")
responses=frames(D/"responses.frames.bin",b"HTOWNS01","8b148791d78ccb9e35918d1117512f97b58e49768a1bb2aa20cd9c1d1e2b8f4f")
eraw=(D/"owner-events.jsonl").read_bytes();assert sha(eraw)=="0f22475ea45255a22357f4b3fb610be5b149d15b69578fbc51775faad035220d"
events=[json.loads(x) for x in eraw.splitlines()];assert len(events)==len(requests)==len(responses)
allrows=[];metas={};forwards=[];failures=[]
for i,(req,res,event) in enumerate(zip(requests,responses,events)):
 assert sha(req)==event["request_sha256"] and sha(res)==event["response_sha256"]
 assert req[:8]==b"HTORCH03";n=struct.unpack_from("<Q",req,8)[0];assert 32+64*n<=len(req)
 commands=[list(struct.unpack_from("<8Q",req,32+64*k)) for k in range(n)]
 status,rows=wire.parse(res)
 decoded=dict(frame=i+1,phase=event["phase"],commands=commands,status=status,
  results=[dict(opcode=x["opcode"],value=x["value"],payload_hex=x["payload"].hex()) for x in rows])
 allrows.append(decoded)
 if status==0:
  assert len(rows)==len(commands)
  for command,row in zip(commands,rows):
   if command[0]==13:metas[command[1]]=dict(frame=i+1,meta=wire.meta(row))
   if command[0]==3 and command[1]==65561:forwards.append(dict(frame=i+1,input=command[2],target=row["value"]))
 if status:
  failures.append(dict(frame=i+1,command=commands,phase=event["phase"],status=status,metadata=dict(metas),forward=forwards[-1] if forwards else None))
assert len(failures)==1 and failures[0]["status"]==9
bad=failures[0];assert len(bad["command"])==1 and bad["command"][0][0]==29
target,seed=bad["command"][0][1:3];assert bad["forward"]["target"]==target;input_handle=bad["forward"]["input"]
event=events[bad["frame"]-1];refs=[event["before"],event["after"]];decodedowners=[];packedowners=[]
for ref in refs:
 packed=(N/ref["path"]).read_bytes();assert sha(packed)==ref["compressed_sha256"] and len(packed)==ref["compressed_bytes"]
 decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);owner=decoder.decompress(packed,max_length=ref["bytes"]+1)
 assert decoder.eof and not decoder.unused_data and len(owner)==ref["bytes"]==ref["length"] and sha(owner)==ref["sha256"]
 decodedowners.append(owner);packedowners.append(packed)
assert refs[0]==refs[1] and decodedowners[0]==decodedowners[1]
owner=decodedowners[0];ref=refs[0];session=types.SimpleNamespace(owner=lambda:dict(bytes=owner,pointer=ref["pointer"],length=ref["length"],live=ref["live"]))
physical={}
for label,handle in (("input",input_handle),("target",target),("seed",seed)):
 assert handle in bad["metadata"],"actual recorded successful metadata for "+label
 meta=bad["metadata"][handle]["meta"];raw,node=ctx["prod"].physical(session,ctx["Memory"],handle,meta)
 physical[label]=dict(handle=handle,metadata_frame=bad["metadata"][handle]["frame"],metadata=meta,physical_hex=raw.hex(),
  descriptor_raw84Q=list(node),graph=node[5],first_parent=node[6],numel=node[1],
  preserve_mark544=node[68],preserve_buffer552=node[69],preserve_storage560=node[70],preserve_version568=node[71])
assert physical["target"]["graph"]==82 and physical["target"]["numel"]==6
assert physical["input"]["metadata"]["shape"][:2]==[2,3] and physical["seed"]["metadata"]["strides"][:2]==[1,2]
O.mkdir(exist_ok=False);dump(O/"all-original-frames.json",allrows);(O/"owner.raw.xz").write_bytes(packedowners[0])
report=dict(status="DIAGNOSED_ORIGINAL_EXPM1_FAILURE4082_PHYSICAL_STATE",original_failure_sha256=sha((N/"failure.json").read_bytes()),
 current_case_sha256=sha((N/"current-case.json").read_bytes()),complete_original_child_frames=len(allrows),first_failure_frame=bad["frame"],
 first_failure=allrows[bad["frame"]-1],last_forward=bad["forward"],recorded_physical_tensors=physical,
 whole_owner_before_after_exact=True,whole_owner_reference=ref,whole_owner_bytes=len(owner),whole_owner_sha256=sha(owner),
 pointer_and_live_before_after_exact=True,entire_owner_rollback_proven=True,intermediate_trial_state_captured=False,
 frame_log_sha256=sha((O/"all-original-frames.json").read_bytes()),native_execution_performed=False,Torch_executed=False,qualification_granted=False)
dump(O/"report.json",report);print(json.dumps(dict(report=str(O/"report.json"),report_sha256=sha((O/"report.json").read_bytes()),frames=len(allrows),
 failure_frame=bad["frame"],owner_bytes=len(owner),owner_sha256=sha(owner),physical={k:{n:v[n] for n in ("handle","graph","first_parent","numel","preserve_mark544","preserve_buffer552","preserve_storage560","preserve_version568")} for k,v in physical.items()}),sort_keys=True))
