"""Materialize all17 Query assets using original SOURCE read/put; no model execution."""
import ast,base64,concurrent.futures,hashlib,json,resource,signal,sys,time,traceback,types
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(30)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
q=json.loads(sys.stdin.buffer.read());src=Path(q["source"]["path"]);sb=src.read_bytes();need(pin(sb)==ident(q["source"]),"entire original SOURCE I/O")
S=types.ModuleType("_original_source_io");S.__file__=str(src);exec(compile(sb,str(src),"exec"),S.__dict__)
cb=S.read(q["controller"]["path"],q["controller"]);need(cb==S.read(__file__),"entire executing materializer")
bundle=S.read(q["bundle"]["path"],q["bundle"]);A=S.parse(bundle)
base=Path(q["destination"]);out=base/"query-materialization-v1"
need(base.is_absolute()and not out.exists()and not(base/"query-page-cursor-v1").exists(),"create-only asset destination")
out.mkdir(parents=True);start=time.monotonic_ns();cpu=time.process_time_ns()
R=dict(schema="r47.page-cursor.query-assets-materialization-report.v1",status="STARTING",SOURCE_executed=False,model_executed=False,compiler_executed=False,native_executed=False,full_SOURCE_admission=None)
try:
 need(A["target_prefix"]=="query-page-cursor-v1"and A["file_count"]==17 and A["complete_decoded_bytes"]==289985,"entire fixed17 asset package")
 rows={};todo=[];python_files=[]
 for f in A["files"]:
  rel=f["target_relative"];p=Path(rel)
  need(p.as_posix()==rel and not p.is_absolute()and ".."not in p.parts and p.parts[0]=="query-page-cursor-v1"and rel not in rows,"safe unique asset relative path")
  need(f["encoding"]in("utf-8","base64"),"exact source encoding")
  b=f["utf8"].encode("utf-8")if f["encoding"]=="utf-8"else base64.b64decode(f["data_base64"],validate=True)
  need(pin(b)==ident(f),"whole decoded original asset identity")
  need(hashlib.sha1(("blob "+str(len(b))+"\0").encode()+b).hexdigest()==f["computed_git_blob_sha"],"whole calculated Git object identity")
  if rel.endswith(".py"):ast.parse(b,filename=str(base/p));python_files.append(rel)
  rows[rel]=None;todo.append((rel,b,f))
 need(len(rows)==17 and sum(len(b)for rel,b,f in todo)==289985,"all17 complete asset bytes")
 def materialize(t):
  rel,b,f=t;row=S.put(base/rel,b)
  return rel,dict(row,provenance_original_path=f["original_path"],encoding=f["encoding"],computed_git_blob_sha=f["computed_git_blob_sha"])
 with concurrent.futures.ThreadPoolExecutor(max_workers=16)as pool:
  futures=[pool.submit(materialize,t)for t in todo];written=[f.result()for f in futures]
 need([rel for rel,row in written]==[rel for rel,b,f in todo],"entire original asset order");rows=dict(written)
 for rel,b,f in todo:need(S.read(rows[rel]["path"],rows[rel])==b,"each complete final asset reread")
 before=S.read(rows["query-page-cursor-v1/QUERY_GROUP_TASK.original.py"]["path"],rows["query-page-cursor-v1/QUERY_GROUP_TASK.original.py"])
 after=S.read(rows["query-page-cursor-v1/PAGE_CURSOR_QUERY_GROUP_TASK.py"]["path"],rows["query-page-cursor-v1/PAGE_CURSOR_QUERY_GROUP_TASK.py"])
 inverse=S.parse(S.read(rows["query-page-cursor-v1/PAGE_CURSOR_QUERY_GROUP_TASK_ADAPTATION.json"]["path"],rows["query-page-cursor-v1/PAGE_CURSOR_QUERY_GROUP_TASK_ADAPTATION.json"]))
 need(pin(before)==inverse["before"]and pin(after)==inverse["after"]and len(inverse["edits"])==12,"both whole child endpoints and all12 edits")
 current=before
 for e in inverse["edits"]:
  a,b=e["before_utf8"].encode(),e["after_utf8"].encode();need(current.count(a)==1,"unique original exact edit");current=current.replace(a,b,1)
 need(current==after,"whole child forward equality")
 for e in reversed(inverse["edits"]):
  a,b=e["before_utf8"].encode(),e["after_utf8"].encode();need(current.count(b)==1,"unique inverse exact edit");current=current.replace(b,a,1)
 need(current==before,"whole child inverse equality")
 template=S.parse(S.read(rows["query-page-cursor-v1/PAGE_CURSOR_QUERY_INPUTS.template.json"]["path"],rows["query-page-cursor-v1/PAGE_CURSOR_QUERY_INPUTS.template.json"]))
 def resolve(v):
  if type(v)is list:return [resolve(x)for x in v]
  if type(v)is not dict:return v
  result={k:resolve(x)for k,x in v.items()if k!="relative"}
  if "relative"in v:
   local=rows[v["relative"]];need(ident(v)==ident(local),"exact original template asset");result["path"]=local["path"]
  return result
 page_inputs=resolve(template["page_inputs_relative"]);endpoint=q["current_endpoint"]
 need(set(endpoint)=={"source_index","original_index","member_path_map"},"complete canonical endpoint")
 mp=endpoint["member_path_map"];mapping=S.parse(S.read(mp["path"],mp))
 need(mapping["original_source_index"]==endpoint["source_index"]and mapping["original_origin_index"]==endpoint["original_index"],"canonical38d/original5a map binding")
 for canonical,local in((endpoint["source_index"],mapping["original_index_bytes"]),(endpoint["original_index"],mapping["original_origin_index_bytes"])):
  need(ident(canonical)==ident(local)and pin(S.read(local["path"],local))==ident(canonical),"whole original index byte aliases")
 need(template["required_SOURCE_unit"]=="heptatorch-r47-c188-page-cursor-current47-source-v1-followupv2.service"and template["original_total_resource"]==dict(memory_max_bytes=2147483648,timeout_seconds=180),"unchanged source unit and total resource")
 inputs=S.put(out/"PAGE_CURSOR_QUERY_INPUTS.json",dict(schema="r47.page-cursor.materialized-query-inputs.v1",page_inputs=page_inputs,current_endpoint=endpoint,required_SOURCE_unit=template["required_SOURCE_unit"],original_total_resource=template["original_total_resource"],syntax_checked=True,prepared_for_SOURCE=True,actual_models_executed=False,full_SOURCE_admission=None))
 need(S.read(q["bundle"]["path"],q["bundle"])==bundle and S.read(q["controller"]["path"],q["controller"])==cb and S.read(q["source"]["path"],q["source"])==sb,"whole frozen physical inputs unchanged")
 R.update(status="PASS_ALL17_QUERY_ASSETS_MATERIALIZED_AND_SYNTAX_CHECKED",assets=rows,asset_count=17,complete_decoded_bytes=289985,all_python_ast_parsed=python_files,whole_child_forward_inverse=True,all12_exact_edits_verified=True,page_inputs=page_inputs,current_endpoint=endpoint,bound_inputs=inputs,all17_final_reads=True,all_workers_joined=True,original_read_put_fsync_preserved=True)
except BaseException as e:R.update(status="FAIL_QUERY_ASSET_MATERIALIZATION",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
R.update(elapsed_ns=time.monotonic_ns()-start,cpu_ns=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,resource=dict(cpu_seconds=10,alarm_seconds=30,memory_max_bytes=536870912))
rp=S.put(out/"REPORT.json",R);S.put(out/"REQUEST.json",q);S.put(out/"CONTROLLER.py",cb)
print(json.dumps(dict(status=R["status"],report=rp,bound_inputs=R.get("bound_inputs")),sort_keys=True),flush=True)
raise SystemExit(0 if R["status"].startswith("PASS_")else 1)
