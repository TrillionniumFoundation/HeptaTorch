#!/usr/bin/env python3
"""Package completed CELU source/reference evidence without rerunning qualification."""
from pathlib import Path
import base64,hashlib,io,json,lzma,os,stat,tarfile
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch"
Q=R/"tools/current_runtime/celu_f32_qualification_v1"
P=B/"publication-celu-qualified-source-reference-v1"
REL=Path("tools/current_runtime/celu_f32_qualification_v1");E=REL/"evidence/source-reference-v1"
def need(v,m):
 if not v:raise AssertionError(m)
def sha(v):return hashlib.sha256(v).hexdigest()
def jraw(v):return (json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def stable(path):
 path=Path(path);a=path.stat()
 need(stat.S_ISREG(a.st_mode) and not path.is_symlink(),"regular original "+str(path))
 raw=path.read_bytes();z=path.stat()
 need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns),"stable read "+str(path))
 need(len(raw)==a.st_size,"whole original")
 return raw,stat.S_IMODE(a.st_mode)
def put(path,raw,mode=0o644):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb") as f:f.write(raw)
 os.chmod(path,mode)
P.mkdir(parents=True,exist_ok=False)
payload=P/"payload";cas=P/"cas-objects";cas.mkdir()
records={};physical={};objects={}
def add(path,logical,role,expected=None):
 raw,mode=stable(path);digest=sha(raw)
 if expected:
  need(digest==expected["sha256"] and len(raw)==expected.get("bytes",len(raw)),"original identity "+str(path))
  if "mode" in expected:need(mode==expected["mode"],"original mode "+str(path))
 row=dict(path=str(logical),original_path=str(path),bytes=len(raw),sha256=digest,mode=mode,roles=[role])
 if str(logical) in records:
  prior=records[str(logical)]
  need(all(prior[k]==row[k] for k in ("original_path","bytes","sha256","mode")),"one logical identity")
  if role not in prior["roles"]:prior["roles"].append(role)
 else:records[str(logical)]=row
 identity=dict(bytes=len(raw),sha256=digest,mode=mode)
 if str(path) in physical:need(physical[str(path)]==identity,"one physical identity")
 physical[str(path)]=identity
 if digest not in objects:put(cas/digest,raw,0o400);objects[digest]=len(raw)
 else:need(objects[digest]==len(raw),"one content hash length")
 return raw,mode
created=json.loads((B/"runtime-publications/celu-qualification-source-created-v1.json").read_bytes())
contract_raw=(Q/"source-contract.json").read_bytes()
need(sha(contract_raw)=="87554ef8e5fc48e36bc83bc2f3cbe82795bc0fb525a16ed20ea658c142922d26","final source contract")
contract=json.loads(contract_raw)
need(len(created["files"])==33 and set(contract["local_inputs"])==set(created["files"]),"all33 frozen inputs")
for name,meta in sorted(created["files"].items()):
 need(contract["local_inputs"][name]==meta["sha256"],"frozen source binding")
 raw,mode=add(Q/name,Path("qualifier-source")/name,"complete-frozen-qualifier-input",meta)
 put(payload/REL/name,raw,mode)
raw,mode=add(Q/"source-contract.json","qualifier-source/source-contract.json","final-source-contract")
put(payload/REL/"source-contract.json",raw,mode)
actual=B/"celu-qualification-v1";stage_counts={}
for stage in ("source-controls","source-seal","reference-only"):
 files=sorted(x for x in (actual/stage).rglob("*") if x.is_file())
 stage_counts[stage]=dict(files=len(files),bytes=sum(x.stat().st_size for x in files))
 for src in files:add(src,Path("executions")/stage/src.relative_to(actual/stage),"complete-"+stage)
