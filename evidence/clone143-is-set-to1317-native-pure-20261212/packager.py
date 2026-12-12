#!/usr/bin/env python3
"""Publish complete clone143/1317 source and selected immutable native/pure records."""
from pathlib import Path
import base64,hashlib,io,json,lzma,os,stat,sys,tarfile,zlib
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime";C=B/"continuation-inputs"
P=B/"publication-clone143-is-set-to1317-native-pure-source-v1"
PAY=P/"payload";E="evidence/clone143-is-set-to1317-native-pure-20261212";D=PAY/E
Q=T/"tensor_memory_format_clone_qualification_1317_v1"
S=B/"tensor-memory-format-clone1317-source-v1"
O=B/"tensor-memory-format-clone1317-qualification-v1"
N=O/"native";U=O/"pure"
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
originals={};payload_origin={};censuses={}
def add(p,pin=None):
 p=Path(p).absolute();b=raw(p,pin);row=dict(path=str(p),bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(p.stat().st_mode))
 need(str(p)not in originals or originals[str(p)]==row,"one immutable selected original");originals[str(p)]=row;return b

c=json.loads(add(Q/"source-contract.json","5b77f7b8b973c9da140703eaa7998801f5f2631fd1ae54f5a24b58104a2ab60a"))
expected=set(c["local_inputs"])|{"source-contract.json"}
entries=sorted(p for p in Q.rglob("*")if p.is_file());need({str(p.relative_to(Q))for p in entries}==expected and len(entries)==61,"whole61 production source directory")
censuses[str(Q)]=[str(p.relative_to(Q))for p in entries]
for path in entries:
 rel=str(path.relative_to(R));b=add(path,c["local_inputs"].get(str(path.relative_to(Q))));write(PAY/rel,b,stat.S_IMODE(path.stat().st_mode));payload_origin[rel]=str(path)
complete_evidence_census={}
for directory in(S,U):
 members=sorted(p for p in directory.rglob("*")if p.is_file());need(members,"complete finished source/pure evidence")
 complete_evidence_census[str(directory)]=[str(p.relative_to(directory))for p in members]
 for path in members:add(path)
native_metadata=sorted(p for p in N.iterdir()if p.is_file())
for path in native_metadata:add(path)
for path in sorted(p for p in O.iterdir()if p.is_file()):add(path)
# All extra protocol original streams and their complete referenced Owner archives are included.
protocol=N/"protocol-native"
protocol_files=sorted(p for p in protocol.iterdir()if p.is_file())
for path in protocol_files:add(path)
events=[json.loads(x)for x in raw(protocol/"owner-events.jsonl").splitlines()]
need(len(events)==32 and [r["frame"]for r in events]==list(range(1,33)),"all actual extra protocol frames")
owner_manifest=json.loads(raw(N/"owner-manifest.json"));protocol_owners={}
for event in events:
 for side in("before","after"):
  row=event[side];stored=owner_manifest["files"][row["sha256"]]
  need(stored["path"]==row["path"]and stored["sha256"]==row["sha256"],"exact protocol Owner reference")
  packed=add(N/stored["path"],stored["compressed_sha256"]);expanded=lzma.decompress(packed)
  need(len(packed)==stored["compressed_bytes"]and len(expanded)==stored["bytes"]and sha(expanded)==stored["sha256"],"whole actual protocol Owner archive")
  protocol_owners[stored["sha256"]]=stored
for path in[
 C/"prepare-clone1431317-full1190-payload-v1.json",
 C/"prepare-clone1431317-full1190-source-v1.py",
 C/"restore-clone1313-selected-source-records-v1.py",
 B/"tensor-memory-format-clone1313-qualification-v1/actual-native-terminal-and-output-v1.json",
 B/"tensor-memory-format-clone1313-qualification-v1/native/failure.json",
 R/"tools/tensor_objects/PROTOCOL.md",Path(__file__)]:add(path)
def hvalue(tool):
 need(tool["isError"]is False and len(tool["content"])==1 and tool["content"][0]["type"]=="text","complete raw H tool object")
 return json.loads(tool["content"][0]["text"])
