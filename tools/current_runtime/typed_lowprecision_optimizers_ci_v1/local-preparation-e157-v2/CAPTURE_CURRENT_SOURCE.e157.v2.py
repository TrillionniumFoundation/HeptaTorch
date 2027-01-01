#!/usr/bin/env python3
"""Capture declared source bytes for the next independent full65 CI."""
import argparse,base64,io,json,os,resource,signal,stat,time,types,zipfile
from pathlib import Path
HELPER=Path(__file__).with_name("RESTORE_CURRENT_SOURCE.py")
h=types.ModuleType("_typed_source_helpers");h.__file__=str(HELPER)
exec(compile(HELPER.read_bytes(),str(HELPER),"exec",dont_inherit=True,optimize=0),h.__dict__)
pin,whole,create,parse,enc,need=h.pin,h.whole,h.create,h.parse,h.enc,h.need
SOURCE={"bytes":16107085,"sha256":"e157e6931a62bd284e3902aa0fb024cc03f646a029c8f77367382f8f442c1719"}
PROFILE={"bytes":38681,"sha256":"7cfec40d8195a44bb20b4e6ce79153356b0dfc19cbc7ca2415f43fd4e1973ae8"}
ENTRY={"bytes":11421,"sha256":"63cd81bd40c44fb05d85e4c8957b1ef59f4f660e3334dc606892ccf5a2006bda"}
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--source",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 need(resource.getrlimit(resource.RLIMIT_CPU)==(60,60) and resource.getrlimit(resource.RLIMIT_AS)==(536870912,536870912) and os.getpriority(os.PRIO_PROCESS,0)==19,"fixed source capture budget")
 signal.signal(signal.SIGALRM,lambda *_:(_ for _ in ()).throw(TimeoutError("source capture90wall")));signal.alarm(90)
 start=time.monotonic();cpu=time.process_time();out=h.clean(a.output);out.mkdir(parents=True,exist_ok=False);src=h.clean(a.source)
 er,ep=whole(src/"ENTRY.py",ENTRY);pr,pp=whole(src/"package/PROFILE.json",PROFILE)
 e=types.ModuleType("_fixed_typed_entry");e.__file__=str(src/"ENTRY.py");exec(compile(er,e.__file__,"exec",dont_inherit=True,optimize=0),e.__dict__)
 c=e.load(src/"package");need(e.EXPECTED_PROFILE==PROFILE and c["profile"]["source_counts"]=={"functions":4634,"blocks":45030,"instructions":213070,"units_planned":64},"exact final source population")
 need(c["profile"]["expected_native_sha256"] is None and c["profile"]["runtime_qualified"] is False,"no native qualification")
 names={"package/"+n:src/"package"/n for n in c["rows"]};names["package/PROFILE.json"]=src/"package/PROFILE.json";names["ENTRY.py"]=src/"ENTRY.py"
 need(len(names)==114,"all113 package inputs and ENTRY")
 rows=[];input_rows=[];buf=io.BytesIO()
 with zipfile.ZipFile(buf,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for n,p in sorted(names.items()):
   raw,row=whole(p);input_rows.append(row)
   if n=="package/source82/tools/current_runtime/source/runtime.hepta":need({k:pin(raw)[k] for k in ("bytes","sha256")}==SOURCE,"exact runtime")
   info=zipfile.ZipInfo(n,date_time=(1980,1,1,0,0,0));info.create_system=3;info.external_attr=(stat.S_IFREG|0o644)<<16;info.compress_type=zipfile.ZIP_DEFLATED
   z.writestr(info,raw);rows.append({"path":n,**pin(raw)})
 archive=buf.getvalue();parts=[]
 for n,offset in enumerate(range(0,len(archive),393216)):
  block=archive[offset:offset+393216];name="PART_"+str(n).zfill(3)+".base64";raw=base64.b64encode(block)+b"\n"
  create(out/"source-capsule"/name,raw);parts.append({"path":name,**pin(raw),"decoded":pin(block)})
 with zipfile.ZipFile(io.BytesIO(archive)) as z:
  need(z.namelist()==[r["path"] for r in rows],"whole archive ordered membership")
  for r in rows:need(pin(z.read(r["path"]))=={k:r[k] for k in ("bytes","sha256","git_blob_sha")},"whole archive member inverse")
 index={"schema":"heptatorch.typed-lowprecision.standalone113.capsule.v1","package_files":113,"entry_files":1,"files":rows,"archive":pin(archive),"parts":parts,"decoded_bytes":sum(r["bytes"] for r in rows),"source":SOURCE,"profile":PROFILE,"entry":ENTRY,"all_source_bytes_unchanged":True}
 create(out/"frozen/SOURCE_CAPSULE_INDEX.json",enc(index));create(out/"frozen/ENTRY.py",er);create(out/"frozen/PROFILE.json",pr)
 helper,helper_row=whole(HELPER);create(out/"frozen/RESTORE_CURRENT_SOURCE.py",helper)
 manifest=parse(c["data"][c["profile"]["source_manifest"]]);m=c["builder"];census=[];imports=0
 for unit in manifest["units"]:
  raw,row=whole(src/"package/source82/tools/current_runtime/source"/unit["path"])
  parsed=m.parse_source(raw,unit=True)
  n=sum(target.decode() in parsed["imports"] for body in parsed["definitions"].values() for target in m.CALL.findall(body))
  need(n==sum(target.decode() in parsed["imports"] for target in m.CALL.findall(raw)),"whole source import census")
  census.append({"name":unit["name"],"source":pin(raw),"counts":{k:parsed[k] for k in ("functions","blocks","instructions")},"imported_call_occurrences":n});imports+=n
 need(len(census)==64,"all64 original source parser units")
 create(out/"COMPLETE_SOURCE_IMPORT_CENSUS.json",enc({"source":SOURCE,"profile":PROFILE,"units":census,"imported_calls":imports,"native_executed":False}))
 e.recheck(c)
 for r in input_rows:
  _,now=whole(Path(r["path"]),r);need(now==r,"complete final actual source identity")
 _,helper_after=whole(HELPER,helper_row);need(helper_after==helper_row,"same restorer helper")
 used=time.process_time()-cpu;elapsed=time.monotonic()-start;need(used<=60 and elapsed<=90,"fixed complete preparation budget")
 report={"schema":"heptatorch.typed-lowprecision.capsule.capture.v1","status":"PASS_COMPLETE114_BYTE_CAPSULE_AND_WHOLE64_IMPORT_CENSUS","source":SOURCE,"profile":PROFILE,"entry":ENTRY,"source_counts":c["profile"]["source_counts"],"original14_limits":c["profile"]["original14_limits"],"inputs":input_rows,"helper":helper_row,"archive":pin(archive),"parts":len(parts),"files":114,"decoded_bytes":index["decoded_bytes"],"imported_calls":imports,"all_final_source_inputs_unchanged":True,"CPU_seconds":used,"wall_seconds":elapsed,"native_or_VM_or_model_executed":False}
 create(out/"REPORT.json",enc(report));signal.alarm(0);print(json.dumps({"status":report["status"],"parts":len(parts),"files":114,"imported_calls":imports,"report":pin(enc(report))},sort_keys=True),flush=True)
 return 0
if __name__=="__main__":raise SystemExit(main())