need(stage_counts=={"source-controls":{"files":1,"bytes":49357},"source-seal":{"files":5,"bytes":6257411},"reference-only":{"files":86,"bytes":61017685}},"full frozen stage census")
controls=json.loads((actual/"source-controls/report.json").read_bytes())
reference=json.loads((actual/"reference-only/report.json").read_bytes())
seal=json.loads((actual/"source-seal/report.json").read_bytes())
need(controls["actual_guard_refusals"]==359 and controls["all1612_wire_records_exact"] is True,"actual359 source refusals")
need(reference["matrix_cases"]==1600 and reference["priority_cases"]==12 and reference["full_success_cases"]==1224 and reference["forward_parameter_refusals"]==336 and reference["backward_parameter_refusals_after_successful_forward"]==40,"actual1612 reference counts")
need(reference["first_backwards"]==reference["repeat_backwards"]==1224 and reference["saved_version_priority_refusals"]==4 and reference["priority_backward_parameter_refusals"]==8,"actualrepeat and priority counts")
need(reference["native_executed"] is False and seal["native_executed"] is False and seal["source_contract_sha256"]==sha(contract_raw),"source/reference scope")
rc=reference["reference_custody"]
need(rc["installed_before_members"]==rc["installed_after_members"]==12567 and len(rc["original_eleven_checks"])==11 and all(v is True for v in rc["original_eleven_checks"].values()),"actual custody")
recursive=json.loads((actual/"source-seal/recursive-source-inputs.json").read_bytes())
for path,meta in sorted(recursive.items()):add(Path(path),Path("bound-sources")/Path(path).relative_to("/"),"complete-recursive-native-source-binding",meta)
captured=json.loads((actual/"reference-only/source-input-manifest.json").read_bytes())
for path,meta in sorted(captured.items()):
 raw,mode=stable(actual/"reference-only"/meta["snapshot"])
 need(len(raw)==meta["bytes"] and sha(raw)==meta["sha256"],"every captured reference input")
 add(Path(path),Path("bound-sources")/Path(path).relative_to("/"),"complete-original-reference-source-binding",meta)
native=B/"celu-component-preflight-v2/sealed"
for name in ("aggregate.hepta","aggregate.source-proof.json"):add(native/name,Path("native-source")/name,"complete-frozen-native-source-and-proof")
need(sha((native/"aggregate.hepta").read_bytes())=="d15a2c2f878d01088e3ee7152734e788509390e361527797819d253526d91cfe","whole native source")
supplements={
 "source-created.json":B/"runtime-publications/celu-qualification-source-created-v1.json",
 "authoritative-terminals.json":B/"runtime-publications/celu-qualification-execution-terminals-v1.json",
 "independent-review.json":B/"celu-independent-native-qualification-review-v1.json",
 "source-controls.json":actual/"source-controls/report.json",
 "source-seal-report.json":actual/"source-seal/report.json",
 "framework-inverse.json":actual/"source-seal/framework-inverse.json",
 "source-protocol-controls.json":actual/"source-seal/source-protocol-controls.json",
 "recursive-source-inputs.json":actual/"source-seal/recursive-source-inputs.json",
 "reference-report.json":actual/"reference-only/report.json",
 "reference-inputs.json":actual/"reference-only/source-input-manifest.json"}
term=json.loads(supplements["authoritative-terminals.json"].read_bytes())
for name in ("celu-init-authoritative","celu-source-controls-authoritative","celu-reference-authoritative","celu-seal-authoritative"):
 tr=next(x["tool_result"] for x in term["records"] if x["name"]==name);st=json.loads(tr["content"][0]["text"])
 need(st["state"]=="succeeded" and st["exit_code"]==0 and st["output_complete"] and st["output_durable"] and st["terminal_publication_confirmed"] and not st["timed_out"] and not st["cancelled"],"actual terminal "+name)
for name,src in supplements.items():
 raw,mode=add(src,Path("supplements")/name,"complete-original-report-or-terminal");put(payload/E/name,raw,mode)
for name in ("celu-qualification-core-material-v1.json","celu-qualification-runtime-material-v1.json","initialize-celu-qualification-v1.py"):
 add(B/"runtime-publications"/name,Path("construction")/name,"exact-source-construction-material")
for row in records.values():row["roles"].sort()
manifest=dict(schema="heptatorch.complete-celu-source-reference-cas.v1",status="COMPLETE_ORIGINAL_SOURCE_REFERENCE_AND_SOURCE_SEAL_MEMBERS",
 files=[records[k] for k in sorted(records)],stage_census=stage_counts,recursive_native_source_bindings=len(recursive),
 actual_reference_source_bindings=len(captured),unique_original_physical_files=len(physical),unique_cas_objects=len(objects),
 original_logical_bytes=sum(x["bytes"] for x in records.values()),unique_cas_bytes=sum(objects.values()),
 includes_all_fresh_reference86_files=True,includes_all_source_seal5_files=True,includes_all_source_controls1_files=True,
 includes_every_recursive_bound_source_actual_bytes=True,includes_both_complete_reference_jsonl=True,includes_complete_source_creation_material=True,
 native_execution_performed=False,compiler_execution_performed=False,official_wheel751277549_bytes_archived=False,
 official_wheel_scope="Complete captured custody inputs and12567 installed-member before/after observations are archived; the official wheel payload remains an external pinned dependency.")
