#!/usr/bin/env python3
"""Independent is_set_to1317 native observations and complete pure raw-frame/Owner replay."""
from pathlib import Path
import argparse,ast,hashlib,importlib.util,itertools,json,lzma,os,stat,struct,sys,time,traceback
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime"
D=B/"is-set-to1317-draft-v1";S=D/"source-v1";COLD=D/"native-build-v1"
PARENT=B/"integrated-retaintrue-math1300-draft-v1/source-v1"
Q=T/"tensor_is_set_to_v1";HERE=Path(__file__).resolve().parent
SOURCE="f7a9153ac3b0be12eae8c1b540a4ec02581ed69cbba4e7b66ccca32fd6c39a79"
ELF="f474be55dfeb1bb8921eda82958713f9a4b6c1c20d7bf8f37f555f609dfa6e71"
BUILD_REPORT="a01be4e4f363e06a54d8259d11795fb482412f5c5e76be1f5c1183d04dc5fe46"
MASK=(1<<64)-1;WATCH={};CHECKS=0
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(v,m):
 global CHECKS;CHECKS+=1
 if not v:raise AssertionError(m)
def read(path,pin=None):
 path=Path(path);a=path.lstat();raw=path.read_bytes();z=path.lstat()
 sig=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_nlink,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
 need(path.is_absolute()and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode)and a.st_nlink==1 and sig(a)==sig(z)and len(raw)==a.st_size,"complete stable physical file "+str(path))
 h=sha(raw);need(pin is None or h==pin,"complete exact input "+str(path))
 row=dict(bytes=len(raw),sha256=h,mode=stat.S_IMODE(a.st_mode));need(str(path)not in WATCH or WATCH[str(path)]==row,"all repeated input bytes/mode unchanged")
 WATCH[str(path)]=row;return raw
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def dump(path,value):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(enc(value))
def module(path,pin,name):
 raw=read(path,pin);s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);sys.modules[name]=m;exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def terminal(directory,stpin,outpin,job):
 st=json.loads(read(directory/"authoritative-terminal.json",stpin));out=json.loads(read(directory/"authoritative-output.json",outpin))
 need(st["job_id"]==out["job_id"]==job and st["state"]=="succeeded"and st["exit_code"]==0 and st["output_complete"]is True and st["output_durable"]is True and st["timed_out"]is False and st["cancelled"]is False,"actual complete original process")
 for k in ("stdout","stderr"):
  row=out[k];raw=bytes.fromhex(row["bytes_hex"])
  need(row["offset"]==0 and row["eof"]is True and row["size"]==row["next_offset"]==len(raw)and raw==row["text"].encode(),"complete physical process output")
  need(st["log_bytes"][k]["seen"]==st["log_bytes"][k]["stored"]==len(raw)and st["log_synced"][k]is True and st["log_truncated"][k]is False and st["log_errors"][k]is None,"full durable output")
 need(out["stderr"]["size"]==0,"original empty stderr")
def wrapped_authority(raw,job):
 envelope=json.loads(raw)
 def one(key):
  response=envelope[key];need(response.get("isError")is False,"actual H successful tool response")
  texts=[v["text"]for v in response["content"]if v["type"]=="text"]
  need(len(texts)==1,"one complete original raw H JSON text")
  result=json.loads(texts[0])
  if response.get("structuredContent")is not None:need(response["structuredContent"]==result,"raw and structured authority agree")
  return result
 st,out=one("status"),one("output")
 need(st["job_id"]==out["job_id"]==job and st["state"]=="succeeded"and st["exit_code"]==0 and st["output_complete"]is True and st["output_durable"]is True and st["timed_out"]is False and st["cancelled"]is False,"actual complete original process")
 for k in ("stdout","stderr"):
  row=out[k];data=bytes.fromhex(row["bytes_hex"])
  need(row["offset"]==0 and row["eof"]is True and row["size"]==row["next_offset"]==len(data)and row["text"].encode()==data,"complete physical process output")
  need(st["log_bytes"][k]["seen"]==st["log_bytes"][k]["stored"]==len(data)and st["log_synced"][k]is True and st["log_truncated"][k]is False and st["log_errors"][k]is None,"full durable output")
 need(out["stderr"]["size"]==0,"original empty stderr")
 return out["stdout"]["text"]
def binding(contract):
 need(contract["source_sha256"]==SOURCE and type(contract["functions"])is int and contract["functions"]==1317 and contract["native_sha256"]==ELF and contract["build_sha256"]==BUILD_REPORT,"exact new query candidate and actual image")
 need(contract["source_cases"]==4717 and contract["query_calls"]==18868 and contract["reference_parts"]==[4262,455]and contract["parent_native_qualification_transferred"]is False,"complete original and supplemental independent denominators")
 need(contract["original_session_timeout_seconds"]==120 and contract["outer_actual_timeout_seconds"]==7200 and contract["pure_replay_native_launch"]is False,"unchanged actual session/pure budgets")
