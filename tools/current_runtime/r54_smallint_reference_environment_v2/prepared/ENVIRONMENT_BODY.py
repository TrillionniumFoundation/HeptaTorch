def need(value, message):
 if not value: raise ValueError(message)

def normalize_name(value):
 return re.sub(r"[-_.]+", "-", value).lower()

def entity(p):
 s=pathlib.Path(p).lstat()
 return dict(device=s.st_dev,inode=s.st_ino,mode=s.st_mode,links=s.st_nlink,
             uid=s.st_uid,gid=s.st_gid,bytes=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)

def ordinary_root(p):
 p=pathlib.Path(p)
 need(p.is_absolute() and str(p)==str(pathlib.PurePosixPath(str(p))) and p.resolve(strict=True)==p,
      "fixed physical directory")
 need(p.is_dir() and not p.is_symlink(),"regular physical directory")
 return p

def stable_file(p):
 p=pathlib.Path(p)
 need(p.is_absolute() and p.resolve(strict=True)==p,"physical regular file path")
 before=entity(p)
 need(stat.S_ISREG(before["mode"]) and before["links"]==1,"single-link regular input")
 content=fp(p)
 need(entity(p)==before and content["bytes"]==before["bytes"],"complete stable file")
 return dict(content=content,physical=before)

def input_bytes(row):
 need(set(row)=={"path","bytes","sha256"},"closed fixed input identity")
 p=pathlib.Path(row["path"]);before=stable_file(p)
 need(before["content"]=={k:row[k] for k in("bytes","sha256")},"whole fixed input: "+str(p))
 raw=p.read_bytes()
 need(pin(raw)==before["content"] and stable_file(p)==before,"complete fixed input readback")
 return raw

def walk_tree(root, max_entries, max_bytes):
 root=ordinary_root(root);result={};total=0
 for current,dirs,files in os.walk(root,followlinks=False):
  dirs.sort();files.sort();base=pathlib.Path(current)
  for name in dirs+files:
   p=base/name;r=p.relative_to(root).as_posix();rel(r)
   need(r not in result and len(result)<max_entries,"bounded unique entire prefix census")
   before=entity(p)
   if stat.S_ISLNK(before["mode"]):
    target=os.readlink(p);resolved=p.resolve(strict=True)
    need(not pathlib.PurePosixPath(target).is_absolute() and resolved.is_relative_to(root),
         "prefix symlink resolves inside the same complete prefix")
    need(entity(p)==before,"unchanged prefix symlink")
    result[r]=dict(kind="symlink",target=target,physical=before)
    if name in dirs: dirs.remove(name)
   elif stat.S_ISDIR(before["mode"]):
    need(p.resolve(strict=True)==p,"physical prefix directory")
    result[r]=dict(kind="directory",physical=before)
   else:
    row=stable_file(p);total+=row["content"]["bytes"]
    need(total<=max_bytes,"bounded complete prefix byte total")
    result[r]=dict(kind="regular",**row)
 return dict(root=str(root),root_physical=entity(root),files=result,
             entries=len(result),regular_files=sum(r["kind"]=="regular" for r in result.values()),
             symlinks=sum(r["kind"]=="symlink" for r in result.values()),bytes=total)

def content_projection(inventory):
 result={}
 for name,row in inventory["files"].items():
  value=dict(kind=row["kind"],mode=stat.S_IMODE(row["physical"]["mode"]))
  if row["kind"]=="regular":value["content"]=row["content"]
  if row["kind"]=="symlink":value["target"]=row["target"]
  result[name]=value
 return result

