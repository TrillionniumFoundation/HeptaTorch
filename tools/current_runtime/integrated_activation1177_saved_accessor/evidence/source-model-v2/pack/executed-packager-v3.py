#!/usr/bin/env python3
"""Repackage full Saved originals as immutable published-parent CAS plus verified delta."""
from pathlib import Path,PurePosixPath
import ast,base64,copy,hashlib,io,json,lzma,shutil,stat,tarfile,tempfile,traceback
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
OLD=B/"publication-saved1177-source-model-v1"
PUB=B/"publication-saved1177-source-model-v3";O=B/"saved1177-dependent-source-model-evidence-v3"
MOD="tools/current_runtime/integrated_activation1177_saved_accessor";E1=MOD+"/evidence/source-model-v1";E=MOD+"/evidence/source-model-v2"
PARENT=B/"publication-owned1177-source-model-v1/payload/tools/current_runtime/integrated_activation1177_owned_view/evidence/source-model-v1"
SOURCE="f3c9f99f35d3c2d2649e6e8adceb97bf1cc55040760db312730a3f69b59adb31"
COMMIT="2add84554b9c4c953db88e7aedbd99dd45211b6a"
SHA=lambda b:hashlib.sha256(b).hexdigest()
GIT=lambda b:hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
DATA=lambda v:(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def need(x,m):
 if not x:raise ValueError(m)
def read(p,pin=None):
 p=Path(p);a=p.lstat();need(p.resolve(strict=True)==p and stat.S_ISREG(a.st_mode) and a.st_nlink==1,"canonical regular single-link input")
 raw=p.read_bytes();z=p.lstat();stamp=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(stamp(a)==stamp(z) and (pin is None or SHA(raw)==pin),"whole immutable input "+str(p))
 return raw,stat.S_IMODE(a.st_mode)
def put(p,raw,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(raw)
 p.chmod(mode)
def main():
 O.mkdir(exist_ok=False);PUB.mkdir(exist_ok=False);payload=PUB/"payload";payload.mkdir()
 rows=[];entries=[];copied=[]
 def publish(name,raw,mode=0o644,source=None):
  target=payload/name;put(target,raw,mode)
  item=dict(path=name,bytes=len(raw),sha256=SHA(raw),git_blob_sha1=GIT(raw),mode="100755" if mode&0o111 else "100644",physical_mode=mode,physical_path=str(target),source_path=str(source) if source else None)
  entry=dict(path=name,mode=item["mode"],type="blob")
  try:entry["content"]=raw.decode("utf-8");item["transport"]="inline-utf8"
  except UnicodeDecodeError:entry["sha"]=GIT(raw);item["transport"]="base64-github-blob"
  rows.append(item);entries.append(entry)
 try:
  prior_raw,_=read(OLD/"publication-manifest.json","24e0af7c39d6332231d08f0bdb1ec2d22acbab31c8c58e0c2477026d2410ea44")
  prior=json.loads(prior_raw);need(prior["files_count"]==39 and prior["production_files"]==17,"complete v1 publication")
  mraw,_=read(OLD/"payload"/E1/"pack/complete-members.json","8364bcfb2d204e5bd350929825152a184a0b2a24bed7ba5084864a87e5df7d88");m=json.loads(mraw)
  need(m["files_count"]==2541 and m["raw_bytes"]==334615663 and m["unique_objects"]==1458,"unchanged complete original catalog")
  newarchive=B/"saved1177-delta-study-v1/new-cas-only.tar.xz";ar,_=read(newarchive,"1255ef6b8c4f28b7b57f8898c5126f0757fffbc113bad5146bf1468f68e01403")
  need(len(ar)==15443160,"actual delta bytes")
  restore_path=B/"saved1177-dependent-restorer-v2.py";restore,_=read(restore_path,"b9b29f5a38ee4571b5b7e910d73ab050f977aaa38266c88cc9e804c4753c8539")
  derivation_path=B/"saved1177-dependent-restorer-v2-derivation.json";d_raw,_=read(derivation_path,"d54e2048a12e08c50d0000b2a9b8997598c944d87f50060a4140a0cc978ddb46");derivation=json.loads(d_raw)
  oldrestore,_=read(OLD/"payload"/E1/"restore.py",derivation["original_sha256"]);value=oldrestore
  for edit in derivation["edits"]:
   a,b=edit["before"].encode(),edit["after"].encode();need(value.count(a)==edit["count"],"exact restorer forward splice");value=value.replace(a,b)
  need(value==restore and SHA(restore)==derivation["derived_sha256"],"entire dependent-restorer derivation")
  value=restore
  for edit in reversed(derivation["edits"]):
   a,b=edit["before"].encode(),edit["after"].encode();need(value.count(b)==edit["count"],"exact inverse splice");value=value.replace(b,a)
  need(value==oldrestore,"whole original restorer byte inverse");ast.parse(restore)
  oldindex_raw,_=read(OLD/"payload"/E1/"archive-index.json","8d92002bfaaecb781daa8de19bc356ae442141f20f56a93b7e7df4eae053f40c")
  oldindex=json.loads(oldindex_raw);oldparts={E1+"/"+part["path"]:part for part in oldindex["parts"]}
  production=0
  for row in prior["files"]:
   raw,mode=read(Path(row["physical_path"]),row["sha256"]);need(len(raw)==row["bytes"] and GIT(raw)==row["git_blob_sha1"] and mode==row["physical_mode"],"all39 prior payload identities")
   if row["source_path"]:
    src,smode=read(Path(row["source_path"]))
    if row["path"] in oldparts:
     part=oldparts[row["path"]]
     need(row["source_path"]==oldindex["physical_archive_path"] and len(src)==oldindex["archive_bytes"]
      and SHA(src)==oldindex["archive_sha256"] and GIT(src)==oldindex["archive_git_blob_sha1"],"whole original compressed container identity")
     need(src[part["offset"]:part["offset"]+part["bytes"]]==raw and len(raw)==part["bytes"]
      and SHA(raw)==part["sha256"] and GIT(raw)==part["git_blob_sha1"],"exact original declared container slice")
    else:need(src==raw and smode==mode,"whole actual original copied source")
   name=row["path"]
   if name.startswith(E1+"/"):
    tail=name[len(E1)+1:]
    if tail.startswith("original-small-reports/"):
     publish(E+"/"+tail,raw,mode,row["source_path"]);copied.append(dict(original_path=name,path=E+"/"+tail,bytes=len(raw),sha256=SHA(raw)))
    elif tail in ("archive-index.json","pack/report.json","pack/executed-packager.py","restore.py"):
     dest={"archive-index.json":"pack/original-archive-index-v1.json","pack/report.json":"pack/original-roundtrip-report-v1.json","pack/executed-packager.py":"pack/original-executed-packager-v1.py","restore.py":"pack/original-restore-v1.py"}[tail]
     publish(E+"/"+dest,raw,mode,row["physical_path"])
   elif name not in (MOD+"/README.md",MOD+"/RESULTS.json"):
    publish(name,raw,mode,row["source_path"]);production+=1
  need(production==17,"all17 complete frozen production files")
  publish(E+"/pack/complete-members.json",mraw,source=OLD/"payload"/E1/"pack/complete-members.json")
  publish(E+"/pack/original-publication-manifest-v1.json",prior_raw,source=OLD/"publication-manifest.json")
  publish(E+"/pack/restore-derivation.json",d_raw,source=derivation_path)
  for rel,q in (
   ("pack/prior-dependent-v2/failure.json",B/"publication-saved1177-source-model-v2/failure.json"),
   ("pack/prior-dependent-v2/source-mode-diagnosis.json",B/"saved1177-dependent-source-model-evidence-v2/source-mode-diagnosis.json"),
   ("pack/prior-dependent-v2/authoritative-terminal.json",B/"publication-saved1177-source-model-v2/authoritative-terminal.json"),
   ("pack/prior-dependent-v2/authoritative-output.json",B/"publication-saved1177-source-model-v2/authoritative-output.json"),
   ("pack/prior-dependent-v2/packager.py",B/"continuation-inputs/pack-saved1177-dependent-publication-v2.py"),
   ("pack/packager-v3-derivation.json",B/"continuation-inputs/pack-saved1177-dependent-publication-v3-derivation.json")):
   raw,mode=read(q);publish(E+"/"+rel,raw,mode,q)
  publish(E+"/restore.py",restore,source=restore_path)
  parts=[]
  for i,start in enumerate(range(0,len(ar),9000000)):
   raw=ar[start:start+9000000];name="archive/delta.cas.tar.xz.part"+str(i).zfill(4)
   publish(E+"/"+name,raw);parts.append(dict(path=name,offset=start,bytes=len(raw),sha256=SHA(raw),git_blob_sha1=GIT(raw)))
  parent=dict(repository="TrillionniumFoundation/HeptaTorch",commit=COMMIT,
   evidence_path="tools/current_runtime/integrated_activation1177_owned_view/evidence/source-model-v1",
   archive_index_sha256="bd74a6c7b791c632ac124f6dcf219c52f79ac9a5417bf1a2233d71808e54de80",
   manifest_sha256="82d55a3770d0a6c98ca376cdb87095f02d02e3b9eb4c5ffa4eaff714459008c1",
   archive_sha256="74e4ea516df9ff23eb32036989ed0c117f060e986cf88e234b149c5c2d2b253f")
  idx=dict(schema="heptatorch.saved1177.published-parent-and-complete-cas-delta.v2",
   archive_bytes=len(ar),archive_sha256=SHA(ar),archive_git_blob_sha1=GIT(ar),parts=parts,
   manifest="pack/complete-members.json",manifest_sha256=SHA(mraw),
   original_files=2541,original_raw_bytes=334615663,cas_objects=1458,delta_objects=505,reused_parent_objects=953,
   parent=parent,tar_members=506,parent_tar_members=1171,full_original_catalog_preserved=True,
   original_compressed_archive=dict(bytes=27572644,sha256="4f7707e9b0bdc9b95c3cc372d74ba8439d44f2f138e21f68dfcdfbc1c27e2927",
    physical_path=str(B/"saved1177-complete-source-model-evidence-v1/complete.cas.tar.xz"),preserved=True,transported_by_v2=False),
   all_complete_original_bytes_restorable_with_parent=True,github_upload_performed=False,numerical_qualification_transferred=False)
  publish(E+"/archive-index.json",DATA(idx))
  need(shutil.disk_usage(B).free>2*m["raw_bytes"]+2**28,"space for complete original restoration")
  ns={"__name__":"saved_dependent_restorer"};exec(compile(restore,str(payload/E/"restore.py"),"exec"),ns)
  restored=ns["restore"](payload/E,O/"roundtrip",PARENT)
  need(restored["files"]==2541 and restored["bytes"]==334615663 and restored["objects"]==1458
   and restored["reused_objects"]==953 and restored["delta_objects"]==505,"entire original byte set restored")
  for name,row in m["files"].items():
   original,omode=read(Path(row["source_path"]),row["sha256"]);again,rmode=read(O/"roundtrip"/name,row["sha256"])
   need(original==again and len(again)==row["bytes"] and omode==rmode==row["mode"],"all original physical bytes and modes after restoration")
  for d,names in m["exact_requested_directory_censuses"].items():
   root=Path(d);need([q.relative_to(root).as_posix() for q in sorted(root.rglob("*")) if q.is_file()]==names,"complete original directory census")
   need(not any(q.is_symlink() for q in root.rglob("*")),"no changed original source paths")
  # These execute the actual restored program against corrupted complete declarations/parts.
  controls=O/"negative-controls";controls.mkdir();control_rows=[]
  def refuse(label,mutate):
   d=controls/label;d.mkdir();h=d/"evidence";h.mkdir();(h/"pack").mkdir()
   put(h/"pack/complete-members.json",mraw)
   for part in parts:put(h/part["path"],read(payload/E/part["path"])[0])
   bad=copy.deepcopy(idx);parent_evidence=PARENT
   extra=mutate(d,h,bad)
   if extra is not None:parent_evidence=extra
   put(h/"archive-index.json",DATA(bad))
   try:ns["restore"](h,d/"unexpected-output",parent_evidence)
   except AssertionError as error:
    control_rows.append(dict(label=label,refused=True,error_type=type(error).__name__,
     inputs={str(q.relative_to(d)):dict(bytes=q.stat().st_size,sha256=SHA(q.read_bytes())) for q in sorted(d.rglob("*")) if q.is_file()}))
   else:raise ValueError("restorer accepted "+label)
  def parent_commit(d,h,bad):bad["parent"]["commit"]="0"*40
  refuse("wrong-parent-commit",parent_commit)
  def parent_index(d,h,bad):
   p=d/"parent";p.mkdir();put(p/"archive-index.json",b"{}\n");return p
  refuse("wrong-whole-parent-index",parent_index)
  def parent_manifest(d,h,bad):
   p=d/"parent";p.mkdir();(p/"pack").mkdir();put(p/"archive-index.json",read(PARENT/"archive-index.json")[0]);put(p/"pack/complete-members.json",b"{}\n");return p
  refuse("wrong-whole-parent-catalog",parent_manifest)
  def parent_part(d,h,bad):
   p=d/"parent";p.mkdir();(p/"pack").mkdir();(p/"archive").mkdir()
   for n in ("archive-index.json","pack/complete-members.json"):put(p/n,read(PARENT/n)[0])
   v=bytearray(read(PARENT/"archive/complete.cas.tar.xz.part0000")[0]);v[len(v)//2]^=1
   put(p/"archive/complete.cas.tar.xz.part0000",bytes(v));return p
  refuse("corrupted-parent-part",parent_part)
  def delta_offset(d,h,bad):bad["parts"][0]["offset"]=1
  refuse("wrong-delta-order-offset",delta_offset)
  def delta_sha(d,h,bad):
   raw=bytearray(ar[:9000000]);raw[0]^=1;(h/parts[0]["path"]).write_bytes(bytes(raw))
  refuse("corrupted-delta-part",delta_sha)
  def delta_git(d,h,bad):
   bad["parts"][0]["git_blob_sha1"]="0"*40
  refuse("wrong-delta-git-sha",delta_git)
  def missing_catalog(d,h,bad):
   changed=copy.deepcopy(m);del changed["files"][next(iter(changed["files"]))]
   (h/"pack/complete-members.json").write_bytes(DATA(changed))
  refuse("missing-original-catalog-member",missing_catalog)
  def corrupt_cas(d,h,bad):
   pm=json.loads(read(PARENT/"pack/complete-members.json")[0]);parent_set={r["sha256"] for r in pm["files"].values()}
   added={r["sha256"] for r in m["files"].values()}-parent_set;chosen=sorted(added)[0]
   buf=io.BytesIO()
   with tarfile.open(fileobj=buf,mode="w",format=tarfile.PAX_FORMAT) as tf:
    for name,value in (("manifest.json",mraw),("cas/"+chosen,b"not-the-declared-original-object")):
     ti=tarfile.TarInfo(name);ti.mode=0o444;ti.size=len(value);tf.addfile(ti,io.BytesIO(value))
   raw=lzma.compress(buf.getvalue(),format=lzma.FORMAT_XZ,preset=0);middle=len(raw)//2
   newparts=[]
   for i,value in enumerate((raw[:middle],raw[middle:])):
    path=parts[i]["path"];(h/path).write_bytes(value)
    newparts.append(dict(path=path,offset=0 if i==0 else middle,bytes=len(value),sha256=SHA(value),git_blob_sha1=GIT(value)))
   bad.update(parts=newparts,archive_bytes=len(raw),archive_sha256=SHA(raw),archive_git_blob_sha1=GIT(raw))
  refuse("valid-container-corrupted-cas-body",corrupt_cas)
  need(len(control_rows)==9 and all(r["refused"] for r in control_rows),"all9 actual dependent-restorer refusals")
  controls_report=dict(status="PASS_ALL9_ACTUAL_DEPENDENT_RESTORER_REJECTIONS",
   restorer_sha256=SHA(restore),original_restorer_sha256=SHA(oldrestore),rows=control_rows,
   all_originals_unchanged=True,full_positive_restoration_also_executed=True,source_or_runtime_qualification_transferred=False)
  put(O/"negative-controls-report.json",DATA(controls_report));publish(E+"/pack/negative-controls-report.json",DATA(controls_report),source=O/"negative-controls-report.json")
  verification=dict(**restored,source_sha256=SOURCE,complete_source_inputs=993,
   archive_sha256=SHA(ar),archive_bytes=len(ar),archive_git_blob_sha1=GIT(ar),manifest_sha256=SHA(mraw),
   all2541_live_original_files_bytes_modes_and_single_links_rechecked=True,
   all_original_directory_censuses_rechecked=True,complete_parent_parts_and_all1170_objects_verified=True,
   restorer_sha256=SHA(restore),original_restorer_full_byte_inverse=True,negative_controls=9,
   original_complete_compressed_archive_preserved=True,native_execution_performed=False,Git_or_Torch_or_compiler_reexecuted=False)
  put(O/"report.json",DATA(verification));publish(E+"/pack/report.json",DATA(verification),source=O/"report.json")
  publish(E+"/original-report-index.json",DATA(dict(schema="heptatorch.saved1177.dependent-original-report-index.v2",copied_reports=copied,
   all_other_full_originals_restorable_with_fixed_parent_and_delta=True,parent_commit=COMMIT)))
  script,mode=read(Path(__file__).resolve());publish(E+"/pack/executed-packager-v3.py",script,mode,Path(__file__).resolve())
  oldresults,_=read(OLD/"payload"/MOD/"RESULTS.json");results=json.loads(oldresults)
  publish(E+"/pack/original-results-v1.json",oldresults,source=OLD/"payload"/MOD/"RESULTS.json")
  results["original_archive_bytes"]=results.pop("archive_bytes");results["original_archive_sha256"]=results.pop("archive_sha256")
  results["publication_representation"]=dict(kind="fixed-published-parent-plus-complete-CAS-delta",parent_commit=COMMIT,
   delta_archive_bytes=len(ar),delta_archive_sha256=SHA(ar),complete_manifest_sha256=SHA(mraw),
   original_files=2541,original_bytes=334615663,reused_objects=953,new_objects=505,
   complete_restoration_executed=True,restoration_report_sha256=SHA(DATA(verification)),
   original_v1_compressed_archive_preserved=True,original_v1_compressed_archive_transported=False)
  publish(MOD+"/RESULTS.json",DATA(results))
  oldreadme,_=read(OLD/"payload"/MOD/"README.md");publish(E+"/pack/original-readme-v1.md",oldreadme,source=OLD/"payload"/MOD/"README.md")
  readme="# Graph81 Saved accessors: source qualification\n\nThe frozen source f3c9f99f35d3c2d2649e6e8adceb97bf1cc55040760db312730a3f69b59adb31 passed its complete800 source inverse,29 source variants/58 refusals,545 source decisions/14 semantic refusals, and24 physical fixed-compiler units. Actual native Saved reads, lifetime and rollback remain pending for the final combined image. No source result is transferred as native qualification.\n\nThis publication preserves all17 frozen production files, all2541 original evidence files (334615663 bytes), all993 source inputs, exact physical modes, and the original RReLU failure. The unchanged full catalog identifies every original.953 CAS objects are retrieved from the Owned archive already published in commit "+COMMIT+";505 complete new objects are in the two delta volumes. Every parent volume, complete parent archive,1170 parent objects, both delta volumes, every delta object, and every restored original is checked. The same executable restorer actually restored all2541 originals and modes and passed nine rejection controls.\n\nRun evidence/source-model-v2/restore.py --parent-evidence /absolute/checkout/tools/current_runtime/integrated_activation1177_owned_view/evidence/source-model-v1 --output /new/empty/absolute/path. The parent index, whole catalog, archive, all three volume SHA256/Git blob identities and exact parent commit are fixed.\n\nThe original27,572,644-byte full archive remains preserved remotely under its original hash; this v2 representation transports15,443,160 new bytes and relies on the fixed published parent. Original v1 packaging reports are retained as explicitly named history. They are not claims that the v1 compressed container was uploaded.\n\nFull PyTorch rewrite completion is not claimed.\n"
  publish(MOD+"/README.md",readme.encode())
  rows.sort(key=lambda x:x["path"]);entries.sort(key=lambda x:x["path"]);binary=[r for r in entries if "sha" in r];inline=[r for r in entries if "content" in r]
  need(len(binary)==2 and len({r["path"] for r in rows})==len(rows),"two unique binary delta volumes")
  manifest=dict(schema="heptatorch.saved1177.dependent-publication-payload.v2",files=rows,files_count=len(rows),production_files=17,
   binary_files=2,inline_files=len(inline),source_sha256=SOURCE,source_contract_sha256="ec7740ecbbc0b82bbb4e6316c25988ae1e827a8527e13ad7557bae8e2dd19431",
   project_sha256="b2e4a22a84ca98397d6906559b7a0c7857b60b7aca2aa82bbe9af659af899bcc",functions=1177,
   original_files=2541,original_bytes=334615663,parent=parent,archive_sha256=SHA(ar),archive_bytes=len(ar),
   complete_catalog_restoration_with_fixed_parent_and_delta_passed=True,all_original_archive_bytes_retained_remote=True,
   source_only=True,native_pending=True,no_native_execution_or_qualification_transfer=True,root_owns_commit_and_ref=True,git_tree_created=False)
  for name,value in (("publication-manifest.json",manifest),("tree-entries.json",entries),("inline-entries.json",inline),("binary-entries.json",binary)):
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
  put(O/"archive-index.json",DATA(idx));put(O/"complete-members.json",mraw)
  final=dict(status="PASS_FULL2541_PARENT_AND_DELTA_RESTORATION_AND_SOURCE_ONLY_PUBLICATION",
   output=str(PUB),archive_output=str(O),archive_path=str(newarchive),files=len(rows),production_files=17,binary_files=2,
   original_files=2541,original_bytes=334615663,complete_source_inputs=993,
   archive_bytes=len(ar),archive_sha256=SHA(ar),parent_commit=COMMIT,reused_objects=953,new_objects=505,
   restorer_sha256=SHA(restore),original_restorer_full_byte_inverse=True,actual_negative_controls=9,
   manifest_sha256=SHA((PUB/"publication-manifest.json").read_bytes()),
   tree_entries_sha256=SHA((PUB/"tree-entries.json").read_bytes()),
   inline_entries_sha256=SHA((PUB/"inline-entries.json").read_bytes()),binary_entries_sha256=SHA((PUB/"binary-entries.json").read_bytes()),
   source_only=True,native_pending=True,native_execution_performed=False,Git_or_Torch_or_compiler_reexecuted=False)
  put(PUB/"report.json",DATA(final));print(json.dumps(final,sort_keys=True),flush=True)
 except BaseException:
  put(PUB/"failure.json",DATA(dict(status="FAIL_DEPENDENT_PUBLICATION_PREPARATION",traceback=traceback.format_exc(),native_executed=False)))
  raise
if __name__=="__main__":main()
