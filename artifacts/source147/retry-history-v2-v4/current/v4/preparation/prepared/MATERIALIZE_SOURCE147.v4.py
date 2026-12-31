"""Materialize complete SOURCE147 inputs and controls under original installation limits."""
import argparse,ast,base64,copy,hashlib,json,os,resource,signal,stat,time,types,zlib
from pathlib import Path
def need(value,label):
 if not value:raise AssertionError(label)

def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def enc(value):return (json.dumps(value,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode()

def pairs(items):
 result={}
 for key,value in items:need(key not in result,"duplicate JSON key");result[key]=value
 return result

def parse(raw):return json.loads(raw,object_pairs_hook=pairs)

def st(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_uid,s.st_gid,s.st_size,s.st_mtime_ns,s.st_ctime_ns]

def read(row):
 p=Path(row["path"]);need(p.is_absolute()and ".."not in p.parts,"absolute non-traversing input")
 parent=os.open("/",os.O_RDONLY|os.O_DIRECTORY|os.O_CLOEXEC)
 try:
  for part in p.parts[1:-1]:
   child=os.open(part,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW|os.O_CLOEXEC,dir_fd=parent);os.close(parent);parent=child
  fd=os.open(p.name,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC,dir_fd=parent)
  try:
   before=os.fstat(fd);need(stat.S_ISREG(before.st_mode)and before.st_nlink==1,"single regular input")
   chunks=[]
   while True:
    chunk=os.read(fd,1048576)
    if not chunk:break
    chunks.append(chunk)
   raw=b"".join(chunks);after=os.fstat(fd);entry=os.stat(p.name,dir_fd=parent,follow_symlinks=False)
   need(st(before)==st(after)==st(entry),"whole nine-field descriptor and directory entry stability")
  finally:os.close(fd)
 finally:os.close(parent)
 need(pin(raw)=={k:row[k]for k in("bytes","sha256")},"whole input pin: "+str(p))
 return raw,st(before)

def put(path,raw):
 p=Path(path);need(type(raw)is bytes,"output bytes");p.parent.mkdir(parents=True,exist_ok=True)
 fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW|os.O_CLOEXEC,0o600)
 try:
  with os.fdopen(fd,"wb",closefd=False)as stream:stream.write(raw);stream.flush();os.fsync(stream.fileno())
 finally:os.close(fd)
 row=dict(path=str(p),**pin(raw));actual,_=read(row);need(actual==raw,"complete output readback");return row
# SOURCE147 materialization keeps the complete original strict I/O helpers above.
import io,tarfile,ctypes,gc,sys
RESOURCE=dict(cpu_seconds=15,alarm_seconds=30,timeout_seconds=35,memory_max_bytes=268435456)
H="/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1"
STAGE=H+"/r56-current110-source147-controls-v4"
INPUTROOT=H+"/r56-current110-source147-inputs-v4"
AUDIT=H+"/r56-current110-source147-materialization-v4"
PROPOSAL=H+"/r56-current110-source147-proposal-v4"
ACTUAL=H+"/r56-current110-source147-actual-v4"
ORIGINAL_PACKET_PIN=dict(bytes=864916,sha256="4b69618c14b1109eeda63e9e012d8f7b01916f53662c1af4d8454cf92f317425")
ORIGINAL_IO_PIN=dict(bytes=367108,sha256="ea741629a33ecd1f9621f90c771a82ed3c67e589b251f91e33742b00767d9371")
ORIGINAL_READER_PIN=dict(bytes=44871,sha256="2255e20c36234da6e90d74dc073c2ea2848b1213c6cd591c8679374c29a199c1")
def ident(r):return{k:r[k]for k in("bytes","sha256")}
def file_row(v):
 need(type(v)is dict and set(v)=={"path","bytes","sha256"}and type(v["path"])is str and Path(v["path"]).is_absolute()
  and str(Path(v["path"]))==v["path"]and ".."not in Path(v["path"]).parts and type(v["bytes"])is int and v["bytes"]>=0
  and type(v["sha256"])is str and len(v["sha256"])==64,"one complete immutable row")
 return dict(v)
def stable_directory(p):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))and p.is_dir(),"ordinary existing absolute directory")
 return p
def inventory(root,names):
 root=stable_directory(root);need(type(names)is list and names==sorted(set(names)),"whole sorted directory population")
 actual=[]
 for p in root.rglob("*"):
  mode=p.lstat().st_mode
  need(not p.is_symlink()and(stat.S_ISREG(mode)or stat.S_ISDIR(mode)),"no symlink or special member")
  if stat.S_ISREG(mode):actual.append(p.relative_to(root).as_posix())
 need(sorted(actual)==names,"whole exact directory membership "+str(root))
 return dict(path=str(root),files=names,count=len(names))
def fsync_directory(path):
 fd=os.open(path,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW|os.O_CLOEXEC)
 try:os.fsync(fd)
 finally:os.close(fd)
def publish_directory(source,target):
 source,target=Path(source),Path(target);need(source.parent==target.parent and not target.exists(),"fresh same-parent directory publication")
 stable_directory(source);stable_directory(source.parent)
 libc=ctypes.CDLL(None,use_errno=True);f=libc.renameat2;f.argtypes=[ctypes.c_int,ctypes.c_char_p,ctypes.c_int,ctypes.c_char_p,ctypes.c_uint];f.restype=ctypes.c_int
 if f(-100,os.fsencode(source),-100,os.fsencode(target),1)!=0:raise OSError(ctypes.get_errno(),"renameat2 RENAME_NOREPLACE",str(target))
 fsync_directory(target.parent);need(not source.exists()and target.is_dir(),"published fresh directory")
def replay_inverse(v):
 before,after=v["before"]["whole_utf8"].encode(),v["after"]["whole_utf8"].encode()
 need(pin(before)==ident(v["before"])and pin(after)==ident(v["after"]),"whole immutable inverse endpoints")
 value=before
 for e in v["edits"]:
  a,b=e.get("before",e.get("before_utf8")).encode(),e.get("after",e.get("after_utf8")).encode();at=e["offset"]
  need(type(at)is int and 0<=at<=len(value)and value[at:at+len(a)]==a and pin(value)==e["whole_before"],"whole position-bound forward edit")
  value=value[:at]+b+value[at+len(a):];need(pin(value)==e["whole_after"],"whole forward after")
 need(value==after,"complete forward result")
 for e in reversed(v["edits"]):
  a,b=e.get("before",e.get("before_utf8")).encode(),e.get("after",e.get("after_utf8")).encode();at=e["offset"]
  need(value[at:at+len(b)]==b and pin(value)==e["whole_after"],"whole position-bound inverse edit")
  value=value[:at]+a+value[at+len(b):];need(pin(value)==e["whole_before"],"whole inverse before")
 need(value==before,"complete original inverse restored")
 return before,after
def decode_bundle(parts,q):
 compressed=b"".join(parts);need(pin(compressed)==q["compressed_bundle"],"complete ordered compressed bundle")
 d=zlib.decompressobj();raw=d.decompress(compressed,q["decoded_bundle"]["bytes"]+1)
 need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==q["decoded_bundle"],"one bounded exact tar stream")
 expected=q["bundle_members"];need(type(expected)is dict and expected,"complete exact archive population")
 values={};order=[]
 with tarfile.open(fileobj=io.BytesIO(raw),mode="r:")as archive:
  for m in archive:
   name=m.name;rel=Path(name)
   need(m.isfile()and not m.issym()and not m.islnk()and name not in values and name in expected
    and not rel.is_absolute()and str(rel)==name and ".."not in rel.parts
    and m.uid==m.gid==m.mtime==0 and m.mode==0o600,"one exact ordinary archive member")
   stream=archive.extractfile(m);need(stream is not None,"complete archive body");body=stream.read()
   need(m.size==len(body)and pin(body)==expected[name],"entire archive member bytes")
   values[name]=body;order.append(name)
 need(order==sorted(expected)and set(values)==set(expected),"entire ordered archive without omitted members")
 return values