def copy_prefix(source, target, inventory):
 source=ordinary_root(source);target=pathlib.Path(target)
 need(not target.exists() and not target.is_symlink(),"fresh independent prefix")
 target.mkdir(mode=0o700)
 records=[]
 for relative,row in inventory["files"].items():
  src=source/rel(relative);dst=target/rel(relative)
  need(entity(src)==row["physical"],"original source entity before copy")
  if row["kind"]=="directory":dst.mkdir(mode=0o700)
  elif row["kind"]=="symlink":
   need(os.readlink(src)==row["target"],"whole original relative link")
   os.symlink(row["target"],dst)
  else:
   with src.open("rb") as reader,dst.open("xb") as writer:
    shutil.copyfileobj(reader,writer,1048576);writer.flush();os.fsync(writer.fileno())
   os.chmod(dst,stat.S_IMODE(row["physical"]["mode"]))
   need(fp(dst)==row["content"] and fp(src)==row["content"],"entire copied original file")
  need(entity(src)==row["physical"],"original entity remains unchanged during copy")
  records.append(relative)
 for relative,row in sorted(inventory["files"].items(),key=lambda x:len(pathlib.PurePosixPath(x[0]).parts),reverse=True):
  if row["kind"]=="directory":os.chmod(target/relative,stat.S_IMODE(row["physical"]["mode"]))
 os.chmod(target,stat.S_IMODE(inventory["root_physical"]["mode"]))
 copied=walk_tree(target,FIXED["limits"]["source_max_entries"],FIXED["limits"]["source_max_bytes"])
 need(content_projection(copied)==content_projection(inventory),"every complete original runtime member copied")
 return copied

def archive_member_name(name):
 need(isinstance(name,str) and name and "\\" not in name and "\x00" not in name,"ordinary archive member spelling")
 directory=name.endswith("/");value=name[:-1] if directory else name
 rel(value)
 return value,directory

def zip_census(path):
 answer=[];total=0;seen=set()
 with zipfile.ZipFile(path) as archive:
  infos=archive.infolist();need(len(infos)==len({i.filename for i in infos}),"unique complete wheel members")
  need(len(infos)<=20000,"bounded complete wheel member census")
  for info in infos:
   name,directory=archive_member_name(info.filename)
   need(name not in seen,"unique complete wheel filesystem member");seen.add(name)
   mode=(info.external_attr>>16)&0xffff
   kind=stat.S_IFMT(mode)
   need(not info.flag_bits&1 and kind in(0,stat.S_IFREG,stat.S_IFDIR),"unencrypted regular wheel member")
   need(directory==info.is_dir() and kind in ((0,stat.S_IFDIR) if directory else (0,stat.S_IFREG)),"wheel directory spelling and actual type")
   if directory:
    need(info.file_size==0,"empty wheel directory payload")
    answer.append(dict(name=info.filename,kind="directory",mode=stat.S_IMODE(mode)));continue
   need(0<=info.file_size<=1<<30,"bounded complete wheel member size")
   total+=info.file_size;need(total<=1<<30,"bounded complete wheel expanded byte total")
   digest=hashlib.sha256();count=0
   with archive.open(info,"r") as stream:
    for block in iter(lambda:stream.read(1048576),b""):
     count+=len(block);need(count<=info.file_size,"complete bounded wheel member stream");digest.update(block)
   need(count==info.file_size,"complete wheel member EOF and CRC")
   answer.append(dict(name=info.filename,kind="file",mode=stat.S_IMODE(mode),
                      bytes=count,sha256=digest.hexdigest(),CRC32=info.CRC))
 return dict(members=answer,count=len(answer),file_count=sum(r["kind"]=="file" for r in answer),bytes=total)

class ExactRedirects(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,req,fp,code,msg,headers,newurl):
  need(newurl==req.full_url,"fixed official URL redirect refused")
  return super().redirect_request(req,fp,code,msg,headers,newurl)

def exact_stream(reader, writer, expected):
 digest=hashlib.sha256();count=0
 for block in iter(lambda:reader.read(min(1048576,expected["bytes"]-count+1)),b""):
  count+=len(block);need(count<=expected["bytes"],"archive exceeds exact declared bytes")
  digest.update(block);writer.write(block)
 need(count==expected["bytes"] and digest.hexdigest()==expected["sha256"],"complete original archive size and SHA256")
 return dict(bytes=count,sha256=digest.hexdigest())

