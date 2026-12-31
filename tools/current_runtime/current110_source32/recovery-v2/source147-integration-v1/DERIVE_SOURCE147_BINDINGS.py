#!/usr/bin/env python3
"""Build explicit SOURCE147 locations while preserving every original input row."""
import ast,copy,hashlib,json
from pathlib import Path
ROOT=Path(__file__).parent
OLD=ROOT/"original-v2/stage";OUT=ROOT/"prepared"
H="/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1"
R="/heptatorch/current110-source147-inputs-v1"
STAGE=H+"/r56-current110-source147-controls-v1"
INPUTROOT=H+"/r56-current110-source147-inputs-v1"
PROPOSAL=H+"/r56-current110-source147-proposal-v1"
ACTUAL=H+"/r56-current110-source147-actual-v1"
NAME="r56-current110-source147-ci-v1"
UNIT="heptatorch-r47-c188-"+NAME+"-followupv2.service"
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def ident(v):return{k:v[k]for k in("bytes","sha256")}
def row(p,b):return dict(path=str(p),**pin(b))
def read(p):return(ROOT/p).read_bytes()
def parse(p):return json.loads(read(p))
def rows(v):
 if type(v)is dict:
  if {"path","bytes","sha256"}<=set(v):
   need(type(v["path"])is str and v["path"].startswith("/")and type(v["bytes"])is int and v["bytes"]>=0 and type(v["sha256"])is str and len(v["sha256"])==64,"complete absolute declared row")
   yield{k:v[k]for k in("path","bytes","sha256")}
  for x in v.values():yield from rows(x)
 elif type(v)is list or type(v)is tuple:
  for x in v:yield from rows(x)
def inverse(name,before,after,changes):
 proof=dict(schema="heptatorch.current110.source147.whole-metadata-relation.v1",name=name,
  before=dict(**pin(before),whole_utf8=before.decode()),after=dict(**pin(after),whole_utf8=after.decode()),
  explicit_changes=changes,full_SOURCE_admission=None,original32_admission=None)
 (OUT/(name+".whole_inverse.json")).write_bytes(enc(proof))
