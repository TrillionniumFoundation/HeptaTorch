#!/usr/bin/env python3
"""Verify the immutable partial-record archive; do not execute product code."""
import base64,hashlib,json,re,sys,zlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def need(x,m):
 if not x:raise AssertionError(m)
def read(name):return (ROOT/name).read_bytes()
M=json.loads(read("MANIFEST.json"))
need(M["schema"]=="r47.fp8-query8106.partial-recovery.archive-manifest.v1","manifest schema")
rows=M["files"];names=[r["path"]for r in rows]
need(len(names)==len(set(names)),"unique archive members")
need(sorted(p.relative_to(ROOT).as_posix()for p in ROOT.rglob("*")if p.is_file())==sorted(names+["MANIFEST.json"]),"closed archive membership")
for r in rows:
 p=Path(r["path"]);need(not p.is_absolute()and ".."not in p.parts,"relative archive member")
 need(pin(read(r["path"]))=={k:r[k]for k in("bytes","sha256")},"complete member identity "+r["path"])
I=json.loads(read("proof/INDEX.json"));parts=[];at=0
for r in I["parts"]:
 b=base64.b64decode(read(r["path"]).strip(),validate=True)
 need(r["offset"]==at and len(b)==r["decoded_bytes"]and hashlib.sha256(b).hexdigest()==r["decoded_sha256"],"contiguous exact compressed chunk")
 parts.append(b);at+=len(b)
packed=b"".join(parts)
need(pin(packed)=={"bytes":1262746,"sha256":"edf83b876fc50e2d87036dc94c11f044ce2d99729096e9283acd801a165a0332"}==I["compressed"],"entire original compressed proof")
d=zlib.decompressobj();raw=d.decompress(packed,10452071)
need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)=={"bytes":10452070,"sha256":"1e3f8f6668250ad75d94c057be12009e2179e9933f782a46569d966a9e23800b"}==I["decoded"],"bounded whole decoded proof")
P=json.loads(raw);R=json.loads(read("records/REPORT.json"));H=json.loads(read("records/HANDOFF.json"))
need(pin(read("original-v1/SOURCE.py"))==P["inputs"]["source"]and json.loads(read("original-v1/INPUTS.raw.json"))==P["inputs"],"original source and raw request binding")
for path,text in P["all_original_small_file_utf8"].items():
 need(pin(text.encode())=={k:P["all_read_file_identities"][path][k]for k in("bytes","sha256")},"embedded original metadata "+path)
need(R["status"]=="PASS_READONLY_EXISTING_PARTIAL_PROOF_RECOVERY_ONLY"and R["original_diagnostic_v1"]["exit_code"]==-14 and R["original_diagnostic_v1"]["qualification"]is None,"V1 failure remains separate")
need(R["full3043_qualification"]is None and R["matching_executed"]is False and P["qualification"]is None,"no full3043 qualification")
need(H["report"]["bytes"]==len(read("records/REPORT.json"))and H["report"]["sha256"]==hashlib.sha256(read("records/REPORT.json")).hexdigest(),"exact report handoff")
launch=json.loads(read("controls/H_REQUEST.json"));need(launch["args"][:4]==["-I","-S","-B","-c"],"Python invocation")
need(launch["args"][4].encode()==launch["args"][6].encode()==read("controls/RECOVER.py")and launch["args"][5].encode()==read("controls/INPUTS.raw.json"),"complete original executable and input argument bytes")
need(pin(read("controls/RECOVER.py"))=={k:R["source"][k]for k in("bytes","sha256")}and pin(read("controls/INPUTS.raw.json"))=={k:R["inputs"][k]for k in("bytes","sha256")},"actual report control pins")
term=json.loads(read("actual/PTY_READ.json"));out=bytes.fromhex(term["bytes_hex"])
need(term["status"]["state"]=="exited"and term["status"]["exit_code"]==0 and term["output_complete"]is True and not term["truncated_before_offset"],"actual recovery terminal")
need(term["offset"]==0 and term["next_offset"]==term["available_end"]==len(out)and hashlib.sha256(out).hexdigest()==term["chunk_sha256"]and out==read("actual/TERMINAL_OUTPUT.raw"),"whole unmodified terminal bytes")
last=json.loads(out.decode().splitlines()[-1]);need(last["report"]==H["report"]and last["status"]==R["status"],"actual terminal report descriptor")
need(len(P["tasks"])==len(R["results"])==6,"exact original six inspected tasks")
fields=["ordinal","case_range","capture_complete_terminal","capture_frames","capture_owner_records","replay_last_frame","replay_last_completed_frame","replay_last_record","owner_replay_record_exists","owner_replay_persisted_reads","request_case_intervals","owner_case_context","neighbour_case_ids","case_mapping_scope","capture_selected_opcode_counts","replay_selected_opcode_counts","missing_task_final_outputs","qualification"]
for t,r in zip(P["tasks"],R["results"]):
 need({k:t["summary"][k]for k in fields}=={k:r[k]for k in fields},"complete summary equality")
 if t["replay"]is not None:
  z=t["replay"]["requests"]["selected"][str(r["replay_last_frame"])]
  need(z["request"]==r["request"]and z["container"]==r["request_container"]and pin(bytes.fromhex(z["whole_container_hex"]))==z["container"],"whole stopped request")
D=json.loads(read("records/TERMINAL_DETAILS.json"))
for t,z in zip(P["tasks"],D["items"]):
 c=t["capture"]
 identities=None if c is None else {key:None if value is None else {k:value["file"][k]for k in("path","bytes","sha256")}for key,value in(("requests",c["requests"]),("responses",c["responses"]),("index",c["index"]))}
 expected={"ordinal":t["summary"]["ordinal"],"capture_terminal":t["capture_terminal"],"replay_terminal":t["replay_terminal"],"capture_last_rows":None if c is None else c["index"]["rows"][-4:],"capture_last_requests":[]if c is None else list(c["requests"]["selected"].values())[-4:],"capture_binary_identity":identities,"replay_owner_record":t["owner_replay"],"owner_summary":t["owner_summary"],"owner_rows":len(t["owner_index"])}
 need(z==expected,"complete terminal summary projection without timestamp conversion")
need([r["capture_complete_terminal"]for r in R["results"]]==[True,True,True,False,False,False],"three capture completions only")
need([r["replay_last_frame"]for r in R["results"]]==[11315,16288,16764,None,None,None],"recorded replay stopping frames")
print(json.dumps({"status":"PASS_PARTIAL_RECORD_ARCHIVE_ONLY","files":len(rows)+1,"compressed":I["compressed"],"decoded":I["decoded"],"full3043_qualification":None,"matching_executed":False,"native_executed":False},sort_keys=True))
