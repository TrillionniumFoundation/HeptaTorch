import argparse, base64, hashlib, json, os, pathlib, re, resource, signal, stat, time, zipfile, zlib
resource.setrlimit(resource.RLIMIT_CPU,(20,20))
resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
signal.alarm(30)
def need(v,m):
 if not v: raise ValueError(m)
def pin(b):
 return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def rawjson(x):
 return (json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def stable(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode),"regular file "+str(p))
 with p.open("rb") as f: b=f.read()
 c=p.lstat();need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(c.st_dev,c.st_ino,c.st_size,c.st_mtime_ns,c.st_ctime_ns),"source changed "+str(p))
 need(len(b)==a.st_size,"source length")
 return b,a
def samepin(b,w):
 p=pin(b)
 need(all(p[k]==w[k] for k in ("bytes","sha256","git_blob_sha")),"content pin")
 return p
def write(p,b):
 fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o644)
 with os.fdopen(fd,"wb") as f: f.write(b);f.flush();os.fsync(f.fileno())
 need(stable(p)[0]==b,"write readback")
def tree(root,prefix,out):
 need(root.is_dir() and not root.is_symlink(),"regular directory")
 for folder,dirs,names in os.walk(root,followlinks=False):
  for n in dirs: need(not (pathlib.Path(folder)/n).is_symlink(),"directory symlink")
  for n in names:
   p=pathlib.Path(folder)/n
   rel=p.relative_to(root).as_posix()
   need(rel and not any(x in ("",".","..") for x in rel.split("/")),"safe relative path")
   out[prefix+"/"+rel]=p
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument("--request",required=True);ap.add_argument("--request-sha256",required=True);ap.add_argument("--job",required=True);ap.add_argument("--output",required=True)
 a=ap.parse_args();need(re.fullmatch(r"[a-zA-Z0-9-]+",a.job),"job identity")
 request_path=pathlib.Path(a.request);request,request_stat=stable(request_path)
 need(pin(request)["sha256"]==a.request_sha256,"request digest")
 q=json.loads(request);need(q["identity"]=="rankn-softmax-logsoftmax24-native-on1d83b101-r76-v1" and q["kind"]=="candidate-native","request identity")
 need(q["cohort"]=={"cases":24,"stages":72},"cohort")
 need(q["limits"]=={"CPU_seconds":90,"alarm_seconds":120,"outer_seconds":150,"AS_bytes":2147483648,"nice":19,"aggregate_cgroup_enforced":False},"original application bounds")
 root=request_path.parent;runroot=root/"actual-native24-v1";result=runroot/"result";process=runroot/"process"
 need(str(result)==q["output"] and str(result/"REPORT.json")==q["worker_report_path"],"fixed output paths")
 terminal_raw,_=stable(process/"TERMINAL.json");terminal=json.loads(terminal_raw)
 need(terminal["stdout_EOF"] is True and terminal["stderr_EOF"] is True and terminal["cleanup_complete"] is True and terminal["exit_code"] is not None,"terminated application")
 need(terminal["retry_count"]==0,"original once execution")
 report_raw,_=stable(result/"REPORT.json")
 actual_dir=pathlib.Path("/home/qq/.local/state/hepta-runtime-mac-worker/jobs")/a.job
 files={"request/REQUEST_NATIVE.v1.json":request_path}
 tree(runroot,"actual-native24-v1",files);tree(actual_dir,"H-original/"+a.job,files)
 if pathlib.Path(q["persistent_report"]).exists():
  files["persistent/ACTUAL_NATIVE24_REPORT.v1.json"]=pathlib.Path(q["persistent_report"])
 expected={"request/REQUEST_NATIVE.v1.json":pin(request),"actual-native24-v1/process/TERMINAL.json":pin(terminal_raw),"actual-native24-v1/result/REPORT.json":pin(report_raw)}
 need(len(q["control_inputs"])==14,"complete control population")
 for i,v in enumerate(q["control_inputs"]):
  name="inputs/"+str(i).zfill(2)+"-"+pathlib.Path(v["path"]).name
  files[name]=pathlib.Path(v["path"]);expected[name]=v["content"]
 out=pathlib.Path(a.output);need(not out.exists(),"new capture directory")
 need(not str(out).startswith(str(runroot)+"/"),"capture outside original run")
 out.mkdir();(out/"parts").mkdir();write(out/"CONTROL.py",pathlib.Path(__file__).read_bytes())
 rows=[];expanded=0;archive=out/"ORIGINAL_NATIVE24.zip"
 with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for name,p in sorted(files.items()):
   b,s=stable(p);content=pin(b)
   if name in expected: samepin(b,expected[name])
   info=zipfile.ZipInfo(name,(1980,1,1,0,0,0));info.create_system=3;info.external_attr=s.st_mode<<16;info.compress_type=zipfile.ZIP_DEFLATED
   z.writestr(info,b,compresslevel=9);expanded+=len(b)
   rows.append({"path":name,"source_path":str(p),"content":content,"mode":s.st_mode,"device":str(s.st_dev),"inode":str(s.st_ino),"mtime_ns":str(s.st_mtime_ns),"ctime_ns":str(s.st_ctime_ns),"CRC32":format(zlib.crc32(b)&0xffffffff,"08x")})
 need(len(rows)==len(files),"unique complete population")
 with zipfile.ZipFile(archive,"r") as z:
  need(len(z.infolist())==len(rows) and z.testzip() is None,"complete ZIP CRC")
  for row in rows:
   b=z.read(row["path"]);i=z.getinfo(row["path"]);samepin(b,row["content"])
   need(i.external_attr>>16==row["mode"] and format(i.CRC,"08x")==row["CRC32"],"mode and CRC")
 for row in rows:
  b,s=stable(pathlib.Path(row["source_path"]));samepin(b,row["content"])
  need(s.st_mode==row["mode"] and str(s.st_dev)==row["device"] and str(s.st_ino)==row["inode"] and str(s.st_mtime_ns)==row["mtime_ns"] and str(s.st_ctime_ns)==row["ctime_ns"],"original physical identity after capture")
 data=archive.read_bytes();parts=[]
 for i,offset in enumerate(range(0,len(data),196608)):
  b=data[offset:offset+196608]
  raw=rawjson({"schema":"heptatorch.native24.zip-fragment.v1","index":i,"offset":offset,"decoded":pin(b),"data_base64":base64.b64encode(b).decode()})
  name="parts/part"+str(i).zfill(4)+".json";write(out/name,raw);parts.append({"path":name,"content":pin(raw),"decoded":pin(b),"offset":offset})
 index={"schema":"heptatorch.rankn-softmax-native24-originals.v1","status":"PASS_COMPLETE_ORIGINAL_CAPTURE_AND_INDEPENDENT_ZIP_RESTORE","original_job":a.job,"original_exit_code":terminal["exit_code"],"original_request":pin(request),"original_report":pin(report_raw),"original_terminal":pin(terminal_raw),"ZIP":pin(data),"ZIP_members":len(rows),"expanded_bytes":expanded,"rows":rows,"parts":parts,"limits":{"CPU_seconds":20,"wall_seconds":30,"AS_bytes":536870912},"source_or_compiler_or_linker_or_native_or_VM_or_Torch_executed":False,"original_bytes_preserved":True,"image_binary_and_full_source_not_duplicated":True,"original_pass_or_fail_unchanged":True}
 write(out/"INDEX.json",rawjson(index))
 print(json.dumps({"status":index["status"],"index":pin(rawjson(index)),"ZIP":index["ZIP"],"members":len(rows),"expanded_bytes":expanded,"parts":len(parts)},sort_keys=True))
if __name__=="__main__":main()