def download_wheel(row, deadline):
 global network_phase
 target=out/"archives"/row["filename"]
 need(not target.exists() and not target.is_symlink(),"create-only exact archive destination")
 remaining=deadline-time.monotonic();need(remaining>0,"aggregate fixed download deadline")
 context=ssl.create_default_context()
 opener=urllib.request.build_opener(ExactRedirects(),urllib.request.HTTPSHandler(context=context))
 request=urllib.request.Request(row["url"],headers={"User-Agent":"HeptaTorch-fixed-reference-custody/1"})
 network_phase=row["url"]
 try:
  with opener.open(request,timeout=min(FIXED["limits"]["download_socket_seconds"],remaining)) as response:
   need(response.status==200 and response.geturl()==row["url"],"actual exact official HTTPS response")
   if response.headers.get("Content-Length") is not None:
    need(response.headers["Content-Length"].isdecimal() and int(response.headers["Content-Length"])==row["bytes"],
         "official archive Content-Length")
   with target.open("xb") as stream:
    observed=exact_stream(response,stream,row);stream.flush();os.fsync(stream.fileno())
   headers={k:response.headers.get(k) for k in("Content-Type","Content-Length","ETag","Last-Modified")}
 finally:network_phase=None
 need(time.monotonic()<=deadline,"aggregate fixed download deadline after complete stream")
 os.chmod(target,0o600);need(fp(target)==observed,"complete downloaded file readback")
 return dict(name=row["name"],version=row["version"],requested_url=row["url"],response_url=row["url"],
             response_status=200,response_headers=headers,archive=dict(path=str(target),**observed),
             actual_fresh_download=True,actual_stable_file=stable_file(target),complete_zip=zip_census(target))

def declared_process(name,argv,env,timeout):
 global allowed
 need(name in("pip_install","stdlib_smoke") and not any(r["name"]==name for r in children),"two unique fixed child roles")
 stdout=out/(name+".stdout");stderr=out/(name+".stderr")
 declaration=dict(name=name,argv=argv,cwd=str(out),env=env,timeout_seconds=timeout)
 allowed=declaration;started=time.monotonic();child=None;failure=None
 try:
  with open("/dev/null","rb") as input_null,stdout.open("xb") as so,stderr.open("xb") as se:
   child=subprocess.Popen(argv,cwd=out,env=env,stdin=input_null,stdout=so,stderr=se)
   while child.poll() is None:
    need(stdout.stat().st_size+stderr.stat().st_size<=FIXED["limits"]["child_stream_cap_bytes"],"complete child output cap")
    need(time.monotonic()-started<=timeout,"original declared child timeout")
    time.sleep(.1)
   so.flush();se.flush();os.fsync(so.fileno());os.fsync(se.fileno())
 except BaseException:
  failure=traceback.format_exc()
  if child is not None and child.poll() is None:
   child.terminate()
   try:child.wait(timeout=5)
   except subprocess.TimeoutExpired:child.kill();child.wait()
  raise
 finally:
  allowed=None
  if child is not None:
   record=dict(declaration,pid=child.pid,exit_code=child.returncode,elapsed_seconds=time.monotonic()-started,
               stdout=dict(path=str(stdout),**fp(stdout)),stderr=dict(path=str(stderr),**fp(stderr)),
               failure=failure,child_wait_complete=child.returncode is not None)
   process_records.append(put(name+".PROCESS.json",record))
 need(record["stdout"]["bytes"]+record["stderr"]["bytes"]<=FIXED["limits"]["child_stream_cap_bytes"],"final complete child output cap")
 need(child.returncode==0 and record["stderr"]["bytes"]==0,"original declared child exit zero and empty stderr: "+name)
 return record

def parse_metadata(raw):
 return email.parser.BytesParser().parsebytes(raw)

def distribution_metadata(site):
 result={}
 for directory in sorted(pathlib.Path(site).glob("*.dist-info")):
  need(directory.is_dir() and not directory.is_symlink(),"physical installed distribution directory")
  metadata=directory/"METADATA";raw=metadata.read_bytes();value=parse_metadata(raw)
  name=normalize_name(value["Name"])
  need(name not in result,"unique normalized installed distribution")
  result[name]=dict(name=value["Name"],version=value["Version"],directory=str(directory),metadata=stable_file(metadata))
 return result

