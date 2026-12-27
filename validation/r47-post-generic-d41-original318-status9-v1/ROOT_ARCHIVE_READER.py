import base64,hashlib,json,lzma,pathlib,struct,sys,time,zlib
q=json.loads(sys.argv[1])
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def exact(b,e):assert pin(b)==ident(e);return b
p=pathlib.Path(q["transport"])
coded=b"".join((p/("PART_%03d.b64"%i)).read_bytes()for i in range(15))
ix=q["index"];exact(coded,ix["archive"])
compressed=exact(base64.b64decode(coded,validate=True),ix["archive"]["compressed"])
d=zlib.decompressobj();raw=d.decompress(compressed,ix["archive"]["decoded"]["bytes"]+1)
assert d.eof and not d.unused_data and not d.unconsumed_tail
exact(raw,ix["archive"]["decoded"]);bundle=json.loads(raw)
assert set(bundle)==set(ix["original_files"])
files={};total=0;owner_count=0;owner_bytes=0
for path,v in bundle.items():
 assert ("whole_utf8"in v)!=("whole_base64"in v)
 b=v["whole_utf8"].encode()if"whole_utf8"in v else base64.b64decode(v["whole_base64"],validate=True)
 e=ix["original_files"][path];exact(b,e);exact(b,v.get("pin",v))
 assert hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==e["git_blob_sha1"]
 disk=pathlib.Path(path);before=disk.stat();real=disk.read_bytes();after=disk.stat()
 assert(before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_ctime_ns)==(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns)
 assert real==b
 files[path]=b;total+=len(b)
 if path.endswith(".owner.xz"):
  dec=lzma.LZMADecompressor();owner=dec.decompress(b,max_length=16777217)
  assert dec.eof and not dec.unused_data and len(owner)<=16777216
  assert hashlib.sha256(owner).hexdigest()==pathlib.Path(path).name[:-9]
  owner_count+=1;owner_bytes+=len(owner)
assert len(files)==ix["original_files_count"]==134 and total==ix["original_total_bytes"]==4924147
roles=[]
for role in("canonical","matching"):
 root=q["native_root"]+"/"+role
 R=json.loads(files[root+"/REPORT.json"])
 assert len(R["artifacts"])==49
 for e in R["artifacts"].values():exact(files[e["path"]],e)
 assert R["status"]=="FAIL_NATIVE_CAST_AUTOGRAD_EXECUTION"
 assert R["counts"]==dict(cases=318,errors=0,fields=0,matched=1,mismatched=0,observed=1,values=1)
 observed=json.loads(files[R["observations"]["path"]]);assert len(observed)==1 and observed[0]["case_id"]==396
 checkpoints=json.loads(files[R["autograd_owner_checkpoints"]["path"]]);assert checkpoints[-1]["case_id"]==397 and checkpoints[-1]["label"]=="backward-2-after"
 F=root+"/batches/0000/native/"
 frames=[json.loads(x)for x in files[F+"frames.jsonl"].splitlines()]
 streams=[files[F+"requests.frames.bin"],files[F+"responses.frames.bin"]];offsets=[0,0]
 for i,fr in enumerate(frames,1):
  assert fr["frame"]==i
  for j,k in enumerate(("request","response")):
   b=streams[j][offsets[j]:offsets[j]+fr[k]["bytes"]];exact(b,fr[k]);offsets[j]+=len(b)
   assert len(b)>=16 and b[:8]==(b"HTOWNR01"if j==0 else b"HTOWNS01")and struct.unpack_from("<Q",b,8)[0]==len(b)-16
   if j==1:assert b[16:24]==b"HTORSP03"and struct.unpack_from("<Q",b,40)[0]==fr["status"]
  last=b
 assert offsets==[len(x)for x in streams]
 fr=frames[-1];request=streams[0][-fr["request"]["bytes"]:];response=streams[1][-fr["response"]["bytes"]:]
 assert len(request)==112 and len(response)==48 and fr["status"]==9
 assert request[16:24]==b"HTORCH03"and struct.unpack_from("<QQ",request,48)==(41,8606711811)
 assert pin(request)["sha256"]==q["failed_request_sha256"]and pin(response)["sha256"]==q["failed_response_sha256"]
 O=q["operator_root"]+"/"+role
 receipt=json.loads(files[O+"/RECEIPT.json"]);request_meta=json.loads(files[O+"/REQUEST.json"]);live=json.loads(files[O+"/OBSERVED_CGROUP.json"])
 assert receipt["exit_code"]==1 and receipt["output_complete"]and not receipt["supervisor_timeout"]and receipt["error"]is None and files[O+"/stderr.log"]==b""
 assert receipt["timeout_seconds"]==request_meta["timeout_seconds"]==live["runtime_max_seconds"]==1200
 assert receipt["memory_max_bytes"]==request_meta["memory_max_bytes"]==int(live["memory_max"])==4294967296
 assert receipt["command"]==request_meta["command"]==live["actual_command"]and request_meta["env"]=={"PYTHONHASHSEED":"0"}
 for k in("launch","observed_cgroup","request","stdin","stdout","stderr","unit_before","unit_after"):exact(files[receipt[k]["path"]],receipt[k])
 roles.append(dict(role=role,frames=len(frames),exit_code=1,observed=1,population=318,failed_case_id=397,failed_opcode=41,failed_handle=8606711811,status=9))
report=dict(schema="r47.original318.root-independent-archive-read.v1",status="PASS_COMPLETE_PRESERVED_FAILURE_ARCHIVE",archive=pin(coded),compressed=pin(compressed),decoded=pin(raw),original_files=len(files),original_bytes=total,all_original_host_bytes_equal=True,owner_xz_files=owner_count,owner_decoded_bytes=owner_bytes,all_owner_raw_hashes_equal=True,roles=roles,native_executed=False,Torch_executed=False,qualification=None)
out=pathlib.Path(q["output"]);out.mkdir(parents=True,exist_ok=False)
(out/"CONTROLLER.py").write_text(pathlib.Path(__file__).read_text()if"__file__"in globals()else q["controller"],encoding="utf-8")
(out/"REQUEST.json").write_text(sys.argv[1],encoding="utf-8")
(out/"REPORT.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n",encoding="utf-8")
print(json.dumps(report,sort_keys=True))
