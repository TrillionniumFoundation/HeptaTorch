#!/usr/bin/env python3
"""Execute every independent fixed contiguous case through the complete actual HIA entry."""
import argparse,hashlib,importlib.util,json,struct,sys,time,traceback,zlib
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime";Q=T/"tensor_memory_format_contiguous_qualification_rankn_v1";D=B/"tensor-contiguous-memory-format-draft-v1"
GATE="e61192a521ecf1bc89d38cdb8dbcf6c1202e513026f35429b1d29cf83212a2db";WATCH={}
def sha(x):return hashlib.sha256(x).hexdigest()
def need(x,m):
 if not x:raise AssertionError(m)
def read(p,h=None):
 b=Path(p).read_bytes();need(h is None or sha(b)==h,"whole input "+str(p));need(str(p)not in WATCH or WATCH[str(p)]==b,"input unchanged");WATCH[str(p)]=b;return b
def save(p,x):
 with p.open("x")as f:json.dump(x,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def module(p,n,h):
 raw=read(p,h);sp=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(sp);sys.modules[n]=m;exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def main(a):
 O=a.output;O.mkdir(exist_ok=False);(O/"owners").mkdir();started=time.monotonic();own=read(Path(__file__).resolve())
 qualifier=module(Q/"qualify.py","contiguous145_shared_actual_and_pure","3fd60cb16ac172214ccce081266c48a82927c5ec89b9c87b2c53cab8f6598d96")
 c,rows,ctx,half,gate,admission=qualifier.admission(a,O)
 need(sha(own)==c["model_controller_sha256"],"whole new actual model controller")
 S=Path(c["candidate"]["source_directory"]);SOURCE=c["candidate"]["source_sha256"];functions=c["candidate"]["functions"]
 source=read(S/"aggregate.hepta",SOURCE);q=sys.modules["contiguous145_original_helpers"];w=ctx["wire"]
 original_path=B/"continuation-inputs/model-rrelu-saved-order-entry-v4.py";original=read(original_path,"9d28371731ef4310ef5c43fe2e86d7da043abbc2ffa19e18555f37bb61a80894")
 old=b'need(len(bodies)==1177,"complete runtime functions")';new=('need(len(bodies)==%d,"complete runtime functions")'%functions).encode()
 need(original.count(old)==1 and new not in original,"one exact function count adaptation");adapted=original.replace(old,new,1);need(adapted.replace(new,old,1)==original,"whole actual original entry engine inverse")
 (O/"engine.py").write_bytes(adapted);save(O/"engine-derivation.json",dict(original_path=str(original_path),original_sha256=sha(original),derived_sha256=sha(adapted),edits=[dict(before=old.decode(),after=new.decode(),count=1)],whole_byte_inverse=True))
 m=module(O/"engine.py","contiguous_actual_entry_engine",sha(adapted))
 reference=read(D/"reference15-v2/observations.jsonl","6c402be1338b63ebf9e1e90b6996e3a3f01093da9dde0dafb5a6aa624a4cd99e");need(rows==[json.loads(x)for x in reference.splitlines()] and len(rows)==1428,"all original1428 cases with only two additional actual fields")
 initial=read(B/"view-saved1177-original76-input4-case3-diagnosis-v1/3c4bdea21726b66e3dd88a4b6fb920d78b8b0a9876ddcc181bf69213f781b258.owner.bin","3c4bdea21726b66e3dd88a4b6fb920d78b8b0a9876ddcc181bf69213f781b258")
 e=m.make_engine(source,initial,w.packet([(53,)]),O);cas={};totalframes=0
 def owner(raw):
  h=sha(raw)
  if h not in cas:
   packed=zlib.compress(raw,1);p=O/"owners"/(h+".zlib");p.write_bytes(packed);cas[h]=dict(path=str(p.relative_to(O)),bytes=len(raw),sha256=h,packed_bytes=len(packed),packed_sha256=sha(packed))
  return cas[h]
 class Session:
  kind="model"
  def __init__(self,d):
   self.d=d;self.frames=0;self.log=(d/"frames.jsonl").open("x")
  def owner(self):return dict(bytes=bytes(e["buffers"][1]))
  def exchange(self,request):
   nonlocal totalframes
   before=bytes(e["buffers"][1]);response=m.run_entry(e,request);after=bytes(e["buffers"][1]);self.frames+=1;totalframes+=1
   self.log.write(json.dumps(dict(frame=self.frames,request_hex=request.hex(),response_hex=response.hex(),before=owner(before),after=owner(after)),sort_keys=True)+"\n");self.log.flush();return response
  def run(self,commands):
   raw=self.exchange(w.packet(commands));status=struct.unpack_from("<Q",raw,24)[0];need(status==0,("actual entry command",commands,status,raw.hex()))
   records=w.parse(raw)[1];need(len(records)==len(commands)and [x["opcode"]for x in records]==[x[0]for x in commands],"whole actual successful response");return records
  def reject(self,commands,expected):
   need(len(commands)==1,"fixed one-command format rejection");raw=self.exchange(w.packet(commands));need(raw==b"HTORSP03"+struct.pack("<7Q",3,0,expected,commands[0][0],expected,0,0),"whole actual entry rejection including unpublished record")
   return dict(status=expected,response_hex=raw.hex(),direct_entry=True,outer_transaction_rollback_claimed=False)
  def finish(self):self.log.close()
 failures=[];counts=dict(success=0,rejected=0,backward=0,identity=0,copies=0)
 for index,row in enumerate(rows):
  need(row["spec"]["index"]==index,"frozen complete case order");d=O/("case-%04d"%index);d.mkdir();save(d/"expected.json",row)
  e["buffers"][1][:]=initial;e["trace"].clear();e["calls"].clear();s=Session(d)
  try:
   need(s.run([(53,)])[0]["value"]==1,"real original Owner audit baseline")
   result=gate.execute(ctx,s,row);save(d/"report.json",result)
   counts["success"if row["status"]=="SUCCESS"else "rejected"]+=1
   counts["backward"]+=2*int("gradient_second"in result);counts["identity"]+=int(result.get("same_tensor",False));counts["copies"]+=int(result.get("status")=="SUCCESS"and not result.get("same_tensor"))
  except BaseException:
   failure=dict(index=index,spec=row["spec"],traceback=traceback.format_exc(),last_owner=owner(bytes(e["buffers"][1])),frames=s.frames,actual_entry_trace=e["trace"])
   save(d/"failure.json",failure);failures.append(dict(index=index,family=row["spec"]["family"],failure_path=str(d/"failure.json"),traceback=failure["traceback"]))
  finally:s.finish()
  if(index+1)%100==0:print(json.dumps(dict(stage="real-HIA-complete-contiguous",completed=index+1,failures=len(failures))),flush=True)
 read(S/"source-contract.json",c["candidate"]["source_contract_sha256"])
 for path,row in qualifier.WATCH.items():read(Path(path),row["sha256"])
 for path,raw in q.witness.source_inventory([q,m,gate,*ctx["modules"]]).items():need(read(path,sha(raw))==raw,"whole actual helper source")
 for path,r in m.watched.items():read(path,r["sha256"])
 for p,b in list(WATCH.items()):need(read(p,sha(b))==b,"every full model input unchanged")
 save(O/"failures.json",failures);save(O/"owner-cas.json",cas)
 report=dict(status="PASS_CONTIGUOUS145_COMPLETE_FIXED1428_HIA_MODEL"if not failures else "FAIL_CONTIGUOUS145_COMPLETE_FIXED1428_HIA_MODEL",source_sha256=SOURCE,functions=functions,reference_sha256=sha(reference),gate_sha256=GATE,cases=len(rows),failures=len(failures),counts=counts,frames=totalframes,owner_cas_files=len(cas),source_inputs={p:dict(bytes=len(b),sha256=sha(b))for p,b in WATCH.items()},whole_original_engine_inverse=True,all_actual_HIA_allocation_graph_and_Owner_audit_executed=True,OS_growth_or_outer_transaction_wrapper_modeled=False,entry_refusal_includes_unpublished_tail=True,all_captured_fields_compared=True,Torch_executed=False,native_executed=False,seconds=time.monotonic()-started)
 save(O/"report.json",report);print(json.dumps(dict(status=report["status"],cases=len(rows),counts=counts,failures=len(failures),report_sha256=sha((O/"report.json").read_bytes())),sort_keys=True),flush=True)
 need(not failures,"every original1428 full case and214 backward observations")
 need(counts==dict(success=749,rejected=679,backward=214,identity=490,copies=259),"full fixed observed denominator")
if __name__=="__main__":
 parser=argparse.ArgumentParser();parser.add_argument("--output",type=lambda x:Path(x).resolve(),required=True);parser.add_argument("--contract-sha256",required=True);main(parser.parse_args())
