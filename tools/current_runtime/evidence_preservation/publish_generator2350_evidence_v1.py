#!/usr/bin/env python3
"""Publish and read back the complete Generator131 evidence attachment."""
import gzip,hashlib,json,os,subprocess,tarfile
from pathlib import Path

REPO="TrillionniumFoundation/HeptaTorch"
TAG="generator131-evidence-20261216-db0475e5"
COMMIT="f773814b24bc084a8c270e73ef764a8340a51ee2"
NAME="HeptaTorch_Generator2350_Original131_Complete_20261216"
ROOT=Path("/data/heptatorch-26f138-generator2350-complete-archive-v3")
SOURCE=Path("/data/heptatorch-26f138-generator2350-archive-source-v3")
OUT=Path("/data/heptatorch-26f138-generator2350-evidence-publication-v1")
EXPECTED=[
 (ROOT/(NAME+".tar.gz"),540151394,"db0475e5e58237fec437f690383816590ddc0fd9fc5588427fd5beb79333233e"),
 (ROOT/(NAME+".manifest.json"),1778,"06859045878964be5286033ded7167952febb2417e8b9684f695728bd58efa34"),
 (ROOT/"complete-readback.json",8233194,"c5dc98e741b11dbfec449e396bec3a370cdaf4a9226afd5b6e423628b4d68aab"),
 (SOURCE/"generator2350_bundle_v3.py",20477,"3d822befe142ecfc5c28a2039309df90cf697d7eb529bad5ce14f2fedcc0c518"),
 (SOURCE/"scope-source-inverse.json",None,None)]
NOTES="""# Complete Generator131 raw evidence

The complete original131 execution on the exact2350 HIA image passed, together
with the separate full pure replay and the corrected Tensor/Saved supplement.
This attachment preserves every original source/record path, all42,711 current
reader inputs, paired construction inputs and the complete private reference.

The archive contains68,620 original paths and39,836 unique objects.
Archive size:540,151,394 bytes.
SHA256:db0475e5e58237fec437f690383816590ddc0fd9fc5588427fd5beb79333233e

This prerelease publishes execution evidence. Full PyTorch acceptance,
original35 promotion and independent Generator131 CI remain HOLD. The13
observed live Tensor rows contain no live Saved or Weak rows.
Historical report bytes remain intact; their old-machine paths are not
represented as new executions. The capture manifest keeps its original
publication=false fields; the separate remote receipt records preservation.
Qualification commit:f773814b24bc084a8c270e73ef764a8340a51ee2.
"""
def need(ok,message):
 if not ok:raise ValueError(message)
def dump(path,value):
 with path.open("x") as f:json.dump(value,f,sort_keys=True,indent=2);f.write("\n")
def pin(path):
 before=path.stat();h=hashlib.sha256();size=0
 with path.open("rb") as f:
  while block:=f.read(1<<20):h.update(block);size+=len(block)
 after=path.stat();fields=("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")
 need(not path.is_symlink() and before.st_nlink==1 and size==before.st_size
  and all(getattr(before,k)==getattr(after,k) for k in fields),"whole stable regular asset")
 return dict(bytes=size,sha256=h.hexdigest())
def members(path,manifest):
 seen=set();objects=None;inventory=None;total=0
 with path.open("rb") as raw,gzip.GzipFile(fileobj=raw,mode="rb") as compressed:
  with tarfile.open(fileobj=compressed,mode="r|") as tar:
   for item in tar:
    need(item.isfile() and item.name not in seen,"unique regular member");seen.add(item.name)
    h=hashlib.sha256();size=0;chunks=[] if item.name=="inventory.json" else None
    f=tar.extractfile(item)
    while block:=f.read(1<<20):
     h.update(block);size+=len(block)
     if chunks is not None:chunks.append(block)
    got=dict(bytes=size,sha256=h.hexdigest());need(size==item.size,"complete member EOF")
    if chunks is not None:
     need(got==manifest["embedded_inventory"],"entire original inventory")
     inventory=json.loads(b"".join(chunks));objects={}
     for row in inventory["files"]:
      expected={k:row[k] for k in ("bytes","sha256")}
      need(row["object"]=="objects/"+row["sha256"],"object identity")
      need(objects.setdefault(row["object"],expected)==expected,"one identity per object")
    else:
     need(objects is not None and item.name in objects and objects[item.name]==got,"every complete object")
     total+=size
  while block:=compressed.read(1<<20):need(not any(block),"original zero TAR padding only")
 need(seen=={"inventory.json"}|set(objects),"entire archive census")
 rows=inventory["files"];paths={row["original_path"]:row for row in rows}
 need(len(rows)==len(paths)==manifest["source_file_count"],"entire original path census")
 need(sum(row["bytes"] for row in rows)==manifest["source_logical_bytes"],"all original logical bytes")
 need(len(objects)==manifest["unique_objects"] and total==manifest["unique_object_bytes"],"all unique bytes")
 for name,expected in inventory["whole_declared_input_maps"].items():
  need(name in paths and all(paths[name][k]==v for k,v in expected.items()),"whole current reader input")
 need(len(inventory["whole_declared_input_maps"])==manifest["current_bound_input_files"],"entire reader input census")
 for population in inventory["complete_root_populations"].values():
  need(len(population)==len(set(population)) and all(name in paths for name in population),"whole original roots")
 return dict(status="PASS_REMOTE_ALL_MEMBERS_AND_CURRENT_INPUTS",members=len(seen),source_files=len(rows),
  unique_objects=len(objects),unique_bytes=total,current_bound_inputs=len(inventory["whole_declared_input_maps"]),
  original_logical_bytes=manifest["source_logical_bytes"],complete_gzip_CRC_and_EOF=True)