def terminal(path,job,state,code,stdout,stderr):
 envelope=json.loads(add(path));t=hvalue(envelope["terminal"]);o=hvalue(envelope["output"])
 need(envelope["job_id"]==t["job_id"]==o["job_id"]==job and t["state"]==state and t["exit_code"]==code
  and t["output_complete"]is t["output_durable"]is t["terminal_publication_confirmed"]is True
  and t["timed_out"]is t["cancelled"]is False,"actual original source/failure terminal")
 for ch,n in(("stdout",stdout),("stderr",stderr)):
  v=o[ch];b=bytes.fromhex(v["bytes_hex"]);need(len(b)==v["size"]==v["next_offset"]==n and v["offset"]==0 and v["eof"]is True and b.decode()==v["text"],"complete actual H output bytes")
  need(t["log_bytes"][ch]==dict(seen=n,stored=n)and t["log_synced"][ch]is True and t["log_truncated"][ch]is False and t["log_errors"][ch]is None,"whole durable output")

terminal(S/"actual-terminal-and-output-v1.json","1a267fda7ec-10ced-b61d","succeeded",0,1695,0)
terminal(O/"actual-native-terminal-and-output-v1.json","1a267fe6a7c-10ced-b622","succeeded",0,6139,0)
terminal(O/"actual-pure-terminal-and-output-v1.json","1a26800180b-10ced-b62a","succeeded",0,427,0)
terminal(B/"tensor-memory-format-clone1313-qualification-v1/actual-native-terminal-and-output-v1.json","1a267b8c209-10ced-b40b","failed",1,5706,1770)
need(sha(raw(B/"tensor-memory-format-clone1313-qualification-v1/native/failure.json"))=="41e6c5c9bccea56a9d53250baec590b082c3f4402ad537a6c7672a52276de59a","complete preserved old failure")
sr=json.loads(raw(S/"report.json","563d8a78a59bddc54147fc8922b4f2b755d259693d3b2bea98e28cf103b2b7cc"))
nr=json.loads(raw(N/"report.json","12794316c4326a392e706a8e10dd5e56b48a25f8b6c32cc8d63af42fc90dff6f"))
pr=json.loads(raw(U/"report.json","baf775f2cf6616608dd37a4a65dd52cf43eb88a8079dc5c592d489f3181a25e0"))
need(sr["status"]=="PASS_CLONE1431317_COMPLETE_SOURCE_AND_ORIGINAL59_PLUS12_CONTROLS_ONLY"and sr["production_files"]==61 and not sr["native_executed"]and not sr["Torch_executed"],"exact source-only preparation scope")
need(nr["status"]=="PASS_ORIGINAL1190_AND_TEN_PROTOCOL_CONTROLS"and nr["source_sha256"]==c["source_sha256"]and nr["native_sha256"]==c["native_sha256"]and nr["source_contract_sha256"]==sha(raw(Q/"source-contract.json")),"exact new candidate actual1190 identity")
need(pr["status"]=="PASS_ORIGINAL1190_AND_COMPLETE_PHYSICAL_REPLAY"and pr["source_sha256"]==c["source_sha256"]and pr["native_sha256"]==c["native_sha256"]and pr["native_report_sha256"]==sha(raw(N/"report.json"))and pr["counts"]==nr["counts"],"whole same-candidate actual/pure counters")
need(pr["cases"]==1190 and pr["frames"]==nr["frames"]==26097 and pr["processes"]==nr["native_processes"]==76 and pr["Owner_files"]==8382 and pr["Owner_raw_bytes"]==5858520144 and pr["refusals"]==360,"complete actual replay population")
for key,value in dict(cases=1190,success=840,rejected=350,backward_calls=240,output_mutations=840,protocol_refusals=10,release_checks=1190).items():need(nr["counts"][key]==value,"exact original count")
scope=dict(schema="heptatorch.clone1431317-selected-native-pure-scope.v1",source_sha256=c["source_sha256"],native_sha256=c["native_sha256"],functions=1317,source_contract_sha256=sha(raw(Q/"source-contract.json")),
 source_censuses=censuses,complete_evidence_census=complete_evidence_census,complete_native_top_level_files=[p.name for p in native_metadata],
 source_input_manifests={str(path):dict(bytes=path.stat().st_size,sha256=sha(raw(path)))for path in(S/"source-input-manifest.json",N/"source-input-manifest.json",U/"read-files.json")},
 all_captured_SOURCE_input_bytes_archived=False,complete_input_identity_manifests_archived=True,
 actual_counts=nr["counts"],actual_frames=26097,actual_processes=76,pure_Owner_files=8382,pure_Owner_raw_bytes=5858520144,
 full1190_frame_and_Owner_payload_included=False,all12567_wheel_payload_included=False,
 complete_extra_protocol_frames_included=32,complete_extra_protocol_Owner_archives=sorted(protocol_owners),
 original_native_budget_seconds=10800,original_pure_budget_seconds=7200,actual_native_seconds=nr["seconds"],all_original_numerical_predicates_unchanged=True,
 snapshot_fields=15,original_reference_regenerated=False,old_b40b_state="failed",old_failure_reclassified=False,
 other_candidate_qualification_transferred=False,whole_target_qualified=False)
