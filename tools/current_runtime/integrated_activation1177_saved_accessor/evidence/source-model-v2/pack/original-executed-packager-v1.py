#!/usr/bin/env python3
"""Preserve complete frozen source/model bytes and prepare reviewable Git payloads; no native or Git mutation."""
from pathlib import Path, PurePosixPath
import argparse, ast, base64, hashlib, io, json, lzma, os, re, shutil, stat, tarfile, tempfile, traceback
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime"
SHA=lambda b:hashlib.sha256(b).hexdigest()
GIT=lambda b:hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
DATA=lambda v:(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
CONFIG={
 "owned":{
  "module":"integrated_activation1177_owned_view","source":"3d93d169de26d3727d8b6477ecb98c516437d0df5d2c59fa26d7f4f24f244861",
  "contract":"5608f4b4a4d3aab5bea28203759783910a09ea68abccc91128281c5a7753fd4a",
  "project":"6c7bd9641810c2bc647323897928267073343c654f2fedc1b553297160d3022b",
  "directory":"owned-view1177-source-v1","production_count":23,"changed_count":5,"inherited_source_count":976,
  "source_job":"1a262a000a8-10ced-5d75","source_report":"17e12a83e3fd8a935e48af401c79f16b27ed06a3421cc8e7de3027c3298c1f2f",
  "proof_pin":"8ebfc977958085bbbd329d41ad172210ad548a5ed0835b118bb2bca7f3fd0f19",
  "inputs_pin":"34465fe6054326a735a14eba52453101bd858e92b26cc4f4cf771ff0abd19fcd",
  "scopes":["owned-view-source-v1","owned-view-source-v2","owned-view-independent-review-v1","cross-root-gradient-upstream-audit-v1",
    "prelu1177-shared-root-reference-v1","prelu1177-shared-root-version-diagnosis-v1","prelu1177-shared-root-version-owners-v1",
    "cross1154-first-failure71-physical-v1","cross1154-first-failure71-readonly-v1"],
  "scripts":["construct-prelu1177-owned-view-draft-v1.py","construct-prelu1177-owned-view-draft-v2.py",
    "diagnose-prelu1177-shared-root-owner-v1.py","inspect-owned-view-v2-inputs.py","install-owned-view1177-production-v1.py",
    "owned-view1177-production-payload-v1.json","prelu1177-owned-view-draft-v1.json","prelu1177-owned-view-draft-v2.json",
    "prelu1177-owned-view-ownership-model-v2.py","probe-prelu1177-shared-root-reference-v1.py",
    "run-owned-view1177-source-only-v1.py","run-prelu1177-owned-view-model-v1.py","select-prelu1177-shared-root-owners-v1.py"],
  "other_files":["runtime-publications/diagnose1154-cross71-first-v1.py","runtime-publications/diagnose1154-cross71-physical-v1.py"],
  "initial_files":["aggregate.hepta","installation.json","installation-authoritative-terminal.json"],
  "dependency_publication_commit":"69bfe06b4db250dc5a784af7bb9805a714d67483",
  "dependency_module":"integrated_activation1173_prelu_layout",
  "summary":"The owned-view class records real view provenance for temporary incoming contributions. It prevents their temporary InputBuffer-style in-place reuse, preserves the original first-gradient steal gates, and leaves existing public-gradient in-place accumulation and all numerical kernels unchanged. Five complete function bodies change, with no added function.",
  "limitations":"The 3,519 source decisions and 10 semantic rejection variants use explicit synthetic primitive boundaries. They do not expose actual instantaneous native reference counts. The original case71 failure and actual fixed-Torch nonretaining-hook reference observation remain separate evidence. This publication contains no native qualification for the new image."
 },
 "saved":{
  "module":"integrated_activation1177_saved_accessor","source":"f3c9f99f35d3c2d2649e6e8adceb97bf1cc55040760db312730a3f69b59adb31",
  "contract":"ec7740ecbbc0b82bbb4e6316c25988ae1e827a8527e13ad7557bae8e2dd19431",
  "project":"b2e4a22a84ca98397d6906559b7a0c7857b60b7aca2aa82bbe9af659af899bcc",
  "directory":"saved-accessor1177-source-v1","production_count":17,"changed_count":3,"inherited_source_count":993,
  "source_report":"b4a304e9a2800b6fcfba3bd669a62a72888e7a6bfa936d8b1813a88a43c2c6e1",
  "proof_pin":"426df37462ab115b44dc006496e9d1d7a3edf8e38bf23c98e8ce551bf9dcda54",
  "inputs_pin":"f8178dd74d4a978989f061be2158c889da283f32b98be192d2fbf2c1f483fb0b",
  "source_job":"1a262de0701-10ced-61c2",
  "scopes":["saved-accessor1177-draft-v1","saved-accessor1177-diagnosis-v1","saved-accessor1177-diagnosis-v2",
    "saved-accessor1177-release-callers-v1","saved-accessor1177-release-callees-v1","rrelu1173-noise-read-source-diagnosis-v1",
    "activation1173-final-rrelu-native-v1"],
  "scripts":["check-saved-accessor1177-draft-v1.py","install-saved-accessor1177-v1.py",
    "inspect-saved-accessor1177-release-callees-v1.py","inspect-saved-accessor1177-release-v1.py",
    "inspect-saved-accessor1177-v1.py","inspect-saved-accessor1177-v2.py","run-saved-accessor1177-source-only-v1.py",
    "saved-accessor1177-production-material-v1.json","saved-accessor1177-production-material-v2.json"],
  "other_files":["saved-accessor1177-release-backward-body.hepta","continuation-inputs/root-rrelu1173-failure-celu1173-main-terminal-receipts-v1.json"],
  "initial_files":["aggregate.hepta","installation.json","installation-authoritative-terminal.json"],
  "dependency_publication_commit":None,"dependency_module":"integrated_activation1177_owned_view",
  "summary":"RReLU graph81 now joins the existing binary SavedTensor private-alias bind, required-slot, and audit domains. Three complete bodies change. The original graph1/2/3/4 behavior, SavedVersion/index/freed checks, private table representation, and all retain/release and transaction implementations are unchanged.",
  "limitations":"The 545 actual HIA source decisions cover binding, access, index/freed/version/generation rejection, and balanced private-table release using explicit synthetic primitive boundaries. They do not execute the allocator, native collector, public-handle allocator, or transaction rollback. Those actual native lifecycle and full Owner rollback gates remain pending for the final image."
 }}
def need(v,m):
 if not v:raise ValueError(m)
def read(p):
 p=Path(p);a=p.lstat()
 need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,"regular single-link original: "+str(p))
 with p.open("rb") as f:
  z=os.fstat(f.fileno());need((a.st_dev,a.st_ino)==(z.st_dev,z.st_ino),"opened same original")
  raw=f.read();e=os.fstat(f.fileno())
 t=p.lstat();key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(key(a)==key(z)==key(e)==key(t) and len(raw)==a.st_size,"unchanged complete original: "+str(p))
 return raw,stat.S_IMODE(a.st_mode)
