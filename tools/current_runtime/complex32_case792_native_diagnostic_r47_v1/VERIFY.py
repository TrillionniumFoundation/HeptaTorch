#!/usr/bin/env python3
"""Read only original case792 records; never runs clients, native, or a compiler."""
import base64,hashlib,json,pathlib,struct,sys
D=pathlib.Path(__file__).resolve().parent
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
M=json.loads((D/"MANIFEST.json").read_bytes());raw={}
for name,p in M["files"].items():
 b=(D/name).read_bytes();assert pin(b)==p,name;raw[name]=b
R=json.loads(raw["records/REPORT.json"]);case=json.loads(raw["controls/ORIGINAL_CASE792.json"]);want=case["expected"]
assert case["case"]["id"]==792 and case["case"]["shape"]==[6]and case["case"]["memory_format"]=="preserve_format"
assert R["status"]=="PASS_CASE792_TWO_CLIENT_ENTRY_AND_THREE_BACKWARDS_EXACT_DIAGNOSTIC_ONLY"and R["error"]is None
assert len(R["observations"])==2 and len(R["children"])==2 and len(R["comparisons"])==42
assert R["Owner_capture_replay_executed"]is False and R["warning_equivalence_admission"]is False and R["complete_original257_C32"]is False and R["complete_original3043"]is False
def snapshot(s):
 assert s["metadata"]["kind"]==s["raw"]["kind"]=="value"
 return dict(s["metadata"]["value"],raw_hex=s["raw"]["value"])
comparisons=0
for row in R["observations"]:
 assert snapshot(row["input_before"])==want["before"]["input"]["value"];comparisons+=1
 assert row["requires_grad_property"]["kind"]=="value"and row["requires_grad_property"]["value"]is True;comparisons+=1
 assert snapshot(row["output"])==want["forward"]["state"]["output"]["value"];comparisons+=1
 assert len(row["backward"])==3
 for j,step in enumerate(row["backward"]):
  w=want["backward"][j]
  assert step["index"]==j and step["retain_graph"]==case["case"]["backward"][j]["retain_graph"]
  assert step["result"]["kind"]==w["result"]["kind"]=="value"and step["result"]["value"]==w["result"]["value"]is None;comparisons+=1
  assert step["gradient"]["kind"]=="value"and snapshot(step["gradient"]["value"])==w["after"]["root_grad"]["value"];comparisons+=1
  assert snapshot(step["input_after"])==w["after"]["input"]["value"];comparisons+=1
  assert snapshot(step["output_after"])==w["after"]["output"]["value"];comparisons+=1
  assert snapshot(step["seed_before"])==w["seed"]["value"];comparisons+=1
  assert snapshot(step["seed_after"])==w["seed_after"]["value"];comparisons+=1
assert comparisons==42 and all(x["matched"]is True for x in R["comparisons"])
def frames(b,magic):
 o=0;out=[]
 while o<len(b):
  assert o+16<=len(b)
  m,n=struct.unpack_from("<8sQ",b,o);assert m==magic and o+16+n<=len(b)
  out.append((o,b[o:o+16+n],b[o+16:o+16+n]));o+=16+n
 assert o==len(b);return out
total=0
for role,count in(("canonical",86),("matching",131)):
 t=json.loads(raw["records/trace/"+role+"/transport.json"])
 assert t["attempted_frames"]==t["completed_frames"]==count and t["exit_code"]==0 and t["clean_eof"]and t["process_stopped"]and t["error"]is None and not t["cleanup_errors"]and t["automatic_request_retry"]is False
 assert t["stderr"]["bytes"]==t["stdout_after_responses"]["bytes"]==0
 assert t["binary_before"]==t["binary_after"]=={k:R["inputs"]["native"][k]for k in("bytes","sha256")}
 q=base64.b64decode(raw["records/wire/"+role+"/requests.frames.bin.b64"].strip(),validate=True)
 s=base64.b64decode(raw["records/wire/"+role+"/responses.frames.bin.b64"].strip(),validate=True)
 assert pin(q)==t["requests.frames.bin"]and pin(s)==t["responses.frames.bin"]
 qs=frames(q,b"HTOWNR01");rs=frames(s,b"HTOWNS01");ev=[json.loads(x)for x in raw["records/trace/"+role+"/frames.jsonl"].splitlines()]
 assert len(qs)==len(rs)==len(ev)==count
 for i,(a,b,e)in enumerate(zip(qs,rs,ev)):
  assert e["frame"]==i+1 and e["request"]==pin(a[1])and e["response"]==pin(b[1])
  body=b[2];assert len(body)>=32
  magic,version,n,status=struct.unpack_from("<8s3Q",body);assert magic==b"HTORSP03"and version==3 and status==e["status"]
  at=32
  if status:assert n==0 and len(body)==32
  else:
   for _ in range(n):
    assert at+32<=len(body);opcode,error,value,length=struct.unpack_from("<4Q",body,at);assert error==0 and at+32+length<=len(body);at+=32+length
   assert at==len(body)
 total+=count
assert total==217
gaps=json.loads(raw["records/WARNING_GAPS.json"]);assert gaps["full_warning_admission"]is False and len(gaps["warning_differences"])==6
for phase in("native","preparation"):
 t=json.loads(raw["records/"+phase+"/PROCESS_TERMINAL.json"])
 assert t["state"]=="succeeded"and t["exit_code"]==0 and t["output_complete"]and t["output_durable"]and not t["timed_out"]and not t["cancelled"]
print(json.dumps({"status":"PASS_ORIGINAL_CASE792_RECORDS_READ_ONLY","files":len(raw),"full_value_metadata_comparisons":42,"complete_wire_frames":217,"warning_discrepancies_preserved":6,"Owner_replay_qualification":False,"all257_qualification":False,"native_executed":False},sort_keys=True))
