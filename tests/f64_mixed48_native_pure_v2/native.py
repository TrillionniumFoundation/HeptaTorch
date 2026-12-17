#!/usr/bin/env python3
"""Complete finite F64 mixed-chain observations against actual fixed Torch records."""
import argparse,hashlib,importlib.util,json,os,shutil,struct,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
CORE=dict(bytes=18311,sha256="3158e9aeb6794ad7f9d7935104d44a546efa124ef0271699ac05f19278e9bec2")
CASES=dict(bytes=35374,sha256="2d71487a1a93c6ba2b442f4343fc78fda90e05ba572e6499fa1406bbdcd7a29d")
CUSTODY=dict(bytes=12636109,sha256="0e033c5195f77e27931f40ab642aaebdc53f109dc1f5d6e2964b83dd1808ba92")
ENVIRONMENT=dict(bytes=1744,sha256="0bcabca9503c2122877412a2fc07b60d0c0c575e700dd0a715a8b702e4318cc0")
def need(v,m):
 if not v:raise ValueError(m)
def load(p,name):
 s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def reference(c,root,pins_path):
 pins=json.loads(pins_path.read_bytes())
 need(pins["schema"]=="heptatorch.f64-mixed48.actual-reference-pins.v1","explicit full actual reference record contract")
 for name,wanted in pins["files"].items():
  relative=Path(name);need(not relative.is_absolute() and ".." not in relative.parts,"safe exact reference relative path")
  need(c.pin(root/relative)==wanted,"every entire actual reference file "+name)
 outer_raw=(root/"report.json").read_bytes();outer=json.loads(outer_raw)
 eleven_raw=(root/"actual-provenance/report.json").read_bytes();eleven=json.loads(eleven_raw)
 numeric_raw=(root/"actual-provenance/mixed-report.json").read_bytes();numeric=json.loads(numeric_raw)
 pin=lambda b:dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
 need(outer["status"]=="PASS_COMPLETE_FIXED_MIXED48_AND_FULL_CUSTODY" and outer["cases"]==48 and outer["private_files"]==17467 and outer["official_members"]==12567 and outer["entire_before_after_custody_equal"] and outer["lock_released_before_join"] and outer["all_inputs_unchanged"],"actual complete original fixed custody")
 need(outer["actual_eleven_report"]==pin(eleven_raw) and outer["actual_mixed_report"]==pin(numeric_raw) and outer["environment"]==ENVIRONMENT,"whole actual report bindings")
 receipt=outer["process"];command=outer["request_intent"]["argv"]
 need(receipt["argv"]==command and receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"] and receipt["stderr_bytes"]==0 and not receipt["forced_cleanup"] and not receipt["cleanup_errors"],"exact original actual child successful full EOF")
 need(json.loads((root/"process/runner.json").read_bytes())==receipt,"entire original actual process receipt")
 for channel in ("stdout","stderr"):
  need(c.pin(root/"process"/("runner."+channel))==dict(bytes=receipt[channel+"_bytes"],sha256=receipt[channel+"_sha256"]),"entire original reference child stream")
 need(eleven["status"]=="PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES" and len(eleven["oracle_provenance"]["checks"])==11 and all(eleven["oracle_provenance"]["checks"].values()),"all original eleven predicates")
 actual=eleven["actual_process"]
 need(actual["pid"]==numeric["actual_process"]["pid"]==receipt["pid"] and actual["argv"]==numeric["actual_process"]["argv"]==command and actual["cwd"]==numeric["actual_process"]["cwd"]==outer["request_intent"]["cwd"] and actual["flags"]==numeric["actual_process"]["flags"]==dict(isolated=0,no_site=0,dont_write_bytecode=1,optimize=0),"genuine same-process fixed Torch provenance")
 need(numeric["original_eleven_report"]==pin(eleven_raw) and numeric["status"]=="OBSERVED_ALL48_ACTUAL_FIXED_TORCH_MIXED_CHAIN" and numeric["cases"]==numeric["observed_successes"]==len(numeric["rows"])==48 and numeric["observed_exceptions"]==0 and numeric["error"] is None and numeric["all_inputs_unchanged"] and numeric["rng_unchanged"] and numeric["audit"]==numeric["original_audit"]==dict(process_attempts=0),"complete actual normal48 reference population")
 need(numeric["source_manifest"]==outer["source_manifest"]==dict(bytes=1024,sha256="a4a45153ae2318912f67fb1b9c8f15a2b76a8431f875c6a712b42621f68e9f88"),"entire frozen original actual source package")
 for name in ("complete-private-before.json","complete-private-after.json"):need(c.pin(root/name)==CUSTODY,"entire original17467/12567 custody bytes")
 with (root/"complete-private-before.json").open("rb") as a,(root/"complete-private-after.json").open("rb") as b:
  while True:
   x,y=a.read(1<<20),b.read(1<<20);need(x==y,"every original before/after byte")
   if not x:break
 need(c.pin(HERE/"cases.json")==CASES,"entire literal48 matrix")
 plan=json.loads((HERE/"cases.json").read_bytes())["cases"]
 for index,(spec,row) in enumerate(zip(plan,numeric["rows"],strict=True)):
  need(row["index"]==index and row["spec"]==spec and row["name"]==spec["name"] and row["exception"] is None and row["result"]==dict(complete_normal_graph=True,backward_rounds=3,steps=len(spec["steps"])),"exact original normal inputs and all actual operations")
  need(len(row["forward"])==len(spec["steps"])+1 and len(row["rounds"])==3 and row["after_clear"]["all_gradients_absent"] and row["after_clear"]["after_round"]==1,"entire actual graph/gradient lifecycle")
 return numeric["rows"],dict(outer=c.pin(root/"report.json"),eleven=pin(eleven_raw),numeric=pin(numeric_raw),pins=c.pin(pins_path),all_complete_reference_files=True)
def execute_case(c,m,session,cas,reference):
 r=c.Recorder(m,session,cas);spec=reference["spec"];nodes=[];constants=[];seeds=[];held_tokens=[];result=dict(spec=spec,forward=[],constants=[],seeds=[],rounds=[],after_clear=None,held_after_release=[],blocked=None,error=None)
 tforward={};treverse={};sforward={};sreverse={};dforward={};dreverse={}
 def own(token):
  if token and token not in r.held:r.add(token)
  return token
 def observe(token,wanted,label):
  state=r.owner(label+"-snapshot");obs=c.observed(m,state,token)
  r.check(label,obs,wanted["snapshot"],wanted["properties"])
  if bool(obs["descriptor"][51])!=wanted["is_view"]:r.gap(label+"-view",actual=bool(obs["descriptor"][51]),expected=wanted["is_view"])
  if len(bytes.fromhex(obs["snapshot"]["physical_hex"]))!=wanted["storage_bytes"]:r.gap(label+"-whole-storage-extent")
  for key,value,forward,reverse,kind in (
    (wanted["identity"]["tensor_impl"],tuple(obs["identity"]["tensor"]),tforward,treverse,"TensorImpl"),
    (wanted["identity"]["storage_impl"],obs["identity"]["storage"],sforward,sreverse,"Storage"),
    (wanted["identity"]["data_pointer"],(obs["identity"]["storage"],obs["identity"]["byte_offset"]),dforward,dreverse,"DataPointer")):
   if key in forward and forward[key]!=value:r.gap(label+"-"+kind+"-alias",expected=forward[key],actual=value)
   if value in reverse and reverse[value]!=key:r.gap(label+"-"+kind+"-distinctness",expected=reverse[value],actual=key)
   forward[key]=value;reverse[value]=key
  return obs
 def all_held(wanted,label):
  need(len(wanted)==len(held_tokens),"entire actual held-gradient population")
  return [observe(token,snapshot,label+"/"+str(i)) for i,(token,snapshot) in enumerate(zip(held_tokens,wanted,strict=True))]
 try:
  raw=struct.pack("<"+"d"*len(spec["physical_values"]),*spec["physical_values"])
  rec,_=r.required("literal-leaf",m["basis"].create(m["wire"],4,spec["shape"],spec["strides"],spec["offset"],raw));leaf=own(rec["value"])
  r.required("enable-existing-leaf",(202,1,1,leaf,0,0,0,0));nodes=[leaf];value=leaf
  for index,operation in enumerate(spec["steps"]):
   if operation=="clone":command=(18,value)
   elif operation=="multiply":
    rec,_=r.required("constant-"+str(index),m["basis"].create(m["wire"],4,[],[],0,struct.pack("<d",spec["coefficient"])));constant=own(rec["value"]);constants.append(constant);command=(2,3,value,constant,0,0,0,0)
   else:command=(3,{"neg":6,"exp":12,"log":13,"sigmoid":14,"tanh":15,"square":16}[operation],value,0,0,0,0,0)
   rec,_=r.required("step-%d-%s"%(index,operation),command);value=own(rec["value"]);nodes.append(value)
   rec,_=r.required("retain-"+str(index),(93,value));need(rec["value"]==1,"retained actual node")
   rec,_=r.required("query-retain-"+str(index),(94,value));need(rec["value"]==1,"actual retained flag query")
  for index,words in enumerate(spec["seeds"]):
   rec,_=r.required("seed-"+str(index),m["basis"].create(m["wire"],4,spec["shape"],[1] if spec["shape"] else [],0,struct.pack("<"+"d"*len(words),*words)));seeds.append(own(rec["value"]))
  result["forward"]=[observe(t,w,"forward/"+str(i)) for i,(t,w) in enumerate(zip(nodes,reference["forward"],strict=True))]
  result["constants"]=[observe(t,w,"constant/"+str(i)) for i,(t,w) in enumerate(zip(constants,reference["constants"],strict=True))]
  result["seeds"]=[observe(t,w,"seed/"+str(i)) for i,(t,w) in enumerate(zip(seeds,reference["seeds"],strict=True))]
  for index,wanted in enumerate(reference["rounds"]):
   need(wanted["index"]==index and wanted["retain_graph"]==spec["retain_graph"][index],"actual backward round contract")
   rec,_=r.required("backward-"+str(index),(57,nodes[-1],seeds[index],int(spec["retain_graph"][index])));need(rec["value"]==1,"successful actual backward")
   gradients=[]
   for pos,(token,w) in enumerate(zip(nodes,wanted["gradients"],strict=True)):
    need(w["position"]==pos,"entire actual gradient positions");rec,_=r.required("gradient-%d-%d"%(index,pos),(91,token));need(rec["value"]>0,"actual gradient binding")
    gradient=own(rec["value"]);held_tokens.append(gradient);gradients.append(dict(position=pos,tensor=observe(gradient,w["tensor"],"round%d/grad%d"%(index,pos))))
   result["rounds"].append(dict(index=index,gradients=gradients,held=all_held(wanted["held"],"round%d/held"%index),
     nodes=[observe(t,w,"round%d/node%d"%(index,j)) for j,(t,w) in enumerate(zip(nodes,wanted["nodes"],strict=True))],
     constants=[observe(t,w,"round%d/constant%d"%(index,j)) for j,(t,w) in enumerate(zip(constants,wanted["constants"],strict=True))]))
   if index==spec["clear_after_round"]:
    for pos,t in enumerate(nodes):
     rec,_=r.required("clear-"+str(pos),(92,t,0));need(rec["value"]==1,"clear current actual binding")
     rec,_=r.required("cleared-query-"+str(pos),(91,t));need(rec["value"]==0,"all actual gradient bindings absent after clear")
    clear=reference["after_clear"]
    result["after_clear"]=dict(nodes=[observe(t,w,"after-clear/node"+str(j)) for j,(t,w) in enumerate(zip(nodes,clear["nodes"],strict=True))],held=all_held(clear["held"],"after-clear/held"))
  public=nodes+constants+seeds
  if spec["release_order"]=="terminal-first":public=list(reversed(public))
  for token in public:r.release("release-graph-"+str(token),token)
  result["held_after_release"]=all_held(reference["held_after_release"],"held-after-graph-release")
 except c.CaseBlocked as error:result["blocked"]=str(error)
 except BaseException:result["error"]=traceback.format_exc()
 finally:
  for token in list(reversed(r.held)):
   try:r.release("final-release-"+str(token),token)
   except BaseException:result["error"]=(result["error"] or "")+traceback.format_exc();break
  final=None;finish_error=None
  try:
   status,records,_,_=r.call("whole-Owner-self-audit",[(53,)]);need(status==0 and records==[dict(opcode=53,value=1,payload=b"")],"whole final Owner audit")
   final=r.owner("final-complete-Owner");need(m["base"].Memory(final["bytes"]).live_tensor_count()==0,"all public Tensor population released")
  except BaseException:result["error"]=(result["error"] or "")+traceback.format_exc()
  try:session.finish()
  except BaseException:finish_error=traceback.format_exc()
 result.update(observations=r.events,frames=r.frames,gaps=r.gaps,finish_error=finish_error,
  terminal=dict(exit_code=session.exit_code,frames=session.frames,complete_transport_finish_returned=finish_error is None,stdin_EOF=finish_error is None,stdout_EOF=finish_error is None,stderr_EOF=finish_error is None),
  final_Owner_sha256=None if final is None else hashlib.sha256(final["bytes"]).hexdigest(),
  complete_AD_owner_semantic_model=False,full_runtime_qualification=False)
 return result
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in ("observer","project","build","reference","reference-pins","output"):p.add_argument("--"+n,type=Path,required=True)
 p.add_argument("--source-sha256",required=True);p.add_argument("--native-sha256",required=True);p.add_argument("--functions",type=int,required=True);a=p.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated native collector")
 c=load(a.observer/"core.py","mixed48_original_core");need(c.pin(a.observer/"core.py")==CORE,"entire original physical core")
 need(not a.output.exists() and shutil.disk_usage(a.output.parent).free>=2<<30,"fresh output and complete original disk floor")
 m=c.modules(a.project);rows,refproof=reference(c,a.reference,a.reference_pins)
 build=json.loads((a.build/"build.json").read_bytes());source=a.build/"runtime.hepta";binary=a.build/"heptatorch"
 need(c.pin(source)["sha256"]==build["source_sha256"]==a.source_sha256 and c.pin(binary)["sha256"]==build["native_sha256"]==a.native_sha256 and build["functions"]==a.functions,"whole exact HIA/ELF/build")
 paths={*HERE.iterdir(),*a.observer.iterdir(),*(a.project/n for n in m["common"].PINS),a.project/"tests/rankn_inplace_not_v1/common.py",a.reference_pins,source,binary,a.build/"build.json"}
 paths|={p for p in a.reference.rglob("*") if p.is_file()}
 inputs={str(p):c.pin(p) for p in sorted(paths)}
 a.output.mkdir();(a.output/"sessions").mkdir();c.dump(a.output/"inputs.json",inputs);cas=m["cas"].Writer(a.output/"owner-cas");actual=[]
 for index,row in enumerate(rows):
  need(shutil.disk_usage(a.output.parent).free>=1<<30,"unchanged complete output reserve")
  d=a.output/"sessions"/("case-%02d"%index);d.mkdir();session=m["wire"].Session(binary,directory=d/"transport")
  value=execute_case(c,m,session,cas,row);c.dump(d/"result.json",value);actual.append(value)
  print(json.dumps(dict(case=row["name"],completed=len(actual),gaps=len(value["gaps"]),blocked=value["blocked"],error=value["error"],finish_error=value["finish_error"])),flush=True)
 failed=[r["spec"]["name"] for r in actual if r["gaps"] or r["blocked"] or r["error"] or r["finish_error"] or r["terminal"]["exit_code"]!=0]
 need(all(c.pin(Path(p))==v for p,v in inputs.items()),"all complete input bytes unchanged")
 report=dict(schema="heptatorch.f64-mixed48.finite-native.v1",status="MATCHED_ALL48_FIXED_TORCH_FIELDS" if not failed else "OBSERVED_ALL48_WITH_OPEN_DIFFERENCES",cases=48,rows=actual,failed=failed,observed_gaps=sum(len(r["gaps"]) for r in actual),frames=sum(r["terminal"]["frames"] for r in actual),complete_Owner_observations=sum(len(r["observations"]) for r in actual),owner_cas=cas.report(),inputs=inputs,source=c.pin(source),native=c.pin(binary),functions=a.functions,reference=refproof,actual_pid=os.getpid(),actual_argv=sys.orig_argv,actual_Torch_executed=False,complete_AD_owner_semantic_model=False,full_runtime_qualification=False,full_pytorch_rewrite_complete=False)
 c.dump(a.output/"report.json",report);print(json.dumps({k:v for k,v in report.items() if k not in ("rows","inputs","actual_argv")}),flush=True)
if __name__=="__main__":main()
