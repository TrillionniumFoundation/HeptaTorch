#!/usr/bin/env python3
"""Verify all current Query payloads and complete source transformations."""
import ast,base64,copy,hashlib,json,resource,signal,time,types
from pathlib import Path
ROOT=Path("/dev/shm/heptatorch-query147-root-binding-v1")
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return{k:r[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode()
def parse(b):
 def pairs(rows):
  d={}
  for k,v in rows:need(k not in d,"duplicate key");d[k]=v
  return d
 return json.loads(b,object_pairs_hook=pairs)
def inverse(p):
 old=p["before"]["whole_utf8"].encode();new=p["after"]["whole_utf8"].encode()
 need(pin(old)==ident(p["before"])and pin(new)==ident(p["after"]),"whole endpoints")
 x=old
 for s in p["edits"]:
  a=s.get("before",s.get("before_utf8")).encode();b=s.get("after",s.get("after_utf8")).encode()
  need(pin(x)==s["whole_before"]and x.count(a)==1 and x.index(a)==s["offset"],"whole positioned edit")
  x=x.replace(a,b,1);need(pin(x)==s["whole_after"],"whole forward step")
 need(x==new,"whole forward result")
 for s in reversed(p["edits"]):
  a=s.get("before",s.get("before_utf8")).encode();b=s.get("after",s.get("after_utf8")).encode()
  need(pin(x)==s["whole_after"]and x.count(b)==1 and x.index(b)==s["offset"],"whole reverse position")
  x=x.replace(b,a,1);need(pin(x)==s["whole_before"],"whole reverse step")
 need(x==old,"whole reverse result")
 return old,new
def definitions(raw):
 text=raw.decode();tree=ast.parse(raw);lines=text.splitlines(keepends=True)
 return{n.name:"".join(lines[n.lineno-1:n.end_lineno]).encode()for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(90)
 t=time.monotonic();cpu=time.process_time()
 ledger_raw=(ROOT/"DELIVERY_LEDGER.original.json").read_bytes()
 need(pin(ledger_raw)==dict(bytes=28932,sha256="9fab673b37866f80ae02a6850902e1b097c098cfb3106f00bea5c2bfe7ff6d10"),"whole original62 ledger")
 ledger=parse(ledger_raw);index={r["name"]:r for r in ledger["files"]}
 records={}
 for p in sorted(ROOT.rglob("*.json")):
  name=str(p.relative_to(ROOT))
  if name in index:records[name]=p.read_bytes()
 p=ROOT/"materializer/MATERIALIZE.py";records["materializer/MATERIALIZE.py"]=p.read_bytes()
 for name,b in records.items():
  r=index[name];need(pin(b)==ident(r),"exact frozen input "+name)
  need(hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==r["git_sha"],"Git identity "+name)
 need(len(records)==14,"all14 explicit read inputs")
 asset=parse(records["materializer/QUERY_ASSETS.json"]);extra=parse(records["materializer/QUERY_ANCILLARY.json"])
 request=parse(records["materializer/REQUEST.json"]);launch=parse(records["materializer/LAUNCH.template.json"])
 need(pin(records["materializer/MATERIALIZE.py"])==ident(request["controller"]),"actual materializer declaration")
 need(pin(records["materializer/QUERY_ASSETS.json"])==ident(request["asset_bundle"])and pin(records["materializer/QUERY_ANCILLARY.json"])==ident(request["ancillary_bundle"]),"both complete bundles")
 need(request["output"]==asset["output"]==extra["output"],"same create-only logical output")
 need(request["resource"]==dict(cpu_seconds=15,memory_max_bytes=536870912,timeout_seconds=30),"unchanged original bounds")
 need(launch["host"]=="ai395"and launch["memory_max_bytes"]==536870912 and launch["timeout_seconds"]==35 and launch["nice"]==19,"unchanged original launcher")
 need(launch["args"][3]==request["controller"]["path"]and launch["args"][-1]==pin(records["materializer/REQUEST.json"])["sha256"],"whole actual request launch")
 values={};asts=[]
 for f in asset["files"]+extra["files"]:
  p=Path(f["path"]);need(p==Path(request["output"])/f["name"]and ".."not in p.parts and f["name"]not in values,"closed exact output")
  b=f["utf8"].encode()if f["encoding"]=="utf-8"else base64.b64decode(f["data_base64"],validate=True)
  need(pin(b)==ident(f),"whole payload "+f["name"]);values[f["name"]]=b
  if p.suffix==".py":compile(ast.parse(b,filename=str(p)),str(p),"exec");asts.append(f["name"])
 need(len(asset["files"])==22 and len(extra["files"])==5 and len(values)==27 and len(asts)==8,"complete original27/8AST")
 need(sum(f["bytes"]for f in asset["files"])==884724,"whole22 byte total")
 invs={}
 for name,count,target in[
  ("WHOLE_INTEGRATION_INVERSE.json",46,"query-page-cursor-v1/PAGE_CURSOR_QUERY_INTEGRATION.py"),
  ("WHOLE_TASK_INVERSE.json",22,"query-page-cursor-v1/PAGE_CURSOR_QUERY_GROUP_TASK.py"),
  ("WHOLE_MODEL_INVERSE.json",3,"query-page-cursor-v1/inputs/PAGE_CURSOR_WHOLE_SSA_CONTROL.py")]:
  p=parse(values[name]);need(len(p["edits"])==count,"complete original inverse count")
  before,after=inverse(p);need(after==values[target],"whole source payload binding")
  invs[name]=dict(edits=count,before=pin(before),after=pin(after),whole_forward_inverse=True)
 p=parse(values["WHOLE_MODEL_INVERSE.json"])["factory_source_inverse"]
 before,after=inverse(p);need(len(p["edits"])==14 and after==values["query-page-cursor-v1/inputs/CURRENT_QUERY_SSA_FACTORY.py"],"all14 factory transformations")
 invs["factory"]=dict(edits=14,before=pin(before),after=pin(after),whole_forward_inverse=True)
 p=parse(records["materializer/MATERIALIZER_WHOLE_INVERSE.json"]);before,after=inverse(p)
 need(len(p["edits"])==9 and after==records["materializer/MATERIALIZE.py"],"entire materializer inverse")
 old_defs,new_defs=definitions(before),definitions(after)
 need(set(old_defs)==set(new_defs),"same materializer definitions")
 helpers=[n for n in old_defs if n!="main"]
 need(len(helpers)==10 and all(old_defs[n]==new_defs[n]for n in helpers),"all ten original materializer helpers")
 invs["materializer"]=dict(edits=9,before=pin(before),after=pin(after),whole_forward_inverse=True)
 for name,count in[("prepared/INTEGRATION_DIRECT_INVERSE.json",10),("prepared/TASK_DIRECT_INVERSE.json",4),("prepared/SOURCE_QUERY_CALL_DIRECT_INVERSE.json",1)]:
  p=parse(records[name]);before,after=inverse(p);need(len(p["edits"])==count,"direct transformation count")
  invs[name]=dict(edits=count,before=pin(before),after=pin(after),whole_forward_inverse=True)
 cumulative=parse(values["WHOLE_INTEGRATION_INVERSE.json"]);direct=parse(records["prepared/INTEGRATION_DIRECT_INVERSE.json"])
 need(direct["after"]==cumulative["after"]and direct["edits"]==cumulative["edits"][-10:],"all original integration edits retained")
 cumulative=parse(values["WHOLE_TASK_INVERSE.json"]);direct=parse(records["prepared/TASK_DIRECT_INVERSE.json"])
 need(direct["after"]==cumulative["after"]and direct["edits"]==cumulative["edits"][-4:],"all original task edits retained")
 prior=parse(values["PRIOR_QUERY_ASSET_UNIT_BINDING.json"]);same=0;derived=0;old=0
 for f in asset["files"]:
  if f["previous"]is None:continue
  old+=1;need(f["previous"]==prior["assets"][f["name"]],"complete original artifact identity")
  if f["same_bytes"]:need(pin(values[f["name"]])==ident(f["previous"]),"entire unchanged original artifact");same+=1
  else:derived+=1
 need(old==17 and same==14 and derived==3,"original17 exact partition")
 source=parse(records["prepared/SOURCE_QUERY_CALL_DIRECT_INVERSE.json"])
 need(source["edits"][0]["label"]=="pass genuine shared current physical context to full Query layer","explicit shared SOURCE context")
 before_request=parse(records["materializer/REQUEST_WHOLE_ENDPOINT_INVERSE.json"])
 for key in("before","after"):
  r=before_request[key];need(pin(r["whole_utf8"].encode())==ident(r),"whole request endpoint inverse")
 need(before_request["after"]["whole_utf8"].encode()==records["materializer/REQUEST.json"],"whole current request")
 need(parse(before_request["before"]["whole_utf8"])["resource"]==request["resource"],"original materialization bounds retained")
 local=parse(records["controls/QUERY_BINDING_LOCAL_CONTROLS.json"])
 need(local["status"]=="PASS_COMPLETE110_CURRENT_MODEL_INVERSE_AND_EXACT_METADATA_CONTROLS_ONLY"and local["full_function_count"]==4470 and len(local["actual_local_source_reads"])==110,"actual complete source construction result")
 need(len(local["factory_refusals"])==12 and len(local["collector_metadata_refusals"])==6 and all(r["rejected"]for r in local["factory_refusals"]+local["collector_metadata_refusals"]),"all original factory and metadata refusals")
 pre=parse(records["materializer/PREWRITE_CHECKS.json"])
 need(len(pre["negative_controls"])==4 and all(r["rejected"]for r in pre["negative_controls"]),"four original prewrite refusals")
 report=dict(schema="heptatorch.current110.query147.root-complete-binding-review.v1",status="PASS_COMPLETE_PAYLOAD_AND_SOURCE_INVERSE_REPLAY",complete_Git_delivery_files=62,local_inputs_whole_read=14,payload_files=27,asset_files=22,asset_bytes=884724,whole_Python_AST_compiled=asts,whole_inverse_replays=invs,original_materializer_helpers_unchanged=helpers,original_asset_partition=dict(total=17,unchanged=14,derived=3,added=5),original_resources=request["resource"],actual_local_controller_results=dict(factory_refusals=12,metadata_refusals=6,prewrite_refusals=4),materialization_run_by_this_reader=False,full_original_query_groups_executed=False,full_SOURCE_admission=None,original32_admission=None,cpu_seconds=time.process_time()-cpu,elapsed_seconds=time.monotonic()-t,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
 with(ROOT/"ROOT_REPORT.json").open("xb")as f:f.write(enc(report))
 print(json.dumps({k:report[k]for k in("status","payload_files","asset_files","asset_bytes","cpu_seconds","elapsed_seconds")},sort_keys=True))
if __name__=="__main__":main()