def preflight(values,q):
 spec=parse(values["metadata/INSTALL_SPEC.json"]);need(pin(values["metadata/INSTALL_SPEC.json"])==q["spec"],"complete install specification")
 need(spec["schema"]=="heptatorch.current110.source147.complete-install-spec.v1"and spec["resource"]==RESOURCE
  and spec["stage"]==STAGE and spec["input_root"]==INPUTROOT and spec["audit"]==AUDIT
  and spec["proposal"]==PROPOSAL and spec["actual"]==ACTUAL,"entire isolated installation roots and original resources")
 original=values["metadata/ORIGINAL_PACKET.json"];need(pin(original)==ORIGINAL_PACKET_PIN,"complete original1833 request")
 original=parse(original)["request"];need(len(original["fixed_inputs"])==original["fixed_input_count"]==1833 and len(original["closed_directories"])==26,"entire original input and directory populations")
 oldio=values["metadata/ORIGINAL_IO_BINDINGS.json"];need(pin(oldio)==ORIGINAL_IO_PIN,"complete original1192 SOURCE allowlist")
 oldio=parse(oldio);need(oldio["current_input_count"]==1192 and sum(r["bytes"]for r in oldio["current_inputs"])==365524717,"original1192 rows")
 manifest=parse(values["stage/CONTROL_MANIFEST.json"]);stage={n:values["stage/"+n]for n in set(manifest["files"])|{"CONTROL_MANIFEST.json"}}
 original_manifest=parse(values["inputs/history/original-v2/CONTROL_MANIFEST.json"])
 need(set(stage)==set(original_manifest["files"])|{"CONTROL_MANIFEST.json"}and len(stage)==27,"all original27 control roles")
 need(set(manifest["files"])==set(stage)-{"CONTROL_MANIFEST.json"}and all(pin(stage[n])==p for n,p in manifest["files"].items()),"entire exact stage manifest")
 current=parse(stage["IO_BINDINGS.json"]);need(current["stage_root"]==STAGE and current["source_output"]==PROPOSAL and current["actual_output"]==ACTUAL,"exact SOURCE output roots")
 need(current["resource"]==dict(timeout_seconds=180,memory_max_bytes=2147483648),"unchanged original SOURCE180/2GiB")
 for k in("read_aliases","directory_aliases","input_root","input_count","input_bytes","directory_count","closed_scope_counts","resource","original_source_reader"):
  need(current[k]==oldio[k],"complete original SOURCE IO authority "+k)
 current_rows={r["path"]:file_row(r)for r in current["current_inputs"]};original_rows={r["path"]:r for r in oldio["current_inputs"]}
 need(len(current_rows)==current["current_input_count"]and list(current_rows)==sorted(current_rows)
  and sum(r["bytes"]for r in current_rows.values())==current["current_input_bytes"]
  and all(current_rows[p]==r for p,r in original_rows.items()),"all original1192 exact rows retained in complete new declaration")
 fixed={r["path"]:file_row(r)for r in spec["fixed_inputs"]}
 need(len(fixed)==len(spec["fixed_inputs"])and list(fixed)==sorted(fixed)
  and all(fixed.get(r["path"])==r for r in original["fixed_inputs"]),"all original1833 fixed physical inputs retained")
 for root,names in original["closed_directories"].items():need(spec["closed_directories"].get(root)==names,"all original26 exact closed populations retained")
 aliasraw=values["inputs/CURRENT_LOCATION_ALIASES.json"];aliases=parse(aliasraw)
 need(current["current_location_aliases"]==dict(path=INPUTROOT+"/CURRENT_LOCATION_ALIASES.json",**pin(aliasraw))
  and aliases["input_root"]==INPUTROOT and aliases["all_original1192_rows_retained"]is True and aliases["full_SOURCE_admission"]is None,"exact additional current-file mapping")
 dests={};mapped={}
 for x in aliases["aliases"]:
  logical,actual=file_row(x["logical"]),file_row(x["actual"]);p=logical["path"]
  need(set(x)=={"logical","actual","whole_bytes_equal"}and x["whole_bytes_equal"]is True and ident(logical)==ident(actual)
   and p in current_rows and current_rows[p]==logical and p not in mapped and actual["path"]not in dests
   and Path(INPUTROOT)in Path(actual["path"]).parents,"one explicitly allowed byte-equal current file alias")
  mapped[p]=actual;dests[actual["path"]]=logical
 need(len(mapped)==44 and list(mapped)==sorted(mapped),"complete44 exact aliases")
 outputs=spec["outputs"];need(set(outputs)=={k for k in values if k.startswith("inputs/")or k.startswith("stage/")},"all materialized archive payloads")
 for name,r in outputs.items():
  root=INPUTROOT if name.startswith("inputs/")else STAGE;suffix=name.split("/",1)[1]
  need(file_row(r)==dict(path=root+"/"+suffix,**pin(values[name])),"exact complete payload path and bytes")
 copies=spec["copies"];need(len(copies)==1,"one explicit original1cf8 full-runtime byte copy")
 for c in copies:
  need(set(c)=={"source","output"}and fixed.get(c["source"]["path"])==c["source"]and c["output"]["path"]in dests
   and ident(c["source"])==ident(c["output"])==ident(dests[c["output"]["path"]]),"entire fixed original runtime donor")
 wanted={r["path"]for name,r in outputs.items()if name.startswith("inputs/")and name!="inputs/CURRENT_LOCATION_ALIASES.json"}
 wanted.update(c["output"]["path"]for c in copies);need(wanted==set(dests),"every exact alias has one complete concrete payload or donor")
 inverse_rows=[]
 inverse_stage={"SOURCE_CURRENT.py.whole_inverse.json":"SOURCE_CURRENT.py","RUN_SOURCE_CURRENT.py.whole_inverse.json":"RUN_SOURCE_CURRENT.py",
  "CURRENT_SOURCE_SUPPORT.py.whole_inverse.json":"CURRENT_SOURCE_SUPPORT.py","AI_SOURCE_IO.py.whole_inverse.json":"AI_SOURCE_IO.py","STATIC_HELPER_WHOLE_INVERSE.json":"CURRENT_TARGET_INTEGRATION.py"}
 for name,target in inverse_stage.items():
  v=parse(values["proofs/"+name]);before,after=replay_inverse(v)
  need(after==stage[target]and before==values["inputs/history/original-v2/"+target],"all complete original/current code endpoints")
  inverse_rows.append(dict(name=name,before=pin(before),after=pin(after),edits=len(v["edits"])))
 for name,target in(("IO_BINDINGS.json.whole_inverse.json","IO_BINDINGS.json"),("CURRENT_INPUTS.json.whole_inverse.json","CURRENT_INPUTS.json"),
  ("RUN_SOURCE_INPUTS.json.whole_inverse.json","RUN_SOURCE_INPUTS.json"),("CONTROL_MANIFEST.json.whole_inverse.json","CONTROL_MANIFEST.json"),
  ("STATIC_REQUEST_ENDPOINT_INVERSE.json","CURRENT_STATIC_REQUEST.json")):
  v=parse(values["proofs/"+name]);before,after=v["before"]["whole_utf8"].encode(),v["after"]["whole_utf8"].encode()
  need(pin(before)==ident(v["before"])and pin(after)==ident(v["after"])and before==values["inputs/history/original-v2/"+target]
   and after==stage[target],"complete metadata endpoints "+target)
  inverse_rows.append(dict(name=name,before=pin(before),after=pin(after),whole_complete_metadata_endpoints=True))
 ci=parse(stage["CURRENT_INPUTS.json"]);qstatic=parse(stage["CURRENT_STATIC_REQUEST.json"]);run=parse(stage["RUN_SOURCE_INPUTS.json"])
 need(ci["source"]==dict(path=STAGE+"/SOURCE_CURRENT.py",**pin(stage["SOURCE_CURRENT.py"]))
  and ci["support"]==dict(path=STAGE+"/CURRENT_SOURCE_SUPPORT.py",**pin(stage["CURRENT_SOURCE_SUPPORT.py"]))
  and ci["static_request"]==dict(path=STAGE+"/CURRENT_STATIC_REQUEST.json",**pin(stage["CURRENT_STATIC_REQUEST.json"]))
  and ci["core_assets"]==dict(path=STAGE+"/CURRENT_ASSETS.json",**pin(stage["CURRENT_ASSETS.json"])),"whole SOURCE consumer controls")
 for role,n in(("core","FULL_SEMANTIC_CORE_CURRENT.py"),("core_task","CORE_GROUP_TASK_CURRENT.py"),("helper","CURRENT_TARGET_INTEGRATION.py")):
  need(ci["modules"][role]==dict(path=STAGE+"/"+n,**pin(stage[n])),"one complete current module row "+role)
 need(ci["current_endpoint"]==qstatic["current_endpoint"]==current["current_endpoint"]==spec["current_endpoint"],"same explicit current147 endpoint")
 need(qstatic["helper"]==ci["modules"]["helper"]and run["io_bindings"]==dict(path=STAGE+"/IO_BINDINGS.json",**pin(stage["IO_BINDINGS.json"])),"whole static and runner bindings")
 need(run["stage"]["timeout_seconds"]==180 and run["stage"]["memory_max_bytes"]==2147483648 and run["proposal_output"]==PROPOSAL and run["actual_output"]==ACTUAL,"original SOURCE resources and fresh outputs")
 launch=parse(values["metadata/SOURCE_EXECUTION_ARGS.json"])
 need(launch==spec["source_execution_args"]and launch["args"]==["-I","-S","-B",STAGE+"/RUN_SOURCE_CURRENT.py"]
  and launch["cwd"]==STAGE and launch["executable"]=="/usr/bin/python3"and launch["host"]=="ai395"
  and launch["memory_max_bytes"]==2147483648 and launch["timeout_seconds"]==420 and launch["nice"]==19,"unchanged isolated original SOURCE outer command/resources")
 ast_rows=[]
 for name,raw in stage.items():
  if name.endswith(".py"):ast.parse(raw,filename=name);compile(raw,name,"exec");ast_rows.append(dict(name=name,**pin(raw)))
 need(len(ast_rows)==16,"all sixteen complete Python controls parsed and compiled")
 io_ns={"__name__":"_source147_materializer_io","__file__":STAGE+"/AI_SOURCE_IO.py"};exec(compile(stage["AI_SOURCE_IO.py"],io_ns["__file__"],"exec"),io_ns)
 need(stage["AI_SOURCE_IO.py"][:ORIGINAL_READER_PIN["bytes"]]==values["inputs/history/original-v2/AI_SOURCE_IO.py"],"whole original44871 reader prefix")
 for n in("location","read","query_path","directory","scan_directories","stage_readback"):
  need(getattr(io_ns["AliasIO"],n)is getattr(io_ns["CI147_OriginalAliasIO"],n),"whole original inherited reader "+n)
 review=dict(original_fixed_inputs=1833,original_closed_directories=26,original_current_rows=1192,current_rows=len(current_rows),
  current_declared_bytes=current["current_input_bytes"],new_exact_aliases=len(mapped),source_stage_files=27,
  full_source_inverses=inverse_rows,AST=ast_rows,all_original_input_readers_preserved=True,full_SOURCE_admission=None,original32_admission=None)
 return spec,review
