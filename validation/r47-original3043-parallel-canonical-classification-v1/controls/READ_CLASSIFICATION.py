"""Whole-record read-only classification of a completed original3043 parallel run."""
import ast,collections,hashlib,json,math,os,re,stat,sys,time,traceback
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def need(v,s):
 if not v:raise AssertionError(s)
seen={}
def read(e):
 p=Path(e["path"]);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"regular authorized absolute input")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link input")
  b=f.read();z=os.fstat(f.fileno())
 need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns),"read remained unchanged")
 need(pin(b)=={k:e[k]for k in("bytes","sha256")},"whole input pin "+str(p));seen[str(p)]={**pin(b),"stat_before":{"device":a.st_dev,"inode":a.st_ino,"size":a.st_size,"mtime_ns":a.st_mtime_ns,"ctime_ns":a.st_ctime_ns}}
 return b
def put(p,x):
 b=x if isinstance(x,bytes)else enc(x)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole output readback");return dict(path=str(p),**pin(b))
def array_exact(b):
 s=b.decode();decoder=json.JSONDecoder();pos=0
 while pos<len(s)and s[pos].isspace():pos+=1
 need(s[pos]=="[","top array");pos+=1;items=[];spans=[]
 while True:
  while pos<len(s)and s[pos].isspace():pos+=1
  if s[pos]=="]":pos+=1;break
  start=pos;x,end=decoder.raw_decode(s,pos);items.append(x);spans.append((start,end));pos=end
  while pos<len(s)and s[pos].isspace():pos+=1
  if s[pos]==",":pos+=1;continue
  need(s[pos]=="]","array separator")
 need(not s[pos:].strip(),"array trailing content");return items,s,spans
def error_records(x,path=""):
 rows=[]
 if isinstance(x,dict):
  if x.get("kind")=="error":
   e=x.get("error",x.get("exception",{}));e=e if isinstance(e,dict)else{"text":str(e)}
   message=str(e.get("text",e.get("message",e.get("msg",""))))
   m=re.search(r"\bstatus\s*[=:]?\s*(\d+)\b",message,re.I)
   rows.append(dict(path=path,stage=x.get("stage"),error=e,native_status=int(m.group(1))if m else e.get("status")))
  for k,v in x.items():rows+=error_records(v,path+"/"+str(k))
 elif isinstance(x,list):
  for i,v in enumerate(x):rows+=error_records(v,path+"/"+str(i))
 return rows
