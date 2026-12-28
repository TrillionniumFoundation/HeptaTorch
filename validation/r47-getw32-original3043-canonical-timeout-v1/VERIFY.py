"""Strict default metadata reader. No native execution and no behavior qualification."""
import base64,hashlib,json,sys,zlib
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 root=Path(__file__).resolve().parent
 lock=json.loads((root/"LOCK.json").read_bytes())
 raw=(root/"MANIFEST.json").read_bytes();assert pin(raw)==lock["manifest"];m=json.loads(raw)
 chunks=[]
 for p in m["parts"]:
  b=(root/p["file"]).read_bytes();assert pin(b)=={k:p[k]for k in("bytes","sha256")};assert b.endswith(b"\n");chunks.append(b[:-1])
 packed=base64.b64decode(b"".join(chunks),validate=True);assert pin(packed)==m["compressed"]
 d=zlib.decompressobj();raw=d.decompress(packed)+d.flush();assert d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==m["archive"]
 a=json.loads(raw);assert a["schema"]=="r47.original3043.timeout-lossless-metadata-archive.v1"and a["raw610MB_offline_archived"]is False
 assert set(a["files"])==set(m["files"])and len(a["files"])==m["logical_files"]
 for n,v in a["files"].items():
  assert pin(v["whole_utf8"].encode())=={k:m["files"][n][k]for k in("bytes","sha256")}=={k:v[k]for k in("bytes","sha256")}
 def obj(n):return json.loads(a["files"][n]["whole_utf8"])
 R=obj("readonly/REPORT.json");idx=obj("readonly/ALL_RETAINED_FILES.json")
 assert len(idx["files"])==11630 and sum(v["bytes"]for v in idx["files"].values())==610018790
 assert R["comparisons_confirmed_only_from_stdout"]==512 and R["full_population"]==3043 and R["matching_started"]is False
 assert len([n for n in a["files"]if n.startswith("operator/")])==16 and"operator/RECORD_VERIFICATION.json"not in a["files"]
 ua=obj("operator/UNIT_AFTER.json");assert"Result=timeout\n"in ua["stdout"]and"ExecMainStatus=15\n"in ua["stdout"]
 rr=obj("operator/RECEIPT.json");assert rr["timeout_seconds"]==1200 and rr["memory_max_bytes"]==4294967296 and rr["observation_check"]
 for batch in R["batches"]:
  for side in("native","replay"):
   for role in("requests","responses"):
    w=batch["streams"][side][role];assert {k:w[k]for k in("bytes","sha256")}=={k:idx["files"][w["path"]][k]for k in("bytes","sha256")}
    for frame in w["last_complete_frames"]:
     b=bytes.fromhex(frame["whole_packet_hex"]);assert pin(b)=={k:frame[k]for k in("bytes","sha256")}
 assert R["batches"][-1]["streams"]["replay"]["requests"]["complete_frames"]==79634 and R["batches"][-1]["streams"]["replay"]["responses"]["complete_frames"]==79633
 assert obj("readonly/EXACT_LAST_CASE.json")["stop_case"]["id"]==623
 result=dict(status="PASS_LOSSLESS_TIMEOUT_METADATA_ONLY",logical_files=len(a["files"]),decoded=pin(raw),retained_files=11630,retained_bytes=610018790,original_behavior_result="TIMEOUT",full3043_qualification=False,raw610MB_offline_archived=False,source_only_or_native_execution=False)
 print(json.dumps(result,sort_keys=True),flush=True)
 return 0
if __name__=="__main__":raise SystemExit(main())
