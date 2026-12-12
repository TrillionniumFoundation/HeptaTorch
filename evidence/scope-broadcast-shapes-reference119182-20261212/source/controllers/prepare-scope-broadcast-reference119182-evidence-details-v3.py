#!/usr/bin/env python3
"""Freeze full previously executed broadcast evidence and extract byte-exact boundary details."""
from pathlib import Path
import copy,hashlib,itertools,json,os,stat
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");C=B/"continuation-inputs"
PUB=B/"publication-scope-broadcast-shapes-reference119182-v1";O=PUB/"package-details-v3"
Q=B/"HeptaTorch/tools/current_runtime/tensor_rankn_broadcast_shapes_reference_v1"
PRE=B/"rankn-broadcast-shapes-reference-source-preparation-v1";REF=B/"rankn-broadcast-shapes-fixed-reference-v1";MODEL=B/"rankn-checked-broadcast-shape-model-v1";CMP=B/"rankn-broadcast-shapes-official-comparison-v1"
WATCH={}
def need(v,m):
 if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def js(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,h=None,mode=None):
 p=Path(p);s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"ordinary complete input "+str(p))
 for q in(p,*p.parents):need(not q.is_symlink(),"no input link")
 raw=p.read_bytes();z=p.lstat();ident=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_nlink,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
 need(ident(s)==ident(z)and len(raw)==s.st_size,"stable complete input")
 row=dict(path=str(p),bytes=len(raw),mode=stat.S_IMODE(s.st_mode),sha256=sha(raw),git_blob_sha1=git(raw))
 need((h is None or row["sha256"]==h)and(mode is None or row["mode"]==mode),"frozen bytes/mode "+str(p))
 need(str(p)not in WATCH or WATCH[str(p)]==row,"same complete physical input");WATCH[str(p)]=row
 return raw
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 p.chmod(0o600)
def load(p,h=None):return json.loads(read(p,h))
def tool_body(x):
 need(isinstance(x,dict),"raw authority object")
 if "content"not in x:return x
 need(x.get("isError")is not True,"successful original H response");texts=[v["text"]for v in x["content"]if v.get("type")=="text"];need(len(texts)==1,"one raw H text")
 return json.loads(texts[0])
def inverse(before,after,operations):
 x=before
 for edit in operations:
  a=edit["before"].encode();b=edit["after"].encode();n=edit.get("count",1)
  need(x.count(a)==n,"exact forward sites");x=x.replace(a,b,n)
 need(x==after,"whole actual forward bytes")
 for edit in reversed(operations):
  a=edit["before"].encode();b=edit["after"].encode();n=edit.get("count",1)
  need(x.count(b)==n,"exact inverse sites");x=x.replace(b,a,n)
 need(x==before,"whole actual inverse bytes")
