#!/usr/bin/env python3
"""Capture the complete fixed Adam82680 source, failed/successful models, native65 and every declared input. Read only."""
import argparse,base64,hashlib,json,os,resource,signal,stat,struct,time,traceback,zipfile,zlib
from pathlib import Path,PurePosixPath
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175/owner/adam-rankn-state-v2")
SPEC=[
 ("source-v2/REPORT.json","inputs",117,171677,"fef18e59b352ac8bf274fdf857dfd4604f5731568c7def46e110be7aefe18bc2"),
 ("native82680f16-adam-state-local-v1/PRE_BUILD_INPUT_BINDING.json","whole_inputs_before",116,82963,"3e5c82e7f0b18de4e77a3e0af73e71f832896af1e2fc7bedda07eafaf81a1a61"),
 ("native82680f16-adam-state-local-v1/REPORT.json","whole_inputs_before",116,217965,"001d8ff36048caab4ecc6677ba729fbe05a8a039ef816e162e1e4a56b89dcc1e"),
 ("model-v2/REPORT.json","input_bindings_before",140,535041,"ae1b55a969f361652e036ef11a514cc07820dc926b98753e83f5ea8e22ae1963"),
 ("model-v3/REPORT.json","input_bindings_before",187,650506,"caa2f3c83719f772eae320fea80b7f6d2e857187f19103bd1bacf3ee6e7e4929"),
 ("model-process-v2/REQUEST.json","fixed_inputs",2,1165,"bfc4418cb21a6683fa307e2b670019703d3bfc73d0d243f22c97b7075d324dc3"),
 ("model-process-v3/REQUEST.json","fixed_inputs",2,1165,"2b49bd33b85a018f818215a14dfe76c80ebbf19598a91a0f593b0bfb7da4f15e"),
 ("source-process-v2/REQUEST.json","fixed_inputs",3,1667,"33c3a8b539b42c6bf8656cee2f5df0e68687039b20ff29786c3216c4fffebdde")]
FIELD_NAMES=("st_dev","st_ino","st_mode","st_uid","st_gid","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
def need(v,m):
 if not v:raise ValueError(m)
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def parse(b):
 def pairs(items):
  d={}
  for k,v in items:need(k not in d,"duplicate JSON key");d[k]=v
  return d
 return json.loads(b,object_pairs_hook=pairs,parse_constant=lambda x:(_ for _ in()).throw(ValueError(x)))
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def fields(s):return [getattr(s,k)for k in FIELD_NAMES]
def ordinary(p):
 p=Path(p);need(p.is_absolute()and str(p)==os.path.abspath(p)and not any(x.is_symlink()for x in(p,*p.parents)),"canonical ordinary path")
 return p
def read(p,expected=None):
 p=ordinary(p);fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK|os.O_CLOEXEC)
 try:
  s=os.fstat(fd);need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"unique regular file")
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
  need(fields(s)==fields(os.fstat(fd))==fields(p.lstat())and len(b)==s.st_size,"whole stable physical EOF")
 finally:os.close(fd)
 pp=pin(b)
 if expected is not None:need(all(pp[k]==expected[k]for k in("bytes","sha256"))and("git_blob_sha"not in expected or pp["git_blob_sha"]==expected["git_blob_sha"]),"whole declared original input "+str(p))
 return b,fields(s)
def put(p,b):
 ordinary(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"whole create-only write")
 need(read(p)[0]==b,"whole written readback");return pin(b)
def census():
 out=[]
 for directory,dirs,files in os.walk(ROOT,followlinks=False):
  for n in dirs:need(not(Path(directory)/n).is_symlink(),"no source directory symlink")
  for n in files:
   p=ordinary(Path(directory)/n);s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"all root members regular");out.append((p,s.st_size))
 out.sort()
 need(len(out)==1283 and sum(n for _,n in out)==139488549,"entire fixed1283 root")
 return out
def declarations():
 refs={};records=[];reports={}
 for name,key,count,n,h in SPEC:
  b,_=read(ROOT/name,{"bytes":n,"sha256":h});d=parse(b);reports[name]=d;v=d[key];need(len(v)==count,"whole declaration population")
  items=v.items()if isinstance(v,dict)else((x["path"],x)for x in v)
  for index,(path,row)in enumerate(items):
   p=ordinary(Path(path));need("path"not in row or row["path"]==path,"declared path role")
   want=row.get("content",row);want={k:want[k]for k in("bytes","sha256","git_blob_sha")if k in want}
   need(type(want["bytes"])is int and want["bytes"]>=0 and len(want["sha256"])==64,"declared exact pin")
   if path in refs:need(all(refs[path][k]==want[k]for k in set(refs[path])&set(want)),"same full input identity")
   refs.setdefault(path,{}).update(want)
   old=row.get("physical_fields")
   if "physical"in row:old=[row["physical"][k]for k in FIELD_NAMES]
   if old is not None:need(len(old)==9 and all(type(x)is int for x in old),"exact original64-bit physical fields")
   records.append({"report":name,"field":key,"index":index,"path":path,"declared_content":want,"declared_physical_fields":old})
 need(len(records)==683 and len(refs)==307,"all683 references and307 unique inputs")
 ext={p:v for p,v in refs.items()if not Path(p).is_relative_to(ROOT)}
 need(len(ext)==142 and sum(x["bytes"]for x in ext.values())==38174881,"all142 complete external inputs")
 need({str(p.relative_to(ROOT))for p in ROOT.glob("*process*/REQUEST.json")}=={x[0]for x in SPEC if x[1]=="fixed_inputs"},"all actual process fixed-input requests")
 return refs,records,reports
