#!/usr/bin/env python3
"""Read-only complete actual9992 packaging; never executes a compiler, runtime or numeric gate."""
import base64,hashlib,importlib.util,io,json,lzma,os,stat,sys,tarfile,time,traceback,zlib
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");C=B/"continuation-inputs";R=B/"HeptaTorch"
O=B/"softmax-exact1247-recovery-unique-cold-v2"
S=B/"softmax-exact1247-source-v2/recovery-v1"
P=B/"publication-softmax-exact1247-two-cold-increment-v1"
E="evidence/softmax-exact1247-two-cold-increment-20261211"
SOURCE="241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6"
NATIVE="f5a14acf6c0176af2a61c0bfa818e9d9664994180095facf8edb85c77eb8714b"
RESTORE_SOURCE="#!/usr/bin/env python3\n\"\"\"Restore every declared original from the exact multipart CAS archive, then verify bytes and modes.\"\"\"\nimport argparse,hashlib,io,json,os,stat,tarfile\nfrom pathlib import Path,PurePosixPath\ndef sha(raw):return hashlib.sha256(raw).hexdigest()\ndef need(ok,message):\n if not ok:raise AssertionError(message)\ndef safe(root,name):\n p=PurePosixPath(name)\n need(not p.is_absolute() and p.parts and all(x not in(\"..\",\".\",\"\")for x in p.parts),\"safe relative original path\")\n target=root.joinpath(*p.parts)\n need(target.is_relative_to(root),\"restored path inside fresh output\")\n return target\ndef restore(index_path,output):\n index_path=Path(index_path).resolve(strict=True);index=json.loads(index_path.read_bytes())\n output=Path(output).absolute();need(not output.exists(),\"fresh restoration directory\")\n output.mkdir(parents=True);root=output/\"restored\";root.mkdir();objects=output/\"objects\";objects.mkdir()\n parts=[]\n for row in index[\"parts\"]:\n  raw=safe(index_path.parent,row[\"path\"]).read_bytes()\n  need(len(raw)==row[\"bytes\"] and sha(raw)==row[\"sha256\"],\"entire archive part\")\n  parts.append(raw)\n archive=b\"\".join(parts)\n need(len(archive)==index[\"archive_bytes\"] and sha(archive)==index[\"archive_sha256\"],\"entire deterministic archive\")\n with tarfile.open(fileobj=io.BytesIO(archive),mode=\"r:xz\")as tf:\n  members=tf.getmembers()\n  need(len({m.name for m in members})==len(members) and all(m.isfile()and not(m.issym()or m.islnk())for m in members),\"only unique ordinary CAS members\")\n  catalog_raw=tf.extractfile(\"catalog.json\").read()\n  need(sha(catalog_raw)==index[\"catalog_sha256\"],\"entire original member catalog\")\n  catalog=json.loads(catalog_raw)\n  declared={\"catalog.json\"}|{\"objects/\"+row[\"sha256\"]for row in catalog[\"objects\"]}\n  need({m.name for m in members}==declared,\"exact entire CAS archive census\")\n  for row in catalog[\"objects\"]:\n   raw=tf.extractfile(\"objects/\"+row[\"sha256\"]).read()\n   need(len(raw)==row[\"bytes\"] and sha(raw)==row[\"sha256\"],\"whole actual CAS object\")\n   with(objects/row[\"sha256\"]).open(\"xb\")as f:f.write(raw)\n   (objects/row[\"sha256\"]).chmod(0o400)\n for row in catalog[\"files\"]:\n  p=safe(root,row[\"path\"]);p.parent.mkdir(parents=True,exist_ok=True)\n  raw=(objects/row[\"sha256\"]).read_bytes()\n  need(len(raw)==row[\"bytes\"],\"whole original extent\")\n  with p.open(\"xb\")as f:f.write(raw)\n  p.chmod(row[\"mode\"])\n  s=p.lstat()\n  need(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==row[\"mode\"] and\n   s.st_size==row[\"bytes\"] and sha(p.read_bytes())==row[\"sha256\"],\"actual restored original bytes and physical mode\")\n actual=sorted(p.relative_to(root).as_posix()for p in root.rglob(\"*\")if p.is_file())\n need(actual==[row[\"path\"]for row in catalog[\"files\"]],\"complete restored original path census\")\n result=dict(status=\"PASS_COMPLETE_ARCHIVE_PHYSICAL_RESTORATION_ONLY\",originals=len(catalog[\"files\"]),\n  original_bytes=sum(row[\"bytes\"]for row in catalog[\"files\"]),objects=len(catalog[\"objects\"]),\n  cas_bytes=sum(row[\"bytes\"]for row in catalog[\"objects\"]),all_original_bytes_and_modes=True,\n  archive_sha256=index[\"archive_sha256\"],catalog_sha256=index[\"catalog_sha256\"],\n  native_executed=False,compiler_executed=False)\n (output/\"report.json\").write_text(json.dumps(result,sort_keys=True,indent=2)+\"\\n\")\n return result\nif __name__==\"__main__\":\n p=argparse.ArgumentParser(description=__doc__);p.add_argument(\"--index\",type=Path,required=True);p.add_argument(\"--output\",type=Path,required=True)\n a=p.parse_args();print(json.dumps(restore(a.index,a.output),sort_keys=True))\n"
PINS={
"chain.json":"ffed345fc4b824d3b5dc43c3a4a4e94c053285e8b80aed161932178054a7fe98",
"two-cold/report.json":"2f3e7fc763202f228f52b1019de90bb35561d62ca49561a40502d283989dae22",
"root-actual-terminal-v1.json":"987a49bfb84599115a7c8fca46f1030b5bd05d55c51a5dc0746b9ae2ad0c0304",
"root-actual-output-v1.json":"56974bd2c719cb5233a550773cba8eddbcef1e925cd83adca43db96f614d07ed"}
# Both complete build receipt pins are taken from the exact pinned original pair.
def sha(raw):return hashlib.sha256(raw).hexdigest()
def gitsha(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def need(ok,msg):
 if not ok:raise AssertionError(msg)
def stable(path,pin=None):
 path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode) and not path.is_symlink(),"regular original "+str(path))
 raw=path.read_bytes();b=path.lstat()
 signature=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(signature(a)==signature(b) and len(raw)==a.st_size,"unchanged full original "+str(path))
 need(pin is None or sha(raw)==pin,"whole original pin "+str(path))
 return raw,stat.S_IMODE(a.st_mode)
