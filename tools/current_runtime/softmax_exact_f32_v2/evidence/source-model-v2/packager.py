#!/usr/bin/env python3
"""Publish frozen production and selected evidence; no qualification reruns."""
import base64,hashlib,io,json,lzma,stat,subprocess,sys,tarfile
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime"
O=B/"publication-softmax1247-source-model-increment-v1";PAY=O/"payload";E=Path("tools/current_runtime/softmax_exact_f32_v2/evidence/source-model-v2")
SOURCE="241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6"
INV=B/"softmax1247-publication-inventory-v2/report.json";INV_SHA="39af4f3b9c6030d8fbdcbd53f356932dde70c9e64009b225d81a139ef1aea2ef"
CHECK=B/"continuation-inputs/softmax1247-publication-evidence-checkpoint-v1.json"
RESULTS="# Exact F32 Softmax 1247: source and model evidence\n\nThis increment publishes 91 complete production files: 34 in softmax_exact_f32_v2 and 57 in its strict serialized protocol parent. The candidate is 241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6, with 1247 complete functions. It has no native qualification in this publication.\n\n## Actual results on the same source\n\n| Model | Complete fixed scope | Actual result |\n|---|---|---|\n| Geometry and protocol | Five geometries; 205 full HIA frames with metadata, complete Owner and owned-reference checks | PASS |\n| Saved and lifetime | 40 Saved-alias cases plus 110 lifecycle cases | PASS |\n| Forward matrix | 1576 ordered cases: 1440 successful forwards and 136 exact dimension refusals | PASS |\n| Axis semantics | 36 cases plus one actual wrong-branch semantic refusal | PASS |\n\nThe 1576 entry is a forward and refusal matrix, not a complete backward matrix. The four reports, actual H terminals and complete stdout/stderr are published. Their 69 enumerated original input files are archived. HIA interpreter results remain separate from native ELF execution.\n\n## Implementation scope\n\nWire 140 mode 0 avoids graph history while preserving input requires_grad; mode 1 follows the ordinary operation. Wire 141 supports only the recorded same-canonical-edge domain, returns correctly owned seed aliases and does not accumulate public .grad. It does not implement the full torch.autograd.grad API. Saved geometry comes from the actual saved/private source.\n\nThe mathematical layer changes four complete bodies and adds 14 private helpers. Original global add/sub/mul/div/exp helpers and LogSoftmax operation 21 remain unchanged. This is an actual mathematical change to admitted Softmax/Softmin paths; complete before/after bodies and normalization inverses are retained.\n\nLast-axis selection uses normalized axis + 1 == effective rank. Reductions, invalid cases and NaN operand order are bound to fixed official source and the physically checked AVX2 library. Full-vector and partial-tail multiply operands differ in that image. The bounded matrices do not claim every possible float or NaN-payload combination.\n\n## Source evidence\n\nThe strict 1233 parent whole-800 seal completed in job 8ed8; its proof and input manifest are archived. Current local controls actually passed 46 damaged sources, 92 production refusals and 32 separate receipt refusals.\n\nThis increment does not include the terminal of candidate SOURCE job 1a2654939e4-10ced-9428, a cold build or a native result. Combined cold must execute 1030 variants/2060 production refusals: 861 + 65 + 58 + 46, with original 111 exactly once. All original budgets remain explicit.\n\n## Preserved failures\n\nOriginal 8bfd and 8c90 parser failures include complete launch identities, terminals and streams. The serialization correction removes 16 inter-function line feeds, has a complete inverse, and preserves all 1233 function bodies. Short job suffixes are not unique identities.\n\nInstaller 93b4 failed before new production writes on the __debug__and lexical typo. The failed source and full inverse to successful 93d0 are retained. Observer failure 911d used the wrong Softmax wire. The earlier 1576 report's 418 failures include 136 observer status mismatches and 282 mathematical word mismatches; they are not all labeled HIA defects. Original expectations and strict comparisons are unchanged.\n\n## Archive boundary\n\ncomplete-members.json enumerates every selected original by path, size, physical mode and SHA256. archive-index.json binds ordered deterministic CAS parts. restore.py verifies the exact member census and restores every selected original; the packager compares all restored bytes and modes with the unchanged originals.\n\nThe archive includes complete production, enumerated model inputs/reports, source inverses, parser/installer evidence and parent seal proof/manifest. It does NOT include all per-case output directories or every historic parent-800 snapshot. Their physical roots are explicit in scope.json; no upload or complete-run archive claim is made for them. The 440280512-byte official Torch library and existing pinned repository ancestors remain external dependencies.\n\nPackaging restarts no numerical run, source qualification, compiler or native process. Root alone owns commits and refs.\n"
def need(v,m):
 if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def js(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,pin=None):
 p=Path(p);a=p.lstat();raw=p.read_bytes();z=p.lstat();key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(p.is_absolute() and p.resolve(strict=True)==p and stat.S_ISREG(a.st_mode) and a.st_nlink==1 and key(a)==key(z) and len(raw)==a.st_size and(pin is None or sha(raw)==pin),"complete stable original "+str(p));return raw,stat.S_IMODE(a.st_mode)
