import gzip,hashlib,json,os,stat,time
from pathlib import Path
D=Path("/var/tmp/HeptaTorch-numeric-complex-evidence-v1")
P=D/"sealed-v2/repository/tools/current_runtime/complex_scalar_binary_evidence_v1"
NAMESPACE="tools/current_runtime/complex_scalar_binary_evidence_v1"
O=D/"publication-v1";O.mkdir(exist_ok=False)
observed={}
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(x):return(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def phys(s):return{"dev":str(s.st_dev),"ino":str(s.st_ino),"mode":s.st_mode,"nlink":s.st_nlink,"bytes":s.st_size,"mtime_ns":str(s.st_mtime_ns),"ctime_ns":str(s.st_ctime_ns)}
def read(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink(),str(p)
 b=p.read_bytes();assert phys(s)==phys(p.lstat()),str(p)
 q={"bytes":len(b),"sha256":sha(b),"physical":phys(s)}
 assert p not in observed or observed[p]==q
 observed[p]=q;return b
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
def put(name,b):write(P/name,b)
def copy(name,p,compress=False):
 b=read(p);out=gzip.compress(b,compresslevel=1,mtime=0)if compress else b
 if compress:assert gzip.decompress(out)==b
 put(name,out)
 return{"source":str(p),"target":name,"source_bytes":len(b),"source_sha256":sha(b),"published_bytes":len(out),"published_sha256":sha(out),"gzip":compress}
copied=[]
mapping=[
 ("README.md","source/README.md",False),
 ("source/seal_evidence_v1.py","source/seal_evidence.py",False),
 ("source/seal_evidence_v2.py","source/seal_evidence_v2.py",False),
 ("source/inventory_executed.py","source/inventory_executed.py",False),
 ("source/prepare_publication.py","source/prepare_publication.py",False),
 ("evidence/capture-seven-roots.json","sealed-v1/seal-report.json",False),
 ("evidence/capture-final-nine-roots.json","sealed-v2/seal-report.json",False),
 ("evidence/selection-before-seven-roots.json.gz","sealed-v1/selection-before.json",True),
 ("evidence/selection-before-final-nine-roots.json.gz","sealed-v2/selection-before.json",True),
 ("evidence/initial-inventory.json","reports/input-inventory-v1.json",False),
 ("evidence/source-git-sdk-validation.json","reports/source-git-sdk-validation-v1.json",False),
 ("evidence/layout-inspection-summary.json","reports/layout-inspection-summary-v1.json",False),
 ("evidence/layout-inspection-complete-stdout.json.gz","operator/layout-inspection-complete-stdout.json.gz",False),
 ("operator/source-publication-tail.json.gz","operator/source-publication-tail-v1.json",True),
 ("evidence/recovery/request.json","recovery-v1/request.json",False),
 ("evidence/recovery/terminal.json","recovery-v1/terminal.json",False),
 ("evidence/recovery/stdout.bin","recovery-v1/stdout.bin",False),
 ("evidence/recovery/stderr.bin","recovery-v1/stderr.bin",False),
 ("evidence/recovery/report.json","recovery-v1/report.json",False),
 ("evidence/products/request.json","products-controller-v1/request.json",False),
 ("evidence/products/terminal.json","products-controller-v1/terminal.json",False),
 ("evidence/products/stdout.bin","products-controller-v1/stdout.bin",False),
 ("evidence/products/stderr.bin","products-controller-v1/stderr.bin",False),
 ("evidence/products/report.json","products-verification-v1/report.json",False),
 ("evidence/products/checked-inputs.json.gz","products-verification-v1/checked-inputs.json",True),
]
for target,relative,compressed in mapping:copied.append(copy(target,D/relative,compressed))
programs=json.loads(read(D/"source/operator-programs.json"))
for name,code in programs.items():put("source/"+name,code.encode())
for name in("restore.py","verify_source_products.py"):
 assert read(P/name)==read(D/"source"/name)
idx=json.loads(read(D/"operator/assembly-records-v1.index.json"))
raw=b""
for row in idx["parts"]:
 b=read(Path(row["path"]));assert len(b)==row["bytes"]and sha(b)==row["sha256"];raw+=b
assert len(raw)==idx["bytes"]and sha(raw)==idx["sha256"]
records=json.loads(raw);assert len(records["records"])==idx["records"]
compressed=gzip.compress(raw,compresslevel=1,mtime=0);assert gzip.decompress(compressed)==raw
put("operator/assembly-records.json.gz",compressed)
put("operator/assembly-records-identity.json",enc({"decoded_bytes":len(raw),"decoded_sha256":sha(raw),
 "records":idx["records"],"compressed_bytes":len(compressed),"compressed_sha256":sha(compressed)}))
put("evidence/publication-copy-map.json",enc(copied))
for p,q in observed.items():assert phys(p.lstat())==q["physical"],str(p)
def rows_now():
 rows=[]
 for p in sorted(P.rglob("*")):
  if not p.is_file():continue
  if p.name.startswith(".hepta-lock"):continue
  b=read(p);relative=p.relative_to(P).as_posix()
  rows.append({"path":relative,"repository_path":NAMESPACE+"/"+relative,"absolute_path":str(p),
   "bytes":len(b),"sha256":sha(b),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest(),
   "git_mode":"100644","physical":phys(p.lstat())})
 return rows
initial=rows_now()
manifest={"schema":"heptatorch.complete-complex-evidence-publication.v1","namespace":NAMESPACE,
 "manifest_self_excluded":True,"files":initial,"files_excluding_manifest":len(initial),
 "bytes_excluding_manifest":sum(r["bytes"]for r in initial),
 "source_commit":"14c974505cbfc7a6bf8464c2fc9f47dcbebe4f83",
 "live_python_commit":"69a452f1e13a033d9be847266ef51b96a7b3536a",
 "default_promoted":False,"source33_qualified":False,"original35_qualified":False,
 "global_ownership_qualified":False,"full_rewrite_complete":False}
put("publication-manifest.json.gz",gzip.compress(enc(manifest),compresslevel=1,mtime=0))
rows=rows_now();row_bytes=enc(rows);write(O/"prepared-rows.json",row_bytes)
def git_tree(items):
 direct={};sub={}
 for r in items:
  name,sep,tail=r["path"].partition("/")
  if sep:sub.setdefault(name,[]).append(dict(r,path=tail))
  else:
   assert name not in direct and name not in sub;direct[name]=("100644",r["git_blob_sha"],False)
 for name,children in sub.items():
  assert name not in direct;direct[name]=("40000",git_tree(children),True)
 payload=b""
 for name,(mode,digest,isdir)in sorted(direct.items(),key=lambda x:(x[0]+("/"if x[1][2]else"")).encode()):
  payload+=mode.encode()+b" "+name.encode()+b"\0"+bytes.fromhex(digest)
 return hashlib.sha1(b"tree "+str(len(payload)).encode()+b"\0"+payload).hexdigest()
tree=git_tree(rows)
for p,q in observed.items():assert phys(p.lstat())==q["physical"],str(p)
assert [r["path"]for r in rows]==[p.relative_to(P).as_posix()for p in sorted(P.rglob("*"))if p.is_file()and not p.name.startswith(".hepta-lock")]
report={"status":"PASS_COMPLETE_PUBLICATION_PREPARATION","namespace":NAMESPACE,"namespace_tree":tree,
 "files":len(rows),"unique_blobs":len({r["git_blob_sha"]for r in rows}),"bytes":sum(r["bytes"]for r in rows),
 "rows_path":str(O/"prepared-rows.json"),"rows_bytes":len(row_bytes),"rows_sha256":sha(row_bytes),
 "originals":7515,"original_bytes":416444209,"archive_bytes":44743976,
 "archive_sha256":"98b6c455a13d9dd301dbc3fcf09a66d5ed57fb086300088de7684f46e8e997c4",
 "readback_scope":"whole public restore compared every original byte and physical identity; original source/stack readers verified all 31 native products and 32 tool streams",
 "all_preparation_inputs_physically_unchanged":True,"native_executed":False,"compiler_executed":False,
 "Torch_executed":False,"default_promoted":False,"source33_qualified":False,"original35_qualified":False,
 "global_ownership_qualified":False,"full_rewrite_complete":False}
write(O/"report.json",enc(report));print(json.dumps(report,sort_keys=True))
