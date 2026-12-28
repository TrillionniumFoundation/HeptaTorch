"""Losslessly archive and verify the 190 fixed original Owner45 records.
This program performs byte transport only. It does not import or run any model,
SOURCE controller, compiler, native process, or Torch.
"""
import argparse,base64,hashlib,io,json,lzma,os,pathlib,stat,sys,tarfile,time,traceback,zlib
P=pathlib.Path
INPUT_PIN={"bytes":66945,"sha256":"ef34469e4cc61137d4dacaf0a3c253d1b5e1f95218802e19ad13a5b61c64951e"}
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def ident(row):return {k:row[k]for k in("bytes","sha256")}
def unique(rows):
 out={}
 for k,v in rows:need(k not in out,"duplicate JSON key");out[k]=v
 return out
def parse(raw):return json.loads(raw,object_pairs_hook=unique)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def rel(name):
 p=P(name);need(type(name)is str and name and str(p)==name and not p.is_absolute()and ".."not in p.parts and "\\"not in name,"ordinary relative member")
 return p
def read(path,expected=None):
 p=P(path);need(p.is_absolute()and not any(q.is_symlink()for q in(p,*p.parents)),"absolute nonsymbolic input")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link input");raw=f.read();b=os.fstat(f.fileno())
 c=p.lstat();need(all(getattr(a,k)==getattr(b,k)==getattr(c,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable complete original read")
 if expected is not None:need(pin(raw)==ident(expected),"whole input pin "+str(p))
 return raw
def write(path,raw):
 need(type(raw)is bytes,"literal bytes output");need(not any(p.is_symlink()for p in(path,*path.parents)),"ordinary output")
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 need(read(path)==raw,"complete output readback");return dict(path=str(path),**pin(raw))
def decoded_pin(raw,expected):
 d=zlib.decompressobj();h=hashlib.sha256();size=0
 for start in range(0,len(raw),65536):
  pending=raw[start:start+65536]
  while pending:
   b=d.decompress(pending,1048576);pending=d.unconsumed_tail
   h.update(b);size+=len(b);need(size<=expected["bytes"],"decoded original extent")
 b=d.flush();h.update(b);size+=len(b)
 need(d.eof and not d.unused_data and not d.unconsumed_tail,"single complete original zlib stream")
 got=dict(bytes=size,sha256=h.hexdigest());need(got==ident(expected),"complete decoded original identity");return got
def check_config(raw):
 need(pin(raw)==INPUT_PIN,"complete frozen archive input map");Q=parse(raw)
 need(Q["schema"]=="r47.owner196.parallel45-v3.complete-original-records-archive-inputs.v1","archive schema")
 need(Q["file_count"]==len(Q["files"])==190 and Q["decoded_files_count"]==len(Q["decoded_zlib_originals"])==43,"complete original populations")
 need(sum(r["bytes"]for r in Q["files"].values())==Q["total_original_bytes"]==31268808,"complete literal byte total")
 need(sum(r["bytes"]for r in Q["decoded_zlib_originals"].values())==Q["decoded_bytes"]==671676225,"complete decoded byte total")
 for name in Q["files"]:rel(name)
 need(set(Q["decoded_zlib_originals"])<=set(Q["files"]),"all decoded files present")
 need(all(Q[k]is False for k in("source_execution","model_reexecution","compiler_execution","native_execution")),"transport scope")
 return Q
def check_original_index(Q,originals):
 for group in("model","actual"):
  I=parse(originals[group+"/ALL_ARTIFACTS.json"])
  need(I["files_count"]==len(I["files"]),"complete original artifact index")
  for name,e in I["files"].items():need(Q["files"][group+"/"+name]==e,"all original index fields retained")
 need(parse(originals["model/REPORT.json"])["status"]=="PASS_HIGHCOMPLEX196_OWNER_SOURCE_MODEL_ONLY","original model status")
 need(parse(originals["actual/HANDOFF.json"])["status"]=="PASS_ACTUAL_HIGHCOMPLEX196_OWNER_SOURCE_MODEL_ONLY","original actual status")
 for ordinal in range(42):
  path="model/parallel-workers/"+str(ordinal).zfill(3)+"/"
  a=parse(originals[path+"ACTUAL.json"]);entry=Q["files"][path+"RESULT.json.zlib"]
  need(a["ordinal"]==ordinal and a["exit_code"]==0 and a["same_total_resource_scope"]is True,"all complete original workers")
  need(a["result"]["file"]==entry and a["result"]["decoded"]==Q["decoded_zlib_originals"][path+"RESULT.json.zlib"],"original worker result pins")
  need(a["initial_cgroup"]["path"]==a["final_cgroup"]["path"]and a["initial_cgroup"]["memory_max"]==a["final_cgroup"]["memory_max"]=="2147483648","one original worker resource scope")
 return dict(original_workers=42,model_artifact_files=172,actual_artifact_files=9)
def unpack(archive,Q):
 files={}
 with tarfile.open(fileobj=io.BytesIO(archive),mode="r:xz")as tf:
  members=tf.getmembers();need([m.name for m in members]==sorted(Q["files"]),"exact ordered archive members")
  for m in members:
   rel(m.name);need(m.isfile()and not m.issym()and not m.islnk()and m.mode==0o600 and m.uid==m.gid==m.mtime==0,"ordinary deterministic original member")
   need(m.size==Q["files"][m.name]["bytes"],"member exact extent");f=tf.extractfile(m);need(f is not None,"member body")
   with f:raw=f.read()
   need(pin(raw)==ident(Q["files"][m.name]),"literal original compressed or text member");files[m.name]=raw
 need(len(files)==190,"all complete originals")
 evidence=check_original_index(Q,files)
 decoded={name:decoded_pin(files[name],expected)for name,expected in Q["decoded_zlib_originals"].items()}
 return files,dict(**evidence,original_files=190,all_literal_originals_preserved=True,decoded_zlib_originals=decoded,complete_decoded_bytes=671676225)
def create(qpath,output):
 qraw=read(qpath,INPUT_PIN);Q=check_config(qraw);out=output.absolute()
 need(str(out)==Q["output_root"]and not out.exists(),"fresh exact archive output")
 need(all(out!=P(r["path"])and out not in P(r["path"]).parents and P(r["path"])not in out.parents for r in Q["files"].values()),"separate output")
 out.mkdir(parents=True);start=time.monotonic_ns();cpu=time.process_time_ns()
 R=dict(schema="r47.owner196.parallel45-v3.complete-originals-archive.report.v1",status="STARTING",input=INPUT_PIN,model_reexecuted=False,SOURCE_executed=False,compiler_executed=False,native_executed=False)
 try:
  originals={name:read(e["path"],e)for name,e in Q["files"].items()}
  check_original_index(Q,originals)
  target=out/"ORIGINALS.tar.xz"
  with target.open("xb")as f:
   with lzma.LZMAFile(f,"w",format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=6)as compressed:
    with tarfile.open(fileobj=compressed,mode="w|",format=tarfile.USTAR_FORMAT)as tf:
     for name in sorted(originals):
      info=tarfile.TarInfo(name);info.size=len(originals[name]);info.mode=0o600;info.mtime=0;info.uid=info.gid=0;info.uname=info.gname=""
      tf.addfile(info,io.BytesIO(originals[name]))
   f.flush();os.fsync(f.fileno())
  packed=read(target);restored,evidence=unpack(packed,Q)
  need(restored==originals,"complete190 archive byte-for-byte restore")
  for name,e in Q["files"].items():need(read(e["path"],e)==originals[name],"all originals unchanged after archive")
  write(out/"ARCHIVE_INPUTS.json",qraw);pieces=[];size=286720
  for offset in range(0,len(packed),size):
   raw=base64.b64encode(packed[offset:offset+size])+b"\n";name="parts/"+str(len(pieces)).zfill(4)+".b64";written=write(out/name,raw)
   pieces.append(dict(name=name,offset=offset,decoded_bytes=min(size,len(packed)-offset),transport=ident(written)))
  transport=dict(schema="r47.owner196.parallel45-v3.complete-originals-transport.v1",archive=pin(packed),input=INPUT_PIN,parts=pieces,parts_count=len(pieces),original_files=190,all_original_compressed_bytes_retained=True)
  tp=write(out/"TRANSPORT.json",enc(transport))
  R.update(status="PASS_COMPLETE190_ORIGINAL_RECORDS_ARCHIVE_ONLY",archive=dict(path=str(target),**pin(packed)),transport=tp,verification=evidence,all_originals_unchanged=True)
 except BaseException as e:R.update(status="FAIL_COMPLETE190_ORIGINAL_RECORDS_ARCHIVE_ONLY",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
 finally:
  R.update(elapsed_ns=time.monotonic_ns()-start,cpu_ns=time.process_time_ns()-cpu);rp=write(out/"REPORT.json",enc(R))
  hp=write(out/"HANDOFF.json",enc(dict(status=R["status"],report=rp,transport=R.get("transport"),source_qualification=None,native_qualification=None)))
  print(json.dumps(dict(status=R["status"],report=rp,handoff=hp),sort_keys=True),flush=True)
 return 0 if R["status"].startswith("PASS_")else 1
def verify(package,restore=None):
 package=package.absolute();Q=check_config(read(package/"ARCHIVE_INPUTS.json",INPUT_PIN));T=parse(read(package/"TRANSPORT.json"))
 need(T["schema"]=="r47.owner196.parallel45-v3.complete-originals-transport.v1"and T["input"]==INPUT_PIN and T["original_files"]==190 and T["all_original_compressed_bytes_retained"]is True,"transport contract")
 need(T["parts_count"]==len(T["parts"])and len(T["parts"])>0,"complete transport parts")
 segments=[];offset=0
 for ordinal,e in enumerate(T["parts"]):
  need(e["name"]=="parts/"+str(ordinal).zfill(4)+".b64"and e["offset"]==offset,"ordered contiguous transport")
  raw=read(package/rel(e["name"]),e["transport"]);need(raw.endswith(b"\n")and b"\n"not in raw[:-1]and b"\r"not in raw,"canonical base64 transport")
  b=base64.b64decode(raw[:-1],validate=True);need(base64.b64encode(b)+b"\n"==raw and len(b)==e["decoded_bytes"],"exact complete base64 part")
  segments.append(b);offset+=len(b)
 archive=b"".join(segments);need(pin(archive)==T["archive"],"complete archive identity")
 originals,evidence=unpack(archive,Q)
 if restore is not None:
  out=restore.absolute();need(not out.exists()and out!=package and package not in out.parents and out not in package.parents,"fresh separate restore");out.mkdir(parents=True)
  for name,raw in originals.items():write(out/rel(name),raw)
 return dict(status="PASS_COMPLETE190_ORIGINAL_RECORDS_RESTORE_ONLY",archive=T["archive"],verification=evidence,model_reexecuted=False,SOURCE_executed=False,native_executed=False)
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated interpreter")
 ap=argparse.ArgumentParser(description=__doc__);sp=ap.add_subparsers(dest="mode",required=True)
 a=sp.add_parser("create");a.add_argument("--inputs",required=True,type=P);a.add_argument("--output",required=True,type=P)
 a=sp.add_parser("verify");a.add_argument("--package",required=True,type=P);a.add_argument("--restore",type=P)
 args=ap.parse_args()
 if args.mode=="create":return create(args.inputs,args.output)
 result=verify(args.package,args.restore);print(json.dumps(result,sort_keys=True),flush=True);return 0
if __name__=="__main__":raise SystemExit(main())