def combined_proof(proof):
 need(proof["source_sha256"]==SOURCE and type(proof["functions"])is int and proof["functions"]==1317 and proof["source_contract_sha256"]=="69c21c550daea48992031e55479f1cb931b426a302b93ec226a253ea35e0503a","exact actual query source proof")
 need(proof["previous_source_sha256"]=="95b74ae1bf719b74bbfd4255ce4801382589382a7d447cf5bac48647d40d9cce"and proof["previous_functions"]==1313 and proof["changed_previous_functions"]==["command"],"entire previous1313 domain")
 need(proof["added_previous_functions"]==["native_tensor_is_set_to_offset","native_tensor_is_set_to","native_tensor_is_set_to_command","is_set_to_previous_command"]and proof["all1312_other_previous_functions_unchanged"]is True and proof["whole_previous_parent_byte_inverse"]is True,"all complete old and added entities")
 need(proof["whole_original_parent_byte_inverse"]is True and proof["whole_typed_parent_byte_inverse"]is True and proof["all_kernel_complete_bytes_preserved"]is True and proof["native_qualification_transferred"]is False and proof["full_upstream_contract_qualified"]is False,"all original source inverse strength and no qualification transfer")
 need(proof["parent_source_sha256"]=="3b747a4575a14809a43025ceafa3b87330a9b60bd93ea316f493af0901cb9d79"and proof["typed_parent_source_sha256"]=="506b40fa93366bbceeb1f6eaa060e923fa18443ea1bf10d2d91b7233d7ac6672"and proof["changed"]==["command","command_argument"],"original1300 and typed1300 domains")
 rows=proof["all_three_independent_candidates_reconstructed"]
 need(len(rows)==3 and [r["opcode"]for r in rows]==[143,144,145]and all(r["exact"]is True for r in rows),"three exact whole memory-format component inverses")
 need([r["sha256"]for r in rows]==["57f7a4258627e27c4f78bcd15e3cc86068da43cace452e430206cfa35b08ec69","a2138b50cf5c30aaf1277fdbf441fc0f94f813518c9d38313f04d737685e8744","3e89578bee678e8558d4cf57bbc2ab732ddded3953047dc5f37eebc54a984625"],"exact independently frozen component identities")