def build_inputs():
 old=parse("original-v2/stage/IO_BINDINGS.json");q=parse("prepared/CURRENT_STATIC_REQUEST.json")
 core=parse("components/core147/CURRENT_ASSETS.json");qc=parse("query147/materializer/PRODUCER_CONTRACT.json")
 qb=parse("query147/materializer/EXPECTED_QUERY_ASSET_UNIT_BINDING.json")
 packet=parse("query147/prepared/PAGE_CURSOR_QUERY_INPUTS.json")
 original_packet=parse("original-v2/installer/ORIGINAL_PACKET.json")["request"]
 aliases=parse("original-v2/original-io/READ_ALIASES.json")
 historical={x["logical"]["path"]:x["actual"]for x in aliases["aliases"]}
 original_actual={x["path"]:x for x in original_packet["fixed_inputs"]}
 need(len(old["current_inputs"])==old["current_input_count"]==1192 and sum(x["bytes"]for x in old["current_inputs"])==365524717,"complete original1192 input population")
 declared={};sources={}
 def add(r,why):
  r={k:r[k]for k in("path","bytes","sha256")};p=r["path"]
  if p==STAGE or p.startswith(STAGE+"/"):return
  need(p not in declared or declared[p]==r,"one whole declared identity "+p)
  declared[p]=r;sources.setdefault(p,[]).append(why)
 for r in old["current_inputs"]:add(r,"original1192")
 for label,v in(("static_request",q),("Core53",core),("Query_packet",packet),("Query_binding",qb),
   ("Query_current116",qc["current_fixed_read_rows"]),("Query27",qc["all27_rows"])):
  for r in rows(v):add(r,label)
 # The original Query metadata also contains inert historical provenance.
 # Only the complete producer read set is admitted; no native or provenance path is added.
 for r in qc["all27_rows"].values():add(r,"actual_Query27")
 add(qc["expected_binding"],"actual_Query_binding")
 local_payloads={};copies={}
 def payload(logical,local_name):
  b=read(local_name);r=row(logical,b);add(r,"whole_new_payload")
  local_payloads[logical]=dict(input=r,local_name=local_name)
 def copy_source(logical,expected):
  same=[r for r in original_packet["fixed_inputs"]if ident(r)==ident(expected)]
  need(same,"complete original donor exists "+logical)
  # The original unified endpoint is the preferred source domain, not an arbitrary current mirror.
  preferred=[r for r in same if "/r54-unified-matching-copy-phase64-source110-v1/candidate/"in r["path"]]
  donor=sorted(preferred or same,key=lambda r:r["path"])[0]
  add(donor,"whole_byte_copy_donor");add(dict(path=logical,**ident(expected)),"exact_alias_copy")
  copies[logical]=dict(input=dict(path=logical,**ident(expected)),source=donor)
 for name in("PROFILE.json","SOURCE_INDEX.json","ORIGIN_SOURCE_INDEX.json","MEMBER_PATH_MAP.json"):
  payload(R+"/"+name,"query147/metadata/"+name)
 for name,local in {
  "CURRENT110_PHYSICAL_GATE.py":"components/CURRENT110_PHYSICAL_GATE.py",
  "CURRENT110_OWNER_SEMANTIC_BRIDGE.py":"components/semantic/CURRENT110_OWNER_SEMANTIC_BRIDGE.py",
  "COMPLETE_SOURCE_RELATION.json":"components/semantic/outputs/COMPLETE_SOURCE_RELATION.json",
  "CURRENT_SEMANTIC_VIEW.hepta":"components/semantic/outputs/CURRENT_SEMANTIC_VIEW.hepta",
  "OWNER147_UNION_SPEC.json":"components/semantic/outputs/OWNER147_UNION_SPEC.json",
  "ADJOINT_CURRENT147_RELATION.py":"components/adjoint/ADJOINT_CURRENT147_RELATION.py",
  "COMPLETE_OWNER147_RETURNED.json.zlib":"components/owner/outputs/original/result/COMPLETE_OWNER147_RETURNED.json.zlib",
  "COMPLETE_OWNER134_TO147_DIFFERENCE.json.zlib":"components/owner/COMPLETE_OWNER134_TO147_DIFFERENCE.json.zlib",
  "OWNER147_CHAIN_RELATION.py":"components/owner/OWNER147_CHAIN_RELATION.py",
  "PRIOR_UNIFIED_STATIC_REQUEST.json":"original-v2/stage/CURRENT_STATIC_REQUEST.json",
  "PRIOR_AI_SOURCE_IO.py":"original-v2/stage/AI_SOURCE_IO.py",
  "PRIOR_IO_BINDINGS.json":"original-v2/stage/IO_BINDINGS.json",
 }.items():payload(R+"/"+name,local)
 previous_row=next(r for r in rows(core)if r["path"]==R+"/PREVIOUS_PHYSICAL_1cf8.hepta")
 copy_source(previous_row["path"],previous_row)
 oldstage=old["stage_root"]
 for p in sorted(OLD.iterdir()):
  need(p.is_file()and not p.is_symlink(),"complete original27 controls")
  payload(oldstage+"/"+p.name,p.relative_to(ROOT).as_posix())
 need(len(list(OLD.iterdir()))==27,"all27 original stage inputs")
 need(all(declared[x["path"]]==x for x in old["current_inputs"]),"every original1192 row retained byte-for-byte")
 mappings=[]
 for logical in sorted(set(local_payloads)|set(copies)):
  r=declared[logical]
  need(logical not in historical,"new alias does not alter any original1046 alias")
  if logical.startswith(R+"/"):suffix="current/"+logical[len(R)+1:]
  else:
   need(logical.startswith(oldstage+"/"),"only explicit prior stage and current virtual aliases")
   suffix="history/original-v2/"+logical[len(oldstage)+1:]
  actual=dict(path=INPUTROOT+"/"+suffix,**ident(r))
  mappings.append(dict(logical=r,actual=actual,whole_bytes_equal=True))
  (local_payloads.get(logical)or copies[logical])["output"]=actual
 need(len({x["actual"]["path"]for x in mappings})==len(mappings),"unique exact new physical targets")
 d=dict(schema="heptatorch.current110.source147.explicit-current-file-aliases.v1",input_root=INPUTROOT,
  aliases=mappings,all_original1192_rows_retained=True,full_SOURCE_admission=None)
 db=enc(d);OUT.mkdir(exist_ok=True);(OUT/"CURRENT_LOCATION_ALIASES.json").write_bytes(db)
 new=copy.deepcopy(old)
 new.update(current_inputs=[declared[p]for p in sorted(declared)],current_input_count=len(declared),
  current_input_bytes=sum(r["bytes"]for r in declared.values()),stage_root=STAGE,source_output=PROPOSAL,
  actual_output=ACTUAL,current_endpoint=qc["current_endpoint"],
  current_location_aliases=row(INPUTROOT+"/CURRENT_LOCATION_ALIASES.json",db))
 for role,r in new["model_relocation"].items():
  name=Path(r["path"]).name
  need(pin((OLD/name).read_bytes())==ident(r),"complete original relocation control")
  r["path"]=STAGE+"/"+name
 new["original_query"]=qb["assets"]["query-page-cursor-v1/PAGE_CURSOR_QUERY_INTEGRATION.py"]
 new["original_ssa"]=qb["assets"]["query-page-cursor-v1/inputs/PAGE_CURSOR_WHOLE_SSA_CONTROL.py"]
 new["query_controller_relation"]["original_model"]=qb["assets"]["query-page-cursor-v1/inputs/ORIGINAL_QUERY_WHOLE_SSA.py"]
 new["query_controller_relation"]["whole_inverse"]=qb["whole_control_inverses"]["WHOLE_MODEL_INVERSE.json"]
 newraw=enc(new);(OUT/"IO_BINDINGS.json").write_bytes(newraw)
 changes=[k for k in old if old[k]!=new[k]]+["current_location_aliases"]
 inverse("IO_BINDINGS.json",read("original-v2/stage/IO_BINDINGS.json"),newraw,changes)
 selected={x["logical"]["path"]:x["actual"]for x in mappings}
 actual_required=dict(original_actual)
 for r in declared.values():
  a=selected.get(r["path"],historical.get(r["path"],r))
  if a["path"].startswith(INPUTROOT+"/"):continue
  need(a["path"]not in actual_required or actual_required[a["path"]]==a,"one complete current physical input")
  actual_required[a["path"]]=a
 result=dict(schema="heptatorch.current110.source147.complete-input-closure.v1",
  original1833_inputs=original_packet["fixed_inputs"],original26_closed_directories=original_packet["closed_directories"],
  all_original1192_rows=old["current_inputs"],current_declared=new["current_inputs"],
  retained_original_current_count=1192,original_input_bytes=365524717,
  added_current_rows=[declared[p]for p in sorted(declared)if p not in {r["path"]for r in old["current_inputs"]}],
  new_current_input_count=len(declared),new_current_input_bytes=new["current_input_bytes"],
  complete_input_sources={p:sources[p]for p in sorted(sources)},
  fixed_existing_inputs=[actual_required[p]for p in sorted(actual_required)],
  new_local_payloads=[local_payloads[p]for p in sorted(local_payloads)],new_exact_copies=[copies[p]for p in sorted(copies)],
  alias_document=row(INPUTROOT+"/CURRENT_LOCATION_ALIASES.json",db),
  query_materialization_report=dict(path=qc["query_output"]+"/MATERIALIZATION_REPORT.json",bytes=42192,sha256="a4d5a1fa878317bbb26800b82029b60247b08ce617a6076dc59017addec98164"),
  original_location_reader_source_preserved=True,no_directory_authority_added=True,full_SOURCE_admission=None,original32_admission=None)
 (OUT/"INPUT_CLOSURE.json").write_bytes(enc(result))
 print(json.dumps({k:result[k]for k in("new_current_input_count","new_current_input_bytes")}|dict(aliases=len(mappings),payloads=len(local_payloads),copies=len(copies),fixed_existing=len(actual_required),settings=pin(newraw)),sort_keys=True))
