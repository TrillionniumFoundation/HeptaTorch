#!/usr/bin/env python3
"""Prepare a strict code/results increment; the large archive stays explicitly external."""
import hashlib,json,stat,zlib,base64,sys
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
P=B/"publication-softmax-backward1300-source-native-history-v1"
O=B/"publication-softmax1300-code-main-increment-v1"
OLD="evidence/softmax-backward1300-source-native-history-20261211/"
E="evidence/softmax-backward1300-code-native-main-20261211/"
PROD="tools/current_runtime/softmax_backward_exact1300_v1/"
README="# Exact Softmax / Softmin backward: 1300-function HIA code and original main results\n\nThis increment publishes the complete HIA source, each complete source derivation, and the actual original main-native reports for source `f72d34c17c40737d243a61c7165932598bb04ca00e6f370461ef3f86790bbad9`. It is a code-and-results increment. The separately prepared complete physical archive is not included or claimed to be downloadable in this commit.\n\n## Result and implementation\n\nThe original fixed 1,576-case main loop passed on this source's own image `bff495287eb438477296b6610995678ba260779ed0f70e90c6531d4da3a042da`: 2,592 backward calls, 136 refusal checks, 99 native processes, 64,374 physical frames including 198 initialization frames, 30,831 complete Owners, 242,188 value words, 12,928 capability and physical-read checks, and 5,888 audit checks. Actual job `1a2671a90c6-10ced-ad54` exited 0 with 6,987 complete stdout bytes and no stderr; both streams are durable and complete. Numerical execution took 172.429613 seconds.\n\nThe code makes F32 backward addition, multiplication, reduction order and fused multiply-add operand selection agree with the fixed AVX2 single-thread reference. It includes the complete vector, multiplication-order, serial-tail and nonlast-axis derivations. The final nonlast change affects the nonlast Softmax accumulation and adds one private FMA helper; all other 1,298 bodies are unchanged from its 1,299-function parent. The original fused arithmetic implementation and the original gate, session, reference inputs and numerical assertions remain pinned.\n\n## Preserved failures and physical evidence\n\nThe vector and multiplication-order candidates' original failures at case 171, and the serial candidate's original failure at case 428, remain in the actual reports with their full authoritative terminal/output receipts. Those outcomes are not relabeled as passing.\n\nEvery included file has been checked against its complete physical bytes and the original prepared packet. The object/image, native physical-validation and original-input reports are included as records. The much larger original frame, Owner, four-image and object archive remains an explicitly external dependency for now. Its independently restored local archive contains 49,909 files / 661,646,025 bytes; its identity is recorded in `external-archive.json`. The source and reports in this increment can be reviewed without that archive; full physical restoration additionally requires those external bytes.\n\n## Scope\n\nThis result covers the complete original main loop for this exact source and image. It does not claim the separate 40 Saved-alias cases, 110 lifecycle cases, independent numerical pure replay, a new full800 source admission, two independent cold builds, resource gates, or qualification of the later retainTrue composition. Canonical default source and full-contract closure counts remain unchanged. Internal function count is not a PyTorch API completion count. The overall PyTorch rewrite remains incomplete.\n\nProduction source: `tools/current_runtime/softmax_backward_exact1300_v1/`.\nActual reports and complete publication input identities are under this evidence directory.\n"
WATCH={}
def sha(b):return hashlib.sha256(b).hexdigest()
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def need(v,m):
 if not v:raise ValueError(m)
def bind(path,pin=None):
 path=Path(path);a=path.lstat();b=path.read_bytes();z=path.lstat()
 sig=lambda q:(q.st_dev,q.st_ino,q.st_mode,q.st_nlink,q.st_size,q.st_mtime_ns,q.st_ctime_ns)
 need(path.is_absolute()and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode)and a.st_nlink==1 and sig(a)==sig(z)and len(b)==a.st_size and(pin is None or sha(b)==pin),"entire stable pinned input "+str(path))
 row=dict(bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(a.st_mode))
 need(str(path)not in WATCH or WATCH[str(path)]==row,"unchanged full input")
 WATCH[str(path)]=row
 return b
