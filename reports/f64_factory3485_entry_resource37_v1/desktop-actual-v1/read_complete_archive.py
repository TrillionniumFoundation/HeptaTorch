"""Read every byte of the fixed entry3485 source-proof archive after transport.

This is an archive consumer. It does not rerun any source proof, compiler,
native executable, Torch, or original35 numerical workload.
"""
import argparse,gzip,hashlib,json,os,stat,sys,zipfile
from pathlib import Path

ZIP_BYTES=32239020
ZIP_SHA="95903816f909c94383e71eb7f5615ce4d2d078cb9e9442efc73c5c85a104d645"
JOIN_BYTES=10697
JOIN_SHA="1d069ace73c90a275f245d0fb1c07b192b837b61dc3d5a590372d9257e8924bd"
MANIFEST_BYTES=98400
MANIFEST_SHA="34c392573b210de76facc405f22fd8cf95f1445db778477ea3f736142b6a1a81"
REPORT_GZIP_BYTES=11874374
REPORT_GZIP_SHA="8155c61f0a2c61f975fa5841716f14753384b26d049766315b312fb7bfe076aa"
REPORT_BYTES=526355556
REPORT_SHA="ab241c37525fe487bd122eb90f1487baf7011ffb114b102b57c520cf4e65de14"
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")

def need(condition,where):
 if not condition:raise ValueError("complete original archive: "+where)

def signature(path):
 s=path.lstat()
 need(path.resolve(strict=True)==path and stat.S_ISREG(s.st_mode) and s.st_nlink==1,"one regular nonalias original")
 return {k:getattr(s,k) for k in FIELDS}

def digest(stream,copy=None):
 n=0;h=hashlib.sha256()
 while True:
  b=stream.read(1048576)
  if not b:break
  n+=len(b);h.update(b)
  if copy is not None:copy.write(b)
 return {"bytes":n,"sha256":h.hexdigest()}

def identity(raw):
 return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}

