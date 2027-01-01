#!/usr/bin/env python3
"""Restore complete case/process evidence from frozen JSON parts; never execute any model."""
import argparse,base64,hashlib,io,json,os,resource,signal,time,zipfile,zlib
from pathlib import Path,PurePosixPath
def enc(o):return(json.dumps(o,sort_keys=True,indent=2)+"\n").encode()
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def need(ok,msg):
 if not ok:raise ValueError(msg)
def safe(name):
 p=PurePosixPath(name);need(not p.is_absolute() and str(p)==name and ".." not in p.parts,"unsafe relative path")
 return p
def main():
 p=argparse.ArgumentParser();p.add_argument("--index",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 started=time.monotonic();cpu=time.process_time();resource.setrlimit(resource.RLIMIT_AS,(2147483648,)*2);resource.setrlimit(resource.RLIMIT_CPU,(60,60));signal.alarm(90);os.nice(19-os.nice(0))
 indexraw=a.index.read_bytes();idx=json.loads(indexraw);need(idx["schema"]=="heptatorch.complete-original-model-case-transport.v1","index schema")
 need(idx["archive"]["bytes"]<=128*1024*1024 and idx["status"]=="PASS_COMPLETE_CASE_AND_PROCESS_BODY_CUSTODY","archive cap/status")
 chunks=[];offset=0
 for i,row in enumerate(idx["parts"]):
  need(row["file"]=="PART%03d.json"%i and row["offset"]==offset,"part order")
  path=a.index.parent/row["file"];need(not path.is_symlink(),"part symlink")
  raw=path.read_bytes();need(pin(raw)=={"bytes":row["bytes"],"sha256":row["sha256"]},"part JSON pin")
  part=json.loads(raw);need(part["schema"]=="heptatorch.lossless-evidence-zip-part.v1" and part["index"]==i and part["offset"]==offset and part["whole_archive"]==idx["archive"],"part binding")
  data=base64.b64decode(part["data_base64"],validate=True);need(pin(data)==part["decoded"]==row["decoded"],"decoded part pin")
  need(0<len(data)<=196608 and (i==len(idx["parts"])-1 or len(data)==196608),"part size")
  chunks.append(data);offset+=len(data)
 archive=b"".join(chunks);need(pin(archive)==idx["archive"] and offset==len(archive),"whole archive pin")
 expected={x["path"]:x for x in idx["files"]};need(len(expected)==len(idx["files"])==idx["files_count"],"file population")
 a.output.mkdir(mode=0o700,parents=False,exist_ok=False);restored=[]
 with zipfile.ZipFile(io.BytesIO(archive)) as z:
  need(z.namelist()==sorted(expected) and len(z.namelist())==len(set(z.namelist())),"whole ZIP population")
  for name in z.namelist():
   rel=safe(name);row=expected[name];body=z.read(name);need(pin(body)=={"bytes":row["bytes"],"sha256":row["sha256"]},"whole member pin")
   need(len(body)<=24*1024*1024,"member stored cap")
   if "decoded" in row:
    if row["compression"]=="gzip":
     d=zlib.decompressobj(31);decoded=d.decompress(body,64*1024*1024+1)
     need(len(decoded)<=64*1024*1024 and d.eof and not d.unused_data and not d.unconsumed_tail,"gzip CRC/EOF/cap")
    else:need(row["compression"]=="none","compression");decoded=body
    need(pin(decoded)==row["decoded"],"decoded member pin")
   target=a.output.joinpath(*rel.parts);target.parent.mkdir(parents=True,exist_ok=True)
   with target.open("xb") as f:f.write(body)
   need(target.read_bytes()==body,"installed body recheck");restored.append({"path":name,**pin(body)})
  need(z.testzip() is None,"whole ZIP CRC")
 report=json.loads((a.output/"case/REPORT.json").read_bytes());request=json.loads((a.output/"process/REQUEST.json").read_bytes());terminal=json.loads((a.output/"process/TERMINAL.json").read_bytes());stdout=json.loads((a.output/"process/stdout.original.log").read_bytes())
 need(pin((a.output/"case/REPORT.json").read_bytes())==idx["original_report"]==stdout["report"],"report/stdout")
 need(pin((a.output/"process/TERMINAL.json").read_bytes())==idx["original_terminal"],"original terminal")
 need(request["argv"]==terminal["argv"] and request["program"]==report["program"],"request/program")
 for name,role in (("stdout.original.log","stdout"),("stderr.original.log","stderr")):need(pin((a.output/"process"/name).read_bytes())==terminal[role],"stream binding")
 need(terminal["returncode"]==0 and all(terminal[x] is True for x in ("wait_returned","stdout_eof","stderr_eof","process_group_absent")) and terminal["timed_out"] is False,"terminal")
 need(report["status"]==stdout["status"]=="PASS_FIXED_FINITE_PUBLIC_SOURCE_VM_CASE" and report["index"]==stdout["index"]==idx["case"],"original outcome")
 result={"schema":"heptatorch.complete-case-transport.actual-restoration.v1","status":"PASS_FULL_GIT_CARRIER_RESTORATION_AND_RAW_PROCESS_BINDING","index":pin(indexraw),"files":restored,"files_count":len(restored),"archive":pin(archive),"original_case":idx["case"],"new_restored_identity_not_original_inode":True,"all_body_CRC_SHA_EOF_readbacks":True,"model_executed":False,"native_or_full_SOURCE_qualification":False,"program":pin(Path(__file__).read_bytes()),"wall_seconds":time.monotonic()-started,"CPU_seconds":time.process_time()-cpu}
 raw=enc(result);(a.output/"RESTORATION_REPORT.json").write_bytes(raw);signal.alarm(0);print(json.dumps({"status":result["status"],"files":len(restored),"report":pin(raw),"wall_seconds":result["wall_seconds"]}),flush=True)
if __name__=="__main__":main()
