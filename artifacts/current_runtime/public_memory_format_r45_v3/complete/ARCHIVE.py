#!/usr/bin/env python3
"""Preserve complete public memory-format source, all original failures and final raw streams without duplicate payloads."""
import hashlib,io,json,lzma,os,stat,subprocess,sys,tarfile
from pathlib import Path
R=Path("/home/qq/heptatorch-c491-r41-recovery/HeptaTorch")
D=R/"artifacts/current_runtime/public_memory_format_r45_v3/complete"
ROOTS=["tools/current_runtime/public_memory_format_r45_v1","tools/current_runtime/public_memory_format_r45_v2","tools/current_runtime/public_memory_format_r45_v3","tools/current_runtime/public_leaf_view_broad_r45_v1","tools/current_runtime/public_complex_version_joint_r43_v1/regression","build/leaf-view-lazy-metadata-client-r45-v1","build/rankn-f64-complex-v19-client","build/public-memory-format-client-r45-v1","build/public-memory-format-client-r45-v2","build/public-memory-format-client-r45-v3","build/public-memory-format-client-reversed-r45-v1","build/public-memory-format-client-reversed-r45-v2","build/public-memory-format-client-reversed-r45-v3","build/leaf-view-legacy14-membership-baseline-v1","build/leaf-view-legacy2130-joint-v1","build/leaf-view-legacy2130-joint-v1-inputs","build/leaf-view-legacy2130-lc14-joint-v1","build/leaf-view-legacy2130-memory14-joint-v1-inputs","build/leaf-view-legacy2130-memory14-seed-joint-v1-r2","build/leaf-view-legacy2130-memory14-seed-joint-v1-r2-inputs","build/leaf-view-legacy2130-memory14-v2-seed-joint","build/leaf-view-legacy2130-memory14-v2-seed-joint-inputs","build/leaf-view-legacy2130-memory14-v3-seed-joint","build/leaf-view-legacy2130-memory14-v3-seed-joint-inputs","build/leaf-view-current-public10-joint-v1","build/leaf-view-public10-memory14-seed-joint-v1-r2","build/leaf-view-public10-memory14-v2-seed-joint","build/leaf-view-public10-memory14-v3-seed-joint","build/leaf-view-public10-memory14-v3-error-transition","build/public-memory-warning-wire-transition-v2","build/public-memory-warning-wire-transition-v3","build/f32-mixed16-native-memory14-seed-joint-v1-r2","build/f32-mixed16-native-memory14-v2-seed-joint","build/f32-mixed16-native-memory14-v3-seed-joint","build/public-memory-format-warning-audit-r45-v1","build/public-memory-format-error-status-audit-r45-v1","artifacts/current_runtime/public_memory_format_r45_v3/qualification","build/archive-public-memory-format-r45-complete-v1.py","build/public-memory-archive-derivation-v1.json","build/archive-f32-mul-r45-complete-v1.py","build/prepare-public-memory-release-v1.py"]
RESTORE="#!/usr/bin/env python3\n\"\"\"Restore every original member from a lossless content-deduplicated evidence bundle.\"\"\"\nimport argparse,hashlib,json,os,tarfile,tempfile\nfrom pathlib import Path,PurePosixPath\ndef need(ok,msg):\n if not ok:raise ValueError(msg)\ndef pin(b):return{\"bytes\":len(b),\"sha256\":hashlib.sha256(b).hexdigest()}\ndef safe(name):\n p=PurePosixPath(name);need(name and str(p)==name and not p.is_absolute()and all(x not in(\"\",\"..\",\".\")for x in p.parts),\"unsafe member path\");return p\ndef main():\n p=argparse.ArgumentParser(allow_abbrev=False);g=p.add_mutually_exclusive_group(required=True)\n g.add_argument(\"--archive\",type=Path);g.add_argument(\"--index\",type=Path);p.add_argument(\"--output\",type=Path,required=True);a=p.parse_args()\n src=a.archive or a.index;need(src.is_absolute()and a.output.is_absolute()and not a.output.exists(),\"absolute input and fresh output required\")\n joined=None\n if a.index:\n  ix=json.loads(a.index.read_bytes());joined=tempfile.TemporaryFile();h=hashlib.sha256();total=0\n  for row in ix[\"parts\"]:\n   name=row[\"path\"];need(safe(name).name==name,\"part must be a basename\")\n   raw=(a.index.parent/name).read_bytes();need(pin(raw)=={k:row[k]for k in(\"bytes\",\"sha256\")},\"part pin mismatch\");joined.write(raw);h.update(raw);total+=len(raw)\n  need({\"bytes\":total,\"sha256\":h.hexdigest()}==ix[\"archive\"],\"joined archive pin mismatch\");joined.seek(0);archive=tarfile.open(fileobj=joined,mode=\"r:xz\")\n else:archive=tarfile.open(a.archive,\"r:xz\")\n a.output.mkdir(mode=0o700);manifest=None;seen=set();restored=set();payload_seen=set();dirs=[]\n try:\n  with archive:\n   for member in archive:\n    safe(member.name);need(member.name not in seen,\"duplicate tar member\");seen.add(member.name)\n    need(member.uid==member.gid==member.mtime==0 and member.uname==member.gname==\"\",\"normalized archive headers\")\n    if member.name==\"META/ARCHIVE-MANIFEST.json\":\n     need(manifest is None and member.isfile(),\"one leading manifest\")\n     raw=archive.extractfile(member).read();manifest=json.loads(raw);need(manifest[\"schema\"]==\"heptatorch.complete-content-dedup.v1\",\"supported format\")\n     q=a.output/member.name;q.parent.mkdir(parents=True);q.write_bytes(raw);os.chmod(q,member.mode)\n     for name,row in manifest[\"members\"].items():\n      safe(name)\n      if row[\"type\"]==\"directory\":\n       q=a.output/name;q.mkdir(parents=True,exist_ok=True);dirs.append((q,row[\"mode\"]));restored.add(name)\n      else:need(row[\"type\"]==\"file\"and row[\"payload\"]in manifest[\"payloads\"],\"valid member payload\")\n     continue\n    need(manifest is not None and member.isfile(),\"manifest followed by regular payloads\")\n    need(member.name.startswith(\"payload/\")and len(member.name)==72,\"canonical payload name\")\n    sha=member.name[8:];need(sha in manifest[\"payloads\"]and sha not in payload_seen,\"unique known payload\")\n    row=manifest[\"payloads\"][sha];raw=archive.extractfile(member).read();need(pin(raw)=={\"bytes\":row[\"bytes\"],\"sha256\":sha},\"payload pin mismatch\")\n    need(member.size==row[\"bytes\"]and member.mode==0o644,\"payload header\")\n    for name in row[\"members\"]:\n     m=manifest[\"members\"][name];need(m[\"type\"]==\"file\"and m[\"payload\"]==sha and pin(raw)=={k:m[k]for k in(\"bytes\",\"sha256\")},\"member binds payload\")\n     q=a.output/name;q.parent.mkdir(parents=True,exist_ok=True)\n     with q.open(\"xb\")as f:f.write(raw)\n     os.chmod(q,m[\"mode\"]);restored.add(name)\n    payload_seen.add(sha)\n  need(manifest is not None and payload_seen==set(manifest[\"payloads\"])and restored==set(manifest[\"members\"]),\"complete original member population\")\n  for q,mode in sorted(dirs,key=lambda v:len(v[0].parts),reverse=True):os.chmod(q,mode)\n  print(json.dumps({\"status\":\"PASS_FULL_MEMBER_BYTES_AND_MODES_RESTORED\",\"files\":sum(r[\"type\"]==\"file\"for r in manifest[\"members\"].values()),\"directories\":len(dirs),\"payloads\":len(payload_seen),\"external_resources_not_restored\":manifest[\"external_resources\"]},sort_keys=True))\n finally:\n  if joined is not None:joined.close()\nif __name__==\"__main__\":main()\n"
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns","st_uid","st_gid")
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(p):return{k:str(getattr(p.lstat(),k))for k in FIELDS}
def read(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink(),"regular single-link file: "+str(p));before=physical(p)
 raw=p.read_bytes();need(before==physical(p),"file changed while reading: "+str(p))
 return raw,{**pin(raw),"mode":stat.S_IMODE(s.st_mode),"physical":before,"type":"file"}
