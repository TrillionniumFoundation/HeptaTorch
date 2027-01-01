#!/usr/bin/env python3
"""Preserve complete actual stdout controls, all110 fixture files and full origin census."""
import base64,hashlib,json,os,stat,sys,zipfile,zlib
from pathlib import Path
BASE=Path("/tmp/heptatorch-scalar-stdout-repair-v3")
ORIGIN=Path("/tmp/heptatorch-scalar-audit-failure-53038038595-v4")
PROC=Path("/tmp/heptatorch-scalar-audit-failure-53038038595-capture-process-v4")
OUT=Path("/tmp/heptatorch-scalar-stdout-repair-v3-archive")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def physical(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink(),"ordinary complete evidence")
 return[s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 before=physical(p);b=p.read_bytes();need(len(b)==before[2]and before==physical(p),"stable complete evidence EOF");return b,before
def emit(p,v):
 b=(json.dumps(v,indent=2,sort_keys=True)+"\n").encode()
 with p.open("xb")as f:need(f.write(b)==len(b),"whole evidence write");f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"complete evidence inverse");return pin(b)
need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated assertions")
need(not OUT.exists(),"new full actual capsule");OUT.mkdir();(OUT/"parts").mkdir()
proof=json.loads(read(BASE/"actual/COMPLETE_STDOUT_PROTOCOL_CONTROLS.json")[0])
need(len(proof["cases"])==len({r["name"]for r in proof["cases"]})==30 and len(proof["fixture_inputs"])==110,"all actual controls and full fixtures")
for row in proof["fixture_inputs"]:
 b,_=read(BASE/"actual/stdout-protocol-fixture"/row["path"]);need({k:pin(b)[k]for k in("bytes","sha256")}=={k:row[k]for k in("bytes","sha256")},"every whole actual fixture")
source={p.relative_to(BASE).as_posix():p for p in BASE.rglob("*")if p.is_file()}
for name in("REPORT.json","COMPLETE_MEMBER_CENSUS.json","SELECTED_COMPLETE_WORKER_FILES.json"):source["origin-capture/"+name]=ORIGIN/name
for name in("REQUEST.json","TERMINAL.json","stdout.bin","stderr.bin"):source["origin-capture/process/"+name]=PROC/name
source["controls/CAPTURE_ARCHIVE.py"]=Path(__file__)
source["controls/CAPTURE_OFFICIAL_FAILURE_V4.py"]=Path("/tmp/CAPTURE_SCALAR_AUDIT_FAILURE_53038038595_V4.py")
source["controls/RUN_CAPTURE_NETWORK_V2.py"]=Path("/tmp/RUN_SCALAR_AUDIT_CAPTURE_NETWORK_V2.py")
rows=[];path=OUT/"complete.zip"
with zipfile.ZipFile(path,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=9)as z:
 for name,p in sorted(source.items()):
  b,version=read(p);i=zipfile.ZipInfo(name,(1980,1,1,0,0,0));i.external_attr=0o100644<<16;i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,b,compresslevel=9);rows.append({"name":name,**pin(b),"CRC32":zlib.crc32(b)&0xffffffff,"current_readback_path":str(p),"current_readback_physical":version,"EOF":True})
with zipfile.ZipFile(path)as z:
 need(len(z.infolist())==len(rows),"whole archive member population")
 for info,row in zip(z.infolist(),rows):
  b=z.read(info);need(info.filename==row["name"]and info.CRC==row["CRC32"]and pin(b)=={k:row[k]for k in("bytes","sha256","git_blob_sha")},"every saved member full CRC/SHA/GitSHA/EOF")
for row in rows:need(physical(Path(row["current_readback_path"]))==row["current_readback_physical"],"all original complete inputs physically unchanged")
b,version=read(path);parts=[]
for index,offset in enumerate(range(0,len(b),524288)):
 chunk=b[offset:offset+524288];value={"schema":"heptatorch.full-binary-git-transport-part.v1","index":index,"offset":offset,"next_offset":offset+len(chunk),"part":pin(chunk),"complete_archive":pin(b),"encoding":"base64","data_base64":base64.b64encode(chunk).decode()};p=OUT/"parts"/("part-%04d.json"%index);ident=emit(p,value);parts.append({"name":p.name,**ident})
census={"schema":"heptatorch.scalar-audit.complete-actual-stdout-repair-capsule.v1","archive":pin(b),"physical_version":version,"members":rows,"member_count":len(rows),"decoded_bytes":sum(r["bytes"]for r in rows),"all_full_CRC_SHA_GitSHA_EOF":True,"all110_fixture_inputs_retained":True,"all30_complete_mutants_and_tracebacks":True,"original_official287MB_ZIP_inside_this_capsule":False,"native_executed":False}
cp=emit(OUT/"CENSUS.json",census);report={"status":"PASS_COMPLETE_ACTUAL30_STDOUT_CONTROLS_CAPSULE_CUSTODY","archive":pin(b),"members":len(rows),"decoded_bytes":census["decoded_bytes"],"census":cp,"transport_parts":parts,"controller":pin(Path(__file__).read_bytes()),"native_executed":False,"formal_aggregate_admission":False};emit(OUT/"REPORT.json",report);print(json.dumps(report),flush=True)
