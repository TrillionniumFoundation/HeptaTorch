#!/usr/bin/env python3
"""Actual metadata/history HIA on the complete captured case804 Owner stream.
No backward, native image, response encoder, collector or Torch executes here.
The original numerical/reference failures and successful later native runs stay
distinct from these source-model observations.
"""
import hashlib,importlib.util,json,lzma,struct,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(ok,msg):
 if not ok:raise AssertionError("case804 getter modes: "+msg)
def load(path,name):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);sys.modules[name]=m
 exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def check(p,candidate,output=None):
 manifest=json.loads(p.read(HERE/"case804-inputs.json"));files={}
 for path,row in manifest["fixture_inputs"].items():
  raw=p.read(Path(path),row["sha256"]);need(len(raw)==row["bytes"],"complete immutable original input");files[path]=raw
 root=Path(manifest["root"]);report=json.loads(files[str(root/"report.json")])
 need(report["original_index"]==804 and report["fresh_original_reference_exactly_matches_recorded"],"unchanged original case804")
 probes={x["mode"]:x for x in report["reference_probes"]}
 need(probes["metadata-only"]["after_old_backward"]["input"] is not None,"fixed metadata-only reference retains old input gradient")
 need(probes["explicit-grad-fn"]["after_old_backward"]["input"] is None,"fixed explicit grad_fn reference changes old retained target")
 events=[json.loads(x) for x in files[str(root/"native-old1052-case804/owner-events.jsonl")].decode().splitlines()]
 frames=files[str(root/"native-old1052-case804/requests.frames.bin")];at=0;packets=[]
 for event in events:
  need(frames[at:at+8]==b"HTOWNR01","complete original request frame")
  length=struct.unpack_from("<Q",frames,at+8)[0];body=frames[at+16:at+16+length];at+=16+length
  need(len(body)==length and sha(body)==event["request_sha256"] and length==event["request_bytes"],"whole request SHA and extent")
  need(body[:8]==b"HTORCH03","Tensor protocol, not HTOSOBJ1")
  count=struct.unpack_from("<Q",body,8)[0]
  commands=[struct.unpack_from("<8Q",body,32+64*i) for i in range(count)]
  packets.append((event,commands))
 need(at==len(frames) and len(packets)==56,"all original request frames and terminal EOF")
 h=load(HERE/"history_model.py","explicit_gradfn_case804_history")
 call,provenance=h.engine(p,candidate);metadata=[];stale=[]
 for event,commands in packets:
  if len(commands)!=1 or commands[0][0]!=13:continue
  command=commands[0];need(command[2:]==(0,)*6,"every actual original metadata field was zero")
  row=event["before"];packed=files[str(root/row["path"])];raw=lzma.decompress(packed)
  need(sha(raw)==row["sha256"] and len(raw)==row["bytes"],"whole original physical Owner before metadata")
  m=h.Memory(raw);call(m,command[1],mode=0)
  need(bytes(m.raw)==raw,"mode0 preserves every physical Owner byte on every original case804 metadata frame")
  metadata.append(dict(frame=event["frame"],phase=event["phase"],complete_Owner_unchanged=True,owner_sha256=sha(raw)))
  node_id=m.q(m.row(1,command[1])+48);node=m.node(node_id)
  if node[83] and node[82]!=m.q(m.row(3,node[28])+16):stale.append((event,command,node_id,raw))
 need(len(stale)==1 and stale[0][0]["frame"]==34,"exact original stale metadata trigger")
 event,command,node_id,raw=stale[0];m=h.Memory(raw);old=m.node(node_id);versions=m.version_rows();storage=m.storage_payloads()
 call(m,command[1],mode=1);need(m[0]==0,"explicit actual history refresh succeeds")
 current=m.node(node_id)
 need(current[5]==44 and current[6]==current[80],"real AsStrided edge is the ultimate base")
 need(current[82]==m.q(m.row(3,current[28])+16),"actual unchanged Version becomes current history epoch")
 recorded_after=event["after"];after=lzma.decompress(files[str(root/recorded_after["path"])])
 need(sha(after)==recorded_after["sha256"],"whole old actual native refreshed Owner")
 native_after=h.Memory(after).node(node_id)
 fields=[4,5,6,7,9,10,24,27,28,29,40,73,74,76,78,80,81,82,83]
 need(all(current[i]==native_after[i] for i in fields),"explicit mode matches captured real refresh topology and retained-target routing")
 need(m.version_rows()==versions and m.storage_payloads()==storage,"Version and all non-descriptor Storage complete bytes stay exact")
 refreshed=bytes(m.raw)
 for mode in (0,1,0,1):
  call(m,command[1],mode=mode);need(bytes(m.raw)==refreshed,"same-epoch metadata/grad_fn mode switching is byte-idempotent")
 result=dict(status="PASS_CASE804_ACTUAL_HIA_MODE_SPLIT_MODEL_ONLY",source_sha256=sha(candidate),
  original_frames=56,plain_metadata_frames=len(metadata),rows=metadata,stale_frame=34,
  original_input_node=node_id,original_topology={str(i*8):old[i] for i in fields},
  explicit_topology={str(i*8):current[i] for i in fields},
  mode0_complete_Owner_byte_identical=True,explicit_mode_preserves_actual_captured_history=True,
  original_actual_reference_report_sha256=sha(files[str(root/"report.json")]),
  provenance=provenance(),backward_executed=False,native_executed=False,Torch_executed=False,
  metadata804_requires_fresh_native_execution=True,original15_requires_fresh_native_execution=True,
  graph_collector_executed=False,response_encoder_executed=False,allocator_growth_executed=False)
 if output is not None:
  with Path(output).open("x") as f:json.dump(result,f,sort_keys=True,indent=2);f.write("\n")
 return result
