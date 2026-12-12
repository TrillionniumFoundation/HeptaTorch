#!/usr/bin/env python3
"""Freeze source plus selected complete records; full1190 frames/Owner archives remain explicitly external."""
from pathlib import Path
import base64,hashlib,importlib.util,io,json,os,stat,sys,tarfile,zlib
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime";C=B/"continuation-inputs"
P=B/"publication-clone143-combined1313-native-pure-source-v1"
PAY=P/"payload";E="evidence/clone143-combined1313-native-pure-20261212";D=PAY/E
N=B/"tensor-memory-format-clone1313-qualification-v1/native"
X=B/"tensor-memory-format-clone1313-protocol-continuation-v3"
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def raw(p,h=None):
 p=Path(p);need(not p.is_symlink()and p.is_file()and p.stat().st_nlink==1,"regular immutable original: "+str(p));a=p.stat();b=p.read_bytes();z=p.stat()
 need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns),"stable complete original")
 need(len(b)==a.st_size and(h is None or sha(b)==h),"complete original bytes/pin");return b
def write(p,b,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 p.chmod(mode)
def dump(p,v):write(p,(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
P.mkdir(exist_ok=False);D.mkdir(parents=True)
prod_dirs=[T/n for n in("tensor_memory_format_clone_qualification_v1","tensor_memory_format_clone_qualification_1313_v1","tensor_memory_format_clone_qualification_1313_protocol_v2","tensor_memory_format_clone_qualification_1313_protocol_v3","tensor_memory_format_clone_view_fields_reference_v1")]
originals={};payload_origin={};censuses={}
def add(p):
 p=p.absolute();b=raw(p);row=dict(path=str(p),bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(p.stat().st_mode))
 need(str(p)not in originals or originals[str(p)]==row,"identical selected source");originals[str(p)]=row
 return b
for q in prod_dirs:
 entries=sorted(p for p in q.rglob("*")if p.is_file());need(entries,"nonempty complete production directory");censuses[str(q)]=[str(p.relative_to(q))for p in entries]
 for p in entries:
  b=add(p);rel=str(p.relative_to(R));write(PAY/rel,b,stat.S_IMODE(p.stat().st_mode));payload_origin[rel]=str(p)
# Complete top-level actual/source metadata, never a fabricated PASS for the failed original.
roots=[
 B/"tensor-memory-format-clone1313-qualification-source-v1",
 B/"tensor-memory-format-clone1313-protocol-source-v2",
 B/"tensor-memory-format-clone1313-protocol-source-v3",
 B/"tensor-memory-format-clone1313-protocol-failure-diagnosis-v1",
 B/"tensor-memory-format-clone1305-reference-v1",
 B/"tensor-memory-format-clone1305-view-fields-reference-v1",
 N,X/"native",X/"pure"]
for directory in roots:
 need(directory.is_dir(),"known actual evidence root")
 for p in sorted(directory.iterdir()):
  if p.is_file():add(p)
for p in [
 B/"tensor-memory-format-clone1313-qualification-v1/actual-native-terminal-and-output-v1.json",
 X/"actual-native-terminal-and-output-v1.json",X/"actual-pure-terminal-and-output-v1.json",
 R/"tools/tensor_objects/PROTOCOL.md",
 C/"prepare-clone1190-combined1313-native-pure-source-v1.py",
 C/"diagnose-clone1313-extra-protocol-status-v1.py",
 C/"clone1313-protocol-continuation-v2-support-draft.py",C/"clone1313-protocol-continuation-v2-support-final-draft.py",
 C/"clone1313-protocol-continuation-v2-producer-draft.json",C/"clone1313-protocol-continuation-v2-reader-draft.py",
 C/"clone1313-protocol-continuation-v2-controls-draft.py",C/"prepare-clone1313-protocol-continuation-source-v2.py",
 C/"clone1313-protocol-continuation-v3-support-draft.py",C/"prepare-clone1313-protocol-continuation-source-v3.py",
 C/"restore-clone1313-selected-source-records-v1.py",Path(__file__)]:add(p)
# All actual protocol raw streams and their referenced complete Owner files are included.
for directory in(N,X/"native"):
 for p in sorted((directory/"protocol-native").iterdir()):
  if p.is_file():add(p)
 events=[json.loads(x)for x in raw(directory/"protocol-native/owner-events.jsonl").splitlines()]
 for event in events:
  for role in("before","after"):add(directory/event[role]["path"])
# Verify actual terminal success of new protocol/pure, while retaining old failure.
def hvalue(tool):
 need(tool["isError"] is False and len(tool["content"])==1 and tool["content"][0]["type"]=="text","raw H object");return json.loads(tool["content"][0]["text"])
def terminal(path,job,state,exit_code,stdout,stderr):
 a=json.loads(raw(path));t=hvalue(a["terminal"]);o=hvalue(a["output"])
 need(a["job_id"]==t["job_id"]==o["job_id"]==job and t["state"]==state and t["exit_code"]==exit_code
  and t["output_complete"] is t["output_durable"] is t["terminal_publication_confirmed"] is True
  and t["cancelled"] is t["timed_out"] is False,"actual H terminal")
 for ch,n in(("stdout",stdout),("stderr",stderr)):
  v=o[ch];b=bytes.fromhex(v["bytes_hex"]);need(len(b)==v["size"]==v["next_offset"]==n and v["offset"]==0 and v["eof"] is True and b.decode()==v["text"],"whole original H log")
  need(t["log_bytes"][ch]==dict(seen=n,stored=n)and t["log_synced"][ch] is True and t["log_truncated"][ch] is False and t["log_errors"][ch]is None,"complete durable log")
 return t
terminal(B/"tensor-memory-format-clone1313-qualification-v1/actual-native-terminal-and-output-v1.json","1a267b8c209-10ced-b40b","failed",1,5706,1770)
terminal(X/"actual-native-terminal-and-output-v1.json","1a267d25d54-10ced-b4e4","succeeded",0,1455,0)
terminal(X/"actual-pure-terminal-and-output-v1.json","1a267d34ef4-10ced-b4eb","succeeded",0,538,0)
native=json.loads(raw(X/"native/report.json","194846f17fb74a2ed4b5734aec273464cab97acbe4c65d2f6de29b01d244bb28"))
pure=json.loads(raw(X/"pure/report.json","3e26b2157c1af8c18bdf211a849dd08729d1d5b544af6e94e023e9030b866607"))
need(pure["frames"]==26101 and pure["Owner_files"]==8386 and pure["Owner_raw_bytes"]==5860617216 and pure["original_counts"]["cases"]==1190 and pure["historical_failure_reproduced"] is True,"actual entire replay scope")
scope=dict(schema="heptatorch.clone143-selected-publication-scope.v1",source_sha256=pure["source_sha256"],functions=1313,native_sha256=pure["native_sha256"],build_sha256=pure["build_sha256"],
 independent_candidate_publication_commit="ebc061c21cc9bf9e7f8e6fda808b3b85cc0d0d22",original_job_id=pure["original_job_id"],original_job_state="failed",
 protocol_job_id=pure["protocol_job_id"],protocol_job_state="succeeded",pure_job_id="1a267d34ef4-10ced-b4eb",pure_job_state="succeeded",
 original_counts=pure["original_counts"],protocol_controls=10,frames=26101,Owner_files=8386,Owner_raw_bytes=5860617216,
 original1190_native_reexecuted=False,all_original350_refusals_unchanged=True,native_cumulative_elapsed_milliseconds=pure["original_elapsed_milliseconds"]+pure["protocol_elapsed_milliseconds"],
 native_cumulative_budget_seconds=10800,pure_budget_seconds=7200,
 full_original1190_frame_streams_archived=False,full_original1190_Owner_archives_archived=False,
 exact_original1190_results_and_full_evidence_hash_inventory_archived=True,old_failed4_and_new_protocol32_frames_and_their_Owners_archived=True,
 full_transitive_source_files_archived=False,complete_source_input_manifests_archived=True,
 whole_fixed12567_wheel_payload_archived=False,original_reference_observations_and_reports_archived=True,
 external_complete_native_roots=[str(N),str(X/"native")],external_full_custody_roots=[str(q/"reference-capsule")for q in roots if(q/"reference-capsule").is_dir()],
 full_upstream_contract_qualified=False,qualification_transferred=False,
 source_censuses=censuses)
dump(D/"scope.json",scope)
for name,p in[
 ("source-report.json",B/"tensor-memory-format-clone1313-protocol-source-v3/report.json"),
 ("native-protocol-report.json",X/"native/report.json"),("complete-pure-report.json",X/"pure/report.json"),
 ("original-failed-terminal.json",B/"tensor-memory-format-clone1313-qualification-v1/actual-native-terminal-and-output-v1.json"),
 ("protocol-terminal.json",X/"actual-native-terminal-and-output-v1.json"),("pure-terminal.json",X/"actual-pure-terminal-and-output-v1.json"),
 ("source-terminal.json",B/"tensor-memory-format-clone1313-protocol-source-v3/actual-terminal-and-output-v1.json"),
 ("source-observer-failure-terminal.json",B/"tensor-memory-format-clone1313-protocol-source-v2/actual-terminal-and-output-v1.json"),
 ("restore.py",C/"restore-clone1313-selected-source-records-v1.py"),
 ("packager.py",Path(__file__))]:
 write(D/name,raw(p));payload_origin[E+"/"+name]=str(p)
catalog=dict(schema="heptatorch.clone143-selected-original-member-catalog.v1",selection_scope=scope,files=[])
for i,(path,row)in enumerate(sorted(originals.items())):
 catalog["files"].append(dict(row,member="originals/%06d"%i))
catalograw=(json.dumps(catalog,sort_keys=True,indent=2)+"\n").encode();write(D/"archive-members.json",catalograw)
archive=D/"selected-source-and-records.tar.xz"
with tarfile.open(archive,"w:xz",format=tarfile.PAX_FORMAT,preset=6)as tar:
 def member(name,b,mode):
  t=tarfile.TarInfo(name);t.size=len(b);t.mode=mode;t.uid=t.gid=t.mtime=0;t.uname=t.gname="";tar.addfile(t,io.BytesIO(b))
 for row in catalog["files"]:
  b=raw(Path(row["path"]),row["sha256"]);need(len(b)==row["bytes"]and stat.S_IMODE(Path(row["path"]).stat().st_mode)==row["mode"],"whole original before pack");member(row["member"],b,row["mode"])
 member("MANIFEST.json",catalograw,0o644)
restorer=raw(C/"restore-clone1313-selected-source-records-v1.py","420f3da4d64327421e59d45689e23141f3e412a645101f1f195299d2c3cf721c")
ns={"__name__":"clone_selected_restore"};exec(compile(restorer,"restore.py","exec"),ns)
restored=ns["restore"](archive,D/"archive-members.json",P/"restored-selected",sha(raw(archive)),sha(catalograw))
for row in catalog["files"]:
 need(raw(P/"restored-selected"/row["member"])==raw(Path(row["path"]),row["sha256"]),"actual restored bytes equal every original")
dump(D/"roundtrip-report.json",dict(restored,all_selected_originals_recompared=True,archive_sha256=sha(raw(archive)),catalog_sha256=sha(catalograw)))
# Exact full captured inventories identify external raw evidence; no truncated summary claim.
dump(D/"external-boundary.json",dict(full_evidence_inventory_sha256=sha(raw(X/"pure/evidence-files.json")),
 full_read_files_sha256=sha(raw(X/"pure/read-files.json")),native_full_frames_and_Owner_external=True,all_selected_members=len(catalog["files"])))
binary=[];inline=[];entries=[];manifest=[]
for p in sorted(x for x in PAY.rglob("*")if x.is_file()):
 rel=str(p.relative_to(PAY));b=raw(p);mode="100755"if p.stat().st_mode&0o111 else"100644";row=dict(path=rel,bytes=len(b),sha256=sha(b),git_sha1=git(b),mode=mode,origin=payload_origin.get(rel))
 manifest.append(row);e=dict(path=rel,mode=mode,type="blob")
 if p==archive:
  e["sha"]=row["git_sha1"];binary.append(dict(e,source_path=str(p),bytes=len(b),sha256=row["sha256"],git_sha1=row["git_sha1"]))
 else:
  e["content"]=b.decode("utf-8");inline.append(e)
 entries.append(e)
dump(P/"publication-manifest.json",dict(schema="heptatorch.clone143-publication-manifest.v1",scope=scope,payload=manifest,archive=dict(path=str(archive),bytes=archive.stat().st_size,sha256=sha(raw(archive)),git_sha1=git(raw(archive))),selected_originals=len(catalog["files"]),selected_original_bytes=sum(r["bytes"]for r in catalog["files"])))
dump(P/"tree-entries.json",entries);dump(P/"inline-entries.json",inline);dump(P/"binary-entries.json",binary)
# Bounded immutable base64 transport for the one compressed object.
need(len(binary)==1 and binary[0]["bytes"]<=9000000,"one bounded metadata archive")
td=P/"binary-transport/object-0000";td.mkdir(parents=True);b=raw(archive);chunks=[]
for i,start in enumerate(range(0,len(b),45000)):
 piece=b[start:start+45000];encoded=base64.b64encode(piece);p=td/("%04d.b64"%i);write(p,encoded)
 chunks.append(dict(index=i,path=str(p),bytes=len(piece),sha256=sha(piece),base64_bytes=len(encoded),base64_sha256=sha(encoded)))
dump(td/"index.json",dict(schema="heptatorch.immutable-base64-chunks.v1",source_path=str(archive),bytes=len(b),sha256=sha(b),git_sha1=git(b),chunks=chunks))
# Small lossless metadata transport, same bounded45000 decoded chunks.
meta=P/"metadata-zlib-transport-v1";meta.mkdir()
indexes=[]
for name in("tree-entries.json","publication-manifest.json","inline-entries.json","binary-entries.json"):
 data=raw(P/name);packed=zlib.compress(data,9);rows=[];directory=meta/name;directory.mkdir()
 for i,start in enumerate(range(0,len(packed),45000)):
  chunk=packed[start:start+45000];enc=base64.b64encode(chunk);path=directory/("%04d.b64"%i);write(path,enc)
  rows.append(dict(index=i,path=str(path),bytes=len(chunk),sha256=sha(chunk),base64_bytes=len(enc),base64_sha256=sha(enc)))
 index=dict(schema="heptatorch.lossless-zlib-json-transport.v1",source_path=str(P/name),bytes=len(data),sha256=sha(data),compressed_bytes=len(packed),compressed_sha256=sha(packed),compression="zlib9",chunks=rows)
 dump(directory/"index.json",index);indexes.append(dict(name=name,path=str(directory/"index.json"),bytes=(directory/"index.json").stat().st_size,sha256=sha(raw(directory/"index.json"))))
report=dict(status="PASS_COMPLETE_SOURCE_AND_SELECTED_RECORDS_RESTORED",publication_directory=str(P),payload_files=len(manifest),production_files=sum(len(v)for v in censuses.values()),
 selected_originals=len(catalog["files"]),selected_original_bytes=sum(r["bytes"]for r in catalog["files"]),archive_bytes=len(b),archive_sha256=sha(b),archive_git_sha1=git(b),
 archive_catalog_path=str(D/"archive-members.json"),archive_catalog_sha256=sha(catalograw),manifest_sha256=sha(raw(P/"publication-manifest.json")),
 tree_entries_sha256=sha(raw(P/"tree-entries.json")),binary_entries_sha256=sha(raw(P/"binary-entries.json")),metadata_indexes=indexes,
 full_native_raw_archive_claimed=False,no_source_native_or_reference_job_reexecuted=True)
dump(P/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
