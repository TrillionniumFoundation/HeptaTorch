#!/usr/bin/env python3
"""Read the entire published component and the original bounded-model records.
This does not rerun SOURCE, the model, compiler, native code or Torch.
"""
import argparse,base64,collections,hashlib,json,pathlib,struct,sys,zlib
P=pathlib.Path
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def parse(raw):
 def unique(rows):
  r={}
  for k,v in rows:need(k not in r,"duplicate JSON key");r[k]=v
  return r
 return json.loads(raw,object_pairs_hook=unique)
def main():
 ap=argparse.ArgumentParser(description=__doc__,allow_abbrev=False);ap.add_argument("--output",type=P);a=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"use Python -I -S -B")
 here=P(__file__).absolute().parent;lock=parse((here/"LOCK.json").read_bytes());mr=(here/"MANIFEST.json").read_bytes()
 need(pin(mr)==lock["manifest"],"whole manifest");M=parse(mr);files={}
 need(set(p.relative_to(here).as_posix()for p in here.rglob("*")if p.is_file())==set(M["files"])|{"MANIFEST.json","LOCK.json"},"complete package membership")
 for n,e in M["files"].items():
  p=here/n;need(n and str(P(n))==n and not P(n).is_absolute()and".."not in P(n).parts,"relative file")
  need(not any(x.is_symlink()for x in(p,*p.parents)),"ordinary package file");b=p.read_bytes();need(pin(b)==e,"full member identity "+n);files[n]=b
 def J(n):return parse(files[n])
 q=J("records/job/request.json");e=J("records/job/exit.json");w=J("records/job/exit.witness.json");s=J("records/API_STATUS.json");api=J("records/API_READ.json");r=J("records/ACTUAL_MODEL_REPORT.json");model=J("records/COMMAND_MODEL_REPORT.json")
 need(q["job_id"]==e["job_id"]==w["job_id"]==s["job_id"]==api["job_id"]=="1a2bb3cdd3b-49c7-45d6","actual job identity")
 need(q["launch_nonce"]==e["launch_nonce"]==w["launch_nonce"]==s["launch_nonce"],"actual nonce")
 need(q["args"]==["-I","-S","-B","-c",files["records/CONTROL.py"].decode()]and q["executable"]=="/usr/bin/python3"and q["env"]=={},"original executable/controller/environment")
 need(q["timeout_seconds"]==180 and q["memory_max_bytes"]==2147483648 and q["nice"]==0 and q["cpu_quota_percent"]is None,"original model resource declaration")
 need(w["exit_sha256"]==pin(files["records/job/exit.json"])["sha256"],"complete exit witness")
 for row in(e,s):
  need(row["exit_code"]==0 and row["timed_out"]is False and row["cancelled"]is False and row["output_complete"]is True and row["output_durable"]is True,"actual terminal success")
  for side in("stdout","stderr"):
   b=files["records/job/"+side+".log"];need(row["log_bytes"][side]=={"seen":len(b),"stored":len(b)}and row["log_errors"][side]is None and row["log_synced"][side]is True and row["log_truncated"][side]is False,"complete actual streams")
 need(s["state"]=="succeeded"and s["terminal_publication_confirmed"]is True,"actual status")
 for side in("stdout","stderr"):
  row=api[side];b=files["records/job/"+side+".log"]
  need(row["offset"]==0 and row["next_offset"]==row["size"]==len(b)and row["eof"]is True and bytes.fromhex(row["bytes_hex"])==b and row["text"].encode()==b,"API full stream equality")
 need(files["records/job/stdin.bin"]==files["records/INPUT.json"],"original entire stdin")
 Q=J("records/INPUT.json")
 for n,row in Q["files"].items():need(row["text"].encode()==files[n]and {k:row[k]for k in("bytes","sha256")}==pin(files[n]),"actual whole model input")
 need(r["status"]=="PASS_ORIGINAL80232_640_22_COMMAND_MODEL_ONLY"and r["memory_max"]=="2147483648"and r["counts"]=={"wire_descriptor_states":80232,"callee_contract_states":640,"negative_controls":22},"live resource and actual controls")
 need(r["finished_time_ns"]>r["started_time_ns"]and r["report"]["bytes"]==len(files["records/COMMAND_MODEL_REPORT.json"])and r["report"]["sha256"]==pin(files["records/COMMAND_MODEL_REPORT.json"])["sha256"],"whole actual model report")
 last=parse(files["records/job/stdout.log"].splitlines()[-1]);need(last["status"]==r["status"]and {k:last["actual_report"][k]for k in("bytes","sha256")}==pin(files["records/ACTUAL_MODEL_REPORT.json"]),"final original stdout descriptor")
 for n,p in model["inputs"].items():need(pin(files[n])==p,"original model whole source identities")
 need(model["wire_descriptor_states"]==80232 and model["callee_contract_states"]==640 and len(model["negative_controls"])==22 and all(x["detected"]for x in model["negative_controls"]),"original full controls")
 text=files["records/MODEL.jsonl.zlib.b64"];need(text.endswith(b"\n")and text.count(b"\n")==1,"single base64 member")
 packed=base64.b64decode(text[:-1],validate=True);need(pin(packed)==model["transcript"]["compressed"],"whole packed trace")
 d=zlib.decompressobj();raw=d.decompress(packed)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==model["transcript"]["uncompressed"],"whole decoded trace")
 counts=collections.Counter()
 for line in raw.splitlines():counts[parse(line)["kind"]]+=1
 need(sum(counts.values())==model["transcript"]["rows"]==80894 and counts=={"wire_descriptor":80232,"publication_lifetime":75,"callee_result_propagation":405,"argument_address_propagation":160,"negative_control":22},"complete trace population")
 wire=J("evidence/ACTUAL_CASE36_FRAME17.json");request=wire["target_frames"]["requests.frames.bin"];response=wire["target_frames"]["responses.frames.bin"]
 for t,magic in((request,b"HTOWNR01"),(response,b"HTOWNS01")):
  container=bytes.fromhex(t["whole_container_hex"]);body=bytes.fromhex(t["whole_body_hex"])
  need(pin(container)==t["container"]and pin(body)==t["body"]and container[:8]==magic and struct.unpack_from("<Q",container,8)[0]==len(body)and container[16:]==body and t["ordinal_zero_based"]==16,"actual frame17 complete container")
 need(struct.unpack_from("<Q",bytes.fromhex(request["whole_body_hex"]),32)[0]==60018 and struct.unpack_from("<Q",bytes.fromhex(response["whole_body_hex"]),24)[0]==7,"actual opcode60018/status7")
 for n,b in files.items():need((here/n).read_bytes()==b,"all final complete readbacks")
 report=dict(schema="r47.public60018.bridge.package-readback.v1",status="PASS_COMPLETE_PACKAGE_AND_ORIGINAL_BOUNDED_MODEL_RECORDS",files=len(files)+2,model_states=80232,callee_states=640,negative_controls=22,trace_rows=80894,trace=model["transcript"],original_case36_opcode=60018,original_case36_status=7,source_gate_executed=False,model_reexecuted=False,native_executed=False,compiler_executed=False,Torch_executed=False,actual_candidate_source=None,actual_candidate_cold=None,actual_candidate_native=None)
 encoded=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode()
 if a.output:
  target=a.output.absolute();need(not target.exists()and here not in target.parents,"fresh report outside package");target.parent.mkdir(parents=True,exist_ok=True)
  with target.open("xb")as f:f.write(encoded)
  need(target.read_bytes()==encoded,"complete report readback")
 print(encoded.decode(),end="");return 0
if __name__=="__main__":raise SystemExit(main())
