import ast,base64,collections,difflib,gzip,hashlib,json,os,stat,sys,types
from pathlib import Path
q=json.load(sys.stdin);O=Path(q["root"]);os.umask(0o077)
if not(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize):raise SystemExit("isolated package builder")
if not O.is_absolute()or O.exists():raise SystemExit("new package root")
O.mkdir(parents=True,mode=0o700);H=O/"package";H.mkdir(mode=0o700)
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");inputs={};files={};decoded={}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def js(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def ph(p):return{k:str(getattr(p.lstat(),k))for k in F}
def read(p,e=None):
 p=Path(p);s=p.lstat();need(p.is_absolute()and stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents)),"direct single regular source")
 a=ph(p);b=p.read_bytes();need(a==ph(p),"stable whole input");r={**pin(b),"physical":a}
 if e:need(all(r[k]==e[k]for k in("bytes","sha256")),"exact input "+str(p))
 need(str(p)not in inputs or inputs[str(p)]==r,"same physical source");inputs[str(p)]=r;return b
def put(rel,b):
 p=H/rel;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"complete write");f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"complete output readback");b.decode("utf-8");files[rel]={**pin(b),"git_blob":git(b),"physical":ph(p)};return files[rel]
def copied(rel,p,e=None,compressed=False):
 b=read(p,e)
 if compressed:
  z=gzip.compress(b,compresslevel=9,mtime=0);put(rel,base64.b64encode(z)+b"\n");decoded[rel]={"gzip":pin(z),"decoded":pin(b),"source_path":str(p)}
 else:put(rel,b)
 return b
(H.parent/"run.py").write_bytes(q["script"].encode());(H.parent/"request.json").write_bytes(js(q))
source=Path(q["native_root"]);S=source/"candidate";parent=source/"inverse-parent"
sr=json.loads(read(q["source_report"]["path"],q["source_report"]));need(sr["status"]=="PASS_COMPLETE_SOURCE_BODY_DAG_LIMITS_AND_INVERSE","source qualification")
for p,r in {**sr["inputs"],**sr["outputs"]}.items():
 read(p,r);need(inputs[p]==r,"source producer nine fields")
builder=read(S/"tools/current_runtime/build.py",q["builder"]);B=types.ModuleType("fixed_sum_builder");B.__file__=str(S/"tools/current_runtime/build.py");exec(compile(builder,B.__file__,"exec"),B.__dict__)
need(B.LIMITS==q["limits"],"same fourteen caps")
sides={};layouts={};side_definitions={}
for side,R in(("parent",parent),("target",S)):
 mr=read(R/"tools/current_runtime/source/manifest.json");M=json.loads(mr,object_pairs_hook=B.unique_object);source_root=R/"tools/current_runtime/source"
 rr,units,summary=B.check_sources(M,source_root,lambda p,sha:read(p,{"bytes":p.stat().st_size,"sha256":sha}))
 table={"tools/current_runtime/source/manifest.json":pin(mr),"tools/current_runtime/source/"+M["runtime"]["path"]:pin(rr)};layouts[side]={}
 for e,raw,u in units:
  table["tools/current_runtime/source/"+e["path"]]=pin(raw)
  if e["name"]not in B.SUPPORT:
   defs=u["definitions"];order=list(defs);first=raw.index(defs[order[0]])if order else len(raw);prefix=raw[:first]
   need(prefix+b"".join(defs[n]for n in order)==raw,"full ordered unit prefix/body image")
   layouts[side][e["name"]]={"path":e["path"],"prefix":prefix.decode(),"functions":order}
 for rel in("tools/current_runtime/build.py","tools/stack_budget/inspect_stack.py"):table[rel]=pin(read(R/rel))
 parsed=B.parse_source(rr);side_definitions[side]=parsed["definitions"]
 providers={n:(e["name"],n)for e,raw,u in units for n in u["exports"]};graph={}
 calls=0
 for e,raw,u in units:
  for n,b in u["definitions"].items():
   targets=[]
   for t in B.CALL.findall(b):
    name=t.decode()
    if name in u["definitions"]:targets.append((e["name"],name))
    else:need(name in providers and name in u["imports"],"scoped imports");targets.append(providers[name]);calls+=1
   graph[(e["name"],n)]=set(targets)
 need(calls==32768,"unchanged support-inclusive call cap")
 sides[side]={"files":table,"summary":{k:summary[k]for k in("functions","blocks","instructions","units_planned")},"source_calls_including_support":calls,"scoped_functions":len(graph),"distinct_call_edges":sum(map(len,graph.values()))}
 put("manifests/"+side+".json",mr)
