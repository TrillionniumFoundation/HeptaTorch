"""Retain exact NG direct-build originals with lossless XZ transport."""
from pathlib import Path
import base64,gzip,hashlib,io,json,lzma,os,stat,sys,tarfile,time,traceback
ROOT=Path("/var/tmp/HeptaTorch-root-original35-NG-direct-v1")
OUT=Path("/var/tmp/HeptaTorch-root-original35-NG-direct-transport-v1")
WANT=dict(bytes=49804978,sha256="d035598e6d9056f9fad99c88b068b74d7e704b675de957fbc9c3218b853069b0")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def identity(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not p.is_symlink()
 return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p,want=None):
 before=identity(p);b=p.read_bytes();assert identity(p)==before
 if want is not None:assert pin(b)=={k:want[k]for k in("bytes","sha256")},str(p)
 return b,before
def put(p,v):
 b=v if isinstance(v,bytes)else(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return pin(b)
def verify_xz(p,expected):
 d=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);h=hashlib.sha256();n=0
 with p.open("rb")as f:
  while True:
   b=f.read(1024*1024)
   if not b:break
   assert not d.eof
   out=d.decompress(b);h.update(out);n+=len(out)
 assert d.eof and not d.unused_data
 assert dict(bytes=n,sha256=h.hexdigest())==expected
def verify_members(path,index):
 expected={r["path"]:r for r in index["members"]};seen=set();size=0
 assert len(expected)==len(index["members"])
 with tarfile.open(path,"r:xz")as tar:
  for member in tar:
   assert member.isfile() and member.name in expected and member.name not in seen
   row=expected[member.name];b=tar.extractfile(member).read()
   assert pin(b)=={k:row[k]for k in("bytes","sha256")} and member.mode==row["mode"]
   seen.add(member.name);size+=len(b)
 assert seen==set(expected) and size==index["original_bytes"]
 return dict(members=len(seen),original_bytes=size,all_bytes_and_modes_equal=True)
