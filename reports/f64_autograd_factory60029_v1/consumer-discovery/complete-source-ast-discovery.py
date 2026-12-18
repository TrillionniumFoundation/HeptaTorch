import ast,base64,gzip,hashlib,json,os,re,shutil,subprocess,tarfile,io
from pathlib import Path
SRC=Path("/tmp/heptatorch-f64-factory97-complete-source-census-c10d-v3")
OUT=Path("/tmp/heptatorch-f64-factory97-consumer-map-c10d-v1")
GIT=Path("/tmp/heptatorch-f64-factory97-fixed-source-checkout-c10d-v1/repository")
OUT.mkdir(mode=0o700,exist_ok=False)
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b)
 p.chmod(0o644);need(p.read_bytes()==b,"complete saved original")
def save(n,v):write(OUT/n,(json.dumps(v,sort_keys=True,indent=2)+"\n").encode())
report=json.loads((SRC/"report.json").read_bytes())
need(report["status"]=="PASS_COMPLETE_FIXED_PYTHON_SOURCE_CENSUS_ONLY" and report["unique_blobs"]==8379 and report["fixed_files"]==14408,"whole prior source-only census")
need(shutil.disk_usage(OUT).free>=20*(1<<30),"20GiB floor")
for n,p in report["outputs"].items():need(pin((SRC/n).read_bytes())==p,"complete pinned input "+n)
index=json.loads((SRC/"complete-source-index.json").read_bytes());need(len(index)==8379,"full source index")
basis={"numeric":"04a8c9568b25edab6805ce768092dbd7bcd88f69","probe":"ebe7c6106d941c659b681c3a0febccb5ed8a3f2f","literal":"ba0e74e2a26f2ca250d9bb919cc52037d13919bf"}
templates={}
def whole(raw,node):return b"".join(raw.splitlines(keepends=True)[node.lineno-1:node.end_lineno])
for kind,oid in basis.items():
 b=(SRC/"candidate-blobs"/(oid+".txt")).read_bytes();need(git(b)==oid,"whole canonical writer")
 tree=ast.parse(b)
 if kind=="literal":node=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=="factory")
 else:
  cls=next(x for x in tree.body if isinstance(x,ast.ClassDef) and x.name=="Observer")
  node=next(x for x in cls.body if isinstance(x,ast.FunctionDef) and x.name=="create")
 templates[kind]={"raw":whole(b,node),"ast":ast.dump(node,include_attributes=False)}
aliases=[];creations=[];opcodes=[];hints=[];errors=[];complete=[];selected={}
origins={}
for row in index:origins.setdefault(row["origin"],[]).append(row)
env=os.environ.copy();env["GIT_NO_LAZY_FETCH"]="1";env["GIT_TERMINAL_PROMPT"]="0"
def analyse(row,raw):
 oid=row["git_blob_sha1"];need(git(raw)==oid and pin(raw)=={"bytes":row["bytes"],"sha256":row["sha256"]},"complete original source body")
 complete.append(oid)
 if not any(x.endswith(".py") for x in row["paths"]):return
 try:tree=ast.parse(raw)
 except (SyntaxError,ValueError) as exc:
  errors.append(dict(git_blob_sha1=oid,paths=row["paths"],error=str(exc)));return
 text=raw.decode();found=False
 parents={}
 for n in ast.walk(tree):
  for child in ast.iter_child_nodes(n):parents[child]=n
 def owner(n):
  names=[]
  while n in parents:
   n=parents[n]
   if isinstance(n,(ast.FunctionDef,ast.ClassDef)):names.append(n.name)
  return ".".join(reversed(names))
 for n in ast.walk(tree):
  if isinstance(n,ast.FunctionDef) and n.name in ("create","factory"):
   body=whole(raw,n);dump=ast.dump(n,include_attributes=False)
   for kind,t in templates.items():
    if body==t["raw"] or dump==t["ast"]:
     aliases.append(dict(kind=kind,git_blob_sha1=oid,paths=row["paths"],source=pin(raw),
                         function=n.name,container=owner(n),function_bytes=pin(body),
                         exact_body_equal=body==t["raw"],AST_equal=dump==t["ast"],line=n.lineno))
     found=True
  if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr=="create":
   creations.append(dict(git_blob_sha1=oid,paths=row["paths"],function=owner(n),line=n.lineno,
                         call=ast.unparse(n),dtype4_literal=bool(n.args and isinstance(n.args[0],ast.Constant) and n.args[0].value==4)))
   found=True
  if isinstance(n,ast.Constant) and type(n.value) is int and n.value in (97,60029):
   parent=parents.get(n);grand=parents.get(parent)
   opcodes.append(dict(git_blob_sha1=oid,paths=row["paths"],function=owner(n),line=n.lineno,value=n.value,
                       parent_type=type(parent).__name__,parent=ast.unparse(parent) if parent is not None else None,
                       grandparent_type=type(grand).__name__))
   found=True
 needles=[x for x in ["numeric_predicates","combined2806_matmul94_v1","f64_factory_successor","f64_shared_vml_autograd","f64_clone_autograd","f64_autograd_retained","f64_autograd_resources"] if x in text]
 if needles:
  hints.append(dict(git_blob_sha1=oid,paths=row["paths"],needles=needles));found=True
 if found:
  selected[oid]=raw;write(OUT/"selected-original-blobs"/(oid+".py"),raw)
