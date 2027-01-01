#!/usr/bin/env python3
"""Read complete original objects and apply the original f1/f0 segment-layout arithmetic."""
import hashlib,json,os,resource,signal,stat,struct,time,traceback
from pathlib import Path
I=json.loads("{\"root\":\"/tmp/heptatorch-native4512-link-layout-diagnostic-v1\",\"linker\":{\"path\":\"/tmp/heptatorch-native4512-header-fixed-cp169-v1/toolchain/sources/candidate-linker.hepta\",\"bytes\":309879,\"sha256\":\"0e90decbccf6cdb4497b585a2aa465e93cc6a94cf4a8d21219d5c5d2ce583cf0\"},\"baseline\":{\"root\":\"/tmp/heptatorch-native-success-original-cp167-v1/artifact-18382311829/restored/native/result/cold\",\"build\":{\"bytes\":107306,\"sha256\":\"351f830175c29e96d4429a139242ecb5eff8367de951dc03463e8997cfcb020d\"},\"image\":{\"bytes\":16719872,\"sha256\":\"d3c821ac6af1ebfbde2162231463102797cd4876259f1a288d140b4c8265fb45\"}},\"candidate\":{\"root\":\"/tmp/heptatorch-native4512-header-fixed-cp169-v1/native/result/cold\",\"build\":{\"bytes\":87294,\"sha256\":\"fabbbc567d9070a0facd5c14456ea6b103a7c80d19537820cc6e3d8c8fbf631f\"}},\"original_image_cap\":16777216}")
resource.setrlimit(resource.RLIMIT_CPU,(10,10))
resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
signal.alarm(15)
start=time.monotonic();cpu=time.process_time()
R=Path(I["root"]);R.mkdir(parents=True,exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def ident(s):return dict(device=s.st_dev,inode=s.st_ino,mode=s.st_mode,nlink=s.st_nlink,uid=s.st_uid,gid=s.st_gid,size=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
def read(p,w):
 p=Path(p)
 assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 a=ident(p.stat());assert stat.S_ISREG(a["mode"])and a["nlink"]==1
 b=p.read_bytes();z=ident(p.stat());assert a==z
 assert len(b)==w["bytes"]and hashlib.sha256(b).hexdigest()==w["sha256"]
 return b,dict(path=str(p),**pin(b),physical_before=a,physical_after=z)
def put(name,b):
 p=R/name
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return dict(path=str(p),**pin(b))
def align(x,a):
 assert a>0 and a&(a-1)==0
 return (x+a-1)&(-a)
report=dict(schema="heptatorch.original-linker-complete-object-layout-readback.v1",status="FAIL",native_reexecuted=False,application_executed=False,limits_raised=False)
try:
 put("PROGRAM.py",Path(__file__).read_bytes());put("FIXED_INPUTS.json",enc(I))
 source,source_row=read(I["linker"]["path"],I["linker"])
 assert b'v180:u64 = const() {"value":4096}'in source
 assert b'v935:u64 = select(v933,v934,v929)'in source
 assert b'v937:u64 = call(v936,v926) {"function":"f11"}'in source
 assert b'v985:u64 = int.add.wrap(v980,v976)'in source
 assert b'v205:u64 = const() {"value":16777216}'in source
 results={}
 for key in ("baseline","candidate"):
  q=I[key];D=Path(q["root"]);data,brow=read(D/"build.json",q["build"]);build=json.loads(data)
  assert len(build["units"])==64
  ro=4096;rw=0;objects=[];sections=[];first_cap_refusal=None;symbols=0
  for item in build["units"]:
   obj,row=read(D/(item["name"]+".o"),{"bytes":item["object_bytes"],"sha256":item["object_sha256"]})
   assert obj[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<H",obj,16)[0]==1 and struct.unpack_from("<H",obj,18)[0]==62
   shoff=struct.unpack_from("<Q",obj,40)[0];shsize,shnum,shstr=struct.unpack_from("<3H",obj,58)
   assert shsize==64 and shoff+shsize*shnum<=len(obj)and shstr<shnum
   headers=[struct.unpack_from("<IIQQQQIIQQ",obj,shoff+64*j)for j in range(shnum)]
   st=headers[shstr];strings=obj[st[4]:st[4]+st[5]]
   before_ro,before_rw=ro,rw
   for j,h in enumerate(headers):
    name_at,typ,flags,address,off,size,link,info,al,entsize=h
    if typ==2:assert entsize==24;symbols+=size//24
    if not flags&2:continue
    assert typ in (1,8)and flags&~7==0 and flags&5!=5 and not(typ==8 and flags&4)
    assert al>0 and al&(al-1)==0
    z=strings.find(b"\0",name_at);assert z>=name_at
    name=strings[name_at:z].decode("ascii")
    segment="write"if flags&1 else "read_execute"
    before=rw if flags&1 else ro;at=align(before,al);end=at+size
    entry=dict(unit=item["name"],section_index=j,name=name,type=typ,flags=flags,alignment=al,size=size,segment=segment,before=before,aligned_start=at,end=end)
    entry["original_f1_cap_predicates"]=dict(aligned_start_gt_16MiB=at>I["original_image_cap"],size_gt_remaining=size>I["original_image_cap"]-at)
    if first_cap_refusal is None and any(entry["original_f1_cap_predicates"].values()):first_cap_refusal=entry
    sections.append(entry)
    if flags&1:rw=end
    else:ro=end
   objects.append(dict(name=item["name"],file=row,read_execute_delta=ro-before_ro,write_delta=rw-before_rw,section_count=shnum))
  aligned_ro=align(ro,4096);image_bytes=aligned_ro+rw
  results[key]=dict(build=brow,source_sha256=build["source_sha256"],functions=build["functions"],objects=objects,sections=sections,symbol_table_rows=symbols,raw_read_execute_end=ro,aligned_read_execute_end=aligned_ro,write_bytes=rw,computed_image_bytes=image_bytes,first_f1_cap_refusal=first_cap_refusal,original_f0_cap_predicates=dict(aligned_read_execute_gt_16MiB=aligned_ro>I["original_image_cap"],write_gt_remaining=rw>I["original_image_cap"]-aligned_ro))
  if key=="baseline":
   image,imrow=read(D/"heptatorch",q["image"]);assert build["status"]=="PASS_NATIVE_BUILD_ONLY"and image_bytes==len(image)==build["native_bytes"]
   results[key]["actual_success_image"]=imrow;results[key]["computed_size_equals_original_native_image"]=True
  else:
   assert len(build["processes"])==65 and all(x["exit_code"]==0 for x in build["processes"][:64])
   assert build["processes"][-1]["name"]=="link"and build["processes"][-1]["exit_code"]==2
 report.update(status="PASS_COMPLETE_ORIGINAL_LAYOUT_READBACK",linker=source_row,results=results,original_image_cap=I["original_image_cap"],image_delta_bytes=results["candidate"]["computed_image_bytes"]-results["baseline"]["computed_image_bytes"],candidate_excess_bytes=max(0,results["candidate"]["computed_image_bytes"]-I["original_image_cap"]),complete_linker_control_flow_equivalence_claimed=False)
except BaseException as e:report["exception"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
finally:
 report.update(cpu_seconds=time.process_time()-cpu,elapsed_seconds=time.monotonic()-start)
 row=put("REPORT.json",enc(report))
 print(json.dumps(dict(status=report["status"],report=row,candidate_excess_bytes=report.get("candidate_excess_bytes"),exception=report.get("exception")),sort_keys=True),flush=True)
if report["status"]!="PASS_COMPLETE_ORIGINAL_LAYOUT_READBACK":raise SystemExit(1)
