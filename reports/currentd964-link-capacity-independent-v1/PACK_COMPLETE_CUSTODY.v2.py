#!/usr/bin/env python3
"""Lossless deduplicated custody of the complete independent read-only review."""
import base64,gzip,hashlib,json,os,resource,signal,stat,struct,sys,time,traceback,zlib
from pathlib import Path
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175/owner/d964-link-capacity-independent-v1")
ACT=ROOT/"actual-v1";OUT=ROOT/"transport-v2";PAGE=196608
def need(v,m):
 if not v:raise ValueError(m)
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode()
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def fields(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_gid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p,w=None):
 p=Path(p);need(not any(q.is_symlink()for q in(p,*p.parents)),"ordinary source path")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"unique regular source");b=f.read();need(f.read(1)==b"","physical EOF");z=os.fstat(f.fileno())
 need(fields(a)==fields(z)==fields(p.lstat()),"whole stable file")
 if w is not None:
  need(pin(b)=={k:w[k]for k in("bytes","sha256","git_blob_sha")},"whole fixed body")
  if"physical_fields"in w:need(fields(a)==w["physical_fields"],"same physical input identity")
 return b
def put(name,x):
 b=x if isinstance(x,bytes)else enc(x);p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"complete create-only output");f.flush()
 need(read(p)==b,"whole created body EOF inverse");return{"path":name,**pin(b)}