def admission(output,contract_sha):
 contract_raw=read(HERE/"input-contract.json",contract_sha);contract=json.loads(contract_raw);binding(contract)
 need(sha(read(Path(__file__).resolve()))==contract["qualifier_sha256"],"entire native producer and pure reader")
 for p,h in contract["pinned_inputs"].items():read(Path(p),h)
 project=module(S/"project.py","1eb2a4ba3cf9bd12b00b0b62d81024a056dcf3d732981059b11d7a6f6e733a26","is_set_to_native_project")
 read(S/"source-contract.json","69c21c550daea48992031e55479f1cb931b426a302b93ec226a253ea35e0503a")
 source=read(S/"aggregate.hepta",SOURCE);proof=project.verify_source(source,read);combined_proof(proof)
 previous=project.recover_previous(source);parent=project.recover_parent(source);typed=project.recover_typed_parent(source)
 need(sha(previous)==proof["previous_source_sha256"]and sha(parent)==proof["parent_source_sha256"]and sha(typed)==proof["typed_parent_source_sha256"],"whole returned previous/original/typed source bytes")
 ancestor=module(B/"continuation-inputs/derive-retaintrue-math1300-source-v1.py","5def558403a43a50f7dccbf58fc8d961a1788381212089068565a01dcd88b951","query_native_whole_parent")
 ancestry=ancestor.verify_complete_ancestry(parent,read)
 source_report=json.loads(read(S/"report.json","ff0d7e8071a63ea7788ce2c5da7768a3e96754b016da162391701f2207f91528"))
 source_stdout=wrapped_authority(read(S/"actual-authority-raw-v1.json","9e7131c5beabc0a5c726b1f43e77cf5caf8e136303aacaaf61553f07ff079381"),"1a267dcd191-10ced-b52b")
 source_result=json.loads(source_stdout)
 need(all(k in source_report and source_report[k]==v for k,v in source_result.items())and source_result["status"]=="PASS_IS_SET_TO1317_COMPLETE_SOURCE_ONLY"and source_result["source_sha256"]==SOURCE and source_result["functions"]==1317 and source_result["native_executed"]is False,"complete actual source authority and exact report projection")
 need(source_report["whole_original1300_inverse"]is True and source_report["whole_previous_parent_inverse"]is True and source_report["whole_typed1300_inverse"]is True and source_report["all1312_other_previous_functions_unchanged"]is True,"all actual source inverse fields")
 cold_report=json.loads(read(COLD/"report.json","0a77a896fd41967580af65c2942c83f3e5270cfaa33ed23b7ad94c879492c777"))
 cold_stdout=wrapped_authority(read(COLD/"actual-authority-raw-v1.json","e8d9abd6e78777c6c0de0adde6d561279fabe5cc125bb9bf7e12772862e21e73"),"1a267e30b09-10ced-b554")
 need(json.loads(cold_stdout.splitlines()[-1])==cold_report,"entire actual own cold report")
 need(cold_report["source_sha256"]==SOURCE and cold_report["functions"]==1317 and cold_report["units"]==26 and cold_report["build_report_sha256"]==BUILD_REPORT and cold_report["native_sha256"]==ELF and cold_report["whole_previous1313_byte_inverse"]is True and cold_report["whole_original_parent_admission"]is True and cold_report["all_actual_compiler_linker_processes_passed"]is True and cold_report["runtime_executed"]is False and cold_report["objects_reused"]is False,"actual independent1317 cold only")
 build=module(PARENT/"build.py","66bc827b9c3450e32f8a7fa6ce3bfbd64d2dd1c4f63ac0c8ef22f5c004f4c07a","query_native_original_builder")
 manifest=json.loads(read(COLD/"partition/manifest.json"));_,_,summary=build.check_sources(manifest,COLD/"partition",read)
 need(summary["source_sha256"]==SOURCE and summary["functions"]==1317 and summary["units_planned"]==26,"all complete physical partitions")
 b=json.loads(read(COLD/"cold/build.json",BUILD_REPORT))
 need(b["status"]=="PASS_NATIVE_BUILD_ONLY"and b["source_sha256"]==SOURCE and b["functions"]==1317 and len(b["units"])==26 and b["native_sha256"]==ELF and not b["objects_reused"]and not b["runtime_qualified"]and not b["result_executable_executed"],"actual own cold identity")
 need(b["compiler_sha256"]==build.COMPILER and b["linker_sha256"]==build.LINKER and b["stack_inspector_sha256"]==build.INSPECTOR and b["limits"]==build.LIMITS,"all original compiler/linker/stack/budgets")
 need(len(b["processes"])==27 and all(x["started"]is True and x["exit_code"]==0 and x["stdout_EOF"]is True and x["stderr_EOF"]is True and x["stderr_bytes"]==0 for x in b["processes"]),"every actual own compiler/linker process completed")
 need(len(read(COLD/"cold/heptatorch",ELF))==b["native_bytes"],"entire actual image")
 for row in b["units"]:need(len(read(COLD/"cold"/(row["name"]+".o"),row["object_sha256"]))==row["object_bytes"],"every full physical cold object")
 rows=[]
 for number,part in enumerate(contract["references"]):
  refdir=Path(part["directory"]);stdout=wrapped_authority(read(refdir/"actual-authority-raw-v1.json",part["authority_sha256"]),part["job_id"])
  ref=json.loads(read(refdir/"report.json",part["report_sha256"]));need(json.loads(stdout.splitlines()[-1])==ref,"complete independent fixed reference authority")
  cr=read(Path(part["cases_module"]).parent/"reference-contract.json",part["contract_sha256"]);contract_ref=json.loads(cr)
  for rel,h in contract_ref["local_inputs"].items():read(Path(part["cases_module"]).parent/rel,h)
  case_module=module(Path(part["cases_module"]),part["cases_module_sha256"],"is_set_to_fixed_cases_"+str(number))
  selected=[json.loads(x)for x in read(refdir/"observations.jsonl",part["observations_sha256"]).splitlines()]
  need(len(selected)==part["cases"]and [r["spec"]for r in selected]==case_module.rows()and case_module.digest(case_module.rows())==contract_ref["cases_sha256"],"all independent complete fixed pair rows")
  need(ref["counts"]==dict(success=part["cases"],rejected=0,query_calls=4*part["cases"])and ref["custody"]["installed_before_members"]==ref["custody"]["installed_after_members"]==12567 and len(ref["custody"]["original_eleven_checks"])==11 and all(v is True for v in ref["custody"]["original_eleven_checks"].values()),"all actual original provenance and wheel members")
  rows.extend(selected)
 need(len(rows)==4717 and [r["spec"]["index"]for r in rows]==list(range(4717)),"complete nonoverlapping4717 corpus")
 q=module(T/"empty_saved_view_lifetime/qualify.py","9f5996a4020a146b441ecdc4340f3c9b88ffca2bb3abca42f421cfed359496e7","query_native_frozen_helpers");ctx=q.helpers()
 half=sys.modules["half_logical.native"];read(Path(half.__file__),"9c2cd19a5bb04eaa037f5905a52bce2dcc31042101f72d07e71205745160a14f")
 metadata=module(T/"integrated_activation1083_metadata_v2/metadata_gate.py","88cefa285e56e20aae594888e6eba33ab0543939a3394e20e8f4f00bd6b000ac","query_metadata_whole_owner")
 for p,raw in q.witness.source_inventory([q,half,metadata,*ctx["modules"],*list(sys.modules.values())]).items():need(read(p,sha(raw))==raw,"all complete frozen modules")
 dump(output/"admission.json",dict(source_sha256=SOURCE,native_sha256=ELF,build_sha256=BUILD_REPORT,source_inverse=proof,parent_ancestry_stages=ancestry["stages"],functions=1317,units=26,actual_independent_single_cold=True,two_cold_claimed=False,all_independent_reference_rows=4717,query_calls=18868,reference_parts=[4262,455],contract_sha256=contract_sha,original_session_timeout_seconds=120,parent_native_qualification_transferred=False))
 return rows,ctx,half,metadata
