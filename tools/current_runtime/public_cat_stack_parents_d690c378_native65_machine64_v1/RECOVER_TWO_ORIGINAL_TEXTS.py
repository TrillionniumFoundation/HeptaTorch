#!/usr/bin/env python3
"""Read two original text members from fixed immutable Git transport after temp reset; no native execution."""
from pathlib import Path
import base64,hashlib,json,os,resource,signal,stat,struct,time,zlib
R=Path(__file__).resolve().parent
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def raw(p):
 need(not any(x.is_symlink() for x in (p,*p.parents)),"regular input path")
 with p.open("rb") as f:
  s=os.fstat(f.fileno());need(stat.S_ISREG(s.st_mode),"regular file");b=f.read();t=os.fstat(f.fileno())
 fields=lambda v:tuple(getattr(v,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns"))
 need(fields(s)==fields(t)==fields(p.lstat()) and len(b)==s.st_size,"whole unchanged input EOF")
 return b
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:need(f.write(b)==len(b),"whole create-only")
 need(raw(p)==b,"whole output inverse")
 return pin(b)
def main():
 need(resource.getrlimit(resource.RLIMIT_CPU)==(60,60) and resource.getrlimit(resource.RLIMIT_AS)==(536870912,536870912) and os.getpriority(os.PRIO_PROCESS,0)==19,"original 60/90/512MiB/nice19")
 signal.alarm(90);start=time.monotonic();cpu=time.process_time()
 tb=raw(R/"custody-metadata-v2/TRANSPORT.json");need(pin(tb)["sha256"]=="4a4893afa0906bbe8cd9161535662b4c9c046d78c04c00326ae7280f8f971468","whole fixed transport")
 t=json.loads(tb);mb=raw(R/"custody-metadata-v2/MANIFEST.json");need(pin(mb)["sha256"]=="c7f74f824bdb4a47ac692e3668b23055044bc97c2bcf37492252ce2cd05dde6f","whole fixed manifest");m=json.loads(mb)
 need(len(t["parts"])==123 and t["members"]==381 and len(m["files"])==379,"complete fixed populations")
 chunks={}
 for i in (3,122):
  w=t["parts"][i];b=raw(R/"recovery-inputs-v1"/w["name"]);need(pin(b)=={**w["encoded"],"git_blob_sha":w["encoded_git_blob_sha"]},"whole immutable encoded part")
  j=json.loads(b);need(j["index"]==i and j["offset"]==i*196608 and j["decoded"]==w["decoded"],"part role")
  dec=base64.b64decode(j["base64"],validate=True);need(base64.b64encode(dec).decode()==j["base64"] and pin(dec)==w["decoded"],"canonical complete part inverse");chunks[i]=dec
 last=chunks[122];footer=struct.unpack_from("<IHHHHIIH",last,len(last)-22);need(footer==(101010256,0,0,381,381,39316,24014765,0),"whole last-part directory EOF")
 c=24014765-122*196608;central={}
 for _ in range(381):
  h=struct.unpack_from("<IHHHHHHIIIHHHHHII",last,c);need(h[0]==0x02014b50 and h[3]==0 and h[4]==8 and h[11:15]==(0,0,0,0),"ordinary exact central header")
  n=last[c+46:c+46+h[10]].decode("utf-8");need(n not in central,"unique complete central name");central[n]=h;c+=46+h[10]
 need(c==len(last)-22,"entire central directory")
 out=R/"recovered-original-texts-v1";out.mkdir(exist_ok=False);rows=[];mf={x["name"]:x for x in m["files"]}
 for n in ("actual/native-d690c378/PRE_BUILD_INPUT_BINDING.json","actual/native-d690c378/builder.stdout"):
  h=central[n];w=mf[n];off=h[16];need(off//196608==3,"fixed part3 role");local=off-3*196608;b=chunks[3];q=struct.unpack_from("<IHHHHHIIIHH",b,local);nb=n.encode()
  need(q[:6]==(0x04034b50,20,0,8,0,33) and q[6:9]==(h[7],h[8],h[9]) and q[9:]==(len(nb),0) and b[local+30:local+30+len(nb)]==nb,"whole local/central relation")
  begin=local+30+len(nb);end=begin+h[8];need(end<=len(b),"whole compressed member contained")
  d=zlib.decompressobj(-15);body=d.decompress(b[begin:end],w["bytes"]+1)
  need(d.eof and not d.unused_data and not d.unconsumed_tail and zlib.crc32(body)==h[7] and len(body)==h[9] and pin(body)=={k:w[k] for k in ("bytes","sha256","git_blob_sha")},"complete original member CRC/SHA/Git/EOF")
  body.decode("utf-8");p=out/Path(n).name;save(p,body);s=p.stat()
  rows.append({"original_member":w,"new_path":str(p),"new_content":pin(body),"new_physical_fields":[s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_gid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns],"historical_physical_identity_inherited":False})
 report={"schema":"heptatorch.d690.selective-immutable-original-text-recovery.v1","status":"PASS_TWO_COMPLETE_ORIGINAL_TEXTS_AFTER_TEMP_RESET","original_complete_archive":t["archive"],"whole_original_manifest":pin(mb),"whole_original_transport":pin(tb),"complete_central_entries":381,"actual_parts_read":[3,122],"files":rows,"whole_archive_rehashed_this_execution":False,"earlier_complete_inverse_preserved":pin(raw(R/"independent-inverse-v1/REPORT.json")),"native_or_model_or_archived_controller_executed":False,"CPU_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-start,"original_limits":{"CPU_seconds":60,"wall_seconds":90,"AS_bytes":536870912,"nice":19}}
 need(report["CPU_seconds"]<=60 and report["wall_seconds"]<=90,"actual budget");b=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode();p=save(out/"REPORT.json",b);signal.alarm(0);print(json.dumps({"status":report["status"],"report":p,"CPU_seconds":report["CPU_seconds"],"wall_seconds":report["wall_seconds"]},sort_keys=True))
if __name__=="__main__":main()
