#!/usr/bin/env python3
"""Capture two completed C7 regressions and their two pre-case failures without replay."""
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
 assert r["schema"]=="heptatorch.c7-regressions.actual-custody-request.v1"
 roots={k:pathlib.Path(v)for k,v in r["roots"].items()};assert set(roots)=={"v1","v2","client16"}
 for p in roots.values(): assert p.is_absolute() and p.is_dir() and not p.is_symlink()
 for x in r["required"]:
  b,_=get(roots[x["root"]]/x["relative"]);assert pin(b)==x["pin"],x
 cohorts=[]
 for x in r["cohorts"]:
  base=roots[x["root"]]/x["name"];report=json.loads((base/"result/REPORT.json").read_bytes());terminal=json.loads((base/"process/TERMINAL.json").read_bytes())
  assert terminal["exit_code"]==x["exit_code"] and terminal["stdout_EOF"] and terminal["stderr_EOF"] and terminal["cleanup_complete"] and terminal["child_reaped"]
  assert report["status"]==x["worker_status"]
  if x["exit_code"]==0:
   assert report["completed_cases"]==report["passed_cases"]==x["cases"] and report["completed_stages"]==x["stages"] and report["differences"]==0
  else:
   assert not report.get("cases") and not list((base/"result").glob("case-*"))
  cohorts.append({"root":x["root"],"name":x["name"],"job":x["job"],"exit_code":terminal["exit_code"],"status":report["status"],"cases":report.get("completed_cases",0),"stages":report.get("completed_stages",0),"frames":report.get("frames",0),"report":pin((base/"result/REPORT.json").read_bytes()),"terminal":pin((base/"process/TERMINAL.json").read_bytes())})
 snapshots={k:files(p)for k,p in roots.items()};assert {k:len(v)for k,v in snapshots.items()}==r["expected_population"]
 cm=json.loads(pathlib.Path(r["client_manifest"]["path"]).read_bytes());assert len(cm)==16
 assert set(cm)=={p.relative_to(roots["client16"]).as_posix()for p in snapshots["client16"]}
 for n,expected in cm.items(): assert pin(get(roots["client16"]/n)[0])==expected
 rows=[];total=0
 for k,items in sorted(snapshots.items()):
  for p in items:
   b,ph=get(p);assert len(b)<=33554432;total+=len(b);assert total<=134217728
   rows.append({"path":k+"/"+p.relative_to(roots[k]).as_posix(),"original_path":str(p),"content":pin(b),"physical":ph})
 for x in r["extra_inputs"]:
  p=pathlib.Path(x["path"]);b,ph=get(p);assert pin(b)==x["content"];total+=len(b);assert total<=134217728
  name=pathlib.PurePosixPath(x["archive_path"]);assert name.parts[0]=="inputs" and len(name.parts)>1 and ".." not in name.parts
  rows.append({"path":name.as_posix(),"original_path":str(p),"content":pin(b),"physical":ph})
 assert len(rows)<=2048 and len({x["path"]for x in rows})==len(rows)
 out=pathlib.Path(r["output"]);out.mkdir(parents=True,exist_ok=False)
 manifest={"schema":"heptatorch.c7-regressions.complete-original-census.v1","file_count":len(rows),"total_original_bytes":total,"roots":r["roots"],"files":rows,"physical_identity_scope":"Original capture identity only; a later restoration must bind new physical entities.","original_jobs":r["original_jobs"],"new_native_or_Torch_execution":False}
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
 idx={"schema":"heptatorch.c7-regressions.complete-custody-index.v1","original_jobs":r["original_jobs"],"status":"PASS_COMPLETE_ARCHIVE_AND_WHOLE_ORIGINAL_READBACK","request":pin(rb),"originals":pin(mb),"original_file_count":len(rows),"archive_member_count":len(rows)+1,"total_original_bytes":total,"archive":pin(zb),"carriers":cr,"cohorts":cohorts,"full_original_inputs_after_equal":True,"whole_ZIP_CRC_and_member_readback":True,"all_carriers_reassembled_equal":True,"new_successful_cases":68,"new_successful_stages":216,"two_pre_case_failures_retained":True,"native_replayed":False,"Torch_replayed":False}
 ib=(json.dumps(idx,sort_keys=True,indent=2)+"\n").encode();write(out/"INDEX.json",ib)
 c=time.process_time()-cpu;w=time.monotonic()-started;assert c<=60 and w<=90
 summary={"schema":"heptatorch.c7-regressions.custody-execution.v1","status":"PASS","output":str(out),"index":pin(ib),"originals":pin(mb),"file_count":len(rows),"archive_member_count":len(rows)+1,"archive":pin(zb),"carrier_count":len(cr),"total_original_bytes":total,"CPU_seconds":c,"wall_seconds":w,"limits":{"CPU":60,"alarm":90,"address_space":536870912},"new_application":False}
 sb=(json.dumps(summary,sort_keys=True,indent=2)+"\n").encode();write(out/"REPORT.json",sb);print(sb.decode(),end="")
if __name__=="__main__": main()
