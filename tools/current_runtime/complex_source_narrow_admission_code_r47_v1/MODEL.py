"""Execute exact-body dispatch models and the four-corner live-audit selector model.

External graph and descriptor predicates are explicit synthetic return values.
These tests do not execute numerical conversion, full Owner validation, or native.
"""
import argparse,hashlib,itertools,json,os,sys,types,zlib
from pathlib import Path
P=Path(__file__).absolute().parent
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(obj):return(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def load(name,path,expected):
 raw=path.read_bytes();need(pin(raw)==expected,"fixed complete module "+str(path))
 module=types.ModuleType(name);module.__file__=str(path);sys.modules[name]=module
 exec(compile(raw,str(path),"exec"),module.__dict__);return module
def audit(V,body,state):
 dtype,rank,requires,kind,view,live,graph,descriptor=state
 mem={10000:rank,10576:dtype,10032:requires,10040:kind,10664:view}
 def external(name,args):
  if name=="rankn_previous_valid":need(args==["s",11],"valid arguments");return live
  if name=="dptr":need(args==["s",11],"descriptor arguments");return 10000
  if name=="getw":need(args[0]=="s"and args[1]in mem,"explicit descriptor word");return mem[args[1]]
  if name=="normalization_cast_graph_r46_v1":need(args==["s",11],"full graph arguments");return graph
  if name=="rankn_descriptor_valid":need(args==["s",11],"full descriptor arguments");return descriptor
  raise ValueError("unmodelled external "+name)
 return V.VM(body,external).run(["s",11])
def oracle(state,wide,high):
 dtype,rank,requires,kind,view,live,graph,descriptor=state
 if live!=1:return 0
 if rank<=4 and dtype in((6,7,8,13)if wide else(6,13))and requires==1 and kind==64162 and view==0:return int(graph==2)
 if high and 4<rank<=64 and dtype in(5,6,7,8,13,14,15,16,17):
  if requires==kind==view==0:return descriptor
  leaf=kind==0 and view==0;named=kind==44 and view==1
  half=dtype in(5,6)and(leaf or named);cast=kind==43 and view==0
  if requires==1 and(half or cast):return int(graph==(2 if cast else 1))
  return 0
 if dtype==13 and rank<=4 and requires==kind==view==0:return int(graph==1)
 return 0
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"python -I -S -B without optimization")
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--output",required=True,type=Path);args=ap.parse_args()
 out=args.output.absolute();need(not out.exists()and out!=P and P not in out.parents and out not in P.parents,"fresh separate model output")
 manifest=json.loads((P/"MODEL_INPUTS.json").read_bytes())
 for name,identity in manifest["files"].items():need(pin((P/name).read_bytes())==identity,"whole fixed model input "+name)
 T=load("_narrow_transform",P/"TRANSFORM.py",manifest["files"]["TRANSFORM.py"])
 V=load("_narrow_frozen_vm",P/"FROZEN_VM.py",manifest["files"]["FROZEN_VM.py"])
 R=load("_published_r49_model",P/"R49_MODEL.original.py",manifest["files"]["R49_MODEL.original.py"])
 spec=json.loads((P/"PATCH_SPEC.json").read_bytes());proof=T.verify(spec)
 original=json.loads((P/"R49_SPEC.original.json").read_bytes())
 need(original["functions"]["cast_public_to_copy_r48_v1"]["before"]==spec["cast"]["before"]and original["functions"]["cast_public_to_copy_r48_v1"]["after"]==spec["cast"]["after"],"complete published R49 bodies")
 dispatch=R.verify(original)
 states=set()
 for dtype,rank,req,kind,view,graph in itertools.product((0,4,5,6,7,8,13,14,17,18,V.MASK),(0,1,4,5,64,65,V.MASK),(0,1,2),(0,43,44,64162),(0,1,2),(0,1,2,3)):
  states.add((dtype,rank,req,kind,view,1,graph,1))
 for dtype,rank,kind,live,descriptor in itertools.product((5,6,7,8,13,14,17),(0,1,4,5,64),(0,43,44,64162),(0,2),(0,1,2)):
  for req,view in((0,0),(1,0),(1,1)):states.add((dtype,rank,req,kind,view,live,2,descriptor))
 for dtype,rank,descriptor in itertools.product((5,6,7,8,13,14,15,16,17),(5,64),(0,2)):
  states.add((dtype,rank,0,0,0,1,2,descriptor))
 rows=[];new_routes=0;unchanged=0
 corners=spec["audit"]["corners"]
 for state in sorted(states):
  results={key:audit(V,row["text"],state)for key,row in corners.items()}
  for key,wide,high in(("base",False,False),("wide",True,False),("high",False,True),("combined",True,True)):
   need(results[key]["value"]==oracle(state,wide,high),"independent whole audit model "+str((state,key,results[key])))
  domain=state[0]in(7,8)and state[1]<=4 and state[2:6]==(1,64162,0,1)
  if domain:
   new_routes+=1
   need(results["wide"]==results["combined"],"same new lowrank route under HIGH196")
   need(results["base"]==results["high"],"same rejected old lowrank route under HIGH196")
   need(results["wide"]["calls"][-1][0]=="normalization_cast_graph_r46_v1","new admission calls complete original graph")
   need(results["wide"]["calls"][:-1]==results["base"]["calls"],"exact preceding read trace")
  else:
   unchanged+=1
   need(results["base"]==results["wide"]and results["high"]==results["combined"],"all other complete traces unchanged")
  rows.append(dict(state=list(state),results=results,new_domain=domain))
 mutations=[]
 def reject(label,before,after,state):
  body=corners["combined"]["text"];need(body.count(before)==1,"one mutation")
  mutant=body.replace(before,after,1)
  need(audit(V,mutant,state)["value"]!=oracle(state,True,True),"mutation must be observed "+label)
  mutations.append(dict(name=label,detected=True))
 reject("dtype_gate","typed:bool = bool.or(reduced_typed,wide_complex)",'typed:bool = const() {"value":true}',(5,1,1,64162,0,1,2,1))
 reject("rank_gate","inline:bool = compare.le(rank,four)",'inline:bool = const() {"value":true}',(7,5,1,64162,0,1,2,1))
 reject("requires_gate","tracked:bool = compare.eq(requires,one_f)",'tracked:bool = const() {"value":true}',(7,1,0,64162,0,1,2,1))
 reject("kind_gate","cast:bool = compare.eq(kind,copy_kind)",'cast:bool = const() {"value":true}',(7,1,1,44,0,1,2,1))
 reject("view_gate","plain:bool = compare.eq(view,zero_f)",'plain:bool = const() {"value":true}',(7,1,1,64162,1,1,2,1))
 reject("live_gate","live:bool = compare.eq(valid,one)",'live:bool = const() {"value":true}',(7,1,1,64162,0,0,2,1))
 reject("complete_graph_gate","okay:bool = compare.eq(complete,expected)",'okay:bool = const() {"value":true}',(7,1,1,64162,0,1,1,1))
 reject("missing_wide_admission","typed:bool = bool.or(reduced_typed,wide_complex)","typed:bool = bool.or(reduced_typed,reduced_typed)",(7,1,1,64162,0,1,2,1))
 # Changed callers remain unresolved here; input IDs are provenance, not a score.
 case_map=json.loads((P/"ORIGINAL302_CASE_MAP.json").read_bytes())
 need(len(case_map["stage_ids"]["source"])==100 and len(case_map["stage_ids"]["to"])==202,"original302 population")
 need(case_map["stage_ids"]["source"]==spec["original_cases"]["source_failures"]and case_map["stage_ids"]["to"]==spec["original_cases"]["to_failures"],"exact original IDs")
 out.mkdir(parents=True)
 def put(name,obj):
  raw=obj if isinstance(obj,bytes)else enc(obj);path=out/name
  with path.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
  need(path.read_bytes()==raw,"whole output readback");return dict(path=str(path),**pin(raw))
 dr=enc(dispatch);dp=zlib.compress(dr,9);need(zlib.decompress(dp)==dr,"whole dispatch proof roundtrip")
 ar=enc(dict(rows=rows,mutations=mutations));az=zlib.compress(ar,9);need(zlib.decompress(az)==ar,"whole audit proof roundtrip")
 summary=dict(schema="r47.complex-source-narrow-admission.model.v1",status="PASS_EXACT_DISPATCH_AND_AUDIT_SELECTOR_MODEL_ONLY",
  structural_proof=proof,dispatch={k:v for k,v in dispatch.items()if k!="rows"},
  dispatch_complete=dict(**put("DISPATCH_MODEL.json.zlib",dp),decoded=pin(dr)),
  audit_states=len(rows),audit_new_route_states=new_routes,audit_unchanged_complete_trace_states=unchanged,
  audit_mutations=mutations,audit_complete=dict(**put("AUDIT_MODEL.json.zlib",az),decoded=pin(ar)),
  compiler_executed=False,native_executed=False,Torch_executed=False,full64_source_gate_executed=False,
  numeric_conversion_executed=False,native_Owner_validation_executed=False,
  actual_original302_cases_executed=0,external_targeted_qualification_transferred=False,
  synthetic_external_contracts=["rankn_previous_valid","normalization_cast_graph_r46_v1","rankn_descriptor_valid","descriptor-word reads"],
  original302_case_map=manifest["files"]["ORIGINAL302_CASE_MAP.json"])
 rp=put("REPORT.json",summary)
 print(json.dumps(dict(status=summary["status"],report=rp,dispatch_states=dispatch["states"],audit_states=len(rows),audit_mutations=len(mutations)),sort_keys=True),flush=True)
 return 0
if __name__=="__main__":raise SystemExit(main())
