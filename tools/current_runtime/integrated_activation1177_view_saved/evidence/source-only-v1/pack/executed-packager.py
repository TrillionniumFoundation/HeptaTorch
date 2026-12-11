#!/usr/bin/env python3
"""Freeze all final four-body source evidence and publish a complete CAS payload. No native or Git mutation."""
from pathlib import Path,PurePosixPath
import ast,base64,hashlib,io,json,lzma,os,stat,tarfile,traceback
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
R=B/"HeptaTorch";D=R/"tools/current_runtime/integrated_activation1177_view_saved"
S=B/"view-saved1177-source-v1/source-only-v1"
O=B/"view-saved1177-complete-source-evidence-v1"
PUB=B/"publication-view-saved1177-source-v1"
E="tools/current_runtime/integrated_activation1177_view_saved/evidence/source-only-v1"
SOURCE="9e65a4c25fd460a340ff76867eb41c07ae8d00bc1a04f8c4c5bd77ad73d6fe36"
PROJECT="fa3cc56c3e8ca9e1feba882d4cdede3d91a377299bbaedaa4c455f81e50716a6"
CONTRACT="f37219bd7cb657f474692f99ba3ef1c103ceca7314653877a7fd2bcfc88668fc"
sha=lambda x:hashlib.sha256(x).hexdigest()
git=lambda x:hashlib.sha1(b"blob "+str(len(x)).encode()+b"\0"+x).hexdigest()
data=lambda x:(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def need(ok,msg):
 if not ok:raise AssertionError(msg)
def read(path,pin=None):
 path=Path(path);a=path.lstat()
 need(path.is_absolute() and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode) and a.st_nlink==1,"regular single-link canonical original: "+str(path))
 raw=path.read_bytes();z=path.lstat();sig=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
 need(sig(a)==sig(z) and (pin is None or sha(raw)==pin),"stable exact complete original: "+str(path))
 return raw,stat.S_IMODE(a.st_mode)
def write(path,raw,mode=0o644):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb") as f:f.write(raw)
 path.chmod(mode);need(read(path)==(raw,mode),"complete persisted bytes and physical mode")