def write(path,raw,mode=0o600):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(raw)
 path.chmod(mode)
def dump(path,obj):write(path,(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
def authority(terminal,output,job):
 need(terminal["job_id"]==output["job_id"]==job and terminal["state"]=="succeeded" and terminal["exit_code"]==0,"actual successful original job")
 for k in("output_complete","output_durable","terminal_publication_confirmed"):need(terminal[k]is True,"complete authority "+k)
 need(terminal["timed_out"]is terminal["cancelled"]is False and
  terminal["log_synced"]==dict(stdout=True,stderr=True) and terminal["log_errors"]==dict(stdout=None,stderr=None) and
  terminal["log_truncated"]==dict(stdout=False,stderr=False),"actual durable untruncated original logs")
 for stream in("stdout","stderr"):
  row=output[stream];raw=bytes.fromhex(row["bytes_hex"])
  need(row["offset"]==0 and row["eof"]is True and row["size"]==row["next_offset"]==len(raw) and
   row["text"].encode()==raw and terminal["log_bytes"][stream]==dict(seen=len(raw),stored=len(raw)),"whole original stream")
 need(output["stderr"]["size"]==0,"actual completed original stderr empty")
F=B/"publication-softmax-exact1247-two-cold-complete-v1"
FE=F/"payload/evidence/softmax-exact1247-two-cold-complete-20261211"
def main():
 P.mkdir(parents=True,exist_ok=False);started=time.monotonic()
 try:
  need(os.statvfs(B).f_bavail*os.statvfs(B).f_frsize>=18*1024**3,"retain16GiB plus small packet/restore headroom")
  full_catalog_raw=stable(FE/"complete-members.json","029f24d80e90736203b5480ec0698fded4ffa1977c0a35b73035c9d0c38e104d")[0]
  full_catalog=json.loads(full_catalog_raw)
  full_index_raw=stable(FE/"archive-index.json","0cd7e1659c2984973145290f4d95c7784e1f23e3ea22470010fdc1482f5870f2")[0]
  full_index=json.loads(full_index_raw)
  need(full_index["complete_original_files"]==len(full_catalog["files"])==5493 and
   full_index["archive_sha256"]=="e212c05ea572de16a05815cc10cd1a4a6469ba30892a9b1a5078de299f1e1442"and
   full_index["archive_bytes"]==164003516,"unchanged complete packet dependency")
  authority(json.loads(stable(F/"authoritative-terminal.json","96666e9ea6f45133998275f82f7f77138891e4c45353392f8a50a6429eea6a1f")[0]),
   json.loads(stable(F/"authoritative-output.json","f4f18525ac979f63123b1e9fca0a8859c4a1ee55d7a0aa6c1efd81f01ef95d92")[0]),
   "1a266a7f038-10ced-a7b8")
  actual={name:json.loads(stable(O/name,pin)[0])for name,pin in PINS.items()}
  authority(actual["root-actual-terminal-v1.json"],actual["root-actual-output-v1.json"],"1a265c12fe6-10ced-9992")
  chain=actual["chain.json"];pair=actual["two-cold/report.json"]
  need(chain["source_sha256"]==pair["source_sha256"]==SOURCE and
   chain["native_sha256"]==pair["native_sha256"]==NATIVE and pair["units"]==25 and
   len(pair["full_byte_comparisons"])==52 and pair["build_sha256"]==chain["build_sha256"],"whole original actual pair")
  def included(row):
   name=row["path"];p=Path(name)
   if name.startswith(("controllers/","packager/")):return True
   if name.startswith(("cold/two-cold/native-1/","cold/two-cold/native-2/")):return True
   if not name.startswith(("cold/","source9794/")):return False
   if "/source-inputs/"in name:return False
   return p.suffix in(".json",".jsonl")or p.name in("stdout","stderr")or p.name.endswith((".stdout",".stderr"))
  selected=[row for row in full_catalog["files"]if included(row)]
  omitted=[row for row in full_catalog["files"]if not included(row)]
  need(len(selected)+len(omitted)==5493,"complete selected/omitted partition, no dropped original")
  all_reports=[r["path"]for r in full_catalog["files"]if r["path"].startswith(("cold/","source9794/"))
   and "/source-inputs/"not in r["path"]and Path(r["path"]).suffix in(".json",".jsonl")]
  need(set(all_reports)<={r["path"]for r in selected},"all actual closed reports and identity manifests included")
  cas=P/"objects";cas.mkdir();files=[];objects={};paths=set()
  def add(path,name,pin=None,origin=None):
   need(name not in paths and not name.startswith("/")and".."not in Path(name).parts,"one safe declared original path")
   raw,mode=stable(path,pin);digest=sha(raw)
   if digest not in objects:
    write(cas/digest,raw,0o400);objects[digest]=dict(sha256=digest,bytes=len(raw))
   else:need((cas/digest).read_bytes()==raw,"entire duplicate CAS bytes")
   row=dict(path=name,physical_path=str(path),bytes=len(raw),sha256=digest,mode=mode)
   if origin is not None:row["complete_packet_original_path"]=origin
   paths.add(name);files.append(row);return row
  for row in selected:
   raw,mode=stable(Path(row["physical_path"]),row["sha256"])
   need(len(raw)==row["bytes"]and mode==row["mode"]and
    stable(F/"objects"/row["sha256"],row["sha256"])[0]==raw,"whole fixed complete-packet original and live bytes")
   add(Path(row["physical_path"]),row["path"],row["sha256"],row["path"])
  products=[]
  for row in pair["full_byte_comparisons"]:
   left=O/"two-cold/native-1"/row["name"];right=O/"two-cold/native-2"/row["name"]
   a,am=stable(left,row["sha256"]);b,bm=stable(right,row["sha256"])
   need(a==b and len(a)==row["bytes"]and
    ("cold/two-cold/native-1/"+row["name"])in paths and("cold/two-cold/native-2/"+row["name"])in paths,
    "each full actual52 product pair included as both complete files")
   products.append(dict(name=row["name"],bytes=len(a),sha256=row["sha256"],left_mode=am,right_mode=bm))
  for i in(1,2):
   built=json.loads(stable(O/("two-cold/native-%d/build.json"%i),pair["build_sha256"][i-1])[0])
   need(built["status"]=="PASS_NATIVE_BUILD_ONLY"and built["native_sha256"]==NATIVE and built["functions"]==1247 and
    len(built["units"])==25 and built["stack"]["required_stack_bytes"]==159840 and
    built["limits"]["parameters"]==16 and built["objects_reused"]is False,"whole actual build/stack/limits")
  for name,pin in(
   ("manifest.json","82a5bb3b670c4d4ab0eb2d2ed244b8d2793e169eb53178694a40228acbe9c4a1"),
   ("report.json","2db07d315fe57545b396e15f6d4e91fd1d0d6e7c0903cca864ef44383bd199cd"),
   ("authoritative-terminal.json","96666e9ea6f45133998275f82f7f77138891e4c45353392f8a50a6429eea6a1f"),
   ("authoritative-output.json","f4f18525ac979f63123b1e9fca0a8859c4a1ee55d7a0aa6c1efd81f01ef95d92")):
   add(F/name,"full-packet-dependency/"+name,pin)
  add(FE/"archive-index.json","full-packet-dependency/archive-index.json","0cd7e1659c2984973145290f4d95c7784e1f23e3ea22470010fdc1482f5870f2")
  add(FE/"complete-members.json","full-packet-dependency/complete-members.json","029f24d80e90736203b5480ec0698fded4ffa1977c0a35b73035c9d0c38e104d")
  add(Path(__file__),"packager/"+Path(__file__).name)
  catalog=dict(schema="heptatorch.exact1247.two-cold-product-increment-cas.v1",files=sorted(files,key=lambda r:r["path"]),
   objects=[objects[k]for k in sorted(objects)],complete_packet_catalog_sha256=sha(full_catalog_raw),
   all_original_actual_reports=all_reports,selected_original_count=len(selected),omitted_original_count=len(omitted),
   omitted_complete_originals=[dict(path=r["path"],physical_path=r["physical_path"],bytes=r["bytes"],sha256=r["sha256"],mode=r["mode"])for r in omitted],
   scope=dict(cold_builds=2,units_per_build=25,full_comparison_pairs=52,compiler_object_files=50,linked_ELF_files=2,
    all_actual_reports_and_logs_included=True,complete_source_identity_maps_included=True,
    transitive_source_physical_bytes_all_included=False,full_offline_source_reconstruction=False,
    full_source_archive_sha256=full_index["archive_sha256"],full_source_archive_bytes=164003516,numerical_qualification=False))
  ep=P/"payload"/E;ep.mkdir(parents=True)
  catalog_raw=(json.dumps(catalog,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
  write(ep/"complete-members.json",catalog_raw)
  print(json.dumps(dict(stage="selected-complete-reports-and-two-cold-products",originals=len(files),
   original_bytes=sum(r["bytes"]for r in files),cas_objects=len(objects),cas_bytes=sum(r["bytes"]for r in objects.values()),
   omitted_originals=len(omitted),all_actual_reports=len(all_reports))),flush=True)
  archive=P/"complete.cas.tar.xz"
  with lzma.open(archive,"wb",format=lzma.FORMAT_XZ,check=lzma.CHECK_SHA256,preset=6)as z:
   with tarfile.open(fileobj=z,mode="w|",format=tarfile.PAX_FORMAT)as tf:
    def member(name,raw):
     info=tarfile.TarInfo(name);info.size=len(raw);info.mode=0o400;info.mtime=info.uid=info.gid=0;info.uname=info.gname=""
     tf.addfile(info,io.BytesIO(raw))
    member("catalog.json",catalog_raw)
    for digest in sorted(objects):member("objects/"+digest,(cas/digest).read_bytes())
  raw=archive.read_bytes();parts=[]
  for ordinal,off in enumerate(range(0,len(raw),9000000)):
   part=raw[off:off+9000000];name="archive/complete.cas.tar.xz.part-%04d"%ordinal;write(ep/name,part)
   parts.append(dict(path=name,bytes=len(part),sha256=sha(part),git_blob_sha1=gitsha(part)))
  index=dict(schema="heptatorch.exact1247.two-cold-increment-index.v1",archive_bytes=len(raw),archive_sha256=sha(raw),
   catalog_sha256=sha(catalog_raw),parts=parts,complete_original_files=len(files),complete_original_bytes=sum(r["bytes"]for r in files),
   binary_blobs_uploaded=False,transitive_source_physical_bytes_all_included=False,
   full_source_archive_dependency=dict(path=str(FE/"archive-index.json"),sha256=sha(full_index_raw),
    complete_archive_sha256=full_index["archive_sha256"],complete_archive_bytes=full_index["archive_bytes"]))
  dump(ep/"archive-index.json",index);write(ep/"restore.py",RESTORE_SOURCE.encode())
  module=type(sys)("actual1247_increment_restore")
  exec(compile(RESTORE_SOURCE,str(ep/"restore.py"),"exec"),module.__dict__)
  restoration=module.restore(ep/"archive-index.json",P/"roundtrip")
  for row in files:
   original,mode=stable(Path(row["physical_path"]),row["sha256"]);target=P/"roundtrip/restored"/row["path"]
   need(target.read_bytes()==original and mode==row["mode"]==stat.S_IMODE(target.stat().st_mode),"all restored selected original bytes and physical mode")
  direct=("chain.json","root-actual-terminal-v1.json","root-actual-output-v1.json","source-readback.json",
   "resource-admission.json","two-cold/report.json","two-cold/source-inputs.json",
   "two-cold/native-1/build.json","two-cold/native-1/manifest.json","two-cold/native-2/build.json","two-cold/native-2/manifest.json")
  for rel in direct:write(ep/("actual/"+rel),stable(O/rel)[0])
  for rel in("report.json","authoritative-terminal.json","authoritative-output.json"):
   write(ep/("source9794/"+rel),stable(S/rel)[0])
  for row in files:
   if row["path"].startswith("controllers/"):write(ep/row["path"],stable(Path(row["physical_path"]),row["sha256"])[0])
  write(ep/"packager.py",stable(Path(__file__))[0])
  dump(ep/"dependency.json",dict(status="EXPLICIT_PARTIAL_OFFLINE_EVIDENCE_PACKET",
   all52_product_pairs_restorable=True,all50_compiler_objects_and2_ELFs_restorable=True,
   full_actual_reports_and_source_identity_maps_restorable=True,
   transitive_source_bytes_not_all_included=True,full_offline_source_reconstruction=False,
   complete_source_files_fresh=1548,complete_source_files_pair=1549,
   complete_original_packet=str(F),complete_archive_bytes=164003516,
   complete_archive_sha256=full_index["archive_sha256"],complete_archive_index_sha256=sha(full_index_raw),
   complete_original_catalog_sha256=sha(full_catalog_raw),omitted_originals=len(omitted),
   original_whole_source_gate_was_executed=True,no_source_or_cold_gate_rerun=True))
  dump(ep/"validation.json",dict(status="PASS_SELECTED_COLD_PRODUCTS_AND_REPORTS_PHYSICAL_RESTORATION_ONLY",
   source_sha256=SOURCE,native_sha256=NATIVE,functions=1247,original_job_id="1a265c12fe6-10ced-9992",
   full_comparison_pairs=products,restore=restoration,all_actual_reports=len(all_reports),
   omitted_originals=len(omitted),transitive_source_physical_bytes_all_included=False,full_offline_source_reconstruction=False,
   source_identity_maps_complete=True,numerical_qualification=False,compiler_reexecuted=False,native_runtime_executed=False))
  note=("# Exact1247 actual two-cold product and report increment\n\n"
   "The original succeeded job1a265c12fe6-10ced-9992 built frozen241f/1247 twice with25 units each. This increment includes both complete native build directories, all50 compiler objects, both f5a14acf ELF files, all52 full file-comparison pairs, both build/stack/limit records, every actual closed JSON report and identity manifest, original logs and raw H authority, full controller sources and their byte inverses. Each included original was physically restored and compared byte-for-byte and mode-for-mode.\n\n"
   "All1548 fresh-source and1549 pair-source identities are complete. This small increment does not contain all their transitive physical source bytes and is NOT a fully offline source-reproduction package. The unchanged164,003,516-byte complete archive e212c05e... and its19 fixed parts remain the explicit dependency; dependency.json and the complete member catalog identify all omitted originals precisely. The complete source packet remains preserved and will be published separately.\n\n"
   "This is source/cold-build evidence only, not numerical runtime, Softmin, Expm1, full-autograd or whole-PyTorch qualification. Old9428 unknown/cancel_unknown outcome is unchanged. No compiler, cold build, reference or numerical gate was executed by this packager. Binary objects are staged until their actual Git receipts are supplied; root alone owns tree/commit/ref.\n")
  write(ep/"README.md",note.encode());write(ep/"RESULTS.md",note.encode())
  entries=[];manifest=[]
  for path in sorted((P/"payload").rglob("*"),key=lambda p:p.relative_to(P/"payload").as_posix()):
   if not path.is_file():continue
   data,mode=stable(path);rel=path.relative_to(P/"payload").as_posix()
   row=dict(path=rel,bytes=len(data),sha256=sha(data),git_blob_sha1=gitsha(data),mode="100644",physical_path=str(path))
   manifest.append(row);entry=dict(path=rel,mode="100644",type="blob")
   if "/archive/"in rel:entry["sha"]=row["git_blob_sha1"]
   else:entry["content"]=data.decode()
   entries.append(entry)
  dump(P/"manifest.json",dict(schema="heptatorch.complete-publication-files.v1",files=manifest,
   root_owns_commit_and_ref=True,binary_blobs_uploaded=False,scope=catalog["scope"]))
  dump(P/"tree-entries.json",entries)
  summary=dict(status="PASS_PREPARED_TWO_COLD_PRODUCT_REPORT_INCREMENT_ONLY",payload_files=len(manifest),
   payload_bytes=sum(r["bytes"]for r in manifest),original_files=len(files),original_bytes=sum(r["bytes"]for r in files),
   cas_objects=len(objects),archive_bytes=len(raw),archive_sha256=sha(raw),parts=parts,omitted_originals=len(omitted),
   manifest_sha256=sha((P/"manifest.json").read_bytes()),tree_entries_sha256=sha((P/"tree-entries.json").read_bytes()),
   all52_pairs_included=True,all_actual_reports_included=True,transitive_source_physical_bytes_all_included=False,
   actual_physical_roundtrip=True,binary_blobs_uploaded=False,git_mutated=False)
  dump(P/"report.json",summary);transport=P/"zlib-transport-v1";transport.mkdir();rows=[]
  for label,name in(("cold-increment-tree","tree-entries.json"),("cold-increment-manifest","manifest.json"),("cold-increment-report","report.json")):
   data=stable(P/name)[0];compressed=zlib.compress(data,9);folder=transport/label;folder.mkdir();write(folder/"complete-original.zlib",compressed);chunks=[]
   for i,off in enumerate(range(0,len(compressed),45000)):
    part=compressed[off:off+45000];encoded=base64.b64encode(part);filename="chunk-%04d.txt"%i;write(folder/filename,encoded)
    chunks.append(dict(path=filename,bytes=len(encoded),sha256=sha(encoded),raw_bytes=len(part),raw_sha256=sha(part)))
   item=dict(label=label,original_path=str(P/name),original_bytes=len(data),original_sha256=sha(data),
    compressed_bytes=len(compressed),compressed_sha256=sha(compressed),chunks=chunks)
   dump(folder/"index.json",item);rows.append(item)
  dump(transport/"report.json",dict(status="PASS_COMPLETE_TEXT_TRANSPORT_PREPARATION_ONLY",files=rows))
  binary_transport=P/"binary-transport-v1";binary_transport.mkdir()
  for ordinal,part in enumerate(parts):
   data=stable(ep/part["path"],part["sha256"])[0];folder=binary_transport/("part-%04d"%ordinal);folder.mkdir();chunks=[]
   for i,off in enumerate(range(0,len(data),45000)):
    piece=data[off:off+45000];encoded=base64.b64encode(piece);filename="chunk-%04d.txt"%i;write(folder/filename,encoded)
    chunks.append(dict(path=filename,bytes=len(encoded),sha256=sha(encoded),raw_bytes=len(piece),raw_sha256=sha(piece)))
   dump(folder/"index.json",dict(original_path=str(ep/part["path"]),bytes=len(data),sha256=sha(data),git_blob_sha1=gitsha(data),
    chunks=chunks,encoding="base64",chunk_raw_bytes=45000))
  print(json.dumps(summary,sort_keys=True),flush=True)
 except BaseException:
  if not(P/"failure.json").exists():dump(P/"failure.json",dict(status="FAIL_READ_ONLY_COLD_INCREMENT_PACKAGE",traceback=traceback.format_exc(),native_executed=False))
  raise
if __name__=="__main__":main()
