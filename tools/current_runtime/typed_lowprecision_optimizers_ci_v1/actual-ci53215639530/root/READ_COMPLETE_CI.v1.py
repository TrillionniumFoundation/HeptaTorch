#!/usr/bin/env python3
"""Read every original CI artifact member and join the exact lossless log bytes."""
import hashlib,json,os,resource,signal,stat,time,types,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
READER=Path("/workspace/library-files/heptatorch-execution-cp175/root-lowp-typed-ci-v1/prepared-e157-v2/checkout/tools/current_runtime/typed_lowprecision_optimizers_ci_v1/READ_PACKED_RESULT_LOG.py")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def physical(p):
 s=p.stat();return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def whole(p,expected=None):
 need(not p.is_symlink(),"ordinary input");before=physical(p);b=p.read_bytes();need(before==physical(p),"stable input")
 if expected:need(all(pin(b)[k]==v for k,v in expected.items()),"exact input "+str(p))
 return b,before
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:need(f.write(b)==len(b),"whole create")
 need(p.read_bytes()==b,"closed output readback")
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def safe(n):
 p=Path(n);need(n and not p.is_absolute() and "\\" not in n and all(x not in ("",".","..") for x in n.split("/")),"relative original member");return p
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(90)
 start=time.monotonic();cpu=time.process_time();out=ROOT/"complete-artifact-read-v1";out.mkdir(exist_ok=False)
 log,lp=whole(ROOT/"JOB.log",{"bytes":1203530,"sha256":"285c8ca059de668da7d78c9da99a885a839ecb347f1248f5a473c9209b39fbc0"})
 rb,rp=whole(READER,{"bytes":21306,"sha256":"e2499e5c3bd394d04bd338f36facc55319bb8aa16496644efeaf64d18c22010e"})
 m=types.ModuleType("_exact_packed_result_reader");m.__file__=str(READER);exec(compile(rb,str(READER),"exec",dont_inherit=True,optimize=0),m.__dict__)
 inner,outputs,index=m.restore_packed(log,"7e9ceb556c510292bf9642ba01c0898311c63543","53215639530",1,True)
 need(len(outputs)==62 and sum(map(len,outputs.values()))==2239625,"whole62 decoded log originals")
 need(pin(inner)["bytes"]==3063298 and pin(inner)["sha256"]=="639966349c70c1cbdac4e1d661e170896fa6c2beab7f689d30f688d8b93c3f15","whole packed inner stdout")
 watch=[]
 for n,b in outputs.items():
  p=ROOT/"decoded-log-v1/originals"/safe(n);actual,st=whole(p);need(actual==b,"independent reader exact original");watch.append((p,st,pin(b)))
 archive=ROOT/"heptatorch_typed_lowprecision_full65_53215639530.zip";ap=physical(archive)
 with archive.open("rb") as f:ah=hashlib.file_digest(f,"sha256").hexdigest()
 need(ap==physical(archive) and archive.stat().st_size==71925339 and ah=="e128cfb0d7e469721c53a7f8015536ddcf3dccf4a5e8fb5fa089b5672c9cb80f","whole original Actions archive")
 rows=[];names=set();matched=set();total=0;extras=[]
 with zipfile.ZipFile(archive) as z:
  for info in z.infolist():
   n=info.filename;safe(n);need(n not in names and not info.is_dir(),"unique ordinary artifact");names.add(n)
   mode=(info.external_attr>>16)&65535;need(not stat.S_ISLNK(mode),"no artifact symlinks")
   need(not info.flag_bits&1 and info.compress_type in (zipfile.ZIP_DEFLATED,zipfile.ZIP_STORED),"unencrypted supported original ZIP method")
   need(0<=info.file_size<=134217728 and total+info.file_size<=1073741824,"original artifact bounds")
   h=hashlib.sha256();g=hashlib.sha1(b"blob "+str(info.file_size).encode()+b"\0");count=0;keep=[] if n in outputs or n.startswith("log-transport-process/") else None
   with z.open(info) as f:
    while True:
     b=f.read(1048576)
     if not b:break
     count+=len(b);h.update(b);g.update(b)
     if keep is not None:keep.append(b)
    need(f.read()==b"","whole member EOF")
   need(count==info.file_size,"whole member length");total+=count
   row={"path":n,"bytes":count,"sha256":h.hexdigest(),"git_blob_sha":g.hexdigest(),"mode":mode,"CRC32":info.CRC};rows.append(row)
   if keep is not None:
    b=b"".join(keep)
    if n in outputs:need(b==outputs[n],"whole log-to-artifact byte equality");matched.add(n)
    else:write(out/"artifact-extra"/safe(n),b);extras.append(row)
 need(len(rows)==768 and total==284679708 and matched==set(outputs),"all768 artifacts and all62 original log joins")
 by={r["path"]:r for r in rows}
 expected={
 "alpha-source/package/source82/tools/current_runtime/source/runtime.hepta":(16107085,"e157e6931a62bd284e3902aa0fb024cc03f646a029c8f77367382f8f442c1719"),
 "native/result/cold/runtime.hepta":(16107085,"e157e6931a62bd284e3902aa0fb024cc03f646a029c8f77367382f8f442c1719"),
 "alpha-source/package/PROFILE.json":(38681,"7cfec40d8195a44bb20b4e6ce79153356b0dfc19cbc7ca2415f43fd4e1973ae8"),
 "alpha-source/ENTRY.py":(11421,"63cd81bd40c44fb05d85e4c8957b1ef59f4f660e3334dc606892ccf5a2006bda"),
 "native/result/cold/heptatorch":(16666624,"186407062da0988707d881e886854680d524a4cd43e00c314d009e1636392ca6")}
 for n,(size,sha) in expected.items():need(by[n]["bytes"]==size and by[n]["sha256"]==sha,"same local-qualified source/profile/entry/image")
 final=json.loads(outputs["final/REPORT.json"])
 need(final["status"]=="PASS_NEW_COMPLETE64_PLUS_LINK_AND_ORIGINAL_MACHINE64_WITH_ACTUAL_CGROUPS" and final["head"]=="7e9ceb556c510292bf9642ba01c0898311c63543" and final["run_id"]=="53215639530" and final["attempt"]==1,"exact original successful final CI result")
 need(final["compiled_objects"]==64 and final["decoded_objects"]==64 and final["linked_images"]==1 and final["actual_all65_terminal_EOF_verified"] and final["all_final_whole_inputs_unchanged"],"original complete65 and machine64 join")
 need(final["full_PyTorch_rewrite_complete"] is False,"original scope preserved")
 for p,st,pn in watch:
  raw,now=whole(p);need(now==st and pin(raw)==pn,"all original inputs unchanged")
 need(whole(ROOT/"JOB.log")== (log,lp) and whole(READER)==(rb,rp) and physical(archive)==ap,"final exact source identities")
 report={"schema":"heptatorch.root.ci53215639530.complete-log-artifact-join.v1","status":"PASS_ALL62_LOG_ORIGINALS_AND768_ARTIFACT_MEMBERS","run_id":53215639530,"job_id":164794304919,"head":"7e9ceb556c510292bf9642ba01c0898311c63543","workflow_result":"success","log":pin(log),"packed_reader":pin(rb),"inner_stdout":pin(inner),"decoded_log_bytes":2239625,"original_files":62,"all62_log_to_artifact_byte_joins":True,"artifact":{"bytes":71925339,"sha256":ah,"members":768,"decoded_bytes":total},"archive_members":rows,"original_result_files":[{"path":n,**pin(b)} for n,b in outputs.items()],"artifact_extra_files":extras,"same_application_qualified_image":by["native/result/cold/heptatorch"],"final_original_report":pin(outputs["final/REPORT.json"]),"original_JSON_and_64bit_ns_kept_as_bytes":True,"native_or_CI_or_Torch_reexecuted":False,"physical_identities_inherited":False,"full_PyTorch_rewrite_complete":False,"CPU_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-start,"limits":{"CPU_seconds":60,"wall_seconds":90,"AS_bytes":536870912}}
 need(report["CPU_seconds"]<=60 and report["wall_seconds"]<=90,"fixed complete read budget")
 write(out/"REPORT.json",enc(report));signal.alarm(0);print(json.dumps({k:report[k] for k in ("status","artifact","original_files","same_application_qualified_image","CPU_seconds","wall_seconds")},sort_keys=True))
if __name__=="__main__":main()
