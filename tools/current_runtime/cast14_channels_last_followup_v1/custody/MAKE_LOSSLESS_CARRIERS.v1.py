#!/usr/bin/env python3
"""Lossless source relation and original diagnostic custody; no HIA/native execution."""
import base64,hashlib,json,os,resource,signal,stat,struct,time,zipfile,zlib
from pathlib import Path
ROOT=Path("/home/qq/HeptaTorch-work/owner-cast56-followup-r68-v1");OUT=ROOT/"custody-v1"
resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(90)
START=time.monotonic();CPU=time.process_time()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
 return pin(b)
def stable(p):
 a=p.stat();b=p.read_bytes();c=p.stat()
 v=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode)
 assert not p.is_symlink()and v(a)==v(c)
 return b,dict(mode=stat.S_IMODE(a.st_mode),mtime_ns=str(a.st_mtime_ns),size=str(a.st_size),device=str(a.st_dev),inode=str(a.st_ino),ctime_ns=str(a.st_ctime_ns))
def pages(name,b):
 folder=OUT/name;folder.mkdir();rows=[]
 for index,offset in enumerate(range(0,len(b),32768)):
  part=b[offset:offset+32768];value=dict(schema="heptatorch.exact-byte-transport32k.v1",index=index,offset=offset,content=pin(part),base64=base64.b64encode(part).decode())
  path="part-%04d.json"%index;raw=enc(value);rows.append(dict(path=path,content=put(folder/path,raw),decoded=pin(part),offset=offset))
 restored=b""
 for row in rows:
  raw=(folder/row["path"]).read_bytes();assert pin(raw)==row["content"];j=json.loads(raw);d=base64.b64decode(j["base64"],validate=True);assert pin(d)==j["content"]==row["decoded"]and len(restored)==j["offset"];restored+=d
 assert restored==b
 index=dict(schema="heptatorch.complete32k-transport-index.v1",payload=pin(b),part_count=len(rows),parts=rows,all_parts_actual_inverse_equal=True)
 put(folder/"INDEX.json",enc(index));return index
assert not OUT.exists()and os.nice(0)==19;OUT.mkdir()
source=ROOT/"source-result-v1";packed,physical=stable(source/"COMPLETE_SOURCE_RELATION.json.zlib")
assert pin(packed)==dict(bytes=502861,sha256="a0583d661b2e980ef07aeebb09e1038cd8256d48b54a939d09e70238bc40fdf7",git_blob_sha="43aca7b91004b4b7f6b0032595b30b6b6349ff9f")
d=zlib.decompressobj();decoded=d.decompress(packed)+d.flush();assert d.eof and not d.unused_data and not d.unconsumed_tail
assert decoded==(source/"COMPLETE_SOURCE_RELATION.json").read_bytes()
relation=json.loads(decoded);gate=json.loads((ROOT/"source-gate-v1/REPORT.json").read_bytes())
assert relation["candidate_runtime"]==gate["runtime"]and relation["source_counts"]==gate["source_counts"]and len(relation["all113_files"])==113
assert len(relation["all64_units"])==64 and len(relation["all4711_functions"])==4711
assert sum(not x["unchanged"]for x in relation["all4711_functions"])==1
for row in relation["all113_files"]:assert pin((source/"package"/row["path"]).read_bytes())==row["after"]
assert relation["changed_unit"]["after"].encode()==(source/"package"/relation["changed_unit"]["path"]).read_bytes()
assert relation["full_PROFILE_after"].encode()==(source/"package/PROFILE.json").read_bytes()
assert relation["full_ENTRY_after"].encode()==(source/"ENTRY.py").read_bytes()
correction=dict(schema="heptatorch.captured-source-census-correction.v1",original_construction_report=pin((source/"REPORT.json").read_bytes()),original_relation=pin(decoded),original_raw_field_value=relation["all64_imported_call_occurrences"],original_field_is_not_valid_import_census=True,reason="The constructor regex counted external fn declarations among local definitions; its auxiliary imported-call sum consequently reported zero.",authoritative_original_builder_census_report=pin((ROOT/"source-gate-v1/REPORT.json").read_bytes()),all64_imported_call_instructions=gate["all64_imported_call_instructions"],all64_call_instructions=gate["all64_call_instructions"],original_reports_unchanged=True,source_files_unchanged=True)
assert correction["original_raw_field_value"]==0 and correction["all64_imported_call_instructions"]==27758
put(OUT/"CENSUS_CORRECTION.json",enc(correction))
sindex=pages("source-relation",packed)
members=[]
dirs=("actual-lawful-prefix-v1","actual-lawful-prefix-remaining4-v1","actual-patched-readonly-owners-v1")
for name in dirs:
 for p in sorted((ROOT/name).rglob("*")):
  if p.is_file():
   body,physical=stable(p);members.append(dict(path=p.relative_to(ROOT).as_posix(),content=pin(body),physical_decimal_strings=physical))
assert members and len({m["path"]for m in members})==len(members)
archive=OUT/"COMPLETE_DIAGNOSTIC_ORIGINALS.zip"
with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=False)as z:
 for row in members:
  raw,_=stable(ROOT/row["path"]);assert pin(raw)==row["content"]
  zi=zipfile.ZipInfo(row["path"],(1980,1,1,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;zi.external_attr=(stat.S_IFREG|row["physical_decimal_strings"]["mode"])<<16
  z.writestr(zi,raw,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
wire=archive.read_bytes()
with zipfile.ZipFile(archive)as z:
 assert z.namelist()==[r["path"]for r in members]
 for info,row in zip(z.infolist(),members):
  raw=z.read(info);assert pin(raw)==row["content"]and raw==(ROOT/row["path"]).read_bytes()
  h=struct.unpack_from("<IHHHHHIIIHH",wire,info.header_offset);assert h[0]==0x04034b50
  at=info.header_offset+30+h[9]+h[10];compressed=wire[at:at+info.compress_size];infl=zlib.decompressobj(-15);body=infl.decompress(compressed)+infl.flush()
  assert infl.eof and not infl.unused_data and not infl.unconsumed_tail and body==raw and zlib.crc32(raw)&0xffffffff==info.CRC
index=dict(schema="heptatorch.cast14.complete-diagnostic-originals-index.v1",archive=pin(wire),member_count=len(members),decoded_bytes=sum(x["content"]["bytes"]for x in members),members=members,all_members_complete_CRC_SHA_Git_EOF_actual_inverse_equal=True,all_original_files_unchanged=True,original_case32_whole_diagnostic_status="FAIL_READONLY_WRITE_GUARD",remaining4_original_prefixes="PASS",patched_readonly5="PASS",new_native_execution=False)
put(OUT/"DIAGNOSTIC_INDEX.json",enc(index))
dindex=pages("diagnostics",wire)
used=time.process_time()-CPU;wall=time.monotonic()-START;assert used<=60 and wall<=90
report=dict(schema="heptatorch.cast14.lossless-custody-preparation.v1",status="PASS",limits=dict(CPU_seconds=60,wall_seconds=90,address_space_bytes=536870912,nice=19),CPU_seconds=used,wall_seconds=wall,maxrss_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,source_relation=pin(decoded),source_zlib=pin(packed),source_parts=sindex["part_count"],diagnostic_archive=pin(wire),diagnostic_parts=dindex["part_count"],diagnostic_members=len(members),decoded_diagnostic_bytes=index["decoded_bytes"],original_failures_unchanged=True,native_VM_Torch_executed=False)
put(OUT/"REPORT.json",enc(report));signal.alarm(0);print(enc(report).decode(),flush=True)