def verify_fresh_pip_report(raw, wheels):
 report=json.loads(raw);need(isinstance(report,dict) and isinstance(report.get("install"),list),"complete actual pip report")
 expected={normalize_name(r["name"]):r for r in wheels};items={}
 for item in report["install"]:
  name=normalize_name(item["metadata"]["name"]);need(name not in items and name in expected,"closed eleven pip installations")
  row=expected[name];download=item["download_info"]
  need(item["metadata"]["version"]==row["version"] and item["requested"] is True
       and item.get("is_direct") is True and download["url"]==row["url"]
       and download["archive_info"]["hashes"]["sha256"]==row["sha256"],
       "actual requested original HTTPS URL/version/archive SHA")
  items[name]=item
 need(len(report["install"])==len(items)==len(expected)==11 and items.keys()==expected.keys(),"all eleven actual fixed dependencies")
 need(report.get("pip_version")==FIXED["pip_version"],"copied original pip version")
 return report

def verify_declared_wheels(wheels, old_downloads, old_request):
 need(len(old_downloads)==len(old_request["distributions"])==len(wheels)==11,"complete historical dependency set")
 need(len({r["name"] for r in wheels})==len({r["name"] for r in old_downloads})==len({r["name"] for r in old_request["distributions"]})==11,
      "unique full original dependency names")
 for row in wheels:
  d=next(x for x in old_downloads if x["name"]==row["name"]);r=next(x for x in old_request["distributions"] if x["name"]==row["name"])
  need(set(row)=={"name","version","url","bytes","sha256","filename"},"closed fixed wheel row")
  need((row["name"],row["version"],row["url"],row["bytes"],row["sha256"])==(d["name"],d["version"],d["url"],d["archive"]["bytes"],d["archive"]["sha256"])
       and row["version"]==r["version"] and row["url"]==r["url"]
       and (r["expected_sha256"] is None or row["sha256"]==r["expected_sha256"]),"entire explicitly fixed original dependency row")
  u=urllib.parse.urlsplit(row["url"])
  need(u.scheme=="https" and u.netloc in("download-r2.pytorch.org","download.pytorch.org","files.pythonhosted.org")
       and not u.query and not u.fragment and urllib.parse.unquote(u.path.rsplit("/",1)[1])==row["filename"]
       and "/" not in row["filename"] and row["filename"].endswith(".whl"),"exact original official HTTPS wheel URL")
 need(len({r["filename"] for r in wheels})==11,"unique complete archive filenames")
 return dict(wheels=len(wheels),bytes=sum(r["bytes"] for r in wheels),all_fixed_original_rows=True)

def verify_installed_records(prefix,site,metadata,wheels):
 answer={}
 for wheel in wheels:
  d=metadata[normalize_name(wheel["name"])];path=pathlib.Path(d["directory"])/"RECORD"
  raw=path.read_bytes();rows=list(csv.reader(io.StringIO(raw.decode("utf-8"))))
  need(rows and all(len(r)==3 for r in rows) and len(rows)==len({r[0] for r in rows}),"complete unique installed RECORD rows")
  checked=[];self_entries=0
  for name,algorithm,size in rows:
   need(name and "\\" not in name and not pathlib.PurePosixPath(name).is_absolute(),"relative installed RECORD spelling")
   target=(site/name).resolve(strict=True);need(target.is_relative_to(prefix),"installed RECORD remains in new prefix")
   identity=stable_file(target)
   if target==path:
    need(algorithm==size=="","installed RECORD self entry");self_entries+=1
   else:
    need(algorithm.startswith("sha256=") and size.isdecimal(),"complete installed RECORD SHA256 and size")
    digest=base64.urlsafe_b64encode(bytes.fromhex(identity["content"]["sha256"])).rstrip(b"=").decode()
    need(algorithm=="sha256="+digest and int(size)==identity["content"]["bytes"],"installed RECORD matches complete actual entity")
   checked.append(dict(relative=name,actual_path=str(target),**identity))
  need(self_entries==1,"exactly one complete installed RECORD self entry")
  installer=path.parent/"INSTALLER";need(installer.read_bytes()==b"pip\n","actual pip installer marker")
  direct=path.parent/"direct_url.json";du=json.loads(direct.read_bytes())
  need(du["url"]==wheel["url"] and du["archive_info"]["hashes"]["sha256"]==wheel["sha256"],"actual direct URL has original HTTPS origin")
  answer[normalize_name(wheel["name"])]=dict(record=dict(path=str(path),**stable_file(path)),entries=checked,
       installer=stable_file(installer),direct_url=dict(path=str(direct),**stable_file(direct)),direct_url_value=du)
 return answer

