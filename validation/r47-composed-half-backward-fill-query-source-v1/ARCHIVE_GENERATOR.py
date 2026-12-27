import base64,hashlib,json,lzma,os,pathlib,stat,zlib
P=pathlib.Path
K=P("/home/qq/HeptaTorch-work/r47-highrank-half-adjoint-precision-v1")
C=K/"combined318-controls-v1";S=K/"combined318-proposal-v1";A=K/"actual-combined318-source-v1";O=K/"combined318-evidence-v1"
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def read(p):
 need(not any(x.is_symlink()for x in(p,*p.parents)),"symbolic input")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"ordinary input");b=f.read();c=os.fstat(f.fileno())
 d=p.lstat();need(all(getattr(a,k)==getattr(c,k)==getattr(d,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable read");return b
def put(p,b):
 if not isinstance(b,bytes):b=enc(b)
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"complete write");return dict(path=str(p),**pin(b))
need(not O.exists(),"fresh evidence")
O.mkdir()
files={}
def add(key,p,expected=None):
 b=read(p)
 if expected is not None:need(pin(b)=={k:expected[k]for k in("bytes","sha256")},"fixed evidence "+key)
 need(key not in files,"unique record");files[key]=dict(original_path=str(p),**pin(b),encoding="base64",data=base64.b64encode(b).decode())
cm=json.loads(read(C/"CONTROL_MANIFEST.json"))
for n,e in cm["files"].items():add("controls/"+n,C/n,e)
add("controls/CONTROL_MANIFEST.json",C/"CONTROL_MANIFEST.json")
h=json.loads(read(S/"HANDOFF.json"));r=json.loads(read(S/"REPORT.json"))
for n in("HANDOFF.json","REPORT.json","STATIC_SOURCE_INDEX.json","COMPLETE_COMPOSITION.json","COMPLETE_SOURCE_MODEL_BINDINGS.json","ORIGINAL64_ABI_AND_DAG_PROOF.json","ORIGINAL_NATIVE_SSA_ALL_FUNCTIONS.json.zlib","IDENTITY8_SOURCE_MODEL_PROOF.json","QUERY_SOURCE_PROOF.json","QUERY_BOUNDED_DISPATCH_MODEL.json"):
 add("source/"+n,S/n)
for p in sorted(A.rglob("*")):
 if p.is_file():add("actual/"+p.relative_to(A).as_posix(),p)
for n in("r47-half318-final-control-stage-report-v1.json","r47-half318-source-v1.supervisor.stdout","r47-half318-source-v1.supervisor.stderr"):
 add("preparation/"+n,K.parent/n)
inverse=h["full_source_inverse"];packed=read(P(inverse["file"]["path"]));need(pin(packed)=={k:inverse["file"][k]for k in("bytes","sha256")},"whole110 compressed input")
raw=zlib.decompress(packed);need(pin(raw)==inverse["decoded"],"whole110 decoded input");full=json.loads(raw)
need(len(full["groups"]["source82"])==82 and len(full["groups"]["client14"])==len(full["groups"]["canonical_client14"])==14,"complete110")
for g,rows in full["groups"].items():
 for n,e in rows.items():
  for side in("before","after"):need(pin(e[side+"_utf8"].encode())==e[side],"whole inverse member")
  need(pin(read(P(full["after_index"][g][n]["path"])))==e["after"],"current whole output")
archive=enc(dict(schema="r47.composed-half-source.complete-records.v1",files=files))
compressed=lzma.compress(archive,format=lzma.FORMAT_XZ,preset=6)
need(lzma.decompress(compressed)==archive,"lossless archive")
transport=base64.b64encode(compressed);parts=[]
for i in range(0,len(transport),196608):
 name="records/part-"+str(i//196608).zfill(4)+".b64";parts.append(dict(name=name,offset=i,**put(O/name,transport[i:i+196608])))
index=dict(schema="r47.composed-half-source.record-index.v1",members={n:{k:e[k]for k in("original_path","bytes","sha256","encoding")}for n,e in files.items()},count=len(files),total_record_bytes=sum(e["bytes"]for e in files.values()),decoded=pin(archive),compressed=pin(compressed),transport=dict(bytes=len(transport),encoding="base64",parts=parts),external_large_inverse=dict(**inverse,embedded=False,whole110_actual_checked=True,regeneration_entry=str(C/"APPLY_SOURCE.py")),qualification="SOURCE_ONLY_NO_COLD_OR_NATIVE")
ip=put(O/"RECORD_INDEX.json",index)
hp=put(O/"HANDOFF.json",dict(status="PASS_COMPLETE_SOURCE_RECORD_ARCHIVE_ONLY",record_index=ip,source_handoff=dict(path=str(S/"HANDOFF.json"),**pin(read(S/"HANDOFF.json"))),actual_handoff=dict(path=str(A/"HANDOFF.json"),**pin(read(A/"HANDOFF.json"))),source_index=h["source_index"],count=index["count"],archive_parts=len(parts),archive_compressed_bytes=len(compressed),full110_inverse_external=inverse,full110_inverse_actually_checked=True,compiler_executed=False,native_executed=False))
print(json.dumps(dict(status="PASS_COMPLETE_SOURCE_RECORD_ARCHIVE_ONLY",handoff=hp,record_index=ip,parts=parts,compressed=pin(compressed),decoded=pin(archive)),sort_keys=True),flush=True)
