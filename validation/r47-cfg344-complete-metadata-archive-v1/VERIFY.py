"""Verify the compact original metadata bytes; raw Owner/wire replay was performed by the recorded live collector."""
import argparse,ast,base64,hashlib,json,os,pathlib,resource,signal,time,zlib
P=pathlib.Path
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def checked(path,expected):
 assert not path.is_symlink();b=path.read_bytes();assert pin(b)=={k:expected[k]for k in("bytes","sha256")},str(path);return b
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--package",default=str(P(__file__).resolve().parent));ap.add_argument("--output",required=True);args=ap.parse_args()
 resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(60)
 started=time.monotonic();root=P(args.package);out=P(args.output);out.mkdir(parents=True,exist_ok=False)
 lock=json.loads((root/"LOCK.json").read_bytes());assert pin(P(__file__).read_bytes())==lock["reader"];manifest_raw=checked(root/"MANIFEST.json",lock["manifest"]);m=json.loads(manifest_raw)
 assert m["schema"]=="r47.original344-complete-record-metadata-manifest.v1"
 chunks=[]
 for i,e in enumerate(m["base64_transport"]["parts"]):
  name="%03d.zlib.b64"%i;assert P(e["path"]).name==name
  b=checked(root/"parts"/name,e);assert b.endswith(b"\n")and not b.endswith(b"\n\n");chunks.append(b[:-1])
 transport=b"".join(chunks);assert pin(transport)=={k:m["base64_transport"][k]for k in("bytes","sha256")}
 packed=base64.b64decode(transport,validate=True);assert base64.b64encode(packed)==transport and pin(packed)=={k:m["archive"][k]for k in("bytes","sha256")}
 dec=zlib.decompressobj();raw=dec.decompress(packed,m["decoded"]["bytes"]+1)
 assert dec.eof and not dec.unused_data and not dec.unconsumed_tail and pin(raw)==m["decoded"]
 a=json.loads(raw);assert a["schema"]=="r47.original344-complete-record-metadata-lossless.v1"and a["all_original_json_kept_as_whole_utf8"]is True and a["files"]==m["files"]
 objects={}
 for sha,row in a["objects"].items():
  b=row["whole_utf8"].encode();assert pin(b)==row["pin"]and row["pin"]["sha256"]==sha;objects[sha]=b
 def read(name):
  row=a["files"][name];b=objects[row["object"]];assert pin(b)=={k:row["original"][k]for k in("bytes","sha256")};return b
 for name in a["files"]:read(name)
 assert len(a["files"])==m["files_count"]and len(objects)==m["unique_objects"]
 assert sum(e["original"]["bytes"]for e in a["files"].values())==m["logical_bytes"]and sum(len(b)for b in objects.values())==m["unique_bytes"]
 R=json.loads(read("collector/REPORT.json"));H=json.loads(read("collector/HANDOFF.json"));A=json.loads(read("collector/ACTUAL.json"));Q=json.loads(read("collector/REQUEST.json"))
 assert R["status"]==H["status"]==m["live_collector_status"]=="PASS_COMPLETE_ORIGINAL_RECORDS_VERIFIED"and R["both344_observations_and_differences_byte_equal"]is True
 assert A["exit_code"]==0 and A["error"]is None and not A["timed_out"]and A["output_complete"]
 assert Q["timeout_seconds"]==600 and Q["address_space_limit_bytes"]==4294967296 and Q["cgroup_limit_claimed"]is False and A["cgroup_limit_claimed"]is False
 assert pin(read("collector/REQUEST.json"))=={k:A["request"][k]for k in("bytes","sha256")}
 for name in("stdout.log","stderr.log"):assert pin(read("collector/"+name))=={k:A["streams"][name][k]for k in("bytes","sha256")}
 assert read("collector/stderr.log")==b""and A["native_executed"]is False and A["Torch_executed"]is False
 index=json.loads(read("collector/COMPLETE_ACTUAL_READ_INDEX.json"));owners=json.loads(read("collector/COMPLETE_DECODED_OWNER_INDEX.json"))
 assert pin(read("collector/COMPLETE_ACTUAL_READ_INDEX.json"))=={k:R["physical_file_index"][k]for k in("bytes","sha256")}
 assert pin(read("collector/COMPLETE_DECODED_OWNER_INDEX.json"))=={k:R["decoded_owner_index"][k]for k in("bytes","sha256")}
 assert len(index["files"])==index["files_count"]==m["live_collector_raw_input_files"]and sum(e["bytes"]for e in index["files"].values())==index["total_bytes"]==m["live_collector_raw_input_bytes"]
 assert len(owners["unique_owners"])==owners["count"]==m["decoded_owners"]and sum(e["bytes"]for e in owners["unique_owners"].values())==owners["bytes"]==m["decoded_owner_bytes"]
 selection=json.loads(read("population/ORIGINAL344_SELECTION.json"));fixed=json.loads(read("population/ORIGINAL344_CASES.json"));census=json.loads(read("population/ORIGINAL344_CENSUS.json"))["exact_cluster"];reference=json.loads(read("population/COMPLETE_ORIGINAL344.json"))
 ids=selection["original_case_ids"];assert len(ids)==len(set(ids))==344 and ids==sorted(ids)==fixed["original_case_ids"]==census["case_ids"]
 assert len(selection["low224_ids"])==224 and len(selection["high120_ids"])==120 and [r["case"]["id"]for r in reference["rows"]]==ids
 assert [r["case"]for r in reference["rows"]]==fixed["cases"]and pin(enc(fixed["cases"]))==selection["selected_cases_identity"]
 expected=[r["expected"]for r in reference["rows"]];assert pin(enc(expected))==selection["selected_reference_identity"]
 facts={}
 for role in("canonical","matching"):
  rr=json.loads(read(role+"/REPORT.json"));obs=json.loads(read(role+"/OBSERVATIONS.json"));diffs=json.loads(read(role+"/DIFFERENCES.json"));cu=json.loads(read(role+"/ORIGINAL_FUNCTION_CUSTODY.json"))
  assert rr["status"]=="PASS_NATIVE_CAST_AUTOGRAD_REAL_SOURCE_ORIGINAL344"and rr.get("failure")is None
  assert rr["counts"]=={"cases":344,"errors":0,"fields":0,"matched":344,"mismatched":0,"observed":344,"values":344}and [x["case_id"]for x in obs]==ids and diffs==[]
  for name in("OBSERVATIONS.json","DIFFERENCES.json","EVIDENCE.json","AUTOGRAD_OWNER_CHECKPOINTS.json","ORIGINAL_FUNCTION_CUSTODY.json","CURRENT_SOURCE_COLD_CLIENT_BINDING.json"):
   assert pin(read(role+"/"+name))=={k:rr["artifacts"][name][k]for k in("bytes","sha256")}
  for e in rr["artifacts"].values():assert index["files"][e["path"]]==e
  body=cu["whole_original_diff"];tree=ast.parse(body);assert len(tree.body)==1 and isinstance(tree.body[0],ast.FunctionDef)and tree.body[0].name=="diff"
  ns={};exec(compile(body,"frozen_original_strict_diff","exec"),ns);assert all(ns["diff"](want,got)==[]for want,got in zip(expected,obs))
  assert read(role+"/OBSERVATIONS.json")==enc(expected)and read(role+"/DIFFERENCES.json")==b"[]\n"
  oi=json.loads(read(role+"/operator/ALL_ARTIFACTS.json"))
  for name,e in oi["files"].items():assert pin(read(role+"/operator/"+name))=={k:e[k]for k in("bytes","sha256")}
  receipt=json.loads(read(role+"/operator/RECEIPT.json"));rq=json.loads(read(role+"/operator/REQUEST.json"))
  assert rq["timeout_seconds"]==1200 and rq["memory_max_bytes"]==4294967296 and receipt["exit_code"]==0
  assert len(rr["batches"])==3 and rr["batch_size"]==128 and rr["expected_native_sessions"]==3 and len(rr["actual_children"])==6
  evidence=json.loads(read(role+"/EVIDENCE.json"));checkpoints=json.loads(read(role+"/AUTOGRAD_OWNER_CHECKPOINTS.json"));ownerrows=[]
  for b in rr["batches"]:
   base=role+"/batches/%04d/"%b["index"]
   tn=json.loads(read(base+"native/transport.json"));tr=json.loads(read(base+"replay/transport.json"));oi=json.loads(read(base+"native/owners/index.json"));summary=json.loads(read(base+"native/owners/SUMMARY.json"));rp=json.loads(read(base+"replay/full-owner-replay.json"))
   assert tn==b["native_terminal"]and tr==b["replay"]["terminal"]and summary==b["owner_summary"]and rp==b["replay"]["owner"]
   assert len(oi)==summary["full_owner_reads"]==rp["reads"]and rp["status"]=="PASS"and summary["only_descriptor_pages_remain"]and summary["all_eight_tables_checked"]
   assert oi[-1]["label"]=="all-public-handles-released"
   for x in(tn,tr):assert x["exit_code"]==0 and x["clean_eof"]and x["process_stopped"]and x["error"]is None and x["cleanup_errors"]==[]
   for name in("requests.frames.bin","responses.frames.bin","frames.jsonl"):assert tn[name]==tr[name]
   for row,rrow in zip(oi,rp["records"]):
    assert owners["unique_owners"][row["sha256"]]=={"bytes":row["length"],"sha256":row["sha256"]}
    assert rrow=={"frame":row["frame"],"sha256":row["sha256"],"bytes":row["length"],"equal":True}
   ownerrows.extend(oi)
  assert len(evidence)==344 and [x["case_id"]for x in evidence]==ids and all(x["matched"]for x in evidence)
  for x in evidence:
   for k in("owner_before","owner_after","owner_released"):assert x[k]in ownerrows
  for point in checkpoints:assert point["owner"]in ownerrows and point["frame"]==point["owner"]["frame"]
  fact=R["roles"]["original344-"+role];assert fact["owner_reads"]==len(ownerrows)and fact["checkpoints"]==len(checkpoints)and fact["counts"]==rr["counts"]
  facts[role]={"counts":rr["counts"],"report":pin(read(role+"/REPORT.json")),"original_comparer_recomputed":True,"owner_index_records":len(ownerrows),"frames":fact["frames"],"actual_owner_wire_bytes_recomputed_offline":False}
 assert read("canonical/OBSERVATIONS.json")==read("matching/OBSERVATIONS.json")and read("canonical/DIFFERENCES.json")==read("matching/DIFFERENCES.json")
 cold=json.loads(read("cold/REPORT.json"));build=json.loads(read("cold/build.json"));products=json.loads(read("cold/ORIGINAL65_PRODUCT_READBACK.json"))
 assert len(build["processes"])==65 and len(build["units"])==64 and build["processes"]==products["all65_original_records"]and all(x["exit_code"]==0 for x in build["processes"])
 assert cold["native"]==R["original65"]["native"]and cold["native"]["bytes"]<=build["limits"]["image_bytes"]==16777216
 result={"schema":"r47.original344-compact-metadata-readback.v1","status":"PASS_COMPLETE_COMPACT_ORIGINAL_METADATA","elapsed_seconds":time.monotonic()-started,"manifest":pin(manifest_raw),"archive":pin(packed),"decoded":pin(raw),"files_count":len(a["files"]),"unique_objects":len(objects),"roles":facts,"live_collector_status":R["status"],"physical_index":R["physical_file_index"],"decoded_owner_index":R["decoded_owner_index"],"raw_owner_wire_replayed_offline":False,"raw_owner_wire_live_verification":R["status"],"native_executed":False,"Torch_executed":False}
 b=enc(result);p=out/"REPORT.json"
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 print(json.dumps({"status":result["status"],"report":{"path":str(p),**pin(b)}},sort_keys=True),flush=True)
if __name__=="__main__":main()
