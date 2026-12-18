#!/usr/bin/env python3
"""Restore all fixed-Torch training48 reference files without either backend."""
import argparse,base64,hashlib,io,json,lzma,os,stat,tarfile
from pathlib import Path
XZ={"bytes":1288500,"sha256":"141b2ca2ce803d92122db28158067577c03c5c11d07e4fc9db83b953a7ca34bd"}
TAR={"bytes":29091840,"sha256":"2b11f215bd7ad09b2f9b82aac5d3b1268ea3ec7fff450de7ab13b583fc8b76c4"}
LOCK={"bytes":32630,"sha256":"1ec045a4cd12e095956e12e3f6101f7b8aa06f18fe651a0d4a4ab07c6eb152de"}
PARTS={"bytes":10121,"sha256":"0d9222a1e43e28f45ae070ab72ab0b26d8b508da5f760afa9b5b6aa8233a864c"}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def read(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary complete input")
 b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input");return b
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);g=p.add_mutually_exclusive_group(required=True);g.add_argument("--xz",type=Path);g.add_argument("--parts",type=Path);p.add_argument("--lock",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 need(__debug__ and not a.output.exists(),"fresh checked restore")
 lr=read(a.lock);need(pin(lr)==LOCK,"complete original all66 manifest");lock=json.loads(lr)
 if a.xz is not None:packed=read(a.xz)
 else:
  raw=read(a.parts/"parts.json");need(pin(raw)==PARTS,"exact complete part index");index=json.loads(raw);need(index["xz"]==XZ and len(index["parts"])==29,"all29 source parts")
  pieces=[];offset=0
  for i,row in enumerate(index["parts"]):
   need(row["path"]=="part-%03d.base64"%i and row["offset"]==offset,"exact ordered part")
   raw=read(a.parts/row["path"]);need(pin(raw)==row["text"],"whole encoded part")
   piece=base64.b64decode(raw,validate=True);need(pin(piece)==row["raw"],"whole decoded part");pieces.append(piece);offset+=len(piece)
  packed=b"".join(pieces)
 need(pin(packed)==XZ,"whole original XZ")
 d=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);raw=d.decompress(packed)
 need(d.eof and not d.unused_data and d.check==lzma.CHECK_CRC64 and pin(raw)==TAR==lock["archive"],"whole original TAR with CRC64 and EOF")
 expected={r["path"]:r for r in lock["files"]};need(len(expected)==len(lock["files"])==66,"all66 exact originals")
 values={}
 with tarfile.open(fileobj=io.BytesIO(raw),mode="r:") as archive:
  members=archive.getmembers();need([m.name for m in members]==[r["path"] for r in lock["files"]],"whole ordered archive population")
  for m in members:
   rel=Path(m.name);need(m.isfile() and not rel.is_absolute() and ".." not in rel.parts and str(rel)==m.name,"ordinary contained member")
   b=archive.extractfile(m).read();want=expected[m.name]
   need(pin(b)=={k:want[k] for k in ("bytes","sha256")} and m.mode==want["mode"] and m.uid==m.gid==m.mtime==0,"whole original member and mode");values[m.name]=b
 outer=json.loads(values["reference-observed-v1/report.json"]);data_raw=values["reference-observed-v1/actual-provenance/weighted-rmsprop-report.json"];data=json.loads(data_raw)
 need(pin(values["reference-observed-v1/report.json"])==lock["outer"] and pin(data_raw)==lock["reference"]==outer["actual_ce_optimizer_report"],"whole actual reference bindings")
 need(outer["status"]=="PASS_FIXED_TORCH_WEIGHTED_CE_RMSPROP_E2E_AND_FULL_CUSTODY" and outer["cases"]==48 and outer["cycles"]==384 and outer["snapshots"]==3936 and outer["private_files"]==17467 and outer["official_members"]==12567 and outer["entire_before_after_custody_equal"] and outer["lock_released_before_native_join"],"all original fixed reference qualification")
 before=values["reference-observed-v1/complete-private-before.json"];after=values["reference-observed-v1/complete-private-after.json"]
 need(before==after and pin(before)=={k:outer["before"][k] for k in ("bytes","sha256")} and pin(after)=={k:outer["after"][k] for k in ("bytes","sha256")},"complete original before-after installation inventories")
 original=values["reference-observed-v1/actual-provenance/report.json"];need(pin(original)==outer["actual_eleven_report"],"whole original eleven-predicate report")
 receipt=json.loads(values["reference-observed-v1/process/runner.json"]);need(receipt==outer["process"] and receipt["started"] and receipt["exit_code"]==0 and receipt["timeout_seconds"]==1200,"exact original supervised process")
 for channel in ("stdout","stderr"):
  b=values["reference-observed-v1/process/runner."+channel];need(receipt[channel+"_EOF"] and pin(b)==dict(bytes=receipt[channel+"_bytes"],sha256=receipt[channel+"_sha256"]),"complete actual process stream")
 need(receipt["stderr_bytes"]==0 and not any(receipt.get(k) for k in ("timed_out","forced_cleanup","cleanup_errors","running_descendants_after_cleanup","terminated_process_groups")),"original normal process cleanup")
 need(data["status"]=="OBSERVED_FIXED_TORCH_WEIGHTED_CE_RMSPROP_E2E" and data["cases"]==len(data["rows"])==48 and data["cycles"]==384 and data["snapshots"]==sum(r["snapshot_count"] for r in data["rows"])==3936,"every complete observed trajectory")
 need(all(r["status"]=="PASS_COMPLETE_REFERENCE_OBSERVATION" and len(r["cycles"])==8 for r in data["rows"]) and len(data["original_tensor_fields"])==14 and data["rng_unchanged"] and data["inputs_unchanged"],"complete original observations and unchanged reference state")
 source_raw=values["source/source-manifest.json"];need(pin(source_raw)==lock["source_manifest"],"exact frozen producer manifest")
 source=json.loads(source_raw);need({n[7:] for n in values if n.startswith("source/")}==set(source["files"])|{"source-manifest.json"} and len(source["files"])==29,"all30 frozen producers")
 for n,w in source["files"].items():need(pin(values["source/"+n])==w,"whole original producer")
 external={**outer["inputs"],**outer["fixed_sources"]}
 for path,w in external.items():
  n="original-external-inputs/"+hashlib.sha256(path.encode()).hexdigest()+"/"+Path(path).name
  need(pin(values[n])=={k:w[k] for k in ("bytes","sha256")},"whole archived original external input")
 a.output.mkdir(parents=True,exist_ok=False)
 for name,b in values.items():
  target=a.output/name;target.parent.mkdir(parents=True,exist_ok=True)
  with target.open("xb") as f:f.write(b)
  os.chmod(target,expected[name]["mode"]);need(read(target)==b and stat.S_IMODE(target.stat().st_mode)==expected[name]["mode"],"all recovered bytes and original modes")
 result=dict(schema="heptatorch.weighted-rmsprop48.complete-fixed-reference-restore.v1",status="PASS_ALL66_ORIGINAL_FILES_AND_COMPLETE_FIXED_REFERENCE",files=66,external_files=len(external),cases=48,cycles=384,snapshots=3936,original_reference_fields=14,whole_original_custody_files=17467,official_members=12567,all_original_modes_restored=True,all_64_bit_values_parsed_losslessly=True,original_physical_identity_not_projected_to_local_copy=True,xz=XZ,tar=TAR,reference=lock["reference"],outer=lock["outer"],native_executed_here=False,Torch_executed_here=False,native_numerical_qualification_granted=False,full_PyTorch_rewrite_complete=False)
 text=(json.dumps(result,sort_keys=True,indent=2)+"\n").encode();(a.output/"restore-report.json").write_bytes(text);print(json.dumps(result,sort_keys=True))
if __name__=="__main__":main()