def main():
 OUT.mkdir(exist_ok=False)
 files=[]
 for path,size,digest in EXPECTED:
  actual=pin(path)
  if size is not None:need(actual==dict(bytes=size,sha256=digest),"admitted whole original asset")
  files.append(dict(name=path.name,path=str(path),**actual))
 manifest=json.loads(EXPECTED[1][0].read_bytes())
 need(manifest["status"]=="PASS_COMPLETE_GENERATOR2350_ORIGINAL131_ARCHIVE","whole actual archive PASS")
 inverse=json.loads(EXPECTED[4][0].read_bytes())
 need(inverse["current"]["sha256"]==EXPECTED[3][2] and inverse["whole_original_source_inverse"] is True,"archiver source inverse")
 notes=OUT/"release-notes.md";notes.write_text(NOTES)
 receipts=[];env=dict(os.environ,GIT_TERMINAL_PROMPT="0",GH_PROMPT_DISABLED="1")
 def gh(label,args,timeout=1800,allowed=(0,)):
  command=["/usr/bin/gh"]+args
  p=subprocess.run(command,capture_output=True,timeout=timeout,env=env)
  (OUT/(label+".stdout")).write_bytes(p.stdout);(OUT/(label+".stderr")).write_bytes(p.stderr)
  receipt=dict(label=label,argv=command,exit_code=p.returncode,
   stdout=dict(bytes=len(p.stdout),sha256=hashlib.sha256(p.stdout).hexdigest()),
   stderr=dict(bytes=len(p.stderr),sha256=hashlib.sha256(p.stderr).hexdigest()))
  receipts.append(receipt);dump(OUT/(label+".process.json"),receipt)
  need(p.returncode in allowed,"completed GitHub step "+label);return p
 check=gh("00-existing",["api","repos/"+REPO+"/releases/tags/"+TAG],120,(0,1))
 need(check.returncode==1 and b"404" in check.stderr,"new tag; never overwrite existing evidence")
 gh("01-draft",["release","create",TAG,"--repo",REPO,"--target",COMMIT,"--draft","--prerelease",
  "--latest=false","--title","Complete original Generator131 evidence (2026-12-16)","--notes-file",str(notes)],120)
 gh("02-upload",["release","upload",TAG,"--repo",REPO]+[str(p) for p,_,_ in EXPECTED])
 remote=json.loads(gh("03-draft-metadata",["api","repos/"+REPO+"/releases/tags/"+TAG],120).stdout)
 need(remote["draft"] is True and remote["prerelease"] is True and remote["tag_name"]==TAG
  and remote["target_commitish"]==COMMIT,"exact draft subject")
 assets={a["name"]:a for a in remote["assets"]}
 need(len(assets)==len(remote["assets"])==len(files),"all and only planned evidence assets")
 restored=OUT/"remote-readback";restored.mkdir()
 gh("04-download",["release","download",TAG,"--repo",REPO,"--dir",str(restored)])
 need({p.name for p in restored.iterdir()}==set(assets),"entire downloaded set")
 checks=[]
 for row in files:
  name=row["name"];expected={k:row[k] for k in ("bytes","sha256")};asset=assets[name]
  need(asset["size"]==row["bytes"] and asset["state"]=="uploaded","whole uploaded asset")
  need(asset.get("digest") in (None,"sha256:"+row["sha256"]),"official digest when present")
  need(pin(restored/name)==pin(Path(row["path"]))==expected,"entire actual remote byte equality")
  checks.append(dict(name=name,id=asset["id"],url=asset["browser_download_url"],**expected,remote_complete_equal=True))
 whole=members(restored/(NAME+".tar.gz"),manifest);dump(OUT/"complete-remote-readback.json",whole)
 gh("05-publish",["release","edit",TAG,"--repo",REPO,"--draft=false","--prerelease","--latest=false"],120)
 published=json.loads(gh("06-published-metadata",["api","repos/"+REPO+"/releases/tags/"+TAG],120).stdout)
 need(published["id"]==remote["id"] and published["draft"] is False and published["prerelease"] is True,"observed published evidence")
 need({a["name"]:a["id"] for a in published["assets"]}=={a["name"]:a["id"] for a in remote["assets"]},"same uploaded assets")
 report=dict(schema="heptatorch.generator2350.complete-original-remote-publication.v1",
  status="PASS_COMPLETE_ORIGINAL131_REMOTE_ASSETS_AND_ALL_MEMBER_READBACK",repository=REPO,
  evidence_release_url=published["html_url"],release_id=published["id"],tag=TAG,target_commit=COMMIT,
  assets=checks,complete_archive=whole,process_receipts=receipts,evidence_only_prerelease=True,
  main_branch_modified=False,Library_saved=False,independent_CI_qualified=False,
  all_original35_qualified=False,full_pytorch_rewrite_complete=False)
 dump(OUT/"report.json",report)
 print(json.dumps({k:report[k] for k in ("status","evidence_release_url","release_id","complete_archive")}),flush=True)
if __name__=="__main__":main()