def write(p,raw,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(raw)
 p.chmod(mode)
def save(p,v):write(p,js(v))
def authority(t_raw,o_raw,job):
 t=json.loads(t_raw);o=json.loads(o_raw)
 need(t["job_id"]==o["job_id"]==job and t["state"]in("succeeded","failed") and type(t["exit_code"])is int and(t["exit_code"]==0)==(t["state"]=="succeeded"),"exact terminal")
 need(t["output_complete"] and t["output_durable"] and t["terminal_publication_confirmed"] and not t["timed_out"] and not t["cancelled"],"complete terminal")
 for k in("stdout","stderr"):
  row=o[k];raw=bytes.fromhex(row["bytes_hex"])
  need(raw==row["text"].encode() and row["offset"]==0 and row["next_offset"]==row["size"]==len(raw) and row["eof"] and t["log_bytes"][k]==dict(seen=len(raw),stored=len(raw)) and t["log_synced"][k] and not t["log_truncated"][k] and t["log_errors"][k]is None,"entire original streams")
 return t
def main():
 need(sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize,"pure packaging")
 O.mkdir(parents=True,exist_ok=False);PAY.mkdir();inventory=json.loads(read(INV,INV_SHA)[0]);originals={};payload_sources={}
 def add(p,pin=None,role="support"):
  p=Path(p);raw,mode=read(p,pin)
  if str(p)in originals:
   need(originals[str(p)]["raw"]==raw and originals[str(p)]["mode"]==mode,"one original identity");originals[str(p)]["roles"].add(role)
  else:originals[str(p)]=dict(raw=raw,mode=mode,roles={role})
  return raw
 def publish(rel,raw,mode=0o644,source_path=None):
  need(not rel.is_absolute() and ".."not in rel.parts,"safe repository path");write(PAY/rel,raw,mode)
  if source_path is not None:payload_sources[rel.as_posix()]=str(source_path)
 def copy(rel,p,pin=None,role="direct evidence"):
  raw=add(p,pin,role);publish(rel,raw,originals[str(Path(p))]["mode"],p)
 need(inventory["production_files"]==91 and inventory["model_input_files"]==69,"exact packages and model maps")
 for path,row in inventory["production"].items():
  raw=add(Path(row["path"]),row["sha256"],"production");need(len(raw)==row["bytes"] and originals[row["path"]]["mode"]==row["mode"],"full production identity");publish(Path(path),raw,row["mode"],row["path"])
 for path,row in inventory["model_evidence"].items():
  raw=add(Path(path),row["sha256"],"complete model input");need(len(raw)==row["bytes"] and originals[path]["mode"]==row["mode"],"whole model input")
 need(sum(len(x["raw"])for x in originals.values()if"production"in x["roles"])==845554,"all production bytes")
 models=json.loads(add(T/"softmax_exact_f32_v2/source-models.json","2a69a63b33875966aa053791ea51c54c5535b926041483ffe89f0bd6e9a0b25a"))
 for role,row in models["roles"].items():
  for kind in("report","terminal","output"):
   doc=row[kind];copy(E/"models"/(role+"-"+kind+".json"),Path(doc["path"]),doc["sha256"])
  authority(add(Path(row["terminal"]["path"])),add(Path(row["output"]["path"])),row["job_id"])
 official=json.loads(add(T/"softmax_exact_f32_v2/official-evidence.json","05103e625713edb56c6019ced9d58cb30f452922a9cf096dfa63c998f28746fc"))
 for row in official["documents"]+[official["terminal"],official["output"]]:add(Path(row["path"]),row["sha256"],"official machine evidence")
 for row in official["source_files"].values():add(Path(row["document"]["path"]),row["document"]["sha256"],"official source")
 for n in("report.json","operand-order-review.json","function-27.asm"):copy(E/"official-machine"/n,B/"softmax-fixed-avx2-lastdim-disassembly-v1"/n)
 for dirname in("softmax-exact-formal-install-v2","softmax-exact-formal-install-v3","softmin-protocol-canonical-source-v1","softmin-protocol-canonical-source-v1/sealed","softmin-protocol-strict-serialization-v2"):
  for row in inventory["known_directories"][dirname]:add(B/dirname/row["name"],role="closed source-stage evidence")
 for dirname in("softmin_autograd_protocol_v2","softmin_autograd_protocol_v2_formal"):
  c=json.loads(add(T/dirname/"source-contract.json",role="original refused envelope"))
  for n,pin in c["local_inputs"].items():add(T/dirname/n,pin,"original refused inputs")
 for dirname,pin in(("softmin-autograd-protocol-draft-v2","ca97b9fc21a28a2e6cf8bd3fe6b53c92f68ba79c5f23ba667bb29f3b6a8137ea"),("softmax-normalization-draft-v1","da2a9974906d5ffb55d370ad96796ab2a11c53c12420ced7e8693f4e53ef34c9")):add(B/dirname/"aggregate.hepta",pin,"pre-serialization source")
 extras=["install-softmin-protocol-v2-formal-source-v1.py","install-softmin-protocol-v2-format-source-v1.py","canonicalize-softmin-protocol-source-v1.py","canonicalize-softmin-protocol-source-v2.py","install-softmin-canonical-source-v1.py","softmin-canonical-project-package-v1.json","softmax-exact-formal-framework-preparation-v1.json","softmax-exact-formal-framework-preparation-v2.json","softmax-exact-formal-framework-preparation-v3.json","install-softmax-exact-formal-v2.py","install-softmax-exact-formal-v3.py","install-softmax-exact-formal-v3-derivation.json","run-softmax-exact1247-source-v2.py","run-softmax-exact1247-source-v2-derivation.json","run-softmax-exact1247-unique-cold-v1.py","run-softmax-exact1247-unique-cold-v1-derivation.json","native-ops-exact1247-source-controls-static-review-v1.json","runtime-validation-exact1247-cold-static-review-v1.json"]
 for name in extras:add(B/"continuation-inputs"/name,role="complete preparation or inverse")
 add(Path(__file__).resolve(),role="publication packager")
 checkpoint=json.loads(add(CHECK,role="raw actual process receipts"));index=[]
 expected_jobs={"softmin-original-parser8bfd":"1a264e86c9f-10ced-8bfd","softmin-original-parser8c90":"1a264ed40e5-10ced-8c90"}
 for role,row in checkpoint["rows"].items():
  t=json.loads(row["authoritative_terminal_raw"]);job=t["job_id"]
  if role in expected_jobs:need(job==expected_jobs[role],"full original parser job")
  authority(row["authoritative_terminal_raw"],row["authoritative_output_raw"],job)
  for kind in("terminal","output"):publish(E/"processes"/role/("authoritative-"+kind+".json"),row["authoritative_"+kind+"_raw"].encode())
  index.append(dict(role=role,job_id=job,state=t["state"],exit_code=t["exit_code"],terminal_sha256=sha(row["authoritative_terminal_raw"].encode()),output_sha256=sha(row["authoritative_output_raw"].encode())))
 for role,job in expected_jobs.items():
  p=Path("/home/qq/.local/state/hepta-runtime-mac-worker/jobs")/job/"request.json";raw=add(p,role="original parser launch");request=json.loads(raw)
  suffix="formal-source-v1.py"if role.endswith("8bfd")else"format-source-v1.py"
  need(request["job_id"]==job and request["args"][-1].endswith("install-softmin-protocol-v2-"+suffix),"exact refused program")
  publish(E/"processes"/role/"request.json",raw,originals[str(p)]["mode"],p)
 publish(E/"processes/index.json",js(index))
 copy(E/"prior-failures/original1576-report.json",B/"softmin-normalization-fixed1576-forward-model-v1/report.json","b77e843c28c828db61041d52ea7a3b3fa66f81d217fef6fab8c575d3f77664f2")
 copy(E/"prior-failures/axis36-wrong-wire-report.json",B/"softmax-exact-fixed36-axis-model-v1/report.json","6d9a3d63729c81d45d35e98bee603bfe51ff5a27e9c5f2ca5e9a60fb22c46b49")
 for n in("report.json","source-controls.json"):copy(E/"protocol1233"/n,B/"softmin-protocol-canonical-source-v1"/n)
 copy(E/"protocol1233/seal-report.json",B/"softmin-protocol-canonical-source-v1/sealed/report.json")
 for n in("report.json","protocol-serialization.json","normalization-serialization.json"):copy(E/"serialization"/n,B/"softmin-protocol-strict-serialization-v2"/n)
 copy(E/"installation/failed-v2.json",B/"softmax-exact-formal-install-v2/failure.json","11180330432ab982cadee5cb44834f1e1e0d35e4e6c816ead46559e54b214868")
 copy(E/"installation/success-v3.json",B/"softmax-exact-formal-install-v3/report.json","77267c13d4b50de59e0b1b2046ee4a53b378fb1a6eab56145fd5349d8af09227")
 copy(E/"source-stage/local46-report.json",B/"softmax-exact1247-source-v2/formal-v1/local-controls/report.json","01fb73f917a674561bac5e089dde6b0b38547b3558a8e1b3a971623b663a2f1c")
 for n in("run-softmax-exact1247-source-v2.py","run-softmax-exact1247-source-v2-derivation.json","native-ops-exact1247-source-controls-static-review-v1.json","runtime-validation-exact1247-cold-static-review-v1.json"):copy(E/"source-stage"/n,B/"continuation-inputs"/n)
 scope=dict(schema="heptatorch.softmax1247.source-model-publication-scope.v1",source_sha256=SOURCE,functions=1247,production_files=91,math_production_files=34,strict_protocol_production_files=57,same_source_models=dict(geometry_frames=205,geometry_kinds=5,saved_alias_cases=40,lifecycle_cases=110,forward_cases=1576,forward_successes=1440,exact_dimension_refusals=136,additional_axis_cases=36,actual_wrong_axis_negative_controls=1),actual_local_source_variants=46,actual_local_source_refusals=92,actual_model_receipt_refusals=32,protocol1233_complete800_actual_PASS=True,candidate_complete_SOURCE9428_terminal_included=False,candidate_native_executed=False,candidate_cold_executed=False,all1030_source_controls_claimed_executed=False,raw_per_case_output_archives_complete=False,complete_model_inputs_and_reports_included=True,original_parent800_input_snapshots_complete=False,official_libtorch_binary_included=False,official_libtorch_cpu_sha256=official["libtorch_cpu_sha256"],existing_pinned_repository_ancestors_remain_dependencies=True,public_wire141_scope="same canonical Softmax backward edge only; no public .grad accumulation; seed object aliases; not general torch.autograd.grad",deferred_complete_raw_roots=[str(B/n)for n in("softmax-exact-geometry205-model-v1","softmax-exact-lifecycle150-model-v1","softmax-exact-main1576-model-v1","softmax-exact-fixed36-axis-model-v2","softmin-normalization-fixed1576-forward-model-v1")],all_original_reference_bytes_and_strict_comparisons_unchanged=True)
 publish(E/"scope.json",js(scope))
 publish(E/"RESULTS.md",RESULTS.encode())
 files=[dict(source_path=p,restore_path="originals/"+p.lstrip("/"),bytes=len(v["raw"]),sha256=sha(v["raw"]),mode=v["mode"],roles=sorted(v["roles"]))for p,v in sorted(originals.items())]
 catalog=dict(schema="heptatorch.softmax1247.selected-originals.v1",scope=scope,files=files,complete_raw_run_archive=False);catalog_raw=js(catalog);publish(E/"complete-members.json",catalog_raw)
 objects={sha(x["raw"]):x["raw"]for x in originals.values()};stream=io.BytesIO()
 with tarfile.open(fileobj=stream,mode="w",format=tarfile.GNU_FORMAT)as tf:
  for name,raw in [("catalog.json",catalog_raw)]+[("objects/"+h+".bin",b)for h,b in sorted(objects.items())]:
   info=tarfile.TarInfo(name);info.size=len(raw);info.mode=0o644;info.uid=info.gid=0;info.uname=info.gname="";info.mtime=0;tf.addfile(info,io.BytesIO(raw))
 tar_raw=stream.getvalue();packed=lzma.compress(tar_raw,format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=6);parts=[]
 for i,start in enumerate(range(0,len(packed),9000000)):
  raw=packed[start:start+9000000];name="archive/selected-originals.cas.tar.xz.part-"+str(i).zfill(4);publish(E/name,raw);parts.append(dict(name=name,bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw)))
 archive_index=dict(schema="heptatorch.softmax1247.selected-cas-archive.v1",archive_bytes=len(packed),archive_sha256=sha(packed),tar_bytes=len(tar_raw),tar_sha256=sha(tar_raw),members_sha256=sha(catalog_raw),selected_originals=len(files),selected_original_bytes=sum(x["bytes"]for x in files),cas_objects=len(objects),parts=parts,complete_raw_run_archive=False)
 publish(E/"archive-index.json",js(archive_index));restorer=read(B/"continuation-inputs/restore-softmax1247-selected-originals-v1.py")[0];publish(E/"restore.py",restorer);copy(E/"packager.py",Path(__file__).resolve())
 args=[sys.executable,"-I","-S","-B",str(PAY/E/"restore.py"),"--directory",str(PAY/E),"--output",str(O/"restored-selected-originals"),"--expected-index-sha256",sha(js(archive_index)),"--expected-members-sha256",sha(catalog_raw)]
 with (O/"restore.stdout").open("xb")as out,(O/"restore.stderr").open("xb")as err:child=subprocess.run(args,stdin=subprocess.DEVNULL,stdout=out,stderr=err,timeout=600,check=False)
 need(child.returncode==0 and (O/"restore.stderr").stat().st_size==0,"actual complete restore")
 restored=json.loads((O/"restore.stdout").read_bytes())
 for row in files:
  raw,mode=read(Path(row["source_path"]),row["sha256"]);again,again_mode=read(O/"restored-selected-originals"/row["restore_path"],row["sha256"])
  need(raw==again and mode==again_mode==row["mode"],"all original bytes and modes restored")
 manifest=[];entries=[];inline=[];binary=[];binary_names={str(E/row["name"])for row in parts}
 for path in sorted(p for p in PAY.rglob("*")if p.is_file()):
  rel=path.relative_to(PAY).as_posix();raw,mode=read(path);gitmode="100755"if mode&0o111 else"100644";row=dict(path=rel,bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw),mode=gitmode,physical_mode=mode,payload_path=str(path))
  if rel in payload_sources:row["original_path"]=payload_sources[rel]
  manifest.append(row)
  if rel in binary_names:entry=dict(path=rel,mode=gitmode,type="blob",sha=git(raw));binary.append(row)
  else:
   content=raw.decode("utf-8");need(content.encode()==raw,"complete UTF8");entry=dict(path=rel,mode=gitmode,type="blob",content=content);inline.append(entry)
  entries.append(entry)
 manifest_doc=dict(schema="heptatorch.softmax1247.reviewable-source-model-publication.v1",files=manifest,production_files=91,all_binary_blobs_created_and_verified=False,pending_binary_objects=[dict(path=x["path"],bytes=x["bytes"],sha256=x["sha256"],git_blob_sha1=x["git_blob_sha1"])for x in binary],root_owns_commit_and_ref=True,source_or_numerical_runs_repeated=False,archive_scope=scope)
 for name,value in(("publication-manifest.json",manifest_doc),("tree-entries.json",entries),("inline-entries.json",inline),("binary-entries.json",binary),("complete-members.json",catalog),("archive-index.json",archive_index)):save(O/name,value)
 for i,row in enumerate(binary):
  raw=read(Path(row["payload_path"]),row["sha256"])[0];directory=O/"binary-transport-v1"/("part-"+str(i).zfill(4));directory.mkdir(parents=True,exist_ok=False);chunks=[]
  for j,start in enumerate(range(0,len(raw),45000)):
   chunk=raw[start:start+45000];encoded=base64.b64encode(chunk);name="chunk-"+str(j).zfill(4)+".txt";write(directory/name,encoded);chunks.append(dict(name=name,offset=start,bytes=len(chunk),sha256=sha(chunk),base64_bytes=len(encoded),base64_sha256=sha(encoded)))
  save(directory/"index.json",dict(path=row["payload_path"],bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw),chunks=chunks,chunk_directory=str(directory),actual_git_blob_created=False))
 metadata_raw=(O/"tree-entries.json").read_bytes();directory=O/"transport/tree-entries";directory.mkdir(parents=True,exist_ok=False);chunks=[]
 for j,start in enumerate(range(0,len(metadata_raw),45000)):
  raw=metadata_raw[start:start+45000];text=base64.b64encode(raw);name="chunk-"+str(j).zfill(4)+".txt";write(directory/name,text);chunks.append(dict(name=name,offset=start,bytes=len(raw),sha256=sha(raw),base64_bytes=len(text),base64_sha256=sha(text)))
 save(directory/"index.json",dict(path=str(O/"tree-entries.json"),bytes=len(metadata_raw),sha256=sha(metadata_raw),chunks=chunks,chunk_directory=str(directory)))
 report=dict(status="PASS_REVIEWABLE_PRODUCTION_AND_SELECTED_ORIGINALS_PUBLICATION_PREPARATION_ONLY",payload_files=len(manifest),payload_bytes=sum(x["bytes"]for x in manifest),production_files=91,production_bytes=845554,selected_originals=len(files),selected_original_bytes=sum(x["bytes"]for x in files),cas_objects=len(objects),archive_bytes=len(packed),archive_sha256=sha(packed),archive_parts=len(parts),restore=restored,restore_exit_code=child.returncode,restore_stdout_sha256=sha((O/"restore.stdout").read_bytes()),restore_stderr_sha256=sha((O/"restore.stderr").read_bytes()),publication_manifest_sha256=sha((O/"publication-manifest.json").read_bytes()),tree_entries_sha256=sha(metadata_raw),tree_entries_bytes=len(metadata_raw),tree_transport_chunks=len(chunks),native_executed=False,source_or_model_rerun=False,git_tree_or_ref_modified=False,actual_binary_upload_pending=True,complete_raw_run_archive=False)
 save(O/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
