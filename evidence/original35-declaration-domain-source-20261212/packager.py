#!/usr/bin/env python3
"""Freeze completed original35 declaration-domain source; numerical tail remains separate."""
from pathlib import Path
import base64,hashlib,io,json,os,stat,sys,tarfile,zlib
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime";C=B/"continuation-inputs"
P=B/"publication-original35-declaration-domain-v2-source-complete-v1"
PAY=P/"payload";E="evidence/original35-declaration-domain-source-20261212";D=PAY/E
Q=T/"original35_activation1247_wrapped_dispatch_v2"
S=B/"original35-exact1247-wrapped-dispatch-declaration-source-v2"
V=B/"original35-rewrite-declaration-preflight-v2"
FAILED=B/"exact1247-original35-wrapped-dispatch-continuation-v1"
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
c=json.loads(add(Q/"source-contract.json","f53c15c5f49a1799dcd68f7420b21e639ccd7f466fa1f334e95189cd88394d28"))
expected=set(c["local_inputs"])|{"source-contract.json"}
entries=sorted(p for p in Q.rglob("*")if p.is_file());need({str(p.relative_to(Q))for p in entries}==expected and len(entries)==29,"whole production source directory")
censuses[str(Q)]=[str(p.relative_to(Q))for p in entries]
for path in entries:
 rel=str(path.relative_to(R));b=add(path,c["local_inputs"].get(str(path.relative_to(Q))));write(PAY/rel,b,stat.S_IMODE(path.stat().st_mode));payload_origin[rel]=str(path)
complete_evidence_census={}
for directory in(V,S):
 members=sorted(p for p in directory.rglob("*")if p.is_file());need(members,"complete finished source evidence")
 complete_evidence_census[str(directory)]=[str(p.relative_to(directory))for p in members]
 for path in members:add(path)
# All complete physical inputs actually captured by the finished source gates.
input_manifests={}
for path in(V/"report.json",S/"report.json",S/"controls/report.json",S/"controls/routes/report.json"):
 report=json.loads(add(path));need(type(report["inputs"])is dict and report["inputs"],"entire finished input manifest")
 input_manifests[str(path)]=dict(report_sha256=sha(raw(path)),paths=sorted(report["inputs"]),count=len(report["inputs"]))
 for name,row in report["inputs"].items():
  b=add(Path(name),row["sha256"]);need(len(b)==row["bytes"],"all captured input bytes physically included")
  if "mode"in row:need(stat.S_IMODE(Path(name).stat().st_mode)==row["mode"],"all captured input modes")
# Preserve actual old failure, complete outer/inner logs and their original process metadata.
failure_roots=[FAILED,FAILED/"processes",FAILED/"original35-source-preparation"]
failure_selection={}
for directory in failure_roots:
 paths=sorted(p for p in directory.iterdir()if p.is_file());failure_selection[str(directory)]=[p.name for p in paths]
 for path in paths:add(path)
for path in[
 C/"original35-b13a-original-terminal-and-output-observation-v2.json",
 C/"original35-declaration-domain-adapter-v2-payload.json",
 C/"preflight-original35-declaration-domain-v2.py",
 C/"original35-wrapped-dispatch-declaration-domain-v2-payload.json",
 C/"prepare-original35-wrapped-dispatch-declaration-domain-v2.py",
 C/"original35-declaration-domain-v2-tail-launch-manifest.json",
 C/"restore-clone1313-selected-source-records-v1.py",Path(__file__)]:add(path)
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
terminal(C/"original35-b13a-original-terminal-and-output-observation-v2.json","1a2678363fc-10ced-b13a","failed",1,7731,0)
terminal(V/"actual-terminal-and-output-v1.json","1a267e1d509-10ced-b54a","succeeded",0,351,0)
terminal(S/"actual-terminal-and-output-v1.json","1a267e7acc1-10ced-b575","succeeded",0,448,0)
sr=json.loads(raw(S/"report.json","7cb55ef4f79bca8aa74bb9023e6943b142a187132dda99e3565125d7eeb53015"))
need(sr["status"]=="PASS_ORIGINAL35_DECLARATION_PRESERVING_PREPARATION_SOURCE_ONLY"and sr["source_files"]==29
 and sr["contract_refusals"]==47 and sr["route_source_refusals"]==35 and sr["declaration_source_refusals"]==8
 and sr["native_executed"]is sr["Torch_executed"]is sr["original206_executed"]is sr["complete800_reexecuted"]is sr["qualification_transferred"]is False,"exact completed SOURCE-only scope")
scope=dict(schema="heptatorch.original35-declaration-domain-source-scope.v2",source_sha256=c["source_sha256"],native_sha256=c["native_sha256"],functions=1247,units=25,
 source_contract_sha256=sha(raw(Q/"source-contract.json")),source_censuses=censuses,complete_evidence_census=complete_evidence_census,input_manifests=input_manifests,
 all_captured_SOURCE_input_bytes_archived=True,original_declarations=24,derived_declarations=24,original_rewrite_unchanged=True,original_rewrite_derive_actually_executed=True,
 contract_refusals=47,source_route_refusals=35,source_declaration_refusals=8,old_b13a_state="failed",old_failure_reclassified=False,old_failure_top_level_and_source_logs=failure_selection,
 original_counts=c["original_counts"],original_stage_budgets=c["stage_budgets"],all_original_numerical_predicates_unchanged=True,
 original76_mode_completed_prefix_reexecuted=False,current_unique_tail_job="1a267e8bca2-10ced-b57a",
 tail_completion_in_this_package=False,tail_output_archived=False,original206_PASS_claimed=False,original35_F64_resource_native_PASS_claimed=False,
 old_full76_mode_raw_archives_included=False,all12570_reference_payload_included=False,whole_target_qualified=False,qualification_transferred=False)
dump(D/"scope.json",scope)
for name,path in[
 ("source-report.json",S/"report.json"),("source-authority.json",S/"actual-terminal-and-output-v1.json"),
 ("rewrite-preflight-report.json",V/"report.json"),("rewrite-preflight-authority.json",V/"actual-terminal-and-output-v1.json"),
 ("old-b13a-authority.json",C/"original35-b13a-original-terminal-and-output-observation-v2.json"),
 ("old-b13a-inner.stderr",FAILED/"original35-source-preparation/all206-original-inverses-and-full-validation-tree.stderr"),
 ("tail-launch-manifest.json",C/"original35-declaration-domain-v2-tail-launch-manifest.json"),
 ("restore.py",C/"restore-clone1313-selected-source-records-v1.py"),("packager.py",Path(__file__))]:
 write(D/name,raw(path));payload_origin[E+"/"+name]=str(path)
catalog=dict(schema="heptatorch.original35-declaration-domain-original-member-catalog.v2",selection_scope=scope,files=[])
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
ns={"__name__":"original35_source_records_restore"};exec(compile(restorer,"restore.py","exec"),ns)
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
dump(P/"publication-manifest.json",dict(schema="heptatorch.original35-declaration-domain-publication-manifest.v2",scope=scope,payload=manifest,archive=dict(path=str(archive),bytes=archive.stat().st_size,sha256=sha(raw(archive)),git_sha1=git(raw(archive))),selected_originals=len(catalog["files"]),selected_original_bytes=sum(r["bytes"]for r in catalog["files"])))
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
