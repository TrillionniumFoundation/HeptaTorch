#!/usr/bin/env python3
"""Archive every four-model original byte with a bounded exhaustive restore check."""
import base64,hashlib,io,json,lzma,os,pathlib,stat,subprocess,sys,tarfile,time
B=pathlib.Path("/home/qq/heptatorch-work/20261210-96be4b2d")
O=B/"publication-negative-softmax1251-models-complete-v1"
E="evidence/negative-softmax1251-four-models-20261211"
S="c5e448bb4ad371ba6290ce73069bf9fa4a4faa65445f0446f705dc612777f0ca"
REST=B/"continuation-inputs/restore-negative-softmax1251-models-cas-v1.py"
RD=B/"negative-softmax1251-four-models-readback-v1"
AD=B/"negative-softmax1251-model-adapters-v3"
MODEL_ROOTS={
 "main1576":B/"negative-softmax1251-main1576-model-v1",
 "lifecycle150":B/"negative-softmax1251-lifecycle150-model-v1",
 "geometry205":B/"negative-softmax1251-geometry205-model-v1",
 "axis36":B/"negative-softmax1251-fixed36-axis-model-v1"}
PINS={"main1576":"cf27bc4f03cba6c13b4ef7cb916bf5c152a8b90b9a0fa91176fe0f13dda60658",
 "lifecycle150":"2d2244a33c0839833fbea2225d85927338bf5463b5e52a035de87ef399bcf72c",
 "geometry205":"cc3f9c678183b1140e4e45ca7ac5d6de0d0aa57524e34d249b6f3ce6f9b3b369",
 "axis36":"84cf3fb0cbccbb8c1ed171cde2840891312f25dc40ce2a3155023f2e5afcff5e"}
def need(ok,why):
 if not ok:raise ValueError(why)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def git(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def enc(obj):return(json.dumps(obj,sort_keys=True,indent=2)+"\n").encode()
def stable(p,pin=None):
 p=pathlib.Path(p);a=p.lstat()
 need(stat.S_ISREG(a.st_mode)and not p.is_symlink(),"regular whole source "+str(p))
 raw=p.read_bytes();z=p.lstat()
 key=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode)
 need(key(a)==key(z)and(pin is None or sha(raw)==pin),"whole stable source "+str(p))
 return raw,a