dump(D/"scope.json",scope)
for name,path in[
 ("source-report.json",S/"report.json"),("source-authority.json",S/"actual-terminal-and-output-v1.json"),
 ("native-report.json",N/"report.json"),("native-authority.json",O/"actual-native-terminal-and-output-v1.json"),
 ("pure-report.json",U/"report.json"),("pure-authority.json",O/"actual-pure-terminal-and-output-v1.json"),
 ("historical-b40b-authority.json",B/"tensor-memory-format-clone1313-qualification-v1/actual-native-terminal-and-output-v1.json"),
 ("public-protocol.md",R/"tools/tensor_objects/PROTOCOL.md"),
 ("restore.py",C/"restore-clone1313-selected-source-records-v1.py"),("packager.py",Path(__file__))]:
 write(D/name,raw(path));payload_origin[E+"/"+name]=str(path)
catalog=dict(schema="heptatorch.clone1431317-selected-original-member-catalog.v1",selection_scope=scope,files=[])
for i,(path,row)in enumerate(sorted(originals.items())):catalog["files"].append(dict(row,member="originals/%06d"%i))
catalograw=(json.dumps(catalog,sort_keys=True,indent=2)+"\n").encode();write(D/"archive-members.json",catalograw)
archive=D/"selected-source-and-records.tar.xz"
with tarfile.open(archive,"w:xz",format=tarfile.PAX_FORMAT,preset=6)as tar:
 def member(name,b,mode):
  entry=tarfile.TarInfo(name);entry.size=len(b);entry.mode=mode;entry.uid=entry.gid=entry.mtime=0;entry.uname=entry.gname="";tar.addfile(entry,io.BytesIO(b))
 for row in catalog["files"]:
  b=raw(Path(row["path"]),row["sha256"]);need(len(b)==row["bytes"]and stat.S_IMODE(Path(row["path"]).stat().st_mode)==row["mode"],"all original bytes and modes unchanged");member(row["member"],b,row["mode"])
 member("MANIFEST.json",catalograw,0o644)
restorer=raw(C/"restore-clone1313-selected-source-records-v1.py","420f3da4d64327421e59d45689e23141f3e412a645101f1f195299d2c3cf721c")
ns={"__name__":"clone1317_selected_records_restore"};exec(compile(restorer,"restore.py","exec"),ns)
restored=ns["restore"](archive,D/"archive-members.json",P/"restored-selected",sha(raw(archive)),sha(catalograw))
for row in catalog["files"]:
 need(raw(P/"restored-selected"/row["member"])==raw(Path(row["path"]),row["sha256"]),"every restored original recompared byte for byte")
dump(D/"roundtrip-report.json",dict(restored,all_selected_originals_recompared=True,archive_sha256=sha(raw(archive)),catalog_sha256=sha(catalograw)))
binary=[];inline=[];entries=[];manifest=[]
for p in sorted(x for x in PAY.rglob("*")if x.is_file()):
 rel=str(p.relative_to(PAY));b=raw(p);mode="100755"if p.stat().st_mode&0o111 else"100644";row=dict(path=rel,bytes=len(b),sha256=sha(b),git_sha1=git(b),mode=mode,origin=payload_origin.get(rel))
 manifest.append(row);e=dict(path=rel,mode=mode,type="blob")
 if p==archive:
  e["sha"]=row["git_sha1"];binary.append(dict(e,source_path=str(p),bytes=len(b),sha256=row["sha256"],git_sha1=row["git_sha1"]))
 else:
  e["content"]=b.decode("utf-8");inline.append(e)
 entries.append(e)
dump(P/"publication-manifest.json",dict(schema="heptatorch.clone1431317-publication-manifest.v1",scope=scope,payload=manifest,archive=dict(path=str(archive),bytes=archive.stat().st_size,sha256=sha(raw(archive)),git_sha1=git(raw(archive))),selected_originals=len(catalog["files"]),selected_original_bytes=sum(r["bytes"]for r in catalog["files"])))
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
