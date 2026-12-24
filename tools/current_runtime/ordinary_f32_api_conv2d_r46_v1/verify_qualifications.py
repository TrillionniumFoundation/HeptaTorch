import sys
if sys.flags.optimize:raise RuntimeError("Python assertions must remain enabled")
"""Recompute original Conv2d comparisons and verify complete recorded wire pairs."""
import argparse,ast,hashlib,json,lzma,os,stat,struct,subprocess,types
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def strict(p,e=None):
 p=Path(p);assert not any(x.is_symlink()for x in(p,*p.parents))
 fields=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  s=os.fstat(f.fileno());assert stat.S_ISREG(s.st_mode)and s.st_nlink==1;identity=tuple(getattr(s,k)for k in fields);b=f.read();assert identity==tuple(getattr(os.fstat(f.fileno()),k)for k in fields)
 assert identity==tuple(getattr(p.stat(),k)for k in fields)
 if isinstance(e,str):assert pin(b)["sha256"]==e
 elif e is not None:assert pin(b)=={k:e[k]for k in("bytes","sha256")}
 return b
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--package",required=True);ap.add_argument("--output",required=True);a=ap.parse_args()
 R=Path(a.package).absolute();O=Path(a.output).absolute();assert not O.exists()and not any(x.is_symlink()for x in O.parents);O.mkdir(parents=True)
 inventory=json.loads(strict(R/"RESTORATION.json"))["files"]
 def get(e):
  assert e["path"]in inventory;b=strict(R/e["path"]);assert pin(b)=={k:e[k]for k in("bytes","sha256")};return b
 Q=json.loads(strict(R/"PACKAGE.json"));I=json.loads(strict(R/"QUALIFICATION_INDEX.json"));P=json.loads(get(I["controls"]["plan"]));reference=json.loads(get(I["reference"]))
 assert len(P["cases"])==len(reference["cases"])==300 and reference["plan_sha256"]==I["controls"]["plan"]["sha256"]
 assert P["comparison_policy"]["f32_atol"]==P["comparison_policy"]["f32_rtol"]==1e-6
 assert pin(get(I["controls"]["worker"]))==I["original_worker"]and pin(get(I["controls"]["comparator"]))==I["original_comparator"]
 assert I["original_plan_cases"]==pin(enc(P["cases"]))and I["original_comparison_policy"]==P["comparison_policy"]
 results={}
 for label,suite in I["cohorts"].items():
  actual=json.loads(get(suite["actual"]));old=json.loads(get(suite["comparison"]));assert actual["plan_sha256"]==I["controls"]["plan"]["sha256"]
  assert [x["id"]for x in actual["cases"]]==[x["id"]for x in P["cases"]]
  dest=O/(label+".json");argv=[sys.executable,"-I","-B","-S",str(R/I["controls"]["comparator"]["path"]),"--plan",str(R/I["controls"]["plan"]["path"]),"--reference",str(R/I["reference"]["path"]),"--actual",str(R/suite["actual"]["path"]),"--output",str(dest)]
  p=subprocess.run(argv,capture_output=True,env={"PATH":""},timeout=300);(O/(label+".stdout")).write_bytes(p.stdout);(O/(label+".stderr")).write_bytes(p.stderr)
  newer=json.loads(strict(dest));assert not p.stderr and p.returncode==(0 if suite["passed"]==300 else 1)
  assert {k:v for k,v in newer.items()if k!="inputs"}=={k:v for k,v in old.items()if k!="inputs"}
  assert newer["cases"]==300 and newer["passed"]==suite["passed"]and newer["owner"]==suite["owner"]and newer["replay"]==suite["replay"]
  results[label]=dict(cases=300,passed=newer["passed"],owner=newer["owner"],replay=newer["replay"],comparator_exit=p.returncode)
 assert results["current"]==dict(cases=300,passed=300,owner=300,replay=300,comparator_exit=0)
 E=json.loads(get(I["evidence_files"]));assert len(E)==I["evidence_file_count"]
 for key,e in E.items():get(e["published"])
 current=json.loads(get(I["cohorts"]["current"]["actual"]));wire_frames=0;owner_reads=0
 for row in current["cases"]:
  prefix="actual/"+row["id"]+"/"
  recorded=json.loads(get(E[prefix+"RESULT.json"]["published"]));assert recorded==row and row["audit"]and row["owner"]["all_eight_tables_checked"]and row["owner"]["only_descriptor_pages_remain"]
  for name in("requests.frames.bin","responses.frames.bin"):
   left=get(E[prefix+"native/"+name]["published"]);right=get(E[prefix+"replay/"+name]["published"]);assert left==right
   assert pin(left)==E[prefix+"native/"+name]["original"]and pin(right)==E[prefix+"replay/"+name]["original"]
   if name=="requests.frames.bin":
    at=count=0
    while at<len(left):
     assert at+16<=len(left);magic,n=struct.unpack_from("<8sQ",left,at);assert magic==b"HTOWNR01"and at+16+n<=len(left);at+=16+n;count+=1
    assert count==row["replay"]["frames"];wire_frames+=count
  owner_index=[e for key,e in E.items()if key.startswith(prefix+"native/owners/")and e["original"]==row["owner"]["index"]];assert len(owner_index)==1
  original_index=json.loads(get(owner_index[0]["published"]));assert isinstance(original_index,list)and len(original_index)==row["owner"]["full_owner_reads"]
  assert [x["frame"]for x in original_index]==sorted(x["frame"]for x in original_index)
  for entry in original_index:
   compressed=get(E[prefix+"native/owners/"+entry["raw"]]["published"])
   decoder=lzma.LZMADecompressor();whole=decoder.decompress(compressed,max_length=entry["length"]+1)
   assert decoder.eof and not decoder.unused_data and pin(whole)==dict(bytes=entry["length"],sha256=entry["sha256"])
   census=E[prefix+"native/owners/"+entry["census"]["path"]]
   assert census["original"]=={k:entry["census"][k]for k in("bytes","sha256")}
   assert isinstance(json.loads(get(census["published"])),dict)
  rep=json.loads(get(E[prefix+"replay/full-owner-replay.json"]["published"]));assert rep["status"]=="PASS"and rep["reads"]==row["replay"]["owner_reads"];owner_reads+=rep["reads"]
 for row in reference["cases"]:assert json.loads(get(E["reference/"+row["id"]+"/RESULT.json"]["published"]))==row
 assert wire_frames==I["wire_frames"]and owner_reads==I["owner_reads"]and wire_frames==85971
 print(json.dumps(dict(status="PASS_STORED_CONV300_AND_ALL_ORIGINAL_FAILURES_RECOMPUTED",native=Q["native"],cases=300,passed=300,owner=300,replay=300,wire_frames=wire_frames,owner_reads=owner_reads,cohorts=results,evidence_files=len(E),native_or_Torch_executed=False,original_numeric_metadata_Owner_and_replay_policies_preserved=True,full_pytorch_rewrite_complete=False),sort_keys=True))
if __name__=="__main__":main()