def dump(path,obj):write(path,data(obj))
RESTORE=r'''#!/usr/bin/env python3
"""Restore every complete final1177 source original, with exact original bytes and modes."""
from pathlib import Path,PurePosixPath
import argparse,hashlib,io,json,stat,tarfile
sha=lambda b:hashlib.sha256(b).hexdigest()
def main():
 a=argparse.ArgumentParser(description=__doc__);a.add_argument("--output",type=Path,required=True);args=a.parse_args()
 here=Path(__file__).resolve().parent;idx=json.loads((here/"archive-index.json").read_bytes())
 pieces=[]
 for row in idx["parts"]:
  raw=(here/row["path"]).read_bytes()
  assert len(raw)==row["bytes"] and sha(raw)==row["sha256"]
  assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==row["git_blob_sha1"]
  pieces.append(raw)
 archive=b"".join(pieces)
 assert len(archive)==idx["archive_bytes"] and sha(archive)==idx["archive_sha256"]
 manifest=(here/idx["manifest"]).read_bytes();assert sha(manifest)==idx["manifest_sha256"]
 m=json.loads(manifest);expected={r["sha256"] for r in m["files"].values()};objects={};seen=set()
 with tarfile.open(fileobj=io.BytesIO(archive),mode="r:xz") as tf:
  for info in tf:
   assert info.isfile() and info.name not in seen and info.mode==0o444
   seen.add(info.name);content=tf.extractfile(info).read();assert len(content)==info.size
   if info.name=="manifest.json":assert content==manifest
   else:
    assert info.name.startswith("cas/");digest=info.name[4:]
    assert digest in expected and sha(content)==digest;objects[digest]=content
 assert seen=={"manifest.json"}|{"cas/"+x for x in expected} and len(objects)==m["unique_objects"]
 args.output.mkdir(exist_ok=False)
 for name,row in sorted(m["files"].items()):
  rel=PurePosixPath(name);assert not rel.is_absolute() and ".." not in rel.parts
  raw=objects[row["sha256"]];assert len(raw)==row["bytes"]
  p=args.output/name;p.parent.mkdir(parents=True,exist_ok=True)
  with p.open("xb") as f:f.write(raw)
  p.chmod(row["mode"]);s=p.lstat()
  assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==row["mode"] and p.read_bytes()==raw
 assert len(m["files"])==m["files_count"] and sum(r["bytes"] for r in m["files"].values())==m["raw_bytes"]
 print(json.dumps(dict(status="PASS_COMPLETE_ORIGINAL_BYTES_AND_MODES_RESTORATION_ONLY",files=m["files_count"],raw_bytes=m["raw_bytes"],native_qualification_transferred=False)))
if __name__=="__main__":main()
'''
def main():
 contract_raw,_=read(D/"source-contract.json",CONTRACT);contract=json.loads(contract_raw)
 need(contract["source_sha256"]==SOURCE and contract["functions"]==1177,"frozen complete four-body candidate")
 source_report_raw,_=read(S/"report.json","41d53d8f71c86b9f370265ff54b9b6d0d490792f02bb2e26a3082f19dcee36b7")
 sr=json.loads(source_report_raw)
 terminal_raw,_=read(S/"authoritative-terminal.json","54da8e39b01d32f98d83e8f0c9cbc9e5f4c8af55df613ca39d7ad3ba623f167c")
 terminal=json.loads(terminal_raw)
 need(terminal["job_id"]=="1a2631bd021-10ced-6864" and terminal["state"]=="succeeded" and terminal["exit_code"]==0 and terminal["output_complete"] and terminal["output_durable"],"actual completed source authority")
 need(sr["status"]=="PASS_COMPLETE_COMBINED1177_LOCAL_CONTROLS_COMPILER_AND_SOURCE_SEAL_ONLY" and sr["source_sha256"]==SOURCE and sr["compiler_units"]==24 and sr["local_corrupted_candidates"]==54 and sr["local_production_refusals"]==108,"actual complete source result")
 inputs_raw,_=read(S/"sealed/source-inputs.json",sr["report_sha256"]["sealed/source-inputs.json"]);inputs=json.loads(inputs_raw)
 need(len(inputs)==1124,"entire original800 source census")
 names=sorted(set(contract["local_inputs"])|{"source-contract.json"});need(len(names)==20,"all20 frozen production files")
 O.mkdir(exist_ok=False);PUB.mkdir(exist_ok=False);members={};objects={};censuses={}
 def add(name,path,pin=None):
  rel=PurePosixPath(name);need(not rel.is_absolute() and ".." not in rel.parts,"safe complete original member")
  raw,mode=read(path,pin);digest=sha(raw)
  row=dict(bytes=len(raw),sha256=digest,mode=mode,source_path=str(path))
  if name in members:need(members[name]==row,"same original member identity");return
  members[name]=row
  if digest in objects:need(objects[digest]==raw,"same CAS bytes")
  else:objects[digest]=raw
 def census(root,label):
  paths=sorted(p for p in root.rglob("*") if p.is_file())
  need(paths,"nonempty complete original evidence directory: "+label)
  censuses[label]=[str(p.relative_to(root)) for p in paths]
  for path in paths:add("evidence/"+label+"/"+str(path.relative_to(root)),path)
 for name in names:add("HeptaTorch/tools/current_runtime/integrated_activation1177_view_saved/"+name,D/name,CONTRACT if name=="source-contract.json" else contract["local_inputs"][name])
 for label,root in [("installation-v1",B/"view-saved1177-source-v1/installation-v1"),("source-only-v1",S),("cold-preparation-v1",B/"view-saved1177-source-v1/cold-preparation-v1")]:census(root,label)
 helpers=[
  B/"continuation-inputs/view-saved1177-final-production-preparation-v1.json",
  B/"continuation-inputs/prepare-view-saved1177-final-production-v1.py",
  B/"continuation-inputs/run-view-saved1177-source-only-v1.py",
  B/"continuation-inputs/run-view-saved1177-unique-cold-v1.py",
  B/"continuation-inputs/validate-view-saved1177-unique-cold-controller-v1.py",
  Path(__file__).resolve(),
 ]
 for path in helpers:add("evidence/executed-helpers/"+path.name,path)
 for path_text,row in sorted(inputs.items()):
  path=Path(path_text);raw,_=read(path,row["sha256"]);need(len(raw)==row["bytes"],"complete physical source input length")
  if path.is_relative_to(R):name="HeptaTorch/"+str(path.relative_to(R))
  else:name="external/"+str(path).lstrip("/")
  add(name,path,row["sha256"])
 manifest=dict(schema="heptatorch.view-saved1177.complete-source-evidence.v1",files=members,files_count=len(members),
  raw_bytes=sum(x["bytes"] for x in members.values()),unique_objects=len(objects),unique_object_bytes=sum(map(len,objects.values())),
  source_sha256=SOURCE,project_sha256=PROJECT,source_contract_sha256=CONTRACT,production_files=20,
  complete_source_inputs=1124,complete_directory_censuses=censuses,
  source_only=True,native_execution_performed=False,numerical_qualification_transferred=False)
 mraw=data(manifest);write(O/"complete-members.json",mraw)
 archive=O/"complete.cas.tar.xz"
 with lzma.open(archive,"wb",format=lzma.FORMAT_XZ,filters=[{"id":lzma.FILTER_LZMA2,"dict_size":256*1024**2,"preset":6}]) as compressed:
  with tarfile.open(fileobj=compressed,mode="w|",format=tarfile.PAX_FORMAT) as tf:
   for name,raw in [("manifest.json",mraw)]+[("cas/"+digest,objects[digest]) for digest in sorted(objects)]:
    info=tarfile.TarInfo(name);info.size=len(raw);info.mode=0o444;info.mtime=0;info.uid=info.gid=0;info.uname=info.gname=""
    tf.addfile(info,io.BytesIO(raw))
 araw,_=read(archive);seen=set();roundtrip=O/"roundtrip";roundtrip.mkdir()
 with tarfile.open(archive,"r:xz") as tf:
  for info in tf:
   need(info.isfile() and info.name not in seen and info.mode==0o444,"all complete CAS members and modes");seen.add(info.name)
   raw=tf.extractfile(info).read();need(len(raw)==info.size,"whole CAS member")
   if info.name=="manifest.json":need(raw==mraw,"entire embedded original catalog")
   else:need(info.name.startswith("cas/") and raw==objects[info.name[4:]] and sha(raw)==info.name[4:],"entire CAS object bytes")
 need(seen=={"manifest.json"}|{"cas/"+x for x in objects},"exact whole archive census")
 for name,row in sorted(members.items()):write(roundtrip/name,objects[row["sha256"]],row["mode"])
 for name,row in sorted(members.items()):
  raw,mode=read(roundtrip/name);original,original_mode=read(Path(row["source_path"]),row["sha256"])
  need(raw==original and len(raw)==row["bytes"] and mode==original_mode==row["mode"],"whole restored and actual unchanged source")
 for label,oldpaths in censuses.items():
  roots={"installation-v1":B/"view-saved1177-source-v1/installation-v1","source-only-v1":S,"cold-preparation-v1":B/"view-saved1177-source-v1/cold-preparation-v1"}
  root=roots[label];need(sorted(str(p.relative_to(root)) for p in root.rglob("*") if p.is_file())==oldpaths,"complete original directory census unchanged")
 pack_result=dict(status="PASS_COMPLETE_SOURCE_CAS_AND_ALL_ORIGINAL_BYTES_MODES_ROUNDTRIP_ONLY",files=len(members),
  raw_bytes=manifest["raw_bytes"],unique_objects=len(objects),unique_object_bytes=manifest["unique_object_bytes"],
  archive_bytes=len(araw),archive_sha256=sha(araw),archive_git_blob_sha1=git(araw),
  manifest_sha256=sha(mraw),restored_original_files=len(members),all_original_sources_unchanged=True,
  complete_source_inputs=1124,compiler_units=24,local_corrupted_candidates=54,local_production_refusals=108,
  source_only=True,native_execution_performed=False,numerical_qualification_transferred=False)
 dump(O/"report.json",pack_result)
 payload=PUB/"payload";payload.mkdir();rows=[];entries=[]
 def put(path,raw,mode=0o644,source=None,binary=False):
  dest=payload/path;write(dest,raw,mode);gm="100755" if mode&0o111 else "100644"
  row=dict(path=path,bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw),mode=gm,physical_mode=mode,
   physical_path=str(dest),source_path=str(source) if source else None,transport="binary-fixed-blob" if binary else "inline-utf8")
  rows.append(row);entry=dict(path=path,mode=gm,type="blob")
  entry["sha" if binary else "content"]=row["git_blob_sha1"] if binary else raw.decode("utf-8","strict");entries.append(entry)
 for name in names:
  path=D/name;raw,mode=read(path);put("tools/current_runtime/integrated_activation1177_view_saved/"+name,raw,mode,path)
 parts=[]
 for number,start in enumerate(range(0,len(araw),9000000)):
  raw=araw[start:start+9000000];relative="archive/part-%04d.bin"%number
  put(E+"/"+relative,raw,0o644,archive,True);parts.append(dict(path=relative,bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw)))
  tr=PUB/"transport"/("part%04d"%number);tr.mkdir(parents=True)
  encoded=base64.b64encode(raw);chunks=[]
  for i,pos in enumerate(range(0,len(encoded),60000)):
   text=encoded[pos:pos+60000];name="chunk-%04d.txt"%i;write(tr/name,text)
   chunks.append(dict(index=i,path=str(tr/name),bytes=len(text),sha256=sha(text)))
  dump(tr/"index.json",dict(schema="heptatorch.exact-base64-git-blob-transport.v1",part=number,
   raw_bytes=len(raw),raw_sha256=sha(raw),git_blob_sha1=git(raw),base64_bytes=len(encoded),chunk_size=60000,chunks=chunks))
 for name in ("complete-members.json","report.json"):
  raw,mode=read(O/name);put(E+"/pack/"+name,raw,mode,O/name)
 raw,mode=read(Path(__file__).resolve());put(E+"/pack/executed-packager.py",raw,mode,Path(__file__).resolve())
 originals=[]
 for path in [S/"report.json",S/"authoritative-terminal.json",S/"authoritative-output.json",S/"sealed/report.json",
  B/"view-saved1177-source-v1/installation-v1/report.json",B/"view-saved1177-source-v1/cold-preparation-v1/report.json"]:
  raw,mode=read(path);label=str(path.relative_to(B/"view-saved1177-source-v1"))
  put(E+"/original-small-reports/"+label,raw,mode,path);originals.append(dict(path=label,sha256=sha(raw),bytes=len(raw)))
 ast.parse(RESTORE);put(E+"/restore.py",RESTORE.encode())
 index=dict(schema="heptatorch.view-saved1177.complete-source-publication-archive.v1",
  archive_bytes=len(araw),archive_sha256=sha(araw),archive_git_blob_sha1=git(araw),parts=parts,
  manifest="pack/complete-members.json",manifest_sha256=sha(mraw),original_files=len(members),
  original_raw_bytes=manifest["raw_bytes"],unique_objects=len(objects),
  all_raw_bytes_in_this_prepared_payload=True,actual_Git_upload_pending=True,
  source_only=True,native_execution_performed=False)
 put(E+"/archive-index.json",data(index))
 put(E+"/original-report-index.json",data(dict(original_reports=originals,all_originals_in_complete_archive=True)))
 results=("# Final1177 explicit grad_fn mode and Saved access\n\n"
  "This source-only publication contains all 20 frozen production files for HIA "+SOURCE+", project "+PROJECT+
  " and source contract "+CONTRACT+". The candidate has 1,177 functions and 16,165 blocks. It changes four disjoint complete bodies from the owned-view1177 parent: inspect_command, binary_saved_audit, binary_saved_needed and view_previous_record. All other original numerical bodies and all shared release code remain byte-identical. Both component inverses and the complete original800 inverse were actually checked.\n\n"
  "The unique source job 1a2631bd021-10ced-6864 succeeded with exit 0, complete stdout/stderr and no timeout: all 54 local full-source variants / 108 production refusals, the original Saved/history/804 observer models, all 24 frozen-compiler units, and the full 1,124-file source chain passed. This phase did not execute the 807 ancestor variants, link an ELF, run Torch or run native qualification. The separate unique final cold job performs all 861 variants / 1,722 refusals and fresh independent builds; its running state and eventual results are deliberately outside this immutable source-only archive.\n\n"
  "Mode 0 of metadata command13 preserves the original plain metadata behavior. Explicit mode1 invokes actual history refresh for the existing grad_fn observations. Graph81 Saved access now binds both required slots to the existing private table, validates both required slots and audits that same domain. The old graph1/2/3/4 and the shared release mechanisms remain intact. The old original76/case804 and RReLU failures are retained in their separately published component evidence; source models do not establish native resolution.\n\n"
  "The archive preserves every original byte, physical mode and complete directory census from this layer's installation, source-only execution, source-controller preparation, executed helpers and all 1,124 physical source inputs. It contains "+str(len(members))+" originals ("+str(manifest["raw_bytes"])+" uncompressed bytes) stored in "+str(len(objects))+" content-addressed objects. The original compiler objects are retained as evidence and are never reused by the independent cold builds.\n\n"
  "Run python3 restore.py --output /new/empty/path in this evidence directory to verify every complete archive part and restore all original bytes and modes. complete-members.json records every original source path and SHA256. The original source authority and reports are also available directly. No native or numerical qualification is transferred, and completion of the full PyTorch rewrite is not claimed.\n")
 put(E+"/RESULTS.md",results.encode())
 rows.sort(key=lambda x:x["path"]);entries.sort(key=lambda x:x["path"])
 publication=dict(schema="heptatorch.view-saved1177.exact-source-publication-payload.v1",files=rows,
  files_count=len(rows),production_files=20,binary_files=len(parts),inline_files=len(rows)-len(parts),
  source_sha256=SOURCE,project_sha256=PROJECT,source_contract_sha256=CONTRACT,
  complete_original_files=len(members),complete_original_bytes=manifest["raw_bytes"],
  source_only=True,native_execution_performed=False,numerical_qualification_transferred=False,
  root_owns_commit_and_ref=True,Git_objects_created=False)
 for name,obj in [("publication-manifest.json",publication),("tree-entries.json",entries),
  ("inline-entries.json",[x for x in entries if "content" in x]),("binary-entries.json",[x for x in entries if "sha" in x])]:dump(PUB/name,obj)
 result=dict(status="PASS_EXACT_COMPLETE_FINAL1177_SOURCE_PUBLICATION_PAYLOAD_ONLY",files=len(rows),production_files=20,
  archive_bytes=len(araw),archive_sha256=sha(araw),parts=len(parts),original_files=len(members),
  original_raw_bytes=manifest["raw_bytes"],publication_manifest_sha256=sha((PUB/"publication-manifest.json").read_bytes()),
  tree_entries_sha256=sha((PUB/"tree-entries.json").read_bytes()),output=str(PUB),native_executed=False,Git_mutation_performed=False)
 dump(PUB/"report.json",result);print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":
 try:main()
 except BaseException:
  target=O if O.is_dir() else B/"view-saved1177-source-v1"
  path=target/"publication-pack-failure-v1.json"
  if not path.exists():dump(path,dict(status="FAIL",traceback=traceback.format_exc(),native_execution_performed=False))
  raise
