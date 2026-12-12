#!/usr/bin/env python3
"""Contiguous145: exact independent1428 cases, complete native frames/Owners, same-gate pure replay."""
from pathlib import Path
import argparse,hashlib,importlib.util,json,os,stat,struct,sys,time,traceback
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime";HERE=Path(__file__).resolve().parent
WATCH={}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(v,m):
 if not v:raise AssertionError(m)
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def dump(p,v):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(enc(v))
def read(p,h=None):
 p=Path(p);a=p.lstat();raw=p.read_bytes();z=p.lstat()
 sig=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(p.is_absolute()and p.resolve(strict=True)==p and stat.S_ISREG(a.st_mode)and a.st_nlink==1 and sig(a)==sig(z)and len(raw)==a.st_size,"whole stable regular source "+str(p))
 need(h is None or sha(raw)==h,"whole exact file "+str(p))
 row=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(a.st_mode))
 need(str(p)not in WATCH or WATCH[str(p)]==row,"complete repeated physical bytes/mode unchanged");WATCH[str(p)]=row;return raw
def module(p,h,n):
 raw=read(p,h);sp=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(sp);sys.modules[n]=m
 exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def actual_terminal(stpath,stpin,outpath,outpin,job,allow_stderr=False):
 st=json.loads(read(stpath,stpin));out=json.loads(read(outpath,outpin))
 need(st["job_id"]==out["job_id"]==job and st["state"]=="succeeded"and st["exit_code"]==0 and st["terminal_publication_confirmed"]is True and st["output_complete"]is True and st["output_durable"]is True and st["timed_out"]is False and st["cancelled"]is False,"actual complete authoritative success")
 for stream in ("stdout","stderr"):
  row=out[stream];raw=bytes.fromhex(row["bytes_hex"])
  need(row["offset"]==0 and row["eof"]is True and row["size"]==row["next_offset"]==len(raw)and raw==row["text"].encode(),"all original process bytes and EOF")
  need(st["log_bytes"][stream]["seen"]==st["log_bytes"][stream]["stored"]==len(raw)and st["log_synced"][stream]is True and st["log_truncated"][stream]is False and st["log_errors"][stream]is None,"complete durable raw process output")
 if not allow_stderr:need(out["stderr"]["size"]==0,"no native/pure process stderr")
 return st,out