for origin,rows in sorted(origins.items()):
 if origin=="prior_git_transport_present_object":
  for row in rows:
   p=subprocess.run(["git","-C",str(GIT),"cat-file","blob",row["git_blob_sha1"]],stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env,timeout=15)
   need(p.returncode==0 and not p.stderr,"exact present Git blob");analyse(row,p.stdout)
 else:
  response=json.loads((SRC/(origin+".stdout")).read_bytes())
  need(not response.get("errors"),"original complete GraphQL response")
  available={v["oid"]:(key,v) for key,v in response["data"]["repository"].items()}
  for row in rows:
   key,value=available[row["git_blob_sha1"]];raw=value["text"].encode()
   if git(raw)!=row["git_blob_sha1"] or len(raw)!=value["byteSize"]:
    exact=json.loads((SRC/(origin+"-exact-"+key[1:]+".stdout")).read_bytes())
    raw=base64.b64decode("".join(exact["content"].split()),validate=True)
    need(exact["sha"]==row["git_blob_sha1"],"exact byte-safe fallback source")
   analyse(row,raw)
need(len(complete)==len(set(complete))==8379,"whole original source population analysed")
save("writer-aliases.json",aliases);save("create-call-sites.json",creations);save("opcode-constructs.json",opcodes)
save("f64-consumer-hints.json",hints);save("original-syntax-errors.json",errors)
summary=dict(status="PASS_COMPLETE_FIXED_SOURCE_AST_CONSUMER_DISCOVERY_ONLY",
 fixed_commit=report["commit"],fixed_files=14408,unique_blobs=8379,all_whole_original_bytes_rechecked=True,
 writer_alias_rows=len(aliases),writer_alias_paths=sum(len(x["paths"]) for x in aliases),
 writer_families={k:sum(len(x["paths"]) for x in aliases if x["kind"]==k) for k in templates},
 create_call_sites=len(creations),opcode97_constructs=sum(x["value"]==97 for x in opcodes),
 opcode60029_constructs=sum(x["value"]==60029 for x in opcodes),
 original_syntax_errors=len(errors),selected_original_blobs=len(selected),
 dynamic_dispatch_consumers_require_explicit_loader_and_fixture_review=True,
 native_or_Torch_executed=False)
save("summary.json",summary)
for name in ["writer-aliases.json","create-call-sites.json","opcode-constructs.json","f64-consumer-hints.json","original-syntax-errors.json"]:
 b=(OUT/name).read_bytes();z=gzip.compress(b,compresslevel=9,mtime=0);need(gzip.decompress(z)==b,"whole gzip inverse")
 write(OUT/(name+".gz"),z)
 text=base64.b64encode(z)
 for i in range(0,len(text),48000):write(OUT/"transport"/(name+"."+str(i//48000)+".base64"),text[i:i+48000])
save("transport-index.json",{str(p.relative_to(OUT)):pin(p.read_bytes()) for p in sorted((OUT/"transport").iterdir())})
for n,p in report["outputs"].items():need(pin((SRC/n).read_bytes())==p,"complete original census unchanged at end")
print(json.dumps(summary,sort_keys=True),flush=True)
