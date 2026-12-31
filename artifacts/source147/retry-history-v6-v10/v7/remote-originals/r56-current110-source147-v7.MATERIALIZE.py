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
STAGE=H+"/r56-current110-source147-controls-v7"
INPUTROOT=H+"/r56-current110-source147-inputs-v7"
AUDIT=H+"/r56-current110-source147-materialization-v7"
PROPOSAL=H+"/r56-current110-source147-proposal-v7"
ACTUAL=H+"/r56-current110-source147-actual-v7"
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
V6_COMPLETE_PREDECESSOR={'controls': [{'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v6/AI_SOURCE_IO.py', 'bytes': 56083, 'sha256': 'a6fb27dbed2d1056c617acf73d9516bc433a01a6fc87ec72af5af61ae1627453'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v6/CHECK_MODELS_RELOCATED.py', 'bytes': 35199, 'sha256': '351c101c9400cf616823ee6b4e3bd57feab84d7a1b0c544a066a4d0086e850c5'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v6/CONTROL_MANIFEST.json', 'bytes': 5128, 'sha256': '4d8652dae6a82c311d53696a5fced4de2cc84eab918ba9ae4825625e7c4a74eb'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v6/CORE_GROUP_TASK_CURRENT.py', 'bytes': 40188, 'sha256': '8b618ba43b3bc6a2f8a6bd6ff3c0eda4cba7991d8093ef262e00c840cf39a031'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v6/CURRENT_ASSETS.json', 'bytes': 21085, 'sha256': 'ef326037a83161e701757c798b5258121e7b60f6af0f0784977e0b9810d70207'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v6/CURRENT_INPUTS.json', 'bytes': 4422, 'sha256': 'e7437ea6c268f95cc7f374fbe0bd6450591109098edc077faa7002160998b6fd'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v6/CURRENT_PHYSICAL_GATE.py', 'bytes': 169874, 'sha256': 'e14084b9e51018aa703a7d70a27f1bfbc78f10263c5607f78f36f9003546104a'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v6/CURRENT_SOURCE_SUPPORT.py', 'bytes': 22364, 'sha256': '972814dc3a033a4c7c66b5ab732842f59761ea5b6296c48d1a2e9b19b643cbb5'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v6/CURRENT_STATIC_REQUEST.json', 'bytes': 735351, 'sha256': '206dc0f983066f69bde1b7c96871657b8f28ec7a16b949dd9cc57d38b61cd62a'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v6/CURRENT_TARGET_INTEGRATION.py', 'bytes': 87805, 'sha256': '2d43673afdc215f078b7cc823b8fd62eeed5ca250530e7b5db8f1ed9a05c0b97'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v6/FULL_SEMANTIC_CORE_CURRENT.py', 'bytes': 137873, 'sha256': '7b35208a113a484d5ca6934c4f029791d069370e0d1a2c3bf324c717edf391e2'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v6/IO_BINDINGS.json', 'bytes': 422184, 'sha256': '0410d6957c611f39b958b289f256692fbb288115e8dbfc9b84b6e45b9a17600e'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v6/LOCAL_STAGE_ENTRY.py', 'bytes': 4251, 'sha256': 'dce282c3d5cf4eb871511ea4c8b8b8b2e2c8278325f8fad0203daeb95e8ee653'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v6/MODEL_BINDING_CHECK_RELOCATED.py', 'bytes': 11620, 'sha256': 'b8d3109fe32fd895f6eb5ed4675c51269744dfd3959323e353840083227da45e'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v6/MODEL_ENTITY_BINDING.json', 'bytes': 1635, 'sha256': 'c023a608f01d57b46cab367ccaf454fdef468df35596271f3d4d868c53be9fa6'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v6/MODEL_ENTITY_RELOCATION.py', 'bytes': 21986, 'sha256': 'd258b92a2c3ef927bf8654b1e9716f16529bf475a66ab65cbf6171215875b987'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v6/ORIGINAL_BINDING_WHOLE_INVERSE.json', 'bytes': 28424, 'sha256': 'eca77aaf5e6af367a7781e70aac9f8f1a3666f23428498d6e2fa200d056fa78f'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v6/ORIGINAL_POSTCHECK_WHOLE_INVERSE.json', 'bytes': 76648, 'sha256': '8e0fb8fe00e31956f74c0d4aca50c11826652ff5a5bf31815c8b23e22202e787'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v6/ORIGINAL_SOURCE_SUPERVISOR.py', 'bytes': 18375, 'sha256': 'ec53d3ccd206f43dd18ad5963678df580b43479f7147e31a7b203f5ee6acdb31'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v6/PAGE_CURSOR_QUERY_GROUP_TASK.py', 'bytes': 26663, 'sha256': '54f2a1e2d6271d2adeb2de1dbcfa22327e2585f987a974f684705162179511b5'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v6/PAGE_CURSOR_QUERY_INPUTS.json', 'bytes': 7000, 'sha256': '992790f9dc4c48d698c0d5bd018a4f04870bd37ba0f62ac365b5e57d2d6cc5d1'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v6/PAGE_CURSOR_QUERY_INTEGRATION.py', 'bytes': 350582, 'sha256': '6337613b90c1cf70a1ffae40c487d18a5d0e0b1ff25a4cb08bee513caf1b5706'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v6/QUERY_ASSET_UNIT_BINDING.json', 'bytes': 17261, 'sha256': '3b0749735962c63dbdaeeac1ab1d40a616d970b6049351cc104b7c7445064368'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v6/RUN_SOURCE_CURRENT.py', 'bytes': 98498, 'sha256': 'e3e3179931b0e6fd822b7a473593141d575f74379b684a311ab9c8048db9f1eb'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v6/RUN_SOURCE_INPUTS.json', 'bytes': 2282, 'sha256': '8d2221fac71ef781baef30f9caa5ad5fa63170d0310818eae5b3a94e5949485b'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v6/SOURCE_CURRENT.py', 'bytes': 57080, 'sha256': '2e43b89e631a34c33457fe1267ee5e6ab3dfbaebd80251db5fe570d2c92b3a5f'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v6/SOURCE_SUPERVISOR_CPU_WEIGHT.py', 'bytes': 18402, 'sha256': '82dd4d30f5b40d4cbe644377eeaa09743bfd2910a19c1ce176ab329ecb9f206b'}], 'failure': [{'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v6/HANDOFF.json', 'bytes': 1972, 'sha256': '063fe5c472c1b03fe1cdae37337b3e1fc2685fc6d3a88dc47594d5ec612a3fdc'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v6/ALL_ARTIFACTS.json', 'bytes': 3183, 'sha256': 'c8cb5e4d0fca405519ddfe6bf0cf9a69650926b98178f1ca2284e38f6dc68e7c'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v6/FINAL_REPORT.json', 'bytes': 3518, 'sha256': '695dae2372258a8f69c83d4c2fee88f8a0f6f301d5c587249d9ab83002813376'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v6/receipts/r56-current110-source147-ci-v1/LAUNCH.json', 'bytes': 1960, 'sha256': '1489bb02d6524e943e38f3ac950225033c56bd08b9cb5cf091e847353c69eea3'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v6/receipts/r56-current110-source147-ci-v1/REQUEST.json', 'bytes': 2129, 'sha256': '57b9fa72a4f64ca7d751a3413e1cf99344ab95abfe1bcb3b131bfae9c9db6219'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v6/receipts/r56-current110-source147-ci-v1/UNIT_BEFORE.json', 'bytes': 584, 'sha256': '5bc4f17d2663c1c22f33c0382777578a6322381714ef16ba6c1c03dda5fa5abb'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v6/receipts/r56-current110-source147-ci-v1/UNIT_AFTER.json', 'bytes': 581, 'sha256': '731c8972d0c1e77a2d8a3fba7eab39848cdc3143fc3ed7c3739d5757a5dc0958'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v6/receipts/r56-current110-source147-ci-v1/RECEIPT.json', 'bytes': 4184, 'sha256': '40470b9f57608d867d46ff12f827c4a0e83f681743140e0695ea2f8d543efabd'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v6/receipts/r56-current110-source147-ci-v1/OBSERVED_CGROUP.json', 'bytes': 5849, 'sha256': '3213dadb093a9a5d507dc4b2be3e4e285d558a530906da371286606d21f6b259'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v6/receipts/r56-current110-source147-ci-v1/stdout.log', 'bytes': 2196, 'sha256': '55f2c094a62f88d70c8f0eea69b2eb554312fe54cb526fc0f5f79ab082418217'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v6/receipts/r56-current110-source147-ci-v1/stderr.log', 'bytes': 0, 'sha256': 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-proposal-v6/REPORT.json', 'bytes': 7700, 'sha256': '0d885a0835e3768df37b52b2c240bf8801411c5a9f644343e8789842500fdfea'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-proposal-v6/HANDOFF.json', 'bytes': 1937, 'sha256': '67518c44b0bfb1f92f12ddb938c71d8a21151de3157e4ab9737bb6efb0314a35'}], 'actual_directory': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v6', 'actual_members': ['ALL_ARTIFACTS.json', 'FINAL_REPORT.json', 'HANDOFF.json', 'receipts/r56-current110-source147-ci-v1/LAUNCH.json', 'receipts/r56-current110-source147-ci-v1/OBSERVED_CGROUP.json', 'receipts/r56-current110-source147-ci-v1/RECEIPT.json', 'receipts/r56-current110-source147-ci-v1/REQUEST.json', 'receipts/r56-current110-source147-ci-v1/UNIT_AFTER.json', 'receipts/r56-current110-source147-ci-v1/UNIT_BEFORE.json', 'receipts/r56-current110-source147-ci-v1/stderr.log', 'receipts/r56-current110-source147-ci-v1/stdout.log'], 'source_job': '1a2cb7508b3-13a23-30f4'}
V5_COMPLETE_PREDECESSOR={'controls': [{'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v5/AI_SOURCE_IO.py', 'bytes': 56083, 'sha256': '4ca901b659d0b712795530d105a4437d27685a83f680d6d0db417d4528ac4cdf'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v5/CHECK_MODELS_RELOCATED.py', 'bytes': 35199, 'sha256': '351c101c9400cf616823ee6b4e3bd57feab84d7a1b0c544a066a4d0086e850c5'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v5/CONTROL_MANIFEST.json', 'bytes': 5128, 'sha256': 'a3872ce14db3db3829bcfc01213fc523b414dc79d3325311dfa6a295c0807c79'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v5/CORE_GROUP_TASK_CURRENT.py', 'bytes': 40188, 'sha256': '8b618ba43b3bc6a2f8a6bd6ff3c0eda4cba7991d8093ef262e00c840cf39a031'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v5/CURRENT_ASSETS.json', 'bytes': 21085, 'sha256': 'ef326037a83161e701757c798b5258121e7b60f6af0f0784977e0b9810d70207'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v5/CURRENT_INPUTS.json', 'bytes': 4422, 'sha256': '86b836162730ac523bf680c0a7d17da426540cb4f459f10dd4f5b8ade28b9291'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v5/CURRENT_PHYSICAL_GATE.py', 'bytes': 169874, 'sha256': 'e14084b9e51018aa703a7d70a27f1bfbc78f10263c5607f78f36f9003546104a'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v5/CURRENT_SOURCE_SUPPORT.py', 'bytes': 22364, 'sha256': '972814dc3a033a4c7c66b5ab732842f59761ea5b6296c48d1a2e9b19b643cbb5'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v5/CURRENT_STATIC_REQUEST.json', 'bytes': 735351, 'sha256': 'e5ce47f11cdcf9fb0fbb56b04e8c8c653202bb52f8896b1ed2e5810bf9956dce'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v5/CURRENT_TARGET_INTEGRATION.py', 'bytes': 87805, 'sha256': '2d43673afdc215f078b7cc823b8fd62eeed5ca250530e7b5db8f1ed9a05c0b97'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v5/FULL_SEMANTIC_CORE_CURRENT.py', 'bytes': 137873, 'sha256': '7b35208a113a484d5ca6934c4f029791d069370e0d1a2c3bf324c717edf391e2'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v5/IO_BINDINGS.json', 'bytes': 422184, 'sha256': 'bc2e9ab604aa54135042496263c583385ea57c4f857a8a27bb8a7de65639ae71'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v5/LOCAL_STAGE_ENTRY.py', 'bytes': 4251, 'sha256': 'dce282c3d5cf4eb871511ea4c8b8b8b2e2c8278325f8fad0203daeb95e8ee653'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v5/MODEL_BINDING_CHECK_RELOCATED.py', 'bytes': 11620, 'sha256': 'b8d3109fe32fd895f6eb5ed4675c51269744dfd3959323e353840083227da45e'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v5/MODEL_ENTITY_BINDING.json', 'bytes': 1635, 'sha256': 'c023a608f01d57b46cab367ccaf454fdef468df35596271f3d4d868c53be9fa6'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v5/MODEL_ENTITY_RELOCATION.py', 'bytes': 21986, 'sha256': 'd258b92a2c3ef927bf8654b1e9716f16529bf475a66ab65cbf6171215875b987'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v5/ORIGINAL_BINDING_WHOLE_INVERSE.json', 'bytes': 28424, 'sha256': 'eca77aaf5e6af367a7781e70aac9f8f1a3666f23428498d6e2fa200d056fa78f'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v5/ORIGINAL_POSTCHECK_WHOLE_INVERSE.json', 'bytes': 76648, 'sha256': '8e0fb8fe00e31956f74c0d4aca50c11826652ff5a5bf31815c8b23e22202e787'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v5/ORIGINAL_SOURCE_SUPERVISOR.py', 'bytes': 18375, 'sha256': 'ec53d3ccd206f43dd18ad5963678df580b43479f7147e31a7b203f5ee6acdb31'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v5/PAGE_CURSOR_QUERY_GROUP_TASK.py', 'bytes': 26663, 'sha256': '54f2a1e2d6271d2adeb2de1dbcfa22327e2585f987a974f684705162179511b5'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v5/PAGE_CURSOR_QUERY_INPUTS.json', 'bytes': 7000, 'sha256': '992790f9dc4c48d698c0d5bd018a4f04870bd37ba0f62ac365b5e57d2d6cc5d1'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v5/PAGE_CURSOR_QUERY_INTEGRATION.py', 'bytes': 350582, 'sha256': '6337613b90c1cf70a1ffae40c487d18a5d0e0b1ff25a4cb08bee513caf1b5706'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v5/QUERY_ASSET_UNIT_BINDING.json', 'bytes': 17261, 'sha256': '3b0749735962c63dbdaeeac1ab1d40a616d970b6049351cc104b7c7445064368'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v5/RUN_SOURCE_CURRENT.py', 'bytes': 98498, 'sha256': '976fde0e89fb71d3ca35013e71e6999d5ab7d86e7c1c038fbbd0c54f184bf9b8'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v5/RUN_SOURCE_INPUTS.json', 'bytes': 2282, 'sha256': '502c3177ae40cd0994e03ec613eaf17bbe3f7ff95377bceb306f87c05d7c8c4c'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v5/SOURCE_CURRENT.py', 'bytes': 56887, 'sha256': '32f7e8580444667e7418f46bd8f15b333bfa004173ef19d697e89d56c103a9de'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v5/SOURCE_SUPERVISOR_CPU_WEIGHT.py', 'bytes': 18402, 'sha256': '82dd4d30f5b40d4cbe644377eeaa09743bfd2910a19c1ce176ab329ecb9f206b'}], 'failure': [{'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v5/HANDOFF.json', 'bytes': 1972, 'sha256': 'eaa212c2ff514056b8058ef214a94d5c6e4f9cac55ddf7d257a4fd38884984c3'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v5/ALL_ARTIFACTS.json', 'bytes': 3183, 'sha256': 'e92d52de30418e44ddb86c19a0c87e5022ddf2a3f92c674bab2fe08613ce05c0'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v5/FINAL_REPORT.json', 'bytes': 3518, 'sha256': 'bbdfe6242afd27bc847b68c1a0c142447c13cb23bb5eef494352d3f1e62eb6c9'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v5/receipts/r56-current110-source147-ci-v1/LAUNCH.json', 'bytes': 1960, 'sha256': '41db05b3f2f9b08da9009e6300534c82a8f63cd6dc2d531488ac565b45299239'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v5/receipts/r56-current110-source147-ci-v1/REQUEST.json', 'bytes': 2129, 'sha256': '090d99f6a1285385aa5a3a730366bf53f3dd3f607589d155c65c92c27af7ffed'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v5/receipts/r56-current110-source147-ci-v1/UNIT_BEFORE.json', 'bytes': 584, 'sha256': '5bc4f17d2663c1c22f33c0382777578a6322381714ef16ba6c1c03dda5fa5abb'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v5/receipts/r56-current110-source147-ci-v1/UNIT_AFTER.json', 'bytes': 581, 'sha256': '731c8972d0c1e77a2d8a3fba7eab39848cdc3143fc3ed7c3739d5757a5dc0958'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v5/receipts/r56-current110-source147-ci-v1/RECEIPT.json', 'bytes': 4184, 'sha256': '71b21b1bc18a8e89e1ea984f3893b4818ce5a44c966aebeb8b6b53dc40685dd8'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v5/receipts/r56-current110-source147-ci-v1/OBSERVED_CGROUP.json', 'bytes': 5849, 'sha256': 'b6d0109bf3b1bc2feff42ba8e7fbf7d0d295151d8ba714083e2082b0f516b407'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v5/receipts/r56-current110-source147-ci-v1/stdout.log', 'bytes': 2196, 'sha256': 'dfc765b9013d5d70548d862e4d3ea49b3bb3c1509a9e9f13e2e634325d4fb7c2'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v5/receipts/r56-current110-source147-ci-v1/stderr.log', 'bytes': 0, 'sha256': 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-proposal-v5/REPORT.json', 'bytes': 8336, 'sha256': 'b5124a9244858301d7141059bf8106852fb5ee5470f90f80db2509cfaf9c18ee'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-proposal-v5/HANDOFF.json', 'bytes': 1937, 'sha256': '1cab8acc67da945e3b2857f0d277a0ac608b58ed2f5bd6b4e52c6255a0126cec'}], 'actual_directory': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v5', 'actual_members': ['ALL_ARTIFACTS.json', 'FINAL_REPORT.json', 'HANDOFF.json', 'receipts/r56-current110-source147-ci-v1/LAUNCH.json', 'receipts/r56-current110-source147-ci-v1/OBSERVED_CGROUP.json', 'receipts/r56-current110-source147-ci-v1/RECEIPT.json', 'receipts/r56-current110-source147-ci-v1/REQUEST.json', 'receipts/r56-current110-source147-ci-v1/UNIT_AFTER.json', 'receipts/r56-current110-source147-ci-v1/UNIT_BEFORE.json', 'receipts/r56-current110-source147-ci-v1/stderr.log', 'receipts/r56-current110-source147-ci-v1/stdout.log'], 'source_job': '1a2cb5d257e-13a23-2e1c'}
V4_COMPLETE_PREDECESSOR={'controls': [{'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v4/AI_SOURCE_IO.py', 'bytes': 56083, 'sha256': 'd835033a3b7ece6e720c980fd14a7f1ba525c376d5f6f40518854574638c4fab'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v4/CHECK_MODELS_RELOCATED.py', 'bytes': 35199, 'sha256': '351c101c9400cf616823ee6b4e3bd57feab84d7a1b0c544a066a4d0086e850c5'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v4/CONTROL_MANIFEST.json', 'bytes': 5128, 'sha256': '3f2534d0a6b1e8a8f638a59c772a7236530a7dd8714b51555ae59d8a9ba598b6'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v4/CORE_GROUP_TASK_CURRENT.py', 'bytes': 40188, 'sha256': '8b618ba43b3bc6a2f8a6bd6ff3c0eda4cba7991d8093ef262e00c840cf39a031'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v4/CURRENT_ASSETS.json', 'bytes': 21085, 'sha256': 'ef326037a83161e701757c798b5258121e7b60f6af0f0784977e0b9810d70207'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v4/CURRENT_INPUTS.json', 'bytes': 4422, 'sha256': '757fd016742a7ceed4a40ef679e470f1d394b589dc1ebd7695d763c6aa3d2112'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v4/CURRENT_PHYSICAL_GATE.py', 'bytes': 169874, 'sha256': 'e14084b9e51018aa703a7d70a27f1bfbc78f10263c5607f78f36f9003546104a'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v4/CURRENT_SOURCE_SUPPORT.py', 'bytes': 22364, 'sha256': '972814dc3a033a4c7c66b5ab732842f59761ea5b6296c48d1a2e9b19b643cbb5'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v4/CURRENT_STATIC_REQUEST.json', 'bytes': 735351, 'sha256': 'a65c1c8c92fbc37d68feb33c605feae18ee3adcc1a70d71f37e7a7e090530820'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v4/CURRENT_TARGET_INTEGRATION.py', 'bytes': 87805, 'sha256': '2d43673afdc215f078b7cc823b8fd62eeed5ca250530e7b5db8f1ed9a05c0b97'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v4/FULL_SEMANTIC_CORE_CURRENT.py', 'bytes': 137873, 'sha256': '7b35208a113a484d5ca6934c4f029791d069370e0d1a2c3bf324c717edf391e2'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v4/IO_BINDINGS.json', 'bytes': 422184, 'sha256': 'ca93e7a4654221fec51353104960f6f31d5966869e5b4af6c6c5eff25fb083a2'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v4/LOCAL_STAGE_ENTRY.py', 'bytes': 4251, 'sha256': 'dce282c3d5cf4eb871511ea4c8b8b8b2e2c8278325f8fad0203daeb95e8ee653'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v4/MODEL_BINDING_CHECK_RELOCATED.py', 'bytes': 11620, 'sha256': 'b8d3109fe32fd895f6eb5ed4675c51269744dfd3959323e353840083227da45e'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v4/MODEL_ENTITY_BINDING.json', 'bytes': 1605, 'sha256': 'bc721710f02edd45c0eb732f214f581e79ab0b7af9ae801e46f7ad2ba90bcde1'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v4/MODEL_ENTITY_RELOCATION.py', 'bytes': 21986, 'sha256': 'd258b92a2c3ef927bf8654b1e9716f16529bf475a66ab65cbf6171215875b987'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v4/ORIGINAL_BINDING_WHOLE_INVERSE.json', 'bytes': 28424, 'sha256': 'eca77aaf5e6af367a7781e70aac9f8f1a3666f23428498d6e2fa200d056fa78f'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v4/ORIGINAL_POSTCHECK_WHOLE_INVERSE.json', 'bytes': 76648, 'sha256': '8e0fb8fe00e31956f74c0d4aca50c11826652ff5a5bf31815c8b23e22202e787'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v4/ORIGINAL_SOURCE_SUPERVISOR.py', 'bytes': 18375, 'sha256': 'ec53d3ccd206f43dd18ad5963678df580b43479f7147e31a7b203f5ee6acdb31'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v4/PAGE_CURSOR_QUERY_GROUP_TASK.py', 'bytes': 26663, 'sha256': '54f2a1e2d6271d2adeb2de1dbcfa22327e2585f987a974f684705162179511b5'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v4/PAGE_CURSOR_QUERY_INPUTS.json', 'bytes': 7000, 'sha256': '992790f9dc4c48d698c0d5bd018a4f04870bd37ba0f62ac365b5e57d2d6cc5d1'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v4/PAGE_CURSOR_QUERY_INTEGRATION.py', 'bytes': 350582, 'sha256': '6337613b90c1cf70a1ffae40c487d18a5d0e0b1ff25a4cb08bee513caf1b5706'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v4/QUERY_ASSET_UNIT_BINDING.json', 'bytes': 17261, 'sha256': '3b0749735962c63dbdaeeac1ab1d40a616d970b6049351cc104b7c7445064368'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v4/RUN_SOURCE_CURRENT.py', 'bytes': 98498, 'sha256': '6af69d2a10bc94ebec03a3b0dff2a0f99987201cd45b074203840cce528a2e04'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v4/RUN_SOURCE_INPUTS.json', 'bytes': 2282, 'sha256': 'd307ba7e6de507b5dc68a4b07c328b0bdb2dd2b5e83897a47b91b6b56db1e5e8'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v4/SOURCE_CURRENT.py', 'bytes': 56887, 'sha256': '8e9313a47e070fe7c926f2412a352f0c99086a1d5215954053039c32a237b3be'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-controls-v4/SOURCE_SUPERVISOR_CPU_WEIGHT.py', 'bytes': 18402, 'sha256': '82dd4d30f5b40d4cbe644377eeaa09743bfd2910a19c1ce176ab329ecb9f206b'}], 'failure': [{'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v4/HANDOFF.json', 'bytes': 1972, 'sha256': '367755e8f24aa2cf6ebe5842592d455eb9745cc58546adb988804d97efa3cb95'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v4/ALL_ARTIFACTS.json', 'bytes': 3183, 'sha256': 'b4595526eaa240f97833a91f809183cd059ad4e2c13a9f7ad1ff5fc67cc47436'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v4/FINAL_REPORT.json', 'bytes': 3518, 'sha256': '9636373b684afcdde6c3a08c6423f2104c74190697a58d29f746c6e4ad36afed'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v4/receipts/r56-current110-source147-ci-v1/LAUNCH.json', 'bytes': 1960, 'sha256': 'a7ca58d8c6fb21703df9c8c6a95c3d23e2df679c13eaed1bfd5d25a6671c2106'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v4/receipts/r56-current110-source147-ci-v1/REQUEST.json', 'bytes': 2129, 'sha256': 'e49dd09c3106f0677ff03545a2f4062d2f1d2a787325ea9daacf506575a0743c'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v4/receipts/r56-current110-source147-ci-v1/UNIT_BEFORE.json', 'bytes': 584, 'sha256': '5bc4f17d2663c1c22f33c0382777578a6322381714ef16ba6c1c03dda5fa5abb'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v4/receipts/r56-current110-source147-ci-v1/UNIT_AFTER.json', 'bytes': 581, 'sha256': '731c8972d0c1e77a2d8a3fba7eab39848cdc3143fc3ed7c3739d5757a5dc0958'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v4/receipts/r56-current110-source147-ci-v1/RECEIPT.json', 'bytes': 4182, 'sha256': '23f10881193b36092cb888b6cc655e25c63eafb535b1a02356167231d19badea'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v4/receipts/r56-current110-source147-ci-v1/OBSERVED_CGROUP.json', 'bytes': 5849, 'sha256': 'eda5f568c0683064901c4b7df3d68a3a09bc1b6b35278bfaa8518e10949e806e'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v4/receipts/r56-current110-source147-ci-v1/stdout.log', 'bytes': 1553, 'sha256': '4d20b02599da8fc47b964e829e7e3727ddbd94b2380e51fbd35094dc9a36163e'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v4/receipts/r56-current110-source147-ci-v1/stderr.log', 'bytes': 0, 'sha256': 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-proposal-v4/REPORT.json', 'bytes': 4733, 'sha256': 'dcac266299ad4fa6d8a0ebe2ea1f0efc02f6179c9020113d74e652086d31e6f4'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-proposal-v4/HANDOFF.json', 'bytes': 1560, 'sha256': '64c37ebd4e2aa5d5f0ba346ad659ccefbd0d8260245e5d048bc0727ae51448be'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-proposal-v4/ORIGINAL_MODEL_POSTCHECK_RECEIPT.json', 'bytes': 1211, 'sha256': 'c3a712b9cd9f97908e8f426f2055a0ae591822cf5d86366afb7359b91313f62c'}, {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-proposal-v4/original-model-postcheck.stderr.log', 'bytes': 904, 'sha256': 'b5e57648a0de3e5f88c1205759f98f7e385976bd3cccaf883fe9377c27b3d643'}], 'actual_directory': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-actual-v4', 'actual_members': ['ALL_ARTIFACTS.json', 'FINAL_REPORT.json', 'HANDOFF.json', 'receipts/r56-current110-source147-ci-v1/LAUNCH.json', 'receipts/r56-current110-source147-ci-v1/OBSERVED_CGROUP.json', 'receipts/r56-current110-source147-ci-v1/RECEIPT.json', 'receipts/r56-current110-source147-ci-v1/REQUEST.json', 'receipts/r56-current110-source147-ci-v1/UNIT_AFTER.json', 'receipts/r56-current110-source147-ci-v1/UNIT_BEFORE.json', 'receipts/r56-current110-source147-ci-v1/stderr.log', 'receipts/r56-current110-source147-ci-v1/stdout.log'], 'source_job': '1a2cb34457d-13a23-294b'}
CURRENT_ENTITY_OBSERVATION={'documents': {'configuration': {'bytes': 1635, 'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-current-entity-observation-v1/MODEL_ENTITY_BINDING.json', 'sha256': 'c023a608f01d57b46cab367ccaf454fdef468df35596271f3d4d868c53be9fa6'}, 'custody': {'bytes': 475369, 'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-current-entity-observation-v1/MODEL300_CURRENT_ENTITY_CUSTODY.json', 'sha256': '05f41f35cb352c880cd60906ed3a793ef6efe6c8271c74dd3353e887dad888ba'}, 'inverse': {'bytes': 517295, 'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-current-entity-observation-v1/COMPLETE_ENTITY_REBINDING_INVERSE.json', 'sha256': '70ab90d56b149b30b4cb7bd4e6fccdc8c735ed11ef6cb97ea325ac7698324771'}, 'report': {'bytes': 2376842, 'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-current-entity-observation-v1/REPORT.json', 'sha256': '581ca7c75d73324990d38610c16a56ad1d96eba6b49c2e30c00d011e8c156539'}, 'compressed': {'bytes': 191717, 'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-current-entity-observation-v1/REPORT.json.zlib', 'sha256': 'c33fd40f77a24a11ef00b199653eb215ef975f688551e95df9a6a76f135d8414'}, 'diagnosis': {'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-entity-diagnosis-v1/REPORT.json', 'bytes': 3198745, 'sha256': 'a3d12381df076781bca685221f3f1fad878b5cca3465db5348076d3ce5c75799'}, 'controller': {'bytes': 11981, 'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-reobserve-entities-v1.py', 'sha256': '0ed98be83a3c87f700a70b297ddb4d9774c8dc1836f9b8f83ff8830e2d804441'}, 'original_creator': {'bytes': 17610, 'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/ai-current-source-inputs-v2/CONTROLLER.py', 'sha256': 'f7804257b9354808728766d20f1572ac0b59fb1f43bd1d414d1b63f1104fc42e'}, 'original_creator_request': {'bytes': 2104, 'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/ai-current-source-inputs-v2/REQUEST.json', 'sha256': '782980369007ea263d1893bfb306583588fe5a41d3c711f59e53797070ef9dd6'}, 'original_creator_result': {'bytes': 6437, 'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/ai-current-source-inputs-v2/REPORT.json', 'sha256': '2d213cd492d010f8eaa1e43a342162d956b638d5074ec6e8c8f3720f2789a9c9'}}, 'actual_job': '1a2cb49dc4b-13a23-2b8a', 'output': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-current-entity-observation-v1', 'members': ['COMPLETE_ENTITY_REBINDING_INVERSE.json', 'MODEL300_CURRENT_ENTITY_CUSTODY.json', 'MODEL_ENTITY_BINDING.json', 'REPORT.json', 'REPORT.json.zlib'], 'original1046': 1046, 'original300': 300, 'original276': 276}
CURRENT_ENTITY_CONFIGURATION={'aliases': {'bytes': 871023, 'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/ai-current-source-inputs-v2/READ_ALIASES.json', 'sha256': '1d995af43b0759dbb6076d3fad60298de203acee5670d8e4d71439508ee61442'}, 'copy_custody': {'bytes': 475369, 'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-current-entity-observation-v1/MODEL300_CURRENT_ENTITY_CUSTODY.json', 'sha256': '05f41f35cb352c880cd60906ed3a793ef6efe6c8271c74dd3353e887dad888ba'}, 'current_gate_kind': 'EXPLICIT_VERIFIED_CROSS_HOST_ENTITY_RELATION', 'current_program': {'bytes': 35199, 'sha256': '351c101c9400cf616823ee6b4e3bd57feab84d7a1b0c544a066a4d0086e850c5'}, 'full_SOURCE_admission': None, 'origin_custody': {'bytes': 669198, 'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/ai-current-source-inputs-v2/transport/SOURCE_ENTITY_CUSTODY.json', 'sha256': '9b19b60350bd4862124d2209123f51fa10d7a8db80d730313e6987d0c89ecae0'}, 'original_bytes': 97308752, 'original_file_count': 300, 'original_program': {'bytes': 11308, 'sha256': '013f4378cda9fb2a6b0f763e3b344908fb5a7d79c74a4b756f2c165d102705f5'}, 'original_report': {'bytes': 140633, 'sha256': '5347dd349e2896bbd58e36fec03a3e2f6d26deae5496135d1985a54f9b7b3e49'}, 'resource': {'address_space_bytes': 2147483648, 'alarm_seconds': 90, 'cpu_seconds': 30}, 'schema': 'r47.ai-source.complete-model-entity-relocation.v1', 'source_gate_kind': 'ORIGINAL_SAME_SOURCE_ENTITY'}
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
 meta("MODEL_ENTITY_BINDING.json",CURRENT_ENTITY_CONFIGURATION)
 need(pin(stage["MODEL_ENTITY_BINDING.json"])==ident(CURRENT_ENTITY_OBSERVATION["documents"]["configuration"]),"entire actual current configuration bytes")
 io["model_relocation"]["configuration"]=dict(path=STAGE+"/MODEL_ENTITY_BINDING.json",**pin(stage["MODEL_ENTITY_BINDING.json"]))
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
 change("SOURCE_CURRENT.py",'  physical_context=prepared["physical_context"]\n','  physical_context=prepared["physical_context"]\n  AIIO.bind_current_query_context(physical_context)\n')
 change("SOURCE_CURRENT.py",'  AIIO.verify_query_record(query_io,query_io["request"])\n','  AIIO.verify_query_record(query_io,query_io["request"])\n  AIIO.ci147_query_context=None\n')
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
  if name=="MODEL_ENTITY_BINDING.json":
   need("proofs/"+proofname not in values and pin(old["stage/"+name])==dict(bytes=1605,sha256="bc721710f02edd45c0eb732f214f581e79ab0b7af9ae801e46f7ad2ba90bcde1"),"exact untouched original entity configuration")
   v=dict(schema="heptatorch.current-entity-configuration-complete-inverse.v1",before=dict(pin(old["stage/"+name]),whole_utf8=old["stage/"+name].decode()),after=dict(pin(old["stage/"+name]),whole_utf8=old["stage/"+name].decode()))
  else:v=parse(values["proofs/"+proofname])
  need(v["after"]["whole_utf8"].encode()==old["stage/"+name],"complete predecessor metadata endpoint")
  v["after"]=dict(pin(stage[name]),whole_utf8=stage[name].decode());v["retry_v7_complete_metadata_inverse"]=relation;values["proofs/"+proofname]=enc(v)
 for name,raw in stage.items():values["stage/"+name]=raw
 launch=retry_relocate(parse(values["metadata/SOURCE_EXECUTION_ARGS.json"]));launch["idempotency_key"]="heptatorch-r56-current110-source147-full-source-v7";values["metadata/SOURCE_EXECUTION_ARGS.json"]=enc(launch)
 spec=copy.deepcopy(spec0)
 for key,value in(("stage",STAGE),("input_root",INPUTROOT),("audit",AUDIT),("proposal",PROPOSAL),("actual",ACTUAL)):spec[key]=value
 for name in spec["outputs"]:
  root=INPUTROOT if name.startswith("inputs/")else STAGE
  spec["outputs"][name]=dict(path=root+"/"+name.split("/",1)[1],**pin(values[name]))
 for c in spec["copies"]:c["output"]=retry_relocate(c["output"])
 spec["source_execution_args"]=launch
 fixed={r["path"]:r for r in spec["fixed_inputs"]}
 extra=[dict(path=RETRY_OLD_STAGE+"/"+n,**pin(old["stage/"+n]))for n in sorted(stage)]+list(RETRY_FAILURE.values())+V2_COMPLETE_PREDECESSOR["controls"]+V2_COMPLETE_PREDECESSOR["failure"]+V3_COMPLETE_PREDECESSOR["controls"]+V3_COMPLETE_PREDECESSOR["failure"]+V4_COMPLETE_PREDECESSOR["controls"]+V4_COMPLETE_PREDECESSOR["failure"]+list(CURRENT_ENTITY_OBSERVATION["documents"].values())+V5_COMPLETE_PREDECESSOR["controls"]+V5_COMPLETE_PREDECESSOR["failure"]+V6_COMPLETE_PREDECESSOR["controls"]+V6_COMPLETE_PREDECESSOR["failure"]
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
 spec["previous_source147_v4_failure"]=copy.deepcopy(V4_COMPLETE_PREDECESSOR)
 spec["closed_directories"][H+"/r56-current110-source147-controls-v4"]=sorted(stage)
 spec["closed_directories"][V4_COMPLETE_PREDECESSOR["actual_directory"]]=V4_COMPLETE_PREDECESSOR["actual_members"]
 spec["current_entity_observation"]=copy.deepcopy(CURRENT_ENTITY_OBSERVATION)
 spec["closed_directories"][CURRENT_ENTITY_OBSERVATION["output"]]=CURRENT_ENTITY_OBSERVATION["members"]
 spec["previous_source147_v5_failure"]=copy.deepcopy(V5_COMPLETE_PREDECESSOR)
 spec["closed_directories"][H+"/r56-current110-source147-controls-v5"]=sorted(stage)
 spec["closed_directories"][V5_COMPLETE_PREDECESSOR["actual_directory"]]=V5_COMPLETE_PREDECESSOR["actual_members"]
 spec["previous_source147_v6_failure"]=copy.deepcopy(V6_COMPLETE_PREDECESSOR)
 spec["closed_directories"][H+"/r56-current110-source147-controls-v6"]=sorted(stage)
 spec["closed_directories"][V6_COMPLETE_PREDECESSOR["actual_directory"]]=V6_COMPLETE_PREDECESSOR["actual_members"]
 values["metadata/INSTALL_SPEC.json"]=enc(spec)
 cli=retry_stage_cli_predicate(stage);hits=[]
 for name,raw in stage.items():
  if name.endswith(".py"):
   for n in ast.walk(ast.parse(raw)):
    if isinstance(n,ast.Constant)and type(n.value)is str and n.value=="r54-unified-matching-copy-phase64-source-v1":hits.append([name,n.lineno])
 need(not hits,"no remaining live previous stage-name predicate")
 need(changed=={"CURRENT_SOURCE_SUPPORT.py":["final_extra_reads"],"AI_SOURCE_IO.py":[],"SOURCE_CURRENT.py":["bind_ai_io","main"],"RUN_SOURCE_CURRENT.py":["bind_inputs","bind_ai_io"],"CURRENT_TARGET_INTEGRATION.py":["ci147_canonical_metadata"]},"only exact intended whole functions change")
 review=dict(schema="heptatorch.current110.source147.exact-query-context-lifetime-retry-derivation.v7",source_result=None,original32_result=None,
  whole_before_spec=pin(old["metadata/INSTALL_SPEC.json"]),whole_after_spec=pin(values["metadata/INSTALL_SPEC.json"]),
  previous_source147_failure=RETRY_FAILURE,previous_source147_v2=V2_COMPLETE_PREDECESSOR,previous_source147_v3=V3_COMPLETE_PREDECESSOR,previous_source147_v4=V4_COMPLETE_PREDECESSOR,previous_source147_v5=V5_COMPLETE_PREDECESSOR,previous_source147_v6=V6_COMPLETE_PREDECESSOR,
   original_fixed_six_memory_observations_byte_identical=True,no_new_diagnostic_call_or_whitelist_entry=True,
   actual_parent_full_context_bound_before_fork=True,actual_context_retained_until_original_parent_Query_verifier_returns=True,context_released_only_after_complete_original_verification=True,
   all_original_Query_controller_lineage_and_endpoint_predicates_byte_identical=True,current_entity_observation=CURRENT_ENTITY_OBSERVATION,
  entity_configuration_changed_fields=["copy_custody"],all_original300_276_and_nine_fields_preserved=True,observed_historical_copy_event=False,historical_entity_change_cause=None,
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

 v4=spec["previous_source147_v4_failure"];need(v4==V4_COMPLETE_PREDECESSOR,"entire exact original v4 failure and all27 controls")
 v4raw={r["path"]:bind(r)for r in v4["failure"]};actual=v4["actual_directory"];proposal=H+"/r56-current110-source147-proposal-v4"
 report=parse(v4raw[proposal+"/REPORT.json"]);inventory=parse(v4raw[actual+"/ALL_ARTIFACTS.json"])
 need(report["status"]=="FAIL_CURRENT_C8FD_FULL_PHYSICAL_SOURCE_AND_ORIGINAL_POPULATIONS"and report["error"]["message"]=="complete original result verification with explicit source/destination entity relation"and report["full_SOURCE_admission"]is None,"actual complete v4 first error preserved")
 need(inventory["count"]==len(inventory["files"])==9 and inventory["bytes"]==sum(r["bytes"]for r in inventory["files"].values()),"all original v4 failed receipts retained")
 for name,r in inventory["files"].items():need(r==dict(path=actual+"/"+name,**pin(v4raw[actual+"/"+name])),"whole v4 failed artifact")
 child=parse(v4raw[proposal+"/ORIGINAL_MODEL_POSTCHECK_RECEIPT.json"]);stderr=v4raw[proposal+"/original-model-postcheck.stderr.log"]
 need(child["exit_code"]==1 and child["stderr"]==dict(path=proposal+"/original-model-postcheck.stderr.log",**pin(stderr))and b"original destination entity before every delegated full read"in stderr,"exact actual unchanged original postcheck entity failure")

 v5=spec["previous_source147_v5_failure"];need(v5==V5_COMPLETE_PREDECESSOR,"entire exact v5 failure and all27 controls")
 v5raw={r["path"]:bind(r)for r in v5["failure"]};actual=v5["actual_directory"];proposal=H+"/r56-current110-source147-proposal-v5"
 report=parse(v5raw[proposal+"/REPORT.json"]);inventory=parse(v5raw[actual+"/ALL_ARTIFACTS.json"])
 need(report["status"]=="FAIL_CURRENT_C8FD_FULL_PHYSICAL_SOURCE_AND_ORIGINAL_POPULATIONS"and report["error"]["message"]=="actual complete physical context precedes Query IO qualification"and report["full_SOURCE_admission"]is None,"actual complete v5 first error preserved")
 need(report["HIA_interpreter_executed"]is True and report["model_replayed"]is True and report["full_original_semantic_core_reexecuted"]is True and report["pending_historical_semantic_groups"]==[],"actual completed five semantic groups preserved without claiming SOURCE completion")
 need(inventory["count"]==len(inventory["files"])==9 and inventory["bytes"]==sum(r["bytes"]for r in inventory["files"].values()),"all original v5 failed receipts retained")
 for name,r in inventory["files"].items():need(r==dict(path=actual+"/"+name,**pin(v5raw[actual+"/"+name])),"whole v5 failed artifact")

 v6=spec["previous_source147_v6_failure"];need(v6==V6_COMPLETE_PREDECESSOR,"entire exact v6 failure and all27 controls")
 v6raw={r["path"]:bind(r)for r in v6["failure"]};actual=v6["actual_directory"];proposal=H+"/r56-current110-source147-proposal-v6"
 report=parse(v6raw[proposal+"/REPORT.json"]);inventory=parse(v6raw[actual+"/ALL_ARTIFACTS.json"])
 need(report["status"]=="FAIL_CURRENT_C8FD_FULL_PHYSICAL_SOURCE_AND_ORIGINAL_POPULATIONS"and report["error"]["message"]=="fixed side-only memory observation"and report["full_SOURCE_admission"]is None,"actual complete v6 first error preserved")
 need('memory_mark("parent_query_context_verified_before_release")'in report["error"]["traceback"],"exact actual diagnostic failure following original parent verification")
 need(report["HIA_interpreter_executed"]is True and report["model_replayed"]is True and report["full_original_semantic_core_reexecuted"]is True and report["pending_historical_semantic_groups"]==[],"actual complete v6 groups without transferred SOURCE qualification")
 need(inventory["count"]==len(inventory["files"])==9 and inventory["bytes"]==sum(r["bytes"]for r in inventory["files"].values()),"all original v6 failed receipts retained")
 for name,r in inventory["files"].items():need(r==dict(path=actual+"/"+name,**pin(v6raw[actual+"/"+name])),"whole v6 failed artifact")

def verify_current_entity_observation(bind,spec,observed_inputs):
 e=spec['current_entity_observation'];need(e==CURRENT_ENTITY_OBSERVATION,'exact completed current entity observation')
 raw={k:bind(v)for k,v in e['documents'].items()}
 R=parse(raw['report']);C=parse(raw['custody']);Q=parse(raw['configuration']);P=parse(raw['inverse']);prior=parse(raw['diagnosis'])
 need(R['status']=='PASS_ALL1046_CURRENT_FULL_READS_AND300_DESTINATION_OBSERVATIONS_ONLY'and R['observation_kind']=='CURRENT_ENTITY_FULL_READ_REBINDING','actual current observation qualification')
 need(R['configuration']==e['documents']['configuration']and R['custody']==Q['copy_custody']==e['documents']['custody']and R['whole_inverse']==e['documents']['inverse'],'complete actual observation graph')
 need(R['observed_historical_copy_event']is False and R['historical_entity_change_cause']is None and R['old_files_modified']is False and R['full_SOURCE_admission']is None and R['source_model_or_compiler_executed']is False,'no invented copy event or inherited SOURCE result')
 need(R['complete_file_count']==1046 and R['original300_count']==300 and R['original300_bytes']==97308752 and R['original276_predicates_preserved']is True and R['total_input_bytes_read']==499165074,'original complete populations')
 old=P['old_copy_custody']['whole_utf8'].encode();need(pin(old)==dict(bytes=475369,sha256='6cb36c0b6783d4a54b638794e1b4c4dd54b820d1f32e24465a72f8529802017b')and old==prior['old_copy_custody']['whole_utf8'].encode(),'complete previous custody')
 before=parse(old);changes=P['metadata_changes'];need(changes==R['changed_destination_entities']and len(changes)==1,'exact one actual destination entity correction')
 restored=copy.deepcopy(C)
 for change in reversed(changes):
  need(change['json_path'][0]=='rows'and change['json_path'][2]=='actual_entity','only full actual entity field')
  i=change['json_path'][1];need(restored['rows'][i]['actual_entity']==change['after']and before['rows'][i]['actual_entity']==change['before']and restored['rows'][i]['logical']['path']==change['logical']and restored['rows'][i]['source_route']=='existing_logical_alias','same original existing alias route')
  restored['rows'][i]['actual_entity']=change['before']
 need(enc(restored)==old and P['whole_inverse_restored_original']is True,'whole original custody inverse')
 oldq=P['old_configuration']['whole_utf8'].encode();need(pin(oldq)==dict(bytes=1605,sha256='bc721710f02edd45c0eb732f214f581e79ab0b7af9ae801e46f7ad2ba90bcde1'),'complete original configuration')
 oldconfig=parse(oldq);restoredq=copy.deepcopy(Q);restoredq['copy_custody']=oldconfig['copy_custody'];need(restoredq==oldconfig and P['configuration_changed_fields']==['copy_custody'],'only current destination custody declaration changes')
 need(Q==CURRENT_ENTITY_CONFIGURATION and len(C['rows'])==300,'whole fixed current configuration and all300')
 expected={r['logical']['path']:r for r in R['initial_all1046_reads']};need(len(expected)==1046 and len(R['final_all1046_reads'])==1046,'all1046 complete initial and final observations')
 keys=('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns')
 for r in R['initial_all1046_reads']:
  need(r['whole_original_stable_read']is True and pin(bind(r['actual']))==r['result']==ident(r['logical']),'full current actual input bound by original reader')
  need(observed_inputs[r['actual']['path']]['stat']==[r['actual_entity'][k]for k in keys],'nine actual destination fields equal fresh observation')
 for r in R['final_all1046_reads']:
  first=expected[r['logical']];need(r['actual']==first['actual']['path']and r['actual_entity']==first['actual_entity']and r['result']==first['result']and r['whole_original_stable_read']is True,'complete observation final read agrees')
  need(pin(bind(first['actual']))==r['result']and observed_inputs[r['actual']]['stat']==[r['actual_entity'][k]for k in keys],'second entire original reader and nine-field identity')
 for r in C['rows']:
  actual=expected[r['logical']['path']];need(r['logical']==actual['logical']and r['actual']==actual['actual']and r['actual_entity']==actual['actual_entity'],'each of original300 binds current full observation')
 need(len({(r['actual_entity']['st_dev'],r['actual_entity']['st_ino'])for r in C['rows']})==300,'all300 unique destination entities')
 z=zlib.decompressobj();b=z.decompress(raw['compressed'],e['documents']['report']['bytes']+1)
 need(z.eof and not z.unused_data and not z.unconsumed_tail and b==raw['report'],'whole exact compressed observation inverse')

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
  verify_current_entity_observation(bind,spec,inputs)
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
