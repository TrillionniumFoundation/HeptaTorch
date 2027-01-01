#!/usr/bin/env python3
"""Independently restore every archived byte and mode, then rejoin all actual input declarations. Executes no archived code."""
import argparse,base64,hashlib,json,os,resource,signal,stat,struct,time,traceback,zipfile,zlib
from pathlib import Path,PurePosixPath
FIELDS=("st_dev","st_ino","st_mode","st_uid","st_gid","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
SOURCE_ROOT="/workspace/library-files/heptatorch-execution-cp175/owner/adam-rankn-state-v2"
SPECS=[
 ("source-v2/REPORT.json","inputs",117,171677,"fef18e59b352ac8bf274fdf857dfd4604f5731568c7def46e110be7aefe18bc2"),
 ("native82680f16-adam-state-local-v1/PRE_BUILD_INPUT_BINDING.json","whole_inputs_before",116,82963,"3e5c82e7f0b18de4e77a3e0af73e71f832896af1e2fc7bedda07eafaf81a1a61"),
 ("native82680f16-adam-state-local-v1/REPORT.json","whole_inputs_before",116,217965,"001d8ff36048caab4ecc6677ba729fbe05a8a039ef816e162e1e4a56b89dcc1e"),
 ("model-v2/REPORT.json","input_bindings_before",140,535041,"ae1b55a969f361652e036ef11a514cc07820dc926b98753e83f5ea8e22ae1963"),
 ("model-v3/REPORT.json","input_bindings_before",187,650506,"caa2f3c83719f772eae320fea80b7f6d2e857187f19103bd1bacf3ee6e7e4929"),
 ("model-process-v2/REQUEST.json","fixed_inputs",2,1165,"bfc4418cb21a6683fa307e2b670019703d3bfc73d0d243f22c97b7075d324dc3"),
 ("model-process-v3/REQUEST.json","fixed_inputs",2,1165,"2b49bd33b85a018f818215a14dfe76c80ebbf19598a91a0f593b0bfb7da4f15e"),
 ("source-process-v2/REQUEST.json","fixed_inputs",3,1667,"33c3a8b539b42c6bf8656cee2f5df0e68687039b20ff29786c3216c4fffebdde")]
def require(v,m):
 if not v:raise ValueError(m)
def encode(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def decode(b):
 def pairs(xs):
  d={}
  for k,v in xs:require(k not in d,"duplicate JSON key");d[k]=v
  return d
 return json.loads(b,object_pairs_hook=pairs,parse_constant=lambda x:(_ for _ in()).throw(ValueError(x)))
def identity(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def physical(s):return [getattr(s,n)for n in FIELDS]
def plain(p):
 p=Path(p);require(p.is_absolute()and str(p)==os.path.abspath(p)and not any(q.is_symlink()for q in(p,*p.parents)),"ordinary absolute path");return p
def read(p,expected=None):
 plain(p);fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK|os.O_CLOEXEC)
 try:
  a=os.fstat(fd);require(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"one regular input")
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
  require(physical(a)==physical(os.fstat(fd))==physical(p.lstat())and len(b)==a.st_size,"stable entire EOF")
 finally:os.close(fd)
 pin=identity(b)
 if expected:require(all(pin[k]==v for k,v in expected.items()if k in pin),"complete content identity")
 return b,physical(a)
def content_pin(row):return{k:row[k]for k in("bytes","sha256","git_blob_sha")}
def save(p,b,mode=0o100644,mtime_ns=None):
 plain(p);require(stat.S_ISREG(mode),"only regular restored body");p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:require(f.write(b)==len(b),"whole create-only restored bytes")
 os.chmod(p,stat.S_IMODE(mode))
 if mtime_ns is not None:require(type(mtime_ns)is int,"exact nanosecond integer");os.utime(p,ns=(mtime_ns,mtime_ns))
 raw,phy=read(p);require(raw==b and phy[2]==mode and(mtime_ns is None or phy[7]==mtime_ns),"entire restored bytes and original mode/time")
 return {"content":identity(b),"nine_fields":phy}
def contained(name):
 q=PurePosixPath(name);require(name and not q.is_absolute()and str(q)==name and ".."not in q.parts and "\\"not in name and "\0"not in name,"canonical archive relative path");return q
def file_pin(path,expected_bytes):
 p=plain(path);a=p.stat();h=hashlib.sha256();g=hashlib.sha1(b"blob "+str(expected_bytes).encode()+b"\0");n=0
 with p.open("rb")as f:
  while True:
   b=f.read(65536)
   if not b:break
   n+=len(b);h.update(b);g.update(b)
 require(physical(a)==physical(p.stat())and n==expected_bytes,"whole streamed archive EOF")
 return {"bytes":n,"sha256":h.hexdigest(),"git_blob_sha":g.hexdigest()}
def execute(a,out):
 start=time.monotonic();cpu=time.process_time();require(resource.getrlimit(resource.RLIMIT_CPU)==(60,60)and resource.getrlimit(resource.RLIMIT_AS)==(536870912,536870912)and os.getpriority(os.PRIO_PROCESS,0)==19,"original reader60CPU90wall512MiB")
 signal.signal(signal.SIGALRM,lambda*x:(_ for _ in()).throw(TimeoutError("90 seconds complete restoration")));signal.alarm(90)
 directory=plain(a.directory);ir,iv=read(directory/"TRANSPORT.json",{"bytes":a.index_bytes,"sha256":a.index_sha256});idx=decode(ir)
 require(idx["schema"]=="heptatorch.adam82680.complete-archive-transport.v1"and idx["payload_files"]==1425 and idx["payload_bytes"]==177663430 and idx["archive_members"]==1426,"entire fixed archive population")
 mr,mv=read(directory/"MANIFEST.json",idx["manifest"]);m=decode(mr)
 require(m["schema"]=="heptatorch.adam82680.complete-originals-and-inputs.v1"and m["source_root"]==SOURCE_ROOT and m["original_root_files"]==1283 and m["original_root_bytes"]==139488549 and m["external_input_files"]==142 and m["external_input_bytes"]==38174881,"all original and external census")
 rows=m["files"];require(len(rows)==1425 and sum(r["bytes"]for r in rows)==177663430 and idx["decoded_archive_bytes"]==177663430+len(mr),"all complete decoded bytes")
 by_name={};by_original={}
 for row in rows:
  name=row["name"];contained(name);require(name not in by_name and row["original_path"]not in by_original,"unique member and original path")
  phy=row["original_nine_fields"];require(len(phy)==9 and all(type(x)is int for x in phy)and row["mode"]==phy[2]and row["mtime_ns"]==phy[7]and row["bytes"]==phy[6]and phy[5]==1 and stat.S_ISREG(row["mode"]),"exact original integer physical metadata")
  if name.startswith("original/"):require(row["original_path"]==SOURCE_ROOT+"/"+name[len("original/"):],"exact original path mapping")
  else:require(name=="external/"+row["original_path"].lstrip("/")and not Path(row["original_path"]).is_relative_to(SOURCE_ROOT),"exact external path mapping")
  by_name[name]=row;by_original[row["original_path"]]=row
 require(sum(n.startswith("original/")for n in by_name)==1283 and sum(r["bytes"]for n,r in by_name.items()if n.startswith("original/"))==139488549,"entire original subtree")
 archive=out/"READBACK_COMPLETE_ADAM82680.zip";offset=0;part_rows=[]
 with archive.open("xb")as f:
  for j,row in enumerate(idx["parts"]):
   require(row["name"]=="part-%04d.json"%j and row["index"]==j and row["offset"]==offset,"ordered transport index")
   b,phy=read(directory/row["name"],row["carrier"]);d=decode(b);v=base64.b64decode(d["base64"],validate=True)
   require(base64.b64encode(v).decode()==d["base64"]and d["schema"]=="heptatorch.adam82680.exact-complete-part.v1"and d["index"]==j and d["offset"]==offset and identity(v)==row["body"]==d["body"],"canonical entire ordered binary part")
   require(f.write(v)==len(v),"whole transport write");offset+=len(v);part_rows.append({"name":row["name"],"carrier":identity(b),"physical":phy,"body":identity(v)})
 require(offset==idx["zip"]["bytes"]and file_pin(archive,offset)==idx["zip"],"complete archive SHA256 and Git identity")
 require(0<offset<134217728,"bounded original archive carrier")
 restored=out/"restored";restored.mkdir();restored_rows=[];position=0
 with archive.open("rb")as physical_zip,zipfile.ZipFile(archive)as z:
  infos=z.infolist();expected=[{"name":"MANIFEST.json",**identity(mr),"mode":0o100644,"mtime_ns":None}]+rows
  require(z.namelist()==[r["name"]for r in expected]and len(set(z.namelist()))==1426,"all unique ordered complete members")
  physical_zip.seek(offset-22);end=physical_zip.read(22);e=struct.unpack("<IHHHHIIH",end)
  require(e[0]==0x06054b50 and e[1]==e[2]==0 and e[3]==e[4]==1426 and e[7]==0 and e[6]+e[5]==offset-22 and z.start_dir==e[6],"single ZIP complete central directory and physical EOF")
  for info,row in zip(infos,expected):
   require(info.header_offset==position and info.compress_type==8 and info.create_system==3 and info.flag_bits&~0x800==0 and not info.extra and not info.comment and info.external_attr>>16==row["mode"]and info.file_size==row["bytes"],"fixed ordered regular Unix member")
   physical_zip.seek(position);h=struct.unpack("<IHHHHHIIIHH",physical_zip.read(30))
   require(h[0]==0x04034b50 and h[2]==info.flag_bits and h[3]==8 and h[6]==info.CRC and h[7]==info.compress_size and h[8]==info.file_size and h[10]==0,"whole local header matches central metadata")
   name=physical_zip.read(h[9]).decode("utf-8"if h[2]&0x800 else"cp437");require(name==row["name"],"entire local filename")
   compressed=physical_zip.read(info.compress_size);require(len(compressed)==info.compress_size,"whole compressed member read")
   inflater=zlib.decompressobj(-15);body=inflater.decompress(compressed,info.file_size+1)
   require(len(body)==info.file_size and inflater.eof and not inflater.unused_data and not inflater.unconsumed_tail and inflater.flush()==b"","strict bounded single raw-DEFLATE stream EOF")
   require(identity(body)==content_pin(row)and zlib.crc32(body)==info.CRC and z.read(info)==body,"all complete CRC SHA256 Git and independent ZIP decode")
   if row["name"]=="MANIFEST.json":require(body==mr,"the full exact archived manifest")
   observed=save(restored/row["name"],body,row["mode"],row["mtime_ns"])
   restored_rows.append({"name":row["name"],**observed})
   position=physical_zip.tell()
  require(position==e[6],"no gaps or hidden local records before central directory")
  for info,row in zip(infos,expected):
   physical_zip.seek(position);h=struct.unpack("<IHHHHHHIIIHHHHHII",physical_zip.read(46))
   require(h[0]==0x02014b50 and h[1]>>8==3 and h[3]==info.flag_bits and h[4]==8 and h[7]==info.CRC and h[8]==info.compress_size and h[9]==info.file_size and h[11]==h[12]==h[13]==0 and h[15]>>16==row["mode"]and h[16]==info.header_offset,"entire independent central entry")
   name=physical_zip.read(h[10]).decode("utf-8"if h[3]&0x800 else"cp437");require(name==row["name"],"central filename");position=physical_zip.tell()
  require(position==e[6]+e[5]==offset-22,"all central bytes consumed exactly")
 reconstructed=[];referenced=set();outside=set();report_pins=[];different=[]
 for name,key,count,n,h in SPECS:
  b,_=read(restored/"original"/name,{"bytes":n,"sha256":h});original=decode(b);v=original[key]
  require(len(v)==count,"entire original report reference count");report_pins.append({"name":name,**identity(b)})
  items=list(v.items())if isinstance(v,dict)else[(x["path"],x)for x in v]
  for j,(path,d)in enumerate(items):
   require(path in by_original and("path"not in d or d["path"]==path),"the exact referenced original path")
   row=by_original[path];want=d.get("content",d);want={k:want[k]for k in("bytes","sha256","git_blob_sha")if k in want}
   require(type(want["bytes"])is int and all(row[k]==value for k,value in want.items()),"whole exact report-input content relation")
   old=d.get("physical_fields")
   if "physical"in d:old=[d["physical"][k]for k in FIELDS]
   if old is not None:require(len(old)==9 and all(type(x)is int for x in old),"all original64-bit integers preserved")
   same=None if old is None else old==row["original_nine_fields"]
   reconstructed.append({"report":name,"field":key,"index":j,"path":path,"declared_content":want,"declared_physical_fields":old,"archive_member":row["name"],"current_nine_fields":row["original_nine_fields"],"declared_physical_matches_current":same})
   if same is False:different.append({"report":name,"index":j,"path":path})
   referenced.add(path)
   if row["name"].startswith("external/"):outside.add(row["name"])
 require(len(reconstructed)==683 and len(referenced)==307 and len(outside)==142 and outside=={n for n in by_name if n.startswith("external/")}and reconstructed==m["input_declarations"],"independent whole683 input join and entire142 external closure")
 require(m["scope"]==idx["scope"]and m["scope"]["historical_physical_differences"]==different and m["scope"]["raw_original_reports_rewritten"]is False,"original scope and physical differences exactly retained")
 v2=decode(read(restored/"original/model-process-v2/TERMINAL.json")[0]);v3=decode(read(restored/"original/model-process-v3/TERMINAL.json")[0])
 require(v2["status"]=="FAIL"and v2["actual_child_CPU_within_original_bound"]is False and v2["actual_child_CPU_seconds"]>90 and v3["status"]=="PASS_ORIGINAL_VM_ADAM_STATE_AND_TERMINAL"and v3["actual_child_CPU_within_original_bound"]is True and v3["actual_child_CPU_seconds"]<=90,"failed and successful original CPU boundaries remain distinct")
 for version,t in(("v2",v2),("v3",v3)):
  read(restored/("original/model-"+version+"/REPORT.json"),t["worker_report"])
  for name in("stdout.original.log","stderr.original.log"):read(restored/("original/model-process-"+version)/name,t[name])
 native=decode(read(restored/"original/native82680f16-adam-state-local-v1/REPORT.json")[0])
 image=native["products"]["image"];image_path=restored/by_original[image["path"]]["name"];read(image_path,content_pin(image))
 require(native["exit_code"]==0 and native["stdout_EOF"]is True and native["stderr_EOF"]is True and image["bytes"]==16773120 and image["sha256"]=="1dd55c069c2fe07b03864b314f99d911af83a913cae91ec4b7d121c3102e4035","whole original65 image and terminal retained")
 for row,observed in zip([{"name":"MANIFEST.json",**identity(mr),"mode":0o100644,"mtime_ns":None}]+rows,restored_rows):
  b,phy=read(restored/row["name"],content_pin(row));require(phy==observed["nine_fields"]and phy[2]==row["mode"],"all restored originals unchanged after complete join")
 require(read(directory/"TRANSPORT.json")[0]==ir and read(directory/"TRANSPORT.json")[1]==iv and read(directory/"MANIFEST.json")[0]==mr and read(directory/"MANIFEST.json")[1]==mv,"original complete carrier metadata unchanged")
 for row in part_rows:require(read(directory/row["name"],row["carrier"])[1]==row["physical"],"all original part entities unchanged")
 result={"schema":"heptatorch.adam82680.independent-complete-restoration.v1","status":"PASS_COMPLETE1426_ARCHIVE_MEMBERS_683_REFERENCES_AND_ORIGINAL_MODES","transport":identity(ir),"manifest":identity(mr),"archive":idx["zip"],"archive_members":1426,"restored_payload_files":1425,"restored_payload_bytes":177663430,"all683_declarations_reconstructed":True,"original_root_files":1283,"external_inputs":142,"original_reports":report_pins,"restored":restored_rows,"scope":m["scope"],"historical_physical_differences":different,"new_physical_root":str(restored),"original_paths_or_execution_identities_reused":False,"mode_and_mtime_ns_exactly_restored":True,"all_CRC_SHA256_Git_SHA_raw_DEFLATE_EOF":True,"CPU_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-start,"limits":{"CPU_seconds":60,"wall_seconds":90,"AS_bytes":536870912,"nice":19},"native_or_model_executed":False,"full_SOURCE_admission":None,"runtime_qualification":False}
 require(result["CPU_seconds"]<=60 and result["wall_seconds"]<90,"actual original independent read bounds")
 b=encode(result);save(out/"REPORT.json",b);signal.alarm(0)
 print(json.dumps({"status":result["status"],"report":identity(b),"restored_files":1425,"decoded_bytes":177663430,"CPU_seconds":result["CPU_seconds"],"wall_seconds":result["wall_seconds"]},sort_keys=True),flush=True)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--directory",type=Path,required=True);p.add_argument("--index-bytes",type=int,required=True);p.add_argument("--index-sha256",required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 out=plain(a.output);directory=plain(a.directory);require(not out.exists()and not out.is_relative_to(directory)and not directory.is_relative_to(out),"new independent reconstruction root");out.mkdir(parents=True)
 try:execute(a,out)
 except BaseException as e:
  try:save(out/"FAILURE.json",encode({"status":"FAIL_READBACK_ONLY","error_type":type(e).__name__,"error":str(e),"traceback":traceback.format_exc(),"archive_modified":False,"native_or_model_executed":False}))
  except BaseException:pass
  raise
if __name__=="__main__":main()
