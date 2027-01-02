#!/usr/bin/env python3
import hashlib
from pathlib import Path
_COMMON=Path(__file__).with_name("COMMON.py")
_RAW=_COMMON.read_bytes()
assert len(_RAW)==13318 and hashlib.sha256(_RAW).hexdigest()=="60ea03a476d0d1625006a4470ba1618adaacc91c7dcac2ac75581ec04bf7a827"
exec(compile(_RAW,str(_COMMON),"exec",dont_inherit=True,optimize=0),globals())
import base64,binascii,io,struct,zipfile,zlib
KEYS=("bootstrap","native","release","tools")
def canonical_base64(b):
 need(type(b)is bytes and b.endswith(b"\n")and b.count(b"\n")==1,"one complete canonical base64 line")
 raw=base64.b64decode(b[:-1],validate=True);need(base64.b64encode(raw)+b"\n"==b,"whole base64 inverse");return raw
def capsule(a,key):
 need(key in KEYS,"fixed complete capsule role");i,_=existing(a.repo,False)
 mrole={"bootstrap":"bootstrap_manifest","native":"native_manifest","release":"release_manifest","tools":"tools_index"}[key]
 mraw=role(a,mrole)[1];m=parse(mraw)
 t=parse(role(a,{"bootstrap":"bootstrap_transport","native":"native_capture"}.get(key,mrole))[1])
 count={"bootstrap":43,"native":84,"release":48,"tools":2}[key]
 need(len(t["parts"])==count,"entire fixed part population")
 pieces=[];offset=0;part_rows=[]
 for index,row in enumerate(t["parts"]):
  _,encoded,r=role(a,key+"_part:"+str(index))
  if key in("native","tools"):
   x=canonical_base64(encoded)
   wanted=row["content"]if key=="native"else row
   same(pin(encoded),{k:wanted[k]for k in("bytes","sha256","git_blob_sha")},"whole encoded fixed part")
   if key=="native":need(row["path"]=="originals.part-%04d.b64"%index and len(x)==row["decoded_bytes"],"native exact part sequence/extent")
   else:
    need(row["path"]=="PART_%03d.base64"%index,"tool exact part sequence")
    same(pin(x),row["decoded"],"entire compressed tool part")
  else:
   part=parse(encoded);x=base64.b64decode(part["base64"],validate=True)
   need(base64.b64encode(x).decode()==part["base64"],"canonical whole JSON part base64")
   same(pin(encoded),{k:row[k]for k in("bytes","sha256","git_blob_sha")},"whole encoded fixed JSON part")
   need(row["offset"]==part["offset"]==offset,"complete part offset chain")
   if key=="bootstrap":
    need(row["ordinal"]==part["ordinal"]==index,"complete bootstrap part ordinal")
    same(pin(x),row["raw"],"whole compressed bootstrap part");same(part["raw"],row["raw"],"bootstrap decoded identity")
    same(part["archive"],t["archive"],"one complete bootstrap archive")
   else:
    need(row["path"]=="parts/part-%04d.json"%index,"complete release part ordinal")
    same(short(pin(x)),row["decoded"],"whole compressed release part")
    same(part["decoded"],row["decoded"],"release decoded identity")
    need(part["schema"]=="heptatorch.offline-release-part.v1"and part["archive_sha256"]==m["archive"]["sha256"],"one fixed release archive")
  pieces.append(x);offset+=len(x);part_rows.append(pin(encoded))
 packed=b"".join(pieces);del pieces
 wanted=t["zip"]if key=="native"else t["archive"]
 same(short(pin(packed)),short(wanted),"whole archive SHA and size")
 if "git_blob_sha"in wanted:need(pin(packed)["git_blob_sha"]==wanted["git_blob_sha"],"whole archive Git identity")
 same(short(pin(packed)),short(i["capsules"][key]["archive"]),"entire frozen capsule")
 if key=="bootstrap":expected=dict(m["files"]);expected["MANIFEST.json"]=pin(mraw)
 elif key=="native":expected={"originals/"+x["path"]:x["content"]for x in m["files"]};expected["MANIFEST.json"]=pin(mraw)
 else:expected={x["path"]:x for x in m["files"]}
 need(len(expected)==i["capsules"][key]["members"],"entire fixed member population")
 results=[];last=0;total=0
 with zipfile.ZipFile(io.BytesIO(packed))as z:
  infos=z.infolist();need(len(infos)==len(expected)and len(set(x.filename for x in infos))==len(infos)and set(x.filename for x in infos)==set(expected),"all and only fixed ZIP entries")
  for zi in infos:
   name=zi.filename;relative(Path("/"),name)
   need(not zi.is_dir()and zi.compress_type in(0,8)and not zi.flag_bits&(1|8),"ordinary supported original ZIP record")
   need(zi.header_offset==last,"whole contiguous local ZIP records")
   h=struct.unpack_from("<I5H3I2H",packed,last)
   need(h[0]==0x04034b50 and h[2]==zi.flag_bits and h[3]==zi.compress_type and h[6]==zi.CRC and h[7]==zi.compress_size and h[8]==zi.file_size,"complete local/central header relation")
   start=last+30;nb=packed[start:start+h[9]]
   need(nb.decode("utf-8"if zi.flag_bits&2048 else"cp437")==name,"whole exact ZIP name")
   begin=start+h[9]+h[10];data=packed[begin:begin+zi.compress_size]
   need(len(data)==zi.compress_size,"complete raw member bytes")
   if zi.compress_type==8:
    d=zlib.decompressobj(-15);b=d.decompress(data,zi.file_size+1)
    need(d.eof and not d.unused_data and not d.unconsumed_tail,"single complete raw DEFLATE EOF")
   else:b=data
   need(len(b)==zi.file_size and binascii.crc32(b)&0xffffffff==zi.CRC,"complete original ZIP size/CRC")
   wanted=expected[name];same(pin(b),{k:wanted[k]for k in("bytes","sha256","git_blob_sha")},"entire member SHA/Git identity")
   mode=stat.S_IMODE(zi.external_attr>>16)
   need(not stat.S_ISLNK(zi.external_attr>>16),"no archived symlink")
   if key in("release","tools"):need(mode==wanted["mode"],"entire original archived mode")
   elif key=="bootstrap"and name!="MANIFEST.json":need(mode==0o400,"original bootstrap archive storage mode")
   if name=="MANIFEST.json":need(b==mraw,"complete exact original manifest")
   results.append(dict(name=name,**pin(b),archive_mode=mode));last=begin+zi.compress_size;total+=len(b)
  end=struct.unpack_from("<I4H2IH",packed,len(packed)-22)
  need(end[0]==0x06054b50 and end[1]==end[2]==0 and end[3]==end[4]==len(infos)and end[7]==0,"complete EOCD population/no comment")
  need(last==z.start_dir==end[6]and last+end[5]==len(packed)-22 and not z.comment,"whole central directory and exact archive EOF")
 need(total==i["capsules"][key]["decoded_bytes"],"complete decoded byte population")
 return packed,m,dict(key=key,archive=pin(packed),all_parts=part_rows,all_members=results,decoded_bytes=total,all_CRC_SHA_Git_RAW_DEFLATE_EOF=True,old_execution_replayed=False)
