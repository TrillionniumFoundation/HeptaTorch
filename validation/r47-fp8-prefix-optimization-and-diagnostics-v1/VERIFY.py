"""Strict offline reader for completed FP8 optimization diagnostics; executes no model."""
import base64,hashlib,json,os,stat,sys,zlib
from pathlib import Path
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def smallpin(x):return {k:x[k] for k in ("bytes","sha256")}
def read(p):
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link member")
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
  z=os.fstat(fd);need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns),"stable complete member")
 finally:os.close(fd)
 return b
def rel(s):
 p=Path(s);need(not p.is_absolute()and p.parts and all(x not in ("",".","..")for x in p.parts),"relative member");return p
def bounded(b,want):
 d=zlib.decompressobj();raw=d.decompress(b,want["bytes"]+1)
 need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==smallpin(want),"bounded complete compressed proof");return raw
def inverse(s,bk="whole_before",ak="whole_after",bp="before",ap="after"):
 b=s[bk].encode();a=s[ak].encode();need(pin(b)==smallpin(s[bp])and pin(a)==smallpin(s[ap]),"inverse complete endpoint pins")
 x=b
 for e in s["exact_edits"]:
  p=e["before"].encode();q=e["after"].encode();need(p and q and x.count(p)==1,"unique forward control span");x=x.replace(p,q,1)
 need(x==a,"complete control forward")
 for e in reversed(s["exact_edits"]):
  p=e["after"].encode();q=e["before"].encode();need(p and q and x.count(p)==1,"unique inverse control span");x=x.replace(p,q,1)
 need(x==b,"complete control inverse");return len(s["exact_edits"])