def put(p,raw,mode=0o644):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(raw)
 p.chmod(mode);actual,actualmode=read(p);need(actual==raw and actualmode==mode,"physical write")
def decode_terminal(raw):
 j=json.loads(raw)
 if "state" in j:return j
 if "content" in j:return json.loads(j["content"][0]["text"])
 if "status" in j:return decode_terminal(DATA(j["status"]))
 raise ValueError("unknown original authoritative terminal representation")
def member(p):
 p=Path(p)
 if p.is_relative_to(R):return "HeptaTorch/"+p.relative_to(R).as_posix()
 if p.is_relative_to(B):return "evidence/"+p.relative_to(B).as_posix()
 return "external/"+p.as_posix().lstrip("/")
RESTORE=r'''#!/usr/bin/env python3
"""Verify all archive parts, complete CAS objects, and restore every original byte and physical mode."""
from pathlib import Path,PurePosixPath
import argparse,hashlib,json,os,stat,tarfile,tempfile
sha=lambda raw:hashlib.sha256(raw).hexdigest()
def restore(here,out):
 here=Path(here);out=Path(out)
 idx=json.loads((here/"archive-index.json").read_bytes())
 mraw=(here/"pack/complete-members.json").read_bytes()
 assert sha(mraw)==idx["manifest_sha256"];m=json.loads(mraw)
 assert m["files_count"]==len(m["files"]) and m["raw_bytes"]==sum(r["bytes"] for r in m["files"].values())
 expected={r["sha256"] for r in m["files"].values()};assert len(expected)==m["unique_objects"]
 assert not out.exists()
 with tempfile.TemporaryDirectory(prefix="verified-source-cas-",dir=out.parent) as tmp:
  tmp=Path(tmp);archive=tmp/"complete.tar.xz";hh=hashlib.sha256();total=0
  with archive.open("xb") as dest:
   for row in idx["parts"]:
    rel=PurePosixPath(row["path"]);assert not rel.is_absolute() and ".." not in rel.parts
    raw=(here/row["path"]).read_bytes();assert len(raw)==row["bytes"] and sha(raw)==row["sha256"]
    assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==row["git_blob_sha1"]
    dest.write(raw);hh.update(raw);total+=len(raw)
  assert total==idx["archive_bytes"] and hh.hexdigest()==idx["archive_sha256"]
  seen=set()
  with tarfile.open(archive,"r:xz") as tf:
   for info in tf:
    assert info.isfile() and info.name not in seen and info.mode==0o444;seen.add(info.name)
    content=tf.extractfile(info).read();assert len(content)==info.size
    if info.name=="manifest.json":assert content==mraw
    else:
     assert info.name.startswith("cas/");h=info.name[4:];assert h in expected and sha(content)==h
     with (tmp/h).open("xb") as f:f.write(content)
  assert seen=={"manifest.json"}|{"cas/"+h for h in expected}
  out.mkdir()
  for name,row in sorted(m["files"].items()):
   rel=PurePosixPath(name);assert not rel.is_absolute() and ".." not in rel.parts
   raw=(tmp/row["sha256"]).read_bytes();assert len(raw)==row["bytes"]
   p=out/name;p.parent.mkdir(parents=True,exist_ok=True)
   with p.open("xb") as f:f.write(raw)
   p.chmod(row["mode"]);s=p.lstat()
   assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==row["mode"]
   assert p.read_bytes()==raw and sha(raw)==row["sha256"]
 return dict(status="PASS_COMPLETE_ORIGINAL_BYTES_MODES_AND_ALL_PARTS_RESTORATION",files=m["files_count"],bytes=m["raw_bytes"],objects=m["unique_objects"],tar_members=len(expected)+1,qualification_transferred=False)
def main():
 a=argparse.ArgumentParser();a.add_argument("--output",type=Path,required=True);args=a.parse_args()
 print(json.dumps(restore(Path(__file__).resolve().parent,args.output),sort_keys=True))
if __name__=="__main__":main()
'''
def main():
 a=argparse.ArgumentParser();a.add_argument("--layer",choices=CONFIG,required=True);args=a.parse_args();cfg=CONFIG[args.layer]
 p=T/cfg["module"];s=B/cfg["directory"];stage=s/"source-only-v1";sealed=stage/"sealed"
 O=B/(args.layer+"1177-complete-source-model-evidence-v1");PUB=B/("publication-"+args.layer+"1177-source-model-v1")
 need(not O.exists() and not PUB.exists(),"create-only publication outputs")
 craw,_=read(p/"source-contract.json");contract=json.loads(craw)
 need(SHA(craw)==cfg["contract"] and SHA(read(p/"project.py")[0])==cfg["project"],"frozen production contract/project")
 need(contract["source_sha256"]==cfg["source"] and contract["functions"]==1177,"frozen candidate")
 need(contract["native_execution_performed"] is False and contract["numerical_qualification_transferred"] is False,"SOURCE_ONLY contract")
 production=sorted(set(contract["local_inputs"])|{"source-contract.json"})
 need(len(production)==cfg["production_count"] and len(contract["changed_functions"])==cfg["changed_count"] and contract["added_functions"]==[],"exact changed/production set")
 for name,h in contract["local_inputs"].items():need(SHA(read(p/name)[0])==h,"complete production input: "+name)
 sr,_=read(stage/"report.json");report=json.loads(sr);terminal_raw,_=read(stage/"authoritative-terminal.json");terminal=decode_terminal(terminal_raw)
 need(terminal["job_id"]==cfg["source_job"] and terminal["state"]=="succeeded" and terminal["exit_code"]==0,"actual SOURCE job success")
 for key in ("output_complete","output_durable","terminal_publication_confirmed"):need(terminal[key] is True,"actual durable terminal "+key)
 need(not terminal["timed_out"] and not terminal["cancelled"],"no timeout/cancellation")
 if "source_report" in cfg:need(SHA(sr)==cfg["source_report"],"original complete SOURCE report")
 need(report["source_sha256"]==cfg["source"] and report["functions"]==1177 and report["units"]==24,"source/compiler scope")
 need(report.get("native_runtime_executed",report.get("native_execution_performed",False)) is False,"no source-to-native transfer")
 need(SHA(read(sealed/"aggregate.hepta")[0])==cfg["source"],"actual sealed full source")
 inputs_raw,_=read(sealed/"source-inputs.json");inputs=json.loads(inputs_raw)
 proof_raw,_=read(sealed/"aggregate.source-proof.json");seal_report=json.loads(read(sealed/"report.json")[0])
 need(seal_report["whole_actual_to_original800_source_chain_verified"] is True and seal_report["canonical800_sha256"]=="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c","complete canonical800 source inverse")
 need(len(inputs)==seal_report["complete_source_files"],"complete source-input denominator")
 if "inputs_pin" in cfg:need(SHA(inputs_raw)==cfg["inputs_pin"] and SHA(proof_raw)==cfg["proof_pin"] and len(inputs)==cfg["inherited_source_count"],"frozen complete source inputs/proof")
 origins={};censuses={};source_input_mapping={}
 def add(q):
  q=Path(q);name=member(q);need(name not in origins or origins[name]==q,"one original path per member");origins[name]=q;return name
 def collect(d):
  d=Path(d);need(d.is_dir() and not d.is_symlink(),"complete directory "+str(d));files=[]
  for q in sorted(d.rglob("*")):
   need(not q.is_symlink(),"no symlink in requested scope")
   if q.is_file():files.append(q)
   else:need(q.is_dir(),"regular directory entry")
  censuses[str(d)]=[q.relative_to(d).as_posix() for q in files]
  for q in files:add(q)
 collect(p);collect(stage)
 for name in cfg["scopes"]:collect(B/name)
 for name in cfg["initial_files"]:add(s/name)
 for name in cfg["scripts"]:add(B/"continuation-inputs"/name)
 for name in cfg["other_files"]:add(B/name)
 add(Path(__file__).resolve())
 for q,record in inputs.items():
  raw,mode=read(Path(q));need(len(raw)==record["bytes"] and SHA(raw)==record["sha256"],"original frozen full source input: "+q)
  source_input_mapping[q]=add(Path(q))
 # Preserve the actual fixed compiler used by the source preflight, with its previously frozen complete identity.
 compiler=Path("/home/qq/heptatorch-cbbf7222-20261208/fixed858/inputs/stack-module-compiler")
 need(SHA(read(compiler)[0])=="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f","original physical compiler")
 add(compiler)
 files={};objects={}
 for name,q in sorted(origins.items()):
  raw,mode=read(q);h=SHA(raw);files[name]=dict(bytes=len(raw),sha256=h,mode=mode,source_path=str(q))
  if h in objects:need(read(objects[h])[0]==raw,"whole CAS equality")
  else:objects[h]=q
 raw_bytes=sum(x["bytes"] for x in files.values())
 need(shutil.disk_usage(B).free>3*raw_bytes+2**30,"space for complete readback, archive, and staged payload")
 O.mkdir();PUB.mkdir();payload=PUB/"payload";payload.mkdir()
 manifest=dict(schema="heptatorch."+args.layer+"1177.complete-source-model-originals.v1",files=files,files_count=len(files),raw_bytes=raw_bytes,unique_objects=len(objects),
  production_files=cfg["production_count"],production_names=production,source_sha256=cfg["source"],source_contract_sha256=cfg["contract"],project_sha256=cfg["project"],functions=1177,
  complete_source_inputs=len(inputs),complete_source_input_mapping=source_input_mapping,source_input_manifest_sha256=SHA(inputs_raw),
  exact_requested_directory_censuses=censuses,source_job_terminal_sha256=SHA(terminal_raw),source_job=cfg["source_job"],
  dependency_publication_commit=cfg["dependency_publication_commit"],dependency_module=cfg["dependency_module"],
  existing_parent_publication_archive_repacked=False,running_cold_outputs_included=False,
  numerical_qualification_transferred=False,native_execution_performed_by_packager=False,Torch_or_compiler_reexecuted=False,github_upload_performed=False)
 mraw=DATA(manifest);put(O/"complete-members.json",mraw)
 archive=O/"complete.cas.tar.xz"
 print(json.dumps(dict(stage="complete-cas-pack",layer=args.layer,files=len(files),raw_bytes=raw_bytes,source_inputs=len(inputs),objects=len(objects))),flush=True)
 with lzma.open(archive,"wb",filters=[dict(id=lzma.FILTER_LZMA2,preset=3,dict_size=64*1024*1024)]) as comp:
  with tarfile.open(fileobj=comp,mode="w|",format=tarfile.PAX_FORMAT) as tf:
   for name,q in [("manifest.json",None)]+[("cas/"+h,objects[h]) for h in sorted(objects)]:
    raw=mraw if q is None else read(q)[0]
    if q is not None:need(SHA(raw)==name[4:],"same complete object while packing")
    ti=tarfile.TarInfo(name);ti.size=len(raw);ti.mode=0o444;ti.mtime=0;ti.uid=ti.gid=0;ti.uname=ti.gname=""
    tf.addfile(ti,io.BytesIO(raw))
 ar,_=read(archive);ah=SHA(ar);ag=GIT(ar)
 E="tools/current_runtime/"+cfg["module"]+"/evidence/source-model-v1"
 rows=[];entries=[];copied=[]
 def publish(name,raw,mode=0o644,source=None,binary=False):
  rel=PurePosixPath(name);need(not rel.is_absolute() and ".." not in rel.parts,"safe publication path")
  dest=payload/name;put(dest,raw,mode);gm="100755" if mode&0o111 else "100644"
  row=dict(path=name,bytes=len(raw),sha256=SHA(raw),git_blob_sha1=GIT(raw),mode=gm,physical_mode=mode,physical_path=str(dest),source_path=str(source) if source is not None else None,
   transport="binary-fixed-blob-root-owned" if binary else "inline-utf8")
  rows.append(row);entries.append(dict(path=name,mode=gm,type="blob",**({"sha":row["git_blob_sha1"]} if binary else {"content":raw.decode("utf-8","strict")})))
 for name in production:
  raw,mode=read(p/name);publish("tools/current_runtime/"+cfg["module"]+"/"+name,raw,mode,p/name)
 parts=[]
 for i,start in enumerate(range(0,len(ar),9000000)):
  raw=ar[start:start+9000000];name="archive/complete.cas.tar.xz.part"+str(i).zfill(4);publish(E+"/"+name,raw,source=archive,binary=True)
  parts.append(dict(path=name,offset=start,bytes=len(raw),sha256=SHA(raw),git_blob_sha1=GIT(raw)))
 need(b"".join((payload/E/x["path"]).read_bytes() for x in parts)==ar,"exact original compressed archive reassembly")
 publish(E+"/pack/complete-members.json",mraw,source=O/"complete-members.json")
 index=dict(schema="heptatorch."+args.layer+"1177.complete-source-model-archive.v1",archive_bytes=len(ar),archive_sha256=ah,archive_git_blob_sha1=ag,parts=parts,
  manifest="pack/complete-members.json",manifest_sha256=SHA(mraw),original_files=len(files),original_raw_bytes=raw_bytes,cas_objects=len(objects),tar_members=len(objects)+1,
  complete_archive_bytes_present_in_payload=True,github_upload_performed=False,physical_archive_path=str(archive),all_source_models_are_not_native_qualification=True)
 publish(E+"/archive-index.json",DATA(index))
 restore=RESTORE.encode();ast.parse(restore);publish(E+"/restore.py",restore)
 scope={"__name__":"source_archive_restorer"}
 exec(compile(restore,str(payload/E/"restore.py"),"exec"),scope)
 restored=scope["restore"](payload/E,O/"roundtrip")
 need(restored["files"]==len(files) and restored["bytes"]==raw_bytes,"complete executable-restorer scope")
 for name,row in files.items():
  original,mode=read(origins[name]);again,rmode=read(O/"roundtrip"/name)
  need(original==again and len(again)==row["bytes"] and SHA(again)==row["sha256"] and mode==rmode==row["mode"],"complete original bytes/mode readback")
 for d,names in censuses.items():
  root=Path(d);need([q.relative_to(root).as_posix() for q in sorted(root.rglob("*")) if q.is_file()]==names,"unchanged requested directory census")
  need(not any(q.is_symlink() for q in root.rglob("*")),"no source path changed to symlink")
 verification=dict(**restored,source_sha256=cfg["source"],source_contract_sha256=cfg["contract"],complete_source_inputs=len(inputs),source_terminal_sha256=SHA(terminal_raw),
  archive_sha256=ah,archive_bytes=len(ar),archive_git_blob_sha1=ag,manifest_sha256=SHA(mraw),all_source_originals_rechecked_after_restoration=True,
  all_original_modes_and_regular_single_links_verified=True,native_execution_performed=False,Git_or_Torch_or_compiler_reexecuted=False)
 put(O/"report.json",DATA(verification));publish(E+"/pack/report.json",DATA(verification),source=O/"report.json")
 for name,row in sorted(files.items()):
  q=origins[name]
  if not name.startswith("evidence/") or q.name not in ("report.json","authoritative-terminal.json","failure.json","source-model.json","local-controls.json"):continue
  if row["bytes"]>250000:continue
  raw,mode=read(q);target=E+"/original-small-reports/"+name.removeprefix("evidence/")
  publish(target,raw,mode,q);copied.append(dict(archive_member=name,path=target,bytes=len(raw),sha256=SHA(raw)))
 publish(E+"/original-report-index.json",DATA(dict(schema="heptatorch.complete-source-model-original-report-index.v1",copied_reports=copied,all_other_originals_in_complete_archive=True)))
 raw,mode=read(Path(__file__).resolve());publish(E+"/pack/executed-packager.py",raw,mode,Path(__file__).resolve())
 results=dict(status="SOURCE_ONLY_PASS_NATIVE_PENDING",source=cfg["source"],project=cfg["project"],contract=cfg["contract"],functions=1177,
  production_files=len(production),source_job=cfg["source_job"],source_report_sha256=SHA(sr),source_terminal_sha256=SHA(terminal_raw),
  original_complete800_inverse=True,physical_compiler_units=24,source_model_results=report,native_qualification=False,full_pytorch_rewrite_complete=False,
  complete_original_files=len(files),complete_original_bytes=raw_bytes,archive_sha256=ah,archive_bytes=len(ar),source_model_limitations=cfg["limitations"])
 publish("tools/current_runtime/"+cfg["module"]+"/RESULTS.json",DATA(results))
 text="# "+cfg["module"]+": source-only qualification\n\n"+cfg["summary"]+"\n\n"+"Frozen source: "+cfg["source"]+". The source contract is "+cfg["contract"]+", and the project is "+cfg["project"]+".\n\n"+"The original full800 source inverse and all 24 physical fixed-compiler units passed under authoritative job "+cfg["source_job"]+". The source reports and exact original terminal are included. No result is transferred to another source or executable.\n\n"+cfg["limitations"]+"\n\n"+"The complete source/model archive preserves "+str(len(files))+" original files ("+str(raw_bytes)+" bytes), including all "+str(len(inputs))+" actual source inputs, all selected completed source/model scopes, retained drafts and diagnostics, and their physical modes. The already-published PReLU parent archive is not repackaged; the required source bytes are independently captured and checked by the complete source-input manifest. Running cold-build outputs are deliberately a separate future record.\n\n"+"Use evidence/source-model-v1/restore.py --output /new/empty/path to verify every split archive part, restore every full original, and verify modes and SHA256. The pack report records a successful execution of that same restorer. All Git mutations and the later publication receipt belong to the root publisher. This prepared payload itself performs no Git operation.\n\n"+"The final combined image must still pass actual Saved access, ownership, lifetime, rejection rollback and frozen numerical gates. Full PyTorch rewrite completion is not claimed.\n"
 publish("tools/current_runtime/"+cfg["module"]+"/README.md",text.encode())
 rows.sort(key=lambda x:x["path"]);entries.sort(key=lambda x:x["path"]);binary=[x for x in entries if "sha" in x];inline=[x for x in entries if "content" in x]
 pubmanifest=dict(schema="heptatorch."+args.layer+"1177.complete-publication-payload.v1",files=rows,files_count=len(rows),production_files=len(production),binary_files=len(binary),inline_files=len(inline),
  source_sha256=cfg["source"],source_contract_sha256=cfg["contract"],project_sha256=cfg["project"],functions=1177,source_only=True,native_pending=True,
  original_files=len(files),original_bytes=raw_bytes,archive_sha256=ah,archive_bytes=len(ar),archive_contains_all_manifest_originals=True,no_native_execution_or_qualification_transfer=True,root_owns_commit_and_ref=True,git_tree_created=False)
 for name,value in (("publication-manifest.json",pubmanifest),("tree-entries.json",entries),("inline-entries.json",inline),("binary-entries.json",binary)):
  put(PUB/name,DATA(value))
 # Transport is source/file preparation only: split UTF8 metadata and binary base64 without calling GitHub.
 transport=PUB/"transport";transport.mkdir();transport_rows=[]
 for name in ("publication-manifest.json","tree-entries.json","inline-entries.json","binary-entries.json"):
  value=(PUB/name).read_bytes();chunks=[]
  for i,start in enumerate(range(0,len(value),45000)):
   raw=value[start:start+45000];dest=transport/(name+".chunk"+str(i).zfill(4)+".b64");put(dest,base64.b64encode(raw))
   chunks.append(dict(path=str(dest),bytes=len(raw),sha256=SHA(raw)))
  transport_rows.append(dict(path=str(PUB/name),bytes=len(value),sha256=SHA(value),chunks=chunks))
 put(transport/"metadata-index.json",DATA(transport_rows))
 for n,entry in enumerate(binary):
  raw=(payload/entry["path"]).read_bytes();d=transport/("binary-"+str(n).zfill(4));d.mkdir();enc=base64.b64encode(raw);chunks=[]
  for i,start in enumerate(range(0,len(enc),60000)):
   part=enc[start:start+60000];q=d/("chunk-"+str(i).zfill(4)+".txt");put(q,part)
   chunks.append(dict(path=str(q),characters=len(part),sha256=SHA(part)))
  put(d/"index.json",DATA(dict(git_path=entry["path"],bytes=len(raw),sha256=SHA(raw),git_blob_sha1=GIT(raw),base64_characters=len(enc),chunks=chunks)))
 final=dict(status="PASS_COMPLETE_SOURCE_ONLY_PUBLICATION_PAYLOAD_AND_EXECUTABLE_FULL_RESTORATION",layer=args.layer,output=str(PUB),archive_output=str(O),files=len(rows),production_files=len(production),binary_files=len(binary),
  original_files=len(files),original_bytes=raw_bytes,complete_source_inputs=len(inputs),archive_bytes=len(ar),archive_sha256=ah,
  manifest_sha256=SHA((PUB/"publication-manifest.json").read_bytes()),tree_entries_sha256=SHA((PUB/"tree-entries.json").read_bytes()),inline_entries_sha256=SHA((PUB/"inline-entries.json").read_bytes()),binary_entries_sha256=SHA((PUB/"binary-entries.json").read_bytes()),
  native_execution_performed=False,Git_or_Torch_or_compiler_reexecuted=False,source_only=True,native_pending=True)
 put(PUB/"report.json",DATA(final));print(json.dumps(final,sort_keys=True),flush=True)
if __name__=="__main__":
 try:main()
 except BaseException:
  # Never overwrite an earlier failure or any frozen source input.
  for layer in CONFIG:
   pub=B/("publication-"+layer+"1177-source-model-v1")
   if pub.exists() and not (pub/"report.json").exists() and not (pub/"failure.json").exists():
    put(pub/"failure.json",DATA(dict(status="FAIL_PUBLICATION_PREPARATION_ONLY",traceback=traceback.format_exc(),no_frozen_inputs_modified=True)))
  raise
