import ast,hashlib,json,os,pathlib,shutil,stat,subprocess,sys,traceback,urllib.parse,zipfile
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def physical(p):
 s=pathlib.Path(p).lstat();return dict(device=s.st_dev,inode=s.st_ino,mode=stat.S_IMODE(s.st_mode),mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
def fp(p):
 p=pathlib.Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1,str(p);a=physical(p);h=hashlib.sha256();n=0
 with p.open("rb")as f:
  for b in iter(lambda:f.read(1048576),b""):h.update(b);n+=len(b)
 assert a==physical(p),str(p);return dict(bytes=n,sha256=h.hexdigest())
def read(e):
 p=pathlib.Path(e["path"]);assert fp(p)=={k:e[k]for k in("bytes","sha256")},str(p);return p.read_bytes()
def rel(v):
 p=pathlib.PurePosixPath(v);assert v and str(p)==v and not p.is_absolute()and all(x not in("..",".","")for x in v.split("/"));return p
def put(n,x):
 b=x if isinstance(x,bytes)else enc(x);p=out/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 return dict(path=str(p),**pin(b))
raw=sys.stdin.buffer.read();q=json.loads(raw);out=pathlib.Path(q["output"]);out.mkdir(parents=True,exist_ok=False)
prefix=out/"prefix";site=prefix/"lib/python3.12/site-packages";prefix.mkdir()
children=[];allowed=None
def audit(event,args):
 if event=="subprocess.Popen":
  assert allowed is not None and list(args[1])==allowed["argv"]and str(args[2])==allowed["cwd"]and args[3]==allowed["env"],"undeclared child"
  children.append(dict(allowed))
 elif event in("os.system","os.fork","os.forkpty")or event.startswith(("os.exec","os.spawn","socket.connect")):raise AssertionError(event)
 if event=="import"and(args[0]=="torch"or str(args[0]).startswith("torch.")):raise AssertionError("Torch import is not part of prefix construction")
 if event=="open":
  p,m,f=args;w=isinstance(m,str)and any(c in m for c in"wax+")or isinstance(f,int)and f&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND)
  if w:
   if isinstance(p,int):assert p>=3 and stat.S_ISFIFO(os.fstat(p).st_mode)
   else:assert pathlib.Path(os.fsdecode(p)).absolute().is_relative_to(out)
 if event in("os.mkdir","os.chmod","os.remove","os.rmdir","os.rename"):
  assert pathlib.Path(os.fsdecode(args[0])).absolute().is_relative_to(out)
  if event=="os.rename":assert pathlib.Path(os.fsdecode(args[1])).absolute().is_relative_to(out)
