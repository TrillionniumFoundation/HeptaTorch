#!/usr/bin/env python3
import base64,hashlib,json,os,stat,struct,zlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
R=Path("/tmp/heptatorch-mixed48-selected-reference-r115-v1");R.mkdir()
original="/data/heptatorch-f64-mixed48-reference-r114-v1/actual-v1/"
cfg=json.loads((HERE/"input.json").read_bytes());pins=json.loads(cfg["reference_pins"])
index=Path("/tmp/heptatorch-mixed48-reference-git-r115-v1/packet/archive-index.json").read_bytes()
assert len(index)==10634 and hashlib.sha256(index).hexdigest()=="8ebc685a7409e9f41459b8eca60491c1e5532bf32308837edca9ce20ec06de7a"
manifest=json.loads(index);by={x["original_path"]:x for x in manifest["rows"]}
p=Path("/tmp/heptatorch-mixed48-reference-git-r115-v1/packet/part-0000.b64")
ascii=p.read_bytes()
if len(ascii)==cfg["part"]["bytes"]+1 and ascii.endswith(b"\n"):ascii=ascii[:-1]
assert len(ascii)==cfg["part"]["bytes"] and hashlib.sha256(ascii).hexdigest()==cfg["part"]["sha256"]
b=base64.b64decode(ascii,validate=True);position=0;members={}
while position+30<=len(b) and b[position:position+4]==b"PK\x03\x04":
 h=struct.unpack_from("<4s5H3I2H",b,position);method=h[3];crc=h[6];compressed=h[7];length=h[8];nl,el=h[-2:];name=b[position+30:position+30+nl].decode();extra=b[position+30+nl:position+30+nl+el];i=0
 while i+4<=len(extra):
  tag,n=struct.unpack_from("<HH",extra,i);v=extra[i+4:i+4+n];i+=4+n
  if tag==1:
   j=0
   if length==0xffffffff:length=struct.unpack_from("<Q",v,j)[0];j+=8
   if compressed==0xffffffff:compressed=struct.unpack_from("<Q",v,j)[0]
 start=position+30+nl+el;end=start+compressed
 if end>len(b):break
 raw=zlib.decompress(b[start:end],-15) if method==8 else b[start:end]
 assert len(raw)==length and (zlib.crc32(raw)&0xffffffff)==crc
 if name=="manifest.json":assert raw==index
 else:
  row=next(x for x in manifest["rows"] if x["member"]==name);assert len(raw)==row["bytes"] and hashlib.sha256(raw).hexdigest()==row["sha256"];members[row["original_path"]]=raw
 position=end
custody=Path(cfg["custody_source"]);before=custody.stat();content=custody.read_bytes();after=custody.stat();assert (before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_ctime_ns)==(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns)
assert len(content)==12636109 and hashlib.sha256(content).hexdigest()=="0e033c5195f77e27931f40ab642aaebdc53f109dc1f5d6e2964b83dd1808ba92"
rows=[]
for relative,wanted in pins["files"].items():
 name=original+relative;expected=by[name];assert wanted=={k:expected[k] for k in ("bytes","sha256")}
 if relative in ("complete-private-before.json","complete-private-after.json"):
  raw=content;origin=dict(method="whole-SHA content-addressed reconstruction",source=str(custody),original_fixed344_qualification_transferred=False)
 elif name in members:raw=members[name];origin=dict(method="complete ZIP local member with CRC/SHA from first full Git part",part_blob=cfg["part"]["blob"])
 else:raw=cfg["whole_reads"][name].encode();origin=dict(method="complete h_read_multiple_files original48 input")
 assert len(raw)==wanted["bytes"] and hashlib.sha256(raw).hexdigest()==wanted["sha256"]
 out=R/relative;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(raw);os.chmod(out,expected["mode"]);assert out.read_bytes()==raw and stat.S_IMODE(out.stat().st_mode)==expected["mode"]
 rows.append(dict(relative=relative,original_path=name,new_path=str(out),**wanted,mode=expected["mode"],origin=origin))
(HERE/"reference-pins.json").write_text(cfg["reference_pins"])
report=dict(schema="heptatorch.mixed48.selected9-complete-content-restoration.v1",status="PASS_ALL_NINE_ACTUAL48_REFERENCE_FILES",whole_archive_restored=False,full37_archive_still_independent=True,files=rows,original_actual_PID=2238583,numerical_qualification_transferred=False,native_or_Torch_executed=False)
(HERE/"restore-report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps(dict(status=report["status"],files=len(rows),root=str(R))),flush=True)