def verify_torch_members(site,anchor,zip_rows):
 expected=FIXED["expected_torch"]
 need(anchor["schema"]=="heptatorch.pinned-pytorch-wheel-members.v1"
      and anchor["member_count"]==len(anchor["members"])==expected["wheel_members"]
      and anchor["file_count"]==expected["wheel_files"] and anchor["directory_count"]==expected["wheel_directories"]
      and len(anchor["shared_libraries"])==12,"complete independent original Torch wheel census")
 wheel=next(x for x in FIXED["wheels"] if x["name"]=="torch")
 need(anchor["wheel"]["sha256"]==wheel["sha256"] and anchor["wheel"]["bytes"]==wheel["bytes"]
      and anchor["wheel"]["url"]==wheel["url"],"complete original Torch archive and HTTPS origin")
 need(zip_rows["count"]==expected["wheel_members"] and zip_rows["file_count"]==expected["wheel_files"],"actual entire original wheel member counts")
 actual={r["name"]:r for r in zip_rows["members"]};need(actual.keys()==anchor["members"].keys(),"every original wheel member present")
 original_record=anchor["captured_core_members"]["original-wheel-RECORD"]
 result={};total=0
 for name,wanted in anchor["members"].items():
  observed=actual[name];need(observed["kind"]==wanted["kind"] and observed["mode"]==wanted["mode"],"actual wheel member kind and mode")
  if wanted["kind"]=="directory":
   need(wanted["bytes"]==0 and wanted["sha256"]==hashlib.sha256(b"").hexdigest(),"original empty wheel directory payload")
  if wanted["kind"]=="file":
   need(observed["bytes"]==wanted["bytes"] and observed["sha256"]==wanted["sha256"]
        and observed["mode"]==wanted["mode"],"actual complete wheel member bytes/hash/mode")
   if name==original_record:continue
   row=stable_file(site/name)
   need(row["content"]=={k:wanted[k] for k in("bytes","sha256")}
        and stat.S_IMODE(row["physical"]["mode"])==wanted["mode"]&~0o022,
        "unchanged original installed Torch bytes and mode")
   result[name]=row;total+=row["content"]["bytes"]
 need(len(result)==expected["immutable_files"] and total==expected["immutable_bytes"],"all 12567 original immutable Torch members")
 version_raw=(site/"torch/version.py").read_bytes();assignments={}
 for node in ast.parse(version_raw).body:
  if isinstance(node,ast.Assign):
   for target in node.targets:
    if isinstance(target,ast.Name):
     try:assignments[target.id]=ast.literal_eval(node.value)
     except(ValueError,TypeError):pass
 need(assignments["__version__"]==expected["version"] and assignments["git_version"]==expected["git"],"complete fixed Torch version source")
 return dict(members=result,files=len(result),bytes=total,version_source=stable_file(site/"torch/version.py"))

def compressed_proof(name,value):
 raw=enc(value);compressed=zlib.compress(raw,9);decoder=zlib.decompressobj()
 restored=decoder.decompress(compressed,len(raw)+1)
 need(restored==raw and decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,
      "entire proof compression roundtrip with EOF and Adler32")
 row=put(name,compressed);return dict(row,decoded=pin(raw),encoding="zlib",complete_roundtrip=True)

def checked_request(raw):
 q=json.loads(raw)
 need(set(q)=={"schema","fixed","controller","program"} and q["schema"]=="r54.smallint-classify.fresh-reference-environment.request.v1",
      "closed exact environment request")
 need(q["fixed"]==FIXED and pin(q["program"].encode())==q["controller"],"fixed environment data and complete controller")
 need(sys.orig_argv==[FIXED["source_python"]["path"],"-I","-S","-B","-c",q["program"]],"actual fixed original Python and complete controller argv")
 need(sys.version_info[:3]==(3,12,16) and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
      "actual declared isolated uv CPython runtime")
 return q

def alarm(signum,frame):raise TimeoutError("bounded new environment preparation alarm")

