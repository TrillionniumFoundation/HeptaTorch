#!/usr/bin/env python3
"""Resume original Generator131 preservation through complete contiguous parts."""
import hashlib,importlib.util,json,os,subprocess,traceback
from pathlib import Path
REPO="TrillionniumFoundation/HeptaTorch"
TAG="generator131-evidence-20261216-db0475e5"
RID=484486403
COMMIT="f773814b24bc084a8c270e73ef764a8340a51ee2"
NAME="HeptaTorch_Generator2350_Original131_Complete_20261216"
ROOT=Path("/data/heptatorch-26f138-generator2350-complete-archive-v3")
OUT=Path("/data/heptatorch-26f138-generator2350-evidence-publication-v2")
ORIGINAL=Path("/data/heptatorch-26f138-generator2350-evidence-publication-source-v1/publish_generator2350_evidence_v1.py")
ORIGINAL_SHA="853bfcb2785c269b7b21cf6d851b46e76076cf3303b7fed5987700a6d00fd39d"
ARCHIVE={"bytes":540151394,"sha256":"db0475e5e58237fec437f690383816590ddc0fd9fc5588427fd5beb79333233e"}
PART_BYTES=64<<20
IDS={"generator2350_bundle_v3.py":889507934,NAME+".manifest.json":889507937,
"scope-source-inverse.json":889507939,"complete-readback.json":889507986}
def need(ok,message):
 if not ok:raise ValueError(message)
