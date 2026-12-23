#!/usr/bin/env python3
"""Freeze a lossless content-deduplicated derivative; never delete or modify original archives."""
import hashlib,io,itertools,json,lzma,os,stat,subprocess,sys,tarfile
from pathlib import Path
R=Path("/home/qq/heptatorch-c491-r41-recovery/HeptaTorch")
OLD=R/"artifacts/current_runtime/public_complex_version_joint_r43_v1/v6-complete"
OUT=R/"artifacts/current_runtime/public_complex_version_joint_r43_v1/v6-deduplicated-complete"
WORK=R/"build/public-api-v6-dedup-work-v1";WORK.mkdir(mode=0o700);CAS=WORK/"payloads";CAS.mkdir();OUT.mkdir(mode=0o700)
RESTORE="#!/usr/bin/env python3\n\"\"\"Restore every original archived member from complete content-deduplicated payloads.\"\"\"\nimport argparse,hashlib,json,os,shutil,tarfile,tempfile\nfrom pathlib import Path,PurePosixPath\ndef need(x,m):\n if not x:raise ValueError(m)\ndef pin(b):return {\"bytes\":len(b),\"sha256\":hashlib.sha256(b).hexdigest()}\ndef main():\n p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument(\"--archive\",type=Path,required=True);p.add_argument(\"--output\",type=Path,required=True);a=p.parse_args()\n need(a.archive.is_absolute()and a.output.is_absolute()and not a.output.exists(),\"fresh absolute destination\")\n payload=Path(tempfile.mkdtemp(prefix=\"heptatorch-api-cas-\",dir=a.output.parent));manifest=None;seen=set()\n try:\n  with tarfile.open(a.archive,\"r:xz\")as t:\n   for m in t:\n    need(m.isfile()and m.name not in seen,\"unique regular bundle member\");seen.add(m.name);raw=t.extractfile(m).read()\n    if m.name==\"MANIFEST.json\":need(manifest is None,\"single manifest\");manifest=json.loads(raw)\n    else:\n     path=PurePosixPath(m.name);need(len(path.parts)==2 and path.parts[0]==\"payloads\"and len(path.name)==64,\"safe payload name\")\n     need(hashlib.sha256(raw).hexdigest()==path.name,\"complete payload digest\");(payload/path.name).write_bytes(raw)\n  need(manifest is not None and seen=={\"MANIFEST.json\"}|{\"payloads/\"+h for h in manifest[\"payloads\"]},\"exact payload population\")\n  for h,v in manifest[\"payloads\"].items():need(pin((payload/h).read_bytes())==v,\"full payload bytes\")\n  a.output.mkdir(mode=0o700);dirs=[];files=0;total=0\n  for row in manifest[\"members\"]:\n   rel=PurePosixPath(row[\"name\"]);need(not rel.is_absolute()and \"..\"not in rel.parts and rel.parts,\"safe original member\")\n   dest=a.output.joinpath(*rel.parts);dest.parent.mkdir(mode=0o700,parents=True,exist_ok=True)\n   if row[\"type\"]==\"directory\":dest.mkdir(mode=0o700,exist_ok=True);dirs.append((dest,row[\"mode\"]))\n   else:\n    need(row[\"type\"]==\"file\",\"regular original member\");raw=(payload/row[\"sha256\"]).read_bytes();need(len(raw)==row[\"size\"],\"original size\")\n    with dest.open(\"xb\")as f:f.write(raw)\n    os.chmod(dest,row[\"mode\"]);need(dest.read_bytes()==raw,\"full original bytes read back\");files+=1;total+=len(raw)\n  for dest,mode in sorted(dirs,key=lambda x:len(x[0].parts),reverse=True):os.chmod(dest,mode)\n  print(json.dumps({\"status\":\"PASS_ALL_ORIGINAL_MEMBER_BYTES_AND_MODES_RESTORED\",\"files\":files,\"directories\":len(dirs),\"bytes\":total,\"external_payloads_omitted\":0},sort_keys=True))\n finally:shutil.rmtree(payload)\nif __name__==\"__main__\":main()\n"
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
def filepin(p):
 h=hashlib.sha256();n=0
 with p.open("rb")as f:
  while b:=f.read(1<<20):h.update(b);n+=len(b)
 return {"bytes":n,"sha256":h.hexdigest()}
