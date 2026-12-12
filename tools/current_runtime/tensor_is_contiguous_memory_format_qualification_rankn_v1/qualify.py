#!/usr/bin/env python3
"""Complete same-source native query observations and pure full-frame/Owner replay."""
from pathlib import Path
import argparse,ast,hashlib,importlib.util,itertools,json,lzma,os,stat,struct,sys,time,traceback
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime"
D=B/"is-contiguous-native-draft-v1";S=B/"tensor-rankn-geometry-draft-v1/source-v2";COLD=B/"tensor-rankn-geometry-draft-v1/native-build-v2"
PARENT=B/"integrated-retaintrue-math1300-draft-v1/source-v1"
Q=T/"tensor_is_contiguous_memory_format";HERE=Path(__file__).resolve().parent
SOURCE="b89a3cc39b88e5575c55b318c643ed599760b25d875026b6c1406918b0e8bc94"
ELF="5817ac86683f533180ee74daccb62ed74a3cd3e5ff51adae099ef57db4a50260"
BUILD_REPORT="3fc2972dfeab616675634434fe9d171e6894509b247e734533357774e24c1d73"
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
 previous_directory=T/"tensor_is_contiguous_memory_format_qualification1317_v1";previous_raw=read(previous_directory/"input-contract.json","179198dad5a0f936c365ab17b6cd7298af6e7376b4f7a74949ba32f2fab19427");previous=json.loads(previous_raw)
 need(contract["schema"]=="heptatorch.is-contiguous.rankn1347.native-query-qualification.v1"and contract["source_sha256"]==SOURCE and type(contract["functions"])is int and contract["functions"]==1347 and contract["native_sha256"]==ELF and contract["build_sha256"]==BUILD_REPORT,"exact independent rankN candidate and actual image")
 need(contract["rankn_previous_qualifier_sha256"]=="ff0b60896402dbbc7a7b5ac9e784348faad4133221364a299c09aa8a6834f279"and contract["rankn_previous_contract_sha256"]=="179198dad5a0f936c365ab17b6cd7298af6e7376b4f7a74949ba32f2fab19427"and contract["rankn_admit_sha256"]=="04352d4173292b78bd8d25681133dc49dd322863fe015e4a68cdacc1969c7e13","whole immediate qualification and strict physical binder")
 need(contract["qualifier_sha256"]==sha(read(Path(__file__).resolve()))and contract["rankn_derivation_sha256"]==sha(read(HERE/"rankn-binding-derivation.json")),"entire new qualifier and whole source inverse")
 need(contract["rankn_candidate"]==json.loads(read(HERE/"rankn-candidate.json",contract["rankn_candidate_sha256"])),"entire independently fixed rankN source/cold identity")
 restored=dict(contract)
 for key in("schema","source_sha256","functions","native_sha256","build_sha256","qualifier_sha256"):restored[key]=previous[key]
 for key in("rankn_previous_qualifier_sha256","rankn_previous_contract_sha256","rankn_admit_sha256","rankn_candidate","rankn_candidate_sha256","rankn_derivation_sha256"):del restored[key]
 need(restored==previous,"all complete original qualification contracts/reference/Owner/budget fields unchanged")
 old=module(previous_directory/"qualify.py","ff0b60896402dbbc7a7b5ac9e784348faad4133221364a299c09aa8a6834f279","rankn144_whole_original_qualification")
 old.binding(restored)
def combined_proof(proof):
 need(proof["source_sha256"]==SOURCE and type(proof["functions"])is int and proof["functions"]==1347 and proof["source_contract_sha256"]=="6e52f621edd06af62893e73c03b4356310fd977492b64c58900fa7e21ec3e0e9","exact new rankN source proof")
 need(proof["previous_source_sha256"]=="f7a9153ac3b0be12eae8c1b540a4ec02581ed69cbba4e7b66ccca32fd6c39a79"and type(proof["previous_functions"])is int and proof["previous_functions"]==1317 and proof["whole_previous_parent_byte_inverse"]is True and proof["all1308_other_previous_functions_unchanged"]is True and proof["native_qualification_transferred"]is False,"entire new rankN-to1317 source inverse")
 previous=module(T/"tensor_is_contiguous_memory_format_qualification1317_v1/qualify.py","ff0b60896402dbbc7a7b5ac9e784348faad4133221364a299c09aa8a6834f279","rankn144_whole_original_proof_predicates")
 previous.combined_proof(proof["complete_previous1317_source_proof"])