def family(path):return re.sub(r"/\d+(?=/|$)","/*",path)
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"isolated flags")
 qraw=Path(sys.argv[1]).read_bytes();need(pin(qraw)["sha256"]==sys.argv[2],"fixed inputs");q=json.loads(qraw);out=Path(sys.argv[3]);need(not out.exists(),"fresh output");out.mkdir(parents=True)
 start=time.monotonic()
 rr=read(q["report"]);r=json.loads(rr);need(r["status"]=="FAIL_PARALLEL_NATIVE_CAST_AUTOGRAD_DIFFERENCES"and r.get("failure")is None,"normal full difference terminal")
 need(r["counts"]==q["expected_counts"],"actual frozen counts")
 need(r["batch_size"]==128 and r["expected_native_sessions"]==24 and len(r["batches"])==24 and len(r["actual_children"])==48,"full batch and native population")
 plan=json.loads(read(r["plan"]));need(r["plan"]==q["plan"]and len(plan["cases"])==3043,"fixed whole original plan")
 observed_raw=read(r["observations"]);observed=json.loads(observed_raw);need(isinstance(observed,list)and len(observed)==3043,"complete observations")
 difference_raw=read(r["differences"]);differences,diff_text,diff_spans=array_exact(difference_raw)
 ref=json.loads(read(r["reference"]));need(r["reference"]==q["reference_report"]and ref["observations"]==q["expected_observations"],"unchanged fixed reference authority")
 expected=json.loads(read(ref["observations"]));need(isinstance(expected,list)and len(expected)==3043,"all original reference values")
 comparer_raw=read(r["strict_comparer"]);need(r["strict_comparer"]==q["strict_comparer"],"strict comparer exact")
 tree=ast.parse(comparer_raw);nodes=[x for x in tree.body if isinstance(x,ast.FunctionDef)and x.name=="diff"];need(len(nodes)==1,"original diff function")
 n=nodes[0];body="".join(comparer_raw.decode().splitlines(keepends=True)[n.lineno-1:n.end_lineno]);ns={};exec(compile(body,q["strict_comparer"]["path"],"exec"),ns);diff=ns["diff"]
 need([x["id"]for x in plan["cases"]]==list(range(3043))and[x["case_id"]for x in observed]==list(range(3043))and[x["case_id"]for x in expected]==list(range(3043)),"all three ordered3043 populations")
 declared={x["case"]["id"]:i for i,x in enumerate(differences)};need(len(declared)==len(differences)==1799,"unique complete declared mismatches")
 census=[];clusters=collections.defaultdict(list);field_groups=collections.defaultdict(list);dimension=collections.defaultdict(list);samples={};counts=dict(cases=3043,observed=0,matched=0,mismatched=0,fields=0,values=0,errors=0)
 for c,want,got in zip(plan["cases"],expected,observed):
  i=c["id"];ds=diff(want,got);matched=not ds
  need((i not in declared)==matched,"strict matched identity")
  if ds:
   d=differences[declared[i]];need(d["case"]==c and d["expected"]==want and d["actual"]==got and d["fields"]==ds,"unchanged whole original comparator at "+str(i))
  counts["observed"]+=1;counts["matched"if matched else"mismatched"]+=1;counts["fields"]+=len(ds);counts["values"if got["kind"]=="value"else"errors"]+=1
  es=error_records(got);root_error=next((x for x in es if x["path"]==""),None)
  source=c.get("source");target=c.get("target");rank=c.get("rank",len(c.get("shape",c.get("base_shape",[]))))
  error_type=(root_error or{}).get("error",{}).get("type");status=(root_error or{}).get("native_status");stage=got.get("stage","postforward")
  primary=json.dumps([got["kind"],stage,error_type,status],separators=(",",":"))
  row=dict(case_id=i,matched=matched,group=c.get("group"),source=source,target=target,rank=rank,shape=c.get("shape"),base_shape=c.get("base_shape"),permutation=c.get("permutation"),as_strided=c.get("as_strided"),requires_grad=c.get("requires_grad"),copy=c.get("copy"),actual_kind=got["kind"],expected_kind=want["kind"],actual_stage=stage,actual_errors=es,difference_index=declared.get(i),fields=[{"path":x["path"],"reason":x["reason"]}for x in ds],primary_cluster=primary if not matched else None)
  census.append(row)
  if not matched:
   clusters[primary].append(i)
   for x in ds:field_groups[json.dumps([family(x["path"]),x["reason"]],separators=(",",":"))].append(i)
   dimension[json.dumps([c.get("group"),source,target,rank,stage,error_type,status],separators=(",",":"))].append(i)
   if primary not in samples:
    j=declared[i];lo,hi=diff_spans[j];piece=diff_text[lo:hi].encode();samples[primary]=dict(case_id=i,difference_index=j,source_file=r["differences"],character_start=lo,character_end=hi,whole_difference_utf8=piece.decode(),whole_difference_pin=pin(piece))
 need(counts==r["counts"],"independent original counts all seven")
 task_checks=[];task_reports=r["parallel_aggregation"]["raw_task_reports"];need(len(task_reports)==24,"all raw task reports")
 combined_ids=[]
 for ordinal,e in enumerate(task_reports):
  tr=json.loads(read(e));task=tr["parallel_task"];ids=list(range(128*ordinal,min(128*(ordinal+1),3043)))
  need(task["case_ids"]==ids and len(tr["actual_children"])==2 and len(tr["batches"])==1,"task original case slice and processes")
  to=json.loads(read(tr["observations"]));td=json.loads(read(tr["differences"]))
  need(to==observed[ids[0]:ids[-1]+1],"task observations exact aggregate slice")
  wantd=[differences[declared[i]]for i in ids if i in declared];need(td==wantd,"task differences exact aggregate slice")
  batch=tr["batches"][0];need(batch["status"]=="PASS_NATIVE_OWNER_AND_WHOLE_REPLAY"and batch["audit_after_release"]is True and batch["replay"]["all_wire_bytes_equal"]is True,"full original task Owner/replay")
  for t in(batch["native_terminal"],batch["replay"]["terminal"]):
   need(t["exit_code"]==0 and t["clean_eof"]and t["process_stopped"]and t["error"]is None and not t["cleanup_errors"],"complete child terminal")
  need(batch["owner_summary"]["all_eight_tables_checked"]and batch["owner_summary"]["only_descriptor_pages_remain"],"complete Owner census preserved")
  task_checks.append(dict(ordinal=ordinal,case_ids=ids,report=e,counts=tr["counts"],capture_frames=batch["native_terminal"]["completed_frames"],replay_frames=batch["replay"]["frames"],owner_reads=batch["owner_summary"]["full_owner_reads"],status=tr["status"],whole_original_observations_and_differences_equal=True,whole_owner_and_wire_original_assertions_passed=True))
  combined_ids+=ids
 need(combined_ids==list(range(3043)),"24 batches complete ordered coverage")
 outputs={}
 outputs["COMPLETE_CENSUS3043.json"]=put(out/"COMPLETE_CENSUS3043.json",census)
 outputs["CLUSTERS.json"]=put(out/"CLUSTERS.json",dict(primary={k:{"count":len(v),"case_ids":v}for k,v in sorted(clusters.items())},fields={k:{"occurrences":len(v),"case_ids":sorted(set(v))}for k,v in sorted(field_groups.items())},group_source_target_rank_stage_error={k:{"count":len(v),"case_ids":v}for k,v in sorted(dimension.items())}))
 outputs["FIRST_WHOLE_DIFFERENCES.json"]=put(out/"FIRST_WHOLE_DIFFERENCES.json",samples)
 outputs["TASK24_AGGREGATION_CHECKS.json"]=put(out/"TASK24_AGGREGATION_CHECKS.json",task_checks)
 outputs["ORIGINAL_STRICT_DIFF.py"]=put(out/"ORIGINAL_STRICT_DIFF.py",body.encode())
 final={}
 for path,p in seen.items():
  hh=hashlib.sha256();size=0
  with open(path,"rb")as f:
   a=os.fstat(f.fileno())
   while True:
    b=f.read(1048576)
    if not b:break
    size+=len(b);hh.update(b)
  need(size==p["bytes"]and hh.hexdigest()==p["sha256"],"final whole reread "+path)
  final[path]={**p,"full_final_readback_equal":True}
 outputs["ALL_INPUTS_READBACK.json"]=put(out/"ALL_INPUTS_READBACK.json",final)
 report=dict(schema="r47.original3043.parallel-complete-difference-classification.v1",status="PASS_READONLY_COMPLETE3043_CLASSIFICATION_AND_ORIGINAL_DIFF",original_status=r["status"],original_report=q["report"],source_index=r["source_index"],native=r["native"],client_kind=r["client_kind"],counts=counts,complete_original_comparison=True,original_comparer=pin(body.encode()),actual_result_changed=False,whole_report_observations_differences_plan_read=True,whole_reference93185648_read=True,all24_original_task_aggregates_rechecked=True,original_Owner_wire_assertions_not_relaxed=True,parallel_aggregation_error_found=False,parallel_semantics_equivalence_beyond_observations_proved=False,primary_clusters={k:{"count":len(v),"first_case":v[0]}for k,v in sorted(clusters.items())},first640_match_count=sum(x["matched"]for x in census[:640]),complete_mismatch_ids=[x["case_id"]for x in census if not x["matched"]],input_files=len(final),input_bytes=sum(x["bytes"]for x in final.values()),outputs=outputs,elapsed_seconds=time.monotonic()-start,native_executed=False,compiler_executed=False,Torch_executed=False,qualification=False)
 rp=put(out/"REPORT.json",report);hp=put(out/"HANDOFF.json",dict(status=report["status"],report=rp,outputs=outputs));print(json.dumps(dict(status=report["status"],counts=counts,primary_clusters=report["primary_clusters"],report=rp,handoff=hp),sort_keys=True),flush=True)
if __name__=="__main__":main()