def mutation_target(value):
 target=pathlib.Path(os.fsdecode(value))
 need(target.is_absolute() and ".." not in target.parts and target.resolve(strict=False).is_relative_to(out),
      "physical mutation remains inside the fresh environment")
 return target

resource.setrlimit(resource.RLIMIT_CPU,(FIXED["limits"]["cpu_seconds"],)*2)
resource.setrlimit(resource.RLIMIT_AS,(FIXED["limits"]["memory_bytes"],)*2)
signal.signal(signal.SIGALRM,alarm);signal.alarm(FIXED["limits"]["alarm_seconds"])
raw=sys.stdin.buffer.read(262145);need(len(raw)<=262144,"bounded complete environment request")
q=checked_request(raw);out=pathlib.Path(FIXED["output"])
need(not out.exists() and not out.is_symlink() and ordinary_root(out.parent)==out.parent,"fresh fixed environment output")
need(shutil.disk_usage(out.parent).free>FIXED["limits"]["initial_free_bytes"],"original complete-prefix free-space floor")
os.umask(0o022);out.mkdir(mode=0o700);children=[];process_records=[];allowed=None;network_phase=None

def audit(event,args):
 if event=="subprocess.Popen":
  need(allowed is not None and list(args[1])==allowed["argv"] and str(args[2])==allowed["cwd"] and args[3]==allowed["env"],
       "actual child matches one complete declaration")
  children.append(dict(allowed))
 elif event in("os.system","os.fork","os.forkpty") or event.startswith(("os.exec","os.spawn")):
  raise ValueError("undeclared process API: "+event)
 elif event.startswith("socket.connect"):
  need(network_phase in {r["url"] for r in FIXED["wheels"]},"parent network only during exact declared HTTPS download")
 if event=="import" and (args[0]=="torch" or str(args[0]).startswith("torch.")):
  raise ValueError("Torch import is not environment preparation")
 if event=="open":
  p,m,flags=args;writing=isinstance(m,str) and any(c in m for c in "wax+") or isinstance(flags,int) and flags&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND)
  if writing:
   if isinstance(p,int):need(p>=3 and stat.S_ISFIFO(os.fstat(p).st_mode),"declared child pipe descriptor")
   else:mutation_target(p)
 if event in("os.mkdir","os.chmod","os.remove","os.rmdir","os.rename","os.link","os.symlink"):
  target=args[1] if event in("os.link","os.symlink") else args[0]
  mutation_target(target)
  if event=="os.rename":mutation_target(args[1])