def write(path,b):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(b)
def main():
 O.mkdir(exist_ok=False);bind(Path(__file__).resolve())
 manifest= json.loads(bind(P/"manifest.json","0a7a83c37b9d70c9c493e53bc45c62942d229d20a7d5f4b9cc88bb05b7eb23ff"))
 tree=json.loads(bind(P/"tree-entries.json","5297a0355d43ae5a93c9c3990562a5b67d246788b5193c1b0b6104dc2656819c"))
 report=json.loads(bind(P/"report.json","e438178f9371b4da3d5da58f732d15761eaadfc641eff1fb17568d7d389f381f"))
 need(isinstance(tree,list)and len(tree)==len(manifest["files"])==111,"entire original packet census")
 by={x["path"]:x for x in tree};need(len(by)==111,"unique complete original paths")
 selected=[]
 extras={"all104-objects-and-four-images.json","complete-native-physical-validation.json","full-original-input-identities.json","production-map.json","raw-evidence-locations.json"}
 for row in manifest["files"]:
  raw=bind(row["physical_path"],row["sha256"]);entry=by[row["path"]]
  need(len(raw)==row["bytes"]and git(raw)==row["git_blob_sha1"]and entry["mode"]==row["mode"]and entry["type"]=="blob","original whole leaf identity")
  if "content"in entry:need(entry["content"].encode()==raw,"original inline entire bytes")
  else:need(entry["sha"]==git(raw),"original external blob identity")
  path=row["path"]
  if path==PROD+"README.md"or path in (OLD+"README.md",OLD+"RESULTS.md"):continue
  if path.startswith(PROD)or path.startswith(OLD+"actual/")or(path.startswith(OLD)and path[len(OLD):]in extras):
   selected.append((E+path[len(OLD):]if path.startswith(OLD)else path,raw))

 data=dict(selected)
 main=json.loads(data[E+"actual/nonlast1300/main-native-v1/report.json"])
 need(main["status"]=="PASS_ALL_ORIGINAL1576_SOFTMIN_MAIN_NATIVE_PREDICATES_ONLY"and main["selected_original_indexes"]==list(range(1576))and main["native_frames"]==64374
      and main["native_processes"]==99 and main["owner_snapshots"]==30831 and main["all_original_predicates_unchanged"]is True
      and main["pure_readback_completed"]is False and main["whole800_source_seal"]is False and main["two_cold_qualification"]is False,"exact original main result and scope")
 need(sha(data[PROD+"aggregate.hepta"])==main["source_sha256"]==report["source_sha256"],"whole actual production source")
 aa=json.loads(data[E+"actual/nonlast1300/main-native-v1/actual-authority-raw-v1.json"])
 def one(key):
  a=aa[key];need(a["isError"]is False,"successful original authority call");v=[x["text"]for x in a["content"]if x["type"]=="text"];need(len(v)==1,"single complete raw authority");return json.loads(v[0])
 terminal=one("status_raw_call_tool_result");output=one("output_raw_call_tool_result")
 need(terminal["job_id"]==output["job_id"]=="1a2671a90c6-10ced-ad54"and terminal["state"]=="succeeded"and terminal["exit_code"]==0 and terminal["output_complete"]is True and terminal["output_durable"]is True and not terminal["timed_out"]and not terminal["cancelled"],"actual successful main authority")
 for key in ("stdout","stderr"):
  x=output[key];raw=bytes.fromhex(x["bytes_hex"])
  need(x["offset"]==0 and x["eof"]is True and x["size"]==x["next_offset"]==len(raw)and raw==x["text"].encode()and terminal["log_bytes"][key]["seen"]==terminal["log_bytes"][key]["stored"]==len(raw)and terminal["log_errors"][key]is None and not terminal["log_truncated"][key]and terminal["log_synced"][key]is True,"full actual raw main streams")
 need(output["stdout"]["size"]==6987 and output["stderr"]["size"]==0,"entire exact main output extent")
 last=json.loads(output["stdout"]["text"].splitlines()[-1])
 need(last=={k:main[k]for k in ("native_frames","native_processes","native_sha256","selected_original_cases","source_sha256","status")},"actual emitted result equals complete report")
 external=dict(schema="heptatorch.explicit-external-native-evidence.v1",included_in_this_increment=False,archive_uploaded_or_available_claimed=False,original_packet=str(P),original_packet_manifest_sha256=sha((P/"manifest.json").read_bytes()),archive_bytes=report["archive_bytes"],archive_sha256=report["archive_sha256"],original_files=report["original_files"],original_bytes=report["original_bytes"],parts=report["parts"],complete_catalog=[x for x in report["binary_objects"]if x["path"].endswith("complete-members.json.xz")],source_and_results_included=True,full_raw_replay_requires_external_archive=True)
 data[E+"external-archive.json"]=enc(external)
 for name in (E+"README.md",E+"RESULTS.md",PROD+"README.md"):data[name]=README.encode()
 data[E+"packager.py"]=bind(Path(__file__).resolve())
 data[E+"publication-inputs.json"]=enc(WATCH)
 leaves=[];entries=[]
 for name,raw in sorted(data.items()):
  path=O/"payload"/name;write(path,raw);need(bind(path,sha(raw))==raw,"complete published leaf roundtrip")
  leaves.append(dict(path=name,mode="100644",bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw),physical_path=str(path),physical_mode=stat.S_IMODE(path.stat().st_mode)))
  entries.append(dict(path=name,mode="100644",type="blob",content=raw.decode()))
 mf=enc(dict(schema="heptatorch.softmax1300.code-main-increment.v1",scope="complete_source_and_original_main_results_only",external_archive_included=False,files=leaves))
 tr=enc(entries);write(O/"manifest.json",mf);write(O/"tree-entries.json",tr)
 comp=zlib.compress(tr,9);d=O/"zlib-transport-v1/softmax1300-code-tree";d.mkdir(parents=True);chunks=[]
 for i,offset in enumerate(range(0,len(comp),45000)):
  piece=comp[offset:offset+45000];encoded=base64.b64encode(piece);name="chunk-%04d.txt"%i;write(d/name,encoded)
  chunks.append(dict(path=name,bytes=len(encoded),sha256=sha(encoded),raw_bytes=len(piece),raw_sha256=sha(piece)))
 idx=enc(dict(label="softmax1300-code-tree",original_path=str(O/"tree-entries.json"),original_bytes=len(tr),original_sha256=sha(tr),compressed_bytes=len(comp),compressed_sha256=sha(comp),chunks=chunks));write(d/"index.json",idx)
 result=dict(status="PASS_PREPARED_COMPLETE_HIA1300_SOURCE_AND_ORIGINAL1576_MAIN_RESULTS_ONLY",payload_files=len(leaves),production_files=sum(x["path"].startswith(PROD)for x in leaves),payload_bytes=sum(x["bytes"]for x in leaves),manifest_sha256=sha(mf),tree_entries_sha256=sha(tr),source_sha256=main["source_sha256"],native_sha256=main["native_sha256"],source_original_main_cases=1576,external_archive_included=False,full_pytorch_rewrite_complete=False)
 write(O/"report.json",enc(result));print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()