def admission(a,O):
 c=json.loads(read(HERE/"execution-contract.json",a.contract_sha256))
 need(c["schema"]=="heptatorch.contiguous145.composed-native-execution.v2"and c["cases"]==1428 and c["captured_fields"]==15 and c["child_cases"]==42 and c["children"]==34 and c["model_qualification_transferred"]is False,"exact frozen execution scope")
 for name,h in c["local_inputs"].items():read(HERE/name,h)
 need(c["local_inputs"]["qualify.py"]==sha(read(Path(__file__).resolve())),"whole running qualifier")
 ic=json.loads(read(HERE/"input-contract.json","cd036f379ad724629381ced1b2df622f7b548783df9349df0b8d12146cbec77d"))
 for name,h in ic["local_inputs"].items():read(HERE/name,h)
 need(ic["original13_unchanged"]is True and ic["cases"]==1428 and len(ic["captured_fields"])==15,"full frozen15 input semantics")
 admitted=module(HERE/"admit.py",c["local_inputs"]["admit.py"],"contiguous145_actual_candidate_admission")
 profile=admitted.admit(read,module,O,c["candidate"])
 need(profile["source_sha256"]==c["candidate"]["source_sha256"]and profile["native_sha256"]==c["candidate"]["native_sha256"]and profile["whole_actual_source_inverse_verified"]is True and profile["native_qualification_transferred"]is False,"actual same-source build and complete ancestry")
 reference_dir=B/"tensor-contiguous-memory-format-draft-v1/reference15-v2"
 st,out=actual_terminal(reference_dir/"authoritative-terminal.json","18e6f0f9c8e3f3901ceaf098fba1de17416095316c45ca80647beeb386a54910",reference_dir/"authoritative-output.json","b120179dc8dc5a11d5f320d26b84fa5908fe02c2c62e63db532473988a1c574b","1a2679ddad6-10ced-b2b4",True)
 rr=json.loads(read(reference_dir/"report.json","042506796023355dd721722880ccfa61667e3d788a572e11177984aa7614c236"))
 need(json.loads(out["stdout"]["text"].splitlines()[-1])==rr and rr["status"]=="PASS_FIXED_REFERENCE_ONLY"and rr["counts"]==dict(success=749,rejected=679,backward=214),"exact actual fixed reference report")
 need(rr["custody"]["installed_before_members"]==rr["custody"]["installed_after_members"]==12567 and len(rr["custody"]["original_eleven_checks"])==11 and all(v is True for v in rr["custody"]["original_eleven_checks"].values()),"all fixed official11 and12567 checks before/after")
 rows=[json.loads(line)for line in read(reference_dir/"observations.jsonl","6c402be1338b63ebf9e1e90b6996e3a3f01093da9dde0dafb5a6aa624a4cd99e").splitlines()]
 original=[json.loads(line)for line in read(B/"tensor-contiguous-memory-format-draft-v1/reference-v1/observations.jsonl","b6d5175f55e7e4fe6defa08e468d41a062a811aec647900e0b578526a39e2604").splitlines()]
 def strip(x):
  if isinstance(x,list):return [strip(v)for v in x]
  if not isinstance(x,dict):return x
  return {k:strip(v)for k,v in x.items()if k not in ("is_view","base_is_none")}
 need(strip(rows)==original and len(rows)==1428,"all original case dictionaries and thirteen fields unchanged")
 cases=module(T/"tensor_memory_format_contiguous_reference15_v2/cases.py","5cabdd7c9532b9f004b009d62f18a5e162a1183d3b26aa9ba471b0a08ee053a1","contiguous145_frozen_cases")
 need([r["spec"]for r in rows]==cases.rows(),"every original1428 case in exact order")
 read(reference_dir/"original13-complete-comparison.json","f7c6163d28b894a87eb3771b46d475a187fdcd872209f05c17e8e9f0f13196cd")
 q=module(T/"empty_saved_view_lifetime/qualify.py","9f5996a4020a146b441ecdc4340f3c9b88ffca2bb3abca42f421cfed359496e7","contiguous145_original_helpers");ctx=q.helpers()
 half=sys.modules["half_logical.native"];read(Path(half.__file__),"9c2cd19a5bb04eaa037f5905a52bce2dcc31042101f72d07e71205745160a14f")
 decoder=module(HERE/"owner_decoder.py","62f5d6d977af06d724aa61b4857720382aa6850b99993672e0d308db4bce2907","half_logical.contiguous145_owner_decoder_v2")
 ctx["Memory"]=decoder.Memory;ctx["modules"].append(decoder)
 gate=module(HERE/"gate.py","e61192a521ecf1bc89d38cdb8dbcf6c1202e513026f35429b1d29cf83212a2db","contiguous145_frozen_full_gate15")
 for p,raw in q.witness.source_inventory([q,half,decoder,gate,cases,admitted,*ctx["modules"],*list(sys.modules.values())]).items():need(read(p,sha(raw))==raw,"complete actual source module")
 evidence=dict(profile=profile,contract_sha256=a.contract_sha256,input_contract_sha256="cd036f379ad724629381ced1b2df622f7b548783df9349df0b8d12146cbec77d",reference_sha256=rr["observations"]["sha256"],all1428_original13_unchanged=True,actual_reference15_bound=True)
 dump(O/"admission.json",evidence);return c,rows,ctx,half,gate,evidence
class API:
 kind="native"
 def __init__(self,physical,ctx):
  self.physical=physical;self.w=ctx["wire"];self.events=[];self.phase="initialize";self.last=None
 def owner(self):return self.physical.owner()
 @property
 def frames(self):return self.physical.at if self.physical.replay else self.physical.s.frames
 def exchange(self,request):
  before=self.owner();response=self.physical.exchange(request);after=self.owner()
  event=dict(frame=self.frames,phase=self.phase,request_bytes=len(request),request_sha256=sha(request),response_bytes=len(response),response_sha256=sha(response),
   before=dict(pointer=before["pointer"],length=before["length"],live=before["live"],sha256=sha(before["bytes"])),
   after=dict(pointer=after["pointer"],length=after["length"],live=after["live"],sha256=sha(after["bytes"])))
  self.events.append(event);self.last=(before,after,response);return response
 def run(self,commands):
  status,records=self.w.parse(self.exchange(self.w.packet(commands)))
  need(status==0 and len(records)==len(commands)and [r["opcode"]for r in records]==[c[0]for c in commands],("actual complete native response",self.phase,status,commands))
  return records
 def reject(self,commands,expected):
  response=self.exchange(self.w.packet(commands));status,records=self.w.parse(response);before,after,_=self.last
  need(status==expected and records==[]and response==b"HTORSP03"+struct.pack("<3Q",3,0,expected),"full32-byte native error, no partial records")
  need(before==after,"entire actual Owner pointer/length/live/bytes rollback")
  return dict(status=status,response_hex=response.hex(),whole_owner_rollback=True)
 def finish(self):
  result=self.physical.finish();need(result["frames"]==len(self.events),"every original native request/response captured")
  return dict(physical=result,events=self.events)
