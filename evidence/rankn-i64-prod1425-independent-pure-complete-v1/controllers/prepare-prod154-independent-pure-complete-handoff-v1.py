#!/usr/bin/env python3
"""Complete16 pure154 SOURCE and actual replay with immutable external80 lineage."""
from pathlib import Path
import argparse,base64,hashlib,importlib.util,json,stat,sys,zlib
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");C=B/"continuation-inputs"
Q=B/"HeptaTorch/tools/current_runtime/rankn_i64_prod_pure_v1"
O=B/"publication-rankn-i64-prod1425-independent-pure-complete-v1"
def need(v,m):
 if not v:raise AssertionError(m)
def sha(x):return hashlib.sha256(x).hexdigest()
def js(x):return(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def stable(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,"single regular input")
 raw=p.read_bytes();b=p.lstat()
 need((a.st_dev,a.st_ino,a.st_size,a.st_mode,a.st_mtime_ns,a.st_ctime_ns)==(b.st_dev,b.st_ino,b.st_size,b.st_mode,b.st_mtime_ns,b.st_ctime_ns)and len(raw)==a.st_size,"whole stable file")
 raw.decode();return raw,stat.S_IMODE(a.st_mode)
def write(p,raw,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(raw)
 p.chmod(mode)
def verify_pure_actual(a):
 report_raw,_=stable(B/"rankn-i64-prod1425-pure-qualification-recovery-v1/report.json")
 authority_raw,_=stable(B/"rankn-i64-prod1425-pure-recovery-authority-v1/actual-authority-raw-v1.json")
 need(sha(report_raw)==a.expected_pure_report_sha256 and sha(authority_raw)==a.expected_pure_authority_sha256,"exact full actual pure result/authority")
 report=json.loads(report_raw);authority=json.loads(authority_raw)
 need(authority["schema"]=="heptatorch.original-H-authority.v1"and authority["job_id"]=="1a269e927d7-10ced-e509","exact actual pure job")
 eraw,_=stable(Q/"evidence.py");need(sha(eraw)=="3d9e0048dc0c5416efa9882a83d5c6a8e2898d43b43391ce807d02307af3087a","whole original decoder")
 spec=importlib.util.spec_from_file_location("prod154_pack_complete_H",Q/"evidence.py");E=importlib.util.module_from_spec(spec)
 sys.modules[spec.name]=E;exec(compile(eraw,str(Q/"evidence.py"),"exec",dont_inherit=True,optimize=0),E.__dict__)
 state,streams=E.complete_h_authority(authority["terminal_raw"],authority["output_pages_raw"],authority["job_id"])
 E.verify_actual_launch(authority["launch_raw"],authority["job_id"],authority["request"])
 intent_raw,_=stable(C/"launch-prod154-independent-pure-recovery-v1-intent.json")
 need(sha(intent_raw)=="2d236e64312a6531fe85adbdc462ad805245f799dbfdb96cafdc3f529d4ff795","whole approved recovery intent")
 intent=json.loads(intent_raw);need(js(authority["request"])==js(intent["request"]),"entire actual recovery request")
 need(streams["stderr"]==b""and json.loads(streams["stdout"].splitlines()[-1])==report,"complete durable pure EOF and full emitted report")
 need(report["status"]=="PASS_COMPLETE43100_REPLAY_AND_ALL_PHYSICAL_EVIDENCE"
  and report["pure_contract_sha256"]=="368c550a50d0b0851f9f2427db3818632feda0cdfcf69b1cb2581750934c9f6e"
  and report["actual_native_job_id"]=="1a269bf5cb8-10ced-e172"
  and report["native_processes"]==1493 and report["record_files"]==19550
  and report["counts"]["cases"]==43100 and report["counts"]["success"]==29672 and report["counts"]["rejected"]==13428
  and report["counts"]["by_error_type"]=={"IndexError":11936,"TypeError":1492}
  and report["counts"]["protocol_refusals"]==154 and report["counts"]["late_failure_transactions"]==8
  and report["native_executed_here"]is False and report["Torch_executed_here"]is False
  and report["HIA_interpreter_used"]is False,"all actual complete independent pure scope")
 for name,pin in (("root-reviewed-prod154-independent-pure-v1.json","d087917870f06b78b84208ed40b3d2431a7422e051f327c83824af6cdd95fd66"),
                  ("root-reviewed-prod154-independent-pure-formal-recovery-v1.json","cb6dc73e052230e8649d7bb8919b0717a77e3b0ccc688106b81aa81553dd0126")):
  r,_=stable(C/name);need(sha(r)==pin,"whole original root approval")
 r,_=stable(B/"rankn-i64-prod1425-pure-authority-v1/e490-formal-retirement-raw-v1.json")
 need(sha(r)=="35d5c26cd5ffd3822a0aae3eb23c4c4cdb809de6db0f879cee3c5580e9ae2529","full formal fence original receipt")
 fence=E.unpack_raw_tool(json.loads(r)["retirement_result_raw"])
 need(fence["job_id"]=="1a269df7594-10ced-e490"and fence["future_original_launch_fenced"]is True
  and fence["historical_execution_outcome"]=="unknown"and fence["retirement_publication_confirmed"]is True,
  "formal original fence and historical unknown retained")
 return report
def main(a):
 need(not O.exists(),"new complete source/pure handoff");pure_report=verify_pure_actual(a)
 cr,cm=stable(Q/"source-contract.json");need(sha(cr)=="368c550a50d0b0851f9f2427db3818632feda0cdfcf69b1cb2581750934c9f6e","actual pure154 contract")
 c=json.loads(cr);files={};external=[];root="tools/current_runtime/rankn_i64_prod_pure_v1";ev="evidence/rankn-i64-prod1425-independent-pure-complete-v1"
 def add(path,logical):
  raw,mode=stable(path);need(logical not in files,"unique publication path");files[logical]=(raw,mode,path)
 need({p.relative_to(Q).as_posix()for p in Q.rglob("*")if p.is_file()}==set(c["local_inputs"])|{"source-contract.json"},"complete16 source census")
 for name,row in c["local_inputs"].items():
  raw,mode=stable(Q/name);need(row==dict(bytes=len(raw),sha256=sha(raw),mode=mode),"complete new source bytes/mode")
  files[root+"/"+name]=(raw,mode,Q/name)
 files[root+"/source-contract.json"]=(cr,cm,Q/"source-contract.json");need(len(files)==16,"all16 actual production files")
 for name in ("prepare-prod154-independent-pure-v1.py","prepare-prod154-independent-pure-v1-input.json",
              "launch-rankn-i64-prod1425-full43100-pure-v1-intent.json","launch-rankn-i64-prod1425-full43100-pure-v1-derivation.json",
              "launch-prod154-independent-pure-recovery-v1-intent.json","launch-prod154-independent-pure-recovery-v1-derivation.json",
              "root-reviewed-prod154-independent-pure-v1.json","root-reviewed-prod154-independent-pure-formal-recovery-v1.json",
              "prepare-prod154-independent-pure-source-handoff-v1.py","prepare-prod154-independent-pure-source-handoff-v1-derivation.json",
              "prepare-prod154120-source-review-handoff-v1.py","prepare-prod154-independent-pure-complete-handoff-v1.py",
              "prepare-prod154-independent-pure-complete-handoff-v1-derivation.json"):
  add(C/name,ev+"/controllers/"+name)
 for directory in ("rankn-i64-prod1425-pure-preparation-v1","rankn-i64-prod1425-pure-source-controls-v1",
                   "rankn-i64-prod1425-pure-authority-v1","rankn-i64-prod1425-pure-recovery-authority-v1",
                   "rankn-i64-prod1425-pure-qualification-recovery-v1"):
  for p in sorted((B/directory).rglob("*")):
   if not p.is_file():continue
   raw,mode=stable(p);relative=p.relative_to(B/directory).as_posix()
   if len(raw)>262144:external.append(dict(path=str(p),bytes=len(raw),sha256=sha(raw),mode=mode,reason="large complete source observation, physically retained and explicitly bound"))
   else:files[ev+"/actual/"+directory+"/"+relative]=(raw,mode,p)
 d=json.loads((Q/"full-file-derivation.json").read_bytes())
 for name,row in d["parent_files"].items():
  p=Path(c["parent_source_root"])/name;raw,mode=stable(p)
  need(row==dict(bytes=len(raw),sha256=sha(raw),mode=mode),"complete immutable80 dependency")
  external.append(dict(path=str(p),repository_path="tools/current_runtime/rankn_i64_argextrema_pure_v2/"+name,**row,reason="complete immutable predecessor80 dependency; no qualification transferred"))
 producer=B/"HeptaTorch/tools/current_runtime/rankn_i64_prod_qualification_v2"
 for name,row in json.loads((Q/"producer-full-census.json").read_bytes()).items():
  p=producer/name;raw,mode=stable(p);need(row==dict(bytes=len(raw),sha256=sha(raw),mode=mode),"complete120 actual producer dependency")
  external.append(dict(path=str(p),repository_path="tools/current_runtime/rankn_i64_prod_qualification_v2/"+name,**row,reason="complete published120 actual producer dependency"))
 for key,row in c["historical_source_controls"].items():
  if type(row)is not dict:continue
  p=Path(row["path"]);raw,mode=stable(p);need(len(raw)==row["bytes"]and sha(raw)==row["sha256"],"historical302 whole actual evidence")
  external.append(dict(path=str(p),bytes=len(raw),sha256=sha(raw),mode=mode,reason="historical302 actual SOURCE; no new execution"))
 record=Path(c["native_record_directory"])
 for name,pin in (("report.json",c["native_report_sha256"]),("records.json",None)):
  raw,mode=stable(record/name);need(pin is None or sha(raw)==pin,"native full report/census identity")
  external.append(dict(path=str(record/name),bytes=len(raw),sha256=sha(raw),mode=mode,reason="sealed e172 records remain external; full19550 census, no physical raw CAS duplicated"))
 authority=Path(c["authority_directory"])/"actual-authority-raw-v1.json";raw,mode=stable(authority)
 need(sha(raw)==c["native_actual_authority_sha256"],"whole external native authority")
 external.append(dict(path=str(authority),bytes=len(raw),sha256=sha(raw),mode=mode,reason="original H authority external to immutable native records"))
 readme=("# Independent pure154 implementation and completed actual replay\n\n"
 "All16 new production files are present. The full80 predecessor remains a mandatory immutable repository dependency, "
 "with every byte/mode rechecked and whole80/37/25 inverse verified. Decoder, replay, boundary and transport are unchanged full files. "
 "The entire reader has a25-edit complete inverse. All120 actual producer files and modes are bound.\n\n"
 "Actual e3be installed the source and independently enumerated the fixed43100 reference/1492 geometries/3044 successful batches. "
 "Actual SOURCE e3e7 then passed231 new provenance, whole-request, execution-boundary and denominator refusals. "
 "Historical302 controls are bound to the actual dd8d records but were not executed again. "
 "The full e172 native request was checked against its root-reviewed intent, including idempotency key, budgets, environment and complete argv. "
 "The strict external authority and all19550 record members plus exact report/catalog were checked without replaying numerical records.\n\n"
 "The original43100 population,29672 successes,11936 IndexError/status2,1492 TypeError/status7,17 snapshot fields,154 protocol controls "
 "and8 late failures are unchanged. The planned independent pure run retains7200 seconds,8GiB andCPU100. "
 "This publication includes the actual e509 independent pure recovery, which reconstructed all43100 cases,1493 children,22675 frames and88859 complete Owner observations,10584 CAS objects and19550 records. All17 fields, error-class mappings, complete native report and physical inputs matched. "
 "The original e490 launch remains historically unknown; its future original launch was formally fenced, without claiming past rollback or process quiescence. Only output directory and idempotency key changed in the approved recovery request. All16 sources stayed unchanged. The original unknown, retirement, both root approvals and full request inverses are retained. Pure executed no native/Torch/HIA interpreter. "
 "No OOM or full upstream qualification is claimed. Large native CAS/frame/Owner artifacts and full input observations remain explicit external dependencies.\n").encode()
 files[ev+"/README.md"]=(readme,0o644,None)
 files[ev+"/external-identities.json"]=(js(dict(schema="heptatorch.prod154.pure-source-external-identities.v1",
  files=external,producer_published_commit="aa94d30fcfe34d108e93491a536a63ac0df8358d",parent_complete_files=80,
  native_records_included=False,independent_pure_result_included=True)),0o644,None)
 O.mkdir();entries=[];manifest=[]
 for path,(raw,mode,physical)in sorted(files.items()):
  git=hashlib.sha1(("blob "+str(len(raw))+"\0").encode()+raw).hexdigest()
  entries.append(dict(path=path,mode="100755"if mode&0o111 else"100644",type="blob",content=raw.decode()))
  manifest.append(dict(path=path,bytes=len(raw),sha256=sha(raw),git_blob_sha1=git,mode="100755"if mode&0o111 else"100644",physical_mode=mode,physical_path=str(physical)if physical else None))
  write(O/"payload"/path,raw,mode);write(O/"restored"/path,raw,mode)
  for base in("payload","restored"):
   rr,rm=stable(O/base/path);need(rr==raw and rm==mode,"full source-only byte/mode restore")
 for path,(raw,mode,physical)in files.items():
  if physical:need(stable(physical)==(raw,mode),"all actual sources unchanged")
 tree=js(entries);man=js(dict(schema="heptatorch.publication.complete-utf8-files.v1",files=manifest,production_files=16,external_identities=len(external)))
 write(O/"tree-entries.json",tree);write(O/"manifest.json",man);transport=[]
 for name,raw in(("tree-entries",tree),("manifest",man)):
  packed=zlib.compress(raw,9);chunks=[]
  for index,off in enumerate(range(0,len(packed),45000)):
   part=packed[off:off+45000];text=base64.b64encode(part);path=O/"transport"/name/("part-%04d.txt"%index);write(path,text)
   chunks.append(dict(index=index,path=str(path),raw_bytes=len(part),raw_sha256=sha(part),text_bytes=len(text),text_sha256=sha(text)))
  need(zlib.decompress(packed)==raw,"full transport inverse")
  record=dict(schema="heptatorch.zlib-text-transport.v1",original=dict(path=str(O/(name+".json")),bytes=len(raw),sha256=sha(raw)),compressed=dict(bytes=len(packed),sha256=sha(packed)),chunks=chunks)
  index_path=O/"transport"/name/"index.json";idx=js(record);write(index_path,idx);transport.append(dict(name=name,path=str(index_path),bytes=len(idx),sha256=sha(idx)))
 write(O/"transport-indexes.json",js(transport))
 report=dict(schema="heptatorch.prod154.independent-pure-complete-handoff.v1",status="PASS_COMPLETE16_SOURCE_ACTUAL_PURE_AND_FULL_BYTES_MODES_RESTORE_ONLY",
  production_files=16,payload_files=len(files),selected_bytes=sum(len(v[0])for v in files.values()),external_files=len(external),
  source_contract_sha256=sha(cr),tree=dict(bytes=len(tree),sha256=sha(tree)),manifest=dict(bytes=len(man),sha256=sha(man)),transport=transport,
  actual_source_job_id="1a269d5f062-10ced-e3e7",new_source_controls=231,historical302_reexecuted=0,
  native_executed=False,Torch_executed=False,packager_numerical_records_replayed=False,native_records_included=False,independent_pure_result_included=True,
  actual_pure_job_id="1a269e927d7-10ced-e509",actual_pure_report_sha256=a.expected_pure_report_sha256,
  actual_pure_authority_sha256=a.expected_pure_authority_sha256,actual_pure_counts=pure_report["counts"],
  original_e490_historical_execution_unknown=True,original_e490_future_launch_fenced=True)
 write(O/"report.json",js(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--expected-pure-report-sha256",required=True)
 p.add_argument("--expected-pure-authority-sha256",required=True);main(p.parse_args())
