def unpack_transport(raw):
 need(pin(raw)==FIXED["transport"],"entire fixed compressed transport")
 transport=parse(raw)
 need(set(transport)=={"schema","encoding","data_base64"}and transport["schema"]=="r54.smallint-classify.comparison-source-transport.v1"and transport["encoding"]=="xz+base64","closed compressed transport")
 compressed=base64.b64decode(transport["data_base64"],validate=True)
 need(base64.b64encode(compressed).decode()==transport["data_base64"]and pin(compressed)==FIXED["compressed"],"entire canonical compressed bytes")
 d=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=64<<20)
 manifest=d.decompress(compressed,max_length=FIXED["manifest"]["bytes"]+1)
 need(d.eof and not d.unused_data and pin(manifest)==FIXED["manifest"],"complete bounded XZ stream, checksum, EOF, no trailing data")
 need(manifest.decode("utf-8").encode("utf-8")==manifest,"lossless complete UTF8 manifest")
 return manifest,parse(manifest)

def checked_files(q):
 need(set(q)=={"schema","root","files"}and q["schema"]=="r54.smallint-classify.comparison-source-bundle.v1"and q["root"]==FIXED["root"],"closed fixed source bundle")
 need(len(q["files"])==len(FIXED["files"]),"all exact source files")
 files={};syntax=[]
 for row in q["files"]:
  need(set(row)=={"name","path","bytes","sha256","git_blob","whole_utf8"},"closed whole source row")
  name=row["name"];need(name in FIXED["files"]and name not in files,"exact unique source member")
  b=row["whole_utf8"].encode("utf-8");expected=FIXED["files"][name]
  need(pin(b)=={k:expected[k]for k in("bytes","sha256")}=={k:row[k]for k in("bytes","sha256")},"whole source pin")
  need(hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==row["git_blob"]==expected["git_blob"],"whole immutable source blob")
  need(row["path"]==FIXED["root"]+"/"+name,"exact closed destination")
  files[name]=b
  if name.endswith(".py"):ast.parse(b,filename=name);compile(b,name,"exec");syntax.append(name)
  elif name.endswith(".json"):parse(b)
 manifest=parse(files["repository/tests/r54_smallint_classify_v1/COMPLETE_SOURCE_INPUTS.json"])
 need(set(manifest)=={"schema","files","qualification"}and manifest["schema"]=="heptatorch.r54.smallint-classify.comparison-source-inputs.v1"and manifest["qualification"]is None,"complete source manifest remains unqualified")
 need(len(manifest["files"])==88 and set(manifest["files"])=={name.removeprefix("repository/")for name in files if name.startswith("repository/")}-{"tests/r54_smallint_classify_v1/COMPLETE_SOURCE_INPUTS.json"},"all88 complete source inputs and no hidden repository members")
 for name,wanted in manifest["files"].items():need(pin(files["repository/"+name])==wanted,"all88 source manifest rows")
 originals=parse(files["repository/tests/r54_smallint_classify_v1/ORIGINAL_INPUTS.json"])
 need(len(originals)==66,"all66 original test sources")
 for name,wanted in originals.items():need(pin(files["repository/"+name])==wanted,"all66 original source bytes retained")
 relations=parse(files["repository/tests/r54_smallint_classify_v1/COMPLETE_ROUTE_RELATIONS.json"]);steps=0
 need(len(relations)==5,"five complete source derivations")
 for name,record in relations.items():
  current=record["before_utf8"].encode();before=current
  for e in record["edits"]:
   a,b=e["before_utf8"].encode(),e["after_utf8"].encode();at=e["offset"]
   need(pin(current)==e["whole_before"]and current[at:at+len(a)]==a,"whole forward control input")
   current=current[:at]+b+current[at+len(a):];need(pin(current)==e["whole_after"],"whole forward control output");steps+=1
  need(current==record["after_utf8"].encode(),"whole final control body")
  for e in reversed(record["edits"]):
   a,b=e["before_utf8"].encode(),e["after_utf8"].encode();at=e["offset"]
   need(pin(current)==e["whole_after"]and current[at:at+len(b)]==b,"whole reverse control input")
   current=current[:at]+a+current[at+len(b):];need(pin(current)==e["whole_before"],"whole reverse control output")
  need(current==before,"whole original control recovered")
 need(steps==17,"all17 explicit route edits")
 plan=parse(files["repository/tests/r54_smallint_classify_v1/FIXED_PLAN.json"])
 need([plan[k]for k in("legacy_cases","legacy_calls","legacy_gradient_cases","added_cases","added_calls","total_cases","total_calls")]==[731,2193,93,1068,3204,1799,5397],"entire original plus added populations")
 native=parse(files["NATIVE_REQUEST.unbound.json"])
 need(native["ready"]is False and native["legacy_reference"]is None and native["added_reference"]is None,"native awaits both actual references")
 references=parse(files["REFERENCE_REQUESTS.unbound.json"])
 need(len(references["roles"])==2 and all(r["ready"]is False and r["python"]is r["wheel"]is r["pip_install"]is r["external_host_launch"]is None for r in references["roles"]),"reference environments remain explicitly unbound")
 need(set(files)==set(FIXED["files"]),"exact complete installed file set")
 return files,syntax,steps

resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"unoptimized isolated installer")
raw=sys.stdin.buffer.read(FIXED["transport"]["bytes"]+1)
manifest,q=unpack_transport(raw);files,syntax,steps=checked_files(q)
root=ordinary(FIXED["root"]);need(not os.path.lexists(root),"fresh create-only comparison root");root.mkdir(mode=0o700)
written={name:put(root,name,files[name])for name in sorted(files)}
bundle=put(root,"ORIGINAL_BUNDLE.json",manifest)
transport=put(root,"ORIGINAL_COMPRESSED_TRANSPORT.json",raw)
code=sys.orig_argv[-1].encode();controller=put(root,"INSTALL.py",code)
for name,expected in written.items():
 p=ordinary(expected["path"]);fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC)
 try:
  st=os.fstat(fd);need(stat.S_ISREG(st.st_mode)and st.st_nlink==1 and stat.S_IMODE(st.st_mode)==0o400,"every installed immutable ordinary member")
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read(expected["bytes"]+1)
  end=os.fstat(fd);last=p.lstat()
  need(all(getattr(st,k)==getattr(end,k)==getattr(last,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns","st_uid","st_gid")),"entire installed file stable during final read")
 finally:os.close(fd)
 need(b==files[name]and pin(b)=={k:expected[k]for k in("bytes","sha256")},"all complete installed final bytes")
report=dict(schema="r54.smallint-classify.comparison-control-materialization.v1",status="PASS_COMPLETE_FROZEN_COMPARISON_INPUTS_AND_AST_ONLY",files=written,original_bundle=bundle,compressed_transport=transport,controller=controller,complete_source_inputs=88,original_files=66,original_cases=731,original_calls=2193,added_cases=1068,added_calls=3204,python_AST_and_compile=syntax,complete_route_inverse_steps=steps,resource=dict(cpu_seconds=15,alarm_seconds=30,outer_timeout_seconds=35,memory_max_bytes=268435456),Torch_executed=False,native_executed=False,SOURCE_executed=False,native_qualification=None,reference_qualification=None)
rr=put(root,"MATERIALIZATION_REPORT.json",(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
found={str(p.relative_to(root))for p in root.rglob("*")if p.is_file()}
need(found==set(files)|{"ORIGINAL_BUNDLE.json","ORIGINAL_COMPRESSED_TRANSPORT.json","INSTALL.py","MATERIALIZATION_REPORT.json"},"complete closed actual installation tree")
for p in sorted((x for x in root.rglob("*")if x.is_dir()),key=lambda p:len(p.parts),reverse=True):need(not p.is_symlink(),"ordinary installed directory");fsync_dir(p)
fsync_dir(root);fsync_dir(root.parent);signal.alarm(0)
print(json.dumps(dict(status=report["status"],report=rr,files=len(written),python=len(syntax)),sort_keys=True),flush=True)