need(sides["parent"]["files"]==q["expected_parent_files"],"entire public Node12 parent")
need(len(sides["parent"]["files"])==len(sides["target"]["files"])==45,"complete45 source files")
need(layouts["parent"]==layouts["target"],"all placements imports exports and prefix bytes identical")
changes={}
for n in q["names"]:
 old=read(source/"old"/(n+".hepta"));new=read(source/"new"/(n+".hepta"))
 need(old==side_definitions["parent"][n]and new==side_definitions["target"][n],"complete changed bodies")
 need(B.CALL.findall(old)==B.CALL.findall(new),"exact ordered call sequences")
 put("old/"+n+".hepta",old);put("new/"+n+".hepta",new)
 changes[n]={"old":"old/"+n+".hepta","new":"new/"+n+".hepta","before":pin(old),"after":pin(new)}
need(len(changes)==5 and all(b==side_definitions["target"][n]for n,b in side_definitions["parent"].items()if n not in changes),"other3936 bodies exact")
put("reference_build.py",builder);put("apply.py",q["apply"].encode());ast.parse(q["apply"])
put("apply_frontend.py",q["apply_frontend"].encode());ast.parse(q["apply_frontend"])
ld=js(layouts);lz=gzip.compress(ld,compresslevel=9,mtime=0);put("LAYOUTS.json.gz.b64",base64.b64encode(lz)+b"\n");decoded["LAYOUTS.json.gz.b64"]={"gzip":pin(lz),"decoded":pin(ld)}
contract={"schema":"heptatorch.sum-overloads32-source.r40.v1","parent":sides["parent"],"target":sides["target"],"changed_functions":changes,"unchanged_core_functions":3936,"whole_function_placement_unchanged":True,"ordered_static_calls_unchanged":True,"layouts":{"carrier":"LAYOUTS.json.gz.b64","gzip":pin(lz),"decoded":pin(ld)},"builder":pin(builder),"limits":B.LIMITS,"actual_cold_external_relocations":32768,"public_parent":{"namespace":"tools/current_runtime/gradfn_arithmetic12_source_r40_v1","commit":"389629af868377ffa810bc596e2873f50e59ee60"},"frontend_included":True,"numerical_qualification_transferred":False,"default_promoted":False,"all17_gates":"HOLD"}
put("CONTRACT.json",js(contract))
FE=Path(q["frontend_root"]);oldidx=json.loads(read(FE/"original/CLIENT_INPUTS.json"));newidxraw=read(FE/"CLIENT_INPUTS.json",q["frontend_index"]);newidx=json.loads(newidxraw)
need(len(oldidx)==len(newidx)==13 and set(oldidx)==set(newidx),"same thirteen frontend files")
for n in oldidx:
 old=read(FE/"original/client/heptatorch"/n,oldidx[n]);new=read(FE/"client/heptatorch"/n,newidx[n])
 if n!="_tensor.py":need(old==new,"other12 full modules unchanged")
 else:
  put("frontend/old/_tensor.py",old);put("frontend/new/_tensor.py",new)
