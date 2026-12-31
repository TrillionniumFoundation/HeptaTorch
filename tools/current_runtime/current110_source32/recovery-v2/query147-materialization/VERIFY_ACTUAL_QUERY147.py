#!/usr/bin/env python3
"""Verify complete immutable Query147 materialization evidence without execution."""
import argparse,hashlib,json,stat
from pathlib import Path

def pin(b):
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):
 return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def verify(root):
 root=Path(root);observed={}
 def take(name):
  raw=(root/name).read_bytes();observed[name]=pin(raw);return raw
 def read(name):return json.loads(take(name))
 R=read("report.json");binding=take("binding.json")
 Q=read("expected/PRODUCER_CONTRACT.json")
 assert binding==take("expected/QUERY_ASSET_UNIT_BINDING.json")
 launch=read("expected/LAUNCH.json");controller=take("expected/MATERIALIZE.py")
 assert pin(controller)=={k:Q["bootstrap_rows"]["MATERIALIZE.py"][k]for k in("bytes","sha256")}
 assert R["schema"]=="r54.c8fd.query-source-materialization.report.v1"
 assert R["status"]=="PASS_COMPLETE_CURRENT_QUERY_SOURCE_CONTROL_MATERIALIZATION_ONLY"
 assert R["resource"]==dict(cpu_seconds=15,memory_max_bytes=536870912,timeout_seconds=30)
 assert R["SOURCE_executed"]is False and R["model_executed"]is False and R["native_executed"]is False
 assert R["full_SOURCE_admission"]is None
 assert 0<=R["cpu_ns"]<15000000000 and 0<=R["elapsed_ns"]<30000000000
 assert R["written_files"]==Q["all27_rows"]and len(R["written_files"])==27
 all_rows=Q["all27_rows"];rb=R["all27_complete_readbacks"]
 assert len(rb)==27 and len({x["name"]for x in rb})==27
 for x in rb:assert x["entire_bytes_read"]is True and x["row"]==all_rows[x["name"]]
 asts={x["name"]:x for x in R["AST"]}
 expected_py={n for n in all_rows if n.endswith(".py")}
 assert len(asts)==8 and set(asts)==expected_py
 for n,x in asts.items():
  assert x["whole_AST_and_compile"]is True and x["pin"]=={k:all_rows[n][k]for k in("bytes","sha256")}
 expected_inverse={
  "query-page-cursor-v1/PAGE_CURSOR_QUERY_GROUP_TASK.py":(22,17238,"88cef724505c9cb6d5486f960739ba3ddea34d0377ad5c414ee27499bd888d4f"),
  "query-page-cursor-v1/PAGE_CURSOR_QUERY_INTEGRATION.py":(46,29628,"267e3e1ca4df526e585acc1b1ea1fe4b30fe89c8868b4f1db3736bca4ebfd521"),
  "query-page-cursor-v1/inputs/PAGE_CURSOR_WHOLE_SSA_CONTROL.py":(3,51758,"e4741d685ec559af3b0444942a28c562a7f210c716c1c214ec09b78ebcf051c1")}
 assert set(R["whole_inverses"])==set(expected_inverse)
 for n,(count,size,digest)in expected_inverse.items():
  a=R["whole_inverses"][n]
  assert a==dict(after={k:all_rows[n][k]for k in("bytes","sha256")},before=dict(bytes=size,sha256=digest),edits=count,whole_forward_inverse=True)
 expected={r["path"]:r for r in list(all_rows.values())+list(Q["bootstrap_rows"].values())}
 assert len(expected)==31 and len(R["inputs"])==31
 actual={x["row"]["path"]:x for x in R["inputs"]}
 assert len(actual)==31 and {p:x["row"]for p,x in actual.items()}==expected
 for p,x in actual.items():
  s=x["stat"]
  assert len(s)==9 and all(type(v)is int for v in s)
  assert stat.S_ISREG(s[2])and s[3]==1 and s[6]==x["row"]["bytes"]and s[7]>0 and s[8]>0
 for name,row in Q["bootstrap_rows"].items():
  info=read("bootstrap/"+name+"-file-info.raw.json")
  assert info["path"]==row["path"]and info["size"]==row["bytes"]and info["sha256"]==row["sha256"]
  s=actual[row["path"]]["stat"]
  assert [int(x)for x in info["version"].split(":")]==[s[0],s[1],s[6],s[7],s[8]]
 for name in("report","binding"):
  before=read("actual/"+name+"-before-file-info-retry-01.raw.json")
  after=read("actual/"+name+"-after-file-info.raw.json")
  assert before==after
  raw=take(name+".json");assert pin(raw)==dict(bytes=before["size"],sha256=before["sha256"])
  whole=read("actual/"+name+"-whole-binary-read.raw.json")
  import base64
  assert base64.b64decode(whole["data_base64"],validate=True)==raw
  assert whole["version"]==before["version"]and whole["eof"]is True
  assert whole["offset"]==0 and whole["next_offset"]==whole["size"]==len(raw)
  assert whole["chunk_sha256"]==before["sha256"]
 S=read("process/H_START.raw.json");T=read("process/H_STATUS.raw.json");W=read("process/H_STREAMS.raw.json")
 job=S["job"];assert S["audit_recorded"]is True and S["reused"]is False
 assert S["launch"]["ok"]is True and job["launch_state"]=="launched"and job["launch_error"]is None
 for k in("host","executable","args","cwd","idempotency_key"):assert job[k]==launch[k]
 assert job["env_keys"]==[]and launch["env"]=={}and launch["stdin"]==""
 assert launch["memory_max_bytes"]==536870912 and launch["timeout_seconds"]==35 and launch["nice"]==19
 assert job["id"]==T["job_id"]==W["job_id"]
 assert T["state"]=="succeeded"and T["exit_code"]==0 and T["timed_out"]is False and T["cancelled"]is False
 for k in("output_complete","output_durable","terminal_publication_confirmed"):assert T[k]is True
 assert T["log_errors"]==dict(stdout=None,stderr=None)and T["log_truncated"]==dict(stdout=False,stderr=False)
 for n in("stdout","stderr"):
  x=W[n];raw=bytes.fromhex(x["bytes_hex"])
  assert raw==x["text"].encode()and x["offset"]==0 and x["size"]==x["next_offset"]==len(raw)and x["eof"]is True
  assert T["log_bytes"][n]==dict(seen=len(raw),stored=len(raw))and T["log_synced"][n]is True
 assert W["stderr"]["size"]==0 and W["stdout"]["size"]==615
 summary=json.loads(W["stdout"]["text"]);assert summary["status"]==R["status"]
 assert summary["asset_binding"]==R["asset_binding"]==Q["expected_binding"]
 assert summary["report"]==dict(path=Q["query_output"]+"/MATERIALIZATION_REPORT.json",**pin(take("report.json")))
 ids=set();offsets={};failures=[]
 for path in sorted((root/"bootstrap").glob("ancillary-chunk-*.raw.json")):
  name=str(path.relative_to(root));raw=take(name)
  if raw.startswith(b"McpServerError:"):
   failures.append(dict(name=name,**pin(raw)));continue
  d=json.loads(raw);assert d["visible"]is False;ids.add(d["upload_id"])
  start=int(path.name[len("ancillary-chunk-"):len("ancillary-chunk-")+8])
  assert start not in offsets;offsets[start]=d["next_offset"]
 total=Q["bootstrap_rows"]["QUERY_ANCILLARY.json"]["bytes"]
 assert len(ids)==1 and len(offsets)==22 and sorted(offsets)==list(range(0,total,65536))
 for offset,nxt in offsets.items():assert nxt==min(offset+65536,total)
 commit=read("bootstrap/ancillary-commit.raw.json")
 assert commit["committed"]is True and commit["reused"]is False
 assert dict(bytes=commit["size"],sha256=commit["sha256"])=={k:Q["bootstrap_rows"]["QUERY_ANCILLARY.json"][k]for k in("bytes","sha256")}
 assert len(failures)==1
 return dict(schema="heptatorch.current110.query147.materialization-complete-readback.v1",
  status="PASS_EXACT_QUERY147_MATERIALIZATION_ONLY",job_id=job["id"],actual_report=pin(take("report.json")),actual_binding=pin(binding),
  complete_payloads=27,complete_inputs=31,whole_AST=8,cumulative_inverses=dict(integration=46,task=22,model=3),
  exact_integer_stat_records=31,all4_bootstrap_versions_match_report_exactly=True,all2_before_after_versions_equal=True,
  full_raw_MCP_integer_lexemes_preserved=True,upload_complete_chunks=22,original_connection_failure_receipt=failures,
  cpu_seconds=R["cpu_ns"]/1000000000,elapsed_seconds=R["elapsed_ns"]/1000000000,maximum_rss_kib=R["maxrss_kib"],
  resource=R["resource"],outer_resource={k:launch[k]for k in("timeout_seconds","memory_max_bytes","nice")},
  complete_inputs_read={k:observed[k]for k in sorted(observed)},SOURCE_executed=False,models_executed=False,native_executed=False,
  full_SOURCE_admission=None,original32_admission=None)
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--root",required=True);p.add_argument("--output",required=True);a=p.parse_args()
 r=verify(a.root);out=Path(a.output);assert not out.exists();out.write_bytes(enc(r));print(json.dumps({k:r[k]for k in("status","job_id","complete_payloads","complete_inputs","cpu_seconds","elapsed_seconds")},sort_keys=True))
