#!/usr/bin/env python3
"""Independent readback of every carrier/member; never execute restored material."""
import argparse,base64,binascii,hashlib,io,json,os,resource,signal,stat,struct,time,traceback,zipfile,zlib
from pathlib import Path,PurePosixPath
FIELDS=("st_dev","st_ino","st_mode","st_size","st_uid","st_gid","st_nlink","st_mtime_ns","st_ctime_ns")
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+bytes([0])+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def put(p,b):
 with p.open("xb")as f:need(f.write(b)==len(b),"complete create-only output")
 need(p.read_bytes()==b,"whole output readback")
def physical(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink(),"regular input")
 return{k:getattr(s,k)for k in FIELDS}
def safe(name):
 q=PurePosixPath(name);need(not q.is_absolute()and str(q)==name and all(x not in("",".","..")for x in q.parts),"safe exact member name");return q.parts
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--carrier",type=Path,required=True);ap.add_argument("--index-sha256",required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False)
 resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));os.nice(max(0,19-os.nice(0)))
 def expired(*x):raise TimeoutError("60-second restoration-only bound")
 signal.signal(signal.SIGALRM,expired);signal.setitimer(signal.ITIMER_REAL,60);start,cpu=time.monotonic(),time.process_time();report=dict(status="FAIL",native_executed=False,source_VM_executed=False,Torch_executed=False,archived_code_executed=False,new_restored_physical_identities=True);inputs=[]
 try:
  p=a.carrier/"CARRIER_INDEX.json";meta=physical(p);ib=p.read_bytes();need(physical(p)==meta and pin(ib)["sha256"]==a.index_sha256,"whole fixed carrier index");inputs.append((p,meta,ib));index=json.loads(ib)
  need(index["schema"]=="heptatorch.sgd-duplicate.complete-carrier.v1","known complete carrier")
  pieces=[];offset=0
  for number,row in enumerate(index["parts"]):
   p=a.carrier.joinpath(*safe(row["path"]));meta=physical(p);b=p.read_bytes();need(physical(p)==meta and pin(b)==row["content"],"whole original part");inputs.append((p,meta,b));part=json.loads(b)
   need(part["index"]==row["index"]==number and part["offset"]==row["offset"]==offset,"exact contiguous parts")
   raw=base64.b64decode(part["data_base64"],validate=True);need(pin(raw)==part["content"]==row["decoded"],"whole decoded part");pieces.append(raw);offset+=len(raw)
  raw=b"".join(pieces);need(pin(raw)==index["archive"],"whole original exact ZIP");put(a.output/"ORIGINAL_TASK_FILES.zip",raw)
  expected={r["member"]:r for r in index["complete_zip_members"]};need(len(expected)==index["zip_members"],"unique declared members")
  bodies={};end=0
  with zipfile.ZipFile(io.BytesIO(raw))as z:
   infos=z.infolist();need(len(infos)==len(expected)and len(set(z.namelist()))==len(infos)and set(z.namelist())==set(expected),"exact complete original member set")
   for info in infos:
    safe(info.filename);row=expected[info.filename];need(info.header_offset==row["header_offset"]==end and info.compress_type==8 and not(info.flag_bits&9),"original complete contiguous compression")
    h=struct.unpack_from("<4s5H3L2H",raw,info.header_offset);need(h[0]==b"PK\x03\x04"and h[3]==8,"complete local header")
    offset=info.header_offset+30+h[-2]+h[-1];need(offset==row["compressed_offset"]and info.compress_size==row["compressed_bytes"],"exact original compressed extent")
    end=offset+info.compress_size;dec=zlib.decompressobj(-15);body=dec.decompress(raw[offset:end])+dec.flush()
    need(dec.eof and not dec.unused_data and not dec.unconsumed_tail and len(body)==info.file_size,"whole deflate EOF")
    need(binascii.crc32(body)&0xffffffff==info.CRC==row["crc32"]and pin(body)==row["content"]and z.read(info)==body,"complete CRC/SHA/Git original bytes")
    bodies[info.filename]=body
   need(end==z.start_dir and z.testzip()is None,"whole central directory and all ZIP CRC")
  original=bodies.pop("inventory/ORIGINAL_FILES.json");need(pin(original)==index["original_files_index"],"complete original nine-field inventory");inventory=json.loads(original);put(a.output/"ORIGINAL_FILES.json",original)
  need(len(bodies)==inventory["source_files"]==index["original_files"]and sum(len(b)for b in bodies.values())==inventory["source_bytes"]==index["original_bytes"],"complete originals population and bytes")
  restored=[]
  for row in inventory["files"]:
   need(row["member"]=="original/"+row["path"]and row["member"]in bodies,"exact original path join");b=bodies.pop(row["member"]);need(pin(b)==row["content"],"whole original body independent manifest")
   target=a.output/"restored"/"original";target=target.joinpath(*safe(row["path"]));target.parent.mkdir(parents=True,exist_ok=True);put(target,b);old=row["original_physical"];os.chmod(target,stat.S_IMODE(old["st_mode"]));os.utime(target,ns=(old["st_mtime_ns"],old["st_mtime_ns"]))
   now=physical(target);need(target.read_bytes()==b and now["st_size"]==old["st_size"]and now["st_mode"]==old["st_mode"]and now["st_mtime_ns"]==old["st_mtime_ns"],"whole restored bytes/mode/mtime; new inode")
   restored.append(dict(path=row["path"],content=pin(b),original_physical=old,new_restored_physical=now))
  need(not bodies,"all original members restored")
  need(all(physical(p)==meta and p.read_bytes()==b for p,meta,b in inputs),"all carrier inputs unchanged")
  report.update(status="PASS_COMPLETE_CARRIER_ALL_ORIGINAL_FILES_RESTORED",archive=index["archive"],carrier_index=pin(ib),original_files=index["original_files"],original_bytes=index["original_bytes"],zip_members=index["zip_members"],files=restored,all_originals_whole_CRC_SHA_Git_EOF=True,all_original_metadata_retained_verbatim=True,physical_identity_inherited=False)
 except BaseException as e:report["failure"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 finally:
  signal.setitimer(signal.ITIMER_REAL,0);report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start);put(a.output/"REPORT.json",enc(report));print(json.dumps({k:report.get(k)for k in("status","original_files","original_bytes","zip_members","CPU_seconds","wall_seconds","failure")}),flush=True)
 return int(not report["status"].startswith("PASS_"))
if __name__=="__main__":raise SystemExit(main())

