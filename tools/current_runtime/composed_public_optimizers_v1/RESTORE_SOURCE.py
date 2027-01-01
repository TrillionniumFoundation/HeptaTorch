#!/usr/bin/env python3
"""Restore the complete composed optimizer source without executing archived code."""
import argparse,base64,hashlib,io,json,os,resource,signal,stat,struct,time,zipfile,zlib
from pathlib import Path,PurePosixPath
EXPECTED_INDEX={"bytes":111809,"sha256":"10c1cff4f3e974a269c78d4e8feed64330853982231d286cb89fb6d01d6f2d9d"}
EXPECTED_ARCHIVE={"bytes":7036187,"sha256":"131208419d65039350b0c18d41211bdfd7754af03421b0d67b9ca11c60408a73","git_blob_sha":"989892e4930494984bd77cf6918155e781581ea2"}
def need(ok,label):
 if not ok:raise ValueError(label)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def check(raw,expected):
 actual=pin(raw);need(all(actual[k]==v for k,v in expected.items()),"complete content identity")
def relative(name):
 p=PurePosixPath(name);need(not p.is_absolute()and str(p)==name and all(x not in("","..",".")for x in p.parts),"relative member path");return p
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 ap.add_argument("--capsule",type=Path,default=Path(__file__).resolve().parent/"capsule-v1")
 ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
 os.nice(max(0,19-os.getpriority(os.PRIO_PROCESS,0)));signal.alarm(90);cpu,wall=time.process_time(),time.monotonic()
 need(not a.output.exists(),"fresh output directory")
 need(not any(p.is_symlink()for p in(a.capsule,*a.capsule.parents,*a.output.parents)),"ordinary parents")
 raw=(a.capsule/"COMPLETE_INDEX.json").read_bytes();check(raw,EXPECTED_INDEX);index=json.loads(raw)
 need(index["archive"]==EXPECTED_ARCHIVE,"fixed archive");parts=[];offset=0
 for i,row in enumerate(index["parts"]):
  raw=(a.capsule/relative(row["path"])).read_bytes();check(raw,{k:row[k]for k in("bytes","sha256","git_blob_sha")})
  part=json.loads(raw);need(part["archive"]==EXPECTED_ARCHIVE and part["index"]==i and part["offset"]==offset,"ordered transport")
  decoded=base64.b64decode(part["data"],validate=True);need(base64.b64encode(decoded).decode()==part["data"],"canonical base64")
  check(decoded,part["decoded"]);need(len(decoded)==row["decoded_bytes"],"complete part");parts.append(decoded);offset+=len(decoded)
 archive=b"".join(parts);check(archive,EXPECTED_ARCHIVE)
 expected={x["path"]:x["content"]for x in index["members"]};modes={x["path"]:stat.S_IMODE(x["physical"]["st_mode"])for x in index["members"]}
 need(len(expected)==len(index["members"])==137,"unique complete payload population")
 expected["ORIGINAL_INVENTORY.json"]=index["inventory"];a.output.mkdir(parents=True,exist_ok=False)
 with zipfile.ZipFile(io.BytesIO(archive))as z:
  infos=z.infolist();need(len(infos)==138 and set(z.namelist())==set(expected),"every original member exactly once")
  for info in infos:
   name=info.filename;rel=relative(name);need(not info.is_dir()and not stat.S_ISLNK(info.external_attr>>16),"ordinary member")
   header=struct.unpack_from("<IHHHHHIIIHH",archive,info.header_offset);need(header[0]==0x04034B50,"local header")
   fn,extra=header[-2:];start=info.header_offset+30;need(archive[start:start+fn]==name.encode(),"local/central member name")
   start+=fn+extra;compressed=archive[start:start+info.compress_size];need(len(compressed)==info.compress_size,"compressed extent")
   if info.compress_type==zipfile.ZIP_DEFLATED:
    decoder=zlib.decompressobj(-15);restored=decoder.decompress(compressed,info.file_size+1)+decoder.flush()
    need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,"raw DEFLATE exact EOF")
   else:
    need(info.compress_type==zipfile.ZIP_STORED,"supported compression");restored=compressed
   need(len(restored)==info.file_size and(zlib.crc32(restored)&0xFFFFFFFF)==info.CRC,"member size and CRC")
   need(z.read(name)==restored,"independent ZIP reader");check(restored,expected[name]);dest=a.output/rel;dest.parent.mkdir(parents=True,exist_ok=True)
   with dest.open("xb")as f:need(f.write(restored)==len(restored),"complete fresh write")
   mode=modes.get(name,stat.S_IMODE(info.external_attr>>16));os.chmod(dest,mode);check(dest.read_bytes(),expected[name])
   need(stat.S_IMODE(dest.stat().st_mode)==mode,"restored mode")
 report=dict(schema="heptatorch.composed-source.complete-restoration.v1",status="PASS_ALL18_PARTS_AND138_MEMBERS_COMPLETE_INVERSE",
  archive=EXPECTED_ARCHIVE,parts=len(parts),members=len(expected),original_payload_bytes=index["payload_bytes"],
  all_CRC_SHA_GitSHA_modes_DEFLATE_EOF=True,restored_physical_identities_are_new=True,archived_code_executed=False,
  CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-wall,limits=dict(CPU_seconds=60,wall_seconds=90,AS_bytes=536870912,nice=19))
 need(report["parts"]==18 and report["CPU_seconds"]<=60 and report["wall_seconds"]<=90,"original restoration bounds")
 (a.output/"RESTORE_REPORT.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n");signal.alarm(0);print(json.dumps(report))
if __name__=="__main__":main()