V3_COMPLETE_PREDECESSOR={'controls': [{'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v3/AI_SOURCE_IO.py', 'bytes': 56083, 'sha256': 'd50c6f5cf2fe15c96fe004abeb48d929d484b04edd541366887a096e4d83fbb7'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v3/CHECK_MODELS_RELOCATED.py', 'bytes': 35199, 'sha256': '351c101c9400cf616823ee6b4e3bd57feab84d7a1b0c544a066a4d0086e850c5'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v3/CONTROL_MANIFEST.json', 'bytes': 5128, 'sha256': '88a7a8d61394177091a04ece157e4ec0a3dbd74291a9062fa9f553f4d3b1e387'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v3/CORE_GROUP_TASK_CURRENT.py', 'bytes': 40188, 'sha256': '8b618ba43b3bc6a2f8a6bd6ff3c0eda4cba7991d8093ef262e00c840cf39a031'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v3/CURRENT_ASSETS.json', 'bytes': 21085, 'sha256': 'ef326037a83161e701757c798b5258121e7b60f6af0f0784977e0b9810d70207'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v3/CURRENT_INPUTS.json', 'bytes': 4422, 'sha256': '012260706e0ea8a5f27e4d0b06139940a7fa8b6ac10ef6ae1b154c0c99904e8e'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v3/CURRENT_PHYSICAL_GATE.py', 'bytes': 169874, 'sha256': 'e14084b9e51018aa703a7d70a27f1bfbc78f10263c5607f78f36f9003546104a'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v3/CURRENT_SOURCE_SUPPORT.py', 'bytes': 22364, 'sha256': 'b0e0d7d7786342ef900c2b128022659282f7a79f2c75d10e5b973e9b8a14a2e3'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v3/CURRENT_STATIC_REQUEST.json', 'bytes': 735351, 'sha256': 'fdbb22136b78b5e26af2d52dad14e3066c26f89fb3af12db2d265eca6c3a1877'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v3/CURRENT_TARGET_INTEGRATION.py', 'bytes': 87805, 'sha256': '2d43673afdc215f078b7cc823b8fd62eeed5ca250530e7b5db8f1ed9a05c0b97'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v3/FULL_SEMANTIC_CORE_CURRENT.py', 'bytes': 137873, 'sha256': '7b35208a113a484d5ca6934c4f029791d069370e0d1a2c3bf324c717edf391e2'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v3/IO_BINDINGS.json', 'bytes': 422184, 'sha256': '38d900d37dfb17800ead48944f13c4cc08bced3fbc7a4414520eb529fab07010'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v3/LOCAL_STAGE_ENTRY.py', 'bytes': 4251, 'sha256': 'dce282c3d5cf4eb871511ea4c8b8b8b2e2c8278325f8fad0203daeb95e8ee653'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v3/MODEL_BINDING_CHECK_RELOCATED.py', 'bytes': 11620, 'sha256': 'b8d3109fe32fd895f6eb5ed4675c51269744dfd3959323e353840083227da45e'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v3/MODEL_ENTITY_BINDING.json', 'bytes': 1605, 'sha256': 'bc721710f02edd45c0eb732f214f581e79ab0b7af9ae801e46f7ad2ba90bcde1'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v3/MODEL_ENTITY_RELOCATION.py', 'bytes': 21986, 'sha256': 'd258b92a2c3ef927bf8654b1e9716f16529bf475a66ab65cbf6171215875b987'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v3/ORIGINAL_BINDING_WHOLE_INVERSE.json', 'bytes': 28424, 'sha256': 'eca77aaf5e6af367a7781e70aac9f8f1a3666f23428498d6e2fa200d056fa78f'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v3/ORIGINAL_POSTCHECK_WHOLE_INVERSE.json', 'bytes': 76648, 'sha256': '8e0fb8fe00e31956f74c0d4aca50c11826652ff5a5bf31815c8b23e22202e787'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v3/ORIGINAL_SOURCE_SUPERVISOR.py', 'bytes': 18375, 'sha256': 'ec53d3ccd206f43dd18ad5963678df580b43479f7147e31a7b203f5ee6acdb31'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v3/PAGE_CURSOR_QUERY_GROUP_TASK.py', 'bytes': 26663, 'sha256': '54f2a1e2d6271d2adeb2de1dbcfa22327e2585f987a974f684705162179511b5'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v3/PAGE_CURSOR_QUERY_INPUTS.json', 'bytes': 7000, 'sha256': '992790f9dc4c48d698c0d5bd018a4f04870bd37ba0f62ac365b5e57d2d6cc5d1'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v3/PAGE_CURSOR_QUERY_INTEGRATION.py', 'bytes': 350582, 'sha256': '6337613b90c1cf70a1ffae40c487d18a5d0e0b1ff25a4cb08bee513caf1b5706'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v3/QUERY_ASSET_UNIT_BINDING.json', 'bytes': 17261, 'sha256': '3b0749735962c63dbdaeeac1ab1d40a616d970b6049351cc104b7c7445064368'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v3/RUN_SOURCE_CURRENT.py', 'bytes': 98498, 'sha256': '593648b07a52225987399c45c4ff5bac1f5cccac62190b9eac357d2233731206'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v3/RUN_SOURCE_INPUTS.json', 'bytes': 2282, 'sha256': '4da6ca079678ece9149bbdfd3867d1131ca0e7b830bdbbe6d7ef4208fda37465'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v3/SOURCE_CURRENT.py', 'bytes': 56887, 'sha256': '20d063d7fbf4ab112e1fa0dc7522f8908325cbcca4c927e96f84e15adb5b8f61'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v3/SOURCE_SUPERVISOR_CPU_WEIGHT.py', 'bytes': 18402, 'sha256': '82dd4d30f5b40d4cbe644377eeaa09743bfd2910a19c1ce176ab329ecb9f206b'}], 'failure': [{'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v3/ALL_ARTIFACTS.json', 'bytes': 335, 'sha256': 'f5eca877758882c7183d422fea6a6dfc4918461331fc4f23784122b78267c773'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v3/FINAL_REPORT.json', 'bytes': 3046, 'sha256': '88343ecedd7c7d492ed460d048f7bc4d4f3768adf1e879a04390f267304e3955'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v3/HANDOFF.json', 'bytes': 1691, 'sha256': 'c8aa214ea6d2a69c64d56862088983242dc8a916b7ec00b189a88338fc317490'}], 'actual_directory': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v3', 'actual_members': ['ALL_ARTIFACTS.json', 'FINAL_REPORT.json', 'HANDOFF.json'], 'source_job': '1a2cb23137e-13a23-27de'}
# Exact current stage, complete587 binding, and PROFILE/index schema alignment; no model computation changes.
V2_COMPLETE_PREDECESSOR={'controls': [{'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v2/AI_SOURCE_IO.py', 'bytes': 56083, 'sha256': '78079587eab79d22854871bfbc62e8e35224c66530e09a8ecfb4e64c9c89c4ae'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v2/CHECK_MODELS_RELOCATED.py', 'bytes': 35199, 'sha256': '351c101c9400cf616823ee6b4e3bd57feab84d7a1b0c544a066a4d0086e850c5'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v2/CONTROL_MANIFEST.json', 'bytes': 5128, 'sha256': 'd863f262f4342cf861632cb56470ab1f55388b9ee420219074a379ed0f3ca97b'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v2/CORE_GROUP_TASK_CURRENT.py', 'bytes': 40188, 'sha256': '8b618ba43b3bc6a2f8a6bd6ff3c0eda4cba7991d8093ef262e00c840cf39a031'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v2/CURRENT_ASSETS.json', 'bytes': 21085, 'sha256': 'ef326037a83161e701757c798b5258121e7b60f6af0f0784977e0b9810d70207'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v2/CURRENT_INPUTS.json', 'bytes': 4422, 'sha256': 'dab75a1c51608605ff696b69417c3702978e4f59a29a6057a33c6c80950b1a05'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v2/CURRENT_PHYSICAL_GATE.py', 'bytes': 169874, 'sha256': 'e14084b9e51018aa703a7d70a27f1bfbc78f10263c5607f78f36f9003546104a'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v2/CURRENT_SOURCE_SUPPORT.py', 'bytes': 22364, 'sha256': '972814dc3a033a4c7c66b5ab732842f59761ea5b6296c48d1a2e9b19b643cbb5'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v2/CURRENT_STATIC_REQUEST.json', 'bytes': 735351, 'sha256': '428c6147e9f40499915e9bfeb181e1031cd253154d498a12bf0b8f82cb45d6a7'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v2/CURRENT_TARGET_INTEGRATION.py', 'bytes': 87748, 'sha256': '5c4d59544a174a7f9951e3b1a07c84e3950d96a85a4598a50146a855d7308580'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v2/FULL_SEMANTIC_CORE_CURRENT.py', 'bytes': 137873, 'sha256': '7b35208a113a484d5ca6934c4f029791d069370e0d1a2c3bf324c717edf391e2'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v2/IO_BINDINGS.json', 'bytes': 422184, 'sha256': '1f3b8743b92e1388f05608ba23b80e7f41b30acbc551f9d5502cd6b589036ddc'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v2/LOCAL_STAGE_ENTRY.py', 'bytes': 4251, 'sha256': 'dce282c3d5cf4eb871511ea4c8b8b8b2e2c8278325f8fad0203daeb95e8ee653'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v2/MODEL_BINDING_CHECK_RELOCATED.py', 'bytes': 11620, 'sha256': 'b8d3109fe32fd895f6eb5ed4675c51269744dfd3959323e353840083227da45e'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v2/MODEL_ENTITY_BINDING.json', 'bytes': 1605, 'sha256': 'bc721710f02edd45c0eb732f214f581e79ab0b7af9ae801e46f7ad2ba90bcde1'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v2/MODEL_ENTITY_RELOCATION.py', 'bytes': 21986, 'sha256': 'd258b92a2c3ef927bf8654b1e9716f16529bf475a66ab65cbf6171215875b987'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v2/ORIGINAL_BINDING_WHOLE_INVERSE.json', 'bytes': 28424, 'sha256': 'eca77aaf5e6af367a7781e70aac9f8f1a3666f23428498d6e2fa200d056fa78f'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v2/ORIGINAL_POSTCHECK_WHOLE_INVERSE.json', 'bytes': 76648, 'sha256': '8e0fb8fe00e31956f74c0d4aca50c11826652ff5a5bf31815c8b23e22202e787'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v2/ORIGINAL_SOURCE_SUPERVISOR.py', 'bytes': 18375, 'sha256': 'ec53d3ccd206f43dd18ad5963678df580b43479f7147e31a7b203f5ee6acdb31'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v2/PAGE_CURSOR_QUERY_GROUP_TASK.py', 'bytes': 26663, 'sha256': '54f2a1e2d6271d2adeb2de1dbcfa22327e2585f987a974f684705162179511b5'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v2/PAGE_CURSOR_QUERY_INPUTS.json', 'bytes': 7000, 'sha256': '992790f9dc4c48d698c0d5bd018a4f04870bd37ba0f62ac365b5e57d2d6cc5d1'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v2/PAGE_CURSOR_QUERY_INTEGRATION.py', 'bytes': 350582, 'sha256': '6337613b90c1cf70a1ffae40c487d18a5d0e0b1ff25a4cb08bee513caf1b5706'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v2/QUERY_ASSET_UNIT_BINDING.json', 'bytes': 17261, 'sha256': '3b0749735962c63dbdaeeac1ab1d40a616d970b6049351cc104b7c7445064368'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v2/RUN_SOURCE_CURRENT.py', 'bytes': 98498, 'sha256': '1a0101cce7f1a2e5f70027e94044633777ab3b0df43e3d3005fe383a54141f7d'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v2/RUN_SOURCE_INPUTS.json', 'bytes': 2282, 'sha256': '5b80119979623740b73db3461b99f4ec61bd1f0da36883d8c2cb68face66df8e'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v2/SOURCE_CURRENT.py', 'bytes': 56887, 'sha256': 'cbd7fa35cffa1cfdf4470dab020cf400fbb01fdfa049ba00d88104520d97b608'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v2/SOURCE_SUPERVISOR_CPU_WEIGHT.py', 'bytes': 18402, 'sha256': '82dd4d30f5b40d4cbe644377eeaa09743bfd2910a19c1ce176ab329ecb9f206b'}], 'failure': [{'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v2/ALL_ARTIFACTS.json', 'bytes': 3182, 'sha256': 'eadced267db877d3b09ed38aac2cec87ac6156cf399c5abfbbe6ed4899ec6786'}, {'bytes': 3518, 'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v2/FINAL_REPORT.json', 'sha256': '60613011fc766320016888d01de40c27dc04b41c53dace838e0843d1df637802'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v2/HANDOFF.json', 'bytes': 1972, 'sha256': '11a6da15392ed102a7c15f5b84c2158d1b9a5ae571bc199a018cfa2dcac44fca'}, {'bytes': 1960, 'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v2/receipts/r56-current110-source147-ci-v1/LAUNCH.json', 'sha256': '79506e8db71e4f1c2ae3c7ca96b1ab450f4c012ab04251869595b8763bfa22fd'}, {'bytes': 5859, 'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v2/receipts/r56-current110-source147-ci-v1/OBSERVED_CGROUP.json', 'sha256': 'd411e117a3729ef7e2903d5ffbc3c1890236012606b82703ee80e1e4e73bffd6'}, {'bytes': 4185, 'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v2/receipts/r56-current110-source147-ci-v1/RECEIPT.json', 'sha256': '2a42566b8140c3ef12ee008f75468bbddd841df230335627cdba9a64e1386fd7'}, {'bytes': 2129, 'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v2/receipts/r56-current110-source147-ci-v1/REQUEST.json', 'sha256': '79598af88a6cd62224c2141b5808e14ebd74de08e7d6369683146898d7479e3c'}, {'bytes': 581, 'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v2/receipts/r56-current110-source147-ci-v1/UNIT_AFTER.json', 'sha256': '731c8972d0c1e77a2d8a3fba7eab39848cdc3143fc3ed7c3739d5757a5dc0958'}, {'bytes': 584, 'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v2/receipts/r56-current110-source147-ci-v1/UNIT_BEFORE.json', 'sha256': '5bc4f17d2663c1c22f33c0382777578a6322381714ef16ba6c1c03dda5fa5abb'}, {'bytes': 0, 'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v2/receipts/r56-current110-source147-ci-v1/stderr.log', 'sha256': 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'}, {'bytes': 594, 'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v2/receipts/r56-current110-source147-ci-v1/stdout.log', 'sha256': '079eb011a1853c98c0ab0bebb2aa1658001fa509c7c7c3bf6903cbcae829630a'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-proposal-v2/HANDOFF.json', 'bytes': 1560, 'sha256': '12fb11a6db428b578061bd2c598c7f5d86646325a94e61cd99649bc5e7c75015'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-proposal-v2/REPORT.json', 'bytes': 3598, 'sha256': '08300c35303e5b72e7c8dabb16abe4388c07ab10eaa3984bf2589185f0c059f9'}], 'actual_directory': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v2', 'actual_members': ['ALL_ARTIFACTS.json', 'FINAL_REPORT.json', 'HANDOFF.json', 'receipts/r56-current110-source147-ci-v1/LAUNCH.json', 'receipts/r56-current110-source147-ci-v1/OBSERVED_CGROUP.json', 'receipts/r56-current110-source147-ci-v1/RECEIPT.json', 'receipts/r56-current110-source147-ci-v1/REQUEST.json', 'receipts/r56-current110-source147-ci-v1/UNIT_AFTER.json', 'receipts/r56-current110-source147-ci-v1/UNIT_BEFORE.json', 'receipts/r56-current110-source147-ci-v1/stderr.log', 'receipts/r56-current110-source147-ci-v1/stdout.log'], 'source_job': '1a2cb163ab4-13a23-2686', 'full_readback': {'bytes': 4919, 'sha256': '1918bd40cd007fd3c8401eca85ad547d0ea28ce5d3d79ce178543f5620f17eca'}}
RETRY_OLD_STAGE=H+"/r56-current110-source147-controls-v1"
RETRY_OLD_INPUT=H+"/r56-current110-source147-inputs-v1"
RETRY_OLD_PROPOSAL=H+"/r56-current110-source147-proposal-v1"
RETRY_OLD_ACTUAL=H+"/r56-current110-source147-actual-v1"
RETRY_STAGE_NAME="r56-current110-source147-ci-v1"
RETRY_UNIT="heptatorch-r47-c188-"+RETRY_STAGE_NAME+"-followupv2.service"
RETRY_FAILURE={"report":dict(path=RETRY_OLD_ACTUAL+"/FINAL_REPORT.json",bytes=2744,sha256="de9414637fcb72eeb06c0e77dcf9774227007e3dd17686d7e440bb059f048d61"),"handoff":dict(path=RETRY_OLD_ACTUAL+"/HANDOFF.json",bytes=1691,sha256="47713f9c7bc7c326c36cea36bfa8fabb5af2dea85339110a887834a8beca37f8")}

def retry_definitions(raw):
 text=raw.decode();return {n.name:ast.get_source_segment(text,n).encode()for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}

def retry_json_changes(before,after,prefix=()):
 if type(before)is dict and type(after)is dict:
  need(set(before)==set(after),"same complete metadata keys")
  return [r for k in sorted(before)for r in retry_json_changes(before[k],after[k],prefix+(k,))]
 if type(before)is list and type(after)is list:
  need(len(before)==len(after),"same complete metadata populations")
  return [r for i,(a,b)in enumerate(zip(before,after))for r in retry_json_changes(a,b,prefix+(i,))]
 return []if before==after else[dict(path=list(prefix),before=before,after=after)]

def retry_metadata_inverse(before,after):
 a,b=parse(before),parse(after);edits=retry_json_changes(a,b);v=copy.deepcopy(a)
 for e in edits:
  p=v
  for k in e["path"][:-1]:p=p[k]
  k=e["path"][-1];need(p[k]==e["before"],"metadata forward leaf");p[k]=copy.deepcopy(e["after"])
 need(v==b,"whole metadata forward")
 for e in reversed(edits):
  p=v
  for k in e["path"][:-1]:p=p[k]
  k=e["path"][-1];need(p[k]==e["after"],"metadata inverse leaf");p[k]=copy.deepcopy(e["before"])
 need(v==a,"whole metadata inverse")
 return dict(before=dict(pin(before),whole_utf8=before.decode()),after=dict(pin(after),whole_utf8=after.decode()),edits=edits,complete_forward_reverse=True)

def retry_relocate(v):
 if type(v)is dict:return{k:retry_relocate(x)for k,x in v.items()}
 if type(v)is list:return[retry_relocate(x)for x in v]
 if type(v)is str:
  for a,b in((RETRY_OLD_STAGE,STAGE),(RETRY_OLD_INPUT,INPUTROOT),(RETRY_OLD_PROPOSAL,PROPOSAL),(RETRY_OLD_ACTUAL,ACTUAL)):
   if v==a or v.startswith(a+"/"):return b+v[len(a):]
 return v

def retry_stage_cli_predicate(stage):
 """Execute the complete original argv construction and precise CLI guard."""
 tree=ast.parse(stage["RUN_SOURCE_CURRENT.py"])
 fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=="bind_inputs")
 nested=next(n for n in fn.body if isinstance(n,ast.FunctionDef)and n.name=="group_root")
 assignment=next(n for n in fn.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=="argv"for t in n.targets))
 checks=[n for n in fn.body if isinstance(n,ast.Expr)and isinstance(n.value,ast.Call)and isinstance(n.value.func,ast.Name)and n.value.func.id=="need"and len(n.value.args)==2 and isinstance(n.value.args[1],ast.Constant)and n.value.args[1].value=="one exact current SOURCE CLI and unchanged original budget"]
 need(len(checks)==1,"one entire original CLI predicate")
 q=parse(stage["RUN_SOURCE_INPUTS.json"]);ci=parse(stage["CURRENT_INPUTS.json"]);s=parse(stage["CURRENT_STATIC_REQUEST.json"])
 group_node=next(n for n in tree.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=="GROUPS"for t in n.targets))
 ns=dict(need=need,Path=Path,UNIT=RETRY_UNIT,GROUPS=ast.literal_eval(group_node.value),LEGACY=Path(ci["legacy_controls"]),ci=ci,here=Path(STAGE),cirow=dict(path=STAGE+"/CURRENT_INPUTS.json",**pin(stage["CURRENT_INPUTS.json"])),c=s["construction"],q=q)
 block=ast.Module(body=[nested,assignment,checks[0]],type_ignores=[]);ast.fix_missing_locations(block)
 exec(compile(block,"<complete original stage CLI predicate>","exec"),ns)
 need(q["stage"]["name"]==RETRY_STAGE_NAME and q["stage"]["unit"]==RETRY_UNIT,"current Query-bound exact stage")
 return dict(stage_name=q["stage"]["name"],unit=q["stage"]["unit"],command=ns["argv"],whole_original_argv_constructor_and_guard_executed=True)

