import base64,gzip,hashlib,json,stat
from pathlib import Path
ROOT=Path("/tmp/heptatorch-e891-pair-original-readback-c10d-v1")
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(b):return {"bytes":len(b),"sha256":sha(b),"git_blob":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def save(p,b):
 with p.open("xb") as f:f.write(b)
 p.chmod(0o644)
 assert p.read_bytes()==b and p.stat().st_nlink==1
 return pin(b)
raw_transport=(ROOT/"complete-transport.json").read_bytes();transport=json.loads(raw_transport)
position=0;chunks=[]
for row in transport["chunks"]:
 b=base64.b64decode(row["data_base64"],validate=True)
 assert row["offset"]==position and row["next_offset"]==position+len(b) and sha(b)==row["chunk_sha256"]
 assert row["version"]==transport["version"] and row["path"]==transport["path"] and row["size"]==transport["expected_gzip"]["bytes"]
 position+=len(b);assert row["eof"] is (position==transport["expected_gzip"]["bytes"]);chunks.append(b)
zipped=b"".join(chunks)
assert len(zipped)==transport["expected_gzip"]["bytes"] and sha(zipped)==transport["expected_gzip"]["sha256"]
raw=gzip.decompress(zipped)
assert len(raw)==transport["expected_raw"]["bytes"] and sha(raw)==transport["expected_raw"]["sha256"]
report=json.loads(raw)
assert report["status"]=="PASS_COMPLETE_SOURCE_DERIVED_E891_DOUBLE_COLD_ONLY"
assert report["source"]=={"bytes":11523263,"sha256":"e8910472b0e8d32a9881ddd00184fcbb93196810ffcd6bb592bcb814c4c8a921"}
pair=report["complete_original_pair_result"]
assert type(pair["compared_files"]) is int and pair["compared_files"]==96
assert pair["actual_artifacts_compared_byte_for_byte"] is True and pair["shared_artifact_inodes_rejected"] is True
assert report["native_sha256"]==report["first"]["native_sha256"]==report["second"]["native_sha256"]=="4d05c493224a0a060920f302c1b5c5073d69bc4d14eba1aa1ce3e8d8d5462d3d"
saved=save(ROOT/"pair-binding.json.gz",zipped);save(ROOT/"pair-binding.json",raw)
transport_archive=gzip.compress(raw_transport,compresslevel=9,mtime=0);assert gzip.decompress(transport_archive)==raw_transport
tr=save(ROOT/"complete-transport.json.gz",transport_archive)
out={"schema":"heptatorch.e891.offhost.complete-pair-report-retrieval.v1","status":"PASS_COMPLETE_ORIGINAL_PAIR_REPORT_BYTES_CRC_AND_JSON_READBACK_ONLY","compressed":saved,"original":pin(raw),"complete_transport":pin(raw_transport),"transport_archive":tr,"all_chunks":len(chunks),"fixed_version":transport["version"],"observed_original_pair_status":report["status"],"observed_original_pair_compared_files":96,"observed_original_pair_distinct_inodes_required":True,"native_sha256":report["native_sha256"],"no_new_source_or_cold_or_native_or_Torch_executed":True,"actual_compiled_objects_not_independently_reread_by_this_transport_check":True}
proof=(json.dumps(out,sort_keys=True,indent=2)+"\n").encode();save(ROOT/"readback.json",proof)
print(json.dumps(out,sort_keys=True))