def build_stage_metadata():
 qc=parse("query147/materializer/PRODUCER_CONTRACT.json");qb=parse("query147/materializer/EXPECTED_QUERY_ASSET_UNIT_BINDING.json")
 oldci=read("original-v2/stage/CURRENT_INPUTS.json");ci=json.loads(oldci)
 names={"core":"FULL_SEMANTIC_CORE_CURRENT.py","core_task":"CORE_GROUP_TASK_CURRENT.py","helper":"CURRENT_TARGET_INTEGRATION.py"}
 for k,n in names.items():ci["modules"][k]=row(STAGE+"/"+n,(OUT/n).read_bytes())
 ci["modules"]["query"]=qb["assets"]["query-page-cursor-v1/PAGE_CURSOR_QUERY_INTEGRATION.py"]
 ci["modules"]["query_task"]=qb["assets"]["query-page-cursor-v1/PAGE_CURSOR_QUERY_GROUP_TASK.py"]
 for k,n in(("source","SOURCE_CURRENT.py"),("support","CURRENT_SOURCE_SUPPORT.py"),("core_assets","CURRENT_ASSETS.json"),("static_request","CURRENT_STATIC_REQUEST.json")):ci[k]=row(STAGE+"/"+n,(OUT/n).read_bytes())
 ci["query_asset_manifest"]=qc["expected_binding"];ci["query_inputs"]=qc["all27_rows"]["PAGE_CURSOR_QUERY_INPUTS.json"];ci["current_endpoint"]=qc["current_endpoint"]
 cib=enc(ci);(OUT/"CURRENT_INPUTS.json").write_bytes(cib);inverse("CURRENT_INPUTS.json",oldci,cib,[k for k in ci if ci[k]!=json.loads(oldci)[k]])
 oldrun=read("original-v2/stage/RUN_SOURCE_INPUTS.json");run=json.loads(oldrun);oldstage=Path(json.loads(read("original-v2/stage/IO_BINDINGS.json"))["stage_root"])
 run["proposal_output"]=PROPOSAL;run["actual_output"]=ACTUAL
 run["io_bindings"]=row(STAGE+"/IO_BINDINGS.json",(OUT/"IO_BINDINGS.json").read_bytes())
 st=run["stage"];st["name"]=NAME;st["unit"]=UNIT
 st["command"]=[STAGE+x[len(str(oldstage)):]if x.startswith(str(oldstage)+"/")else PROPOSAL if x==json.loads(oldrun)["proposal_output"]else x for x in st["command"]]
 runb=enc(run);(OUT/"RUN_SOURCE_INPUTS.json").write_bytes(runb);inverse("RUN_SOURCE_INPUTS.json",oldrun,runb,["proposal_output","actual_output","io_bindings","stage.command","stage.name","stage.unit"])
 original_manifest=parse("original-v2/stage/CONTROL_MANIFEST.json")
 for n in original_manifest["files"]:
  if n in("CURRENT_PHYSICAL_GATE.py","PAGE_CURSOR_QUERY_INPUTS.json"):
   src=ROOT/("components/CURRENT110_PHYSICAL_GATE.py"if n=="CURRENT_PHYSICAL_GATE.py"else"query147/prepared/PAGE_CURSOR_QUERY_INPUTS.json")
   (OUT/n).write_bytes(src.read_bytes())
  elif not(OUT/n).exists():(OUT/n).write_bytes((OLD/n).read_bytes())
 manifest=copy.deepcopy(original_manifest)
 manifest["files"]={n:pin((OUT/n).read_bytes())for n in original_manifest["files"]}
 manifest["explicit_io_settings"]=run["io_bindings"]
 mb=enc(manifest);(OUT/"CONTROL_MANIFEST.json").write_bytes(mb)
 inverse("CONTROL_MANIFEST.json",read("original-v2/stage/CONTROL_MANIFEST.json"),mb,["files","explicit_io_settings"])
 args=parse("original-v2/installer/REQUEST.ready.json")["request"]["outer_args"]
 args=copy.deepcopy(args)
 # Preserve the entire original CLI, changing only the explicitly relocated control path.
 original_args=parse("original-v2/installer/REQUEST.ready.json")["request"]["outer_args"]["args"]
 args["args"]=[STAGE+x[len(str(oldstage)):]if x.startswith(str(oldstage)+"/")else x for x in original_args]
 need(args["args"]==["-I","-S","-B",STAGE+"/RUN_SOURCE_CURRENT.py"],"whole original SOURCE outer CLI")
 args["cwd"]=STAGE;args["idempotency_key"]="heptatorch-r56-current110-source147-full-source-v1"
 need(args["timeout_seconds"]==420 and args["memory_max_bytes"]==2147483648 and args["nice"]==19,"original outer SOURCE budget")
 (OUT/"SOURCE_EXECUTION_ARGS.json").write_bytes(enc(args))
 result=dict(schema="heptatorch.current110.source147.complete-stage27.v1",stage=STAGE,proposal=PROPOSAL,actual=ACTUAL,
  unit=UNIT,files={n:pin((OUT/n).read_bytes())for n in sorted(set(manifest["files"])|{"CONTROL_MANIFEST.json"})},
  source_execution_args=pin(enc(args)),full_SOURCE_admission=None,original32_admission=None)
 need(len(result["files"])==27,"complete original27 control roles");(OUT/"STAGE_MANIFEST_RESULT.json").write_bytes(enc(result));print(json.dumps(dict(count=27,source_launch=pin(enc(args)),current_inputs=pin(cib)),sort_keys=True))
if __name__=="__main__":
 import sys
 need(len(sys.argv)==2 and sys.argv[1]in("inputs","stage"),"explicit ordered derivation phase")
 (build_inputs if sys.argv[1]=="inputs"else build_stage_metadata)()