rawindex=(OLD/"INDEX.json").read_bytes();assert pin(rawindex)=={"bytes":5472,"sha256":"313095f8a24f6389e5af2aed500368db792a63ca1e1d1d156b4340737b2206cb"}
index=json.loads(rawindex);archive=OLD/"evidence.tar.xz";assert filepin(archive)==index["archive"]
members=[];payloads={};total=0;duplicates=0;seen=set();original_manifest=None
with tarfile.open(archive,"r:xz")as t:
 for m in t:
  assert m.name not in seen and(m.isfile()or m.isdir());seen.add(m.name)
  row={"name":m.name,"type":"file"if m.isfile()else"directory","mode":m.mode,"uid":m.uid,"gid":m.gid,"uname":m.uname,"gname":m.gname,"mtime":m.mtime,"linkname":m.linkname,"pax_headers":m.pax_headers,"devmajor":m.devmajor,"devminor":m.devminor,"size":m.size}
  if m.isfile():
   b=t.extractfile(m).read();v=pin(b);h=v["sha256"];row.update(v);total+=len(b)
   if h in payloads:assert(CAS/h).read_bytes()==b;duplicates+=1
   else:put(CAS/h,b);payloads[h]=v
   if m.name=="META/ARCHIVE-MANIFEST.json":original_manifest=b;assert pin(b)==index["manifest"]
  members.append(row)
assert original_manifest is not None
oldm=json.loads(original_manifest);original_members=oldm["members"]
assert set(original_members)==seen-{"META/ARCHIVE-MANIFEST.json"}
for row in members:
 if row["name"]=="META/ARCHIVE-MANIFEST.json":continue
 old=original_members[row["name"]];assert row["mode"]==old["mode"]and row["type"]==old["type"]
 if row["type"]=="file":assert {k:row[k]for k in("bytes","sha256")}=={k:old[k]for k in("bytes","sha256")}
manifest={"schema":"heptatorch.public-api.complete-deduplicated-archive.v1","original_archive":index["archive"],"original_index":pin(rawindex),"original_manifest":pin(original_manifest),"members":members,"payloads":payloads,"all_original_members_included":True,"external_payloads_omitted":0,"original_files_including_META":sum(r["type"]=="file"for r in members),"original_directories":sum(r["type"]=="directory"for r in members),"original_bytes_including_META":total,"unique_payload_bytes":sum(v["bytes"]for v in payloads.values()),"unique_payload_count":len(payloads),"duplicates_compared_byte_for_byte":duplicates,"scope":"All old archive members, including all raw streams/failures/controllers/physical source manifest. No external-dependency exclusions."}
mr=enc(manifest);put(OUT/"MANIFEST.json",mr);put(OUT/"RESTORE.py",RESTORE.encode());put(OUT/"DEDUPLICATE.py",Path(__file__).read_bytes())
put(OUT/"ORIGINAL_INDEX.json",rawindex)
composition={"status":"ALL_OLD_MEMBERS_READ_AND_DEDUPLICATED","original_bytes":total,"unique_payload_bytes":manifest["unique_payload_bytes"],"unique_payload_count":len(payloads),"duplicate_files":duplicates,"largest_unique_payloads":sorted(payloads.values(),key=lambda x:x["bytes"],reverse=True)[:20]}
put(OUT/"COMPOSITION.json",enc(composition));print(json.dumps(composition,sort_keys=True),flush=True)
bundle=OUT/"evidence.tar.xz"
with bundle.open("xb")as rawout:
 with lzma.LZMAFile(rawout,"w",format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,filters=[{"id":lzma.FILTER_LZMA2,"preset":6,"dict_size":1<<26}])as x:
  with tarfile.open(fileobj=x,mode="w|",format=tarfile.PAX_FORMAT)as t:
   for name,b in itertools.chain([("MANIFEST.json",mr)],(("payloads/"+h,(CAS/h).read_bytes())for h in sorted(payloads))):
    m=tarfile.TarInfo(name);m.size=len(b);m.mode=0o600;m.mtime=m.uid=m.gid=0;m.uname=m.gname="";t.addfile(m,io.BytesIO(b))
 rawout.flush();os.fsync(rawout.fileno())
