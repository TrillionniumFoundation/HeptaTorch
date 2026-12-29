"""Complete Query17 new-unit input readback and AST only; no model or SOURCE."""
import hashlib,json,os,resource,signal,stat,sys,time,traceback,zlib
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def ident(row):return {k:row[k]for k in("bytes","sha256")}
def pairs(rows):
 value={}
 for k,v in rows:need(k not in value,"duplicate JSON key");value[k]=v
 return value
def parse(raw):return json.loads(raw,object_pairs_hook=pairs)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def ordinary(path):
 p=Path(path);need(p.is_absolute()and all(x not in(".","..")for x in p.parts),"absolute canonical file")
 need(not any(x.is_symlink()for x in(p,*p.parents)),"no symlink in complete path")
 return p
def read(row):
 path=ordinary(row["path"]);fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  before=os.fstat(fd);need(stat.S_ISREG(before.st_mode)and before.st_nlink==1,"ordinary single-link input")
  need(before.st_size==row["bytes"],"entire input size")
  with os.fdopen(fd,"rb",closefd=False)as f:raw=f.read(row["bytes"]+1)
  after=os.fstat(fd);last=path.lstat()
  need(all(getattr(before,k)==getattr(after,k)==getattr(last,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"whole stable file")
 finally:os.close(fd)
 need(pin(raw)==ident(row),"whole original bytes "+str(path));return raw
def put(path,raw):
 raw=raw if type(raw)is bytes else enc(raw);path=ordinary(path);path.parent.mkdir(parents=True,exist_ok=True)
 fd=os.open(path,os.O_CREAT|os.O_EXCL|os.O_WRONLY|os.O_NOFOLLOW,0o600)
 with os.fdopen(fd,"wb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 row=dict(path=str(path),**pin(raw));need(read(row)==raw,"complete create-only readback")
 dfd=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(dfd)
 finally:os.close(dfd)
 return row


resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)
qraw=sys.stdin.buffer.read();q=parse(qraw);code=sys.orig_argv[-1].encode()
need(pin(code)==q["controller"]and q["schema"]=="r47.ai-source-query17-new-unit-readback-request.v1","entire explicit control and request")
out=ordinary(q["output"]);need(not out.exists(),"new readback-only output");out.mkdir(parents=True)
wall=time.monotonic_ns();cpu=time.process_time_ns()
stage=ordinary(q["stage"]);need(not stage.exists(),"new independently named execution stage");stage.mkdir(parents=True)
need(set(q["new_files"])=={"PAGE_CURSOR_QUERY_INTEGRATION.py","PAGE_CURSOR_QUERY_GROUP_TASK.py","PAGE_CURSOR_QUERY_INPUTS.json"},"only three declared preliminary stage files")
for name,entry in q["new_files"].items():
 raw=entry["whole_utf8"].encode();need(pin(raw)==ident(entry),"entire frozen preliminary stage text");put(stage/name,raw)
alias_raw=read(q["aliases"]);aliases=parse(alias_raw)
need(len(aliases["aliases"])==1046 and sum(x["logical"]["bytes"]for x in aliases["aliases"])==249582537,"fixed complete1046 identity map")
locations={}
for item in aliases["aliases"]:
 need(item["complete_bytes_equal"]is True and ident(item["logical"])==ident(item["actual"])and item["logical"]["path"]not in locations,"one exact logical file identity")
 locations[item["logical"]["path"]]=item
seen={}
def logical(row):
 item=locations.get(row["path"]);need(item is not None and item["logical"]==row,"exact original mapped input")
 raw=read(item["actual"]);seen[row["path"]]=(dict(row),raw);return raw
old_report_raw=logical(q["original_report"]);old_packet_raw=logical(q["original_packet"])
old=parse(old_report_raw);old_packet=parse(old_packet_raw)
need(old["status"]=="PASS_ALL17_QUERY_ASSETS_MATERIALIZED_AND_SYNTAX_CHECKED"and old["asset_count"]==17 and len(old["assets"])==17,"whole original actual17 report")
need(old["bound_inputs"]==q["original_packet"]and old["page_inputs"]==old_packet["page_inputs"],"original packet and report agree")
need(old_packet["required_SOURCE_unit"]==q["old_unit"]and q["unit"]=="heptatorch-r47-c188-page-cursor-current47-source-v1-followupv3.service","two explicit exact SOURCE units")
need(q["old_unit"]=="heptatorch-r47-c188-page-cursor-current47-source-v1-followupv2.service","original exact unit")
need(set(q["changed_assets"])=={"query-page-cursor-v1/PAGE_CURSOR_QUERY_INTEGRATION.py","query-page-cursor-v1/PAGE_CURSOR_QUERY_GROUP_TASK.py"},"only two unit-sensitive executable assets")
assets={};new_reads={};proof=[];parsed=[]
import ast,copy
for name,entry in old["assets"].items():
 original=dict(path=entry["path"],**ident(entry));before=logical(original);after=before
 current=copy.deepcopy(entry)
 if name in q["changed_assets"]:
  target=q["changed_assets"][name];after=read(target)
  need(before.count(q["old_unit"].encode())==1 and q["unit"].encode()not in before,"one complete original unit span")
  need(after==before.replace(q["old_unit"].encode(),q["unit"].encode(),1)
   and after.count(q["unit"].encode())==1
   and after.replace(q["unit"].encode(),q["old_unit"].encode(),1)==before,"whole two-way unit-only code relation")
  current.update(path=target["path"],**ident(target))
  current["computed_git_blob_sha"]=hashlib.sha1(b"blob "+str(len(after)).encode()+b"\0"+after).hexdigest()
  new_reads[target["path"]]=(target,after)
 if name.endswith(".py"):ast.parse(after,filename=current["path"]);parsed.append(name)
 assets[name]=current
 proof.append(dict(relative=name,before=original,after=dict(path=current["path"],**ident(current)),whole_original_read=True,
  whole_after_read=True,unit_only_changed=name in q["changed_assets"],all_other_bytes_unchanged=True))
need(len(assets)==17 and sum(r["bytes"]for r in assets.values())==290090 and len(parsed)==5,"all original17 bytes and all five Python ASTs")
new_packet_raw=read(q["packet"]);packet=parse(new_packet_raw)
expected=copy.deepcopy(old_packet);expected["required_SOURCE_unit"]=q["unit"];expected["page_inputs"]["integration"]=q["changed_assets"]["query-page-cursor-v1/PAGE_CURSOR_QUERY_INTEGRATION.py"]
need(packet==expected and packet["actual_models_executed"]is False and packet["full_SOURCE_admission"]is None,"only two new packet facts; no result qualification")
need(packet["current_endpoint"]==old["current_endpoint"]and packet["original_total_resource"]==dict(timeout_seconds=180,memory_max_bytes=2147483648),"same complete endpoint and original total budget")
for name,(row,raw)in seen.items():need(logical(row)==raw,"all complete original inputs finally unchanged")
for row,raw in new_reads.values():need(read(row)==raw,"both whole new controls finally unchanged")
need(read(q["packet"])==new_packet_raw and read(q["aliases"])==alias_raw,"entire new packet and full alias map unchanged")
report=dict(schema="r47.ai-source.query17-explicit-unit-rebinding-actual.v1",status="PASS_ALL17_QUERY_ASSETS_REBOUND_AND_SYNTAX_CHECKED",
 asset_count=17,assets=assets,bound_inputs=q["packet"],page_inputs=packet["page_inputs"],current_endpoint=packet["current_endpoint"],
 original_materialization=q["original_report"],original_packet=q["original_packet"],old_unit=q["old_unit"],unit=q["unit"],
 complete_decoded_bytes=290090,changed_control_count=2,unchanged_asset_count=15,all17_original_final_reads=True,
 all17_current_final_reads=True,all_python_ast_parsed=parsed,full_unit_relations=proof,whole_forward_reverse_verified=True,
 old_report_bytes_unchanged=True,old_packet_bytes_unchanged=True,controller=q["controller"],
 elapsed_ns=time.monotonic_ns()-wall,cpu_ns=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
 resource=dict(cpu_seconds=10,timeout_seconds=30,memory_max_bytes=268435456),original_total_resource=packet["original_total_resource"],
 SOURCE_executed=False,model_executed=False,compiler_executed=False,native_executed=False,full_SOURCE_admission=None)
result=put(Path(q["report"]),report);put(out/"REQUEST.json",qraw);put(out/"CONTROLLER.py",code)
print(json.dumps(dict(status=report["status"],report=result),sort_keys=True),flush=True)
