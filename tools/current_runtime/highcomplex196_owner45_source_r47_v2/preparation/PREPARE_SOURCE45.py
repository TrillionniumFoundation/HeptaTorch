"""Create-only full control closure, AST and original structural preflight; no HIA execution."""
import argparse,ast,base64,concurrent.futures,copy,hashlib,json,os,re,resource,sys,time,traceback,types,zlib
from pathlib import Path
TRANSPORT={"bytes":5683080,"sha256":"0889daa89272607d7b6e8b029c117a41a70e52f799e315c524c7a9c048cb311c"}
BASE="/home/qian-qi/HeptaTorch-work/r47-highrank-complex196-desktop-precision-v1/ef9b/candidate"
INDEX="/home/qian-qi/HeptaTorch-work/r47-highrank-complex196-desktop-precision-v1/ef9b/STATIC_SOURCE_INDEX.original.json"
MANIFEST={"bytes":10575,"sha256":"e8ffaf0c70e422fd5d8b3b1a2c0c249db0b9052d233f1815bbccf3a29748059a"}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 b=b if type(b)is bytes else enc(b);p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 need(not p.exists()and not any(x.is_symlink()for x in(p,*p.parents)),"fresh ordinary preparation output")
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"full write/readback");return dict(path=str(p),**pin(b))
def packed(p,v):
 b=enc(v);z=zlib.compress(b,6);need(zlib.decompress(z)==b,"whole structural proof compression")
 return dict(file=put(p,z),decoded=pin(b))
def replay_counter_records(pre,out,S):
 """Read-only replay of the exact current comparison block, never an HIA model."""
 old_raw=pre["core_fixed"]["PARENT_MODELS.json.zlib.b64"];parent=json.loads(pre["core_fixed"]["PARENT_REPORT.json"])
 old_z=base64.b64decode(old_raw.strip(),validate=True);need(pin(old_z)=={k:parent["model_proof"]["file"][k]for k in("bytes","sha256")},"complete original proof")
 old_dec=zlib.decompress(old_z);need(pin(old_dec)==parent["model_proof"]["decoded"],"complete original decoded proof")
 old=json.loads(old_dec)["owner"]
 current_path=Path("/home/qian-qi/HeptaTorch-work/r47-highrank-complex196-desktop-precision-v1/source45-proposal-v1/full-semantic-core/COMPLETE_ORIGINAL_OWNER_CURRENT_RESULT.json.zlib")
 current_pin={"bytes":330942,"sha256":"9f1f07492048349abdfdb0edb719d6b5165179fdaace25cdeb09c0af13df7886"}
 current_z=S.read(current_path,current_pin);pre["inputs"][str(current_path)]=current_pin
 z=zlib.decompressobj();current_raw=z.decompress(current_z,64000000)
 need(z.eof and not z.unused_data and not z.unconsumed_tail,"complete bounded recorded current result")
 current=json.loads(current_raw)
 tree=ast.parse(pre["fixed"]["FULL_SEMANTIC_CORE.py"]);functions=[n for n in ast.walk(tree)if isinstance(n,ast.FunctionDef)and n.name=="counters"]
 need(len(functions)==1,"one complete current counter comparator")
 code=compile(ast.fix_missing_locations(ast.Module(body=[copy.deepcopy(functions[0])],type_ignores=[])),"<exact-current-counter-comparator>","exec")
 removed={};prior=copy.deepcopy(old);now=copy.deepcopy(current)
 for name in("runtime","spec","full_function_inverses","complete_real_helpers"):
  removed[name]=dict(before=prior.pop(name),after=now.pop(name))
 def run(candidate):
  ns=dict(copy=copy,re=re,need=need,old_owner=old,frows=pre["context"]["S38"]["functions"],counter_changes=[],PRIVATE_RELEASE="unifiedhalf2876_previous_tensor_row_release",RELEASE="ua2019_tensor_row_release",LOCAL_GETW="r43_local_getw_scan3920v1_04")
  exec(code,ns);value=copy.deepcopy(candidate);ns["counters"](value,prior,"")
  need(value==prior,"complete non-source result after exact checked counter relations")
  return ns["counter_changes"]
 changes=run(now);negatives=[]
 def reject(label,mutate):
  value=copy.deepcopy(now);mutate(value)
  try:run(value)
  except AssertionError as e:negatives.append(dict(label=label,error_type=type(e).__name__,error=str(e)));return
  raise AssertionError("mutated record accepted: "+label)
 reject("root-first first event gains an impossible block",lambda x:x["named_cases"][0]["lifecycles"][2].__setitem__("steps",x["named_cases"][0]["lifecycles"][2]["steps"]+1))
 reject("view-first first event loses one checked block",lambda x:x["named_cases"][0]["lifecycles"][0].__setitem__("steps",x["named_cases"][0]["lifecycles"][0]["steps"]-1))
 reject("extra graph lifecycle call",lambda x:x["graph_lifecycles"][0]["calls"].__setitem__("dptr",x["graph_lifecycles"][0]["calls"]["dptr"]+1))
 reject("error state changed",lambda x:x["lifecycles"][0]["events"][0].__setitem__("error",9))
 reject("root-first release order reversed",lambda x:x["named_cases"][0]["lifecycles"][2]["order"].reverse())
 reject("named memory identity changed",lambda x:x["named_cases"][0]["lifecycles"][1]["events"][0]["state"].__setitem__("sha256","0"*64))
 need(len(negatives)==6 and len(changes)==42,"all exact recorded counter relations and six rejection controls")
 proof=dict(schema="r47.owner45.recorded-counter-comparison-preflight.v1",status="PASS_COMPLETE_RECORDED_COUNTER_RELATIONS_AND_SIX_REJECTIONS",scope="Recorded original/new results only; four complete source metadata fields are preserved separately and their full relation remains required in SOURCE",current_compressed=current_pin,current_decoded=pin(current_raw),original_compressed=pin(old_z),original_decoded=pin(old_dec),four_complete_source_metadata_fields=removed,whole_exact_counter_function=ast.get_source_segment(pre["fixed"]["FULL_SEMANTIC_CORE.py"].decode(),functions[0]),counter_changes=changes,negative_controls=negatives,all_other_result_values_unchanged=True,HIA_executed=False,model_reexecuted=False,SOURCE_qualification=None)
 return packed(out/"COMPLETE_RECORDED_COUNTER_PREFLIGHT.json.zlib",proof)

