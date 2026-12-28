"""Verify the frozen HIGH196 records; optionally restore content objects."""
import argparse,base64,hashlib,json,lzma,os,sys,zlib
from pathlib import Path
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(v):return{k:v[k]for k in("bytes","sha256")}
def pairs(rows):
 d={}
 for k,v in rows:need(k not in d,"duplicate JSON member");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=pairs)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 need(p.is_file()and not any(q.is_symlink()for q in(p,*p.parents)),"ordinary input")
 a=p.stat();b=p.read_bytes();c=p.stat()
 need(all(getattr(a,k)==getattr(c,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable input")
 if e is not None:need(pin(b)==ident(e),"whole input "+str(p))
 return b
def rel(s):
 p=Path(s);need(not p.is_absolute()and".."not in p.parts and p.as_posix()==s,"normalized member");return p
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"output readback");return dict(path=str(p),**pin(b))
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--output",type=Path,required=True);ap.add_argument("--restore",action="store_true");a=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"use python3 -I -S -B")
 here=Path(__file__).absolute().parent;out=a.output.absolute()
 need(not out.exists()and out!=here and here not in out.parents and out not in here.parents and not any(p.is_symlink()for p in(out,*out.parents)),"fresh separate output")
 lock=parse(read(here/"LOCK.json"));manifest=parse(read(here/"PACKAGE_MANIFEST.json",lock["manifest"]))
 need({p.relative_to(here).as_posix()for p in here.rglob("*")if p.is_file()}==set(manifest["files"])|{"PACKAGE_MANIFEST.json","LOCK.json"},"exact package members")
 for name,row in manifest["files"].items():read(here/rel(name),row)
 contract=parse(read(here/"ENTRY_CONTRACT.json"));ix=parse(read(here/"records"/"RECORD_INDEX.json"));packed=b""
 for i,row in enumerate(ix["parts"]):
  name="%04d.b64"%i;need(Path(row["path"]).name==name,"transport order")
  b=read(here/"records"/"parts"/name,row);need(b.endswith(b"\n")and b.count(b"\n")==1,"one base64 line")
  packed+=base64.b64decode(b[:-1],validate=True)
 need(pin(packed)==ident(ix["archive"]),"whole archive")
 d=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=1073741824);decoded=d.decompress(packed,max_length=ix["decoded"]["bytes"]+1)
 need(d.eof and not d.unused_data and pin(decoded)==ident(ix["decoded"]),"single complete XZ stream")
 B=parse(decoded);need(B["files"]==ix["files"]and B["external_files"]==ix["external_files"],"archived index equality");objects={}
 for key,row in B["objects"].items():
  need(row["encoding"]in("utf-8","base64"),"explicit encoding")
  b=row["content"].encode()if row["encoding"]=="utf-8"else base64.b64decode(row["content"],validate=True)
  need(pin(b)==ident(row)and key==row["sha256"],"complete object");objects[key]=b
 need(len(objects)==ix["object_count"]==315 and len(B["files"])==559,"complete fixed population")
 for path,row in B["files"].items():
  need(path==row["path"]and Path(path).is_absolute(),"historical path")
  need(pin(objects[row["object_sha256"]])==ident(row),"original mapping")
 def record(row):
  need(row["path"]in B["files"],"archived record")
  b=objects[B["files"][row["path"]]["object_sha256"]];need(pin(b)==ident(row),"record pin");return b
 H=parse(record(ix["source_handoff"]));R=parse(record(H["report"]));I=parse(record(H["source_index"]))
 need(H["status"]==R["status"]==I["status"]=="PASS_HIGH196_COMPLETE_SOURCE_ONLY","SOURCE terminal")
 need(R["counts"]==contract["source_counts"]and R["delta"]==contract["source_delta"],"source counts")
 need(R["all64_original14_passed"]and R["all_functions_and64_native_ssa_passed"]and R["all_declarations_unique"],"recorded original gates")
 need(R["complete82_forward_inverse"]and R["complete28_forward_inverse"]and R["other24_clients_unchanged"]and not R["all28_clients_unchanged"],"recorded110 scope")
 need((R["bounded_layout_model_controls"],R["bounded_outer_model_controls"],R["original196_case_count"],R["original196_backward_count"])==(1755,6613,196,588),"original model populations")
 for key in("bounded_layout_model","bounded_outer_model"):
  row=H[key];z=zlib.decompressobj();raw=z.decompress(record(row["file"]),row["decoded"]["bytes"]+1)+z.flush()
  need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(raw)==ident(row["decoded"]),"complete model proof")
 AH=parse(record(ix["actual_handoff"]));AR=parse(record(AH["report"]));rc=parse(record(AH["actual_receipt"]));ai=parse(record(AH["artifacts"]))
 need(AH["status"]==AR["status"]=="PASS_ACTUAL_HIGH196_COMPLETE_SOURCE_ONLY","actual terminal")
 for row in ai["files"].values():record(row)
 for key in("request","launch","observed_cgroup","unit_before","unit_after","stdout","stderr"):record(rc[key])
 ob=parse(record(rc["observed_cgroup"]))
 need(rc["exit_code"]==0 and rc["output_complete"]and not rc["supervisor_timeout"]and rc["error"]is None,"original complete exit")
 need(rc["timeout_seconds"]==ob["runtime_max_seconds"]==180 and rc["memory_max_bytes"]==int(ob["memory_max"])==2147483648,"observed limits")
 need(ob["actual_command"]==rc["command"]and pin(record(rc["request"]))==ident(ob["request"]),"actual command/request")
 need(rc["stdout"]["bytes"]==401 and rc["stderr"]["bytes"]==0,"complete streams")
 need(H["actual_cold"]is None and H["actual_native"]is None and H["high196_qualification"]is None,"qualification boundary")
 out.mkdir(parents=True)
 if a.restore:
  for key,b in objects.items():write(out/"objects"/key,b)
  write(out/"ORIGINAL_PATH_MAP.json",enc({p:dict(path=str(out/"objects"/r["object_sha256"]),**ident(r))for p,r in B["files"].items()}))
 report=dict(status="PASS_FROZEN_HIGH196_RECORDS_ONLY",files=len(B["files"]),objects=len(objects),transport_parts=len(ix["parts"]),archive=ident(ix["archive"]),decoded=ix["decoded"],source_counts=R["counts"],source_delta=R["delta"],source_actual=AH["actual_receipt"],model_counts=[1755,6613],original_cases=196,original_backwards=588,original_limits=I["limits"],recorded_source_status=R["status"],recorded_elapsed_seconds=rc["elapsed_seconds"],source_or_native_reexecuted=False,models_reexecuted=False,large_source_inverse_embedded=False,external_large_source_inverse=H["full_source_inverse"],recorded_whole110_validation=ix["all110_source_inverse_validated"],native_qualification=None,restored_content_objects=bool(a.restore))
 rp=write(out/"REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],report=rp,files=report["files"],objects=report["objects"]),sort_keys=True),flush=True)
 return 0
if __name__=="__main__":raise SystemExit(main())