def execute(out):
 start=time.monotonic();cpu=time.process_time()
 need(resource.getrlimit(resource.RLIMIT_CPU)==(60,60)and resource.getrlimit(resource.RLIMIT_AS)==(536870912,536870912)and os.getpriority(os.PRIO_PROCESS,0)==19,"actual original60CPU90wall512MiB capture limits")
 signal.signal(signal.SIGALRM,lambda *x:(_ for _ in()).throw(TimeoutError("90 seconds original complete capture")));signal.alarm(90)
 roots=census();refs,decl,reports=declarations();paths={p:"original/"+p.relative_to(ROOT).as_posix()for p,_ in roots}
 for p in refs:
  q=Path(p)
  if not q.is_relative_to(ROOT):paths[q]="external/"+q.as_posix().lstrip("/")
 need(len(paths)==1425,"complete physical payload population")
 rows=[];by_path={}
 for p,name in sorted(paths.items(),key=lambda x:x[1]):
  b,phy=read(p,refs.get(str(p)));row={"name":name,"original_path":str(p),"original_nine_fields":phy,**pin(b),"mode":phy[2],"mtime_ns":phy[7]}
  rows.append(row);by_path[str(p)]=row
 need(sum(x["bytes"]for x in rows)==177663430,"complete fixed payload byte count")
 differing=[]
 for d in decl:
  r=by_path[d["path"]];d["archive_member"]=r["name"];d["current_nine_fields"]=r["original_nine_fields"]
  d["declared_physical_matches_current"]=None if d["declared_physical_fields"]is None else d["declared_physical_fields"]==r["original_nine_fields"]
  if d["declared_physical_matches_current"]is False:differing.append({"report":d["report"],"index":d["index"],"path":d["path"]})
 old=parse(read(ROOT/"model-process-v2/TERMINAL.json")[0]);new=parse(read(ROOT/"model-process-v3/TERMINAL.json")[0])
 need(old["status"]=="FAIL"and old["actual_child_CPU_within_original_bound"]is False and old["actual_child_CPU_seconds"]>90 and old["worker_report"]["sha256"]==pin(read(ROOT/"model-v2/REPORT.json")[0])["sha256"],"retain actual original CPU failure")
 need(new["status"]=="PASS_ORIGINAL_VM_ADAM_STATE_AND_TERMINAL"and new["actual_child_CPU_within_original_bound"]is True and new["actual_child_CPU_seconds"]<=90 and new["worker_report"]["sha256"]==pin(read(ROOT/"model-v3/REPORT.json")[0])["sha256"],"retain separate actual successful model")
 native=reports["native82680f16-adam-state-local-v1/REPORT.json"]
 need(native["exit_code"]==0 and native["stdout_EOF"]is True and native["stderr_EOF"]is True and native["status"]=="PASS_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC_ONLY","retain complete original65 terminal")
 scope={"model_v2_original_report_status":reports["model-v2/REPORT.json"]["status"],"model_v2_actual_terminal_status":old["status"],"model_v2_actual_wait_CPU_seconds":old["actual_child_CPU_seconds"],"model_v2_resource_pass":False,"model_v3_actual_terminal_status":new["status"],"model_v3_actual_wait_CPU_seconds":new["actual_child_CPU_seconds"],"native65_original_status":native["status"],"historical_physical_differences":differing,"raw_original_reports_rewritten":False,"model_or_native_executed_by_capture":False,"full_SOURCE_admission":None,"runtime_qualification":False}
 manifest={"schema":"heptatorch.adam82680.complete-originals-and-inputs.v1","source_root":str(ROOT),"original_root_files":1283,"original_root_bytes":139488549,"external_input_files":142,"external_input_bytes":38174881,"files":rows,"payload_files":1425,"payload_bytes":177663430,"input_declarations":decl,"binding_reports":[{"name":n,"field":k,"count":c,"bytes":z,"sha256":h}for n,k,c,z,h in SPEC],"scope":scope}
 mraw=enc(manifest);put(out/"MANIFEST.json",mraw);archive=out/"COMPLETE_ADAM82680.zip"
 with zipfile.ZipFile(archive,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=False)as z:
  info=zipfile.ZipInfo("MANIFEST.json",(1980,1,1,0,0,0));info.create_system=3;info.external_attr=0o100644<<16;info.compress_type=8;z.writestr(info,mraw,compresslevel=6)
  for row in rows:
   b,phy=read(Path(row["original_path"]),row);need(phy==row["original_nine_fields"],"same input before compression")
   info=zipfile.ZipInfo(row["name"],(1980,1,1,0,0,0));info.create_system=3;info.external_attr=row["mode"]<<16;info.compress_type=8;z.writestr(info,b,compresslevel=6)
 whole,_=read(archive)
 with zipfile.ZipFile(archive)as z:
  need(z.namelist()==["MANIFEST.json"]+[r["name"]for r in rows],"entire ordered archive membership")
  for row,info in zip([{"name":"MANIFEST.json",**pin(mraw),"mode":0o100644}]+rows,z.infolist()):
   body=z.read(info);need(pin(body)=={k:row[k]for k in("bytes","sha256","git_blob_sha")}and info.CRC==zlib.crc32(body)and info.external_attr>>16==row["mode"],"complete CRC SHA Git mode")
   h=struct.unpack_from("<IHHHHHIIIHH",whole,info.header_offset);need(h[0]==0x04034b50 and h[2]&~0x800==0 and h[3]==8,"ordinary raw deflate header")
   at=info.header_offset+30+h[-2]+h[-1];d=zlib.decompressobj(-15);v=d.decompress(whole[at:at+info.compress_size],info.file_size+1)+d.flush()
   need(d.eof and not d.unused_data and not d.unconsumed_tail and v==body,"entire DEFLATE EOF inverse")
 parts=[]
 for index,off in enumerate(range(0,len(whole),196608)):
  b=whole[off:off+196608];name="part-%04d.json"%index
  c=enc({"schema":"heptatorch.adam82680.exact-complete-part.v1","index":index,"offset":off,"body":pin(b),"base64":base64.b64encode(b).decode()})
  parts.append({"name":name,"index":index,"offset":off,"body":pin(b),"carrier":put(out/name,c)})
 rebuilt=b"".join(base64.b64decode(parse(read(out/r["name"])[0])["base64"],validate=True)for r in parts);need(rebuilt==whole,"all transport parts complete inverse")
 need(census()==roots,"unchanged entire root membership and sizes")
 for row in rows:
  b,phy=read(Path(row["original_path"]),row);need(phy==row["original_nine_fields"],"all original bodies and identities unchanged after complete capture")
 index={"schema":"heptatorch.adam82680.complete-archive-transport.v1","zip":pin(whole),"manifest":pin(mraw),"parts":parts,"payload_files":1425,"payload_bytes":177663430,"archive_members":1426,"decoded_archive_bytes":177663430+len(mraw),"all_complete_members_CRC_SHA_Git_mode_EOF":True,"original_files_unchanged":True,"scope":scope}
 ip=put(out/"TRANSPORT.json",enc(index))
 report={"schema":"heptatorch.adam82680.capture-result.v1","status":"PASS_COMPLETE1425_ORIGINALS_AND_683_EXACT_INPUT_BINDINGS","transport":ip,"manifest":pin(mraw),"zip":pin(whole),"parts":len(parts),"source_root_files":1283,"external_files":142,"complete_original_payload_bytes":177663430,"historical_physical_differences":differing,"CPU_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-start,"original_limits":{"CPU_seconds":60,"wall_seconds":90,"AS_bytes":536870912,"nice":19},"scope":scope}
 need(report["CPU_seconds"]<=60 and report["wall_seconds"]<90,"actual original capture limits");rp=put(out/"REPORT.json",enc(report));signal.alarm(0)
 print(json.dumps({"status":report["status"],"report":rp,"zip":report["zip"],"transport":ip,"parts":len(parts),"CPU_seconds":report["CPU_seconds"],"wall_seconds":report["wall_seconds"],"historical_physical_differences":len(differing)},sort_keys=True),flush=True)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--output",type=Path,required=True);a=p.parse_args();out=ordinary(a.output);need(not out.exists()and not out.is_relative_to(ROOT)and not ROOT.is_relative_to(out),"new independent capture identity");out.mkdir(parents=True)
 try:execute(out)
 except BaseException as e:
  try:put(out/"FAILURE.json",enc({"status":"FAIL_CAPTURE_ONLY","error_type":type(e).__name__,"error":str(e),"traceback":traceback.format_exc(),"originals_modified":False,"models_or_native_reexecuted":False}))
  except BaseException:pass
  raise
if __name__=="__main__":main()
