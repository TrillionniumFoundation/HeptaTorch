import hashlib,json,re,resource,signal,types
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
R=Path("/home/qq/HeptaTorch-work/owner-memory-format-extension-r70-v1/clone-view-repair-v1")
P=R/"result-v1/package";OP=Path("/home/qq/HeptaTorch-work/source-rel8-on-c7e29b87-r69-v1/source/package")
br=(P/"tools/current_runtime/build.py").read_bytes();assert hashlib.sha256(br).hexdigest()=="64e525f4977b0f942df1c47b09044d4b998f1e35df0c7c964f53dd63c4db8b3d"
B=types.ModuleType("fixed_builder");B.__file__=str(P/"tools/current_runtime/build.py");exec(compile(br,B.__file__,"exec"),B.__dict__)
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def census(package,expected):
 source=package/"source82/tools/current_runtime/source";m=json.loads((source/"manifest.json").read_bytes());runtime=(source/"runtime.hepta").read_bytes();assert hashlib.sha256(runtime).hexdigest()==expected
 rows=[]
 for e in m["units"]:
  b=(source/e["path"]).read_bytes();assert hashlib.sha256(b).hexdigest()==e["sha256"];q=B.parse_source(b,unit=True)
  imported=0;allcalls=0
  for body in q["definitions"].values():
   targets=B.CALL.findall(body);allcalls+=len(targets);imported+=sum(n.decode()in q["imports"]for n in targets)
  rows.append({"name":e["name"],"path":e["path"],"source":pin(b),"defined":q["functions"],"imports":len(q["imports"]),"declarations":len(q["signatures"]),"blocks":q["blocks"],"instructions":q["instructions"],"imported_call_instructions":imported,"all_call_instructions":allcalls})
 return{"runtime":pin(runtime),"units":rows,"imported_call_instructions":sum(r["imported_call_instructions"]for r in rows),"all_call_instructions":sum(r["all_call_instructions"]for r in rows),"all_defined":sum(r["defined"]for r in rows)},B.parse_source(runtime)["definitions"]
old,of=census(OP,"c7e29b87f2341185639bb8fd4fc63b63b583802e186b39c05c87baa3f11f36fd");new,nf=census(P,"4a70fd0cf6c233ed2219ec055addd887294e25dda02699be5d9a0fc870d6b533")
assert old["imported_call_instructions"]==27897
patch=json.loads((R/"PATCH.v1.json").read_bytes())
for c in patch["changes"]:
 assert of[c["name"]]==c["before"].encode()and nf[c["name"]]==c["after"].encode()
 oldids=set(re.findall(rb"^  ([A-Za-z0-9_]+):",c["before"].encode(),re.M))|set(re.findall(rb"\b([A-Za-z0-9_]+):[A-Za-z0-9_]+",b"\n".join(l for l in c["before"].encode().splitlines()if l.startswith(b"block "))))
 appended=c["blocks"].encode();newids=re.findall(rb"\b([A-Za-z0-9_]+):[A-Za-z0-9_]+",appended)
 assert len(newids)==len(set(newids))and not oldids.intersection(newids),"no appended SSA name collisions"
 assert c["after"].replace(c["blocks"],"").replace(c["after_line"],c["before_line"])==c["before"]
helper=patch["new_functions"][0]["body"]
def block(body,name):
 m=re.search(r"^block "+name+r"\([^\n]*\)\n(.*?)(?=^block |\Z)",body,re.M|re.S);assert m;return m[0]
original=block(of["half_view_direct_backward_selected_r47_v1"].decode(),"fields")
actual=block(helper,"view")
def operations(text,until):
 out=[]
 for line in text.splitlines()[1:]:
  if line.startswith("  "):out.append(line)
  if re.match(r"  "+until+r":",line):break
 return out
a=operations(original,"selected");b=operations(actual,"cvt_selected");assert len(a)==len(b)
rename={"fs":"cvt_s","fnode":"cvt_n"}
for left,right in zip(a,b):
 lm=re.fullmatch(r"  ([A-Za-z0-9_]+):([A-Za-z0-9_]+) = (.*)",left);rm=re.fullmatch(r"  ([A-Za-z0-9_]+):([A-Za-z0-9_]+) = (.*)",right);assert lm and rm
 assert lm[2]==rm[2]
 renamed=re.sub(r"\b[A-Za-z_][A-Za-z0-9_]*\b",lambda m:rename.get(m[0],m[0]),lm[3])
 assert renamed==rm[3],(left,right,renamed)
 rename[lm[1]]=rm[1]
calls={n:[x.decode()for x in B.CALL.findall(body)]for n,body in nf.items()}
seen=set()
def visit(n,active):
 assert n not in active,("cycle",n,active)
 if n in seen:return
 seen.add(n)
 for c in calls.get(n,[]):visit(c,active+[n])
visit("native_half_contiguous_view_graph_r70_v1",[])
assert not set(c["name"]for c in patch["changes"])&seen,"private closure cannot reach new callers"
r={"schema":"heptatorch.lowp-contiguous.clone-view.import-census-and-private-scope.v1","status":"PASS_COMPLETE64_CENSUS_AND_COMPLETE_DECLARED_SOURCE_RELATION","old":old,"new":new,"terminal_selector_complete_alpha_operations":len(a),"terminal_selector_alpha_map":rename,"old_terminal_return_select_replaced_by_bounded_clone_loop_branch":True,"private_closure_count":len(seen),"private_closure":sorted(seen),"all3_full_bodies_reversed":True,"no_new_SSA_name_collisions":True,"native_executed":False,"VM_executed":False,"all14_caps":B.LIMITS,"arbitrary_corrupt_Owner_firsttrap_proven":False}
out=R/"COMPLETE64_CENSUS_AND_SCOPE.json";raw=(json.dumps(r,sort_keys=True,indent=2)+"\n").encode()
with out.open("xb")as f:assert f.write(raw)==len(raw)
assert out.read_bytes()==raw
print(json.dumps({"path":str(out),"pin":pin(raw),"old_imported":old["imported_call_instructions"],"new_imported":new["imported_call_instructions"],"private_closure_count":len(seen),"terminal_alpha_operations":len(a)}))