def need(ok,msg):
 if not ok:raise ValueError(msg)
def put(p,raw):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==raw,"exact write: "+str(p))
def paths():
 out={}
 for name in ROOTS:
  p=R/name;need(p.exists()and not p.is_symlink(),"selected root present: "+name)
  for q in [p]+(list(p.rglob("*"))if p.is_dir()else[]):
   s=q.lstat();need(not q.is_symlink()and(stat.S_ISDIR(s.st_mode)or stat.S_ISREG(s.st_mode)),"supported selected member")
   out[str(q.relative_to(R))]=q
 return dict(sorted(out.items()))
def info(name,size=0,mode=0o644):
 t=tarfile.TarInfo(name);t.size=size;t.mode=mode;t.uid=t.gid=t.mtime=0;t.uname=t.gname="";return t
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and __debug__
D.mkdir(parents=True,exist_ok=False)
original=paths();members={};payloads={};payload_order=[]
for name,p in original.items():
 if p.is_dir():
  members[name]={"type":"directory","mode":stat.S_IMODE(p.stat().st_mode),"physical":physical(p)};continue
 raw,row=read(p);sha=row["sha256"];row["payload"]=sha;members[name]=row
 if sha in payloads:
  representative=R/payloads[sha]["representative"];actual,old=read(representative)
  need(actual==raw and len(actual)==payloads[sha]["bytes"],"actual duplicate bytes must be identical")
  payloads[sha]["members"].append(name)
 else:
  payloads[sha]={"bytes":len(raw),"sha256":sha,"representative":name,"members":[name]};payload_order.append(sha)
