"""Preload nineteen exact original installation inputs; never run INSTALL, HIA, models, or native code."""
import hashlib,json,os,resource,signal,stat,sys,time,traceback,zlib
from pathlib import Path
import ast,base64,lzma
def need(v,m):
 if not v:raise AssertionError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def ident(row):return {k:row[k]for k in("bytes","sha256")}
def pairs(rows):
 value={}
 for k,v in rows:need(k not in value,"duplicate JSON key");value[k]=v
 return value
def parse(raw):return json.loads(raw,object_pairs_hook=pairs)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def ordinary(path):
 p=Path(path);need(p.is_absolute()and all(x not in(".","..")for x in p.parts),"absolute canonical file")
 need(not any(x.is_symlink()for x in(p,*p.parents)),"no symlink in complete path")
 return p
def read(row):
 path=ordinary(row["path"]);fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  before=os.fstat(fd);need(stat.S_ISREG(before.st_mode)and before.st_nlink==1,"ordinary single-link input")
  need(before.st_size==row["bytes"],"entire input size")
  with os.fdopen(fd,"rb",closefd=False)as f:raw=f.read(row["bytes"]+1)
  after=os.fstat(fd);last=path.lstat()
  need(all(getattr(before,k)==getattr(after,k)==getattr(last,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"whole stable file")
 finally:os.close(fd)
 need(pin(raw)==ident(row),"whole original bytes "+str(path));return raw
def put(path,raw):
 raw=raw if type(raw)is bytes else enc(raw);path=ordinary(path);path.parent.mkdir(parents=True,exist_ok=True)
 fd=os.open(path,os.O_CREAT|os.O_EXCL|os.O_WRONLY|os.O_NOFOLLOW,0o600)
 with os.fdopen(fd,"wb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 row=dict(path=str(path),**pin(raw));need(read(row)==raw,"complete create-only readback")
 dfd=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(dfd)
 finally:os.close(dfd)
 return row


FIXED=json.loads('{"base64":{"bytes":491984,"sha256":"77dea6f64843accd35c2a483f9371c3d5a103d03ecb6b1d608a5e5830304ce56"},"compressed":{"bytes":368988,"sha256":"f4f89d5911d54365969b00b487a6081bbf09b4bda544cc2ac279498191e8b5a6"},"contract_root":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1","decoded":{"bytes":10886549,"sha256":"0bbbdc7c72ed8071901e082f61914f524fc0fc9a55dbcd7ee8efdc668086fb98"},"files":{"INSTALL.py":{"bytes":52279,"sha256":"5657d523867ead3b1e7ff5471fb388dcea07a907d30b1523c107fc464291dfe9"},"NATIVE_ASSETS.utf8.part000":{"bytes":480000,"sha256":"3f3d4c4980e0ddd574baddf231033f7850d469302eaa4e8da26f93e1ac8d802d"},"NATIVE_ASSETS.utf8.part001":{"bytes":480000,"sha256":"ec455ee603c20e38c2fc9172a788329c29a5ccd72860aed34558328cb17bef5f"},"NATIVE_ASSETS.utf8.part002":{"bytes":480000,"sha256":"7340b797f96cfce8f6e0186d2ccd01ba8aed9ca22e98ac4b0e0a13c811df6b1e"},"NATIVE_ASSETS.utf8.part003":{"bytes":480000,"sha256":"67d8c3f6cc7143b28ff8183c8dc72f48edd6493524d9f52dfc3f0821774a8551"},"NATIVE_ASSETS.utf8.part004":{"bytes":480000,"sha256":"1857b986d0e9525552569d1a9cb1328f0646161346ba80f9631ee7349b19dbce"},"NATIVE_ASSETS.utf8.part005":{"bytes":480000,"sha256":"ccb3b0b2ff74267a40fbfce2a610e2c57549463c1c5036eceb8d84b25caa4d7d"},"NATIVE_ASSETS.utf8.part006":{"bytes":480000,"sha256":"5e2117d8125ac1e84e2798b063421d77ad8f03f051c6674db65a607bd8d717cc"},"NATIVE_ASSETS.utf8.part007":{"bytes":480000,"sha256":"1d8a58a12bcd91a19cd4dbc740cd491fc86929ccaee2081e6a6dfb85c74d3753"},"NATIVE_ASSETS.utf8.part008":{"bytes":221222,"sha256":"9578b6f198fa77048e93638274c0e25de2124c05bf0ccef3d727748e8c7dff52"},"SUPPLEMENTAL.utf8.part000":{"bytes":480000,"sha256":"f58e23c321959057e80d8ef60688a068c78863567adc85430be0bdd98d7d1b6d"},"SUPPLEMENTAL.utf8.part001":{"bytes":480000,"sha256":"526917aa572285aed2f11c6cc262a73a5c5dcc94bbd5989b0887389213c507d1"},"SUPPLEMENTAL.utf8.part002":{"bytes":480000,"sha256":"9fdb8f6788c3794d6c3b3cf95db58d78f7d4fa0e06076005cbe76aeeed879340"},"SUPPLEMENTAL.utf8.part003":{"bytes":480000,"sha256":"0babede46b5ef95a669028eb83a06f7971376182e8b516ea1a4621ca0ab8fe63"},"SUPPLEMENTAL.utf8.part004":{"bytes":480000,"sha256":"f3b7662548083c6f2d5fcb85e20c470e76f0de2b7ab82577d7934f1285ed689c"},"SUPPLEMENTAL.utf8.part005":{"bytes":480000,"sha256":"03c626dd139bec529fa902c554fb428464944adcb9efd0397476947252dd3022"},"SUPPLEMENTAL.utf8.part006":{"bytes":480000,"sha256":"eddc49bcff322b83562858b4cb6eafd1afb6beee7087f06b2bcfe5a17ae1f3a1"},"SUPPLEMENTAL.utf8.part007":{"bytes":480000,"sha256":"a0714294874c2ce2e61a8a3743d527926cc20d7a771bc7ac6eb48bac84590e00"},"SUPPLEMENTAL.utf8.part008":{"bytes":430011,"sha256":"1de0c8a12bc39841991369daee70d3a9ae2eaa5ff0a79ecbe81fffc68cf788c0"}},"groups":{"NATIVE_ASSETS":{"bytes":4061222,"file_count":99,"parts":["NATIVE_ASSETS.utf8.part000","NATIVE_ASSETS.utf8.part001","NATIVE_ASSETS.utf8.part002","NATIVE_ASSETS.utf8.part003","NATIVE_ASSETS.utf8.part004","NATIVE_ASSETS.utf8.part005","NATIVE_ASSETS.utf8.part006","NATIVE_ASSETS.utf8.part007","NATIVE_ASSETS.utf8.part008"],"sha256":"0a4294b9df0807839eb87c068b0724ed1108a88f828f8a4d1d61efc17abf2317"},"SUPPLEMENTAL":{"bytes":4270011,"file_count":29,"parts":["SUPPLEMENTAL.utf8.part000","SUPPLEMENTAL.utf8.part001","SUPPLEMENTAL.utf8.part002","SUPPLEMENTAL.utf8.part003","SUPPLEMENTAL.utf8.part004","SUPPLEMENTAL.utf8.part005","SUPPLEMENTAL.utf8.part006","SUPPLEMENTAL.utf8.part007","SUPPLEMENTAL.utf8.part008"],"sha256":"7f09f8b3f54565914555de6f1603338f89174419e9a5816d6280be2b404f8d0b"}},"manifest_schema":"r54.c8fd.puretype-exact-installation-inputs.v1","maximum_request_bytes":1048576,"names":["NATIVE_ASSETS.utf8.part000","NATIVE_ASSETS.utf8.part001","NATIVE_ASSETS.utf8.part002","NATIVE_ASSETS.utf8.part003","NATIVE_ASSETS.utf8.part004","NATIVE_ASSETS.utf8.part005","NATIVE_ASSETS.utf8.part006","NATIVE_ASSETS.utf8.part007","NATIVE_ASSETS.utf8.part008","SUPPLEMENTAL.utf8.part000","SUPPLEMENTAL.utf8.part001","SUPPLEMENTAL.utf8.part002","SUPPLEMENTAL.utf8.part003","SUPPLEMENTAL.utf8.part004","SUPPLEMENTAL.utf8.part005","SUPPLEMENTAL.utf8.part006","SUPPLEMENTAL.utf8.part007","SUPPLEMENTAL.utf8.part008","INSTALL.py"],"output":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-preloader-actual-v1","parent":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1","request_schema":"r54.c8fd.puretype-exact-input-preloader-request.v1","resource":{"alarm_seconds":30,"cpu_seconds":15,"memory_bytes":268435456,"nice":19,"outer_timeout_seconds":35},"root":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-install-controls-v1","total_original_file_bytes":8383512,"xz_memory_limit_bytes":67108864}')

def snapshot(st):
 return {k:getattr(st,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns","st_mode","st_uid","st_gid","st_nlink")}

def directory_identity(path,fd):
 path=ordinary(path);a=os.fstat(fd);b=path.lstat()
 need(stat.S_ISDIR(a.st_mode)and stat.S_ISDIR(b.st_mode)and(a.st_dev,a.st_ino)==(b.st_dev,b.st_ino),"same owned plain directory")
 return dict(st_dev=a.st_dev,st_ino=a.st_ino,st_mode=a.st_mode,st_uid=a.st_uid,st_gid=a.st_gid)

def put_leaf(root,dfd,name,raw,allowed):
 need(type(raw)is bytes and name in allowed and "/"not in name and name not in(".",".."),"fixed exact output leaf")
 directory_identity(root,dfd)
 fd=os.open(name,os.O_CREAT|os.O_EXCL|os.O_WRONLY|os.O_NOFOLLOW,0o600,dir_fd=dfd)
 try:
  s=os.fstat(fd);need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and s.st_size==0,"fresh unique file descriptor")
  view=memoryview(raw)
  while view:
   n=os.write(fd,view);need(n>0,"complete exact write");view=view[n:]
  os.fsync(fd);last=os.fstat(fd)
  need(last.st_nlink==1 and last.st_size==len(raw),"whole newly written descriptor")
 finally:os.close(fd)
 os.fsync(dfd);directory_identity(root,dfd)
 row=dict(path=str(root/name),**pin(raw));need(read(row)==raw,"whole original helper readback after create")
 return row

def closed_members(root,dfd,names):
 directory_identity(root,dfd);actual=sorted(os.listdir(dfd));need(actual==sorted(names),"exact complete directory member set")
 for name in actual:
  s=os.stat(name,dir_fd=dfd,follow_symlinks=False)
  need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"every member regular and single-link")
 return actual

def reread_files(root,dfd,raws):
 result=[];actual={}
 for name in FIXED["names"]:
  directory_identity(root,dfd);before=os.stat(name,dir_fd=dfd,follow_symlinks=False)
  row=dict(path=str(root/name),**FIXED["files"][name]);raw=read(row)
  after=os.stat(name,dir_fd=dfd,follow_symlinks=False)
  need(snapshot(before)==snapshot(after)and raw==raws[name],"complete exact file and all nine stable identity fields")
  directory_identity(root,dfd);actual[name]=raw;result.append(dict(name=name,row=row,before=snapshot(before),after=snapshot(after)))
 return actual,result

def groups(raws):
 results={}
 for name,group in FIXED["groups"].items():
  need(len(group["parts"])==9 and len(set(group["parts"]))==9,"all nine original parts")
  whole=b"".join(raws[x]for x in group["parts"])
  need(pin(whole)==ident(group),"complete aggregate original bytes "+name)
  text=whole.decode("utf-8","strict");need(text.encode("utf-8")==whole,"aggregate full UTF8 roundtrip")
  value=parse(text);need(type(value)is dict and type(value.get("files"))is list and len(value["files"])==group["file_count"],"complete original aggregate file population")
  results[name]=dict(**pin(whole),parts=group["parts"],complete_original_files=len(value["files"]))
 return results

def validate(qraw,code):
 need(type(qraw)is bytes and len(qraw)<=FIXED["maximum_request_bytes"],"bounded full input request")
 qtext=qraw.decode("utf-8","strict");q=parse(qtext)
 need(type(q)is dict and set(q)=={"schema","ready","controller","root","output","resource","payload"},"exact request fields")
 need(q["ready"]is True and q["schema"]==FIXED["request_schema"],"explicit exact preload readiness")
 need(enc(q)==qraw,"canonical whole request without trailing content")
 need(type(q["controller"])is dict and set(q["controller"])=={"bytes","sha256"}and pin(code)==q["controller"],"actual complete controller bytes")
 need(q["root"]==FIXED["root"]and q["output"]==FIXED["output"]and q["resource"]==FIXED["resource"],"fixed roots and exact small resource budget")
 payload=q["payload"]
 need(type(payload)is dict and set(payload)=={"encoding","base64","compressed","decoded"},"exact compressed payload fields")
 need(payload["encoding"]=="base64/xz"and payload["compressed"]==FIXED["compressed"]and payload["decoded"]==FIXED["decoded"],"fixed entire compressed and decoded identities")
 need(type(payload["base64"])is str,"base64 is exact text");ascii_raw=payload["base64"].encode("ascii","strict")
 need(pin(ascii_raw)==FIXED["base64"],"complete fixed base64 identity")
 compressed=base64.b64decode(ascii_raw,validate=True)
 need(base64.b64encode(compressed)==ascii_raw and pin(compressed)==FIXED["compressed"],"canonical base64 and full compressed byte identity")
 decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=FIXED["xz_memory_limit_bytes"])
 decoded=decoder.decompress(compressed,max_length=FIXED["decoded"]["bytes"]+1)
 need(decoder.eof and decoder.unused_data==b""and pin(decoded)==FIXED["decoded"],"one complete bounded XZ stream with no trailing bytes")
 text=decoded.decode("utf-8","strict");need(text.encode("utf-8")==decoded,"complete decoded UTF8 roundtrip")
 manifest=parse(text)
 need(type(manifest)is dict and set(manifest)=={"schema","files"}and manifest["schema"]==FIXED["manifest_schema"],"closed decoded payload schema")
 need(enc(manifest)==decoded,"canonical whole decoded JSON without trailing content")
 need(type(manifest["files"])is list and len(manifest["files"])==19,"nineteen complete exact inputs")
 need([x.get("name")for x in manifest["files"]if type(x)is dict]==FIXED["names"],"exact original ordered filename population")
 raws={};syntax=[]
 for entry in manifest["files"]:
  need(type(entry)is dict and set(entry)=={"name","bytes","sha256","text"},"closed complete file row")
  name=entry["name"];need(type(name)is str and name in FIXED["files"]and name not in raws,"fixed unique file name")
  need(type(entry["bytes"])is int and type(entry["sha256"])is str and ident(entry)==FIXED["files"][name],"fixed declared original file identity")
  need(type(entry["text"])is str,"complete original UTF8 text");raw=entry["text"].encode("utf-8","strict")
  need(pin(raw)==FIXED["files"][name],"complete original file bytes "+name);raws[name]=raw
 need(set(raws)==set(FIXED["names"])and sum(map(len,raws.values()))==FIXED["total_original_file_bytes"],"all nineteen original bytes accounted")
 original_groups=groups(raws)
 ast.parse(raws["INSTALL.py"],filename="INSTALL.py");compile(raws["INSTALL.py"],"INSTALL.py","exec",dont_inherit=True)
 syntax.append(dict(name="INSTALL.py",**pin(raws["INSTALL.py"]),AST_and_compile_only=True,executed=False))
 check=dict(base64=pin(ascii_raw),compressed=pin(compressed),decoded=pin(decoded),single_XZ_stream=True,XZ_eof=True,XZ_unused_bytes=0,
  strict_UTF8=True,canonical_JSON=True,complete_manifest_schema=FIXED["manifest_schema"],ordered_names=FIXED["names"],files=19,
  total_original_file_bytes=sum(map(len,raws.values())),original_groups=original_groups,syntax=syntax)
 return q,raws,check

def run(qraw,code):
 started=time.monotonic();q,raws,checks=validate(qraw,code)
 base=ordinary(FIXED["parent"]);need(base.is_dir(),"existing fixed parent directory")
 root=ordinary(FIXED["root"]);out=ordinary(FIXED["output"])
 need(root.parent==base and out.parent==base and root!=out,"two exact sibling roots only")
 need(not os.path.lexists(root)and not os.path.lexists(out),"both exact roots must be absent; no replacement or merge")
 contract=ordinary(FIXED["contract_root"]);contract_before=snapshot(contract.lstat())if os.path.lexists(contract)else None
 evidence_names={"CONTROLLER.py","REQUEST.json","FILE_MANIFEST.json","REPORT.json"}
 out.mkdir(mode=0o700);ofd=os.open(out,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW);rfd=None
 try:
  directory_identity(out,ofd);root.mkdir(mode=0o700);rfd=os.open(root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
  root_identity=directory_identity(root,rfd);output_identity=directory_identity(out,ofd)
  rows=[]
  for name in FIXED["names"]:rows.append(put_leaf(root,rfd,name,raws[name],set(FIXED["names"])))
  initial_members=closed_members(root,rfd,FIXED["names"])
  control_row=put_leaf(out,ofd,"CONTROLLER.py",code,evidence_names)
  request_row=put_leaf(out,ofd,"REQUEST.json",qraw,evidence_names)
  manifest_row=put_leaf(out,ofd,"FILE_MANIFEST.json",enc(dict(schema=FIXED["manifest_schema"],files=[dict(name=name,**FIXED["files"][name])for name in FIXED["names"]],total_original_file_bytes=FIXED["total_original_file_bytes"],compressed_payload=FIXED["compressed"],decoded_payload=FIXED["decoded"])),evidence_names)
  disk,reads=reread_files(root,rfd,raws);actual_groups=groups(disk)
  need(actual_groups==checks["original_groups"],"every aggregate is exactly equal after full disk readback")
  final_members=closed_members(root,rfd,FIXED["names"])
  need(initial_members==final_members and directory_identity(root,rfd)==root_identity and directory_identity(out,ofd)==output_identity,"same complete owned roots")
  contract_after=snapshot(contract.lstat())if os.path.lexists(contract)else None
  need(contract_after==contract_before,"contract root was not created or changed")
  closed_members(out,ofd,evidence_names-{"REPORT.json"})
  report=dict(schema="r54.c8fd.puretype-exact-input-preloader-result.v1",status="PASS_EXACT19_INPUT_PRELOAD_ONLY",root=str(root),output=str(out),
   files=rows,complete_payload_checks=checks,complete_file_readbacks=reads,aggregate_readbacks=actual_groups,
   input_members=final_members,input_root_identity=root_identity,evidence_root_identity=output_identity,
   evidence=dict(controller=control_row,request=request_row,file_manifest=manifest_row),resource=FIXED["resource"],
   elapsed_seconds=time.monotonic()-started,all_checks_completed_before_root_creation=True,all_targets_created_here=True,
   contract_root_state_unchanged=True,INSTALL_executed=False,HIA_executed=False,SOURCE_executed=False,native_executed=False,
   model_executed=False,full_contract_qualification=None,main_ref_changed=False)
  report_row=put_leaf(out,ofd,"REPORT.json",enc(report),evidence_names)
  closed_members(root,rfd,FIXED["names"]);closed_members(out,ofd,evidence_names)
  os.fsync(rfd);os.fsync(ofd)
  pfd=os.open(base,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
  try:os.fsync(pfd)
  finally:os.close(pfd)
  print(json.dumps(dict(status=report["status"],report=report_row,files=19,total_original_file_bytes=FIXED["total_original_file_bytes"],aggregate_documents=2,INSTALL_executed=False),sort_keys=True),flush=True)
  return report
 except BaseException as exc:
  failure=dict(schema="r54.c8fd.puretype-exact-input-preloader-failure.v1",status="FAIL_EXACT19_INPUT_PRELOAD_ONLY",error=dict(type=type(exc).__name__,text=str(exc),traceback=traceback.format_exc()),elapsed_seconds=time.monotonic()-started,root=str(root),output=str(out),INSTALL_executed=False,HIA_executed=False,native_executed=False,full_contract_qualification=None)
  if not os.path.lexists(out/"FAILURE.json"):put_leaf(out,ofd,"FAILURE.json",enc(failure),{"FAILURE.json"})
  raise
 finally:
  if rfd is not None:os.close(rfd)
  os.close(ofd)

def main():
 resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)
 qraw=sys.stdin.buffer.read(FIXED["maximum_request_bytes"]+1);code=sys.orig_argv[-1].encode("utf-8","strict")
 run(qraw,code)
 signal.alarm(0)

if __name__=="__main__":main()