def worker(mode,record,output,label,rows,ctx,half,gate,binary):
 path=record/"children"/label;physical=half.Live(binary,ctx["wire"],path,read)if mode=="actual"else half.Replay(binary,ctx["wire"],path,read)
 s=API(physical,ctx);completed=[];finish=None;failed=None
 try:
  need(s.run([(53,)])[0]["value"]==1,"initial complete actual Owner audit")
  initial=s.owner();initial_memory=ctx["Memory"](initial["bytes"])
  need(initial_memory.live_counts()==[0]*8 and initial_memory.q(8)==1 and initial_memory.q(4096)==initial_memory.q(6144)==0,"whole actual fresh Owner has no live object or allocated descriptor page")
  bootstrap=ctx["prod"].create(ctx["wire"],s,0,[1],b"\x00"*4,0)
  s.run([(41,bootstrap)])
  need(s.run([(53,)])[0]["value"]==1,"complete Owner audit after explicit descriptor-page initialization")
  warmed=s.owner();baseline=ctx["life"].counts(warmed,ctx["Memory"])
  need(baseline["valid_descriptors"]==0 and baseline["valid_descriptors_by_dtype"]=={} and len(baseline["descriptor_pages"])==1 and baseline["live_objects"]==[0,1,0,0,0,1,0,0],"only verified allocator descriptor-page Storage and kind6 owner remain; no live Tensor/Version/Saved/gradient")
  warmup=dict(initial=dict(pointer=initial["pointer"],length=initial["length"],live=initial["live"],sha256=sha(initial["bytes"])),after=dict(pointer=warmed["pointer"],length=warmed["length"],live=warmed["live"],sha256=sha(warmed["bytes"])),initial_live_objects=initial_memory.live_counts(),allocated_descriptor_pages=baseline["descriptor_pages"],setup_frames=3,cases=0,backward=0)
  for row in rows:
   s.phase="case-%04d"%row["spec"]["index"];completed.append(gate.execute(ctx,s,row))
  need(s.run([(53,)])[0]["value"]==1,"terminal actual Owner audit")
  end=ctx["life"].counts(s.owner(),ctx["Memory"]);need(end==baseline,"all original object kinds back to child baseline")
 except BaseException:
  failed=dict(label=label,phase=s.phase,frames=s.frames,completed_cases=len(completed),traceback=traceback.format_exc());raise
 finally:
  try:finish=s.finish()
  finally:
   if failed is not None:dump(output/"failures"/(label+".json"),dict(failed,finish=finish,events=s.events))
 result=dict(label=label,cases=completed,baseline=baseline,terminal=end,finish=finish,initialization=warmup);raw=enc(result)
 if mode=="actual":
  with(path/"result.json").open("xb")as f:f.write(raw)
 else:need(raw==read(path/"result.json"),"entire worker result including all15 fields/identity/physical Owners/counters equal")
 with(output/"worker-results"/(label+".json")).open("xb")as f:f.write(raw)
 return dict(label=label,cases=len(rows),success=sum(r["status"]=="SUCCESS"for r in completed),rejected=sum(r["status"]=="REJECTED"for r in completed),
  identity=sum(r.get("same_tensor",False)for r in completed),copies=sum(r["status"]=="SUCCESS"and not r.get("same_tensor",False)for r in completed),
  backward=2*sum("gradient_second"in r for r in completed),frames=finish["physical"]["frames"],owner_reads=finish["physical"]["owner_reads"],result_sha256=sha(raw))