external={}
external["actual_torch_installation"]={"path":"/tmp/HeptaTorch-original35-ai395-original-oracle-prefix-v1/oracle","reason":"The original installed Torch/interpreter environment is external. Full frozen numerical references, original observers/controllers, complete case rows, native requests/responses, original failures and actual execution receipts under every selected run root are bundled; an entire installed environment is not claimed."}
for name,reason in [
 ("build/native-leaf-view-seed-operand-joint-r45-v1-r2/heptatorch","The exact qualified cumulative HIA image is an external product. This public-client increment leaves its bytes unchanged; its complete original cold qualification is published separately."),
 ("artifacts/current_runtime/leaf_view_f32_ctor_joint_r45_v1/evidence.tar.xz","The already published complete original 11f858 native evidence archive is an external dependency. Its executable was later retired by an independent cleanup process; the historical raw executions and actual retirement marker are bundled here.")]:
 raw,row=read(R/name)
 if name.startswith("build/"):need(pin(raw)=={"bytes":15331328,"sha256":"1fccca9a6d86f4c37d0f3407d4963e3b986c9b96507938a0e69ae23658c29574"},"exact qualified external image")
 external[name]={**row,"reason":reason}
producer=Path(__file__).resolve().read_bytes()
scope="Complete fourteen-module public memory-format V1, original warning-event V2 and public exception-boundary V3 source chain with full byte inverses; all selected original legacy13 success, lazy14 0/2080 failure, V1 2079/2080 warning failure, V2 4/34 fill-type failure, original public frame/type failures, final same-image original2130/14, public10 explicit contract/physical transitions, F32 mask16, full requests/responses/frames/replays and authoritative process receipts. Every file and empty directory under each selected root is included without exclusions. Original unit-test TemporaryDirectory cleanup behavior is unchanged; files removed by that original behavior are not claimed as saved. Installed interpreters/Torch and the explicitly listed native dependencies are external. The independent original100 full raw trees remain under their own frozen qualification index; its complete index/report is included here, no success is transferred. Complete35/16365 or full PyTorch replacement is not claimed."
payload_order.sort(key=lambda sha:(payloads[sha]["bytes"],sha))
manifest={"schema":"heptatorch.complete-content-dedup.v1","scope":scope,"selected_roots":ROOTS,"members":members,"payloads":payloads,"payload_order":payload_order,"external_resources":external,"all_selected_members_included":True,"no_selected_member_excluded":True,"producer":pin(producer),"restore":pin(RESTORE.encode())}
mraw=enc(manifest);put(D/"ARCHIVE-MANIFEST.json",mraw);put(D/"ARCHIVE-MANIFEST.json.xz",lzma.compress(mraw,format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=9));put(D/"RESTORE.py",RESTORE.encode());put(D/"ARCHIVE.py",producer)
total=sum(r["bytes"]for r in members.values()if r["type"]=="file");unique=sum(r["bytes"]for r in payloads.values())
print(json.dumps({"stage":"indexed","selected_files":sum(r["type"]=="file"for r in members.values()),"selected_directories":sum(r["type"]=="directory"for r in members.values()),"original_bytes":total,"unique_payloads":len(payloads),"unique_payload_bytes":unique,"deduplicated_bytes":total-unique},sort_keys=True),flush=True)
archive=D/"evidence.tar.xz"
with archive.open("xb")as backing:
 with lzma.LZMAFile(backing,"w",format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,filters=[{"id":lzma.FILTER_LZMA2,"preset":6,"dict_size":1<<26}])as compressed:
  with tarfile.open(fileobj=compressed,mode="w|",format=tarfile.PAX_FORMAT)as tar:
   tar.addfile(info("META/ARCHIVE-MANIFEST.json",len(mraw)),io.BytesIO(mraw))
   for sha in payload_order:
    row=payloads[sha];raw,now=read(R/row["representative"])
    expected=members[row["representative"]];need({**now,"payload":sha}==expected,"representative remains original")
    tar.addfile(info("payload/"+sha,len(raw)),io.BytesIO(raw))
 backing.flush();os.fsync(backing.fileno())