class API:
 def __init__(self,physical,ctx,metadata):
  self.physical=physical;self.ctx=ctx;self.w=ctx["wire"];self.same=metadata.same_owner_contents;self.phase="initialize";self.events=[];self.last=None
 def owner(self):return self.physical.owner()
 @property
 def frames(self):return self.physical.at if self.physical.replay else self.physical.s.frames
 def exchange(self,request):
  before=self.owner();response=self.physical.exchange(request);after=self.owner()
  row=dict(frame=self.frames,phase=self.phase,request_bytes=len(request),request_sha256=sha(request),response_bytes=len(response),response_sha256=sha(response),
   before=dict(pointer=before["pointer"],length=before["length"],live=before["live"],sha256=sha(before["bytes"])),
   after=dict(pointer=after["pointer"],length=after["length"],live=after["live"],sha256=sha(after["bytes"])))
  self.events.append(row);self.last=(before,after,response);return response
 def run(self,commands):
  status,records=self.w.parse(self.exchange(self.w.packet(commands)))
  need(status==0 and len(records)==len(commands)and [r["opcode"]for r in records]==[c[0]for c in commands],("actual native success",self.phase,status,commands))
  return records
 def one(self,*cmd):return self.run([cmd])[0]
 def error(self,commands,status):
  actual,records=self.w.parse(self.exchange(self.w.packet(commands)));before,after,_=self.last
  need(actual==status and not records and before==after,("complete Owner rollback error",self.phase,actual,status))
  return dict(status=actual,frame=self.frames,whole_owner_rollback=True)
 def query(self,left,right,expected,label):
  self.phase=label;response=self.exchange(self.w.packet([(146,left,right)]));before,after,_=self.last
  status,records=self.w.parse(response)
  need(expected["status"]=="SUCCESS"and type(expected["value"])is bool and status==0 and len(records)==1,("dualTensor query success",label,status))
  need(records[0]==dict(opcode=146,value=int(expected["value"]),payload=b""),("exact independent query bool",label,records,expected))
  need(response==b"HTORSP03"+struct.pack("<3Q",3,1,0)+struct.pack("<4Q",146,0,int(expected["value"]),0),"complete physical query response")
  need(self.same(before,after),"entire physical Owner bytes/length/live unchanged by query")
  return dict(status=status,value=records[0]["value"],frame=self.frames,full_owner_unchanged=True,owner_sha256=sha(before["bytes"]),owner_bytes=len(before["bytes"]),before_pointer=before["pointer"],after_pointer=after["pointer"],transport_pointer_identity_required=False)
 def finish(self):
  result=self.physical.finish();need(result["frames"]==len(self.events),"every exchange captures complete before/after Owners")
  return dict(physical=result,events=self.events)
def initialize(n,ctx):
 return ctx["count"].initialize(ctx["prod"],ctx["wire"],n,ctx["Memory"],ctx["life"])
def final_counts(n,ctx,baseline):
 need(n.one(53)["value"]==1,"complete public Owner audit")
 end=ctx["life"].counts(n.owner(),ctx["Memory"]);ctx["life"].assert_results(baseline,end,0)
 return end
def physical_node(memory,handle):
 row=memory.row(1,handle);index=row[6]
 need(0<index<memory.q(8),"live public descriptor index")
 page=memory.q(4096+(index>>8)*8);need(page>>63==1,"real relative descriptor page")
 at=memory.start+(page&((1<<63)-1))+(index&255)*672
 need(0<=at<=len(memory.raw)-672,"whole84-word descriptor extent")
 node=struct.unpack_from("<84Q",memory.raw,at);held=node[25]
 count=1 if held==1 else (held&0xffffffff)if held>>32==1 and(held&0xffffffff)>=2 else 0
 need(node[24]==handle and count>0 and node[30]==1 and node[38]>0,"whole original public ownership including existing multiple-reference encoding")
 return node
