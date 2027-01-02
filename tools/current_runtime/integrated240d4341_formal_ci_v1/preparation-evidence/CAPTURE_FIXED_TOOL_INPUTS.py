#!/usr/bin/env python3
"""Read five exact fixed tools/header sources into a new lossless custody capsule."""
import argparse,base64,io,json,os,resource,signal,stat,time,types,zipfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
HELPER=HERE/"RESTORE_CURRENT_SOURCE.py"
EXPECTED_HELPER={"bytes":6033,"sha256":"f12b88134af8deb1bac7aed4f805e8a5b127b3468d8c28ab881f1c2a7462f323"}
h=types.ModuleType("_five_tool_capture");h.__file__=str(HELPER)
import hashlib
hb=HELPER.read_bytes()
assert len(hb)==EXPECTED_HELPER["bytes"]and hashlib.sha256(hb).hexdigest()==EXPECTED_HELPER["sha256"]
exec(compile(hb,str(HELPER),"exec",dont_inherit=True,optimize=0),h.__dict__)
need,pin,whole,create,enc=h.need,h.pin,h.whole,h.create,h.enc
B=Path("/workspace/library-files/heptatorch-execution-cp175")
O=Path("/workspace/scratch/d5c0a953b5f8/heptatorch-local-cp175/original-artifact-18382311829")
FIXED=[
 {"path":str(B/"owner/optimizer-scheduler-v1/compact-native-v3/toolchain/stack-module-compiler"),"role":"input/toolchain/stack-module-compiler","mode":493,"bytes":704512,"sha256":"4472d348bd698a5c5a498344f00c371fb8e886b14a99876fbd9aac43fa94d337","git_blob_sha":"9018d4641c1ce2ab242b47e846ab939b69934582"},
 {"path":str(B/"owner/optimizer-scheduler-v1/compact-native-v3/toolchain/stack-linker-session"),"role":"input/toolchain/stack-linker-session","mode":493,"bytes":450560,"sha256":"9bfa0583f822697d54669542fbf3dd0f31893bee145384947a538114b4534322","git_blob_sha":"095d52b15d90c8e37e2d0c2f5f02085bec90f8bb"},
 {"path":str(O/"toolchain/build/sources/parent-linker.hepta"),"role":"toolchain/build/sources/parent-linker.hepta","mode":420,"bytes":307129,"sha256":"cf0678cdd1799aeb9d4cbd79814b654dc77b911228ce119067df33c698e2870c","git_blob_sha":"bcd4670df2d8f0ba82e4b60140349fb5f3fade51"},
 {"path":str(O/"toolchain/build/sources/candidate-linker.hepta"),"role":"toolchain/build/sources/candidate-linker.hepta","mode":420,"bytes":309879,"sha256":"0e90decbccf6cdb4497b585a2aa465e93cc6a94cf4a8d21219d5c5d2ce583cf0","git_blob_sha":"2838a85d6c8c1e252664bb21349cb894f3bb15f7"},
 {"path":str(O/"toolchain/build/sources/page_stack_source.py"),"role":"toolchain/build/sources/page_stack_source.py","mode":420,"bytes":7824,"sha256":"d523e6247aabd41b1ff2855df0bcd137abbaee685a979f62f4bbf507bfc38e4c","git_blob_sha":"c32fa216b6c4d51fefe3bd8851431f41476e6474"}]
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 need(resource.getrlimit(resource.RLIMIT_CPU)==(60,60)and resource.getrlimit(resource.RLIMIT_AS)==(536870912,536870912)and os.getpriority(os.PRIO_PROCESS,0)==19,"fixed60/90/512/nice19")
 signal.signal(signal.SIGALRM,lambda *_:(_ for _ in()).throw(TimeoutError("90wall")));signal.alarm(90);begin=time.monotonic();cpu=time.process_time()
 out=h.clean(a.output);out.mkdir(parents=True,exist_ok=False);rows=[];inputs=[];buf=io.BytesIO()
 _,helper=whole(HELPER,EXPECTED_HELPER)
 with zipfile.ZipFile(buf,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for f in sorted(FIXED,key=lambda x:x["role"]):
   raw,row=whole(Path(f["path"]),f);inputs.append(row)
   zi=zipfile.ZipInfo(f["role"],(1980,1,1,0,0,0));zi.create_system=3;zi.external_attr=(stat.S_IFREG|f["mode"])<<16;zi.compress_type=zipfile.ZIP_DEFLATED
   z.writestr(zi,raw);rows.append({"path":f["role"],"mode":f["mode"],**pin(raw)})
 archive=buf.getvalue();parts=[]
 for i,offset in enumerate(range(0,len(archive),196608)):
  block=archive[offset:offset+196608];name="PART_"+str(i).zfill(3)+".base64";data=base64.b64encode(block)+b"\n"
  create(out/"tool-capsule"/name,data);parts.append({"path":name,**pin(data),"decoded":pin(block)})
 with zipfile.ZipFile(io.BytesIO(archive))as z:
  need(z.namelist()==[r["path"]for r in rows],"whole ordered ZIP membership")
  for r in rows:need(pin(z.read(r["path"]))=={k:r[k]for k in("bytes","sha256","git_blob_sha")},"complete fixed tool inverse")
 index={"schema":"heptatorch.d5.fixed-five-tools.capsule.v1","tool_files":5,"files":rows,"parts":parts,"archive":pin(archive),"decoded_bytes":sum(x["bytes"]for x in rows),"compiler_or_linker_or_VM_executed":False}
 create(out/"frozen/TOOL_INPUTS_INDEX.json",enc(index))
 for r in inputs:
  _,now=whole(Path(r["path"]),r);need(now==r,"same original tool source entity")
 _,now=whole(HELPER,helper);need(now==helper,"same helper source entity")
 used=time.process_time()-cpu;elapsed=time.monotonic()-begin;need(used<=60 and elapsed<=90,"whole capture resource budget")
 report={"schema":"heptatorch.d5.fixed-five-tools.capture.v1","status":"PASS_COMPLETE_FIVE_FIXED_TOOLS_AND_HEADER_INPUTS","inputs":inputs,"helper":helper,"index":pin(enc(index)),"archive":pin(archive),"parts":len(parts),"files":5,"decoded_bytes":index["decoded_bytes"],"all_original_inputs_unchanged":True,"CPU_seconds":used,"wall_seconds":elapsed,"compiler_or_linker_or_VM_executed":False}
 create(out/"REPORT.json",enc(report));signal.alarm(0);print(json.dumps({"status":report["status"],"report":pin(enc(report))},sort_keys=True),flush=True);return 0
if __name__=="__main__":raise SystemExit(main())
