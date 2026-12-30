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