manifest_raw=jraw(manifest);put(P/"complete-members.json",manifest_raw);put(payload/E/"complete-members.json",manifest_raw)
archive=P/"complete.cas.tar.xz"
def taradd(tf,name,raw):
 ti=tarfile.TarInfo(name);ti.size=len(raw);ti.mode=0o400;ti.mtime=0;ti.uid=ti.gid=0;ti.uname=ti.gname="";tf.addfile(ti,io.BytesIO(raw))
print(json.dumps(dict(stage="compressing-complete-cas",logical_files=len(records),unique_objects=len(objects),unique_bytes=sum(objects.values()))),flush=True)
with lzma.open(archive,"xb",format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=6) as stream:
 with tarfile.open(fileobj=stream,mode="w",format=tarfile.USTAR_FORMAT) as tf:
  taradd(tf,"manifest.json",manifest_raw)
  for digest in sorted(objects):taradd(tf,"objects/"+digest,(cas/digest).read_bytes())
expected={"manifest.json":dict(bytes=len(manifest_raw),sha256=sha(manifest_raw))}
expected.update({"objects/"+k:dict(bytes=v,sha256=k) for k,v in objects.items()});seen=set()
with tarfile.open(archive,"r:xz") as tf:
 for member in tf:
  need(member.isfile() and member.name in expected and member.name not in seen,"exact archive object census")
  need(member.mode==0o400 and member.uid==0 and member.gid==0 and member.mtime==0,"deterministic metadata")
  raw=tf.extractfile(member).read();row=expected[member.name]
  need(len(raw)==row["bytes"] and sha(raw)==row["sha256"],"every entire decompressed CAS object");seen.add(member.name)
need(seen==set(expected),"complete CAS roundtrip")
for path,meta in physical.items():
 raw,mode=stable(Path(path));need(len(raw)==meta["bytes"] and sha(raw)==meta["sha256"] and mode==meta["mode"],"every original unchanged after archival")
whole=archive.read_bytes();parts=[]
for i,offset in enumerate(range(0,len(whole),9000000)):
 raw=whole[offset:offset+9000000];name="archive/complete.cas.tar.xz.part-"+str(i).zfill(4);put(payload/E/name,raw)
 parts.append(dict(path=name,bytes=len(raw),sha256=sha(raw),git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()))
index=dict(schema="heptatorch.complete-celu-source-reference-archive.v1",archive_bytes=len(whole),archive_sha256=sha(whole),manifest_sha256=sha(manifest_raw),parts=parts,
 logical_original_files=len(records),logical_original_bytes=manifest["original_logical_bytes"],exact_cas_tar_members=len(expected),
 all_complete_members_decompressed_and_verified=True,all_original_files_rehashed_unchanged_after_archive=True,
 publication_state="PHYSICALLY_PREPARED_NOT_YET_UPLOADED",native_execution_performed=False)
put(payload/E/"archive-index.json",jraw(index))
restore=(B/"runtime-publications/restore-celu-source-reference-v1.py").read_bytes();compile(restore,"restore.py","exec");put(payload/E/"restore.py",restore)
existing=dict(schema="heptatorch.prior-published-celu-reference-links.v1",commit="0ff9281c1a3d4b2ea44f693bf922c51460400a26",
 directory="tools/current_runtime/celu_f32/evidence/source-model-v2",archive_index_sha256="27f270b86454dd67dd7b92d5313f2ad6642a3c7838288d537d8999a9876fe868",
 complete_members_sha256="7ba3756aed0bb148f1ccc25d7718f667f387956a67979523e579acc63d393bca",
 reference_registry_sha256="31356b155fe0e0e91777217e06009f1056c31bd8a91c072f8f50f621a5aa4d3e",
 archive_part_range="archive/complete.cas.tar.xz.part-000 through part-012",full_archive_bytes=13118676,
 full_archive_sha256="063edd698ffe061edc8a0721fe68fa31b982be8bf3bcbc9052b23a2d44b2d18b",
 note="Four original whole studies already published. This package contains every fresh1612 execution file and every captured source, without duplicating those four whole historical custody directories.")
put(payload/E/"prior-published-reference-links.json",jraw(existing))
boundary=dict(status="SOURCE_AND_STRICT_REFERENCE_COMPLETE_NATIVE_PENDING",cases=1600,priority_cases=12,full_success_cases=1224,
 forward_parameter_refusals=336,backward_parameter_refusals_after_forward=40,first_backwards=1224,repeat_backwards=1224,
 saved_version_priority_refusals=4,priority_backward_parameter_refusals=8,source_guard_refusals=359,source_protocol_refusals=11,
 actual_native_execution=False,actual_native_pure_replay=False,complete_cold_pair_still_required=True,
 native_contribution_metadata_directly_observed=False,actual_leaf_gradient_metadata_will_be_observed_by_native_gate=True,
 additional_RLIMIT_or_OOM_gate_in_this_corpus=False,full_pytorch_rewrite_complete=False)