def previous_admission(project,source):
 previous_directory=B/"integrated-memory-formats1313-draft-v1/source-v1"
 previous_source_sha="95b74ae1bf719b74bbfd4255ce4801382589382a7d447cf5bac48647d40d9cce"
 previous=project.recover_previous(source)
 need(previous==read(previous_directory/"aggregate.hepta",previous_source_sha),"entire returned immediate1313 parent")
 previous_project=module(previous_directory/"project.py","21d96b98fb8b520114415e0b81504d8b43076aaaecac02fe2af1c6b1f44a42bb","query_native_previous1313_project")
 read(previous_directory/"source-contract.json","4334726dbf4fe585890db6965ac1ff4fe685a3189c9111b4f2f100bdc2abe8a3")
 previous_proof=previous_project.verify_source(previous,read)
 original_reader=module(T/"tensor_is_contiguous_memory_format_qualification1313_v1/qualify.py","7cd0cf3b5286f79286c5fa770ee8daf691c67193f8266dd883aacc7f1526095d","query_native_previous1313_full_reader")
 original_reader.combined_proof(previous_proof)
 original_reader.binding(json.loads(read(T/"tensor_is_contiguous_memory_format_qualification1313_v1/input-contract.json","83ce066e2d93c2799292656c42ed699515bf5cfe9e74b7e8ebb50606ab8d9b66")))
 source_report_raw=read(previous_directory/"report.json","c19d70449d4230af8b46e8c74cacc136daea9f565df4e12254a1c2481b2202d1");source_report=json.loads(source_report_raw)
 source_stdout=wrapped_authority(read(previous_directory/"actual-authority-raw-v1.json","ff76a270622847c7261d453ecb88a47211e2f2178d3b627656bb6bcb615070b3"),"1a267a8a262-10ced-b336")
 source_result=json.loads(source_stdout)
 need(source_result["source_sha256"]==previous_source_sha and source_result["functions"]==1313 and source_result["report_sha256"]==sha(source_report_raw)and source_result["native_executed"]is False,"actual complete combined source construction")
 need(source_report["source_sha256"]==previous_source_sha and source_report["functions"]==1313 and source_report["whole_original1300_byte_inverse"]is True and source_report["whole_typed_parent_byte_inverse"]is True and source_report["all_kernel_complete_bytes_preserved"]is True,"complete combined source report")
 return dict(source_sha256=previous_source_sha,source_report_sha256=sha(source_report_raw),complete_original1313_proof=previous_proof,all_original1313_proof_predicates_executed=True,parent_native_qualification_transferred=False)