def write(p,raw,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(raw)
 os.chmod(p,mode)
def put(name,raw,mode=0o644):write(O/"payload"/E/name,raw,mode)
def copy(name,path,pin=None):
 raw,st=stable(path,pin);put(name,raw,stat.S_IMODE(st.st_mode))
def files(root):
 return sorted(p for p in root.rglob("*")if p.is_file()or p.is_symlink())
def main():
 started=time.monotonic();need(not O.exists(),"new immutable package")
 O.mkdir()
 fs=os.statvfs(O);before_space={"available_bytes":fs.f_bavail*fs.f_frsize,"available_inodes":fs.f_favail}
 readback=json.loads(stable(RD/"report.json","275cfea86a66af791f2ac73384b150fce6e4a91c959a431657a609fdf82f8671")[0])
 need(readback["source_sha256"]==S and readback["complete_recorded_files"]==136537 and readback["complete_recorded_file_bytes"]==47197084044,"actual complete raw readback scope")
 known=json.loads(stable(RD/"complete-recorded-files.json",readback["complete_files_sha256"])[0])
 fixed=json.loads(stable(RD/"complete-fixed-inputs.json",readback["complete_inputs_sha256"])[0])
 paths={};censuses={}
 def add(path,role):
  p=pathlib.Path(path);need(p.is_absolute()and p.is_relative_to(B),"bound source roots")
  paths.setdefault(p,set()).add(role)
 roots=dict(MODEL_ROOTS)
 roots["model-adapters-v3"]=AD
 roots["record-readback"]=RD
 roots["record-readback-controller"]=B/"negative-softmax1251-four-models-readback-controller-v1"
 for suite in("main1576","lifecycle150","geometry205"):
  roots[suite+"-adapter"]=B/("negative-softmax1251-"+suite+"-adapter-v1")
 for role,root in roots.items():
  listing=files(root);censuses[str(root)]=[p.relative_to(root).as_posix()for p in listing]
  for p in listing:add(p,role)
 for path in known:add(path,"complete-recorded-readback")
 for path in fixed:add(path,"fixed-model-input")
 for name in("read-negative-softmax1251-four-models-v1.py","await-negative-softmax1251-record-readback-v1.py",
             "restore-negative-softmax1251-models-cas-v1.py"):
  add(B/"continuation-inputs"/name,"reader-or-restorer-source")
 add(pathlib.Path(__file__),"packager-source")
 # The complete published composition source capsule is retained as original
 # files, including its separately verified original-parent archive.
 source_pub=B/"publication-negative-softmax1251-source-v1"
 for name in("manifest.json","report.json","actual-authority-raw-v1.json"):
  add(source_pub/name,"published-source-capsule")
 for name in("complete-originals.tar.xz","complete-members.json","archive-index.json","restore.py"):
  add(source_pub/"payload/evidence/negative-softmax1251-source-20261211"/name,"published-complete-source-capsule")
 for role,root in MODEL_ROOTS.items():
  raw,st=stable(root/"report.json",PINS[role]);rp=json.loads(raw)
  need(rp["source_sha256"]==S and rp["functions"]==1251 and rp["native_executed"]is False and rp["Torch_executed"]is False,"exact candidate finite model "+role)
  need(rp["status"].startswith("PASS"),"actual model status")
 rows=[];objects={};states={}
 for n,p in enumerate(sorted(paths),1):
  pin=known.get(str(p),{}).get("sha256")or fixed.get(str(p),{}).get("sha256")
  raw,st=stable(p,pin);digest=sha(raw);g=git(raw)
  row={"source_path":str(p),"archive_path":"originals/"+p.relative_to(B).as_posix(),
       "bytes":len(raw),"mode":stat.S_IMODE(st.st_mode),"sha256":digest,"git_blob_sha1":g,
       "roles":sorted(paths[p])}
  if str(p)in known:
   k=known[str(p)];need(row["bytes"]==k["bytes"]and row["mode"]==k["mode"],"full recorded bytes/mode")
  if digest in objects:
   old=objects[digest];need(old["bytes"]==len(raw)and old["git_blob_sha1"]==g,"CAS identity")
  else:objects[digest]={"source":str(p),"bytes":len(raw),"git_blob_sha1":g}
  rows.append(row);states[p]=(st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns,st.st_ctime_ns,st.st_mode)
  if n%16384==0:print(json.dumps({"stage":"whole-model-census","files":n,"objects":len(objects)}),flush=True)
 catalog={"schema":"heptatorch.complete-model-originals-cas.v1","source_sha256":S,
   "functions":1251,"member_count":len(rows),"original_bytes":sum(r["bytes"]for r in rows),
   "unique_objects":len(objects),"unique_object_bytes":sum(x["bytes"]for x in objects.values()),
   "members":rows,"complete_directory_censuses":censuses,
   "scope":"all four exact model output directories, adapters, full raw readback and all pinned fixed inputs",
   "whole800_reexecuted":False,"native_executed":False,"neg290870_qualified":False}
 plain=enc(catalog);write(O/"complete-members.json",plain)
 compressed=lzma.compress(plain,preset=6);put("complete-members.json.xz",compressed)
 write(O/"census-summary.json",enc({k:v for k,v in catalog.items()if k not in("members","complete_directory_censuses")}))
 print(json.dumps({"stage":"census-complete","members":len(rows),"original_bytes":catalog["original_bytes"],
                   "unique_objects":len(objects),"unique_object_bytes":catalog["unique_object_bytes"]}),flush=True)
 archive=O/"complete-models.cas.tar.xz"
 with tarfile.open(archive,"x:xz",format=tarfile.PAX_FORMAT,preset=1)as tf:
  for n,(key,obj)in enumerate(sorted(objects.items()),1):
   raw,_=stable(obj["source"],key);need(len(raw)==obj["bytes"]and git(raw)==obj["git_blob_sha1"],"complete unique object")
   ti=tarfile.TarInfo("objects/"+key);ti.size=len(raw);ti.mode=0o600;ti.uid=ti.gid=0;ti.uname=ti.gname="";ti.mtime=0
   tf.addfile(ti,io.BytesIO(raw))
   if n%4096==0:print(json.dumps({"stage":"archive-full-objects","objects":n}),flush=True)
 packed=archive.read_bytes();parts=[]
 for n,start in enumerate(range(0,len(packed),9000000)):
  data=packed[start:start+9000000];name="complete-models.cas.tar.xz.part-"+str(n).zfill(4)
  put(name,data);parts.append({"file":name,"offset":start,"bytes":len(data),"sha256":sha(data),"git_blob_sha1":git(data)})
 index={"schema":"heptatorch.complete-model-cas-archive.v1","source_sha256":S,
  "catalog":{"file":"complete-members.json.xz","compressed_bytes":len(compressed),"compressed_sha256":sha(compressed),
             "bytes":len(plain),"sha256":sha(plain)},
  "archive":{"bytes":len(packed),"sha256":sha(packed)},"volumes":parts,
  "original_members":len(rows),"original_bytes":catalog["original_bytes"],"unique_objects":len(objects),
  "restoration_has_no_hardlinks_or_symlinks":True}
 put("archive-index.json",enc(index))
 copy("restore.py",REST,"4354e07b3cec310d7969bb53d585fd47a532274206f926b6a4f819011825eda1")

 check=O/"streaming-roundtrip.json"
 command=[sys.executable,"-I","-S","-B",str(O/"payload"/E/"restore.py"),
  "--catalog",str(O/"payload"/E/"complete-members.json.xz"),
  "--index",str(O/"payload"/E/"archive-index.json"),
  "--archive-directory",str(O/"payload"/E),"--out",str(O/"bounded-streaming-roundtrip"),
  "--report",str(check),"--streaming-check"]
 with (O/"roundtrip.stdout").open("xb")as out,(O/"roundtrip.stderr").open("xb")as err:
  completed=subprocess.run(command,stdout=out,stderr=err,timeout=1800)
 need(completed.returncode==0,"complete bounded member restore failed; preserved logs")
 verification=json.loads(check.read_bytes())
 need(verification["member_count"]==len(rows)and verification["original_bytes"]==catalog["original_bytes"]
      and verification["unique_objects"]==len(objects)and verification["bounded_streaming_member_restoration"]is True
      and verification["full_output_tree_materialized"]is False,"exact bounded verification scope")
 # Unique objects were fully checked when archived. Each original path was
 # independently hashed above; retain a stable stat fence and the exact census
 # for every original through the end of the archive/restore operation.
 for p,wanted in states.items():
  st=p.lstat();key=(st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns,st.st_ctime_ns,st.st_mode)
  need(key==wanted and stat.S_ISREG(st.st_mode)and not p.is_symlink(),"source original changed "+str(p))
 for root,expected in censuses.items():
  r=pathlib.Path(root);need([p.relative_to(r).as_posix()for p in files(r)]==expected,"complete source directory census changed")
 copy("streaming-roundtrip.json",check)
 copy("physical-record-readback.json",RD/"report.json","275cfea86a66af791f2ac73384b150fce6e4a91c959a431657a609fdf82f8671")
 copy("physical-record-readback-actual-authority.json",B/"negative-softmax1251-four-models-readback-controller-v1/actual-terminal-and-output-raw-v1.json","c1be5af13df6a726da1d1df8fc7a05fd16878c721f0dc99498fa34ef22d4cd92")
 for role,root in MODEL_ROOTS.items():
  copy(role+"-report.json",root/"report.json",PINS[role])
  copy(role+"-actual-authority.json",AD/(role+"-actual-authority-v1.json"))
 copy("reader.py",B/"continuation-inputs/read-negative-softmax1251-four-models-v1.py")
 copy("readback-controller.py",B/"continuation-inputs/await-negative-softmax1251-record-readback-v1.py")
 copy("packager.py",pathlib.Path(__file__))
 readme=("# Complete four-model execution records on the Neg + Softmax candidate\n\n"
 "All four fixed HIA interpreter runs completed with authoritative exit code 0 and complete "
 "stdout/stderr on source "+S+" (1,251 functions). This candidate is distinct from ea34, the "
 "frozen 241f parent, and the external 1,257-function source. No Torch, compiler, cold build "
 "or native numerical run was started by these models.\n\n"
 "| Fixed gate | Exact executed scope |\n|---|---|\n"
 "| Main | 1,576 cases: 1,440 forward comparisons and 136 dimension refusals; no full backward-matrix claim |\n"
 "| Lifecycle | All 40 alias and 110 lifecycle cases |\n"
 "| Geometry | Five layouts, 205 frames, 30 legacy frame equalities, 5 mode-1 equalities, 15 targeted calls, 30 audits |\n"
 "| Additional axes | All 36 fixed axis cases plus the original one corrupted-source semantic control |\n\n"
 "The original references, complete comparisons, source-count derivations, interpreter, and "
 "budgets remain unchanged. The four actual jobs are 9929, 992a, 992b and 992c; the full "
 "identities and raw tool text are retained. Old observer failure/unknown records remain in "
 "the separately published complete source capsule and in the preserved adapter origins. "
 "No historical unknown job was replayed.\n\n"
 "Independent post-run readback checked all 136,537 recorded files (47,197,084,044 logical "
 "bytes), 33,687 frames, 211 recorded refusals, and 21 fixed inputs. The frame total includes "
 "the deliberately corrupted axis control and is not a count of successful native calls. "
 "The 140 direct HIA calls without a stored independent before/after raw pair retain that "
 "explicit boundary; the readback does not invent those raw files. Host transaction commit "
 "behavior was modeled, and no operating-system allocation or rollback proof is claimed.\n\n"
 "This archive contains every file in the four output directories, their adapters and "
 "record-readback directories, all fixed model input files, and the complete previously "
 "published source capsule. The full catalog retains every original path, exact bytes, "
 "SHA256, Git blob SHA1 and mode. Equal contents are stored once as CAS objects. The "
 "published restorer creates independent ordinary single-link files without symlinks, "
 "hardlinks, overwrites, unexpected archive members or path escape.\n\n"
 "To preserve host capacity, the actual exhaustive restoration check writes, verifies and "
 "then removes each newly created temporary member. It checked every original byte and "
 "mode but did not materialize a simultaneous second 47 GB output tree. The verification "
 "report states bounded_streaming_member_restoration=true and full_output_tree_materialized=false. "
 "Running restore.py without --streaming-check creates the complete independent output "
 "tree and requires sufficient free capacity. All source originals, fixed references, "
 "payloads and archive volumes remain intact.\n\n"
 "The separate Neg 290-case/870-round wire-142 observer is not qualified by this archive. "
 "Its entry-only successor and complete inverse are a separate implementation task. "
 "No native or numerical qualification is transferred to another source identity.\n")
 put("README.md",readme.encode())
 fs=os.statvfs(O);after_space={"available_bytes":fs.f_bavail*fs.f_frsize,"available_inodes":fs.f_favail}
 report={"status":"PASS_COMPLETE_FOUR_MODEL_ARCHIVE_AND_BOUNDED_ALL_MEMBER_RESTORE",
  "source_sha256":S,"functions":1251,"all_four_actual_models_passed":True,"model_report_sha256":PINS,
  "member_count":len(rows),"original_bytes":catalog["original_bytes"],"unique_objects":len(objects),
  "unique_object_bytes":catalog["unique_object_bytes"],"archive":index["archive"],
  "catalog":index["catalog"],"archive_volumes":len(parts),"statvfs_before":before_space,"statvfs_after":after_space,
  "all_original_directories_and_stat_fences_unchanged":True,
  "all_original_bytes_and_modes_verified":True,"bounded_streaming_member_restoration":True,
  "full_output_tree_materialized":False,"native_executed":False,"Torch_executed":False,
  "compiler_executed":False,"cold_executed":False,"whole800_reexecuted":False,
  "neg290870_same_source_qualification":False,"seconds":time.monotonic()-started,
  "restoration_report_sha256":sha(check.read_bytes())}
 put("package-report.json",enc(report))
 manifest=[];entries=[];binary=[]
 for p in files(O/"payload"):
  raw=p.read_bytes();rel=p.relative_to(O/"payload").as_posix();posix=stat.S_IMODE(p.stat().st_mode)
  mode="100755"if posix&0o111 else"100644"
  row={"path":rel,"source_path":str(p),"bytes":len(raw),"mode":mode,"posix_mode":posix,"sha256":sha(raw),"git_blob_sha1":git(raw)}
  manifest.append(row)
  try:text=raw.decode("utf-8");utf8=True
  except UnicodeDecodeError:utf8=False
  if utf8 and len(raw)<=65536:entries.append({"path":rel,"mode":mode,"type":"blob","content":text})
  else:entries.append({"path":rel,"mode":mode,"type":"blob","sha":git(raw)});binary.append(row)
 manifest_doc={"schema":"heptatorch.github-publication-manifest.v1","source_sha256":S,
   "entries":len(entries),"files":manifest,"existing_files_to_modify":[],"root_owns_tree_commit_ref":True}
 write(O/"manifest.json",enc(manifest_doc));tree=enc(entries);write(O/"tree-entries.json",tree)
 write(O/"binary-entries.json",enc(binary));report.update(payload_entries=len(entries),binary_objects=len(binary),
   manifest_sha256=sha(enc(manifest_doc)),tree_entries_bytes=len(tree),tree_entries_sha256=sha(tree),
   binary_entries_sha256=sha(enc(binary)))
 write(O/"report.json",enc(report))
 chunks=[]
 for n,start in enumerate(range(0,len(tree),45000)):
  data=tree[start:start+45000];name="chunk-"+str(n).zfill(4)+".txt"
  write(O/"metadata-transport"/name,data);chunks.append({"file":name,"offset":start,"bytes":len(data),"sha256":sha(data)})
 write(O/"metadata-transport/index.json",enc({"schema":"heptatorch.complete-utf8-transport.v1","bytes":len(tree),"sha256":sha(tree),"chunks":chunks}))
 for ordinal,item in enumerate(binary):
  data=(O/"payload"/item["path"]).read_bytes();chunks=[]
  for n,start in enumerate(range(0,len(data),45000)):
   raw=data[start:start+45000];encoded=base64.b64encode(raw);name="chunk-"+str(n).zfill(4)+".txt"
   write(O/"binary-transport-v1"/("blob-"+str(ordinal).zfill(4))/name,encoded)
   chunks.append({"file":name,"offset":start,"raw_bytes":len(raw),"raw_sha256":sha(raw),"base64_bytes":len(encoded),"base64_sha256":sha(encoded)})
  write(O/"binary-transport-v1"/("blob-"+str(ordinal).zfill(4))/"index.json",
      enc({"schema":"heptatorch.complete-base64-transport.v1","ordinal":ordinal,"path":item["path"],
      "bytes":len(data),"sha256":sha(data),"git_blob_sha1":git(data),"chunks":chunks}))
 print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