put(payload/E/"qualification-boundaries.json",jraw(boundary))
description=(f"The archive restores {len(records):,} logical original files totaling {manifest['original_logical_bytes']:,} bytes from {len(objects):,} unique byte objects. "
 f"It includes all 86 fresh reference files, all 5 source-seal files, the source-control report, every one of {len(recursive):,} recursively bound native-source inputs, all 107 captured reference source bindings, the complete native source/proof, construction material and original reports. "
 f"The archive is {len(whole):,} bytes, SHA256 {sha(whole)}, split into {len(parts)} parts of at most 9,000,000 bytes.")
results=(B/"runtime-publications/celu-results-source-v1.template.md").read_text()
need(results.count("@@ARCHIVE_DESCRIPTION@@")==1,"one publication-only template slot")
put(payload/REL/"RESULTS_SOURCE_V1.md",results.replace("@@ARCHIVE_DESCRIPTION@@",description).encode())
for i,part in enumerate(parts):
 raw=(payload/E/part["path"]).read_bytes();out=P/"binary-transport-v1"/("part-"+str(i).zfill(4));out.mkdir(parents=True);rows=[]
 for j,offset in enumerate(range(0,len(raw),45000)):
  piece=raw[offset:offset+45000];encoded=base64.b64encode(piece);path=out/("chunk-"+str(j).zfill(4)+".txt");put(path,encoded,0o600)
  rows.append(dict(index=j,path=str(path),offset=offset,raw_bytes=len(piece),raw_sha256=sha(piece),base64_bytes=len(encoded),base64_sha256=sha(encoded)))
 put(out/"index.json",jraw(dict(original=str(E/part["path"]),source_path=str(payload/E/part["path"]),raw_bytes=len(raw),sha256=sha(raw),
  git_blob_sha1=part["git_blob_sha1"],chunk_count=len(rows),chunks=rows,whole_original_reread_unchanged=(payload/E/part["path"]).read_bytes()==raw)),0o600)
files=[];entries=[];binary={str(E/x["path"]) for x in parts}
for path in sorted(x for x in payload.rglob("*") if x.is_file()):
 raw,mode=stable(path);rel=str(path.relative_to(payload));gitsha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
 row=dict(path=rel,physical_path=str(path),bytes=len(raw),sha256=sha(raw),git_blob_sha1=gitsha,mode="100755" if mode&0o111 else "100644",physical_mode=mode,binary=rel in binary);files.append(row)
 if rel in binary:entries.append(dict(path=rel,mode=row["mode"],type="blob",sha=gitsha))
 else:entries.append(dict(path=rel,mode=row["mode"],type="blob",content=raw.decode("utf-8")))
publication=dict(schema="heptatorch.complete-celu-qualification-source-publication.v1",status="PASS_PHYSICAL_FULL_SOURCE_AND_FRESH_REFERENCE_PACKAGE_ONLY",
 files=files,file_count=len(files),inline_utf8_files=len(files)-len(parts),binary_files=len(parts),binary_blobs_created=False,
 root_owns_commit_and_ref=True,git_tree_created=False,complete_raw_archive=index,source_package=boundary,all_original_sources_unchanged=True)
put(P/"tree-entries.json",jraw(entries),0o600);put(P/"publication-manifest.json",jraw(publication),0o600)
report=dict(status="PASS_ALL_PHYSICAL_FILES_COMPLETE_CAS_ROUNDTRIP_AND_ORIGINAL_REHASH_ONLY",
 publication_directory=str(P),files=len(files),text_files=len(files)-len(parts),binary_files=len(parts),archive_bytes=len(whole),
 archive_sha256=sha(whole),logical_original_files=len(records),recursive_native_source_bindings=len(recursive),reference_source_bindings=len(captured),
 source_contract_sha256=sha(contract_raw),manifest_sha256=sha((P/"publication-manifest.json").read_bytes()),
 tree_entries_sha256=sha((P/"tree-entries.json").read_bytes()),native_execution_performed=False,qualification_rerun=False,
 created_tree=False,created_commit=False,updated_ref=False)
put(P/"report.json",jraw(report),0o600);print(json.dumps(report,sort_keys=True),flush=True)