def identity(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def dump(path,value):
 with path.open("x") as f:json.dump(value,f,sort_keys=True,indent=2);f.write("\n")
def main():
 OUT.mkdir(exist_ok=False)
 for name in ("processes","parts","remote-readback"):(OUT/name).mkdir()
 original=ORIGINAL.read_bytes();need(identity(original)["sha256"]==ORIGINAL_SHA,"exact complete original reader")
 spec=importlib.util.spec_from_file_location("original_publisher_helpers",ORIGINAL)
 old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
 pin,members=old.pin,old.members
 receipts=[];assets=[]
 result=dict(schema="heptatorch.generator2350.complete-original-split-remote-publication.v1",status="INCOMPLETE",
  tag=TAG,release_id=RID,target_commit=COMMIT,archive=ARCHIVE,Library_saved=False,
  original_failed_publication_preserved=True,original_member_reader=dict(path=str(ORIGINAL),**identity(original)),
  independent_CI_qualified=False,all_original35_qualified=False,full_pytorch_rewrite_complete=False)
 env=dict(os.environ,GIT_TERMINAL_PROMPT="0",GH_PROMPT_DISABLED="1")
 def gh(label,args,timeout=180,output=None):
  argv=["/usr/bin/gh"]+args;folder=OUT/"processes"/label;folder.mkdir()
  dump(folder/"request.json",dict(argv=argv,timeout_seconds=timeout,download_path=str(output) if output else None))
  code=None;stdout=b"";stderr=b"";timed_out=False
  try:
   if output is None:
    p=subprocess.run(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
     env=env,timeout=timeout,check=False);stdout,stderr,code=p.stdout,p.stderr,p.returncode
   else:
    with output.open("xb") as f:
     p=subprocess.run(argv,stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.PIPE,
      env=env,timeout=timeout,check=False);stderr,code=p.stderr,p.returncode
  except subprocess.TimeoutExpired as e:stdout=e.stdout or b"";stderr=e.stderr or b"";timed_out=True
  (folder/"stdout").write_bytes(stdout);(folder/"stderr").write_bytes(stderr)
  receipt=dict(argv=argv,label=label,exit_code=code,timed_out=timed_out,stdout=identity(stdout),stderr=identity(stderr),
   actual_download=pin(output) if output and output.exists() else None)
  dump(folder/"process.json",receipt);receipts.append(receipt)
  need(code==0 and not timed_out,"complete GitHub step: "+label);return stdout
 def metadata(label):
  value=json.loads(gh(label,["api","repos/"+REPO+"/releases/"+str(RID)]))
  need(value["id"]==RID and value["tag_name"]==TAG and value["target_commitish"]==COMMIT
   and value["prerelease"] is True,"same original evidence identity")
  return value
 def index(value):
  rows={a["name"]:a for a in value["assets"]}
  need(len(rows)==len(value["assets"]),"unique complete asset names");return rows
 def admit(asset,want):
  need(asset["state"]=="uploaded" and asset["size"]==want["bytes"]
   and asset.get("digest")=="sha256:"+want["sha256"],"complete official uploaded identity")
 try:
  archive=ROOT/(NAME+".tar.gz");need(pin(archive)==ARCHIVE,"whole immutable original archive")
  manifest=json.loads((ROOT/(NAME+".manifest.json")).read_bytes())
  need(manifest["status"]=="PASS_COMPLETE_GENERATOR2350_ORIGINAL131_ARCHIVE","complete original archive")
  original_files={}
  for path,size,digest in old.EXPECTED[1:]:
   actual=pin(path)
   if size is not None:need(actual==dict(bytes=size,sha256=digest),"original complete small asset")
   original_files[path.name]=actual
  need(set(original_files)==set(IDS),"exact original small files")
  initial=metadata("00-original-draft-by-id");need(initial["draft"] is True,"preserve original draft")
  known=index(initial);need(set(known)==set(IDS),"exact four completed assets; no uncertain extra upload")
  for name,want in original_files.items():
   admit(known[name],want);need(known[name]["id"]==IDS[name],"original uploaded identity retained")
  parts=[];whole=hashlib.sha256();offset=0
  with archive.open("rb") as f:
   while raw:=f.read(PART_BYTES):
    number=len(parts);name=NAME+".tar.gz.part%03d"%number;path=OUT/"parts"/name
    with path.open("xb") as w:w.write(raw)
    got=identity(raw);need(pin(path)==got,"whole written part")
    parts.append(dict(name=name,offset=offset,index=number,**got));whole.update(raw);offset+=len(raw)
  need(offset==ARCHIVE["bytes"] and whole.hexdigest()==ARCHIVE["sha256"] and len(parts)==9,"entire archive partition")
  need(all(row["offset"]==sum(x["bytes"] for x in parts[:i]) for i,row in enumerate(parts)),"all contiguous intervals")
  split=dict(schema="heptatorch.generator2350.original131.contiguous-archive-parts.v1",
   archive_name=NAME+".tar.gz",archive=ARCHIVE,part_bytes=PART_BYTES,parts=parts,
   parts_are_original_archive_bytes_without_reencoding=True,complete_original_archive_scope=manifest)
  split_path=OUT/"parts"/(NAME+".parts.json");dump(split_path,split)
  planned={**original_files,**{r["name"]:{k:r[k] for k in ("bytes","sha256")} for r in parts},split_path.name:pin(split_path)}
  dump(OUT/"planned-assets.json",planned);result["split_manifest"]=dict(path=str(split_path),**pin(split_path))
  for number,row in enumerate(parts+[dict(name=split_path.name)]):
   name=row["name"];before=metadata("upload-%02d-before"%number);current=index(before)
   need(before["draft"] is True and name not in current,"new part only while draft")
   for previous,asset in current.items():
    need(previous in planned,"no unplanned asset");admit(asset,planned[previous])
   gh("upload-%02d"%number,["release","upload",TAG,"--repo",REPO,str(OUT/"parts"/name)],900)
   after=metadata("upload-%02d-after"%number);fresh=index(after)
   need(set(fresh)==set(current)|{name},"exact one new asset")
   need(all(fresh[k]["id"]==v["id"] for k,v in current.items()),"all prior asset identities retained")
   admit(fresh[name],planned[name])
   print(json.dumps(dict(event="uploaded_original_part",name=name,**planned[name])),flush=True)
  uploaded=metadata("all-uploaded");remote=index(uploaded)
  need(uploaded["draft"] is True and set(remote)==set(planned),"all and only planned14 assets")
  restored=OUT/"remote-readback"
  for number,(name,want) in enumerate(sorted(planned.items())):
   asset=remote[name];admit(asset,want);path=restored/name
   gh("download-%02d"%number,["api","-H","Accept: application/octet-stream",
    "repos/"+REPO+"/releases/assets/"+str(asset["id"])],900,output=path)
   need(pin(path)==want,"whole downloaded original bytes: "+name)
   assets.append(dict(name=name,id=asset["id"],url=asset["browser_download_url"],**want,remote_complete_equal=True))
  need(json.loads((restored/split_path.name).read_bytes())==split,"entire original parts manifest")
  reconstructed=restored/(NAME+".tar.gz");whole=hashlib.sha256();total=0
  with reconstructed.open("xb") as out:
   for row in parts:
    path=restored/row["name"];need(pin(path)=={k:row[k] for k in ("bytes","sha256")},"entire original remote part")
    with path.open("rb") as f:
     while raw:=f.read(1<<20):out.write(raw);whole.update(raw);total+=len(raw)
  need(total==ARCHIVE["bytes"] and whole.hexdigest()==ARCHIVE["sha256"]
   and pin(reconstructed)==pin(archive)==ARCHIVE,"every original archive byte reconstructed")
  complete=members(reconstructed,manifest);dump(OUT/"complete-remote-readback.json",complete)
  notes=old.NOTES+"""
The original archive is saved as nine contiguous64MiB-or-smaller parts.
Concatenate part000 through part008 in order. The parts JSON records every
offset, size and SHA256. All parts were independently downloaded and the
original540,151,394-byte archive reconstructed byte-for-byte, followed by
complete reading of all39,837 members through gzip CRC/EOF before publishing.
Four original small assets retain their first-upload IDs. The first whole-file
upload timed out; its frozen source and process failure remain separate records.
"""
  patch=OUT/"publish-request.json";dump(patch,dict(draft=False,prerelease=True,make_latest="false",body=notes))
  gh("publish",["api","--method","PATCH","repos/"+REPO+"/releases/"+str(RID),"--input",str(patch)])
  final=metadata("published-readback");final_assets=index(final)
  need(final["draft"] is False and {k:v["id"] for k,v in final_assets.items()}=={k:v["id"] for k,v in remote.items()},
   "same fully verified assets actually published")
  for name,want in planned.items():admit(final_assets[name],want)
  need(ORIGINAL.read_bytes()==original,"whole original reader unchanged")
  result.update(status="PASS_COMPLETE_ORIGINAL131_SPLIT_REMOTE_ASSETS_AND_ALL_MEMBER_READBACK",
   evidence_release_url=final["html_url"],assets=assets,complete_archive=complete,original_small_asset_ids_retained=True,
   original_archive_reconstructed_byte_exact=True,evidence_only_prerelease=True,main_branch_modified=False,
   publication_observed=True)
 except BaseException as error:result.update(status="FAIL",error=repr(error),traceback=traceback.format_exc())
 finally:
  result["process_receipts"]=receipts;result["downloaded_assets"]=assets;dump(OUT/"report.json",result)
 print(json.dumps({k:result.get(k) for k in ("status","evidence_release_url","complete_archive","error")}),flush=True)
 return 0 if result["status"].startswith("PASS_") else 1
if __name__=="__main__":raise SystemExit(main())
