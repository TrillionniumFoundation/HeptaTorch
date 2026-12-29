"""Package only exact fixed legacy SOURCE input bytes for a separate host."""
import argparse, ast, concurrent.futures, copy, hashlib, json, os, resource, stat, sys, threading, time, traceback, zlib
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):
 need(type(b)is bytes,"complete bytes");return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,expected=None):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute ordinary file")
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link input")
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
  z=os.fstat(fd);c=p.lstat()
  need(all(getattr(a,k)==getattr(z,k)==getattr(c,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input")
 finally:os.close(fd)
 if expected is not None:need(pin(b)==ident(expected),"complete byte identity "+str(p))
 return b
def put(p,value):
 b=value if type(value)is bytes else enc(value);p=Path(p)
 need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary independent output")
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"complete durable output readback");return dict(path=str(p),**pin(b))

import base64
def exact_unpack(raw,expected):
 d=zlib.decompressobj();back=d.decompress(raw,expected["bytes"]+1)
 need(d.eof and not d.unused_data and not d.unconsumed_tail,"one whole bounded compressed member")
 back+=d.flush();need(pin(back)==ident(expected),"entire uncompressed member");return back
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated strict Python")
 ap=argparse.ArgumentParser();ap.add_argument("--request",required=True);ap.add_argument("--request-bytes",type=int,required=True);ap.add_argument("--request-sha256",required=True);args=ap.parse_args()
 raw_request=read(args.request,dict(bytes=args.request_bytes,sha256=args.request_sha256));q=json.loads(raw_request)
 need(q["schema"]=="r47.source-fixed-input-transport.request.v1"and q["ready"]is True,"explicit fixed byte transport request")
 need(q["resource"]==dict(cpu_seconds=20,timeout_seconds=30,memory_max_bytes=536870912,nice=19),"fixed transport limits")
 resource.setrlimit(resource.RLIMIT_CPU,(20,20));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
 wall=time.monotonic_ns();cpu=time.process_time_ns();controller=read(q["controller"]["path"],q["controller"])
 need(controller==read(Path(__file__).absolute(),q["controller"]),"exact executed full controller")
 rows=q["files"];need(len(rows)==286 and len({r["path"]for r in rows})==286 and sum(r["bytes"]for r in rows)==64173381,"all original286 fixed logical files")
 out=Path(q["output"]);need(not out.exists(),"new transport directory");out.mkdir(parents=True,exist_ok=False)
 complete=[];errors=[];members={}
 for index,row in enumerate(rows):
  try:
   body=read(row["path"],row);key=str(row["bytes"])+":"+row["sha256"]
   if key not in members:
    packed=zlib.compress(body,6);need(exact_unpack(packed,row)==body,"complete per-file compressed forward and inverse")
    members[key]=dict(original=ident(row),compressed=pin(packed),encoding="base64+zlib",data_base64=base64.b64encode(packed).decode("ascii"))
   else:
    other=base64.b64decode(members[key]["data_base64"],validate=True)
    need(pin(other)==members[key]["compressed"]and exact_unpack(other,row)==body,"duplicate pin retains entire byte equality")
   complete.append(dict(index=index,logical=row,member=key));del body
  except Exception as e:
   errors.append(dict(index=index,logical=row,error=dict(type=type(e).__name__,message=str(e))))
 need(len(complete)+len(errors)==len(rows),"all fixed logical file outcomes retained")
 for row in complete:
  body=read(row["logical"]["path"],row["logical"]);compressed=base64.b64decode(members[row["member"]]["data_base64"],validate=True)
  need(exact_unpack(compressed,row["logical"])==body,"every whole physical input reread and compared")
 need(read(args.request,pin(raw_request))==raw_request and read(q["controller"]["path"],q["controller"])==controller,"request and controller unchanged")
 bundle=enc(dict(schema="r47.source-fixed-input-complete-transport.v1",request=dict(path=args.request,**pin(raw_request)),files=complete,members=members))
 packed=zlib.compress(bundle,1);need(exact_unpack(packed,pin(bundle))==bundle,"complete entire transport inverse")
 packed_row=put(out/"COMPLETE_INPUT_BYTES.json.zlib",packed)
 parts=[]
 for i,offset in enumerate(range(0,len(packed),393216)):
  body=packed[offset:offset+393216];parts.append(put(out/("part%03d.bin"%i),body))
 need(b"".join(read(row["path"],row)for row in parts)==packed,"all original transport part bytes")
 inventory=put(out/"COMPLETE_LOGICAL_FILES.json",dict(schema="r47.source-fixed-input-complete-inventory.v1",requested=rows,complete=complete,errors=errors,unique_members=[dict(key=key,original=members[key]["original"],compressed=members[key]["compressed"])for key in sorted(members)]))
 report=dict(schema="r47.source-fixed-input-transport-report.v1",status="PASS_ALL286_EXACT_INPUTS_PACKAGED"if not errors else"PARTIAL_FIXED_INPUTS_PACKAGED",
  controller=q["controller"],request=dict(path=args.request,**pin(raw_request)),requested_count=len(rows),requested_bytes=sum(r["bytes"]for r in rows),
  packaged_count=len(complete),packaged_bytes=sum(r["logical"]["bytes"]for r in complete),missing_or_changed=errors,unique_members=len(members),
  transport=dict(compressed=packed_row,decoded=pin(bundle),parts=parts),inventory=inventory,
  all_successful_inputs_reread_in_full=True,all_transport_members_verified_in_full=True,logical_paths_unmodified=True,
  HIA_executed=False,model_executed=False,native_executed=False,SOURCE_executed=False,full_SOURCE_admission=None,
  resource=q["resource"],elapsed_ns=time.monotonic_ns()-wall,cpu_ns=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
 report_row=put(out/"REPORT.json",report);print(json.dumps(dict(status=report["status"],report=report_row,inventory=inventory,transport=report["transport"]),sort_keys=True),flush=True)
 return 0 if not errors else 2
if __name__=="__main__":raise SystemExit(main())
