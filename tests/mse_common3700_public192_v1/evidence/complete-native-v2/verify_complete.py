from pathlib import Path, PurePosixPath
import base64, hashlib, json, zlib, struct
ROOT=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
EXPECTED_GZ=dict(bytes=2542122,sha256="b0c50a045ebd851757e504aec7290aa5179fb16a95b5b7f42657e936a36a209a")
EXPECTED_RAW=dict(bytes=14499644,sha256="0ada35c339ce22830688954de782aead7237500887881580c97c826d47b35503")
EXPECTED_MANIFEST=dict(bytes=361548,sha256="44c5a4b616e0c1c1331eb4fed065b27d99c5c54f1ff3b90f637f0cb1e1eb0c15")
data=b"".join((ROOT/("complete-native-evidence.json.gz.part%03d"%n)).read_bytes() for n in range(7))
assert pin(data)==EXPECTED_GZ
z=zlib.decompressobj(16+zlib.MAX_WBITS);raw=z.decompress(data)+z.flush()
assert z.eof and not z.unused_data and not z.unconsumed_tail and pin(raw)==EXPECTED_RAW
archive=json.loads(raw);assert archive["schema"]=="heptatorch.complete-original-evidence-archive.v1"
roots=["/tmp/HeptaTorch-common3700-mse-public192-git-stage-H-v2","/tmp/HeptaTorch-common3700-mse-public192-preparation-H-v1","/tmp/HeptaTorch-common3700-mse-public192-native-H-v1"]
assert archive["roots"]==roots and len(archive["files"])==1504
members={};total=0;modes={}
for item in archive["files"]:
 path=PurePosixPath(item["path"])
 assert str(path)==item["path"] and ".." not in path.parts and any(path.is_relative_to(PurePosixPath(r)) for r in roots)
 assert item["path"] not in members and set(item)=={"path","mode","bytes","sha256","content_base64"}
 b=base64.b64decode(item["content_base64"],validate=True);assert pin(b)==dict(bytes=item["bytes"],sha256=item["sha256"])
 assert isinstance(item["mode"],int) and 0<=item["mode"]<=0o777
 members[item["path"]]=b;total+=len(b);modes[oct(item["mode"])]=modes.get(oct(item["mode"]),0)+1
assert total==10627231
manifest=dict(schema="heptatorch.complete-original-archive-manifest.v1",archive=pin(raw),compressed=pin(data),members=[{k:v for k,v in x.items() if k!="content_base64"} for x in archive["files"]],original_inputs_unchanged=True,native_observations_only=True,numerical_reference_comparison_executed=False)
manifest_bytes=(json.dumps(manifest,sort_keys=True,indent=2)+"\n").encode()
assert pin(manifest_bytes)==EXPECTED_MANIFEST
whole_archive_raw_pin=pin(raw)
matches=[(p,b) for p,b in members.items() if hashlib.sha256(b).hexdigest()=="d36c8c95f5f8cda7cdf30d2916d0b7c1ecc684d5e7debf8a108d083948b897e0"]
assert len(matches)==1 and len(matches[0][1])==1441099
native=json.loads(matches[0][1]);outer=json.loads(members[roots[-1]+"/report.json"])
assert (outer["cases"],outer["cycles"],outer["snapshots"],outer["frames"])==(192,288,1680,6624)
assert not outer["independent_reference_join"] and not outer["numerical_qualification"]
base="/tmp/HeptaTorch-common3700-mse-public192-native-H-v1"
native=json.loads(members[base+"/sampled/native/report.json"])
fields=set(("dtype","element_size","shape","strides","numel","storage_bytes","storage_offset","version","requires_grad","is_leaf","retains_grad","logical_hex"))
tensor_count=0;words=0
def walk(value):
 global tensor_count,words
 if not isinstance(value,(dict,list)):return
 if isinstance(value,dict) and "logical_hex" in value and "dtype" in value:
  assert set(value)==fields and value["dtype"]==0 and value["element_size"]==4
  assert len(value["logical_hex"])==8*value["numel"]
  tensor_count+=1;words+=value["numel"]
 for v in (value.values() if isinstance(value,dict) else value):walk(v)