def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"strict isolated flags")
 ap=argparse.ArgumentParser();ap.add_argument("--transport",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);q=ap.parse_args()
 out=q.output.absolute();out.mkdir(parents=True,exist_ok=False);start=time.monotonic_ns();cpu=time.process_time_ns()
 R=dict(schema="r47.owner45.complete-control-and-structure.preparation.v1",status="STARTING",HIA_executed=False,original196_reexecuted=False,SOURCE_qualification=None,compiler_executed=False,native_executed=False)
 phase="transport"
 try:
  raw=q.transport.read_bytes();need(pin(raw)==TRANSPORT,"complete fixed transport");T=json.loads(raw);dest=Path(T["output_root"])
  need(T["schema"]=="r47.owner45.create-only-control-transport.v1"and not dest.exists(),"one fresh complete control package")
  rows=T["files"];need(len(rows)==65,"all65 exact controls");dest.mkdir(parents=True)
  jobs=[]
  for n,row in rows.items():
   rel=Path(n);need(not rel.is_absolute()and str(rel)==n and all(x not in(".","..")for x in rel.parts),"relative control member")
   value=row["whole_utf8"].encode();need(pin(value)=={k:row[k]for k in("bytes","sha256")},"whole source control identity");jobs.append((n,value))
  need(len({n for n,_ in jobs})==65,"unique package output names")
  def one(job):
   n,value=job;return n,put(dest/n,value)
  with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:materialized=dict(pool.map(one,jobs))
  ast_rows=[]
  for n,value in jobs:
   need((dest/n).read_bytes()==value,"complete post-materialization bytes")
   if n.endswith(".py"):ast.parse(value,n);compile(value,n,"exec");ast_rows.append(dict(name=n,**pin(value)))
  phase="whole original physical parent and logical45 structure"
  S=types.ModuleType("_owner45_preparation_source");S.__file__=str(dest/"SOURCE.py");exec(compile((dest/"SOURCE.py").read_bytes(),S.__file__,"exec"),S.__dict__)
  pre=S.load_inputs(dest,Path(BASE),Path(INDEX),MANIFEST["sha256"])
  structural=S.original_physical_checks(pre)
  phase="all190 original196 model record binding"
  owner=S.bind_completed_owner196(pre)
  phase="exact recorded current Owner comparison with six negative controls"
  counter_preflight=replay_counter_records(pre,out,S)
  op=put(out/"COMPLETE_ORIGINAL196_MODEL_BINDING.json",owner)
  cp=put(out/"COMPLETE_COMPONENT_RELATION.json",pre["context"]["composition"])
  sp=packed(out/"COMPLETE_STRUCTURAL_PREFLIGHT.json.zlib",structural)
  for path,expected in pre["inputs"].items():S.read(path,expected)
  need(not any(n=="torch"or n.startswith("torch.")for n in sys.modules),"no Torch import")
  R.update(status="PASS_COMPLETE_CONTROLS_AST_AND_LOGICAL45_PREFLIGHT",package=str(dest),files=materialized,ast=ast_rows,control_manifest=MANIFEST,logical_runtime=pre["context"]["composition"]["physical_runtime"],counts=pre["context"]["counts"],original64_and14=True,all4459_and4487_SSA2047_and_CFG=True,source45_component_relation=cp,structural_proof=sp,original196_record_binding=op,recorded_counter_preflight=counter_preflight,all_inputs=pre["inputs"],all_inputs_unchanged=True,physical_candidate110_materialized=False,only_frozen_parent110_physically_read=True)
 except BaseException as e:R.update(status="FAIL_COMPLETE_CONTROLS_AST_AND_LOGICAL45_PREFLIGHT",phase=phase,error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
 finally:
  R.update(elapsed_ns=time.monotonic_ns()-start,cpu_ns=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
  rp=put(out/"REPORT.json",R);hp=put(out/"HANDOFF.json",dict(status=R["status"],report=rp,source_gate_qualification=None,native_qualification=None))
  print(json.dumps(dict(status=R["status"],handoff=hp),sort_keys=True),flush=True)
 return 0 if R["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