def main(a):
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,12),"fixed isolated pure CPython3.12")
 O=a.output;O.mkdir(parents=True,exist_ok=False);(O/"worker-results").mkdir();start=time.monotonic()
 record=O if a.mode=="actual"else a.record;need(record is not None and(a.mode=="actual"or record!=O),"independent pure output")
 c,rows,ctx,half,gate,admitted=admission(a,O);binary=Path(admitted["profile"]["native_path"])
 if a.mode=="replay":
  parent=json.loads(read(record/"report.json",a.actual_report_sha256))
  need(parent["status"]=="PASS_CONTIGUOUS145_ALL_FIXED1428_NATIVE"and parent["source_sha256"]==c["candidate"]["source_sha256"]and parent["native_sha256"]==c["candidate"]["native_sha256"]and parent["contract_sha256"]==a.contract_sha256,"complete same-source original actual producer")
  _,out=actual_terminal(record/"authoritative-terminal.json",a.actual_terminal_sha256,record/"authoritative-output.json",a.actual_output_sha256,a.actual_job_id)
  need(json.loads(out["stdout"]["text"].splitlines()[-1])==parent,"entire actual native report was emitted")
  need(enc(admitted)==read(record/"admission.json"),"complete deterministic fresh source/build/reference admission equals original")
  manifest=json.loads(read(record/"complete-physical-files.json",parent["complete_physical_files_sha256"]));wanted=set()
  for f in manifest:
   rel=Path(f["path"]);need(not rel.is_absolute()and ".."not in rel.parts and str(rel)==f["path"]and f["path"]not in wanted,"unique normalized complete physical paths");wanted.add(f["path"])
   p=record/rel;need(len(read(p,f["sha256"]))==f["bytes"]and stat.S_IMODE(p.stat().st_mode)==f["mode"],"every complete original native file/size/mode/hash")
  need({str(p.relative_to(record))for p in(record/"children").rglob("*")if p.is_file()}==wanted,"exact full native child file census")
 results=[]
 for number in range(34):
  selected=rows[number*42:(number+1)*42];need(len(selected)==42,"exact complete1428 partition")
  results.append(worker(a.mode,record,O,"main-%02d"%number,selected,ctx,half,gate,binary))
  print(json.dumps(dict(stage=a.mode+"-contiguous-fixed1428",completed=(number+1)*42,children=number+1)),flush=True)
 counts={k:sum(r[k]for r in results)for k in("cases","success","rejected","backward","identity","copies","frames","owner_reads")}
 need({k:counts[k]for k in("cases","success","rejected","backward","identity","copies")}==dict(cases=1428,success=749,rejected=679,backward=214,identity=490,copies=259),"all fixed1428 complete outcomes and214backward observations")
 if a.mode=="replay":need(counts==parent["counts"]and results==parent["children"],"all original counters/child hashes exactly replayed")
 for p,r in list(WATCH.items()):read(Path(p),r["sha256"])
 dump(O/"input-inventory.json",WATCH)
 if a.mode=="actual":
  census=[]
  for p in sorted((record/"children").rglob("*")):
   if p.is_file():
    raw=read(p);census.append(dict(path=str(p.relative_to(record)),bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(p.stat().st_mode)))
  dump(O/"complete-physical-files.json",census);physical=sha((O/"complete-physical-files.json").read_bytes())
 else:physical=parent["complete_physical_files_sha256"]
 report=dict(status="PASS_CONTIGUOUS145_ALL_FIXED1428_NATIVE"if a.mode=="actual"else"PASS_CONTIGUOUS145_ALL_FIXED1428_PURE_READBACK",
  source_sha256=c["candidate"]["source_sha256"],functions=c["candidate"]["functions"],native_sha256=c["candidate"]["native_sha256"],contract_sha256=a.contract_sha256,
  counts=counts,children=results,complete_physical_files_sha256=physical,all15_actual_reference_fields_compared=True,
  input_real_detach19=True,all_temporary_views_and_public_return_references_released=True,all_declared_backward_and_mutation_semantics_executed=True,
  all_refusal_fullOwner_and32byte_response_unchanged=True,all_inputs_unchanged=True,Torch_executed=False,native_executed=a.mode=="actual",
  complete_native_streams_and_Owners_replayed=a.mode=="replay",parent_qualification_transferred=False,seconds=time.monotonic()-start)
 dump(O/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--mode",choices=["actual","replay"],required=True);p.add_argument("--output",type=lambda x:Path(x).resolve(),required=True);p.add_argument("--record",type=lambda x:Path(x).resolve());p.add_argument("--contract-sha256",required=True)
 for n in("actual-report-sha256","actual-terminal-sha256","actual-output-sha256","actual-job-id"):p.add_argument("--"+n)
 a=p.parse_args()
 try:main(a)
 except BaseException:
  if a.output.exists()and not(a.output/"failure.json").exists():dump(a.output/"failure.json",dict(status="FAIL_CONTIGUOUS145_NATIVE_OR_PURE",mode=a.mode,traceback=traceback.format_exc()))
  raise