sys.addaudithook(audit)
put("CONTROLLER.py",q["program"].encode());put("REQUEST.raw.json",raw)
try:
 m=json.loads(read(q["snapshot_manifest"]));snapshot=pathlib.Path(m["snapshot_root"])
 assert snapshot==pathlib.Path(q["snapshot_root"]) and m["schema"]=="readonly-new-reference-revision-files-v1"
 original=[r for r in m["files"]if r["group"]=="runtime"]
 assert len(original)==4934 and len({r["relative"]for r in original})==4934
 assert shutil.disk_usage(out).free>2500000000,"insufficient room for new independent prefix"
 copied=[];old_prefix=pathlib.Path(q["installed_prefix"])
 assert old_prefix.is_dir()and old_prefix.resolve()==old_prefix
 for current,dirs,files in os.walk(old_prefix,followlinks=False):
  dirs.sort();files.sort();base=pathlib.Path(current).relative_to(old_prefix)
  (prefix/base).mkdir(parents=True,exist_ok=True)
  for name in list(dirs)+files:
   src=pathlib.Path(current)/name;rr=(base/name).as_posix();dst=prefix/rel(rr);before=physical(src)
   if src.is_symlink():
    target=os.readlink(src);assert not pathlib.Path(target).is_absolute()and src.resolve(strict=True).is_relative_to(old_prefix)
    os.symlink(target,dst);copied.append(dict(relative=rr,kind="symlink",target=target,source_physical=before))
    if name in dirs:dirs.remove(name)
   elif src.is_file():
    pp=fp(src)
    with src.open("rb")as f,dst.open("xb")as g:shutil.copyfileobj(f,g,1048576)
    assert fp(dst)==pp and physical(src)==before;os.chmod(dst,before["mode"])
    copied.append(dict(relative=rr,kind="regular",content=pp,source_physical=before))
 assert len({r["relative"]for r in copied})==len(copied)
 for r in original:
  src=snapshot/rel(r["relative"]);assert physical(src)==r["destination_physical"]
  dst=prefix/pathlib.Path(*rel(r["relative"]).parts[1:])
  if r["kind"]=="regular":assert fp(dst)==r["content"]and physical(dst)["mode"]==r["destination_physical"]["mode"]
  else:assert os.readlink(dst)==r["target"]
 py=prefix/"bin/python3.12";assert fp(py)==q["python_content"]
 archive_rows=[]
 for e in q["archives"]:
  src=pathlib.Path(e["path"]);assert fp(src)=={k:e[k]for k in("bytes","sha256")}
  with zipfile.ZipFile(src)as z:
   names=z.namelist();assert len(names)==len(set(names))
   for name in names:
    if name.endswith("/"):continue
    rel(name)  # This phase verifies an already installed prefix; it does not install again.
  archive_rows.append(dict(e,physical=physical(src)))
 assert len(archive_rows)==11
 install_request=json.loads(read(q["original_install_request"]));install_result=json.loads(read(q["original_install_result"]))
 assert install_result["exit_code"]==0 and install_result["request"]==install_request
 assert read(install_result["stderr"])==b""
 read(install_result["stdout"])
 assert "--no-index"in install_request["argv"]and "--no-deps"in install_request["argv"]and "--no-compile"in install_request["argv"]and "--report"in install_request["argv"]
 assert install_request["argv"][-11:]==[e["path"]for e in archive_rows]and install_request["timeout_seconds"]==180 and install_request["network"]is False
 ir=q["original_install_result"];pip_original_raw=read(q["actual_pip_report"])
 report_path=out/"pip-install.json";put("pip-install.json",pip_original_raw)
 prior_six={name:dict(pin=e,raw_utf8=read(e).decode())for name,e in q["prior_six"].items()}
 prior_stdin=json.loads(prior_six["stdin.bin"]["raw_utf8"]);prior_request=json.loads(prior_six["request.json"]["raw_utf8"])
 assert prior_request["args"][4]==prior_stdin["program"]==read(q["original_controller"]).decode()
 assert q["prior_status"]["exit_code"]==1 and q["prior_status"]["output_complete"]and q["prior_status"]["launch_nonce"]==prior_request["launch_nonce"]
 assert prior_six["stderr.log"]["raw_utf8"]==q["prior_api"]["stderr"]["text"]and prior_six["stdout.log"]["raw_utf8"]==""
 prior=put("PRIOR_PREPARATION_FAILURE_COMPLETE.json",dict(status=q["prior_status"],api=q["prior_api"],six=prior_six,failed_smoke_result=json.loads(read(q["failed_smoke_result"])),diagnosis="Only the old split-packages smoke expected eleven distributions; the complete prefix also includes its original pip26.3. Actual eleven-wheel pip install succeeded and is not rerun."))
 pipraw=report_path.read_bytes();pip=json.loads(pipraw)
 norm=lambda s:s.lower().replace("_","-").replace(".","-")
 expected={norm(e["distribution"]):e for e in archive_rows};actual={norm(e["metadata"]["name"]):e for e in pip["install"]}
 assert len(pip["install"])==11 and actual.keys()==expected.keys()
 dist=[]
 for name,item in actual.items():
  e=expected[name];d=item["download_info"];parts=urllib.parse.urlparse(d["url"])
  assert parts.scheme=="file"and parts.netloc==""and urllib.parse.unquote(parts.path)==e["path"]
  assert d["archive_info"]["hashes"]["sha256"]==e["sha256"] and item["metadata"]["version"]==e["version"]
  assert item["is_direct"] is True
  candidates=list(site.glob("*.dist-info/METADATA"));matches=[]
  for mp in candidates:
   txt=mp.read_text();headers={line.split(": ",1)[0]:line.split(": ",1)[1]for line in txt.split("\n\n",1)[0].splitlines()if": "in line}
   if norm(headers.get("Name",""))==name:matches.append(mp.parent)
  assert len(matches)==1,(name,matches)
  di=matches[0];du=json.loads((di/"direct_url.json").read_bytes())
  assert du["url"]==d["url"]and du["archive_info"]["hashes"]["sha256"]==e["sha256"]
  dist.append(dict(name=item["metadata"]["name"],version=item["metadata"]["version"],archive=e,pip_item=item,metadata=dict(path=str(di/"METADATA"),**fp(di/"METADATA")),direct_url=dict(path=str(di/"direct_url.json"),**fp(di/"direct_url.json")),direct_url_value=du))
 torch=expected["torch"];anchor_raw=read(q["wheel_anchor"]);anchor_pin=put("pytorch-official-wheel-members.json",anchor_raw)
 wheel_members=[];excluded=[];count=total=0
 with zipfile.ZipFile(torch["path"])as z:
  infos=z.infolist();assert len(infos)==13337 and sum(not i.is_dir()for i in infos)==12568
  for i in infos:
   if i.is_dir():continue
   name=i.filename;rel(name);dst=site/name
   if name=="torch-2.15.0+cpu.dist-info/RECORD":
    excluded.append(dict(member=name,reason="actual pip-generated installed RECORD, fully retained in prefix manifest"));continue
   b=z.read(i);assert fp(dst)==pin(b),name
   mode=((i.external_attr>>16)&0o7777)&~0o222;os.chmod(dst,mode)
   wheel_members.append(dict(member=name,content=pin(b),mode=mode));count+=1;total+=len(b)
 assert count==12567 and total==751277549
 version=(site/"torch/version.py").read_bytes();assign={}
 for node in ast.parse(version).body:
  if isinstance(node,ast.Assign):
   for target in node.targets:
    if isinstance(target,ast.Name):
     try:assign[target.id]=ast.literal_eval(node.value)
     except(ValueError,TypeError):pass
 assert assign["__version__"]=="2.15.0+cpu"and assign["git_version"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
 for r in original:
  p=prefix/pathlib.Path(*rel(r["relative"]).parts[1:])
  if r["kind"]=="regular":assert fp(p)==r["content"] and physical(p)["mode"]==r["destination_physical"]["mode"],("original runtime changed",str(p))
  else:assert os.readlink(p)==r["target"]
 smoke_original=read(q["stdlib_smoke"]);old_check="assert len(distributions)==11 and any(x[\"name\"]==\"torch\" and x[\"version\"]==\"2.15.0+cpu\" for x in distributions)";new_check="assert len(distributions)==12 and {x[\"name\"].lower().replace(\"_\",\"-\").replace(\".\",\"-\"):x[\"version\"] for x in distributions}=={\"torch\":\"2.15.0+cpu\",\"numpy\":\"2.3.5\",\"fsspec\":\"2026.9.0\",\"networkx\":\"3.7\",\"setuptools\":\"78.1.0\",\"sympy\":\"1.14.0\",\"mpmath\":\"1.3.0\",\"typing-extensions\":\"4.16.0\",\"filelock\":\"4.2.4\",\"jinja2\":\"3.1.6\",\"markupsafe\":\"3.0.3\",\"pip\":\"26.3\"}"
 assert smoke_original.decode().count(old_check)==1
 smoke_raw=smoke_original.decode().replace(old_check,new_check).encode()
 assert smoke_raw.decode().count(new_check)==1 and smoke_raw.decode().replace(new_check,old_check).encode()==smoke_original
 si=put("COMPLETE_SMOKE_EXACT_REPAIR_INVERSE.json",dict(before=smoke_original.decode(),after=smoke_raw.decode(),old=old_check,new=new_check,count=1,all_other_bytes_unchanged=True))
 smoke=put("STDLIB_ONLY_SMOKE.py",smoke_raw)
 argv=[str(py),"-I","-S","-B",smoke["path"],"--site-packages",str(site),"--output",str(out/"stdlib-smoke")]
 senv=dict(PATH="/usr/bin:/bin",LANG="C.UTF-8",LC_ALL="C.UTF-8")
 smoke_request=dict(argv=argv,cwd=str(out),env=senv,timeout_seconds=120)
 allowed=smoke_request
 p=subprocess.run(argv,cwd=out,env=senv,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=120,check=False)
 allowed=None
 sr=put("STDLIB_ONLY_RESULT.json",dict(exit_code=p.returncode,request=smoke_request,stdout=put("stdlib.stdout",p.stdout),stderr=put("stdlib.stderr",p.stderr)))
 assert p.returncode==0 and not p.stderr
 sm=json.loads((out/"stdlib-smoke/REPORT.json").read_bytes())
 assert sm["prefix"]==str(prefix)and sm["base_prefix"]==str(prefix)and not sm["Torch_imported"]and len(sm["imported_original37_module_names"])==37
 for p in sorted(prefix.rglob("*"),key=lambda p:len(p.parts),reverse=True):
  if p.is_symlink():continue
  if p.is_dir():os.chmod(p,0o555)
  elif p.is_file():os.chmod(p,stat.S_IMODE(p.stat().st_mode)&~0o222)
 os.chmod(prefix,0o555)
 rows=[];dirs=[]
 for p in sorted(prefix.rglob("*")):
  rr=p.relative_to(prefix).as_posix()
  if p.is_symlink():
   target=os.readlink(p);resolved=p.resolve(strict=True);assert not pathlib.Path(target).is_absolute()and resolved.is_relative_to(prefix)
   rows.append(dict(relative=rr,kind="symlink",target=target,target_content=fp(resolved)if resolved.is_file()else None,physical=physical(p)))
  elif p.is_file():
   assert not physical(p)["mode"]&0o222
   rows.append(dict(relative=rr,kind="regular",content=fp(p),physical=physical(p)))
  elif p.is_dir():dirs.append(dict(relative=rr,physical=physical(p)))
  else:raise AssertionError("special prefix member")
 for r in original:
  src=snapshot/rel(r["relative"]);assert physical(src)==r["destination_physical"]
 for e in archive_rows:assert fp(e["path"])=={k:e[k]for k in("bytes","sha256")}and physical(e["path"])==e["physical"]
 assert len(children)==1 and "torch"not in sys.modules
 for r in copied:
  src=old_prefix/rel(r["relative"]);assert physical(src)==r["source_physical"]
  if r["kind"]=="regular":assert fp(src)==r["content"]
  else:assert os.readlink(src)==r["target"]
 copy_manifest=put("COMPLETE_INSTALLED_PREFIX_COPY_INVERSE.json",dict(before_root=str(old_prefix),after_root=str(prefix),all_old_bytes_and_physical_entities_unchanged=True,files=copied,after_permissions="Recorded in COMPLETE_PREFIX_FILES; readonly & ~0o222"))
 inv=put("COMPLETE_PREFIX_FILES.json",dict(schema="new-reference-complete-prefix-files-v1",root=str(prefix),python=dict(path=str(py),**fp(py)),files=rows,directories=dirs,count=len(rows),regular_count=sum(x["kind"]=="regular"for x in rows),symlink_count=sum(x["kind"]=="symlink"for x in rows),bytes=sum(x.get("content",{}).get("bytes",0)for x in rows),original_runtime_manifest=q["snapshot_manifest"],original_runtime_all4934_members_preserved=True,all_original_sources_unchanged=True))
 wm=put("COMPLETE_TORCH_ARCHIVE_MEMBER_CHECK.json",dict(wheel=torch,members=wheel_members,count=count,bytes=total,actual_installed_RECORD=excluded,readonly_mode_expression="original_zip_mode & ~0o222",original_anchor=anchor_pin))
 dr=put("ACTUAL_LOCAL_DISTRIBUTIONS.json",dict(distributions=dist,pip_report=dict(path=str(report_path),**pin(pipraw))))
 td=next(x for x in dist if norm(x["name"])=="torch")
 report=put("REPORT.json",dict(schema="new-reference-prefix-actual-local-install-v1",status="PASS_NEW_REFERENCE_PREFIX_INSTALL_AND_COMPLETE_FILE_VERIFICATION_ONLY",python=dict(path=str(py),**fp(py)),prefix=str(prefix),site_packages=str(site),manifest=inv,actual_pip_install=ir,pip_report=dict(path=str(report_path),**pin(pipraw)),distributions=dr,torch_direct_url=td["direct_url"],torch_direct_url_value=td["direct_url_value"],torch_wheel=torch,wheel_members=wm,stdlib_smoke=sr,stdlib_report=dict(path=str(out/"stdlib-smoke/REPORT.json"),**fp(out/"stdlib-smoke/REPORT.json")),original_GCC_prefix_restored=False,old_reference_ready=False,reference_ready=False,qualified=False,original_tests_executed=0,Torch_imported=False,native_source_compiler_cold_executed=False,original_snapshot_unchanged=True,construction_children=children,actual_installation_from_previous_job=True,pip_rerun=False,original_failed_preparation=prior,whole_prefix_copy=copy_manifest,smoke_exact_repair=si))
 put("COMPLETE_PREPARATION_CONTROL_INVERSE.json",q["control_inverse"])
 print(json.dumps(dict(report=report,python=dict(path=str(py),**fp(py)),prefix_manifest=inv,Torch_imported=False,reference_ready=False),sort_keys=True),flush=True)
except BaseException:
 put("FAILURE.txt",traceback.format_exc().encode());raise
