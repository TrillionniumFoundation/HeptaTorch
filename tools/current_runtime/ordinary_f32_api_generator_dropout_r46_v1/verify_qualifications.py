import sys
if sys.flags.optimize:raise RuntimeError("Python assertions must remain enabled")
"""Recompute frozen Generator/Dropout observations and verify all stored Owner/wire files."""
import argparse,copy,hashlib,json,lzma,os,stat,struct,subprocess
from pathlib import Path
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--package",required=True);ap.add_argument("--output",required=True);a=ap.parse_args();R=Path(a.package).resolve();O=Path(a.output).absolute();assert not O.exists();O.mkdir(parents=True)
 inv=json.loads((R/"RESTORATION.json").read_bytes())["files"];I=json.loads((R/"QUALIFICATION_INDEX.json").read_bytes());Q=json.loads((R/"PACKAGE.json").read_bytes())
 def raw(e):
  name=e["path"];assert name in inv;path=R/name;assert not any(p.is_symlink()for p in(path,*path.parents))
  b=path.read_bytes();assert pin(b)=={k:e[k]for k in("bytes","sha256")}=={k:inv[name][k]for k in("bytes","sha256")};return b
 def entry(name):return dict(path=name,**inv[name])
 f=I["dropout326"]["files"];P=json.loads(raw(f["plan"]));A=json.loads(raw(f["actual"]));E=json.loads(raw(f["reference"]));old=json.loads(raw(f["comparison"]))
 projection=json.loads((R/"CONTROL_BINDING_PROJECTION.json").read_bytes());assert len(projection["records"])==2
 for item in projection["records"]:
  assert item["record"]in("reference","actual")and item["changed_fields"]==["plan_sha256"]and item["after_value"]==pin(raw(f["plan"]))["sha256"]
  value=json.loads(raw(f[item["record"]]));assert value["plan_sha256"]==item["after_value"];before=copy.deepcopy(value);before["plan_sha256"]=item["before_value"]
  assert pin(enc(before))==item["projected_before_binding"]and pin(enc(value["cases"]))==item["cases"]
 assert [x["id"]for x in P["cases"]]==[x["id"]for x in A["cases"]]==[x["id"]for x in E["cases"]]
 assert len(A["cases"])==len(E["cases"])==326 and A["backend"]=="native"and E["backend"]=="torch"and not A["native_imported_oracle_modules"]
 for name in("worker","comparator"):raw(f[name])
 argv=[sys.executable,"-I","-B","-S",str(R/f["comparator"]["path"]),"--plan",str(R/f["plan"]["path"]),"--reference",str(R/f["reference"]["path"]),"--actual",str(R/f["actual"]["path"]),"--output",str(O/"COMPARISON.json")]
 p=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env={"PATH":""},timeout=180);(O/"stdout.bin").write_bytes(p.stdout);(O/"stderr.bin").write_bytes(p.stderr);assert p.returncode==0 and not p.stderr
 C=json.loads((O/"COMPARISON.json").read_bytes());assert C["cases"]==C["passed"]==C["owner"]==C["replay"]==326 and C["rows"]==old["rows"]and C["policy"]==old["policy"]
 root=I["dropout326"]["actual_tree"];tree=json.loads(raw(I["dropout326"]["tree_index"]));assert len(tree["files"])==9483
 assert {name for name in inv if name.startswith(root+"/")}==set(tree["files"])
 for name,e in tree["files"].items():raw(dict(path=name,**e))
 def frames(data,magic):
  at=n=0
  while at<len(data):
   assert at+16<=len(data);m,size=struct.unpack_from("<8sQ",data,at);assert m==magic and at+16+size<=len(data);at+=16+size;n+=1
  assert at==len(data);return n
 total_frames=0;owner_reads=0;raw_seen={};decoded_owner_bytes=0
 for case in A["cases"]:
  base=root+"/"+case["id"];result=json.loads(raw(entry(base+"/RESULT.json")));assert result==case and case["status"]=="CAPTURED"and case["audit"]is True
  assert case["owner"]["all_eight_tables_checked"]and case["owner"]["only_descriptor_pages_remain"]and case["replay"]["all_wire_bytes_equal"]
  req=raw(entry(base+"/native/requests.frames.bin"));rsp=raw(entry(base+"/native/responses.frames.bin"))
  assert req==raw(entry(base+"/replay/requests.frames.bin"))and rsp==raw(entry(base+"/replay/responses.frames.bin"))
  n=frames(req,b"HTOWNR01");assert frames(rsp,b"HTOWNS01")==n==case["replay"]["frames"];total_frames+=n
  rep=json.loads(raw(entry(base+"/replay/full-owner-replay.json")));assert rep["status"]=="PASS"and rep["reads"]==case["replay"]["owner_reads"]
  indexraw=raw(entry(base+"/native/owners/index.json"));assert pin(indexraw)==case["owner"]["index"]
  index=json.loads(indexraw);assert len(index)==case["owner"]["full_owner_reads"];owner_reads+=len(index)
  for item in index:
   raw(entry(base+"/native/owners/"+item["census"]["path"]));assert pin(raw(entry(base+"/native/owners/"+item["census"]["path"])))=={k:item["census"][k]for k in("bytes","sha256")}
   name=base+"/native/owners/"+item["raw"];compressed=raw(entry(name))
   if pin(compressed)["sha256"]not in raw_seen:
    z=lzma.LZMADecompressor();body=z.decompress(compressed,max_length=item["length"]+1);assert z.eof and not z.unused_data and len(body)==item["length"]and pin(body)["sha256"]==item["sha256"]
    raw_seen[pin(compressed)["sha256"]]=pin(body);decoded_owner_bytes+=len(body)
   assert raw_seen[pin(compressed)["sha256"]]=={"bytes":item["length"],"sha256":item["sha256"]}
 assert total_frames==111652
 result={"status":"PASS_ORIGINAL326_COMPARISON_AND_ALL_STORED_OWNER_WIRE","native":Q["native"],"cases":326,"passed":326,"owner":326,"replay":326,"generator_cases":54,"dropout_cases":272,"actual_files":9483,"wire_frame_pairs":total_frames,"owner_reads":owner_reads,"distinct_raw_owner_extents":len(raw_seen),"decoded_owner_bytes":decoded_owner_bytes,"complete_original_comparison_rows_equal":True,"actual_case_semantics_unchanged_by_public_projection":True,"native_or_Torch_executed":False,"full_pytorch_rewrite_complete":False}
 (O/"REPORT.json").write_bytes(enc(result));print(json.dumps(result,sort_keys=True))
if __name__=="__main__":main()