seen=set()
with tarfile.open(archive,"r:xz")as tar:
 for item in tar:
  need(item.name not in seen and item.uid==item.gid==item.mtime==0 and item.uname==item.gname=="","unique normalized tar header");seen.add(item.name)
  raw=tar.extractfile(item).read()
  if item.name=="META/ARCHIVE-MANIFEST.json":need(raw==mraw,"manifest exact bytes");continue
  sha=item.name[8:];need(item.name=="payload/"+sha and sha in payloads,"known payload")
  row=payloads[sha];need(item.mode==0o644 and pin(raw)=={"bytes":row["bytes"],"sha256":sha},"payload header and pin")
  for name in row["members"]:
   actual,now=read(original[name]);need(actual==raw and {**now,"payload":sha}==members[name],"each original file compares byte-for-byte with archived payload")
need(seen=={"META/ARCHIVE-MANIFEST.json"}|{"payload/"+x for x in payloads},"complete payload population")
blob=archive.read_bytes();parts=[]
for i,offset in enumerate(range(0,len(blob),10000000),1):
 raw=blob[offset:offset+10000000];name=archive.name if len(blob)<=10000000 else archive.name+".part-%04d"%i
 if name!=archive.name:put(D/name,raw)
 parts.append({"path":name,**pin(raw),"git_blob_sha1":hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()})
