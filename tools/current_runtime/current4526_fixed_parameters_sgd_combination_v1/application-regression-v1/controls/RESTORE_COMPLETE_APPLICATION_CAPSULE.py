"""Strict independent whole application-capsule inverse; execute no restored code."""
import argparse,base64,hashlib,json,os,stat,struct,zlib,zipfile,io,time
from pathlib import Path,PurePosixPath
INDEX=(5258,"b4072a36d4dad62e095ef50c954c1ab445ea57e2101faa799b1ccce4dbfa4b4d")
ZIP=(1618231,"87ed762459b5904ff2b889057d27f831f2dca84e3f5db164acc8394a7e3c518d")
MANIFEST=(262597,"514768e230066b74953a3a81fe35ce69ec9f2f757078830c98fb3a7f84cd924d")
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def check(b,w):assert(len(b),hashlib.sha256(b).hexdigest())==w
def main():
 a=argparse.ArgumentParser();a.add_argument("--transport",type=Path,required=True);a.add_argument("--output",type=Path,required=True);x=a.parse_args()
 x.output.mkdir(parents=True,exist_ok=False);start=time.monotonic();raw=(x.transport/"TRANSPORT.json").read_bytes();check(raw,INDEX);index=json.loads(raw)
 assert len(index["parts"])==9 and index["ZIP_members"]==415 and index["ZIP_decoded_bytes"]==11075910
 chunks=[];off=0
 for i,row in enumerate(index["parts"]):
  assert row["name"]=="part-%03d.json"%i and row["offset"]==off
  p=x.transport/row["name"];assert not p.is_symlink();b=p.read_bytes();assert pin(b)==row["carrier"];c=json.loads(b)
  d=base64.b64decode(c["base64"],validate=True);assert base64.b64encode(d).decode()==c["base64"]
  assert c["schema"]=="heptatorch.exact.binary-part.v1"and type(c["offset"])is int and c["offset"]==off
  assert type(c["part_bytes"])is int and c["part_bytes"]==len(d)==min(196608,ZIP[0]-off)
  assert c["part_sha256"]==hashlib.sha256(d).hexdigest()and pin(d)==row["raw"]
  chunks.append(d);off+=len(d)
 packed=b"".join(chunks);check(packed,ZIP)
 eocd=packed[-22:];sig,disk,cd_disk,n_disk,n_total,cd_bytes,cd_offset,comment=struct.unpack("<4s4H2IH",eocd)
 assert sig==b"PK\x05\x06"and disk==cd_disk==comment==0 and n_disk==n_total==415 and cd_offset+cd_bytes==len(packed)-22
 restored=[];total=0;cursor=0
 with zipfile.ZipFile(io.BytesIO(packed))as z:
  assert z.comment==b""and len(z.infolist())==415 and len(set(z.namelist()))==415 and z.namelist()[0]=="MANIFEST.json"
  mraw=z.read("MANIFEST.json");check(mraw,MANIFEST);m=json.loads(mraw);rows=m["files"];assert len(rows)==414
  expected={"MANIFEST.json":pin(mraw),**{r["name"]:{k:r[k]for k in("bytes","sha256","git_blob_sha")}for r in rows}}
  assert z.namelist()==["MANIFEST.json"]+[r["name"]for r in rows]
  for info in z.infolist():
   name=info.filename;p=PurePosixPath(name)
   assert not p.is_absolute()and ".."not in p.parts and str(p)==name and "\\"not in name and not info.is_dir()
   assert info.compress_type==8 and info.flag_bits==0 and info.extra==b"" and info.comment==b"" and info.header_offset==cursor
   local=struct.unpack_from("<4s5H3I2H",packed,cursor);assert local[0]==b"PK\x03\x04"and local[2]==0 and local[3]==8
   assert local[6]==info.CRC and local[7]==info.compress_size and local[8]==info.file_size and local[10]==0
   start_data=cursor+30+local[9];assert packed[cursor+30:start_data]==name.encode()
   end=start_data+info.compress_size;assert end<=cd_offset
   d=zlib.decompressobj(-15);body=d.decompress(packed[start_data:end],info.file_size+1)
   assert d.eof and not d.unused_data and not d.unconsumed_tail and len(body)==info.file_size
   assert zlib.crc32(body)&0xffffffff==info.CRC and body==z.read(name)and pin(body)==expected[name]
   dest=x.output/"restored"/name;dest.parent.mkdir(parents=True,exist_ok=True)
   with dest.open("xb")as f:f.write(body)
   assert dest.read_bytes()==body
   restored.append({"name":name,**pin(body)});total+=len(body);cursor=end
  assert cursor==cd_offset and z.testzip()is None
 assert total==11075910
 report={"status":"PASS_EXACT9_PARTS_ALL415_MEMBERS_AND_WHOLE_ZIP_INVERSE","ZIP":pin(packed),"manifest":pin(mraw),
  "restored_files":restored,"decoded_bytes":total,"single_complete_ZIP_and_all_raw_deflate_EOF":True,
  "all_local_central_CRC_SHA_fields_agree":True,"native_executed":False,"Torch_executed":False,"source_VM_executed":False,
  "whole_SOURCE_qualification":False,"elapsed_seconds":time.monotonic()-start}
 raw=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode();(x.output/"REPORT.json").write_bytes(raw)
 print(json.dumps({"status":report["status"],"report":pin(raw),"files":len(restored),"decoded_bytes":total}))
if __name__=="__main__":main()