def decode_tensor(memory,handle):
 node=physical_node(memory,handle);dtype=node[72];width={0:4,1:1,2:8,4:8,5:2,6:2}[dtype];rank=node[0]
 need(rank<=4,"fixed public rank domain")
 shape=list(node[12:12+rank]);strides=list(node[16:16+rank]);storage=memory.row(2,node[27]);version=memory.row(3,node[28])
 need(storage[5]>0 and storage[7]==0,"whole live Storage owner")
 start=memory.start+storage[2];end=start+storage[3];need(memory.start<=start<=end<=len(memory.raw),"complete Storage payload extent")
 physical=memory.raw[start:end];raw_offset=node[29]
 offset=(raw_offset&((1<<63)-1))if dtype==4 and raw_offset>>63 else raw_offset//width
 need((dtype==4 and raw_offset>>63)or raw_offset%width==0,"aligned real byte offset or actualF64 logical tag")
 logical=b"".join(physical[(offset+sum(i*s for i,s in zip(ix,strides)))*width:(offset+sum(i*s for i,s in zip(ix,strides)))*width+width]for ix in itertools.product(*(range(n)for n in shape)))
 need(len(logical)==node[1]*width,"complete logical Tensor words")
 observed=dict(shape=shape,strides=strides,numel=node[1],storage_offset=offset,storage_byte_offset=offset*width,storage_bytes=storage[3],version=version[2],dtype="torch."+{0:"float32",1:"bool",2:"int64",4:"float64",5:"float16",6:"bfloat16"}[dtype],
  requires_grad=node[4],is_leaf=node[5]==0,is_view=bool(node[51]),base_is_none=node[83]==0,physical_hex=physical.hex(),logical_hex=logical.hex(),gradient_is_none=node[45]==0)
 return observed,node
def capture_pair(n,ctx,left,right,owner=None,public_checks=False):
 if public_checks:
  for handle in (left,right):
   meta=ctx["prod"].meta(ctx["wire"],n,handle);drecord=n.one(96,handle,0)
   dtype,width,incarnation,leaf=struct.unpack("<4Q",drecord["payload"])
   memory=ctx["Memory"](n.owner()["bytes"]);snap,node=decode_tensor(memory,handle)
   need(meta["rank"]==len(snap["shape"])and meta["shape"][:meta["rank"]]==snap["shape"]and meta["strides"][:meta["rank"]]==snap["strides"]and meta["storage_offset"]==node[29]and meta["storage_id"]==node[27]and meta["version_id"]==node[28]and meta["storage_bytes"]==snap["storage_bytes"]and meta["version"]==snap["version"]and meta["requires_grad"]==snap["requires_grad"],"entire public metadata cross-check against actual Owner")
   need(dtype==node[72]and width=={0:4,1:1,2:8,4:8,5:2,6:2}[dtype]and incarnation==node[40]and leaf==int(snap["is_leaf"]),"whole public dtype/leaf cross-check")
   record=n.one(98,handle,0,snap["numel"]);need(record["value"]==snap["numel"]and record["payload"]==bytes.fromhex(snap["logical_hex"]),"whole public logical data cross-check")
 if owner is None:owner=n.owner()
 memory=ctx["Memory"](owner["bytes"]);a,an=decode_tensor(memory,left);b,bn=decode_tensor(memory,right)
 return dict(left=a,right=b,same_tensor=left==right,same_storage=an[27]==bn[27],same_gradient_tensor=an[45]==bn[45])