need(b"".join((D/r["path"]).read_bytes()for r in parts)==blob,"all exact parts reconstruct archive")
index={"schema":"heptatorch.complete-content-dedup-index.v1","archive":pin(blob),"parts":parts,"manifest":pin(mraw),"compressed_manifest":{"path":"ARCHIVE-MANIFEST.json.xz",**pin((D/"ARCHIVE-MANIFEST.json.xz").read_bytes())},"restore":pin(RESTORE.encode()),"producer":pin(producer),"original_files":sum(r["type"]=="file"for r in members.values()),"original_directories":sum(r["type"]=="directory"for r in members.values()),"original_bytes":total,"unique_payloads":len(payloads),"unique_payload_bytes":unique,"deduplicated_bytes":total-unique,"normalized_archive_headers":True,"lzma2_dictionary_bytes":1<<26,"all_original_files_compared_byte_for_byte_with_archived_payload":True,"all_original_modes_in_manifest":True,"no_original_selected_member_omitted":True}
put(D/"INDEX.json",enc(index))
restored=R/"build/public-memory-format-complete-restore-verification-v1"
argv=[sys.executable,"-I","-S","-B",str(D/"RESTORE.py"),"--archive",str(archive),"--output",str(restored)]
put(D/"restore.request.json",enc({"argv":argv}))
done=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE);put(D/"restore.stdout",done.stdout);put(D/"restore.stderr",done.stderr)
need(done.returncode==0,"restorer must succeed: "+done.stderr.decode(errors="replace"))
for name,row in members.items():
 p=restored/name;need(stat.S_IMODE(p.stat().st_mode)==row["mode"],"restored exact mode")
 if row["type"]=="directory":need(p.is_dir(),"restored directory")
 else:
  raw=p.read_bytes();actual,now=read(original[name]);need(raw==actual and pin(raw)=={k:row[k]for k in("bytes","sha256")}and {**now,"payload":row["payload"]}==row,"restored exact original bytes and unchanged original identity")
need(set(paths())==set(original),"original member population unchanged")
for name,p in original.items():need(physical(p)==members[name]["physical"],"nine original identity fields unchanged")
for name,row in external.items():
 if name!="actual_torch_installation":
  raw,now=read(R/name);need(now=={k:v for k,v in row.items()if k!="reason"},"external native pins unchanged")
receipt={"schema":"heptatorch.complete-content-dedup-verification.v1","status":"PASS_LOSSLESS_COMPLETE_EVIDENCE","scope":scope,"index":pin((D/"INDEX.json").read_bytes()),"archive":pin(blob),"parts":parts,"manifest":pin(mraw),"original_files":index["original_files"],"original_directories":index["original_directories"],"original_bytes":total,"unique_payload_bytes":unique,"all_original_file_bytes_and_modes_restored_and_compared":True,"all_original_nine_physical_fields_unchanged":True,"no_selected_member_omitted":True,"restore_process":{"argv":argv,"exit_code":done.returncode,"stdout":pin(done.stdout),"stderr":pin(done.stderr)},"raw_originals_preserved":True}
put(D/"VERIFICATION.json",enc(receipt))
publication={}
for p in sorted(D.iterdir()):
 if p.is_file()and p.name!="ARCHIVE-MANIFEST.json"and not(p.name==archive.name and len(parts)>1):
  raw=p.read_bytes();publication[str(p.relative_to(R))]={"absolute_path":str(p),"repository_path":str(p.relative_to(R)),**pin(raw),"mode":"100644","git_blob_sha1":hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()}
publish={"schema":"heptatorch.complete-evidence-publication.v1","status":"PASS","files":publication,"counts":{"files":len(publication),"bytes":sum(r["bytes"]for r in publication.values())},"no_git_commit_or_ref_updated":True}
put(D/"TRANSFER.json",enc(publish))
print(json.dumps({"status":receipt["status"],"destination":str(D),"transfer":{"path":str(D/"TRANSFER.json"),**pin((D/"TRANSFER.json").read_bytes())},"archive":pin(blob),"parts":parts,"index":pin((D/"INDEX.json").read_bytes()),"verification":pin((D/"VERIFICATION.json").read_bytes()),"original_files":index["original_files"],"original_directories":index["original_directories"],"original_bytes":total,"unique_payloads":len(payloads),"unique_payload_bytes":unique,"publication_files":len(publication),"publication_bytes":publish["counts"]["bytes"]},sort_keys=True),flush=True)
