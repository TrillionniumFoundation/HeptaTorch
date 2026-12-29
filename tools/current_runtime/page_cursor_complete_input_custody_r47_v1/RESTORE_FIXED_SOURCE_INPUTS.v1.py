"""Recover every exact original legacy input through the existing authenticated host route."""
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

import base64,subprocess
def pairs(rows):
 out={}
 for key,value in rows:need(key not in out,"unique JSON field");out[key]=value
 return out
def parse(raw):return json.loads(raw,object_pairs_hook=pairs)
def unpack(raw,expected):
 d=zlib.decompressobj();body=d.decompress(raw,expected["bytes"]+1)
 need(d.eof and not d.unused_data and not d.unconsumed_tail,"one whole bounded compressed stream")
 body+=d.flush();need(pin(body)==ident(expected),"complete decoded bytes");return body
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated strict Python")
 ap=argparse.ArgumentParser();ap.add_argument("--request",required=True);ap.add_argument("--request-bytes",type=int,required=True);ap.add_argument("--request-sha256",required=True);a=ap.parse_args()
 qr=read(a.request,dict(bytes=a.request_bytes,sha256=a.request_sha256));q=parse(qr)
 need(q["schema"]=="r47.source-fixed-input-recovery.request.v1"and q["ready"]is True,"fixed complete recovery request")
 need(q["resource"]==dict(cpu_seconds=20,timeout_seconds=60,memory_max_bytes=536870912,nice=19),"fixed short transfer budget")
 resource.setrlimit(resource.RLIMIT_CPU,(20,20));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
 wall=time.monotonic_ns();cpu=time.process_time_ns();own=read(q["controller"]["path"],q["controller"])
 need(own==read(Path(__file__).absolute(),q["controller"]),"whole executed recovery controller")
 expected=q["files"];need(len(expected)==286 and len({r["path"]for r in expected})==286 and sum(r["bytes"]for r in expected)==64173381,"all original286 logical inputs")
 need(q["remote_host"]=="desktop-ts","observed existing authenticated host route")
 out=Path(q["output"]);out.mkdir(parents=True,exist_ok=False);(out/"transport").mkdir();(out/"restored").mkdir()
 copied={};transfer=[]
 def pull(name,row):
  need(row["path"].startswith("/home/qian-qi/HeptaTorch-work/")and all(c.isalnum()or c in"/._-"for c in row["path"]),"exact normalized remote project input")
  dest=out/"transport"/name;need(not dest.exists(),"fresh transfer destination")
  argv=["/usr/bin/scp","-B","-o","BatchMode=yes","-o","StrictHostKeyChecking=yes","-o","ConnectTimeout=5",q["remote_host"]+":"+row["path"],str(dest)]
  result=subprocess.run(argv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=20,check=False)
  record=dict(argv=argv,returncode=result.returncode,stdout=pin(result.stdout),stderr=pin(result.stderr),
              stdout_hex=result.stdout.hex(),stderr_hex=result.stderr.hex())
  transfer.append(record);need(result.returncode==0,"authenticated exact-file transfer "+name)
  raw=read(dest,row)
  with dest.open("rb")as f:os.fsync(f.fileno())
  need(read(dest,row)==raw,"entire durable transferred file")
  copied[name]=dict(path=str(dest),**pin(raw));return raw
 report_raw=pull("PACK_REPORT.json",q["pack_report"]);inventory_raw=pull("PACK_INVENTORY.json",q["pack_inventory"])
 report=parse(report_raw);inventory=parse(inventory_raw)
 need(report["status"]=="PASS_ALL286_EXACT_INPUTS_PACKAGED"and report["requested_count"]==report["packaged_count"]==286
      and report["requested_bytes"]==report["packaged_bytes"]==64173381 and report["missing_or_changed"]==[]
      and report["unique_members"]==255 and report["request"]==q["pack_request"],"entire actual successful pack report")
 need(report["transport"]==q["transport"]and report["inventory"]==q["pack_inventory"],"complete fixed packed byte custody")
 need(inventory["requested"]==expected and inventory["errors"]==[]and len(inventory["complete"])==286,"all original requested input records")
 compressed=pull("COMPLETE_INPUT_BYTES.json.zlib",q["transport"]["compressed"])
 decoded=unpack(compressed,q["transport"]["decoded"]);bundle=parse(decoded)
 need(bundle["schema"]=="r47.source-fixed-input-complete-transport.v1"and bundle["request"]==q["pack_request"]
      and bundle["files"]==inventory["complete"]and len(bundle["members"])==255,"entire transport membership and provenance")
 files=bundle["files"];members=bundle["members"];used=set()
 for i,row in enumerate(files):
  need(row["index"]==i and row["logical"]==expected[i]and row["member"]==str(expected[i]["bytes"])+":"+expected[i]["sha256"],"every original286 complete ordered logical row")
  used.add(row["member"])
 need(used==set(members),"no missing or undeclared transport member")
 unique=[]
 for key in sorted(members):
  row=members[key];need(row["encoding"]=="base64+zlib"and key==str(row["original"]["bytes"])+":"+row["original"]["sha256"],"complete transport member identity")
  packed=base64.b64decode(row["data_base64"],validate=True);need(pin(packed)==row["compressed"],"whole compressed member")
  body=unpack(packed,row["original"]);unique.append(dict(key=key,original=pin(body),compressed=pin(packed)));del packed,body
 need(unique==inventory["unique_members"],"every original255 complete payload identity")
 def restore(i):
  row=files[i];member=members[row["member"]];packed=base64.b64decode(member["data_base64"],validate=True)
  need(pin(packed)==member["compressed"],"whole exact member transport")
  body=unpack(packed,row["logical"]);written=put(out/"restored"/("input%03d.bin"%i),body)
  return dict(index=i,logical=row["logical"],actual=written,complete_bytes_equal=True)
 pending={};aliases=[];maximum=0
 with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:
  def submit(i):
   nonlocal maximum
   pending[i]=pool.submit(restore,i);maximum=max(maximum,len(pending));need(maximum<=4,"at most four transfer writers")
  for i in range(4):submit(i)
  for i in range(286):
   row=pending.pop(i).result();need(row["index"]==i,"entire ordered output")
   aliases.append(row)
   if i+4<286:submit(i+4)
  need(not pending and len(aliases)==286,"all writer results collected and joined")
 for row in aliases:
  raw=read(row["actual"]["path"],row["actual"]);member=members[files[row["index"]]["member"]]
  body=unpack(base64.b64decode(member["data_base64"],validate=True),row["logical"])
  need(raw==body,"every complete independent output reread against original byte payload")
 for row in copied.values():read(row["path"],row)
 need(read(a.request,pin(qr))==qr and read(q["controller"]["path"],q["controller"])==own,"whole controller and request unchanged")
 proof=put(out/"COMPLETE_RECOVERY_PROOF.json",dict(schema="r47.source-fixed-input-complete-recovery-proof.v1",
  requested=expected,source_inventory=q["pack_inventory"],source_report=q["pack_report"],transport=q["transport"],
  complete_unique_members=unique,aliases=aliases,all286_whole_outputs_fsynced_and_reread=True,all255_complete_compressed_members_verified=True,
  source_logical_paths_unmodified=True,source_indexes_unmodified=True))
 amap=put(out/"READ_ALIASES.json",dict(schema="r47.source-fixed-input-read-aliases.v1",aliases=aliases,
  logical_inputs_unmodified=True,current_source_index_unmodified=True,full_SOURCE_admission=None))
 receipts=put(out/"TRANSFER_RECEIPTS.json",dict(schema="r47.existing-authenticated-host-transfer-receipts.v1",host=q["remote_host"],transfers=transfer,copied=copied,host_key_verification_required=True))
 result=dict(schema="r47.source-fixed-input-recovery-report.v1",status="PASS_ALL286_EXACT_INPUTS_RECOVERED",
  controller=q["controller"],request=dict(path=a.request,**pin(qr)),proof=proof,aliases=amap,transfer_receipts=receipts,
  recovered_files=286,recovered_bytes=64173381,unique_payloads=255,max_pending_writers=maximum,all_workers_joined=True,
  all_output_bytes_fsynced_and_reread=True,all_local_inputs_reread_in_full=True,logical_paths_unmodified=True,source_indexes_unmodified=True,
  HIA_executed=False,model_executed=False,native_executed=False,SOURCE_executed=False,full_SOURCE_admission=None,resource=q["resource"],
  elapsed_ns=time.monotonic_ns()-wall,cpu_ns=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
 written=put(out/"REPORT.json",result);print(json.dumps(dict(status=result["status"],report=written,proof=proof,aliases=amap,transfer_receipts=receipts),sort_keys=True),flush=True)
if __name__=="__main__":main()
