"""Complete clone evidence recovery and data verification; no native execution."""
import argparse,base64,gzip,hashlib,importlib.util,json,os,shutil,struct,sys,tarfile
from pathlib import Path,PurePosixPath
def enc(x):return (json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def safe(x):
 p=PurePosixPath(x);assert not p.is_absolute() and p.parts and all(v not in ("",".","..") for v in p.parts) and p.as_posix()==x
 return p
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 root=Path(__file__).resolve().parent;idx=json.loads((root/"archive-index.json").read_bytes())
 assert idx["schema"]=="heptatorch.clone.preserve-format.archive-index.v1"
 a.output.mkdir(parents=True,exist_ok=False)
 text=(root/"originals.tar.gz.b64").read_bytes();assert pin(text)==idx["transport"]
 raw=base64.b64decode(text.strip(),validate=True);assert pin(raw)==idx["archive"]
 assert pin(gzip.decompress(raw))==idx["tar"]
 archive=a.output/"originals.tar.gz";archive.write_bytes(raw)
 restored=a.output/"originals";restored.mkdir();seen=set();rows={}
 with tarfile.open(archive,"r|gz") as tf:
  it=iter(tf);first=next(it);assert first.isreg() and first.name=="manifest.json"
  mr=tf.extractfile(first).read();assert pin(mr)==idx["manifest"];manifest=json.loads(mr)
  for r in manifest["files"]:
   n=safe(r["path"]).as_posix();assert n not in rows;rows[n]=r
  for member in it:
   assert member.isreg() and member.name.startswith("originals/")
   n=safe(member.name[10:]).as_posix();assert n in rows and n not in seen
   r=rows[n];assert member.mode==r["mode"] and member.size==r["bytes"]
   b=tf.extractfile(member).read();assert pin(b)=={k:r[k] for k in ("bytes","sha256")}
   q=restored/n;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b);q.chmod(r["mode"])
   assert q.read_bytes()==b and q.stat().st_mode&0o777==r["mode"];seen.add(n)
 assert seen==set(rows) and len(rows)==idx["logical_files"]
 assert sum(r["bytes"] for r in rows.values())==idx["logical_bytes"]
 matrix=json.loads((restored/"matrix.json").read_bytes())
 assert pin((restored/"matrix.json").read_bytes())==idx["matrix"]
 report=json.loads((restored/"actual-v1/report.json").read_bytes())
 assert pin((restored/"actual-v1/report.json").read_bytes())==idx["report"]
 assert report["status"]=="PASS" and report["passed"]==report["total"]==2
 assert report["inputs_before"]==report["inputs_after"]
 for k in ("torch_executed","hia_modified","native_rebuilt","default_qualified","source33_qualified","global_ownership_qualified"):assert report[k] is False
 for path,info in report["inputs_before"].items():
  try:relative=Path(path).relative_to(idx["original_root"]).as_posix()
  except ValueError:
   assert {k:info[k] for k in ("bytes","sha256")}==idx["native"];continue
  assert pin((restored/safe(relative)).read_bytes())=={k:info[k] for k in ("bytes","sha256")}
  assert info["physical"]==rows[relative]["physical"]
 spec=importlib.util.spec_from_file_location("clone_record_tools",restored/"record_tools.py")
 R=importlib.util.module_from_spec(spec);spec.loader.exec_module(R)
 assert [json.loads(x) for x in (restored/"actual-v1/cases.jsonl").read_text().splitlines()]==report["cases"]
 frames=checks=0
 for case,row in zip(matrix["cases"],report["cases"]):
  assert case["name"]==row["name"] and row["status"]=="PASS"
  assert sorted(case["logical_offsets"])==list(range(6))
  assert [case["values"][i] for i in case["logical_offsets"]]==case["logical_values"]
  gradient=[0]*6
  for i,value in zip(case["logical_offsets"],case["seed"]):gradient[i]+=value
  assert gradient==case["base_gradient"]
  fmt="f" if case["dtype"]=="float32" else "d"
  pack=lambda values:struct.pack("<"+str(len(values))+fmt,*values)
  observed={x["label"]:x for x in row["observations"]};assert len(observed)==len(row["observations"])==9
  values={"base-before":case["values"],"base-after":case["values"],
          "transpose-before":case["logical_values"],"transpose-after":case["logical_values"],
          "clone-before":case["logical_values"],"clone-after":case["logical_values"],
          "seed-before":case["seed"],"seed-after":case["seed"],"base-gradient":gradient}
  for label,wanted in values.items():
   x=observed[label];assert bytes.fromhex(x["data_hex"])==pack(wanted)
   assert x["values"]==wanted and x["metadata"]["dtype"]==case["dtype"]
   expected_shape=case["shape"] if label in ("base-before","base-after","base-gradient") else case["transpose_shape"]
   assert x["metadata"]["shape"]==expected_shape
  b=observed["base-before"]["metadata"];v=observed["transpose-before"]["metadata"];c=observed["clone-before"]["metadata"]
  assert v["strides"]==c["strides"]==case["preserved_strides"]==[1,3]
  assert v["storage_id"]==b["storage_id"] and c["storage_id"] not in (0,v["storage_id"])
  assert c["version_id"] not in (0,v["version_id"]) and c["storage_offset_bytes"]==0
  assert c["requires_grad"] is True and c["is_leaf"] is False
  assert observed["seed-before"]["metadata"]==observed["seed-after"]["metadata"]
  assert row["backward_status"]==0 and len(row["checks"])==21 and all(x["passed"] for x in row["checks"])
  trace=R.verify_transport(restored/"actual-v1"/case["name"],idx["native"])
  assert trace["frames"]==row["transport"]["frames"]==36
  assert trace["terminal"]==row["transport"]["terminal"]
  frames+=trace["frames"];checks+=len(row["checks"])
 terminal=json.loads((restored/"control-v1/terminal.json").read_bytes())
 assert terminal["exit_code"]==0 and terminal["stdout_eof"] and terminal["stderr_eof"] and not terminal["timed_out"]
 assert terminal["stderr"]["bytes"]==0
 for name in ("stdout","stderr"):assert pin((restored/"control-v1"/(name+".bin")).read_bytes())==terminal[name]
 result=dict(status="COMPLETE_ORIGINALS_AND_RECORDED_CLONE_DATA_VERIFIED",original_files=len(rows),logical_bytes=idx["logical_bytes"],
  recorded_passed=2,recorded_cases=2,recorded_checks=checks,recorded_frames=frames,original_physical_ids_not_reused=True,
  native_executed=False,torch_executed=False,default_qualified=False,source33_qualified=False,global_ownership_qualified=False)
 (a.output/"report.json").write_bytes(enc(result));print(json.dumps(result,sort_keys=True));return 0
if __name__=="__main__":raise SystemExit(main())