for index,row in enumerate(native["rows"]):
 prefix=base+"/sampled/native/"+format(index,"02d")+"/"
 assert json.loads(members[prefix+"report.json"])==row
 transport=json.loads(members[prefix+"transport.json"]);frames=json.loads(members[prefix+"frames.json"])
 assert transport==row["transport"] and row["error"] is None and row["status"]=="PASS_PUBLIC_NATIVE_OBSERVATION"
 assert transport["exit_code"]==0 and transport["stdout_EOF"] and transport["stderr_EOF"] and transport["stdin_closed_normally"]
 assert transport["frames"]==row["frames"]==len(frames)
 assert row["normal_public_releases_complete"] and not row["process_memory_accessed"]
 assert pin(members[prefix+"stderr.bin"])==transport["stderr"] and not members[prefix+"stderr.bin"]
 assert pin(members[prefix+"stdout-after-eof.bin"])==transport["stdout_after_final_response"] and not members[prefix+"stdout-after-eof.bin"]
 for kind,magic in (("request",b"HTOWNR01"),("response",b"HTOWNS01")):
  raw=members[prefix+kind+"s.frames.bin"];assert pin(raw)==transport[kind+"s"];offset=0
  for number,frame in enumerate(frames,1):
   assert frame["frame"]==number and frame["pid"]==transport["pid"]
   size=frame[kind]["bytes"];piece=raw[offset:offset+size]
   assert pin(piece)==frame[kind] and piece[:8]==magic and struct.unpack("<Q",piece[8:16])[0]==size-16
   offset+=size
  assert offset==len(raw)
 walk(row)
assert len(native["rows"])==192 and sum(len(r["cycles"]) for r in native["rows"])==288
assert sum(r["frames"] for r in native["rows"])==6624 and tensor_count==1680 and words==6146
pure_raw=(ROOT.parent/"actual-pure-v3"/"original"/"observed"/"report.json").read_bytes()
assert pin(pure_raw)==dict(bytes=292928,sha256="7baf4e1e576a7d99894eb55718dfdf3b1e876afa955dc0d3c378fb1e47e89490")
pure=json.loads(pure_raw);joined=[]
for name,value in pure["inputs"].items():
 if name in members:
  assert pin(members[name])==dict(bytes=value["bytes"],sha256=value["sha256"])
  joined.append(name)
 elif name.startswith(base+"/"):
  raise AssertionError("missing original native input "+name)
assert pure["native_report"]==pin(members[base+"/sampled/native/report.json"])
assert pure["status"]=="PASS_MSE_PUBLIC192_COMPLETE_REPLAY_AND_NUMERICS" and pure["difference_count"]==0 and not pure["differences"]
assert pure["cases"]==192 and pure["cycles"]==288 and pure["frames"]==6624
assert pure["counts"]==dict(snapshots=1680,fields=20160,f32_words=6146,exact_f32_words=6146,tolerated_f32_words=0)
assert pure["all_inputs_unchanged"] and pure["complete_original_traffic_and_native_rows_replayed"]
assert not pure["original_fourteen_field_qualification"] and not pure["full_PyTorch_rewrite_complete"]
result=dict(schema="heptatorch.root-mse3700-full-original-traffic-join.v1",status="PASS_COMPLETE192_NATIVE_TRAFFIC_AND_ORIGINAL_STRICT_REPORT",native_report=pin(members[base+"/sampled/native/report.json"]),strict_report=pin(pure_raw),cases=192,cycles=288,frames=6624,snapshots=1680,f32_words=6146,exact_f32_words=6146,tolerated_f32_words=0,differences=0,original_native_case_files=192*7,complete_frame_requests_and_responses_verified=True,whole_native_inputs_joined=len(joined),strict_input_count=len(pure["inputs"]),policy=pure["policy"],all_original_native_inputs_present=True,original_fourteen_field_qualification=False,full_pytorch_acceptance="HOLD")
result["complete_archive"]=dict(compressed=pin(data),raw=whole_archive_raw_pin,manifest=pin(manifest_bytes),members=len(members),original_bytes=total,modes=modes)
print(json.dumps(result,sort_keys=True,indent=2))