def derive_source147_retry(values,q):
 need(pin(values["metadata/INSTALL_SPEC.json"])==q["predecessor_spec"]==dict(bytes=812016,sha256="35f47ae4721246b9159b98b603316e6f47bc2e27d2d9c6e741a8da0b9562f6eb"),"whole executed predecessor spec")
 old=dict(values);values=dict(values);spec0=parse(values["metadata/INSTALL_SPEC.json"]);manifest0=parse(values["stage/CONTROL_MANIFEST.json"])
 stage={n:values["stage/"+n]for n in set(manifest0["files"])|{"CONTROL_MANIFEST.json"}}
 need(len(stage)==27 and all(pin(stage[n])==p for n,p in manifest0["files"].items()),"all27 actual predecessor controls")
 edits={};metadata={}
 def change(name,a,b,unique=True):
  a,b=a.encode(),b.encode();raw=stage[name];need(a and a!=b and (not unique or raw.count(a)==1),"one exact source change "+name)
  at=raw.index(a);after=raw[:at]+b+raw[at+len(a):]
  need(after[:at]+a+after[at+len(b):]==raw,"whole source inverse")
  edits.setdefault(name,[]).append(dict(offset=at,before=a.decode(),after=b.decode(),whole_before=pin(raw),whole_after=pin(after)));stage[name]=after
 def assignment(name,key,value):
  nodes=[n for n in ast.parse(stage[name]).body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id==key for t in n.targets)]
  need(len(nodes)==1,"exact named declaration");change(name,ast.get_source_segment(stage[name].decode(),nodes[0]),key+"="+repr(value))
 def meta(name,value):
  after=enc(value);metadata[name]=retry_metadata_inverse(stage[name],after);stage[name]=after
 ix=parse(values["inputs/current/SOURCE_INDEX.json"]);total=sum(r["bytes"]for g in("source82","client14","canonical_client14")for r in ix[g].values())
 need(total==32967803 and 111614950-32994456==78620494 and 78620494+total==111588297,"unchanged477 plus exact current110 byte sum")
 need(stage["CURRENT_SOURCE_SUPPORT.py"].count(b"111614950")==2,"two exact stale current587 literals")
 for _ in range(2):change("CURRENT_SOURCE_SUPPORT.py","111614950","111588297",False)
 change("CURRENT_TARGET_INTEGRATION.py",'profile["source_counts"]==dict(functions=4470,blocks=44441,instructions=210404,external_calls=26562,units_planned=64)',
  'profile["source_counts"]==dict(functions=4470,blocks=44441,instructions=210404,units_planned=64) and {k:I[k] for k in K["counts"]}=={k:O[k] for k in K["counts"]}==K["counts"]')
 pins=ast.literal_eval(next(n.value for n in ast.parse(stage["RUN_SOURCE_CURRENT.py"]).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="CONTROL_PINS" for t in n.targets)))
 pins["helper"]=pin(stage["CURRENT_TARGET_INTEGRATION.py"]);assignment("RUN_SOURCE_CURRENT.py","CONTROL_PINS",pins)
 change("AI_SOURCE_IO.py","CI147_INPUT_ROOT="+repr(RETRY_OLD_INPUT),"CI147_INPUT_ROOT="+repr(INPUTROOT))
 values["inputs/CURRENT_LOCATION_ALIASES.json"]=enc(retry_relocate(parse(values["inputs/CURRENT_LOCATION_ALIASES.json"])))
 io=retry_relocate(parse(stage["IO_BINDINGS.json"]));io["current_location_aliases"]=dict(path=INPUTROOT+"/CURRENT_LOCATION_ALIASES.json",**pin(values["inputs/CURRENT_LOCATION_ALIASES.json"]))
 need(io["current_inputs"]==parse(stage["IO_BINDINGS.json"])["current_inputs"],"all1374 current declarations unchanged")
 meta("IO_BINDINGS.json",io)
 for name in("SOURCE_CURRENT.py","RUN_SOURCE_CURRENT.py"):
  fn=next(n for n in ast.parse(stage[name]).body if isinstance(n,ast.FunctionDef)and n.name=="bind_ai_io")
  before=ast.get_source_segment(stage[name].decode(),fn);after=before.replace(RETRY_OLD_STAGE,STAGE)
  for role,file in(("helper_row","AI_SOURCE_IO.py"),("settings_row","IO_BINDINGS.json")):
   nodes=[n for n in fn.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id==role for t in n.targets)]
   need(len(nodes)==1,"exact IO row");a=ast.get_source_segment(stage[name].decode(),nodes[0]).replace(RETRY_OLD_STAGE,STAGE)
   after=after.replace(a,role+"="+repr(dict(path=STAGE+"/"+file,**pin(stage[file]))))
  change(name,before,after)
 change("RUN_SOURCE_CURRENT.py","q[\"stage\"][\"name\"]=='r54-unified-matching-copy-phase64-source-v1'","q[\"stage\"][\"name\"]=="+repr(RETRY_STAGE_NAME))
 assignment("RUN_SOURCE_CURRENT.py","SOURCE_CURRENT",pin(stage["SOURCE_CURRENT.py"]))
 assignment("RUN_SOURCE_CURRENT.py","SUPPORT",pin(stage["CURRENT_SOURCE_SUPPORT.py"]))
 static=retry_relocate(parse(stage["CURRENT_STATIC_REQUEST.json"]));static["helper"]=dict(path=STAGE+"/CURRENT_TARGET_INTEGRATION.py",**pin(stage["CURRENT_TARGET_INTEGRATION.py"]));meta("CURRENT_STATIC_REQUEST.json",static)
 ci=retry_relocate(parse(stage["CURRENT_INPUTS.json"]));ci["modules"]["helper"]=dict(path=STAGE+"/CURRENT_TARGET_INTEGRATION.py",**pin(stage["CURRENT_TARGET_INTEGRATION.py"]))
 for role,name in(("source","SOURCE_CURRENT.py"),("support","CURRENT_SOURCE_SUPPORT.py"),("static_request","CURRENT_STATIC_REQUEST.json")):ci[role]=dict(path=STAGE+"/"+name,**pin(stage[name]))
 meta("CURRENT_INPUTS.json",ci)
 run=retry_relocate(parse(stage["RUN_SOURCE_INPUTS.json"]));run["stage"]["unit"]=RETRY_UNIT;run["io_bindings"]=dict(path=STAGE+"/IO_BINDINGS.json",**pin(stage["IO_BINDINGS.json"]));meta("RUN_SOURCE_INPUTS.json",run)
 manifest=retry_relocate(parse(stage["CONTROL_MANIFEST.json"]));manifest["explicit_io_settings"]=run["io_bindings"];manifest["files"]={n:pin(stage[n])for n in sorted(stage)if n!="CONTROL_MANIFEST.json"};meta("CONTROL_MANIFEST.json",manifest)
 changed={}
 for name,rows in edits.items():
  proofname="STATIC_HELPER_WHOLE_INVERSE.json" if name=="CURRENT_TARGET_INTEGRATION.py" else name+".whole_inverse.json";v=parse(values["proofs/"+proofname]);need(v["after"]["whole_utf8"].encode()==old["stage/"+name],"entire predecessor code chain")
  v["edits"].extend(rows);v["after"]=dict(pin(stage[name]),whole_utf8=stage[name].decode())
  original_defs=retry_definitions(v["before"]["whole_utf8"].encode());new_defs=retry_definitions(stage[name]);old_defs=retry_definitions(old["stage/"+name])
  if "unchanged_complete_definitions"in v:v["unchanged_complete_definitions"]=[n for n in v["unchanged_complete_definitions"]if new_defs.get(n)==original_defs.get(n)]
  changed[name]=[n for n in old_defs if old_defs[n]!=new_defs.get(n)]
  need(replay_inverse(v)[1]==stage[name],"all cumulative complete code inverses");values["proofs/"+proofname]=enc(v)
 for name,relation in metadata.items():
  proofname="STATIC_REQUEST_ENDPOINT_INVERSE.json"if name=="CURRENT_STATIC_REQUEST.json"else name+".whole_inverse.json"
  v=parse(values["proofs/"+proofname]);need(v["after"]["whole_utf8"].encode()==old["stage/"+name],"complete predecessor metadata endpoint")
  v["after"]=dict(pin(stage[name]),whole_utf8=stage[name].decode());v["retry_v4_complete_metadata_inverse"]=relation;values["proofs/"+proofname]=enc(v)
 for name,raw in stage.items():values["stage/"+name]=raw
 launch=retry_relocate(parse(values["metadata/SOURCE_EXECUTION_ARGS.json"]));launch["idempotency_key"]="heptatorch-r56-current110-source147-full-source-v4";values["metadata/SOURCE_EXECUTION_ARGS.json"]=enc(launch)
 spec=copy.deepcopy(spec0)
 for key,value in(("stage",STAGE),("input_root",INPUTROOT),("audit",AUDIT),("proposal",PROPOSAL),("actual",ACTUAL)):spec[key]=value
 for name in spec["outputs"]:
  root=INPUTROOT if name.startswith("inputs/")else STAGE
  spec["outputs"][name]=dict(path=root+"/"+name.split("/",1)[1],**pin(values[name]))
 for c in spec["copies"]:c["output"]=retry_relocate(c["output"])
 spec["source_execution_args"]=launch
 fixed={r["path"]:r for r in spec["fixed_inputs"]}
 extra=[dict(path=RETRY_OLD_STAGE+"/"+n,**pin(old["stage/"+n]))for n in sorted(stage)]+list(RETRY_FAILURE.values())+V2_COMPLETE_PREDECESSOR["controls"]+V2_COMPLETE_PREDECESSOR["failure"]+V3_COMPLETE_PREDECESSOR["controls"]+V3_COMPLETE_PREDECESSOR["failure"]
 for row in extra:
  need(row["path"]not in fixed or fixed[row["path"]]==row,"same complete predecessor input")
  fixed[row["path"]]=row
 spec["fixed_inputs"]=[fixed[p]for p in sorted(fixed)];spec["closed_directories"][RETRY_OLD_STAGE]=sorted(stage);spec["previous_source147_failure"]=copy.deepcopy(RETRY_FAILURE)
 spec["previous_source147_v2_failure"]=copy.deepcopy(V2_COMPLETE_PREDECESSOR)
 spec["closed_directories"][H+"/r56-current110-source147-controls-v2"]=sorted(stage)
 spec["closed_directories"][V2_COMPLETE_PREDECESSOR["actual_directory"]]=V2_COMPLETE_PREDECESSOR["actual_members"]
 spec["previous_source147_v3_failure"]=copy.deepcopy(V3_COMPLETE_PREDECESSOR)
 spec["closed_directories"][H+"/r56-current110-source147-controls-v3"]=sorted(stage)
 spec["closed_directories"][V3_COMPLETE_PREDECESSOR["actual_directory"]]=V3_COMPLETE_PREDECESSOR["actual_members"]
 values["metadata/INSTALL_SPEC.json"]=enc(spec)
 cli=retry_stage_cli_predicate(stage);hits=[]
 for name,raw in stage.items():
  if name.endswith(".py"):
   for n in ast.walk(ast.parse(raw)):
    if isinstance(n,ast.Constant)and type(n.value)is str and n.value=="r54-unified-matching-copy-phase64-source-v1":hits.append([name,n.lineno])
 need(not hits,"no remaining live previous stage-name predicate")
 need(changed=={"CURRENT_SOURCE_SUPPORT.py":["final_extra_reads"],"AI_SOURCE_IO.py":[],"SOURCE_CURRENT.py":["bind_ai_io"],"RUN_SOURCE_CURRENT.py":["bind_inputs","bind_ai_io"],"CURRENT_TARGET_INTEGRATION.py":["ci147_canonical_metadata"]},"only exact intended whole functions change")
 review=dict(schema="heptatorch.current110.source147.exact-profile-retry-derivation.v4",source_result=None,original32_result=None,
  whole_before_spec=pin(old["metadata/INSTALL_SPEC.json"]),whole_after_spec=pin(values["metadata/INSTALL_SPEC.json"]),
  previous_source147_failure=RETRY_FAILURE,previous_source147_v2=V2_COMPLETE_PREDECESSOR,previous_source147_v3=V3_COMPLETE_PREDECESSOR,
  original_Core_Query_22asset_and_supervisor_unit_binding_preserved=True,dead_v2_unit_released_separately_with_complete_original_receipts=True,
  PROFILE_exact_four_counts_and_both_indices_exact_five_counts=True,external_calls_26562_preserved=True,
  all110_HIA_members_and_PROFILE_and_physical_gate_unmodified=True,original_fixed_inputs_retained=len(spec0["fixed_inputs"]),fixed_inputs=len(spec["fixed_inputs"]),original_closed_directories_retained=len(spec0["closed_directories"]),closed_directories=len(spec["closed_directories"]),
  original_all1833_and26_preserved=True,original_current1374_rows_byte_equal=True,original_current1192_subset_preserved=True,
  original_fourteen_limits_and_all_populations_preserved=True,original_SOURCE_180_and_outer420_memory2GiB_unchanged=True,
  old_SOURCE_current110_bytes=32994456,current_SOURCE_current110_bytes=total,unchanged477_bytes=78620494,current587_complete_byte_sum=78620494+total,
  source_edits=edits,metadata_inverses=metadata,changed_complete_definitions=changed,
  unchanged_stage_files=[n for n in sorted(stage)if stage[n]==old["stage/"+n]],
  alias_document_inverse=retry_metadata_inverse(old["inputs/CURRENT_LOCATION_ALIASES.json"],values["inputs/CURRENT_LOCATION_ALIASES.json"]),
  original_SOURCE_launch_inverse=retry_metadata_inverse(old["metadata/SOURCE_EXECUTION_ARGS.json"],values["metadata/SOURCE_EXECUTION_ARGS.json"]),
  stage_cli=cli,stage={n:pin(raw)for n,raw in sorted(stage.items())},old_local_control_checks_retained_as_predecessor_only=True)
 values["proofs/SOURCE147_RETRY_DERIVATION.json"]=enc(review)
 return values,review