fc={"schema":"heptatorch.sum-overloads32-frontend.r40.v1","parent":{"modules":oldidx,"tensor":"frontend/old/_tensor.py"},"target":{"modules":newidx,"tensor":"frontend/new/_tensor.py"},"changed_modules":["_tensor.py"],"full_inverse":True,"new_native_enum":{"11":"SumBackward1"},"source_report":q["frontend_report"],"native_name_guessed_by_Python":False}
put("FRONTEND.json",js(fc));put("frontend/CLIENT_INPUTS.json",newidxraw)
core=set(files)
put("INPUTS.json",js({"schema":"heptatorch.sum-overloads32-source-inputs.r40.v1","files":{n:{k:files[n][k]for k in("bytes","sha256")}for n in sorted(core)}}))
for n,b in q["inline_evidence"].items():put(n,b.encode())
for row in q["copies"]:copied(row["name"],row["path"],row.get("pin"),row.get("compressed",False))
fixture=Path(q["fixture"]["root"]);fixraw=read(q["fixture"]["index"]["path"],q["fixture"]["index"]);fix=json.loads(fixraw);put("frozen32/FIXTURE_INPUTS.json",fixraw)
for r in fix["files"]:copied("frozen32/"+r["path"],fixture/r["path"],r)
reference1=read(q["references"][0]["path"],q["references"][0]);reference2=read(q["references"][1]["path"],q["references"][1]);need(reference1==reference2,"two actual references entire bytes")
put("frozen32/capture1-rows.jsonl",reference1);put("frozen32/capture2-rows.jsonl",reference2)
guards=[]
for r in q["capture_roots"]:
 before=read(Path(r)/"installed-before.json");after=read(Path(r)/"installed-after.json");need(before==after,"entire12567 member identities same")
 members=json.loads(before);need(len(members)==12567 and sum(x["bytes"]for x in members.values())==751277549,"entire installed population and extent")
 guards.append({"root":r,"before":pin(before),"after":pin(after),"members":12567,"installed_bytes":751277549,"byte_identical":True})
put("evidence/reference-installation-guards.json",js(guards))
cold=[]
for c in q["cold_reports"]:
 raw=read(c["path"],c);rep=json.loads(raw);need(rep["status"]=="PASS_ONE_COLD_BUILD"and rep["actual_elf_external_calls"]==32768 and rep["native_compiler_and_linker_processes"]==42,"each actual cold")
 cold.append(rep["products"]["cold1"]["whole_products"])
need(len(cold[0])==len(cold[1])==45 and cold[0]==cold[1],"all45 full product bytes extent/hash tables identical")
put("evidence/two-cold-product-table.json",js({"products":cold[0],"all45_size_and_sha256_identical":True,"native_processes":84,"actual_ELF_each":32768,"source_only_preparer_did_not_compile":True}))
for p in q["proof_reports"]:
 r=json.loads(read(p["path"],p));need(r["cases"]==p["cases"]and r["passed"]==p["passed"]and r["failed"]==p["failed"]and r["lifetime_pass"]and r["complete_saved_wire_replay_equal"],"actual full numerical result")
put("DECODED_FILES.json",js(decoded))
readme=q["readme"].replace("INPUTS_SHA_PLACEHOLDER",files["INPUTS.json"]["sha256"])
put("README.md",readme.encode())
for p,r in list(inputs.items()):read(p,r);need(inputs[p]==r,"all original evidence bytes/nine fields unchanged")
for n,r in files.items():p=H/n;need(pin(p.read_bytes())=={k:r[k]for k in("bytes","sha256")}and ph(p)==r["physical"],"all package output bytes/nine fields unchanged")
table={"schema":"heptatorch.sum-overloads32.public-files.r40.v1","namespace":"tools/current_runtime/sum_overloads32_source_r40_v1","package":str(H),"files":[{"relative_path":n,"path":str(H/n),**r}for n,r in sorted(files.items())],"total_bytes":sum(r["bytes"]for r in files.values()),"core_index":{k:files["INPUTS.json"][k]for k in("bytes","sha256")},"all17_gates":"HOLD"}
tp=O/"publication-files.json";tp.write_bytes(js(table))
report={"schema":"heptatorch.sum-overloads32.public-package-preparation.r40.v1","status":"PASS_SOURCE_AND_EVIDENCE_PACKAGING","files":len(files),"source_files_per_side":45,"frontend_modules_per_side":13,"all45_cold_product_tables_identical":True,"inputs":inputs,"outputs":files,"native_executed":False,"Torch_executed":False,"source_apply_not_yet_executed":True,"publication_table":{"path":str(tp),**pin(tp.read_bytes())}}
rp=O/"report.json";rp.write_bytes(js(report));print(json.dumps({"status":report["status"],"files":len(files),"total_bytes":table["total_bytes"],"table":report["publication_table"],"report":{"path":str(rp),**pin(rp.read_bytes())},"inputs":{k:files["INPUTS.json"][k]for k in("bytes","sha256")}}),flush=True)