def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 OUT.mkdir(parents=True,exist_ok=False);started=time.monotonic()
 put(OUT/"transport.executed.py",Path(__file__).read_bytes())
 src=ROOT/"archive-v1/complete-originals.tar.gz";raw,stamp=read(src,WANT)
 index_raw,index_stamp=read(ROOT/"archive-v1/index.json");index=json.loads(index_raw)
 assert index["archive"]==WANT and index["member_count"]==len(index["members"])==479
 assert index["process_success"] and index["complete_member_readback"] and index["complete_population_unchanged"]
 put(OUT/"original-index.json",index_raw)
 compressor=lzma.LZMACompressor(format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=9)
 target=OUT/"complete-originals.tar.xz";h=hashlib.sha256();n=0
 with gzip.GzipFile(fileobj=io.BytesIO(raw),mode="rb")as z,target.open("xb")as output:
  while True:
   b=z.read(1024*1024)
   if not b:break
   h.update(b);n+=len(b);output.write(compressor.compress(b))
  output.write(compressor.flush());output.flush();os.fsync(output.fileno())
 rawtar=dict(bytes=n,sha256=h.hexdigest())
 verify_xz(target,rawtar);originals=verify_members(target,index)
 assert identity(src)==stamp and pin(src.read_bytes())==WANT
 assert identity(ROOT/"archive-v1/index.json")==index_stamp
 # Capture every complete source/build reader input outside the original 479 outputs.
 report_paths=[ROOT/"actual-v1/inputs.json",ROOT/"actual-v1/prepared-N/source-report.json",ROOT/"actual-v1/prepared-NG/source-report.json"]
 inputs={}
 for p in report_paths:
  body,_=read(p);obj=json.loads(body);items=obj if p.name=="inputs.json" else obj["inputs"]
  for spelling,row in items.items():
   assert Path(spelling).is_absolute()
   want={k:row[k]for k in("bytes","sha256")}
   assert spelling not in inputs or inputs[spelling]==want,spelling
   inputs[spelling]=want
 existing={r["source"]:r for r in index["members"]}
 captured=[];covered=[]
 extra=OUT/"external-inputs.tar.xz"
 with lzma.open(extra,"xb",format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=9)as z:
  with tarfile.open(fileobj=z,mode="w|",format=tarfile.PAX_FORMAT)as tar:
   for number,(spelling,want)in enumerate(sorted(inputs.items())):
    p=Path(spelling);b,physical=read(p,want)
    if spelling in existing:
     assert {k:existing[spelling][k]for k in("bytes","sha256")}==want
     covered.append(dict(source=spelling,path=existing[spelling]["path"],**want));continue
    name="inputs/"+str(number).zfill(4)+"/"+p.name
    info=tarfile.TarInfo(name);info.size=len(b);info.mode=stat.S_IMODE(physical[2])
    tar.addfile(info,io.BytesIO(b))
    captured.append(dict(path=name,source=spelling,mode=info.mode,physical=physical,**want))
 xidx=dict(schema="heptatorch.NG-direct.external-input-closure.v1",members=captured,member_count=len(captured),original_bytes=sum(r["bytes"]for r in captured),covered_original_members=covered,registered_input_count=len(inputs),source_reports=[str(p)for p in report_paths],native_executed=False,qualification_transferred=False)
 xidx["archive"]=pin(read(extra)[0])
 hh=hashlib.sha256();nn=0
 with lzma.open(extra,"rb")as z:
  while True:
   b=z.read(1024*1024)
   if not b:break
   hh.update(b);nn+=len(b)
 xidx["raw_tar"]=dict(bytes=nn,sha256=hh.hexdigest())
 verify_xz(extra,xidx["raw_tar"]);verify_members(extra,xidx)
 for row in captured:assert read(Path(row["source"]),row)[1]==row["physical"]
 put(OUT/"external-input-index.json",xidx)
 report=dict(schema="heptatorch.NG-direct.lossless-XZ-transport.v1",status="PASS_COMPLETE_ORIGINALS_AND_REGISTERED_INPUT_CLOSURE",original_gzip=WANT,original_gzip_preserved=True,original_index=pin(index_raw),raw_tar=rawtar,xz=pin(read(target)[0]),xz_crc64_and_single_stream_EOF=True,originals=originals,external_archive=xidx["archive"],external_members=len(captured),registered_inputs=len(inputs),registered_inputs_in_original_archive=len(covered),external_index=pin(read(OUT/"external-input-index.json")[0]),native_executed_by_transport=False,numerical_qualification_transferred=False,elapsed_seconds=time.monotonic()-started)
 put(OUT/"transport-report.json",report)
 files={}
 for p in sorted((ROOT/"actual-v1").iterdir()):
  if p.is_file()and p.suffix==".json":files["actual/"+p.name]=read(p)[0]
 for label in("native-first","native-second"):files["actual/"+label+"/build.json"]=read(ROOT/"actual-v1"/label/"build.json")[0]
 for label in("original-index.json","external-input-index.json","transport-report.json","transport.executed.py"):files["transport/"+label]=read(OUT/label)[0]
 files["archive/result.json"]=read(ROOT/"archive-v1/result.json")[0]
 metadata=dict(schema="heptatorch.NG-direct.transport-metadata.v1",files=[dict(path=name,**pin(b),base64=base64.b64encode(b).decode())for name,b in files.items()])
 encoded=lzma.compress((json.dumps(metadata,sort_keys=True,separators=(",",":"))+"\n").encode(),format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=9)
 put(OUT/"metadata.json.xz",encoded)
 print(json.dumps(dict(**report,metadata=pin(encoded),metadata_members=len(files)),sort_keys=True),flush=True)
if __name__=="__main__":
 try:main()
 except BaseException:
  if OUT.is_dir():put(OUT/"failure.json",dict(status="FAIL",error=traceback.format_exc()))
  raise