def verify_previous_source147_failure(bind,spec):
 rows=spec["previous_source147_failure"];need(rows==RETRY_FAILURE,"two exact actual failed SOURCE originals")
 r=parse(bind(rows["report"]));h=parse(bind(rows["handoff"]))
 expected="FAIL_ACTUAL_CURRENT_C8FD_COMPLETE_SOURCE_AND_ORIGINAL_POPULATIONS"
 need(r["status"]==h["status"]==expected and r["error"]["type"]=="AssertionError"
  and r["error"]["message"]=="one exact current SOURCE CLI and unchanged original budget"
  and r["HIA_interpreter_executed"]is False and r["model_replayed"]is False and r["native_executed"]is False
  and r["full_SOURCE_admission"]is None and h["actual_source"]is None and h["report"]==rows["report"],"preserved genuine failed exact-identity guard")

 v2=spec["previous_source147_v2_failure"];need(v2==V2_COMPLETE_PREDECESSOR,"complete exact actual v2 failure and all27 predecessor controls")
 original={row["path"]:bind(row)for row in v2["failure"]}
 actual=v2["actual_directory"];proposal=H+"/r56-current110-source147-proposal-v2"
 inventory=parse(original[actual+"/ALL_ARTIFACTS.json"])
 need(inventory["count"]==len(inventory["files"])==9 and inventory["bytes"]==sum(r["bytes"]for r in inventory["files"].values())==19410,"whole exact failed v2 receipt population")
 for name,row in inventory["files"].items():need(row==dict(path=actual+"/"+name,**pin(original[actual+"/"+name])),"every original v2 failed artifact entire bytes")
 report=parse(original[proposal+"/REPORT.json"]);handoff=parse(original[proposal+"/HANDOFF.json"])
 need(report["status"]==handoff["status"]=="FAIL_CURRENT_C8FD_FULL_PHYSICAL_SOURCE_AND_ORIGINAL_POPULATIONS" and report["error"]["type"]=="AssertionError" and report["error"]["message"]=="all actual source147 counts","exact genuine source147 v2 schema failure")
 need(handoff["report"]==dict(path=proposal+"/REPORT.json",**pin(original[proposal+"/REPORT.json"])),"whole failed proposal report handoff")
 receipt=parse(original[actual+"/receipts/r56-current110-source147-ci-v1/RECEIPT.json"])
 need(receipt["exit_code"]==1 and receipt["output_complete"]is True and receipt["observation_check"]is True and receipt["supervisor_timeout"]is False and receipt["error"]is None and receipt["timeout_seconds"]==180 and receipt["memory_max_bytes"]==2147483648,"genuine non-timeout failed complete original SOURCE")
 need(receipt["unit"]=="heptatorch-r47-c188-r56-current110-source147-ci-v1-followupv2.service","exact old v2 unit retained distinct from new v3 unit")
 outer=parse(original[actual+"/FINAL_REPORT.json"])
 need(outer["status"]==expected and outer["full_SOURCE_admission"]is None and outer["native_executed"]is False,"failed SOURCE cannot transfer qualification")

 v3=spec["previous_source147_v3_failure"];need(v3==V3_COMPLETE_PREDECESSOR,"entire exact original v3 failure and all27 controls")
 v3raw={r["path"]:bind(r)for r in v3["failure"]};actual=v3["actual_directory"]
 report=parse(v3raw[actual+"/FINAL_REPORT.json"]);handoff=parse(v3raw[actual+"/HANDOFF.json"]);inventory=parse(v3raw[actual+"/ALL_ARTIFACTS.json"])
 need(report["status"]==handoff["status"]==expected and report["error"]["type"]=="AssertionError" and report["error"]["message"]=="whole current five-group binding and physical runtime","genuine v3 prelaunch unit-binding failure retained")
 need(report["full_SOURCE_admission"]is None and report["HIA_interpreter_executed"]is False and report["model_replayed"]is False and report["native_executed"]is False,"no v3 SOURCE execution or inherited qualification")
 need(inventory["count"]==1 and inventory["files"]=={"FINAL_REPORT.json":dict(path=actual+"/FINAL_REPORT.json",**pin(v3raw[actual+"/FINAL_REPORT.json"]))} and inventory["bytes"]==len(v3raw[actual+"/FINAL_REPORT.json"]),"complete v3 single failed artifact population")
 need(handoff["report"]==inventory["files"]["FINAL_REPORT.json"],"whole actual v3 report handoff")