def admission(output,contract_sha):
 contract_raw=read(HERE/"input-contract.json",contract_sha);contract=json.loads(contract_raw);binding(contract)
 for p,h in contract["pinned_inputs"].items():read(Path(p),h)
 binder=module(HERE/"rankn_admit.py",contract["rankn_admit_sha256"],"rankn144_strict_all_physical_source_build_admission")
 profile=binder.admit(read,module,output,contract["rankn_candidate"]);combined_proof(profile["source_inverse"])
 need(profile["source_sha256"]==SOURCE and profile["functions"]==1347 and profile["native_sha256"]==ELF and profile["build_sha256"]==BUILD_REPORT and profile["native_path"]==str(COLD/"cold/heptatorch"),"whole same-source current image binding")
 previous=module(T/"tensor_is_contiguous_memory_format_qualification1317_v1/qualify.py",contract["rankn_previous_qualifier_sha256"],"rankn144_all_original_source_reference_predicates")
 previous_output=output/"original1317-source-reference-admission"
 rows,ctx,half,metadata=previous.admission(previous_output,contract["rankn_previous_contract_sha256"])
 previous_evidence=json.loads(read(previous_output/"admission.json"))
 need(previous_evidence["source_inverse"]==profile["source_inverse"]["complete_previous1317_source_proof"]and previous_evidence["parent_native_qualification_transferred"]is False,"every original source/reference predicate executed; no original native result transferred")
 for path,row in previous.WATCH.items():read(Path(path),row["sha256"])
 dump(output/"admission.json",dict(source_sha256=SOURCE,native_sha256=ELF,build_sha256=BUILD_REPORT,functions=1347,units=profile["partition_summary"]["units_planned"],source_inverse=profile["source_inverse"],complete_actual_physical_admission=profile,complete_original1317_source_reference_admission=previous_evidence,contract_sha256=contract_sha,original_session_timeout_seconds=120,all_original_reference_rows=2730,query_calls=5460,actual_independent_single_cold=True,two_cold_claimed=False,parent_native_qualification_transferred=False))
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
 def query(self,handle,fmt,expected,label):
  self.phase=label;response=self.exchange(self.w.packet([(144,handle,fmt)]));before,after,_=self.last
  status,records=self.w.parse(response)
  if expected["status"]=="SUCCESS":
   need(status==0 and len(records)==1 and type(expected["value"])is bool,("query success",label,status))
   need(records[0]==dict(opcode=144,value=int(expected["value"]),payload=b""),("exact actual query bool",label,records,expected))
   wanted=b"HTORSP03"+struct.pack("<3Q",3,1,0)+struct.pack("<4Q",144,0,int(expected["value"]),0)
   need(response==wanted,"entire physical success response")
   need(self.same(before,after),"all physical Owner bytes/length/live unchanged by successful query")
  else:
   need(fmt==4 and expected["error_type"]=="TypeError"and status==7 and records==[],"exact explicit None refusal")
   need(response==b"HTORSP03"+struct.pack("<3Q",3,0,7)and before==after,"entire refusal response and full physical Owner rollback")
  return dict(status=status,value=records[0]["value"]if records else None,frame=self.frames,full_owner_unchanged=True,owner_sha256=sha(before["bytes"]),
    owner_bytes=len(before["bytes"]),before_pointer=before["pointer"],after_pointer=after["pointer"],transport_pointer_identity_required=(status!=0))
 def finish(self):
  result=self.physical.finish();need(result["frames"]==len(self.events),"every exchange captures complete before/after Owners")
  return dict(physical=result,events=self.events)
def initialize(n,ctx):
 return ctx["count"].initialize(ctx["prod"],ctx["wire"],n,ctx["Memory"],ctx["life"])
def final_counts(n,ctx,baseline):
 need(n.one(53)["value"]==1,"complete public Owner audit")
 end=ctx["life"].counts(n.owner(),ctx["Memory"]);ctx["life"].assert_results(baseline,end,0)
 return end
def capture_tensor(n,ctx,handle):
 meta=ctx["prod"].meta(ctx["wire"],n,handle)
 dtype,width,incarnation,leaf=struct.unpack("<4Q",n.one(96,handle,0)["payload"])
 physical,node=ctx["prod"].physical(n,ctx["Memory"],handle,meta);rank=meta["rank"]
 shape=meta["shape"][:rank];strides=meta["strides"][:rank]
 need(dtype==node[72]and width=={0:4,1:1,2:8,4:8,5:2,6:2}[dtype]and incarnation==node[40]and leaf==int(node[5]==0),"actual full public dtype/leaf agrees with owned descriptor")
 logical=b"".join(physical[meta["storage_offset"]+sum(i*s for i,s in zip(ix,strides))*width:meta["storage_offset"]+sum(i*s for i,s in zip(ix,strides))*width+width]for ix in itertools.product(*(range(x)for x in shape)))
 data=n.one(98,handle,0,meta["numel"]);need(data["value"]==meta["numel"]and data["payload"]==logical,"actual public logical bytes match complete owned Storage")
 observed=dict(shape=shape,strides=strides,numel=meta["numel"],storage_offset=meta["storage_offset"],storage_bytes=meta["storage_bytes"],version=meta["version"],dtype="torch."+{0:"float32",1:"bool",2:"int64",4:"float64",5:"float16",6:"bfloat16"}[dtype],
  requires_grad=meta["requires_grad"],is_leaf=bool(leaf),is_view=bool(node[51]),base_is_none=node[83]==0,physical_hex=physical.hex(),logical_hex=logical.hex(),gradient_is_none=node[45]==0)
 return observed