def main():
 need(not O.exists(),"new details only");O.mkdir()
 inventory=load(PUB/"inventory-v1/inventory.json","236fa3281b91b9153f694224856426c03a6c7a8cba8efd64f6a6f92dbb1cb90f")
 for row in inventory["files"]:
  need(len(read(row["path"],row["sha256"],row["mode"]))==row["bytes"],"entire initial inventory")
 for root,files in inventory["roots"].items():
  actual={str(p)for p in Path(root).rglob("*")if p.is_file()}
  need(actual==set(files),"exact original directory census "+root)
 # Recover all actually captured program inputs under their original absolute names.
 sources=load(REF/"source-input-manifest.json")
 for path,row in sources.items():
  raw=read(path,row["sha256"],row["mode"]);need(len(raw)==row["bytes"]and raw==read(REF/row["snapshot"],row["sha256"]),"complete recorded original/source snapshot")
 for invpath in(MODEL/"input-inventory.json",PRE/"input-inventory.json",CMP/"input-inventory.json"):
  for path,row in load(invpath).items():need(len(read(path,row["sha256"],row["mode"]))==row["bytes"],"complete original controller inventory")
 # Whole source controller derivations, without executing the original controllers.
 d=load(Q/"reference-derivation.json");before=read(d["parent"]["path"],d["parent"]["sha256"]);after=read(Q/"reference.py",d["after"]["sha256"])
 need(before==d["complete_before"].encode()and after==d["complete_after"].encode(),"both complete reference versions");inverse(before,after,d["operations"])
 md=load(C/"model-rankn-checked-broadcast-shape-v1-derivation.json")
 old_model=read(C/"model-rankn-checked-broadcast-offset-v1.py",md["original_controller_sha256"]);new_model=read(C/"model-rankn-checked-broadcast-shape-v1.py",md["new_controller_sha256"]);inverse(old_model,new_model,md["operations"])
 read(C/"rankn-checked-broadcast-offset-v1.hepta","04047061b832daac0ba0f048d0204bc2e14b5da23ed850de8acef011926b2aaa")
 pd=load(C/"prepare-rankn-broadcast-shapes-reference-v2-derivation.json")
 pold=read(pd["old"]["path"],pd["old"]["sha256"]);pnew=read(pd["new"]["path"],pd["new"]["sha256"])
 need(pold==pd["complete_before"].encode()and pnew==pd["complete_after"].encode(),"complete unexecuted/corrected preparer versions")
 inverse(pold,pnew,[dict(before=pd["before"],after=pd["after"])])
 need(pd["original_v1_never_launched"]is True,"do not invent a v1 process failure")
 write(O/"complete-controller-inverses.json",js(dict(status="PASS_THREE_COMPLETE_CONTROLLER_BYTE_INVERSES_ONLY",
  reference=dict(before=sha(before),after=sha(after),edits=len(d["operations"])),case_model=dict(before=sha(old_model),after=sha(new_model),edits=len(md["operations"])),
  preparer=dict(before=sha(pold),after=sha(pnew),edits=1,original_v1_never_launched=True),controllers_executed=False)))
 # Validate all four previously completed raw authoritative terminals and complete original streams.
 authorities=[]
 for root,job,key in[(PRE,"1a2684c07f4-10ced-bbc1","SOURCE"),(REF,"1a2684cb81a-10ced-bbd7","FIXED_TORCH"),(CMP,"1a2684f9397-10ced-bc44","COMPARISON"),(MODEL,"1a26843b0a0-10ced-bac6","ACTUAL_HIA_MODEL")]:
  path=root/"actual-authority-raw-v1.json";a=load(path);st=tool_body(a.get("status",a.get("terminal")));output_key="output"if root==MODEL else"complete_output";need(output_key in a and ("complete_output"if root==MODEL else"output")not in a,"one exact known raw output field");out=tool_body(a[output_key])
  need(st["job_id"]==out["job_id"]==job and st["state"]=="succeeded"and st["exit_code"]==0 and st["terminal_publication_confirmed"]is True and st["output_complete"]is True and st["output_durable"]is True and st["timed_out"]is False and st["cancelled"]is False,"actual complete original terminal "+key)
  for stream in("stdout","stderr"):
   row=out[stream];raw=bytes.fromhex(row["bytes_hex"])
   need(raw==row["text"].encode()and row["offset"]==0 and row["next_offset"]==row["size"]==len(raw)and row["eof"]is True,"whole raw original stream")
   need(st["log_bytes"][stream]["seen"]==st["log_bytes"][stream]["stored"]==len(raw)and st["log_synced"][stream]is True and st["log_truncated"][stream]is False and st["log_errors"][stream]is None,"complete durable original stream")
   write(O/"actual-streams"/(key.lower()+"."+stream),raw)
  need(out["stderr"]["size"]==0,"zero original stderr")
  authorities.append(dict(stage=key,job_id=job,path=str(path),sha256=WATCH[str(path)]["sha256"],bytes=WATCH[str(path)]["bytes"],stdout=out["stdout"]["size"],stderr=0,actual_state="succeeded",actual_exit_code=0))
 write(O/"actual-terminal-summary.json",js(authorities))
 # Byte-exact subsets of existing observations/model/comparisons; no new numeric oracles.
 handles={}
 for group in("unsigned251","rank-abi4"):
  for role in("official","hia","comparison"):handles[(group,role)]=(O/(group+"-"+role+".jsonl")).open("xb")
 selected={x:[]for x in("unsigned251","rank-abi4")};outside=[];samples={};counts={};total=0
 with (REF/"observations.jsonl").open("rb")as rf,(MODEL/"results.jsonl").open("rb")as mf,(CMP/"comparisons.jsonl").open("rb")as cf:
  for i,lines in enumerate(itertools.zip_longest(rf,mf,cf)):
   need(all(x is not None and x.endswith(b"\n")for x in lines),"complete three original streams")
   rb,mb,cb=lines;r=json.loads(rb);m=json.loads(mb);v=json.loads(cb);kind=v["classification"];values=v["actual_helper_output_words"]
   need(r["spec"]["index"]==m["case"]==v["case"]==i and v["reference_line_sha256"]==sha(rb[:-1])and v["model_line_sha256"]==sha(mb[:-1]),"whole original line binding")
   counts[kind]=counts.get(kind,0)+1;total+=1
   if kind not in samples or(kind=="MATCHING_SHAPE"and values):samples[kind]=(i,m,r)
   groups=[]
   if not r["input_domains"]["dimensions_within_signed64"]:groups.append("unsigned251")
   if kind=="OUTSIDE_HIA_RANK_ABI":groups.append("rank-abi4")
   if r["status"]=="SUCCESS"and not all(r["output_tensor_domain"].values()):outside.append(i)
   for group in groups:
    for role,raw in(("official",rb),("hia",mb),("comparison",cb)):handles[(group,role)].write(raw)
    selected[group].append(dict(case=i,classification=kind,official_line_sha256=sha(rb),hia_line_sha256=sha(mb),comparison_line_sha256=sha(cb),official_line_bytes=len(rb),hia_line_bytes=len(mb),comparison_line_bytes=len(cb)))
 for f in handles.values():f.close()
 need(total==119182 and counts=={"MATCHING_SHAPE":27757,"MATCHING_REFUSAL":91421,"OUTSIDE_HIA_RANK_ABI":4}and len(selected["unsigned251"])==251 and len(selected["rank-abi4"])==4 and len(outside)==292,"exact complete original domains")
 write(O/"unsigned251-full-detail-index.json",js(dict(schema="verbatim-existing-line-subset.v1",cases=selected["unsigned251"],line_hash_includes_original_LF=True,matching_shape=sum(x["classification"]=="MATCHING_SHAPE"for x in selected["unsigned251"]),matching_refusal=sum(x["classification"]=="MATCHING_REFUSAL"for x in selected["unsigned251"]),fresh_execution=False)))
 write(O/"rank-abi4-full-detail-index.json",js(dict(schema="verbatim-existing-line-subset.v1",cases=selected["rank-abi4"],line_hash_includes_original_LF=True,fresh_execution=False)))
 write(O/"accepted-shapes-outside-tensor-policy292.json",js(dict(cases=outside,note="Shape-only observations, not Tensor allocation/numel/Storage admission.")))
 # Preserve concrete complete inputs for the exact ten originally executed source controls.
 material=load(C/"prepare-rankn-broadcast-shapes-reference-v1-material.json")
 source_mutations=[
 ("truncated-corpus",lambda x:x.update(expected_cases=119181)),
 ("domain-filter-enabled",lambda x:x["policy"].update(no_case_filtering=False)),
 ("candidate-expected-results-enabled",lambda x:x["policy"].update(no_expected_output_from_HIA=False)),
 ("changed-reference",lambda x:x["sources"].update({"reference.py":x["sources"]["reference.py"]+"# changed\n"})),
 ("changed-original-cases",lambda x:x["sources"].update({"source_cases_model.py":x["sources"]["source_cases_model.py"].replace("range(5)","range(4)",1)})),
 ("missing-local-source",lambda x:x["sources"].pop("original-reference.py")),
 ("wrong-parent-pin",lambda x:x["parent"].update(sha256="0"*64)),
 ("wrong-model-pin",lambda x:x["model"].update(sha256="0"*64)),
 ("inverse-op-removed",lambda x:x["reference_operations"].pop()),
 ("inverse-op-changed",lambda x:x["reference_operations"][0].update(after="changed"))]
 receipts=load(PRE/"source-controls.json");need([r["label"]for r in receipts]==[x[0]for x in source_mutations],"same original ten controls")
 for (label,mutate),receipt in zip(source_mutations,receipts):
  changed=copy.deepcopy(material);mutate(changed)
  write(O/"source-control-complete-inputs"/(label+".json"),js(dict(canonical_material_object_sha256=sha(js(material)),original_material_file_sha256=WATCH[str(C/"prepare-rankn-broadcast-shapes-reference-v1-material.json")]["sha256"],actual_original_receipt=receipt,mutated_complete_material=changed,reconstructed_without_control_reexecution=True)))
 mutations=[
 ("wrong-case-ordinal","MATCHING_SHAPE",lambda m,r:m.update(case=m["case"]+1)),
 ("changed-input-shape","MATCHING_SHAPE",lambda m,r:m["left_shape"].append(1)),
 ("missing-written-word","MATCHING_SHAPE",lambda m,r:m["writes"].pop()),
 ("wrong-actual-output-word","MATCHING_SHAPE",lambda m,r:m["writes"][0].__setitem__(1,m["writes"][0][1]+1)),
 ("wrong-output-address","MATCHING_SHAPE",lambda m,r:m["writes"][0].__setitem__(0,32760)),
 ("wrong-Torch-output-word","MATCHING_SHAPE",lambda m,r:r["output"].__setitem__(0,r["output"][0]+1)),
 ("write-during-refusal","MATCHING_REFUSAL",lambda m,r:m["writes"].append([32768,1])),
 ("refusal-claimed-success","MATCHING_REFUSAL",lambda m,r:r.update(status="SUCCESS")),
 ("invalid-rank-read","OUTSIDE_HIA_RANK_ABI",lambda m,r:m["reads"].append(8192)),
 ("invalid-rank-accepted","OUTSIDE_HIA_RANK_ABI",lambda m,r:m.update(actual=1)),
 ("guard-state-changed","MATCHING_SHAPE",lambda m,r:m.update(complete_guarded_state_equal=False)),
 ("Torch-inputs-mutated","MATCHING_SHAPE",lambda m,r:r.update(input_arrays_unchanged=False))]
 receipts=load(CMP/"readback-controls.json");need([r["label"]for r in receipts]==[x[0]for x in mutations],"same original twelve controls")
 for(label,which,mutate),receipt in zip(mutations,receipts):
  i,m,r=copy.deepcopy(samples[which]);old=dict(case=i,model=copy.deepcopy(m),official_reference=copy.deepcopy(r));mutate(m,r)
  write(O/"readback-control-complete-inputs"/(label+".json"),js(dict(complete_before=old,complete_after=dict(case=i,model=m,official_reference=r),actual_original_receipt=receipt,reconstructed_without_control_reexecution=True)))
 # Include all preparation programs and exact inventory authority as publication provenance.
 for p in(PUB/"package-details-v2/actual-authority-raw-v1.json",PUB/"package-details-v2/complete-controller-inverses.json",C/"prepare-scope-broadcast-reference119182-evidence-details-v2.py",C/"prepare-scope-broadcast-reference119182-evidence-details-v3-derivation.json",C/"prepare-scope-broadcast-reference119182-evidence-details-v1.py",C/"prepare-scope-broadcast-reference119182-evidence-details-v2-derivation.json",C/"scope-broadcast-evidence-details-bfd4-unobserved-fence-v1.json",C/"inventory-scope-broadcast-reference119182-publication-v1.py",PUB/"inventory-v1/actual-authority-raw-v1.json",Path(__file__),C/"restore-scope-broadcast-reference119182-v1.py"):read(p)
 for path,row in list(WATCH.items()):read(path,row["sha256"],row["mode"])
 write(O/"original-files.json",js(dict(schema="scope.broadcast.complete-frozen-physical-inputs.v1",files=list(sorted(WATCH.values(),key=lambda x:x["path"])),roots=inventory["roots"])))
 report=dict(status="PASS_COMPLETE_EVIDENCE_DETAILS_AND_BYTE_INVERSES_ONLY",original_files=len(WATCH),original_bytes=sum(v["bytes"]for v in WATCH.values()),cases=total,counts=counts,unsigned_cases=251,rank_ABI_cases=4,tensor_policy_outside_cases=292,
  original_source_controls=10,original_readback_controls=12,original_HIA_semantic_controls=20,source_control_inputs_fully_preserved=True,readback_control_inputs_fully_preserved=True,all_original_bytes_and_modes_unchanged=True,
  Torch_executed=False,HIA_executed=False,native_executed=False,controls_reexecuted=False,installed_custody_manifests_retained=[12567,12567],original_provenance_checks_retained=11)
 write(O/"report.json",js(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