sys.addaudithook(audit)
started=time.monotonic()
put("CONTROLLER.py",q["program"].encode());put("REQUEST.raw.json",raw)
try:
 fixed_inputs={}
 for key in("source_python","source_pip_metadata","historical_downloads","historical_environment_request","stdlib_smoke","wheel_anchor","comparison_installation"):
  blob=input_bytes(FIXED[key]);fixed_inputs[key]=dict(row=FIXED[key],physical=entity(FIXED[key]["path"]),content=pin(blob))
  if key in("historical_downloads","historical_environment_request","stdlib_smoke","wheel_anchor","comparison_installation"):
   put("fixed-inputs/"+key+(".py" if key=="stdlib_smoke" else ".json"),blob)
 source=ordinary_root(FIXED["source_prefix"])
 need(pathlib.Path(FIXED["source_python"]["path"])==source/"bin/python3.12","source Python belongs to complete fixed prefix")
 old_downloads=json.loads(input_bytes(FIXED["historical_downloads"]));old_request=json.loads(input_bytes(FIXED["historical_environment_request"]))
 declared_wheels=verify_declared_wheels(FIXED["wheels"],old_downloads,old_request)
 installation=json.loads(input_bytes(FIXED["comparison_installation"]))
 need(installation["status"]=="PASS_COMPLETE_FROZEN_COMPARISON_INPUTS_AND_AST_ONLY" and len(installation["files"])==92
      and installation["complete_source_inputs"]==88 and installation["original_files"]==66,"actual complete comparison-source installation")
 source_before=walk_tree(source,FIXED["limits"]["source_max_entries"],FIXED["limits"]["source_max_bytes"])
 source_distributions=distribution_metadata(source/"lib/python3.12/site-packages")
 need(set(source_distributions)=={"pip"} and source_distributions["pip"]["version"]==FIXED["pip_version"],"fixed original Python contains only its original pip distribution")
 prefix=out/"prefix";copied=copy_prefix(source,prefix,source_before);site=prefix/"lib/python3.12/site-packages"
 py=prefix/"bin/python3.12";need(fp(py)=={k:FIXED["source_python"][k] for k in("bytes","sha256")},"new physical interpreter preserves exact original bytes")
 for name in("archives","home","tmp"): (out/name).mkdir(mode=0o700)
 deadline=time.monotonic()+FIXED["limits"]["download_total_seconds"]
 downloads=[download_wheel(row,deadline) for row in FIXED["wheels"]]
 need(len(downloads)==11,"all original archives completely downloaded and verified")
 pip_report=out/"fresh-pip-install.json"
 argv=[str(py),"-I","-B","-m","pip","--disable-pip-version-check","--no-input","--no-cache-dir","install","--no-index","--no-deps","--no-compile","--only-binary=:all:","--progress-bar","off","--report",str(pip_report)]
 argv += [row["url"]+"#sha256="+row["sha256"] for row in FIXED["wheels"]]
 environment=dict(PATH=str(prefix/"bin")+":/usr/bin:/bin",LANG="C.UTF-8",LC_ALL="C.UTF-8",HOME=str(out/"home"),TMPDIR=str(out/"tmp"),PIP_CONFIG_FILE="/dev/null",PYTHONHASHSEED="0")
 pip_process=declared_process("pip_install",argv,environment,FIXED["limits"]["pip_seconds"])
 fresh_pip_raw=pip_report.read_bytes();fresh_pip=verify_fresh_pip_report(fresh_pip_raw,FIXED["wheels"])
 metadata=distribution_metadata(site);expected={normalize_name(r["name"]):r["version"] for r in FIXED["wheels"]};expected["pip"]=FIXED["pip_version"]
 need({name:r["version"] for name,r in metadata.items()}==expected,"all and only eleven explicit distributions plus unchanged original pip")
 records=verify_installed_records(prefix,site,metadata,FIXED["wheels"])
 anchor=json.loads(input_bytes(FIXED["wheel_anchor"]));torch_download=next(x for x in downloads if x["name"]=="torch")
 torch_before=verify_torch_members(site,anchor,torch_download["complete_zip"])
 prefix_before=walk_tree(prefix,50000,2<<30)
 source_content=content_projection(source_before);installed_content=content_projection(prefix_before)
 for name,row in source_content.items():
  need(installed_content[name]==row,"entire original copied runtime remains unchanged after pip")
 recorded_files={pathlib.Path(item["actual_path"]).relative_to(prefix).as_posix() for record in records.values() for item in record["entries"]}
 new_files={name for name,row in prefix_before["files"].items() if row["kind"]=="regular" and name not in source_content}
 need(new_files==recorded_files-set(source_content),"every newly installed regular file has a complete verified RECORD entry")
 smoke=input_bytes(FIXED["stdlib_smoke"]);smoke_row=put("STDLIB_ONLY_SMOKE.py",smoke)
 smoke_argv=[str(py),"-I","-S","-B",smoke_row["path"],"--site-packages",str(site),"--output",str(out/"stdlib-smoke")]
 smoke_process=declared_process("stdlib_smoke",smoke_argv,dict(PATH="/usr/bin:/bin",LANG="C.UTF-8",LC_ALL="C.UTF-8"),FIXED["limits"]["stdlib_smoke_seconds"])
 smoke_report=json.loads((out/"stdlib-smoke/REPORT.json").read_bytes())
 need(smoke_report["status"]=="PASS_RELOCATED_UV_STDLIB_ONLY" and smoke_report["prefix"]==smoke_report["base_prefix"]==str(prefix)
      and len(smoke_report["imported_original37_module_names"])==37 and smoke_report["Torch_imported"] is False,"original full relocated standard-library smoke")
 smoke_stdout=json.loads((out/"stdlib_smoke.stdout").read_bytes())
 need(smoke_stdout["report"]["path"]==str(out/"stdlib-smoke/REPORT.json") and
      {k:smoke_stdout["report"][k] for k in("bytes","sha256")}==fp(out/"stdlib-smoke/REPORT.json") and
      smoke_stdout["stdlib_modules"]==37 and smoke_stdout["Torch_imported"] is False,"complete original smoke stdout identifies the actual report")
 torch_after=verify_torch_members(site,anchor,torch_download["complete_zip"])
 need(torch_after==torch_before,"complete original Torch bytes/modes/entities unchanged across original smoke")
 need(verify_installed_records(prefix,site,distribution_metadata(site),FIXED["wheels"])==records,"all eleven complete installed RECORDs remain unchanged")
 prefix_after=walk_tree(prefix,50000,2<<30);need(prefix_after==prefix_before,"complete installed prefix physical and byte census unchanged")
 source_after=walk_tree(source,FIXED["limits"]["source_max_entries"],FIXED["limits"]["source_max_bytes"])
 need(source_after==source_before,"entire original uv prefix remains unchanged")
 for row in downloads:need(stable_file(row["archive"]["path"])==row["actual_stable_file"],"entire exact official archive unchanged")
 need(pip_report.read_bytes()==fresh_pip_raw and len(children)==2 and "torch" not in sys.modules,"fresh report unchanged and exactly two declared non-Torch children")
 for key,item in fixed_inputs.items():
  need(pin(input_bytes(item["row"]))==item["content"] and entity(item["row"]["path"])==item["physical"],"all original fixed input bytes/entities finally unchanged")
 proof=compressed_proof("COMPLETE_ENVIRONMENT_PROOF.json.zlib",dict(source_before=source_before,copied_runtime=copied,source_after=source_after,
      downloads=downloads,fresh_pip_report=fresh_pip,installed_distribution_metadata=metadata,complete_installed_RECORDs=records,
      immutable_torch_before=torch_before,immutable_torch_after=torch_after,complete_prefix_before=prefix_before,complete_prefix_after=prefix_after,
      fixed_inputs=fixed_inputs,actual_child_declarations=children,actual_processes=dict(pip=pip_process,stdlib=smoke_process)))
 report=dict(schema="r54.smallint-classify.fresh-reference-environment.actual.v1",status="PASS_COMPLETE_FIXED_REFERENCE_ENVIRONMENT_PREPARATION_ONLY",
      python=dict(path=str(py),**fp(py)),prefix=str(prefix),site_packages=str(site),source_python=FIXED["source_python"],
      wheel=torch_download["archive"],pip_report=dict(path=str(pip_report),**fp(pip_report)),complete_proof=proof,
      original_wheels=11,installed_distributions=12,original_runtime_entries=source_before["entries"],original_runtime_bytes=source_before["bytes"],
      original_runtime_entirely_copied_and_unchanged=True,full_wheel_CRC_SHA_and_member_census=True,
      complete_immutable_Torch_members=torch_after["files"],complete_immutable_Torch_bytes=torch_after["bytes"],
      original_installed_mode_expression="original_zip_mode & ~0o022",fresh_actual_official_HTTPS_pip_install=True,
      complete_installed_RECORDs_verified=11,original_stdlib_modules=37,stdlib_report=dict(path=str(out/"stdlib-smoke/REPORT.json"),**fp(out/"stdlib-smoke/REPORT.json")),
      actual_child_processes=process_records,declared_children=children,elapsed_seconds=time.monotonic()-started,resources=FIXED["limits"],
      Torch_imported=False,Torch_operations_executed=0,Hepta_native_executed=False,actual_reference_qualification=None,native_qualification=None,
      original_classify_installation_checks_unchanged=True,subsequent_actual_reference_required=True)
 result=put("REPORT.json",report)
 print(json.dumps(dict(status=report["status"],report=result,python=report["python"],wheel=report["wheel"],pip_report=report["pip_report"],actual_reference_qualification=None),sort_keys=True),flush=True)
except BaseException:
 put("FAILURE.json",dict(status="FAIL_FIXED_REFERENCE_ENVIRONMENT_PREPARATION",traceback=traceback.format_exc(),
      actual_children=children,process_records=process_records,elapsed_seconds=time.monotonic()-started,
      qualification=None,Torch_imported="torch" in sys.modules));raise
