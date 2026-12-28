"""Lossless archive of fixed getw25 source/proofs and existing machine records; no execution of source or native."""
import argparse,base64,hashlib,json,lzma,os,resource,stat,sys,time,traceback,zlib
from pathlib import Path
WATCH={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(e):
 p=Path(e["path"]);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1;b=f.read();z=os.fstat(f.fileno())
 assert all(getattr(a,k)==getattr(z,k)==getattr(p.lstat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
 assert pin(b)=={k:e[k]for k in("bytes","sha256")};WATCH[str(p)]=e;return b

def need(v,m):
 if not v:raise ValueError(m)
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole output readback");return {"path":str(p),**pin(b)}
def unpack(raw,e):
 d=zlib.decompressobj();b=d.decompress(raw,e["decoded"]["bytes"]+1)
 need(d.eof and not d.unused_data and not d.unconsumed_tail and len(b)<=e["decoded"]["bytes"],"single bounded proof stream")
 b+=d.flush();need(pin(b)==ident(e["decoded"]),"whole decoded proof");return b
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--inputs",required=True);ap.add_argument("--output",required=True);a=ap.parse_args()
 started=time.monotonic();out=Path(a.output);need(out.is_absolute()and not any(p.is_symlink()for p in(out,*out.parents)),"ordinary output");out.mkdir(parents=True,exist_ok=False)
 R={"schema":"r47.getw25.offline-proof-archive-production.v1","status":"CHECKING_ORIGINALS","compiler_executed":False,"native_executed":False,"SOURCE_executed":False}
 R["observed_process"]={"pid":os.getpid(),"session":os.getsid(0),"rlimit_as":list(resource.getrlimit(resource.RLIMIT_AS)),"nice":os.getpriority(os.PRIO_PROCESS,0),"cwd":os.getcwd(),"env":dict(os.environ)}
 need(R["observed_process"]["rlimit_as"]==[2147483648,2147483648],"original archive AS cap")
 def audit(event,args):
  if event=="subprocess.Popen"or event in("os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise AssertionError("archive producer never executes programs or network")
 sys.addaudithook(audit)
 try:
  qraw=Path(a.inputs).read_bytes();q=json.loads(qraw);need(q["schema"]=="r47.getw25.offline-proof-archive-inputs.v1","inputs schema");need(q["output"]==str(out),"declared fresh output")
  need(q["budget"]=={"timeout_seconds":180,"address_space_limit_bytes":2147483648,"cgroup_limit_claimed":False},"fixed archive budget")
  Iraw=read(q["source_index"]);I=json.loads(Iraw);H=json.loads(read(q["component_handoff"]));Praw=read(q["parent_index"]);P=json.loads(Praw)
  need(H["source_index"]==q["source_index"]and H["full_source_inverse"]==q["full_inverse"],"exact actual component")
  invz=read(q["full_inverse"]["file"]);invraw=unpack(invz,q["full_inverse"]);inv=json.loads(invraw)
  need(inv["schema"]=="r47.getw25.capacity-component.complete110-inverse.v1"and inv["whole_forward_inverse"]is True,"exact complete110 inverse")
  need(inv["after_index_utf8"].encode()==Iraw and inv["before_index_utf8"].encode()==Praw and inv["after_index"]==I and inv["before_index"]==P,"both full index bytes")
  derived={};changed=[]
  for group,count in(("source82",82),("client14",14),("canonical_client14",14)):
   need(len(inv["groups"][group])==len(I[group])==len(P[group])==count and set(inv["groups"][group])==set(I[group])==set(P[group]),"exact role membership")
   for name,e in inv["groups"][group].items():
    before=e["before_utf8"].encode();after=e["after_utf8"].encode();need(pin(before)==ident(P[group][name])==ident(e["before"])and pin(after)==ident(I[group][name])==ident(e["after"]),"full source function/file inverse")
    path=I[group][name]["path"];need(path not in derived,"unique physical current110")
    derived[path]={"group":group,"name":name,"side":"after"}
    if before!=after:changed.append([group,name])
  need(len(derived)==110 and len(changed)==27 and all(g=="source82"for g,n in changed),"exact27 changes and83 unchanged")
  proof_specs={e["file"]["path"]:e for e in q["packed_proofs"]};need(len(proof_specs)==5,"five exact complete packed proofs")
  records={};payloads={}
  for e in q["physical_files"]:
   path=e["path"];need(path not in records,"unique physical archive path");raw=read(e)
   if path in derived:
    loc=derived[path];need(raw==inv["groups"][loc["group"]][loc["name"]]["after_utf8"].encode(),"each current110 physical file equals full inverse")
    records[path]={"pin":ident(e),"from_complete_inverse":loc};continue
   key=e["sha256"];records[path]={"pin":ident(e),"payload":key}
   if key in payloads:need(payloads[key]["pin"]==ident(e),"exact dedup pin");continue
   if path in proof_specs:
    decoded=unpack(raw,proof_specs[path]);need(zlib.compress(decoded,9)==raw,"exact original zlib9 bytes regeneratable")
    text=decoded.decode("utf-8");need(text.encode()==decoded,"strict decoded UTF8")
    payloads[key]={"pin":ident(e),"encoding":"exact-zlib9-of-utf8","whole_decoded_utf8":text,"decoded":pin(decoded),"original_zlib_runtime":zlib.ZLIB_RUNTIME_VERSION}
   else:
    try:
     text=raw.decode("utf-8");need(text.encode()==raw,"strict UTF8");payloads[key]={"pin":ident(e),"encoding":"utf8","whole_utf8":text}
    except UnicodeDecodeError:payloads[key]={"pin":ident(e),"encoding":"base64","data_base64":base64.b64encode(raw).decode("ascii")}
  need(set(derived)<=set(records),"all110 current originals represented")
  prefix=json.loads(read(q["prefix_report"]));need(set(prefix["watched_inputs"])<=set(records),"whole original150 direct prefix inputs retained")
  need(len(prefix["watched_inputs"])==150 and all(ident(e)==records[p]["pin"]for p,e in prefix["watched_inputs"].items()),"exact150 scope")
  archive={"schema":"r47.getw25.complete110-proof-byte-archive.v1","physical_records":records,"payloads":payloads,"source_index":q["source_index"],"parent_index":q["parent_index"],"component_handoff":q["component_handoff"],"full_inverse":q["full_inverse"],"complete_abi":q["complete_abi"],"packed_proofs":q["packed_proofs"],"machine_record":q["machine_record"],"machine_handoff":q["machine_handoff"],"structure_handoff":q["structure_handoff"],"original_cold_request":q["original_cold_request"],"prefix_report":q["prefix_report"],"input_manifest":{"path":a.inputs,**pin(qraw)},"source_native_qualification_inherited":False,"scope":"complete current110 bytes derived from full literal inverse, all150 actual readonly prefix inputs, all64 existing machine record metadata; ELF/native/link payload files remain at original pinned paths"}
  raw=enc(archive);xz=lzma.compress(raw,format=lzma.FORMAT_XZ,preset=8)
  dz=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=1073741824);again=dz.decompress(xz,max_length=len(raw)+1)
  need(again==raw and dz.eof and not dz.unused_data,"exact single XZ archive roundtrip")
  xze=write(out/"ORIGINALS.json.xz",xz);b64=base64.b64encode(xz).decode("ascii");parts=[]
  for i,start in enumerate(range(0,len(b64),q["part_characters"])):
   rel="parts/"+str(i).zfill(3)+".xz.b64";part=(b64[start:start+q["part_characters"]]+"\n").encode("ascii");p=write(out/rel,part);parts.append({"file":rel,**ident(p)})
  joined="".join((out/e["file"]).read_text().removesuffix("\n")for e in parts)
  need(joined==b64 and base64.b64decode(joined,validate=True)==xz,"all transport parts exact")
  for e in q["physical_files"]:read(e)
  index={"schema":"r47.getw25.offline-proof-transport-index.v1","archive":{"codec":"xz","compressed":ident(xze),"decoded":pin(raw)},"parts":parts,"parts_count":len(parts),"physical_files":records,"physical_files_count":len(records),"derived_current_files":110,"whole_source_inverse":q["full_inverse"],"packed_proofs":q["packed_proofs"],"source_index":q["source_index"],"parent_index":q["parent_index"],"machine_record":q["machine_record"],"compiler_executed":False,"native_executed":False,"full_SOURCE_qualification":False}
  ip=write(out/"INDEX.json",enc(index))
  R.update(status="PASS_COMPLETE_GETW25_LOSSLESS_PROOF_ARCHIVE",index=ip,archive=xze,decoded_archive=pin(raw),transport_parts=len(parts),physical_files=len(records),total_physical_bytes=sum(e["pin"]["bytes"]for e in records.values()),unique_payloads=len(payloads),current_files=110,full_parent_files=110,exact_changed_files=27,unchanged_files=83,original_zlib9_streams_reconstructed_byte_exact=True)
 except BaseException as e:R.update(status="FAIL_COMPLETE_GETW25_LOSSLESS_PROOF_ARCHIVE",error={"type":type(e).__name__,"text":str(e),"traceback":traceback.format_exc()})
 R.update(elapsed_seconds=time.monotonic()-started,input={"path":a.inputs,**pin(Path(a.inputs).read_bytes())},watched_count=len(WATCH))
 rp=write(out/"REPORT.json",enc(R));hp=write(out/"HANDOFF.json",enc({"schema":"r47.getw25.offline-proof-archive-handoff.v1","status":R["status"],"report":rp,"index":R.get("index"),"archive":R.get("archive"),"decoded_archive":R.get("decoded_archive"),"compiler_executed":False,"native_executed":False,"full_SOURCE_qualification":False}))
 print(json.dumps({"status":R["status"],"report":rp,"handoff":hp,"error":R.get("error")},sort_keys=True),flush=True)
 return 0 if R["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
