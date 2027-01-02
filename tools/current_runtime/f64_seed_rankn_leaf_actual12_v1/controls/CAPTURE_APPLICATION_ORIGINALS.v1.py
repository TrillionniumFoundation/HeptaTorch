#!/usr/bin/env python3
"""Capture an already-completed lawful seed12 execution without replay."""
import argparse,base64,hashlib,json,os,pathlib,resource,signal,stat,time,zipfile

def pin(b):
 return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def physical(p):
 s=p.lstat()
 assert stat.S_ISREG(s.st_mode) and s.st_nlink==1, str(p)
 return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def get(p):
 a=physical(p);b=p.read_bytes();assert physical(p)==a and len(b)==a[4]
 return b,a
def files(root):
 out=[]
 for d,ds,fs in os.walk(root,followlinks=False):
  ds.sort();fs.sort()
  for n in ds: assert stat.S_ISDIR((pathlib.Path(d)/n).lstat().st_mode)
  for n in fs:
   p=pathlib.Path(d)/n;physical(p);out.append(p)
 return sorted(out,key=lambda x:str(x.relative_to(root)))
def write(p,b):
 with p.open("xb") as f: assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--request",required=True);ap.add_argument("--request-sha256",required=True);a=ap.parse_args()
 started=time.monotonic();cpu=time.process_time();resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(90)
 rp=pathlib.Path(a.request);rb,rphys=get(rp);assert pin(rb)["sha256"]==a.request_sha256;r=json.loads(rb)
 assert r["schema"]=="heptatorch.f64-seed12.actual-custody-request.v1"
 roots={k:pathlib.Path(v)for k,v in r["roots"].items()};assert set(roots)=={"actual","prepared"}
 for p in roots.values(): assert p.is_absolute() and p.is_dir() and not p.is_symlink()
 for x in r["required"]:
  b,_=get(roots[x["root"]]/x["relative"]);assert pin(b)==x["pin"],x
 report=json.loads((roots["actual"]/"result/REPORT.json").read_bytes());terminal=json.loads((roots["actual"]/"process/TERMINAL.json").read_bytes())
 assert report["status"]=="PASS_COMPLETE_NATIVE_LEAF_SEED12" and report["completed_cases"]==report["passed_cases"]==12
 assert report["completed_stages"]==48 and report["actual_backward"]==24 and report["actual_public53"]==48 and report["differences"]==0
 assert terminal["exit_code"]==0 and terminal["stdout_EOF"] and terminal["stderr_EOF"] and terminal["cleanup_complete"] and terminal["child_reaped"]
 snapshots={k:files(p)for k,p in roots.items()};assert len(snapshots["actual"])==91
 rows=[];total=0
 for k,items in sorted(snapshots.items()):
  for p in items:
   b,ph=get(p);assert len(b)<=33554432;total+=len(b);assert total<=134217728
   rows.append({"path":k+"/"+p.relative_to(roots[k]).as_posix(),"original_path":str(p),"content":pin(b),"physical":ph})
 assert len(rows)<=2048
 out=pathlib.Path(r["output"]);out.mkdir(parents=True,exist_ok=False)
 manifest={"schema":"heptatorch.f64-seed12.complete-original-census.v1","file_count":len(rows),"total_original_bytes":total,"roots":r["roots"],"files":rows,"physical_identity_scope":"Original capture identity only; a later restoration must bind new physical entities.","original_job":"1a2d5c9c439-2493-10f5","new_native_or_Torch_execution":False}
 mb=(json.dumps(manifest,sort_keys=True,indent=2)+"\n").encode();write(out/"ORIGINALS.json",mb)
 zp=out/"COMPLETE_ORIGINALS.zip"
 with zipfile.ZipFile(zp,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=9,allowZip64=False)as z:
  for row in rows:
   p=pathlib.Path(row["original_path"]);b,ph=get(p);assert pin(b)==row["content"] and ph==row["physical"]
   zi=zipfile.ZipInfo(row["path"],(1980,1,1,0,0,0));zi.create_system=3;zi.external_attr=(stat.S_IFREG|stat.S_IMODE(ph[2]))<<16;zi.compress_type=zipfile.ZIP_DEFLATED;z.writestr(zi,b,compresslevel=9)
  zi=zipfile.ZipInfo("ORIGINALS.json",(1980,1,1,0,0,0));zi.create_system=3;zi.external_attr=(stat.S_IFREG|0o644)<<16;zi.compress_type=zipfile.ZIP_DEFLATED;z.writestr(zi,mb,compresslevel=9)
 with zipfile.ZipFile(zp)as z:
  assert z.testzip()is None;assert z.namelist()==[x["path"]for x in rows]+["ORIGINALS.json"]
  assert z.read("ORIGINALS.json")==mb
  for x in rows: assert pin(z.read(x["path"]))==x["content"]
 zb,zphys=get(zp);assert len(zb)<=67108864
 carriers=out/"carriers";carriers.mkdir();cr=[]
 for off in range(0,len(zb),24576):
  part=zb[off:off+24576];payload={"schema":"heptatorch.exact-zip-carrier.v1","index":len(cr),"offset":off,"decoded":pin(part),"base64":base64.b64encode(part).decode("ascii")}
  pb=(json.dumps(payload,sort_keys=True,separators=(",",":"))+"\n").encode();name="part-%03d.json"%len(cr);write(carriers/name,pb);cr.append({"path":"carriers/"+name,"content":pin(pb),"decoded":pin(part),"offset":off})
 reconstructed=bytearray()
 for x in cr:
  pb=(out/x["path"]).read_bytes();assert pin(pb)==x["content"];j=json.loads(pb);b=base64.b64decode(j["base64"],validate=True);assert pin(b)==x["decoded"] and j["offset"]==len(reconstructed);reconstructed.extend(b)
 assert bytes(reconstructed)==zb
 for k,root in roots.items(): assert files(root)==snapshots[k]
 for x in rows:
  b,ph=get(pathlib.Path(x["original_path"]));assert pin(b)==x["content"] and ph==x["physical"]
 assert get(rp)==(rb,rphys)
 idx={"schema":"heptatorch.f64-seed12.complete-custody-index.v1","original_job":"1a2d5c9c439-2493-10f5","status":"PASS_COMPLETE_ARCHIVE_AND_WHOLE_ORIGINAL_READBACK","request":pin(rb),"originals":pin(mb),"original_file_count":len(rows),"archive_member_count":len(rows)+1,"total_original_bytes":total,"archive":pin(zb),"carriers":cr,"report":pin((roots["actual"]/"result/REPORT.json").read_bytes()),"terminal":pin((roots["actual"]/"process/TERMINAL.json").read_bytes()),"full_original_inputs_after_equal":True,"whole_ZIP_CRC_and_member_readback":True,"all_carriers_reassembled_equal":True,"frames":report["frames"],"cases":12,"stages":48,"backward":24,"public53":48,"numeric_differences":0,"native_replayed":False,"Torch_replayed":False}
 ib=(json.dumps(idx,sort_keys=True,indent=2)+"\n").encode();write(out/"INDEX.json",ib)
 c=time.process_time()-cpu;w=time.monotonic()-started;assert c<=60 and w<=90
 summary={"schema":"heptatorch.f64-seed12.custody-execution.v1","status":"PASS","output":str(out),"index":pin(ib),"originals":pin(mb),"file_count":len(rows),"archive_member_count":len(rows)+1,"archive":pin(zb),"carrier_count":len(cr),"total_original_bytes":total,"CPU_seconds":c,"wall_seconds":w,"limits":{"CPU":60,"alarm":90,"address_space":536870912},"new_application":False}
 sb=(json.dumps(summary,sort_keys=True,indent=2)+"\n").encode();write(out/"REPORT.json",sb);print(sb.decode(),end="")
if __name__=="__main__": main()