def main():
 a=argparse.ArgumentParser();a.add_argument("--request",required=True);a.add_argument("--request-sha256",required=True);args=a.parse_args()
 started=time.monotonic_ns();cpu=time.process_time_ns();resource.setrlimit(resource.RLIMIT_CPU,(15,15));signal.alarm(30)
 raw=Path(args.request).read_bytes();need(hashlib.sha256(raw).hexdigest()==args.request_sha256,"entire launch-bound request")
 q=parse(raw);need(q["schema"]=="heptatorch.current110.source147.materialization-request.v1"and q["resource"]==RESOURCE,"fixed installation request and original budget")
 need(q["controller"]["path"]==__file__,"actual unchanged controller locator")
 inputs={};calls=[]
 def bind(r):
  r=file_row(r);b,s=read(r);before=inputs.get(r["path"]);need(before is None or before==dict(row=r,stat=s),"all repeated full input descriptors unchanged")
  inputs[r["path"]]=dict(row=r,stat=s);calls.append(dict(row=r,stat=s,whole_read=True));return b
 bind(dict(path=args.request,**pin(raw)));bind(q["controller"])
 parts=[bind(r)for r in q["bundle_parts"]];values=decode_bundle(parts,q);values,retry_review=derive_source147_retry(values,q);need(pin(enc(retry_review))==q["retry_derivation"],"entire deterministic retry derivation");del parts;gc.collect()
 spec,review=preflight(values,q);review["retry_derivation"]=q["retry_derivation"]
 roots=[Path(x)for x in(STAGE,INPUTROOT,AUDIT,PROPOSAL,ACTUAL,STAGE+".staging",INPUTROOT+".staging")]
 need(len(set(roots))==len(roots)and all(not p.exists()and not p.is_symlink()for p in roots),"all seven isolated outputs initially absent")
 stable_directory(H);audit=Path(AUDIT);audit.mkdir();put(audit/"REQUEST.original.json",raw)
 phase="all fixed original and current input bytes";report=None;failed_inputs=[]
 try:
  first=[]
  for r in spec["fixed_inputs"]:
   try:bind(r);first.append(inputs[r["path"]])
   except (OSError,AssertionError)as error:failed_inputs.append(dict(row=r,error_type=type(error).__name__,error=str(error)))
  need(not failed_inputs,"complete fixed-input census has "+str(len(failed_inputs))+" exact failures")
  inventories={p:inventory(p,names)for p,names in spec["closed_directories"].items()}
  verify_previous_source147_failure(bind,spec)
  query=parse(bind(spec["query_materialization_report"]))
  need(query["schema"]=="r54.c8fd.query-source-materialization.report.v1"and query["status"]=="PASS_COMPLETE_CURRENT_QUERY_SOURCE_CONTROL_MATERIALIZATION_ONLY"
   and query["asset_binding"]==spec["query_binding"]and len(query["written_files"])==27 and len(query["AST"])==8
   and query["full_SOURCE_admission"]is None,"actual full Query147 materialization remains distinct from SOURCE")
  for p in("metadata/INSTALL_SPEC.json","metadata/SOURCE_EXECUTION_ARGS.json"):put(audit/Path(p).name,values[p])
  phase="prevalidated create-only inputs and controls"
  instaging=Path(INPUTROOT+".staging");staging=Path(STAGE+".staging");instaging.mkdir();staging.mkdir()
  for name,r in spec["outputs"].items():
   root=instaging if name.startswith("inputs/")else staging;target=root/name.split("/",1)[1]
   put(target,values[name])
  for c in spec["copies"]:
   b=bind(c["source"]);need(pin(b)==ident(c["output"]),"complete exact byte-copy donor");put(instaging/Path(c["output"]["path"]).relative_to(INPUTROOT),b)
  expected_inputs=sorted([str(Path(r["path"]).relative_to(INPUTROOT))for name,r in spec["outputs"].items()if name.startswith("inputs/")]+[str(Path(c["output"]["path"]).relative_to(INPUTROOT))for c in spec["copies"]])
  expected_stage=sorted(Path(r["path"]).name for name,r in spec["outputs"].items()if name.startswith("stage/"))
  inventory(instaging,expected_inputs);inventory(staging,expected_stage)
  phase="all original fixed inputs and directories unchanged before publication"
  for r in spec["fixed_inputs"]:bind(r)
  for p,names in spec["closed_directories"].items():need(inventory(p,names)==inventories[p],"all fixed real directory memberships unchanged")
  publish_directory(instaging,INPUTROOT);publish_directory(staging,STAGE)
  phase="all actual whole outputs read back"
  outputs=[]
  for name,r in spec["outputs"].items():
   actual,s=read(r);need(actual==values[name],"all published payload bytes exact");outputs.append(dict(name=name,row=r,stat=s,entire_bytes_equal=True))
  for c in spec["copies"]:
   actual,s=read(c["output"]);need(pin(actual)==ident(c["source"]),"complete original byte-copy output");outputs.append(dict(name="copy/"+Path(c["output"]["path"]).name,row=c["output"],stat=s,entire_bytes_equal=True))
  inventory(INPUTROOT,expected_inputs);inventory(STAGE,expected_stage)
  for name,body in values.items():
   if name.startswith("proofs/"):put(audit/name,body)
  report=dict(schema="heptatorch.current110.source147.materialization-report.v1",status="PASS_COMPLETE_SOURCE147_CONTROLS_MATERIALIZED_ONLY",
   controller=q["controller"],request=dict(path=args.request,**pin(raw)),resource=RESOURCE,
   original_SOURCE_resource=dict(timeout_seconds=180,memory_max_bytes=2147483648),original_outer_resource=dict(timeout_seconds=420,memory_max_bytes=2147483648,nice=19),
   complete_preflight=review,all_input_calls=calls,all_unique_input_records=[inputs[p]for p in sorted(inputs)],
   all_fixed_before_records=first,complete_existing_directory_memberships=inventories,published_outputs=outputs,
   exact_output_directories={INPUTROOT:expected_inputs,STAGE:expected_stage},
   source_execution_args=dict(path=AUDIT+"/SOURCE_EXECUTION_ARGS.json",**pin(values["metadata/SOURCE_EXECUTION_ARGS.json"])),
   failure_atomic_executable_stage=True,all_original1833_inputs_preserved=True,all_original26_closures_preserved=True,
   all_original1192_reader_rows_preserved=True,source_executed=False,model_executed=False,native_executed=False,
   full_SOURCE_admission=None,original32_admission=None,elapsed_ns=time.monotonic_ns()-started,cpu_ns=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
  rb=enc(report);rr=put(audit/"REPORT.json",rb);zr=put(audit/"REPORT.json.zlib",zlib.compress(rb,9))
  handoff=dict(schema="heptatorch.current110.source147.materialization-handoff.v1",status=report["status"],report=rr,report_compressed=zr,
   source_execution_args=report["source_execution_args"],stage=STAGE,input_root=INPUTROOT,source_stage_files=27,total_output_files=len(outputs),
   all_original1833_inputs_preserved=True,all_original26_closures_preserved=True,full_SOURCE_admission=None,original32_admission=None)
  hr=put(audit/"HANDOFF.json",enc(handoff));signal.alarm(0);print(json.dumps(dict(status=report["status"],report=rr,report_compressed=zr,handoff=hr),sort_keys=True))
 except BaseException as error:
  failure=dict(schema="heptatorch.current110.source147.materialization-failure.v1",status="FAIL_SOURCE147_MATERIALIZATION_ONLY",phase=phase,
   error_type=type(error).__name__,error=str(error),resource=RESOURCE,all_completed_input_calls=calls,complete_failed_fixed_inputs=failed_inputs,
   stage_exists=Path(STAGE).exists(),inputs_exist=Path(INPUTROOT).exists(),audit=AUDIT,full_SOURCE_admission=None,
   original32_admission=None,elapsed_ns=time.monotonic_ns()-started,cpu_ns=time.process_time_ns()-cpu)
  try:put(audit/"FAILURE.json",enc(failure))
  except BaseException:pass
  raise
if __name__=="__main__":main()