def create_input(n,ctx,spec):
 raw=bytes.fromhex(spec["physical_hex"]);root=ctx["prod"].create(ctx["wire"],n,spec["dtype"],[len(raw)//spec["width"]],raw,0)
 view=n.run([ctx["old"].view_packet(ctx["wire"],root,spec["shape"],spec["strides"],spec["offset"])])[0]["value"]
 value=n.one(19,view)["value"];need(value not in(0,root,view),"real public out-of-place detach returns independent Tensor")
 n.one(41,view)
 if spec["requires_grad"]:need(n.one(90,value,1)["value"]==value,"explicit independent non-C leaf requires setting")
 return root,value
def run_case(n,ctx,row):
 spec=row["spec"];n.phase="case-%04d/create"%spec["index"];root,value=create_input(n,ctx,spec)
 before=capture_tensor(n,ctx,value)
 need(before==row["before"],("complete fixed input metadata/logical/physical/grad fields",spec["index"],before,row["before"]))
 results=[]
 for rep,expected in enumerate(row["observations"]):
  actual=n.query(value,spec["wire_format"],expected,"case-%04d/query-%d"%(spec["index"],rep))
  after=capture_tensor(n,ctx,value)
  need(after==expected["after"]and expected["same_gradient_tensor"]is True and expected["same_storage"]is True,"whole fixed post-query state")
  actual["snapshot"]=after;results.append(actual)
 n.phase="case-%04d/release"%spec["index"];n.run([(41,value),(41,root)])
 return dict(index=spec["index"],status=row["status"],before=before,queries=results)
def expected_geometry(rows,family,fmt):
 row=next(r for r in rows if r["spec"]["dtype"]==0 and r["spec"]["family"]==family and r["spec"]["memory_format"]==fmt)
 return row["observations"][0]
def control_query(n,rows,handle,family,label):
 result=[]
 for fmt in (0,1,2,3,4):
  expected=expected_geometry(rows,family,"none"if fmt==4 else fmt)
  result.append(n.query(handle,fmt,expected,label+"/format-%d"%fmt))
 return result
def run_controls(n,ctx,rows):
 controls=[];queries=[];p=ctx["prod"];w=ctx["wire"];n.phase="controls/initialize"
 generator=n.one(60,1729)["value"];rng=n.one(63,generator)["payload"];need(len(rng)==5056,"complete actual generator state")
 root=p.create(w,n,0,[12],struct.pack("<12f",*([1.0]*12)),0)
 value=n.run([ctx["old"].view_packet(w,root,[2,3],[1,2],2)])[0]["value"]
 initial=capture_tensor(n,ctx,value)
 queries.extend(control_query(n,rows,value,"matrix-F","controls/valid-nonC"))
 for fmt in (4,5,6,7,255,1<<32,MASK):
  n.phase="controls/invalid-format-%d"%fmt;controls.append(n.error([(144,value,fmt)],7))
 for pos in range(3,8):
  for word in (1,1<<63):
   cmd=[144,value,0,0,0,0,0,0];cmd[pos]=word;n.phase="controls/reserved-%d-%d"%(pos,word);controls.append(n.error([cmd],7))
 stale=p.create(w,n,0,[1],struct.pack("<f",1.0),0);n.one(41,stale)
 for handle in (0,1,stale,value^(1<<32),w.reference(1),w.reference(16383)):
  for fmt in (0,4):
   n.phase="controls/handle-priority";controls.append(n.error([(144,handle,fmt,1,0,0,0,0)],1))
 n.phase="controls/FE-allocation-and-query"
 response=n.run([(3,6,value),(144,w.reference(1),0)])
 temp=response[0]["value"];need(response[1]==dict(opcode=144,value=0,payload=b""),"fixed F-preserving Neg prefix queries the actual F geometry")
 n.one(41,temp)
 n.phase="controls/FE-allocation-query-invalid"
 controls.append(n.error([(3,6,value),(144,w.reference(1),0),(144,w.reference(1),4)],7))
 n.phase="controls/FE-mutation-query-invalid"
 controls.append(n.error([(95,root,0x3f800000),(144,value,2),(144,value,4)],7))
 need(capture_tensor(n,ctx,value)==initial,"full input Storage/Version and geometry after all invalid packets")
 n.run([(41,value),(41,root)])
 n.phase="controls/released-query";controls.append(n.error([(144,value,0)],1))
 n.phase="controls/retained-view-create"
 root=p.create(w,n,0,[12],struct.pack("<12f",*([1.0]*12)),1)
 view=n.run([ctx["old"].view_packet(w,root,[2,3],[1,2],2)])[0]["value"]
 need(n.one(93,view)["value"]==1 and n.one(94,view)["value"]==1,"real retained intermediate view")
 target=n.one(3,6,view)["value"];seed=p.create(w,n,0,[2,3],struct.pack("<6f",*([1.0]*6)),0)
 queries.extend(control_query(n,rows,view,"matrix-F","controls/retained-before-backward"))
 need(n.one(29,target,seed)["value"]==1,"actual backward creates retained .grad")
 need(n.one(59,view)["value"]==1,"actual retained gradient exists")
 gradient=n.one(91,view)["value"];need(gradient!=0,"real separately held public gradient")
 saved_gradient=capture_tensor(n,ctx,gradient)
 queries.extend(control_query(n,rows,view,"matrix-F","controls/retained-after-backward"))
 need(capture_tensor(n,ctx,gradient)==saved_gradient,"public retained gradient object contents unchanged")
 n.phase="controls/stale-shared-version";n.one(95,root,0x3f800000)
 queries.extend(control_query(n,rows,view,"matrix-F","controls/stale-view-query-no-history-refresh"))
 need(capture_tensor(n,ctx,gradient)==saved_gradient,"old retained public gradient preserved across stale-view query")
 n.run([(41,gradient),(41,seed),(41,target),(41,view),(41,root)])
 n.phase="controls/generator-after";need(n.one(63,generator)["payload"]==rng,"all5056 generator bytes unchanged")
 n.one(66,generator)
 return dict(packet_refusals=controls,extra_queries=queries,retained_history_scope="Native full Owner zero-effect controls; original2730 Torch corpus is unchanged.",retained_gradient_checked=True,stale_view_no_history_refresh=True,complete_5056_generator_unchanged=True)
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
  original_queries=2*len(rows)if not controls else 0,extra_queries=len(completed["extra_queries"])if controls else 0,packet_refusals=len(completed["packet_refusals"])if controls else 0)
def main(a):
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,12),"fixed isolated CPython3.12")
 O=a.output;O.mkdir(parents=True,exist_ok=False);(O/"worker-results").mkdir();started=time.monotonic()
 record=O if a.mode=="actual"else a.record
 need(record is not None and(record!=O or a.mode=="actual"),"separate pure output")
 rows,ctx,half,metadata=admission(O,a.contract_sha256)
 if a.mode=="replay":
  parent=json.loads(read(record/"report.json"));need(parent["status"]=="PASS_ALL_IS_CONTIGUOUS_RANKN1347_NATIVE_QUERY_CASES_AND_CONTROLS"and parent["source_sha256"]==SOURCE and parent["native_sha256"]==ELF,"complete original actual producer")
  terminal(record,a.actual_terminal_sha256,a.actual_output_sha256,a.actual_job_id)
  manifest=json.loads(read(record/"complete-physical-files.json",parent["complete_physical_files_sha256"]))
  wanted=set()
  for row in manifest:
   rel=Path(row["path"]);need(not rel.is_absolute()and ".."not in rel.parts and str(rel)==row["path"]and row["path"]not in wanted,"complete normalized unique original physical paths")
   wanted.add(row["path"]);path=record/rel
   need(len(read(path,row["sha256"]))==row["bytes"]and stat.S_IMODE(path.stat().st_mode)==row["mode"],"all original physical bytes and modes")
  actual={str(p.relative_to(record))for p in (record/"children").rglob("*")if p.is_file()}
  need(actual==wanted,"no missing or extra original physical files")
 results=[]
 for number in range(7):
  selected=rows[number*390:(number+1)*390];need(len(selected)==390,"all fixed2730 cases in seven complete children")
  results.append(run_worker(a.mode,record,O,"main-%02d"%number,selected,ctx,half,metadata))
  print(json.dumps(dict(stage=a.mode+"-fixed-query",completed=(number+1)*390,queries=(number+1)*780)),flush=True)
 results.append(run_worker(a.mode,record,O,"controls",rows,ctx,half,metadata,True))
 execution=dict(children=results,cases=sum(x["cases"]for x in results),original_queries=sum(x["original_queries"]for x in results),extra_queries=sum(x["extra_queries"]for x in results),packet_refusals=sum(x["packet_refusals"]for x in results),
  frames=sum(x["frames"]for x in results),owner_reads=sum(x["owner_reads"]for x in results),mapping_reads=sum(x["mapping_reads"]for x in results))
 need(execution["cases"]==2730 and execution["original_queries"]==5460 and len(results)==8,"entire fixed corpus and all eight native children")
 if a.mode=="replay":need(execution==parent["execution"],"every actual counter/worker/result hash exact")
 for path,row in list(WATCH.items()):read(Path(path),row["sha256"])
 dump(O/"input-inventory.json",WATCH)
 if a.mode=="actual":
  files=[]
  for path in sorted((record/"children").rglob("*")):
   if path.is_file():
    raw=read(path);files.append(dict(path=str(path.relative_to(record)),bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(path.stat().st_mode)))
  dump(O/"complete-physical-files.json",files);physical_hash=sha((O/"complete-physical-files.json").read_bytes())
 else:physical_hash=parent["complete_physical_files_sha256"]
 report=dict(status="PASS_ALL_IS_CONTIGUOUS_RANKN1347_NATIVE_QUERY_CASES_AND_CONTROLS"if a.mode=="actual"else"PASS_COMPLETE_IS_CONTIGUOUS_RANKN1347_PURE_READBACK",source_sha256=SOURCE,native_sha256=ELF,build_sha256=BUILD_REPORT,functions=1347,independent_cold_builds=1,contract_sha256=a.contract_sha256,
  execution=execution,reference_success_cases=2275,reference_refusal_cases=455,reference_cases=2730,
  full_physical_Owner_preserved_for_every_query=True,complete_response_and_full_Owner_bytes_replayed=a.mode=="replay",complete_physical_files_sha256=physical_hash,
  native_executed=a.mode=="actual",Torch_executed=False,all_original_inputs_expectations_and_predicates_unchanged=True,parent_native_qualification_transferred=False,all_inputs_unchanged=True,seconds=time.monotonic()-started)
 dump(O/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":
 parser=argparse.ArgumentParser();parser.add_argument("--mode",choices=["actual","replay"],required=True);parser.add_argument("--output",type=lambda x:Path(x).resolve(),required=True);parser.add_argument("--record",type=lambda x:Path(x).resolve());parser.add_argument("--contract-sha256",required=True)
 for n in ("actual-terminal-sha256","actual-output-sha256","actual-job-id"):parser.add_argument("--"+n)
 a=parser.parse_args()
 try:main(a)
 except BaseException:
  if a.output.exists()and not(a.output/"failure.json").exists():dump(a.output/"failure.json",dict(status="FAIL_NATIVE_QUERY_OR_PURE_READER",mode=a.mode,source_sha256=SOURCE,traceback=traceback.format_exc()))
  raise
