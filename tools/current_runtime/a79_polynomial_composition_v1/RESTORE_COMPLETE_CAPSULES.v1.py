#!/usr/bin/env python3
"""Restore exact immutable capsules into a fresh directory, with complete ZIP and file inverse checks."""
import argparse,base64,hashlib,io,json,os,resource,signal,stat,struct,time,zipfile,zlib
from pathlib import Path,PurePosixPath
EXPECTED={"core":{"bytes":19829,"sha256":"98dc34050e9c83a34961cda0f82642a9e6e7641a19970f0686fe4b4f8a611fad","git_blob_sha":"d8da782ea50820d418d8c254f68f7c004b2cc035"},"source":{"bytes":154844,"sha256":"508e4b5690b1fa3aac37ebf0a56b48de73e57148f254327175826ca89f1a2eb7","git_blob_sha":"4184ddfb567e5339d7fc6f3f405453761df8ba26"}}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p):
 need(all(not x.is_symlink()for x in(p,*p.parents)),"no symlinks")
 with p.open("rb")as f:a=os.fstat(f.fileno());b=f.read();z=os.fstat(f.fileno())
 fields=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns");v=tuple(getattr(a,k)for k in fields)
 need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and v==tuple(getattr(z,k)for k in fields)==tuple(getattr(p.lstat(),k)for k in fields),"stable regular full file")
 return b,[str(x)for x in v]
def put(p,b,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"complete exclusive restore")
 os.chmod(p,mode);again,v=read(p);need(again==b,"complete restored readback");return v
def cleanname(n):
 p=PurePosixPath(n);need(isinstance(n,str)and not p.is_absolute()and str(p)==n and ".."not in p.parts and "\\"not in n,"canonical relative member");return p
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 ap.add_argument("--frozen",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);ap.add_argument("--parts-subdir",choices=("parts","pages"),default="parts");ap.add_argument("--label",choices=("core","source","all"),default="all");a=ap.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(90);start,cpu=time.monotonic(),time.process_time()
 need(not a.output.exists(),"fresh restore root");a.output.mkdir(parents=True);results=[]
 for label in(["core","source"]if a.label=="all"else[a.label]):
  ip=a.frozen/label/"INDEX.json";ib,iv=read(ip);need(pin(ib)==EXPECTED[label],"exact complete frozen index");idx=json.loads(ib)
  need(idx["schema"]=="heptatorch.a79-polynomial.complete-capsule.v1"and idx["label"]==label,"exact capsule identity")
  pd=a.frozen/label/a.parts_subdir;need({p.name for p in pd.glob("part-*.json")}=={r["path"]for r in idx["pages"]},"all transport pages present")
  archive=bytearray();inputs=[]
  for i,row in enumerate(idx["pages"]):
   cleanname(row["path"]);rp=pd/row["path"];raw,v=read(rp);need(pin(raw)==row["encoded"],"whole encoded page")
   page=json.loads(raw);part=base64.b64decode(page["base64"],validate=True)
   need(base64.b64encode(part).decode()==page["base64"]and pin(part)==row["decoded"]==page["content"],"full exact decoded page")
   need(page["index"]==i and page["offset"]==row["offset"]==len(archive),"ordered complete transport");archive.extend(part);inputs.append((rp,raw,v))
  data=bytes(archive);del archive;need(pin(data)==idx["archive"],"whole archive SHA/Git/size")
  need(data[-22:-18]==b"PK\x05\x06","original exact EOCD")
  end=struct.unpack_from("<4s4H2IH",data,len(data)-22);need(end[1]==end[2]==end[7]==0 and end[3]==end[4]==idx["member_count"]and end[5]+end[6]==len(data)-22,"whole central extent/count/EOF")
  names=[r["path"]for r in idx["members"]];need(len(names)==len(set(names))==idx["member_count"],"complete unique member population")
  restored=[];cursor=0
  with zipfile.ZipFile(io.BytesIO(data),"r")as z:
   need(z.namelist()==names,"exact archive member order")
   for row,info in zip(idx["members"],z.infolist()):
    path=cleanname(row["path"]);need(info.header_offset==cursor and info.compress_type==8 and info.flag_bits&9==0 and not info.is_dir(),"exact local source member")
    off=info.header_offset;need(data[off:off+4]==b"PK\x03\x04","complete local header")
    nl,xl=struct.unpack_from("<HH",data,off+26);body=off+30+nl+xl
    need(data[off+30:off+30+nl]==row["path"].encode("utf-8"),"local and central names")
    raw=data[body:body+info.compress_size];need(body+info.compress_size<=end[6],"compressed extent before central table")
    d=zlib.decompressobj(-15);b=d.decompress(raw,row["content"]["bytes"]+1)
    need(len(b)<=row["content"]["bytes"]and d.eof and not d.unused_data and not d.unconsumed_tail,"bounded full DEFLATE EOF")
    b+=d.flush();need(pin(b)==row["content"]and b==z.read(info)and zlib.crc32(b)&0xffffffff==info.CRC and info.file_size==len(b),"all original bytes/SHA/Git/CRC")
    mode=(info.external_attr>>16)&0o7777;need(mode==row["mode"]and stat.S_ISREG(info.external_attr>>16),"full original regular mode")
    target=a.output/label/path;v=put(target,b,mode);restored.append(dict(path=row["path"],content=pin(b),new_physical=v,mode=mode));cursor=body+info.compress_size
  need(cursor==end[6],"complete local member extent")
  for p,b,v in inputs:again,av=read(p);need(again==b and av==v,"all input pages unchanged")
  again,av=read(ip);need(again==ib and av==iv,"original index unchanged")
  results.append(dict(label=label,archive=idx["archive"],member_count=len(restored),decoded_bytes=sum(x["content"]["bytes"]for x in restored),members=restored,all_original_bytes_restored=True,historical_physical_identity_inherited=False))
 used=time.process_time()-cpu;wall=time.monotonic()-start;need(used<=60 and wall<=90,"bounded pure restoration")
 report=dict(schema="heptatorch.a79-polynomial.complete-capsule-restoration.v1",status="PASS_COMPLETE_LOSSLESS_RESTORATION_ONLY",collections=results,native_VM_Torch_sourcegate_executed=False,new_qualification_granted=False,CPU_seconds=used,wall_seconds=wall)
 signal.alarm(0);put(a.output/"REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],collections=[dict(label=x["label"],members=x["member_count"],decoded_bytes=x["decoded_bytes"])for x in results],CPU_seconds=used,wall_seconds=wall)),flush=True)
if __name__=="__main__":main()
