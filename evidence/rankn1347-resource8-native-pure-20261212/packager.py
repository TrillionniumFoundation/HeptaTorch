#!/usr/bin/env python3
"""Package completed own1347 resource8 code and selected complete evidence; no product, reference, compiler or Git execution."""
from pathlib import Path
import argparse,base64,hashlib,json,os,stat,time,zlib
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime";C=B/"continuation-inputs";H=B/"tensor-rankn-geometry-draft-v1"
def need(x,m):
 if not x:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def data(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,pin=None):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode)and not p.is_symlink()and a.st_nlink==1,"regular single-link original:"+str(p));b=p.read_bytes();z=p.lstat()
 k=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode,s.st_nlink)
 need(k(a)==k(z)and len(b)==a.st_size and(pin is None or sha(b)==pin),"complete stable original:"+str(p))
 return b,stat.S_IMODE(a.st_mode)
def write(p,b,mode=0o600):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 p.chmod(mode);v,m=read(p);need(v==b and m==mode,"complete exact publication output");return p
def info(p):
 b,m=read(p);return dict(path=str(p),bytes=len(b),sha256=sha(b),git_blob_sha1=git(b),physical_mode=m)
def unpack(t):
 need(not t.get("isError",False)and len(t["content"])==1 and t["content"][0]["type"]=="text","original successful H tool text")
 return json.loads(t["content"][0]["text"])
def authority(path,job,report_pin,status_key="terminal"):
 a=json.loads(read(path)[0]);st=unpack(a[status_key]);out=unpack(a["output"]);need(a["job_id"]==st["job_id"]==out["job_id"]==job,"exact original job")
 need(st["state"]=="succeeded"and st["exit_code"]==0 and st["output_complete"]is st["output_durable"]is st["terminal_publication_confirmed"]is True and st["timed_out"]is st["cancelled"]is False,"actual authoritative original completion")
 for n in("stdout","stderr"):
  q=out[n];b=bytes.fromhex(q["bytes_hex"])
  need(q["offset"]==0 and q["next_offset"]==q["size"]==len(b)and q["text"].encode()==b and q["eof"]is True,"full original H stream")
  need(st["log_bytes"][n]==dict(seen=len(b),stored=len(b))and st["log_synced"][n]is True and st["log_truncated"][n]is False and st["log_errors"][n]is None,"all original bytes durable")
 need(out["stderr"]["size"]==0,"successful actual stderr empty")
 end=json.loads(out["stdout"]["text"].splitlines()[-1]);need(end["report_sha256"]==report_pin,"actual completion emits whole report")
 return dict(job_id=job,status="succeeded",exit_code=0,stdout_bytes=out["stdout"]["size"],stderr_bytes=0,authority=info(path))

