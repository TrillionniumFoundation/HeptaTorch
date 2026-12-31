"""Materialize exact current Query source controls and verify whole reversible derivations."""
import argparse,ast,base64,copy,hashlib,json,os,resource,signal,stat,time,types,zlib
from pathlib import Path
def need(value,label):
 if not value:raise AssertionError(label)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(value):return (json.dumps(value,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode()
def pairs(items):
 result={}
 for key,value in items:need(key not in result,"duplicate JSON key");result[key]=value
 return result
def parse(raw):return json.loads(raw,object_pairs_hook=pairs)
def st(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_uid,s.st_gid,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(row):
 p=Path(row["path"]);need(p.is_absolute()and ".."not in p.parts,"absolute non-traversing input")
 parent=os.open("/",os.O_RDONLY|os.O_DIRECTORY|os.O_CLOEXEC)
 try:
  for part in p.parts[1:-1]:
   child=os.open(part,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW|os.O_CLOEXEC,dir_fd=parent);os.close(parent);parent=child
  fd=os.open(p.name,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC,dir_fd=parent)
  try:
   before=os.fstat(fd);need(stat.S_ISREG(before.st_mode)and before.st_nlink==1,"single regular input")
   chunks=[]
   while True:
    chunk=os.read(fd,1048576)
    if not chunk:break
    chunks.append(chunk)
   raw=b"".join(chunks);after=os.fstat(fd);entry=os.stat(p.name,dir_fd=parent,follow_symlinks=False)
   need(st(before)==st(after)==st(entry),"whole nine-field descriptor and directory entry stability")
  finally:os.close(fd)
 finally:os.close(parent)
 need(pin(raw)=={k:row[k]for k in("bytes","sha256")},"whole input pin: "+str(p))
 return raw,st(before)
def put(path,raw):
 p=Path(path);need(type(raw)is bytes,"output bytes");p.parent.mkdir(parents=True,exist_ok=True)
 fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW|os.O_CLOEXEC,0o600)
 try:
  with os.fdopen(fd,"wb",closefd=False)as stream:stream.write(raw);stream.flush();os.fsync(stream.fileno())
 finally:os.close(fd)
 row=dict(path=str(p),**pin(raw));actual,_=read(row);need(actual==raw,"complete output readback");return row
def module(name,raw,path):
 ast.parse(raw,filename=path);m=types.ModuleType(name);m.__file__=path;exec(compile(raw,path,"exec"),m.__dict__);return m
def full_inverse(record):
 before,after=record["before"]["whole_utf8"].encode(),record["after"]["whole_utf8"].encode()
 need(pin(before)=={k:record["before"][k]for k in("bytes","sha256")}and pin(after)=={k:record["after"][k]for k in("bytes","sha256")},"whole inverse endpoints")
 value=before
 for e in record["edits"]:
  old=e.get("before",e.get("before_utf8")).encode();new=e.get("after",e.get("after_utf8")).encode()
  need(pin(value)==e["whole_before"]and value.count(old)==1 and value.index(old)==e["offset"],"complete unique edit before")
  value=value.replace(old,new,1);need(pin(value)==e["whole_after"],"complete edit after")
 need(value==after,"complete forward")
 for e in reversed(record["edits"]):
  old=e.get("before",e.get("before_utf8")).encode();new=e.get("after",e.get("after_utf8")).encode()
  need(pin(value)==e["whole_after"]and value.count(new)==1,"complete unique reverse")
  value=value.replace(new,old,1);need(pin(value)==e["whole_before"],"complete reverse before")
 need(value==before,"whole reverse")
 return before,after
def main():
 p=argparse.ArgumentParser();p.add_argument("--request",required=True);p.add_argument("--request-sha256",required=True);a=p.parse_args()
 started=time.monotonic();cpu=time.process_time();resource.setrlimit(resource.RLIMIT_CPU,(15,15));signal.alarm(30)
 raw=Path(a.request).read_bytes();need(hashlib.sha256(raw).hexdigest()==a.request_sha256,"request whole pin")
 q=parse(raw);need(q["schema"]=="r54.c8fd.query-source-materialization.request.v1","request schema")
 need(q["resource"]==dict(cpu_seconds=15,timeout_seconds=30,memory_max_bytes=536870912),"original bounded materialization")
 seen={}
 def bind(row):
  value,stamp=read(row);need(row["path"]not in seen or seen[row["path"]]==dict(row=row,stat=stamp),"same repeated source")
  seen[row["path"]]=dict(row=row,stat=stamp);return value
 bind(dict(path=a.request,**pin(raw)));need(q["controller"]["path"]==__file__,"actual controller");bind(q["controller"])
 asset=parse(bind(q["asset_bundle"]));extra=parse(bind(q["ancillary_bundle"]))
 need(asset["schema"]=="r54.c8fd.complete-query-source-assets.v1"and extra["schema"]=="r54.c8fd.query-source-ancillary-assets.v1","two full bundles")
 need(asset["output"]==extra["output"]==q["output"]and asset["asset_count"]==22 and len(asset["files"])==22 and len(extra["files"])==5,"exact target and full assets")
 need(asset["full_SOURCE_admission"]is None and extra["full_SOURCE_admission"]is None,"prepared source only")
 out=Path(q["output"]);need(out.is_absolute()and not out.exists(),"new isolated create-only directory")
 files=asset["files"]+extra["files"];values={}
 for f in files:
  target=Path(f["path"]);need(target==out/f["name"]and ".."not in target.parts and f["name"]not in values,"exact unique non-traversing destination")
  value=f["utf8"].encode()if f["encoding"]=="utf-8"else base64.b64decode(f["data_base64"],validate=True)
  need(pin(value)=={k:f[k]for k in("bytes","sha256")},"all complete bundle bytes")
  values[f["name"]]=value
 need(len(values)==27 and sum(f["bytes"]for f in asset["files"])==884724,"complete27 files/22 assets")
 prefix="query-page-cursor-v1/";inputs=prefix+"inputs/"
 prior=parse(values["PRIOR_QUERY_ASSET_UNIT_BINDING.json"])
 need(prior["asset_count"]==17 and prior["complete_decoded_bytes"]==290090 and len(prior["assets"])==17,"complete original17 binding")
 transforms={"PAGE_CURSOR_QUERY_INTEGRATION.py":("WHOLE_INTEGRATION_INVERSE.json",46),"PAGE_CURSOR_QUERY_GROUP_TASK.py":("WHOLE_TASK_INVERSE.json",22),"inputs/PAGE_CURSOR_WHOLE_SSA_CONTROL.py":("WHOLE_MODEL_INVERSE.json",3)}
 inverse_rows={}
 for suffix,(name,count)in transforms.items():
  inv=parse(values[name]);need(len(inv["edits"])==count,"complete edit count")
  before,after=full_inverse(inv);need(after==values[prefix+suffix],"entire executed code equals inverse")
  need(pin(before)=={k:prior["assets"][prefix+suffix][k]for k in("bytes","sha256")},"whole actual-v5 original control")
  inverse_rows[prefix+suffix]=dict(before=pin(before),after=pin(after),edits=count,whole_forward_inverse=True)
 factory_inverse=parse(values["WHOLE_MODEL_INVERSE.json"])["factory_source_inverse"]
 need(len(factory_inverse["edits"])==14,"all fourteen exact original and current factory edits")
 factory_before,factory_after=full_inverse(factory_inverse)
 need(pin(factory_before)==dict(bytes=7914,sha256="2d49d8971eb5c7297a011786958b23b98d791944918c4c3c468c63008f8a5786")
  and factory_after==values[inputs+"CURRENT_QUERY_SSA_FACTORY.py"],"whole original-to-current source factory inverse")
 old_count=0;same=0
 for f in asset["files"]:
  if f["previous"]is None:continue
  old_count+=1;need(f["previous"]==prior["assets"][f["name"]],"whole original artifact row")
  changed=f["name"]in inverse_rows;need(f["same_bytes"]is(not changed),"unchanged/derived partition")
  if not changed:need(pin(values[f["name"]])=={k:f["previous"][k]for k in("bytes","sha256")},"whole unchanged original asset");same+=1
 need(old_count==17 and same==14,"all original17, exactly3 derived and14 unchanged")
 need(values[inputs+"ORIGINAL_QUERY_WHOLE_SSA.py"]==parse(values["WHOLE_MODEL_INVERSE.json"])["before"]["whole_utf8"].encode(),"complete original model separately retained")
 ast_rows=[]
 for f in files:
  if f["path"].endswith(".py"):
   tree=ast.parse(values[f["name"]],filename=f["path"]);compile(tree,f["path"],"exec")
   ast_rows.append(dict(name=f["name"],pin=pin(values[f["name"]]),whole_AST_and_compile=True))
 packet=parse(values["PAGE_CURSOR_QUERY_INPUTS.json"]);page=packet["page_inputs"]
 I=module("_materialized_c8fd_query",values[prefix+"PAGE_CURSOR_QUERY_INTEGRATION.py"],str(out/prefix/"PAGE_CURSOR_QUERY_INTEGRATION.py"))
 need(packet["current_endpoint"]=={k:I.K[k]for k in("source_index","original_index","member_path_map")},"exact canonical current endpoint")
 need(packet["stage_name"]=='r56-current110-source147-ci-v1'and packet["unit"]==I.K["unit"]=='heptatorch-r47-c188-r56-current110-source147-ci-v1-followupv2.service',"exact original supervisor unit rule")
 need(packet["resource"]==dict(timeout_seconds=180,memory_max_bytes=2147483648)and packet["full_SOURCE_admission"]is None,"no new SOURCE allowance or qualification")
 T=module("_materialized_c8fd_query_task",values[prefix+"PAGE_CURSOR_QUERY_GROUP_TASK.py"],str(out/prefix/"PAGE_CURSOR_QUERY_GROUP_TASK.py"))
 old_task=parse(values["WHOLE_TASK_INVERSE.json"])["before"]["whole_utf8"].encode()
 old_tail=old_task[old_task.index(b"class QueryGroupTask:"):].replace(b"heptatorch-r47-c188-page-cursor-current47-source-v5-followupv2.service",I.K["unit"].encode())
 old_map_guard=b'  need(path_map["original_source_index"]==endpoint["source_index"]and path_map["original_origin_index"]==endpoint["original_index"],"canonical current endpoint references")\n  aliases={endpoint["source_index"]["path"]:(endpoint["source_index"],path_map["original_index_bytes"]),\n   endpoint["original_index"]["path"]:(endpoint["original_index"],path_map["original_origin_index_bytes"])}'
 new_map_guard=b'  need(endpoint==MATCHING_SOURCE_LINEAGE["current_endpoint"]\n   and set(path_map)=={"schema","original_source_index","canonical_profile","members","full_SOURCE_admission"}\n   and path_map["schema"]=="heptatorch.current110.ci-source110-logical-path-map.v1"\n   and path_map["original_source_index"]=={k:endpoint["original_index"][k]for k in("bytes","sha256")}\n   and path_map["canonical_profile"]=={k:MATCHING_SOURCE_LINEAGE["canonical_profile"][k]for k in("bytes","sha256")}\n   and len(path_map["members"])==110 and path_map["full_SOURCE_admission"]is None,\n   "all exact current canonical endpoint references")\n  aliases={endpoint[name]["path"]:(endpoint[name],endpoint[name])for name in("source_index","original_index")}'
 need(old_tail.count(old_map_guard)==1,"one original collection map guard")
 old_tail=old_tail.replace(old_map_guard,new_map_guard,1)
 need(old_tail==values[prefix+"PAGE_CURSOR_QUERY_GROUP_TASK.py"][values[prefix+"PAGE_CURSOR_QUERY_GROUP_TASK.py"].index(b"class QueryGroupTask:"):],"entire fork/wait4/collection class unchanged except exact unit and map guard")
 need(T.MATCHING_SOURCE_LINEAGE==I.MATCHING_SOURCE_LINEAGE,"whole producer/collector matching lineage identity")
 original=values[inputs+"FP8_QUERY_INTEGRATION.original.py"];need(pin(original[original.index(b"def replay_query_groups("):])==I.K["original_query_callable"],"whole original3935 four-group callable")
 need(set(page)=={"integration","model_controller","original_query_integration","before","after","derivation","read_chain","parent_index","fixtures","original_model","factory","component_relation","original_spec","closure_rows"},"all14 explicit page input fields")
 for key,row in page.items():
  if key=="fixtures":continue
  target=Path(row["path"]);need(str(target).startswith(str(out)+"/"),"input belongs to explicit new root")
  rel=str(target.relative_to(out));need(rel in values and pin(values[rel])=={k:row[k]for k in("bytes","sha256")},"every full page input")
  if key!="integration":need({k:row[k]for k in("bytes","sha256")}==I.K[key],"exact current fixed input identity")
 need(len(page["fixtures"])==2,"both original fixtures")
 for actual,expected in zip(page["fixtures"],I.K["fixtures"]):
  stripped=copy.deepcopy(actual);del stripped["path"];del stripped["census"]["path"]
  need(stripped==expected,"all original fixture metadata")
  for row in(actual,actual["census"]):
   rel=str(Path(row["path"]).relative_to(out));need(pin(values[rel])=={k:row[k]for k in("bytes","sha256")},"full original fixture bytes")
 out.mkdir()
 written={f["name"]:put(f["path"],values[f["name"]])for f in files}
 canonical={r["path"]:r for r in written.values()}
 def actual_read(path,expected=None):
  row=canonical[str(path)]
  if expected is not None:need({k:expected[k]for k in("bytes","sha256")}=={k:row[k]for k in("bytes","sha256")},"input expected pin")
  return bind(row)
 actual_assets=I.assets(page,actual_read)
 need(len(actual_assets)==17,"thirteen code/data roles plus four fixture/census bytes")
 manifest=dict(schema="r54.c8fd.complete-query-source-asset-binding.v1",asset_count=22,complete_decoded_bytes=884724,
  original_asset_count=17,original_complete_decoded_bytes=290090,unchanged_original_assets=14,derived_original_assets=3,added_assets=5,
  assets={f["name"]:written[f["name"]]for f in asset["files"]},page_inputs=page,current_endpoint=packet["current_endpoint"],
  whole_control_inverses={name:written[name]for name in("WHOLE_INTEGRATION_INVERSE.json","WHOLE_TASK_INVERSE.json","WHOLE_MODEL_INVERSE.json")},
  original_binding=written["PRIOR_QUERY_ASSET_UNIT_BINDING.json"],bound_inputs=written["PAGE_CURSOR_QUERY_INPUTS.json"],
  original_provenance_documents_preserved=[prefix+"PAGE_CURSOR_QUERY_GROUP_TASK_ADAPTATION.json",prefix+"PAGE_CURSOR_QUERY_INPUTS.template.json",prefix+"README.md"],
  stage_name=packet["stage_name"],unit=packet["unit"],original_total_resource=packet["resource"],
  all_python_ast_parsed=True,all_whole_forward_reverse_verified=True,all22_current_final_reads=True,
  SOURCE_executed=False,model_executed=False,native_executed=False,full_SOURCE_admission=None)
 need(pin(enc(manifest))=={'bytes': 17261, 'sha256': '3b0749735962c63dbdaeeac1ab1d40a616d970b6049351cc104b7c7445064368'},"entire expected current Query binding")
 manifest_row=put(out/"QUERY_ASSET_UNIT_BINDING.json",enc(manifest))
 final=[dict(name=name,row=row,entire_bytes_read=True)for name,row in written.items()if bind(row)==values[name]]
 need(len(final)==27,"entire27 post-materialization readback")
 for value in list(seen.values()):need(read(value["row"])[1]==value["stat"],"all final nine-field input stability")
 report=dict(schema="r54.c8fd.query-source-materialization.report.v1",status="PASS_COMPLETE_CURRENT_QUERY_SOURCE_CONTROL_MATERIALIZATION_ONLY",
  controller=q["controller"],request=dict(path=a.request,**pin(raw)),asset_bundle=q["asset_bundle"],ancillary_bundle=q["ancillary_bundle"],
  written_files=written,asset_binding=manifest_row,AST=ast_rows,whole_inverses=inverse_rows,all27_complete_readbacks=final,
  inputs=list(seen.values()),resource=q["resource"],elapsed_ns=int((time.monotonic()-started)*1e9),cpu_ns=int((time.process_time()-cpu)*1e9),
  maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,SOURCE_executed=False,model_executed=False,native_executed=False,full_SOURCE_admission=None)
 rr=put(out/"MATERIALIZATION_REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],report=rr,asset_binding=manifest_row),sort_keys=True))
if __name__=="__main__":main()
