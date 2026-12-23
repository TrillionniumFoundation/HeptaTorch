"""Freeze exact live-root detach source, cold products, original tests, failures and raw evidence."""
import hashlib,io,json,lzma,os,stat,subprocess,sys,tarfile
from pathlib import Path
R=Path("/home/qq/heptatorch-c491-r41-recovery/HeptaTorch")
DEST=R/"artifacts/current_runtime/rankn_live_root_detach_r43_v2/complete"
ROOTS=["tools/current_runtime/rankn_live_root_detach_r43_v1","tools/current_runtime/rankn_live_root_detach_r43_v2","build/package-live-root-detach-v6-r2/generate-report.json","build/source-live-root-detach-v6-r2/generate-report.json","build/source-live-root-detach-v6-r2/SOURCE_INPUTS.json","build/source-live-root-detach-v6-r2-exact","build/source-live-root-detach-v6-r2-reverse","build/native-live-root-detach-v6-r2-cold","build/live-root-detach-r2-static-cold-supervision","build/live-root-detach-r2-cold-source-binding-v2","build/public-version12-candidate-live-root-detach-r2","build/public-version12-candidate-live-root-detach-r2-supervision","build/public10-live-root-detach-r2","build/public-detach-diagnostic-v6-v1","build/live-root-detach-v6-r2-evidence-receipts","tools/current_runtime/public_tensor_version_r43_v1/version12","build/public-version12-candidate-v6","build/public-version12-candidate-v6-supervision","build/public-version12-torch-v1","build/public-version12-torch-supervision-v1"]
if(R/"build/native-live-root-detach-v6-r2").exists():ROOTS.append("build/native-live-root-detach-v6-r2")
ROOTS.extend(["tools/current_runtime/public_complex_version_joint_r43_v1/regression","tools/current_runtime/public_complex_version_joint_r43_v1/after-index.json"])
ROOTS=sorted(set(ROOTS))
RESTORE="\"\"\"Restore every selected original file and directory from the verified evidence archive.\"\"\"\nimport argparse,hashlib,json,os,tarfile\nfrom pathlib import Path,PurePosixPath\ndef need(x,message):\n if not x:raise ValueError(message)\ndef main():\n p=argparse.ArgumentParser(allow_abbrev=False)\n p.add_argument(\"--archive\",type=Path,required=True);p.add_argument(\"--output\",type=Path,required=True)\n a=p.parse_args();need(a.archive.is_absolute()and a.output.is_absolute(),\"absolute paths required\")\n need(not a.output.exists(),\"fresh output required\")\n a.output.mkdir(mode=0o700)\n seen=set();directories=[];manifest=None\n with tarfile.open(a.archive,\"r:xz\")as archive:\n  for member in archive:\n   name=member.name;path=PurePosixPath(name)\n   need(not path.is_absolute()and all(x not in(\"\",\"..\",\".\")for x in path.parts),\"safe relative member\")\n   need(name not in seen,\"unique member\");seen.add(name)\n   if name==\"META/ARCHIVE-MANIFEST.json\":\n    need(manifest is None and member.isfile(),\"one manifest\")\n    raw=archive.extractfile(member).read();manifest=json.loads(raw)\n    q=a.output/name;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(raw);os.chmod(q,member.mode)\n    continue\n   need(manifest is not None and name in manifest[\"members\"],\"manifest precedes exact members\")\n   row=manifest[\"members\"][name];q=a.output/name\n   need(member.mode==row[\"mode\"],\"exact member mode\")\n   if row[\"type\"]==\"directory\":\n    need(member.isdir(),\"directory type\");q.mkdir(parents=True,exist_ok=True);directories.append((q,row[\"mode\"]))\n   else:\n    need(member.isfile(),\"regular member only\");q.parent.mkdir(parents=True,exist_ok=True)\n    data=archive.extractfile(member).read()\n    need(len(data)==row[\"bytes\"]and hashlib.sha256(data).hexdigest()==row[\"sha256\"],\"exact file bytes\")\n    with q.open(\"xb\")as f:f.write(data);f.flush();os.fsync(f.fileno())\n    os.chmod(q,row[\"mode\"])\n    need(q.read_bytes()==data and(q.stat().st_mode&0o7777)==row[\"mode\"],\"restored file readback\")\n need(manifest is not None and seen==set(manifest[\"members\"])|{\"META/ARCHIVE-MANIFEST.json\"},\"complete member set\")\n for q,mode in sorted(directories,key=lambda x:len(x[0].parts),reverse=True):os.chmod(q,mode)\n print(json.dumps({\"status\":\"PASS_RESTORED_SELECTED_EVIDENCE\",\"members\":len(manifest[\"members\"]),\"files\":sum(v[\"type\"]==\"file\"for v in manifest[\"members\"].values()),\"scope\":manifest[\"scope\"],\"external_native_products_not_restored\":manifest[\"external_native_products\"]},sort_keys=True))\nif __name__==\"__main__\":main()\n"
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def physical(p):return{k:str(getattr(p.lstat(),k))for k in FIELDS}
def get(p):
 before=physical(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1,str(p)
 b=p.read_bytes();assert physical(p)==before,str(p)
 return b,{**pin(b),"mode":stat.S_IMODE(s.st_mode),"physical":before,"type":"file"}
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
def enumerate_roots():
 found={}
 for rel in ROOTS:
  p=R/rel;assert p.exists()and not p.is_symlink(),rel
  entries=[p]+(list(p.rglob("*"))if p.is_dir()else[])
  for q in entries:
   s=q.lstat();assert not q.is_symlink()and(stat.S_ISDIR(s.st_mode)or(stat.S_ISREG(s.st_mode)and s.st_nlink==1)),str(q)
   found[str(q.relative_to(R))]=q
 return dict(sorted(found.items()))
DEST.mkdir(parents=True,mode=0o755)
paths=enumerate_roots();members={}
for rel,p in paths.items():
 if p.is_dir():members[rel]={"type":"directory","mode":stat.S_IMODE(p.stat().st_mode),"physical":physical(p)}
 else:members[rel]=get(p)[1]
external={}
for version in("v6",):
 for name in("heptatorch","runtime.hepta","manifest.json","build.json"):
  rel="build/native-v31-mixed-grad-query-"+version+"/"+name;b,row=get(R/rel)
  external[rel]={**row,"reason":"Pinned native product outside the selected evidence roots; preserve original cold source/products separately. No selected evidence member omitted."}
producer_raw,producer_pin=get(Path(__file__).resolve())
manifest={"schema":1,"scope":"Independent live-root detach admission increment on frozen V6. One complete candidate function changed and moved scan02 to scan03; all other complete bodies unchanged. Includes full forward and inverse 47-file trees, all new 43-object/one-link cold products and original streams, unchanged actual Torch Version12 reference with original 4/12 failure and new 12/12/lifetime12/wire12 pass, full same-image joint14 public10 original regression streams, original static module-cycle failure and build source-root binding failure. No V32 or clone result is transferred to this image. Full rewrite completeness is not claimed; archive integrity is separate from functional qualification.","selected_roots":ROOTS,"all_selected_members_included":True,"no_selected_member_excluded":True,"members":members,"external_native_products":external,"producer":producer_pin}
manifest_raw=enc(manifest);put(DEST/"ARCHIVE-MANIFEST.json",manifest_raw);put(DEST/"RESTORE.py",RESTORE.encode());put(DEST/"ARCHIVE.py",producer_raw)
archive=DEST/"evidence.tar.xz"
with archive.open("xb")as backing:
 with lzma.LZMAFile(backing,"w",format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,filters=[{"id":lzma.FILTER_LZMA2,"preset":6,"dict_size":1<<26}])as compressed:
  with tarfile.open(fileobj=compressed,mode="w|",format=tarfile.PAX_FORMAT)as tar:
   meta=tarfile.TarInfo("META/ARCHIVE-MANIFEST.json");meta.size=len(manifest_raw);meta.mode=0o644;meta.mtime=0;meta.uid=meta.gid=0;meta.uname=meta.gname="";tar.addfile(meta,io.BytesIO(manifest_raw))
   for rel,p in paths.items():
    row=members[rel];info=tarfile.TarInfo(rel);info.mode=row["mode"];info.mtime=0;info.uid=info.gid=0;info.uname=info.gname=""
    if row["type"]=="directory":info.type=tarfile.DIRTYPE;tar.addfile(info)
    else:
     b,now=get(p);assert now==row,rel;info.size=len(b);tar.addfile(info,io.BytesIO(b))
 backing.flush();os.fsync(backing.fileno())
seen=set();bytes_readback=0
with tarfile.open(archive,"r:xz")as tar:
 for info in tar:
  assert info.name not in seen;seen.add(info.name)
  assert info.uid==info.gid==info.mtime==0 and info.uname==info.gname==""
  if info.name=="META/ARCHIVE-MANIFEST.json":assert tar.extractfile(info).read()==manifest_raw;continue
  row=members[info.name];p=paths[info.name];assert info.mode==row["mode"]
  if row["type"]=="directory":assert info.isdir()
  else:
   assert info.isfile();b=tar.extractfile(info).read();actual,now=get(p)
   assert b==actual and now==row,info.name;bytes_readback+=len(b)
assert seen==set(members)|{"META/ARCHIVE-MANIFEST.json"}
assert set(enumerate_roots())==set(paths)
for rel,p in paths.items():
 if p.is_dir():assert physical(p)==members[rel]["physical"]
 else:assert get(p)[1]==members[rel]
for rel,row in external.items():assert get(R/rel)[1]=={k:v for k,v in row.items()if k!="reason"}
restored=R/"build/live-root-detach-r2-complete-restore-verification-v1"
argv=[sys.executable,"-I","-S","-B",str(DEST/"RESTORE.py"),"--archive",str(archive),"--output",str(restored)]
completed=subprocess.run(argv,capture_output=True)
put(DEST/"restore.stdout",completed.stdout);put(DEST/"restore.stderr",completed.stderr)
assert completed.returncode==0,(completed.returncode,completed.stderr.decode())
for rel,row in members.items():
 p=restored/rel;assert stat.S_IMODE(p.stat().st_mode)==row["mode"]
 if row["type"]=="file":
  b=p.read_bytes();assert pin(b)=={k:row[k]for k in("bytes","sha256")}
 else:assert p.is_dir()
blob=archive.read_bytes();parts=[]
if len(blob)<=10000000:
 parts=[{"path":archive.name,**pin(blob),"git_blob_sha1":hashlib.sha1(b"blob "+str(len(blob)).encode()+b"\0"+blob).hexdigest()}]
else:
 for i,at in enumerate(range(0,len(blob),10000000),1):
  b=blob[at:at+10000000];name="evidence.tar.xz.part-%04d"%i;put(DEST/name,b);parts.append({"path":name,**pin(b),"git_blob_sha1":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()})
 assert b"".join((DEST/x["path"]).read_bytes()for x in parts)==blob
index={"schema":1,"archive":pin(blob),"parts":parts,"manifest":pin(manifest_raw),"restore":pin(RESTORE.encode()),"producer":pin(producer_raw),"source_files":sum(x["type"]=="file"for x in members.values()),"source_directories":sum(x["type"]=="directory"for x in members.values()),"source_bytes":bytes_readback,"all_selected_file_bytes_compared_exactly":True,"all_selected_modes_compared_exactly":True,"all_source_physical_identities_unchanged":True,"full_restoration_bytes_and_modes_verified":True,"original_outputs_preserved":True}
put(DEST/"INDEX.json",enc(index))
receipt={"status":"PASS_COMPLETE_SELECTED_EVIDENCE_ARCHIVE","scope":manifest["scope"],"index":pin((DEST/"INDEX.json").read_bytes()),"manifest":pin(manifest_raw),"archive":pin(blob),"parts":parts,"source_files":index["source_files"],"source_directories":index["source_directories"],"source_bytes":bytes_readback,"restore_process":{"argv":argv,"exit_code":completed.returncode,"stdout":pin(completed.stdout),"stderr":pin(completed.stderr)},"full_restoration_bytes_and_modes_verified":True,"all_source_bytes_and_nine_fields_unchanged":True}
put(DEST/"VERIFICATION.json",enc(receipt))
publication={}
for p in sorted(DEST.iterdir()):
 if p.is_file()and not(p.name=="evidence.tar.xz"and len(parts)>1):
  b=p.read_bytes();publication[str(p.relative_to(R))]={**pin(b),"mode":stat.S_IMODE(p.stat().st_mode),"git_blob_sha1":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
put(DEST/"PUBLISH.json",enc({"schema":1,"files":publication,"commit_or_ref_updated":False,"raw_originals_kept_on_ai395":True}))
print(json.dumps({"status":receipt["status"],"destination":str(DEST),"files":publication,"publish":pin((DEST/"PUBLISH.json").read_bytes()),"counts":{"files":index["source_files"],"directories":index["source_directories"],"bytes":bytes_readback},"original_qualification_failures_preserved":True},sort_keys=True),flush=True)