def main(a):
 started=time.monotonic();selfraw,_=read(Path(__file__),a.expected_self_sha256)
 planraw,_=read(a.plan,a.expected_plan_sha256);plan=json.loads(planraw);P=Path(plan["output"]);E=plan["evidence_prefix"]
 need(not P.exists(),"new independent code/results publication directory")
 Q=T/"tensor_rankn_geometry_resources_v2"
 rows={};originals={};external=[];censuses={}
 def put(rel,raw,mode=0o600,origin=None,encoding="literal-UTF8"):
  pp=Path(rel);need(not pp.is_absolute()and ".."not in pp.parts and rel==pp.as_posix(),"safe publication path")
  text=raw.decode("utf-8");need(text.encode()==raw,"lossless complete UTF8 tree content")
  dest=P/"payload"/rel
  row=dict(path=rel,physical_path=str(dest),bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw),mode="100755"if mode&0o111 else"100644",physical_mode=mode,encoding=encoding)
  if origin is not None:row["origin"]=origin
  if rel in rows:
   need(read(dest)[0]==raw and rows[rel]["physical_mode"]==mode,"duplicate target is identical")
   return
  write(dest,raw,mode);rows[rel]=row
 def selected(path,rel=None,pin=None):
  path=Path(path);raw,mode=read(path,pin)
  meta=dict(path=str(path),bytes=len(raw),sha256=sha(raw),physical_mode=mode)
  need(str(path)not in originals or originals[str(path)]==meta,"same original immutable")
  originals[str(path)]=meta
  if rel is None:rel=E+"/records/"+path.relative_to(B).as_posix()
  try:raw.decode("utf-8")
  except UnicodeDecodeError:
   wrapped=dict(schema="heptatorch.inline-binary-original.v1",original=meta,data_base64=base64.b64encode(raw).decode())
   put(rel+".base64.json",data(wrapped),0o600,meta,"base64-wrapped-original")
  else:put(rel,raw,mode,meta)
  return raw
 for prod in plan["production"]:
  q=Path(prod["directory"]);need(q.is_dir()and not q.is_symlink(),"real frozen production directory")
  actual=sorted(x.name for x in q.iterdir()if x.is_file())
  expected=sorted(x["name"]for x in prod["files"])
  need(actual==expected and all(x.is_file()and not x.is_symlink()for x in q.iterdir()),"complete exact production census")
  censuses[str(q)]=expected
  for row in prod["files"]:
   raw=selected(q/row["name"],(q/row["name"]).relative_to(R).as_posix(),row["sha256"])
   need(len(raw)==row["bytes"],"complete production bytes")
  contract_name="source-contract.json"if(q/"source-contract.json").exists()else"reference-contract.json"
  c=json.loads(read(q/contract_name)[0])
  need(set(c["local_inputs"])==set(expected)-{contract_name},"whole local source contract census")
  for name,pin in c["local_inputs"].items():need(sha(read(q/name)[0])==pin,"declared local source pin")
 for row in plan["pinned_originals"]:
  raw=selected(row["path"],pin=row["sha256"])
  need("bytes"not in row or len(raw)==row["bytes"],"external original complete length")
 deriv=json.loads(read(Q/"framework-derivation.json")[0]);inverse=[]
 for i,item in enumerate(deriv["whole_module_derivations"]):
  old=item["original"];before=selected(old["path"],E+"/complete-predecessor-sources/%02d-%s"%(i,Path(old["path"]).name),old["sha256"])
  need(before==old["text"].encode()and len(before)==old["bytes"],"entire original predecessor source")
  after=read(Q/item["name"],item["after_sha256"])[0];work=after
  for edit in reversed(item["edits"]):
   x=edit["after"].encode();y=edit["before"].encode();need(work.count(x)==edit["count"],"exact entire module inverse anchor")
   work=work.replace(x,y,edit["count"])
  need(work==before,"full predecessor module recovered")
  inverse.append(dict(name=item["name"],original=originals[old["path"]],after_sha256=sha(after),edits=len(item["edits"]),whole_inverse=True))
 cap=deriv["capture_function"];capold=cap["original"]
 before=selected(capold["path"],E+"/complete-predecessor-sources/capture-original-qualify.py",capold["sha256"])
 need(before==capold["text"].encode()and cap["original_function"].encode()in before,"whole capture source and function preserved")
 after=read(Q/"capture.py")[0]
 need(after==(cap["explicit_prelude"]+cap["derived_function"]+"\n").encode()and cap["derived_function"].replace("CLIENT_SHA","witness.CLIENT")==cap["original_function"],"entire capture function inverse")
 prep=plan["preparation_complete_inverse"];before=read(prep["original"]["path"],prep["original"]["sha256"])[0];after=read(prep["after"]["path"],prep["after"]["sha256"])[0]
 need(before==prep["original"]["text"].encode()and after==prep["after"]["text"].encode(),"both complete preparation modules")
 work=after
 for edit in reversed(prep["edits"]):
  x=edit["after"].encode();need(work.count(x)==edit["count"],"complete preparation inverse anchor");work=work.replace(x,edit["before"].encode(),edit["count"])
 need(work==before,"entire failed predecessor preparation recovered")
 put(E+"/preparation-complete-inverse.json",data(prep))
 put(E+"/whole-predecessor-inverse-verification.json",data(dict(modules=inverse,capture_function_inverse=True,complete_prepare_inverse=True,no_product_executed=True)))
 srpath=H/"resource8-source-v2/report.json";nrpath=H/"resource8-native-v2/report.json";prpath=H/"resource8-pure-v2/report.json"
 sr=json.loads(read(srpath)[0]);nr=json.loads(read(nrpath)[0]);pr=json.loads(read(prpath)[0])
 actual_source=authority(H/"resource8-source-v2/actual-authority-raw-v1.json","1a26939a293-10ced-d39b",sha(read(srpath)[0]))
 actual_native=authority(H/"resource8-native-v2/actual-authority-raw-v1.json","1a2693c4a28-10ced-d3ec",sha(read(nrpath)[0]))
 actual_pure=authority(H/"resource8-pure-v2/actual-authority-raw-v1.json","1a2693e033f-10ced-d41f",sha(read(prpath)[0]))
 fail=json.loads(read(H/"resource8-source-v1/actual-authority-raw-v1.json")[0]);fst=unpack(fail["terminal"]);fout=unpack(fail["output"])
 need(fst["state"]=="failed"and fst["exit_code"]==1 and fst["job_id"]==fout["job_id"]==fail["job_id"]=="1a26937f999-10ced-d35f","old failed source remains failed")
 need(fst["output_complete"]is fst["output_durable"]is fst["terminal_publication_confirmed"]is True and fst["timed_out"]is fst["cancelled"]is False,"old failure authoritative")
 for channel in("stdout","stderr"):
  q=fout[channel];raw=bytes.fromhex(q["bytes_hex"])
  need(q["offset"]==0 and q["next_offset"]==q["size"]==len(raw)and q["text"].encode()==raw and q["eof"]is True,"complete failed source stream")
  need(fst["log_bytes"][channel]==dict(seen=len(raw),stored=len(raw))and fst["log_synced"][channel]is True and fst["log_truncated"][channel]is False and fst["log_errors"][channel]is None,"failed source durable EOF")
 need(fout["stdout"]["size"]==0 and fout["stderr"]["size"]==1214 and fout["stderr"]["text"].endswith("StopIteration\n"),"exact preserved source selector failure")
 need(sr["source_inputs"]==408 and sr["source_contract_sha256"]==plan["source_contract_sha256"]and sr["entire_seven_framework_module_inverses"]is True,"complete original actual source")
 need(sr["source_sha256"]==nr["source_sha256"]==pr["source_sha256"]==plan["source_sha256"]and nr["native_sha256"]==pr["native_sha256"]==plan["native_sha256"],"same actual source and image")
 need(nr["counts"]==pr["counts"]and nr["frames"]==pr["frames"]==2094 and pr["Owner_files"]==794 and pr["Owner_raw_bytes"]==1334661648,"whole original replay totals")
 counts=pr["counts"];need(counts==dict(cases=8,OS_resource_cases=6,actual_OOM_refusals=6,reply_capacity_refusals=2,transaction_refusals=1,pressure_successes=126,pressure_attempts=132,recovery_cases=8,Owner_audits=31,snapshots=421,full_physical_bytes_compared=67778480,full_logical_bytes_compared=336202176,large_logical_comparisons_without_wire=5,releases=401,stale_refusals=401),"all original measured counts")
 need(pr["status"]=="PASS_RESOURCE8_AND_COMPLETE_PHYSICAL_REPLAY"and nr["status"]=="PASS_RESOURCE8_SAME_PROCESS_RECOVERY_NATIVE_ONLY"and pr["maximum_copy64MiB_completely_compared"]is True and pr["complete_request_response_Owner_sequence"]is True and pr["native_or_Torch_executed"]is False,"actual exact scope")
 need(pr["allocation_failure_site_claimed"]is False and pr["other_candidate_qualification_transferred"]is False and pr["full_upstream_contract_qualified"]is False,"strict qualification boundaries")
 metadata_roots=[H/"resource8-source-v1",H/"resource8-source-v2",H/"resource8-native-v2",H/"resource8-pure-v2",H/"resource8-allocation-authority-v1",B/"rankn-geometry-resource-reference-source-v1",B/"rankn-geometry-resource-fixed-reference-v1"]
 required={"report.json","failure.json","actual-authority-raw-v1.json","source-proof.json","source-controls.json","source-input-manifest.json","observations.jsonl","actual.jsonl","native-processes.json","owner-manifest.json","original-reference-custody.json"}
 for root in metadata_roots:
  names=[]
  for f in sorted(root.iterdir()):
   if not f.is_file():continue
   names.append(f.name)
   if f.suffix.lower()in(".json",".jsonl",".txt",".md",".log")and(f.stat().st_size<=1048576 or f.name in required):
    selected(f)
   else:external.append(dict(path=str(f),reason="not selected in code/results-only increment",bytes=f.stat().st_size))
  censuses[str(root)]=names
  for f in sorted(root.iterdir()):
   if f.is_dir():external.append(dict(path=str(f),reason="whole raw/captured-input subtree reserved for separate complete archive"))
 for window in sorted((H/"resource8-native-v2").glob("native-*/resource-window")):
  need(window.is_dir()and not window.is_symlink(),"real complete resource evidence window")
  for f in sorted(window.rglob("*")):
   if f.is_file():need(f.stat().st_size<=1048576,"small OS authority file");selected(f)
 selected(Path(__file__),E+"/packager.py",a.expected_self_sha256);selected(a.plan,E+"/publication-plan.json",a.expected_plan_sha256)
 # Every selected original is read once more, with its whole hash and physical mode.
 for name,row in sorted(originals.items()):
  raw,mode=read(name,row["sha256"]);need(len(raw)==row["bytes"]and mode==row["physical_mode"],"complete selected originals stable after packaging")
 selected_catalog=sorted(originals.values(),key=lambda x:x["path"])
 put(E+"/selected-originals.json",data(dict(schema="heptatorch.resource8.selected-originals.v1",files=selected_catalog,files_count=len(selected_catalog),whole_raw_archive_included=False)))
 put(E+"/external-evidence-boundary.json",data(dict(schema="heptatorch.resource8.external-evidence.v1",included="Complete 35 local production/reference files, whole predecessor modules and inverses, complete selected reports and original H terminal/log text, exact source-input identity manifests and small OS resource-window records.",not_included="The complete native request/response streams, whole Owner binary/XZ snapshots, complete captured source input directories, installed-wheel custody files and original binary tensor reference storage remain in the frozen external roots. Full raw CAS archive and complete restore will be delivered separately. The reported actual pure replay remains qualified only for own b89a/5817.",external_roots=external,top_level_census=censuses,full_raw_restore_claimed=False,original_frames_replayed=2094,original_Owner_files_replayed=794,original_Owner_raw_bytes_replayed=1334661648)))
 claims=dict(schema="heptatorch.rankn1347.resource8.published-results.v1",status="PASS_OWN1347_RESOURCE8_NATIVE_AND_COMPLETE_PURE",source_sha256=plan["source_sha256"],native_sha256=plan["native_sha256"],source_contract_sha256=plan["source_contract_sha256"],actual_source=actual_source,actual_native=actual_native,actual_pure=actual_pure,counts=counts,frames=2094,Owner_files=794,Owner_raw_bytes=1334661648,source_inputs=408,source_controls=dict(contract_refusals=22,report_interface_refusals=226,capacity_refusals=48,inherited_contract_refusals=8,inherited_HIA_source_refusals=39),preserved_failure_job="1a26937f999-10ced-d35f",full64MiB_same_request_recovery=True,allocation_failure_site_claimed=False,reply_capacity_refusals_are_OS_OOM=False,qualification_transferred_to_other_candidate=False,whole1409_or_152_qualified=False,full_raw_archive_included=False,selected_originals_full_bytes_verified=True,no_product_execution_during_packaging=True)
 put(E+"/RESULTS.json",data(claims))
 readme="""# Own 1347: resource8 native and full replay results

This code/results increment publishes the complete 15-file resource v2 qualification, its frozen 15-file failed predecessor, the five fixed resource-reference source files, complete necessary predecessor modules and all whole-file inverse records. Candidate source is b89a3cc39b88e5575c55b318c643ed599760b25d875026b6c1406918b0e8bc94; executable is 5817ac86683f533180ee74daccb62ed74a3cd3e5ff51adae099ef57db4a50260.

The actual native execution passed all eight resource/recovery cases: six operating-system OOM refusals, two response-capacity refusals and one final-command transaction refusal. It retained the fixed 128-attempt pressure bound, 65,536-byte margin, original limits restoration, 1 MiB wire limit and 1,800-second native and reader budgets. All eight same-process recoveries passed. The original maximum 64 MiB copy was repeated with the exact failed request after restoring the original limit and its complete data was compared to the independently frozen Torch reference.

The actual pure reader consumed 2,094 complete frames and 794 whole Owner snapshots (1,334,661,648 raw bytes), replayed the original gate and all six OS evidence windows, and verified all rollback, identity, release and stale-handle predicates. No internal allocator failure site is claimed. Reply-capacity and transaction errors are separately counted and are not OS OOM.

Source v1 remains an actual failed preparation: its selector asked for a fixed-reference geometry absent from the frozen corpus. V2 selects an already recorded reference. All original cases, expected numerical words, resource formulas and runtime HIA bytes remain unchanged. Whole before/after modules and exact inverses accompany the successful actual source report.

This small publication includes complete source, selected complete reports, identity manifests, and original H authority/log text. It does not include the complete raw frame/Owner/captured-input/reference-storage archive, which will be delivered separately. See external-evidence-boundary.json for exact frozen roots and selected-originals.json for complete included-original hashes and modes. It transfers no qualification to 1409, opcode 152, another rank-N implementation or the default runtime.
"""
 put(E+"/README.md",readme.encode())
 entries=[dict(path=x["path"],mode=x["mode"],type="blob",content=read(x["physical_path"])[0].decode("utf-8"))for x in sorted(rows.values(),key=lambda x:x["path"])]
 manifest=dict(schema="heptatorch.rankn1347.resource8.code-results-manifest.v1",files=sorted(rows.values(),key=lambda x:x["path"]),files_count=len(rows),final_production_files=15,preserved_failed_production_files=15,fixed_reference_production_files=5,production_files=35,source_sha256=plan["source_sha256"],native_sha256=plan["native_sha256"],selected_original_files=len(selected_catalog),selected_original_bytes=sum(x["bytes"]for x in selected_catalog),whole_module_inverses=len(inverse),all_files_inline=True,full_raw_archive_included=False,full_raw_restore_claimed=False,Git_tree_commit_ref_created=False)
 for name,value in(("publication-manifest.json",manifest),("tree-entries.json",entries),("inline-entries.json",entries),("binary-entries.json",[])):write(P/name,data(value))
 # Local complete roundtrip of every inline tree entry; no Git API is used.
 for e in entries:
  raw=e["content"].encode();r=rows[e["path"]];need(len(raw)==r["bytes"]and sha(raw)==r["sha256"]and git(raw)==r["git_blob_sha1"],"whole inline raw/Git hash roundtrip")
 metadata=[]
 for label in("publication-manifest.json","tree-entries.json","binary-entries.json"):
  original,_=read(P/label);packed=zlib.compress(original,9);d=P/"metadata-zlib-transport-v1"/label;d.mkdir(parents=True);chunks=[]
  for i,at in enumerate(range(0,len(packed),45000)):
   piece=packed[at:at+45000];encoded=base64.b64encode(piece);f=d/("chunk-%04d.b64"%i);write(f,encoded)
   chunks.append(dict(path=str(f),bytes=len(encoded),sha256=sha(encoded),decoded_bytes=len(piece),decoded_sha256=sha(piece)))
  need(zlib.decompress(b"".join(base64.b64decode(read(x["path"])[0],validate=True)for x in chunks))==original,"complete compressed metadata roundtrip")
  ix=dict(schema="heptatorch.complete-text-zlib-transport.v1",path=str(P/label),bytes=len(original),sha256=sha(original),zlib_bytes=len(packed),zlib_sha256=sha(packed),chunks=chunks);write(d/"index.json",data(ix));metadata.append(info(d/"index.json"))
 write(P/"metadata-zlib-transport-v1/report.json",data(dict(schema="heptatorch.metadata-transports.v1",indices=metadata)))
 result=dict(status="PASS_COMPLETE_RESOURCE8_CODE_AND_SELECTED_ACTUAL_RESULTS_PACKET_ONLY",production_files=35,final_production_files=15,preserved_failed_production_files=15,fixed_reference_production_files=5,payload_files=len(rows),binary_files=0,selected_original_files=len(selected_catalog),selected_original_bytes=manifest["selected_original_bytes"],source_sha256=plan["source_sha256"],native_sha256=plan["native_sha256"],manifest=info(P/"publication-manifest.json"),tree_entries=info(P/"tree-entries.json"),metadata_transport=info(P/"metadata-zlib-transport-v1/report.json"),all_inline_bytes_and_git_hashes_verified=True,selected_originals_complete_rechecked=True,full_raw_archive_included=False,full_raw_restore_claimed=False,no_product_or_Torch_or_Git_execution=True,seconds=time.monotonic()-started)
 write(P/"report.json",data(result));print(json.dumps(dict(status=result["status"],payload_files=len(rows),production_files=35,binary_files=0,report_sha256=sha(read(P/"report.json")[0]),manifest_sha256=result["manifest"]["sha256"],tree_entries_sha256=result["tree_entries"]["sha256"]),sort_keys=True),flush=True)
if __name__=="__main__":
 ap=argparse.ArgumentParser();ap.add_argument("--expected-self-sha256",required=True);ap.add_argument("--plan",type=Path,required=True);ap.add_argument("--expected-plan-sha256",required=True);main(ap.parse_args())