readback=set()
with tarfile.open(bundle,"r:xz")as t:
 for m in t:
  assert m.isfile()and m.name not in readback;readback.add(m.name);b=t.extractfile(m).read()
  if m.name=="MANIFEST.json":assert b==mr
  else:h=m.name.removeprefix("payloads/");assert b==(CAS/h).read_bytes()and pin(b)==payloads[h]
assert readback=={"MANIFEST.json"}|{"payloads/"+h for h in payloads}
rechecked=0
with tarfile.open(archive,"r:xz")as t:
 for m in t:
  if m.isfile():
   b=t.extractfile(m).read();assert b==(CAS/hashlib.sha256(b).hexdigest()).read_bytes();rechecked+=1
assert rechecked==manifest["original_files_including_META"]and filepin(archive)==index["archive"]
restoreout=R/"build/public-api-v6-dedup-full-restoration-v1"
argv=[sys.executable,"-I","-S","-B",str(OUT/"RESTORE.py"),"--archive",str(bundle),"--output",str(restoreout)]
result=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE);put(OUT/"restore.stdout",result.stdout);put(OUT/"restore.stderr",result.stderr);assert result.returncode==0,(result.returncode,result.stderr)
for row in members:
 p=restoreout/row["name"];assert stat.S_IMODE(p.stat().st_mode)==row["mode"]
 if row["type"]=="file":assert p.read_bytes()==(CAS/row["sha256"]).read_bytes()
 else:assert p.is_dir()
parts=[]
with bundle.open("rb")as f:
 i=0
 while b:=f.read(10000000):
  i+=1;name="evidence.tar.xz.part-%04d"%i;put(OUT/name,b);parts.append({"path":name,**pin(b),"git_blob_sha1":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()})
idx={"schema":1,"bundle":filepin(bundle),"manifest":pin(mr),"parts":parts,"restorer":pin(RESTORE.encode()),"producer":pin(Path(__file__).read_bytes()),"all_original_members_included":True,"external_payloads_omitted":0,"unique_payload_bytes":manifest["unique_payload_bytes"],"original_member_files":rechecked,"original_directories":manifest["original_directories"],"all_original_and_payload_bytes_compared":True,"full_restoration_bytes_and_modes_verified":True,"old_archive_and_parts_unchanged":True}
put(OUT/"INDEX.json",enc(idx));put(OUT/"VERIFICATION.json",enc({"status":"PASS_COMPLETE_LOSSLESS_DEDUPLICATION_AND_RESTORATION","index":pin((OUT/"INDEX.json").read_bytes()),"original_archive":index["archive"],"restore":{"argv":argv,"exit_code":result.returncode,"stdout":pin(result.stdout),"stderr":pin(result.stderr)},"full_restoration_bytes_and_modes_verified":True,"all_old_members_included":True,"external_payloads_omitted":0}))
publication={}
for p in sorted(OUT.iterdir()):
 if p.is_file()and p.name!="evidence.tar.xz":
  b=p.read_bytes();publication[str(p.relative_to(R))]={**pin(b),"git_blob_sha1":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest(),"mode":stat.S_IMODE(p.stat().st_mode)}
put(OUT/"PUBLISH.json",enc({"schema":1,"files":publication,"original_complete_archive_preserved":True,"commit_or_ref_updated":False}))
print(json.dumps({"status":"PASS_COMPLETE_LOSSLESS_DEDUPLICATION_AND_RESTORATION","path":str(OUT),"original_archive_bytes":index["archive"]["bytes"],"bundle":idx["bundle"],"unique_payload_bytes":manifest["unique_payload_bytes"],"parts":parts,"publish":pin((OUT/"PUBLISH.json").read_bytes())},sort_keys=True),flush=True)