def create_pair(n,ctx,spec):
 held=[];p=ctx["prod"];w=ctx["wire"]
 def hold(h):need(type(h)is int and h!=0,"real owned fixture Tensor");held.append(h);return h
 def create(dt,width,rawhex):
  raw=bytes.fromhex(rawhex);return hold(p.create(w,n,dt,[len(raw)//width],raw,0))
 def view(parent,shape,strides,offset):return hold(n.run([ctx["old"].view_packet(w,parent,shape,strides,offset)])[0]["value"])
 def detach(v):
  result=hold(n.one(19,v)["value"]);need(result!=v,"real out-of-place detach")
  return result
 root=create(spec["dtype"],spec["width"],spec["physical_hex"]);x=view(root,spec["shape"],spec["strides"],spec["offset"])
 if not spec["base_as_view"]:
  old=x;x=detach(x);n.one(41,old);held.remove(old)
  if spec["requires_grad"]:need(n.one(90,x,1)["value"]==x,"real requires setting on detached leaf")
 role=spec["role"]
 if role=="self":y=x
 elif role=="detach":y=detach(x)
 elif role=="view_same":y=view(root if spec["base_as_view"]else x,spec["shape"],spec["strides"],spec["offset"])
 elif role in ("independent_equal","independent_other_dtype"):
  other=create(spec["other_dtype"],spec["other_width"],spec["other_physical_hex"]);y=view(other,spec["other_shape"],spec["other_strides"],spec["other_offset"])
  if not spec["base_as_view"]:
   old=y;y=detach(y);n.one(41,old);held.remove(old)
   if spec["requires_grad"]and spec["other_dtype"]==0:need(n.one(90,y,1)["value"]==y,"real independent second requires leaf")
 elif role=="clone_preserve":y=hold(n.one(143,x,1)["value"])
 elif role=="contiguous_C":y=hold(n.one(145,x,0)["value"])
 elif role=="contiguous_CL":y=hold(n.one(145,x,2)["value"])
 elif role in ("offset_other","geometry_other"):y=view(root if spec["base_as_view"]else x,spec["other_shape"],spec["other_strides"],spec["other_offset"])
 elif role=="data_alias_fill":
  y=hold(n.one(55,x)["value"]);need(n.one(100,y,0x40000000,1)["value"]==1,"actual data alias fill and independent Version increment")
 else:raise AssertionError("unknown frozen fixture")
 return held,x,y
def run_case(n,ctx,row):
 spec=row["spec"];n.phase="case-%04d/create"%spec["index"];held,x,y=create_pair(n,ctx,spec)
 before=capture_pair(n,ctx,x,y,public_checks=True)
 need(before==row["before"],("entire independent twoTensor fixture fields",spec["index"],before,row["before"]))
 result=[]
 for rep,expected in enumerate(row["observations"]):
  left,right=(x,y)if expected["direction"]=="left-right"else(y,x)
  actual=n.query(left,right,expected,"case-%04d/query-%d"%(spec["index"],rep))
  after=capture_pair(n,ctx,x,y,owner=n.last[1])
  need(after==expected["after"],("all full Owner-derived pair poststate fields",spec["index"],rep,after,expected["after"]))
  actual["snapshot"]=after;result.append(actual)
 # Independent public metadata/typed/logical readback remains exact after every query batch.
 need(capture_pair(n,ctx,x,y,public_checks=True)==before,"all public pair fields unchanged at complete-query boundary")
 n.phase="case-%04d/release"%spec["index"]
 for handle in reversed(held):n.one(41,handle)
 return dict(index=spec["index"],status=row["status"],role=spec["role"],before=before,queries=result)
def run_controls(n,ctx,rows):
 controls=[];queries=[];p=ctx["prod"];w=ctx["wire"];n.phase="controls/initialize"
 truth=next(r for r in rows if r["spec"]["family"]=="matrix-F"and r["spec"]["dtype"]==0 and r["spec"]["role"]=="self")["observations"][0]
 falsehood=next(r for r in rows if r["spec"]["family"]=="matrix-F"and r["spec"]["dtype"]==0 and r["spec"]["role"]=="independent_equal")["observations"][0]
 need(truth["value"]is True and falsehood["value"]is False,"independent actual query control anchors")
 generator=n.one(60,1729)["value"];rng=n.one(63,generator)["payload"];need(len(rng)==5056,"whole generator state")
 root=p.create(w,n,0,[12],struct.pack("<12f",*([1.0]*12)),0)
 view=n.run([ctx["old"].view_packet(w,root,[2,3],[1,2],2)])[0]["value"];alias=n.one(19,view)["value"];copy=n.one(143,view,1)["value"]
 initial=capture_pair(n,ctx,view,alias,public_checks=True)
 for a,b,expect,label in ((view,alias,truth,"same-storage"),(alias,view,truth,"symmetric"),(view,copy,falsehood,"copy"),(view,view,truth,"self")):
  queries.append(n.query(a,b,expect,"controls/"+label))
 for position in range(3,8):
  for word in (1,1<<63,MASK):
   command=[146,view,alias,0,0,0,0,0];command[position]=word;n.phase="controls/reserved-%d-%d"%(position,word);controls.append(n.error([command],7))
 stale=p.create(w,n,0,[1],struct.pack("<f",1.0),0);n.one(41,stale)
 for invalid in (0,1,stale,view^(1<<32),w.reference(1),w.reference(16383),generator,MASK):
  for slot in (1,2):
   command=[146,view,alias,1,0,0,0,0];command[slot]=invalid;n.phase="controls/invalid-handle-priority";controls.append(n.error([command],1))
 n.phase="controls/FE-valid-reference"
 result=n.run([(143,view,1),(146,w.reference(1),w.reference(1))]);temp=result[0]["value"]
 need(result[1]==dict(opcode=146,value=1,payload=b""),"real prefix reference resolves owned Tensor")
 n.one(41,temp)
 n.phase="controls/FE-clone-query-invalid";controls.append(n.error([(143,view,1),(146,w.reference(1),view),(146,w.reference(1),view,1)],7))
 n.phase="controls/FE-fill-query-invalid";controls.append(n.error([(100,root,0x40000000,1),(146,view,alias),(146,view,alias,1)],7))
 need(capture_pair(n,ctx,view,alias,public_checks=True)==initial,"all Tensor/Storage/Version fields unchanged by failed packets")
 n.run([(41,copy),(41,alias),(41,view),(41,root)])
 n.phase="controls/released-query";controls.append(n.error([(146,view,view)],1))
 n.phase="controls/retained-view"
 root=p.create(w,n,0,[12],struct.pack("<12f",*([1.0]*12)),1);view=n.run([ctx["old"].view_packet(w,root,[2,3],[1,2],2)])[0]["value"]
 need(n.one(93,view)["value"]==1 and n.one(94,view)["value"]==1,"real retained intermediate")
 target=n.one(3,6,view)["value"];seed=p.create(w,n,0,[2,3],struct.pack("<6f",*([1.0]*6)),0)
 queries.append(n.query(view,view,truth,"controls/retained-before-backward"))
 need(n.one(29,target,seed)["value"]==1 and n.one(59,view)["value"]==1,"actual retained .grad created")
 gradient=n.one(91,view)["value"];need(gradient!=0,"owned public retained gradient")
 saved=capture_pair(n,ctx,view,gradient,public_checks=True)
 queries.append(n.query(view,view,truth,"controls/retained-after-backward"))
 need(capture_pair(n,ctx,view,gradient)==saved,"retained public .grad contents/identity remain unchanged")
 n.phase="controls/stale-history";n.one(100,root,0x40000000,1)
 stale_before=capture_pair(n,ctx,view,gradient,public_checks=True)
 queries.append(n.query(view,view,truth,"controls/stale-query-no-refresh"))
 need(capture_pair(n,ctx,view,gradient)==stale_before,"query does not refresh stale view history or erase retained .grad")
 n.run([(41,gradient),(41,seed),(41,target),(41,view),(41,root)])
 n.phase="controls/generator-after";need(n.one(63,generator)["payload"]==rng,"all5056 generator bytes unchanged");n.one(66,generator)
 return dict(packet_refusals=controls,extra_queries=queries,retained_gradient_checked=True,stale_view_no_history_refresh=True,complete_5056_generator_unchanged=True,reference_controls_transferred=False)
def run_worker(mode,record,output,label,rows,ctx,half,metadata,controls=False):
 actual_dir=record/"children"/label
 physical=half.Live(COLD/"cold/heptatorch",ctx["wire"],actual_dir,read)if mode=="actual"else half.Replay(COLD/"cold/heptatorch",ctx["wire"],actual_dir,read)
 n=API(physical,ctx,metadata);completed=[];finished=None;failed=None
 try:
  baseline=initialize(n,ctx)
  if controls:completed=run_controls(n,ctx,rows)
  else:
   for row in rows:completed.append(run_case(n,ctx,row))
  end=final_counts(n,ctx,baseline)
 except BaseException:
  failed=dict(label=label,phase=n.phase,frames=n.frames,completed=len(completed)if isinstance(completed,list)else None,traceback=traceback.format_exc())
  raise
 finally:
  try:finished=n.finish()
  finally:
   if failed is not None:dump(output/"failures"/(label+".json"),dict(failed,finish=finished,events=n.events))
 result=dict(label=label,cases=completed,baseline=baseline,terminal=end,finish=finished)
 raw=enc(result)
 if mode=="actual":
  with(actual_dir/"result.json").open("xb")as f:f.write(raw)
 else:
  need(raw==read(actual_dir/"result.json"),"entire actual worker result/Owner/frames/counters replayed identically")
 with(output/"worker-results"/(label+".json")).open("xb")as f:f.write(raw)
 return dict(label=label,cases=len(rows)if not controls else 0,frames=finished["physical"]["frames"],owner_reads=finished["physical"]["owner_reads"],mapping_reads=finished["physical"]["mapping_reads"],result_sha256=sha(raw),
  original_queries=4*len(rows)if not controls else 0,extra_queries=len(completed["extra_queries"])if controls else 0,packet_refusals=len(completed["packet_refusals"])if controls else 0)
def main(a):
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,12),"fixed isolated CPython3.12")
 O=a.output;O.mkdir(parents=True,exist_ok=False);(O/"worker-results").mkdir();started=time.monotonic()
 record=O if a.mode=="actual"else a.record
 need(record is not None and(record!=O or a.mode=="actual"),"separate pure output")
 rows,ctx,half,metadata=admission(O,a.contract_sha256)
 if a.mode=="replay":
  parent=json.loads(read(record/"report.json"));need(parent["status"]=="PASS_ALL_IS_SET_TO1317_NATIVE_QUERY_CASES_AND_CONTROLS"and parent["source_sha256"]==SOURCE and parent["native_sha256"]==ELF,"complete original actual producer")
  terminal(record,a.actual_terminal_sha256,a.actual_output_sha256,a.actual_job_id)
  manifest=json.loads(read(record/"complete-physical-files.json",parent["complete_physical_files_sha256"]));wanted=set()
  for row in manifest:
   rel=Path(row["path"]);need(not rel.is_absolute()and".."not in rel.parts and str(rel)==row["path"]and row["path"]not in wanted,"complete normalized unique original paths")
   wanted.add(row["path"]);path=record/rel
   need(len(read(path,row["sha256"]))==row["bytes"]and stat.S_IMODE(path.stat().st_mode)==row["mode"],"all original physical bytes/modes")
  actual={str(p.relative_to(record))for p in(record/"children").rglob("*")if p.is_file()};need(actual==wanted,"no missing/extra original physical files")
 results=[];number=0
 for begin in range(0,len(rows),256):
  selected=rows[begin:begin+256];need(1<=len(selected)<=256,"bounded original120-second session batch")
  results.append(run_worker(a.mode,record,O,"main-%02d"%number,selected,ctx,half,metadata));number+=1
  print(json.dumps(dict(stage=a.mode+"-fixed-is-set-to",completed=begin+len(selected),queries=4*(begin+len(selected)))),flush=True)
 results.append(run_worker(a.mode,record,O,"controls",rows,ctx,half,metadata,True))
 execution=dict(children=results,cases=sum(x["cases"]for x in results),original_queries=sum(x["original_queries"]for x in results),extra_queries=sum(x["extra_queries"]for x in results),packet_refusals=sum(x["packet_refusals"]for x in results),
  frames=sum(x["frames"]for x in results),owner_reads=sum(x["owner_reads"]for x in results),mapping_reads=sum(x["mapping_reads"]for x in results))
 need(execution["cases"]==4717 and execution["original_queries"]==18868 and len(results)==20,"all4717 actual fixed cases,18868 queries and20 complete children")
 if a.mode=="replay":need(execution==parent["execution"],"every actual worker/counter/result hash exact")
 for path,row in list(WATCH.items()):read(Path(path),row["sha256"])
 dump(O/"input-inventory.json",WATCH)
 if a.mode=="actual":
  files=[]
  for path in sorted((record/"children").rglob("*")):
   if path.is_file():
    raw=read(path);files.append(dict(path=str(path.relative_to(record)),bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(path.stat().st_mode)))
  dump(O/"complete-physical-files.json",files);physical_hash=sha((O/"complete-physical-files.json").read_bytes())
 else:physical_hash=parent["complete_physical_files_sha256"]
 report=dict(status="PASS_ALL_IS_SET_TO1317_NATIVE_QUERY_CASES_AND_CONTROLS"if a.mode=="actual"else"PASS_COMPLETE_IS_SET_TO1317_PURE_READBACK",source_sha256=SOURCE,native_sha256=ELF,build_sha256=BUILD_REPORT,functions=1317,independent_cold_builds=1,contract_sha256=a.contract_sha256,
  execution=execution,reference_success_cases=4717,reference_refusal_cases=0,reference_cases=4717,reference_parts=[4262,455],all_queries_have_full_raw_owner_before_and_after=True,post_query_snapshots_decoded_from_complete_actual_owner=True,all_public_fields_read_before_and_after_query_group=True,
  full_physical_Owner_preserved_for_every_query=True,complete_response_and_full_Owner_bytes_replayed=a.mode=="replay",complete_physical_files_sha256=physical_hash,
  native_executed=a.mode=="actual",Torch_executed=False,all_independent_reference_inputs_and_expectations_unchanged=True,parent_native_qualification_transferred=False,all_inputs_unchanged=True,seconds=time.monotonic()-started)
 dump(O/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":
 parser=argparse.ArgumentParser();parser.add_argument("--mode",choices=["actual","replay"],required=True);parser.add_argument("--output",type=lambda x:Path(x).resolve(),required=True);parser.add_argument("--record",type=lambda x:Path(x).resolve());parser.add_argument("--contract-sha256",required=True)
 for n in ("actual-terminal-sha256","actual-output-sha256","actual-job-id"):parser.add_argument("--"+n)
 a=parser.parse_args()
 try:main(a)
 except BaseException:
  if a.output.exists()and not(a.output/"failure.json").exists():dump(a.output/"failure.json",dict(status="FAIL_NATIVE_QUERY_OR_PURE_READER",mode=a.mode,source_sha256=SOURCE,traceback=traceback.format_exc()))
  raise