def verify(parts_root,output):
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"ordinary isolated reader")
 parts_root=Path(parts_root).resolve(strict=True)
 output=Path(output).absolute()
 need(not output.exists() and not output.is_symlink(),"fresh readback root")
 output.mkdir(parents=True)
 join_path=parts_root/"archive/join.json"
 before_join=signature(join_path);raw=join_path.read_bytes()
 need(identity(raw)==dict(bytes=JOIN_BYTES,sha256=JOIN_SHA),"complete fixed join")
 join=json.loads(raw)
 need(join["original_archive"]==dict(bytes=ZIP_BYTES,sha256=ZIP_SHA) and len(join["parts"])==41,"complete original archive identity")
 destination=output/"complete-originals.zip"
 parts=[];joined_sha=hashlib.sha256();joined_n=0
 with destination.open("xb") as target:
  for index,row in enumerate(join["parts"]):
   need(row["name"]=="archive/part-%03d.bin"%index and row["offset"]==joined_n,"all ordered parts")
   p=parts_root/row["name"];before=signature(p);sha=hashlib.sha256();n=0
   with p.open("rb") as source:
    while True:
     block=source.read(1048576)
     if not block:break
     sha.update(block);n+=len(block);joined_sha.update(block);joined_n+=len(block);target.write(block)
   need(n==row["bytes"] and sha.hexdigest()==row["sha256"],"all full part bytes")
   need(signature(p)==before,"part physically unchanged during full read")
   parts.append(dict(path=str(p),identity=dict(bytes=n,sha256=sha.hexdigest()),physical=before))
 destination.chmod(0o644)
 need(joined_n==ZIP_BYTES and joined_sha.hexdigest()==ZIP_SHA,"whole joined original ZIP")
 need(signature(join_path)==before_join,"join physically unchanged")
 archive_before=signature(destination)
 member_ledger=[];full_bytes=0;counts={"regular":0,"symlink":0}
 with zipfile.ZipFile(destination) as z:
  entries=z.infolist()
  need(len(entries)==275 and len({i.filename for i in entries})==275,"all original member names, no duplicate")
  raw_manifest=z.read("complete-file-manifest.json")
  need(identity(raw_manifest)==dict(bytes=MANIFEST_BYTES,sha256=MANIFEST_SHA),"whole original manifest")
  manifest=json.loads(raw_manifest);rows=manifest["files"]
  need(len(rows)==274,"all274 original entries")
  wanted={"complete-file-manifest.json"}
  for row in rows:
   relative=row["path"]
   need(type(relative) is str and not relative.startswith("/") and ".." not in Path(relative).parts,"contained original name")
   name="tree/"+relative;wanted.add(name);i=z.getinfo(name)
   kind="symlink" if row["kind"]=="symlink" else "regular"
   need(stat.S_IFMT(i.external_attr>>16)==(stat.S_IFLNK if kind=="symlink" else stat.S_IFREG),"original entry type")
   need(stat.S_IMODE(i.external_attr>>16)==row["mode"],"original exact mode")
   with z.open(i) as stream:got=digest(stream)
   need(got=={k:row[k] for k in ("bytes","sha256")} and i.file_size==got["bytes"],"every entire original member through CRC and EOF")
   full_bytes+=got["bytes"];counts[kind]+=1
   member_ledger.append(dict(path=relative,kind=kind,mode=row["mode"],**got))
  need({i.filename for i in entries}==wanted,"no omitted or extra archive entry")
  need(full_bytes==65629170 and counts==dict(regular=272,symlink=2),"complete original payload and negative links")
  report_rows=[r for r in rows if r["path"].endswith("/desktop-actual-v1/proof/report.json.gz")]
  need(len(report_rows)==1,"one complete executed source report")
  row=report_rows[0]
  need({k:row[k] for k in ("bytes","sha256")}==dict(bytes=REPORT_GZIP_BYTES,sha256=REPORT_GZIP_SHA),"fixed compressed entire report")
  with z.open("tree/"+row["path"]) as compressed:
   with gzip.GzipFile(fileobj=compressed,mode="rb") as expanded:report_identity=digest(expanded)
  need(report_identity==dict(bytes=REPORT_BYTES,sha256=REPORT_SHA),"whole526MB report, gzip CRC and physical EOF")
 for row in parts:need(signature(Path(row["path"]))==row["physical"],"every part unchanged through full archive read")
 need(signature(destination)==archive_before and signature(join_path)==before_join,"entire physical archive and join unchanged")
 result=dict(schema="heptatorch.entry-resource37.complete-original-archive-readback.v1",
  status="PASS_COMPLETE_ENTRY3485_ORIGINAL_ARCHIVE_READBACK",
  original_archive=dict(bytes=ZIP_BYTES,sha256=ZIP_SHA),parts=parts,
  original_entries=274,regular_files=272,negative_control_symlinks=2,
  original_member_bytes=full_bytes,whole_manifest=dict(bytes=MANIFEST_BYTES,sha256=MANIFEST_SHA),
  all_member_bytes_modes_crc_eof=True,complete_report_gzip=dict(bytes=REPORT_GZIP_BYTES,sha256=REPORT_GZIP_SHA),
  complete_report=report_identity,all_physical_inputs_unchanged=True,member_ledger=member_ledger,
  source_proof_rerun=False,actual_cold_profile_supplied=False,native_executed=False,Torch_executed=False,
  original7_qualified=False,original33_qualified=False,original35_qualified=False)
 p=output/"report.json"
 with p.open("x",encoding="utf-8") as f:json.dump(result,f,indent=2,sort_keys=True);f.write("\n")
 need(json.loads(p.read_text())==result,"whole archive readback report")
 return result

def main():
 p=argparse.ArgumentParser()
 p.add_argument("--parts-root",required=True);p.add_argument("--output",required=True);args=p.parse_args()
 result=verify(args.parts_root,args.output)
 print(json.dumps({k:v for k,v in result.items() if k not in ("parts","member_ledger")},sort_keys=True),flush=True)

if __name__=="__main__":main()