def decode(blob,expected):
 d=zlib.decompressobj(31);body=d.decompress(blob)+d.flush()
 need(d.eof and not d.unused_data and not d.unconsumed_tail,"one complete gzip CRC/ISIZE/EOF")
 need(pin(body)=={k:expected[k]for k in("bytes","sha256","git_blob_sha")},"whole decoded body identity")
 return body
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated carrier control")
 resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));resource.setrlimit(resource.RLIMIT_CPU,(60,60));signal.alarm(90)
 need(not OUT.exists(),"new carrier identity");OUT.mkdir(parents=True);t=time.monotonic();cpu=time.process_time()
 census=json.loads(read(ACT/"COMPLETE_INPUT_CENSUS.json"));review=json.loads(read(ACT/"REPORT.json"))
 need(review["status"]=="PASS_READONLY_LINK_CAPACITY_CAUSE_AND_OLD3D_CONTROL","completed actual independent review")
 paths=[];unique={};recipes={}
 for row in census["files"]:
  raw=read(row["path"],row);key=row["git_blob_sha"]
  record={"kind":"original_input","original_path":row["path"],**pin(raw),"physical_fields":row["physical_fields"]}
  if Path(row["path"]).name=="link.request.bin":
   root=Path(row["path"]).parent;build=json.loads(read(root/"build.json"));pieces=[];body=b"HIACGS01"+struct.pack("<3Q",64,4,0)+b"step"
   for u in build["units"]:
    obj=read(root/(u["name"]+".o"));p=pin(obj);pieces.append({"name":u["name"],**p});body+=struct.pack("<Q",len(obj))+obj
   need(body==raw and len(pieces)==64,"complete original request exact inverse")
   recipes[key]={"method":"HIACGS01 original complete ordered64 request","prefix_hex":raw[:36].hex(),"length_words":"unsigned little-endian u64","objects":pieces,"whole":pin(raw)}
   record["representation"]="exact_request_join"
  else:
   if key in unique:need(unique[key]["pin"]==pin(raw),"deduplicated same Git also complete SHA/length")
   else:unique[key]={"path":row["path"],"pin":pin(raw)}
   record["representation"]="gzip_body"
  paths.append(record)
 for p in sorted(ACT.rglob("*")):
  if not p.is_file():continue
  raw=read(p);key=pin(raw)["git_blob_sha"];unique.setdefault(key,{"path":str(p),"pin":pin(raw)})
  paths.append({"kind":"independent_review_output","relative_path":p.relative_to(ACT).as_posix(),"representation":"gzip_body",**pin(raw)})
 for p in (ROOT/"READBACK.v1.py",Path(__file__).resolve(),ROOT/"EXECUTOR_RECEIPTS.json"):
  raw=read(p);key=pin(raw)["git_blob_sha"];unique.setdefault(key,{"path":str(p),"pin":pin(raw)})
  paths.append({"kind":"independent_controller_or_terminal","relative_path":p.name,"representation":"gzip_body",**pin(raw)})
 stream=OUT/"COMPLETE_BODIES.gzip-stream";bodies=[]
 with stream.open("xb")as f:
  for key,entry in sorted(unique.items()):
   raw=read(entry["path"],entry["pin"]);compressed=gzip.compress(raw,compresslevel=6,mtime=0);need(decode(compressed,entry["pin"])==raw,"exact individual gzip inverse")
   offset=f.tell();need(f.write(compressed)==len(compressed),"complete bounded body write")
   bodies.append({"raw":entry["pin"],"offset":offset,"compressed":pin(compressed),"crc32":zlib.crc32(raw)&0xffffffff,"isize":len(raw)&0xffffffff})
  f.flush()
 whole=read(stream);byid={x["raw"]["git_blob_sha"]:x for x in bodies};cursor=0
 for row in bodies:
  need(row["offset"]==cursor,"all gzip parts contiguous without gaps");cursor+=row["compressed"]["bytes"]
  piece=whole[row["offset"]:cursor];need(pin(piece)==row["compressed"],"whole compressed member pin")
  decode(piece,row["raw"])
 need(cursor==len(whole),"entire gzip stream final EOF")
 def body(key):
  row=byid[key];return decode(whole[row["offset"]:row["offset"]+row["compressed"]["bytes"]],row["raw"])
 for key,r in recipes.items():
  raw=bytes.fromhex(r["prefix_hex"])
  for o in r["objects"]:
   x=body(o["git_blob_sha"]);need(pin(x)=={k:o[k]for k in("bytes","sha256","git_blob_sha")},"ordered request embedded object exact")
   raw+=struct.pack("<Q",len(x))+x
  need(pin(raw)==r["whole"],"complete joined originalrequest body/EOF")
 index={"schema":"heptatorch.currentd964.capacity.complete-lossless-deduplicated-custody.v1","original_input_paths":census["count"],"original_path_bytes":census["total_bytes"],"paths":paths,"gzip_bodies":bodies,"exact_request_recipes":recipes,"gzip_body_count":len(bodies),"direct_unique_raw_bytes":sum(x["raw"]["bytes"]for x in bodies),"stream":pin(whole),"each_gzip_CRC_ISIZE_EOF_and_all_body_pins_verified":True,"both_original64_requests_reconstructed_exactly":True,"native_or_VM_executions":0,"this_is_new_transport_not_the_original_execution_archive":True,"all_originals_unchanged":True}
 indexrow=put("COMPLETE_BODY_INDEX.json",index);pages=[]
 for i,off in enumerate(range(0,len(whole),PAGE)):
  b=whole[off:off+PAGE]
  row=put("parts/part-%04d.json"%i,{"schema":"heptatorch.currentd964.capacity.lossless-gzip-stream-part.v1","index":i,"offset":off,"raw":pin(b),"base64":base64.b64encode(b).decode()})
  pages.append(row)
 rebuilt=bytearray()
 for i,row in enumerate(pages):
  p=json.loads(read(OUT/row["path"],row));b=base64.b64decode(p["base64"],validate=True)
  need(p["index"]==i and p["offset"]==len(rebuilt)and pin(b)==p["raw"],"all actual transport pages exact ordered inverse");rebuilt+=b
 need(bytes(rebuilt)==whole,"complete transport reconstruction byte-for-byte")
 # Raw source files are only read; final byte and physical identity rechecks preserve original custody.
 for row in census["files"]:read(row["path"],row)
 report={"schema":"heptatorch.currentd964.capacity.transport.actual-readback.v1","status":"PASS_COMPLETE_BODY_CARRIER_AND_ORIGINALS_UNCHANGED","controller":pin(read(Path(__file__).resolve())),"review_report":pin(read(ACT/"REPORT.json")),"index":indexrow,"stream":pin(whole),"pages":pages,"page_count":len(pages),"raw_page_bytes":PAGE,"input_paths":census["count"],"input_bytes":census["total_bytes"],"all_transport_inverse_complete":True,"all_original_request_and_body_inverses_complete":True,"wall_seconds":time.monotonic()-t,"CPU_seconds":time.process_time()-cpu,"own_readonly_budget":{"wall_seconds":90,"CPU_seconds":60,"address_space_bytes":536870912},"original_native_limits_unchanged":True,"native_or_VM_executions":0}
 need(report["wall_seconds"]<90 and report["CPU_seconds"]<60,"own final carrier budget")
 rp=put("REPORT.json",report);signal.alarm(0);print(json.dumps({"status":report["status"],"report":rp,"stream":report["stream"],"pages":len(pages),"wall":report["wall_seconds"],"CPU":report["CPU_seconds"]},sort_keys=True),flush=True)
if __name__=="__main__":main()