def verify(root):
 root=Path(root);lock=json.loads(read(root/"LOCK.json"));mr=read(root/"MANIFEST.json")
 need(lock["schema"]=="r47.fp8-optimization-diagnostics-lock.v1"and pin(mr)==lock["manifest"],"complete manifest lock")
 man=json.loads(mr);need(man["schema"]=="r47.fp8-optimization-diagnostics-manifest.v1","manifest schema")
 names=set(man["files"]);need(names|{"MANIFEST.json","LOCK.json"}==set(lock["members"]),"complete closed membership")
 actual=set()
 for p in root.rglob("*"):
  need(not p.is_symlink(),"no symlink in package")
  if p.is_file():actual.add(p.relative_to(root).as_posix())
 need(actual==set(lock["members"]),"no missing or additional file")
 files={}
 for n,w in man["files"].items():
  b=read(root/rel(n));need(pin(b)==smallpin(w),"complete package pin "+n);files[n]=b
 I=json.loads(files["records/RECORDS_INDEX.json"]);CR=json.loads(files["records/COLLECTION_REPORT.json"])
 need(I["schema"]=="r47.fp8-optimization-diagnostic-archive-index.v1"and I["full_repeat_pass"]is False,"diagnostic-only index")
 coded=[]
 for j,p in enumerate(I["parts"]):
  need(p["name"]=="parts/"+str(j).zfill(4)+".b64","fixed archive part order")
  b=files["records/"+p["name"]];need(pin(b)==smallpin(p)and b.endswith(b"\n")and b.count(b"\n")==1,"complete single-line base64 part");coded.append(b[:-1])
 coded=b"".join(coded);packed=base64.b64decode(coded,validate=True);need(base64.b64encode(packed)==coded and pin(packed)==I["compressed"],"canonical complete compressed bytes")
 raw=bounded(packed,I["decoded"]);archive=json.loads(raw);del raw,packed,coded
 need(archive["schema"]=="r47.fp8-optimization-diagnostic-raw-record-archive.v1"and archive["all_original_raw_bytes_retained"]is True,"raw archive schema")
 for k in ("full_repeat_pass","source_gate_executed","compiler_executed","native_executed"):need(archive[k]is False and CR[k]is False,"no diagnostic qualification transfer")
 need(set(archive["members"])==set(I["members"])and len(I["members"])==53,"all original 53 logical records")
 members={}
 for n,r in archive["members"].items():
  need({k:r[k]for k in("source_path","bytes","sha256","encoding")}==I["members"][n],"complete logical metadata")
  need(r["encoding"]in("utf-8","base64"),"encoding")
  b=r["content"].encode()if r["encoding"]=="utf-8"else base64.b64decode(r["content"],validate=True)
  if r["encoding"]=="base64":need(base64.b64encode(b).decode()==r["content"],"canonical binary encoding")
  need(pin(b)==smallpin(r),"complete original logical byte pin "+n);members[n]=b
 need(CR["logical_members"]==53 and CR["original_logical_bytes"]==sum(len(b)for b in members.values()),"complete logical totals")
 need(CR["compressed"]==I["compressed"]and CR["decoded"]==I["decoded"]and smallpin(CR["index"])==pin(files["records/RECORDS_INDEX.json"]),"collector full archive identity")
 need(CR["summary"]==archive["summary"],"collector summaries");del archive
 def J(n):return json.loads(members[n])
 groups=("instruction-v5","instruction-v6","instruction-v7","audit-v7","first-case-v1","first-case-v2","first-case-v3","fixture-v1","fixture-v2","collection")
 actual_exits={}
 for g in groups:
  L=json.loads(files["actual/"+g+"/TOOL_LAUNCH.json"]);S=json.loads(files["actual/"+g+"/PTY_START.json"]);R=json.loads(files["actual/"+g+"/PTY_READ.json"])
  if set(S)=={"content","structuredContent","isError"}:
   need(S["isError"]is False and S["structuredContent"]is None and len(S["content"])==1 and set(S["content"][0])=={"type","text"}and S["content"][0]["type"]=="text","complete original MCP start envelope")
   S=json.loads(S["content"][0]["text"])
  out=files["actual/"+g+"/stdout.raw"];need(bytes.fromhex(R["bytes_hex"])==out and hashlib.sha256(out).hexdigest()==R["chunk_sha256"],"original full PTY bytes")
  need(L["host"]==S["host"]==R["host"]=="desktop"and S["session_id"]==R["session_id"],"actual host/session")
  need(L["executable"]=="/usr/bin/python3"and L["args"][:4]==["-I","-S","-B","-c"]and len(L["args"])==6 and L["env"]=={},"actual isolated invocation")
  need(R["offset"]==0 and R["next_offset"]==R["available_end"]==len(out)and R["output_complete"]is True and R["truncated_before_offset"]==0 and R["text_is_lossy"]is False,"complete untruncated original PTY")
  status=R["status"];expected=1 if g=="fixture-v1"else 0
  need(status["state"]=="exited"and status["exit_code"]==expected and status["output_complete"]is True and status["capture_error"]is None,"actual terminal exit")
  need(status["pid"]==S["status"]["pid"]and status["bytes_seen"]==status["bytes_stored"]==len(out),"actual process/full bytes")
  lines=[]
  for line in out.decode().splitlines():
   if line.startswith("{")and line.endswith("}"):
    try:lines.append(json.loads(line))
    except ValueError:pass
  q=json.loads(L["args"][5])
  if g.startswith("first-case"):
   need(L["args"][4].encode()==members[g+"/observer/OBSERVER.py"]and enc(q)==members[g+"/observer/INPUTS.json"],"original observer/controller input")
   launch_raw=members[g+"/observer/LAUNCH.json"];need(pin(launch_raw)==smallpin(q["launch"]),"original full child launch pin")
   CL=json.loads(launch_raw);need(CL["args"][:4]==["-I","-S","-B","-c"]and len(CL["args"])==6 and CL["env"]=={},"original child isolated invocation")
   need(CL["args"][4].encode()==members[g+"/RUN_MODEL.py"]and enc(json.loads(CL["args"][5]))==members[g+"/INPUTS.json"],"whole original child source/input")
   W=J(g+"/observer/WAIT4.json");B=J(g+"/OBSERVED_BUDGET.json");report=J(g+"/REPORT.json")
   need(W["child_exit_code"]==0 and W["child_pid"]==B["pid"]and B["cpu_limit"]==[30,30]and B["address_space_limit"]==[1073741824,1073741824],"actual original child budget")
   need(W["child_limits"]==dict(cpu_seconds=30,address_space_limit_bytes=1073741824,alarm_seconds=90),"original alarm and address-space limit")
   need(report["status"]=="COMPLETED_DECLARED_PARTIAL_PERFORMANCE_OBSERVATION_ONLY"and(report["completed_original_cases"],report["original_case_target"])==(1,4),"first-case observation scope")
   for k in ("completed_four_case_model","source_gate_executed","compiler_executed","native_executed"):need(report[k]is False,"partial observation not full qualification")
   need(any(x.get("record")and smallpin(x["record"])==pin(members[g+"/observer/WAIT4.json"])and x.get("child_exit_code")==0 for x in lines),"full wait4 output binding")
  elif g=="collection":
   need(L["args"][4].encode()==files["controls/COLLECT_ORIGINALS.py"]and pin(enc(q))==smallpin(CR["inputs"]),"original collector source/input")
   report=CR
  else:
   need(L["args"][4].encode()==members[g+"/SOURCE.py"]and enc(q)==members[g+"/INPUTS.json"],"original whole model-control invocation")
   if g=="fixture-v1":
    need(b"AssertionError: all original 110 cases, 13 mutants and whole primitive proof identical" in out,"original fixture comparison failure preserved");actual_exits[g]=expected;continue
   report=J(g+"/REPORT.json")
  rb=files["records/COLLECTION_REPORT.json"]if g=="collection"else members[g+"/REPORT.json"]
  summaries=[x for x in lines if x.get("report")and smallpin(x["report"])==pin(rb)]
  need(len(summaries)==1 and summaries[0]["status"]==report["status"],"actual complete report binding")
  actual_exits[g]=expected
 for g in ("instruction-v5","instruction-v6","instruction-v7","audit-v7"):
  r=J(g+"/REPORT.json");need(r["status"]=="PASS_DIAGNOSTIC_ONLY"and all(r[k]is False for k in("full_model_executed","source_gate_executed","native_executed")),"limited helper diagnostic scope")
  need({k:r[k]for k in("v7_unprofiled_cpu_ns","planned_unprofiled_cpu_ns","steps","reads")}==CR["summary"][g],"complete measured helper summary");del r
 r=J("fixture-v2/REPORT.json");need((r["original_cases"],r["original_mutations"],r["fixture_negative_controls"])==(110,13,5),"all original fixture controls")
 need(all(r[k]is False for k in("full_repeat_executed","source_gate_executed","compiler_executed","native_executed")),"fixture-only qualification")
 need(members["fixture-v1/BASELINE_BOUNDARY.json"]==members["fixture-v2/BASELINE_BOUNDARY.json"]and members["fixture-v1/ACTUAL_BOUNDARY.json"]==members["fixture-v2/ACTUAL_BOUNDARY.json"],"fixture failure originals unchanged")
 before=J("fixture-v1/BASELINE_BOUNDARY.json");after=J("fixture-v1/ACTUAL_BOUNDARY.json");diffs=json.loads(files["records/EXACT_FIXTURE_V1_COMPARISON_DIFFERENCES.json"])
 need(len(diffs)==2 and {d["path"]for d in diffs}=={"/projection/original_code_objects/call/sha256","/projection/original_code_objects/parse/sha256"},"exact original marshal-only mismatch")
 for d in diffs:
  a=before;b=after;keys=d["path"].split("/")[1:]
  for k in keys[:-1]:a=a[k];b=b[k]
  need(a[keys[-1]]==d["before"]and b[keys[-1]]==d["after"],"complete original mismatch values");a[keys[-1]]=b[keys[-1]]
 need(before==after,"no omitted fixture mismatch");del before,after
 extracts=[]
 for g in ("first-case-v1","first-case-v2","first-case-v3"):
  r=J(g+"/REPORT.json");raw=bounded(members[g+"/COMPLETE_PROFILE.json.zlib"],r["proof"]["decoded"]);p=json.loads(raw);del raw
  if g!="first-case-v1":extracts.append({"case":enc(p["observed_first_case"]),"primitive":{k:enc(p["primitive_projection"]["boundary"][k])for k in("results","negative_controls")},"lexical":{k:enc(p["instruction_plan"]["boundary"][k])for k in("controls","negative_controls")}})
  del p
 need(extracts[0]==extracts[1],"complete original first-case/primitive/lexical equality")
 relation=J("COMPLETE_FIRST_CASE_V2_V3_RELATION.json")
 need(pin(extracts[0]["case"])==relation["complete_observed_first_case"]and relation==CR["complete_first_case_relation"],"exact complete first-case relation")
 need(relation["full_repeat_pass"]is False and relation["remaining_cases"]==[1584,1782,1980]and relation["possible_concurrent_offline_reader"]["pid"]==3719475 and relation["performance_comparison_uses_process_cpu_and_wait4"]is True,"full population and possible overlapping offline-reader boundary")
 inv_count=0;edits=0
 for n in sorted(files):
  if n.startswith("controls/")and n.endswith("_INVERSE.json")and n!="controls/FIRST_CASE_V2_TO_V3_INPUT_INVERSE.json":
   s=json.loads(files[n]);edits+=inverse(s);inv_count+=1
 for n in ("controls/INSTRUCTION_PLAN_SPEC_V1.json","controls/INSTRUCTION_PLAN_SPEC_V2.json","controls/INSTRUCTION_PLAN_SPEC_V3.json","controls/INSTRUCTION_PLAN_SPEC_V4.json"):
  s=json.loads(files[n]);inverse(s,"whole_method_before","whole_method_after","method_before","method_after")
  need(s["whole_method_before"]in files["controls/VM_ORIGINAL.py"].decode(),"whole original VM method retained")
 s=json.loads(files["controls/FIRST_CASE_V2_TO_V3_INPUT_INVERSE.json"]);need(s["whole_before"]==J("first-case-v2/INPUTS.json")and s["whole_after"]==J("first-case-v3/INPUTS.json"),"input inverse complete actual endpoints")
 x=dict(s["whole_before"])
 for c in s["changes"]:
  need(x[c["field"]]==c["whole_before"],"exact original field");x[c["field"]]=c["whole_after"]
 need(x==s["whole_after"],"complete input projection")
 for c in reversed(s["changes"]):need(x[c["field"]]==c["whole_after"],"exact projected field");x[c["field"]]=c["whole_before"]
 need(x==s["whole_before"]and len(s["changes"])==5,"complete five-field input inverse")
 need(members["first-case-v2/RUN_MODEL.py"]==members["first-case-v3/RUN_MODEL.py"]and pin(members["first-case-v3/RUN_MODEL.py"])==s["controller_unchanged"],"first-case controller unchanged")
 return {"schema":"r47.fp8-optimization-diagnostics-readback.v1","status":"PASS_COMPLETE_ORIGINAL_DIAGNOSTICS_READBACK","package_members":len(actual),"logical_records":len(members),"original_logical_bytes":sum(len(x)for x in members.values()),"compressed":I["compressed"],"decoded":I["decoded"],"actual_exits":actual_exits,"whole_control_inverses":inv_count,"exact_control_edits":edits,"input_fields_inverted":5,"complete_first_case_v2_v3_equal":True,"original_raw_nanoseconds_preserved":True,"original_fixture_v1_failure_preserved":True,"full_repeat_pass":False,"hia_model_executed":False,"source_gate_executed":False,"compiler_executed":False,"native_executed":False}
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"use python3 -I -S -B without -O")
 print(json.dumps(verify(Path(__file__).resolve().parent),sort_keys=True,allow_nan=False))
if __name__=="__main__":main()
