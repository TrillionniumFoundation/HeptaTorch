#!/usr/bin/env python3
"""Verify complete public regression streams differ only by explicit native warning queries."""
import argparse,collections,hashlib,json,os,re,stat,struct,sys
from pathlib import Path
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
EMPTY={"bytes":0,"sha256":hashlib.sha256(b"").hexdigest()}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def physical(p):
 s=p.stat();return{k:str(getattr(s,k))for k in FIELDS}
def main():
 p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
 for n in("repository","baseline","candidate","output"):p.add_argument("--"+n,type=Path,required=True)
 p.add_argument("--expected-image-sha256",required=True)
 p.add_argument("--public-error-binding",type=Path,required=True)
 a=p.parse_args();need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"unoptimized -I -S -B")
 for x in vars(a).values():
  if isinstance(x,Path):need(x.is_absolute()and not any(y.is_symlink()for y in(x,*x.parents)),"absolute direct paths")
 need(not a.output.exists()and a.output.parent.is_dir(),"fresh output")
 a.output.mkdir(mode=0o700);watch={};rows=[];groups=collections.defaultdict(lambda:collections.Counter());phase_rows=[]
 def read(p,expected=None):
  q=physical(p);need(int(q["st_nlink"])==1 and stat.S_ISREG(int(q["st_mode"])),"single-link ordinary input")
  b=p.read_bytes();need(q==physical(p),"stable input")
  item={**pin(b),"physical":q};need(str(p)not in watch or watch[str(p)]==item,"repeated whole input identity")
  if expected is not None:need(pin(b)=={k:expected[k]for k in("bytes","sha256")},"input pin")
  watch[str(p)]=item;return b
 def put(n,x):
  b=x if isinstance(x,bytes)else enc(x);path=a.output/n;path.parent.mkdir(parents=True,exist_ok=True)
  with path.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
  need(path.read_bytes()==b,"whole output readback");return pin(b)
 def load(p,expected=None):return json.loads(read(p,expected))
 def split(raw,magic):
  out=[];offsets=[];off=0
  while off<len(raw):
   need(off+16<=len(raw),"complete envelope");m,n=struct.unpack_from("<8sQ",raw,off)
   need(m==magic and off+16+n<=len(raw),"complete framed extent")
   offsets.append(off);out.append(raw[off:off+16+n]);off+=16+n
  need(off==len(raw),"complete stream consumed");return out,offsets
 def commands(q):
  need(len(q)>=48,"application header")
  m,n,extent,flags=struct.unpack_from("<8s3Q",q,16)
  need(extent==len(q)-16 and 48+64*n<=len(q),"command extent")
  return m,flags,[struct.unpack_from("<8Q",q,48+64*j)for j in range(n)]
 def response(q):
  need(len(q)>=48,"response application")
  m,version,n,status=struct.unpack_from("<8s3Q",q,16);need(m==b"HTORSP03"and version==3,"response ABI")
  if status:need(n==0 and len(q)==48,"complete atomic refusal")
  return n,status
 def trace(root,rel,image):
  path=root/rel;t=load(path);d=path.parent
  need(t["clean_eof"]is True and t["exit_code"]==0 and not t["cleanup_errors"]and t["process_stopped"]and not t["automatic_request_retry"]and t["error"]is None,"clean original transport")
  need(t["binary_before"]==t["binary_after"]==image,"one same image")
  request=read(d/"requests.frames.bin",t["requests.frames.bin"]);reply=read(d/"responses.frames.bin",t["responses.frames.bin"])
  event_raw=read(d/"frames.jsonl",t["frames.jsonl"])
  need(pin(read(d/"stderr.bin"))==t["stderr"]==EMPTY and pin(read(d/"stdout-after-responses.bin"))==t["stdout_after_responses"]==EMPTY,"actual EOF byte files")
  qs,qo=split(request,b"HTOWNR01");rs,ro=split(reply,b"HTOWNS01");events=[json.loads(x)for x in event_raw.splitlines()]
  need(len(qs)==len(rs)==len(events)==t["completed_frames"]==t["attempted_frames"],"entire physical population")
  for i,(q,r,e)in enumerate(zip(qs,rs,events),1):
   need(e["frame"]==i and e["request"]==pin(q)and e["response"]==pin(r),"each original frame pin")
   _,status=response(r);need(e["status"]==status and "transport_error"not in e,"each original response status")
  return {"request":request,"reply":reply,"qs":qs,"rs":rs,"qo":qo,"ro":ro,"events":events,"transport":t}
 failure=None
 try:
  read(Path(__file__).absolute())
  before=load(a.baseline/"report.json");after=load(a.candidate/"report.json")
  contract=load(a.public_error_binding,{"bytes":10936,"sha256":"6dacb3d2d19b63315176b5a7e3a0ec47aed99f97c60da764e47adaa1159f4f00"})
  need(after["public_error_contract_binding"]==pin(read(a.public_error_binding)) and after["two_public_error_type_contracts_explicitly_versioned"],"actual explicitly versioned public exception contract")
  need(set(contract["tests"])=={"tests/python_grad_mode_r42_v1/test_native.py","tests/f64_paired_r43_v1/test_live.py"} and contract["public_backward_status_domain"]==[6],"only two fixed status6 controls")
  need(contract["native_protocol_assertions_unchanged"] and contract["original_numerical_input_population_and_comparison_bytes_preserved"],"fixed original numerical and raw-protocol scope")
  need(before["status"]=="PASS"and before["passed_phases"]==10,"actual original baseline pass")
  need(after["status"]=="FAILURES_PRESERVED"and after["passed_phases"]==7,"preserved original count failures")
  need(before["image"]==after["image"]and after["image"]["sha256"]==a.expected_image_sha256,"same real native image")
  image=after["image"]
  for root,report in((a.baseline,before),(a.candidate,after)):
   need(report["all_inputs_unchanged"]and report["all_original_requests_inverse"],"original qualification input contracts")
   if root==a.baseline:need(report["all_original_test_controller_observer_expected_bytes_unchanged"],"original baseline sources")
   else:need(report["all_original_test_controller_observer_expected_bytes_unchanged"]is False and report["all_original_numeric_inputs_and_comparisons_unchanged"],"explicit public exception-only source transition")
   original=load(root/"inputs-before.json");final=load(root/"inputs-after.json",report["inputs"]);need(original==final,"complete original physical input identity")
   for path,e in final.items():read(Path(path),e);need(physical(Path(path))==e["physical"],"original nine fields remain unchanged")
   client=report["client"];need(len(client)==14,"complete fourteen-module binding")
   for name,e in client.items():read(root/"control-tree/bindings/python/heptatorch"/name,e)
  pkg=a.repository/"tools/current_runtime/public_complex_version_joint_r43_v1/regression"
  fixed=load(pkg/"FROZEN_INPUTS.json",{"bytes":11272,"sha256":"b5b740b8abc1723e24d7774731e6492f9df37d5501bc9bcfc8e64ce4424b3a0d"});plan=load(pkg/"ORIGINAL_PHASES.json",fixed["original_phases"])
  need(len(plan)==10,"all original ten populations")
  for name,e in fixed["files"].items():
   original=read(pkg/"frozen"/name,e)
   need(read(a.baseline/"control-tree"/name)==original,"whole original baseline observer/controller/reference bytes")
   expected=original
   if name in contract["tests"]:
    item=contract["tests"][name]
    need(read(a.public_error_binding.parent/"before"/name,item["before"])==original,"exact fixed original test")
    expected=read(a.public_error_binding.parent/"after"/name,item["after"]);candidate=original
    for change in item["edits"]:
     old,new=change["before"].encode(),change["after"].encode();need(candidate.count(old)==1,"one explicit public error check edit");candidate=candidate.replace(old,new,1)
    need(candidate==expected,"whole derived test source")
    for change in reversed(item["edits"]):
     old,new=change["before"].encode(),change["after"].encode();need(candidate.count(new)==1,"one complete test inverse");candidate=candidate.replace(new,old,1)
    need(candidate==original,"whole original test inverse")
   need(read(a.candidate/"control-tree"/name)==expected,"all original test bytes except exact explicit exception boundary")
  bpaths={str(x.relative_to(a.baseline))for x in(a.baseline/"observations").rglob("transport.json")}
  apaths={str(x.relative_to(a.candidate))for x in(a.candidate/"observations").rglob("transport.json")}
  need(bpaths==apaths and bpaths,"all original trace session names")
  for rel in sorted(bpaths):
   b=trace(a.baseline,rel,image);c=trace(a.candidate,rel,image)
   keptq=[];keptr=[];inserted=[];cursor=0
   for i,(q,r)in enumerate(zip(c["qs"],c["rs"])):
    if cursor<len(b["qs"])and q==b["qs"][cursor]and r==b["rs"][cursor]:
     keptq.append(q);keptr.append(r);cursor+=1;continue
    magic,flags,words=commands(q)
    need(magic==b"HTORCH03"and flags==0 and words==[(60133,0,0,0,0,0,0,0)]and len(q)==112,"only exact added opcode60133 frame: "+rel+" frame "+str(i+1))
    need(i>0 and commands(c["qs"][i-1])[2][0][0]==57,"warning query follows original public backward")
    n,st=response(r);need(n==1 and st==0 and len(r)>=80,"successful warning query")
    op,err,value,length=struct.unpack_from("<4Q",r,48);payload=r[80:]
    need(op==60133 and err==0 and len(payload)==length,"exact warning record")
    if value==0:need(length==0,"absent event empty")
    else:
     need(value==1 and length==144,"present event ABI")
     v=struct.unpack("<2Q4Q4q4Q4q",payload);gr,pr=v[:2]
     need(gr<=4 and pr<=4 and all(x==0 for x in v[2+gr:6]+v[6+gr:10]+v[10+pr:14]+v[14+pr:18]),"complete native warning shape/stride padding")
    inserted.append({"candidate_frame":i+1,"before_original_frame":cursor+1,"request_offset":c["qo"][i],"response_offset":c["ro"][i],"request_hex":q.hex(),"response_hex":r.hex(),"request":pin(q),"response":pin(r),"event_value":value})
   need(cursor==len(b["qs"]),"every baseline frame preserved")
   need(b"".join(keptq)==b["request"]and b"".join(keptr)==b["reply"],"whole physical streams after exact deletion")
   iq={x["candidate_frame"]-1:x for x in inserted};rq=[];rr=[];j=0
   for i in range(len(c["qs"])):
    if i in iq:rq.append(bytes.fromhex(iq[i]["request_hex"]));rr.append(bytes.fromhex(iq[i]["response_hex"]))
    else:rq.append(b["qs"][j]);rr.append(b["rs"][j]);j+=1
   need(j==len(b["qs"])and b"".join(rq)==c["request"]and b"".join(rr)==c["reply"],"whole streams recovered by original bytes plus exact inserted frames")
   group=Path(rel).parts[1];g=groups[group];g.update({"sessions":1,"baseline_frames":len(b["qs"]),"candidate_frames":len(c["qs"]),"inserted_warning_frames":len(inserted),"baseline_request_bytes":len(b["request"]),"candidate_request_bytes":len(c["request"]),"baseline_response_bytes":len(b["reply"]),"candidate_response_bytes":len(c["reply"])})
   rows.append({"trace":rel,"baseline_frames":len(b["qs"]),"candidate_frames":len(c["qs"]),"inserted_warning_frames":inserted,"baseline_request":pin(b["request"]),"baseline_response":pin(b["reply"]),"candidate_request":pin(c["request"]),"candidate_response":pin(c["reply"]),"full_stream_removal_and_inverse_insertion":True})
  for side in(a.baseline,a.candidate):
   first=side/"observations/lowrank100-results/cases";second=side/"observations/lowrank-replay100-results/cases"
   fs={str(x.relative_to(first))for x in first.rglob("requests.frames.bin")}
   ss={str(x.relative_to(second))for x in second.rglob("requests.frames.bin")}
   need(fs==ss and len(fs)==100,"complete independent replay population")
   for rel in sorted(fs):
    need(read(first/rel)==read(second/rel),"every independent replay request byte")
    response_rel=Path(rel).with_name("responses.frames.bin")
    need(read(first/response_rel)==read(second/response_rel),"every independent replay response byte")
  expected_failures={"lowrank100","lowrank-replay100","negative12"}
  need({x["name"]for x in after["phases"]if x["status"]=="FAIL"}==expected_failures,"only original physical frame count assertions failed")
  need(len(before["phases"])==len(after["phases"])==len(plan)==10,"full phase count")
  supervisor_keys=("cleanup_complete","all_owned_children_reaped","supervisor_reaped","all_child_stream_descriptors_closed","receipt_pipe_eof")
  for planned,old,new in zip(plan,before["phases"],after["phases"]):
   name=planned["name"];need(name==old["name"]==new["name"],"fixed population order")
   for root,result in((a.baseline,old),(a.candidate,new)):
    d=root/"observations"/name
    receipt=load(d/"supervision.json")
    need(receipt["exit_code"]==0 and not receipt["timed_out"]and all(receipt[k]is True for k in supervisor_keys),"complete original owned process")
    request=load(d/"request.json");proof=load(d/"request-inverse.json");environment=load(d/"environment-exec.json")
    need(proof["whole_original_request_inverse"]and proof["original"]==planned["request"]and proof["executed"]==request,"full original request inverse")
    transitioned=root==a.candidate and name in ("mode34","live32")
    need(proof["test_controller_observer_and_expected_bytes_unchanged"]is (not transitioned),"exact declared test-byte scope")
    if transitioned:need(proof["public_error_type_contract_transition"]and proof["all_original_numeric_inputs_and_comparisons_unchanged"],"explicit exception contract only")
    need(environment["argv"]==request["argv"]and environment["cwd"]==request["cwd"]and environment["explicit_environment"]==request["explicit_environment"]and environment["request"]==pin(read(d/"request.json")),"actual environment before exec")
    stdout=read(d/"stdout",result["stdout"]);stderr=read(d/"stderr",result["stderr"])
    need(result["exit_code"]==0 and result["entry_streams_closed"]and result["original_explicit_environment_verified"],"original process result")
    if planned["observed"]is None:
     need(re.search(r"Ran "+str(planned["expected"])+r" tests? in ",stderr.decode())is not None and stderr.decode().rstrip().endswith("OK"),"all original unittest assertions")
    else:
     actual=json.loads([x for x in stdout.decode().splitlines()if x.strip()][-1])
     need(actual==result["original_program_terminal_summary"],"actual stdout summary unchanged")
     for key,expected in planned["observed"].items():
      if expected is not None and key!="frames":need(actual.get(key)==expected,"all original nontransport summary fields")
     if planned["observed"]["frames"]is not None:
      stats=groups[name+"-results"];want=stats["baseline_frames"if root==a.baseline else"candidate_frames"]
      need(actual["frames"]==want,"summary exact actual physical population")
      need(stats["baseline_frames"]==planned["observed"]["frames"]and stats["candidate_frames"]==stats["baseline_frames"]+stats["inserted_warning_frames"],"exact accounted frame transition")
   if name in expected_failures:
    need(new["error"]=={"type":"AssertionError","message":"exact original terminal summary field: frames"},"precise original failure retained")
   else:need(new["status"]=="PASS","unaffected original phase passes")
   phase_rows.append({"name":name,"status":"PASS_ORIGINAL_ASSERTIONS_WITH_EXACT_WARNING_FRAME_ACCOUNTING","expected_cases":planned["expected"],"original_report_status":new["status"],"original_failure":new.get("error"),"physical_group":dict(groups.get(name+"-results",{}))})
  need(before["client_index"]=={"bytes":1786,"sha256":"92f3b132d130b3bfa690b36cd5009a85b0d47e85fc062a62c54bf2871835a375"},"fixed original memory14 v1 baseline")
  need(after["client_index"]in({"bytes":1786,"sha256":"6e7cf0017e682601a8bf67e225d53504086a9d0a2ee5b85399033759c7a251da"},{"bytes":1786,"sha256":"74450a4716f3a9c3ac0cf85f0458ef76a8467bad4791c70773e69206d31047e2"}),"explicit warning v2 or error-boundary v3")
  need(pin(enc(before["client"]))==before["client_index"]and pin(enc(after["client"]))==after["client_index"],"full client index bytes")
  need(set(before["client"])==set(after["client"])and {n for n in before["client"]if before["client"][n]!=after["client"][n]}=={"_tensor.py"},"only exact public tensor module increment")
 except BaseException as error:
  failure={"type":type(error).__name__,"message":str(error)}
 unchanged=True;changed=[]
 for name,e in watch.items():
  p=Path(name)
  if physical(p)!=e["physical"]or pin(p.read_bytes())!={k:e[k]for k in("bytes","sha256")}:
   unchanged=False;changed.append(name)
 if not unchanged:failure={"type":"InputIdentityChange","paths":changed}
 inputs=put("inputs-after.json",watch)
 stream_proof=put("complete-stream-inverse.json",{"sessions":rows,"groups":{k:dict(v)for k,v in groups.items()}})
 report={"schema":"heptatorch.public-memory-warning.physical-transition.r45.v1","status":"PASS"if failure is None else"FAILURES_PRESERVED","scope":"all original numerical/lifetime/ownership/mode assertions with two exact public-error-type bindings, plus complete raw removal and inverse insertion of opcode60133 warning frames","public_error_contract_binding":pin(a.public_error_binding.read_bytes()),"image":after["image"]if "after"in locals()else None,"client":after["client"]if "after"in locals()else None,"client_index":after["client_index"]if "after"in locals()else None,"all_inputs_unchanged":unchanged,"original_count_failure_reports_preserved":True,"original_reports":{"baseline":pin((a.baseline/"report.json").read_bytes()),"candidate":pin((a.candidate/"report.json").read_bytes())},"phases":phase_rows,"passed_phases":len(phase_rows)if failure is None else 0,"trace_sessions":len(rows),"baseline_frames":sum(x["baseline_frames"]for x in rows),"candidate_frames":sum(x["candidate_frames"]for x in rows),"inserted_warning_frames":sum(len(x["inserted_warning_frames"])for x in rows),"all_request_response_bytes_compared":failure is None,"all_inverse_insertions_equal_original_complete_streams":failure is None,"strict_independent_replay100":failure is None,"inputs":inputs,"complete_stream_proof":stream_proof,"failure":failure}
 rp=put("report.json",report);put("request.json",{"argv":sys.argv,"stdin_bytes":0});put("controller.py",Path(__file__).read_bytes())
 print(json.dumps({"status":report["status"],"passed_phases":report["passed_phases"],"trace_sessions":len(rows),"baseline_frames":report["baseline_frames"],"candidate_frames":report["candidate_frames"],"warning_frames":report["inserted_warning_frames"],"report":rp,"failure":failure},sort_keys=True),flush=True)
 raise SystemExit(0 if failure is None else 2)
if __name__=="__main__":main()
