"""Materialize the bounded nested-view increment on exact unary-plus-getter source."""
import copy,hashlib,json,os,pathlib,re,stat,sys,time,types
R=pathlib.Path("/var/tmp/HeptaTorch-numeric-f64-nested-view-v1")
B=R/"basis-a4-inputs-v1"
OUT=R/"candidate-v2"
assert not OUT.exists()
REQUEST=R/"source-request-v2.json"
EXPECTED_REQUEST="495159419e06a46f364e799436a0095f99f34b3600f6e235da51d3961096b599"
def sha(b):return hashlib.sha256(b).hexdigest()
def ph(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and s.st_nlink==1,str(p)
 return dict(device=s.st_dev,inode=s.st_ino,mode=s.st_mode,links=s.st_nlink,bytes=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
bound={}
def read(p,expected=None):
 a=ph(p);b=p.read_bytes();assert ph(p)==a
 if expected:assert sha(b)==expected,(str(p),sha(b),expected)
 bound[str(p)]={"bytes":len(b),"sha256":sha(b),"physical":a}
 return b
def write(p,b,mode=0o600):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno());os.fchmod(f.fileno(),mode)
def encoded(x):return(json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
def save(p,x):write(p,encoded(x))
started=time.monotonic()
python=pathlib.Path(sys.executable).resolve()
assert sha(read(python))=="52e0a13e60a981d8c4b6478be2ba5176f69da07948a056bf49cf6f077e30cb41"
read(pathlib.Path(__file__).resolve())
request=json.loads(read(REQUEST,EXPECTED_REQUEST))
basis_report=json.loads(read(B/"report.json"))
assert basis_report["status"]=="PASS_EXACT_FROZEN_COPIES" and basis_report["root_getter_preserved"] and basis_report["basis95_whole_source_inverse"]
assert basis_report["producer_inputs"]==37 and basis_report["native_copies"]==1
for row in basis_report["copies"]:
 p=pathlib.Path(row["copy"]);b=read(p,row["sha256"])
 assert len(b)==row["bytes"] and ph(p)==row["copy_physical"]
build=json.loads(read(B/"native/build-original.json","3cf3ba7d2d9538dc517d06fd7ea6cfde7b0bb10848b7dc61fb0fb4926f1e67e4"))
assert build["status"]=="PASS_NATIVE_BUILD_ONLY" and build["all_inputs_unchanged"] and not build["objects_reused"]
assert build["source_sha256"]==request["basis_source_sha256"] and build["native_sha256"]==request["basis_image_sha256"]
builder=B/"candidate/tools/current_runtime/build.py"
builder_raw=read(builder,"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46")
mod=types.ModuleType("unchanged_complete_builder");mod.__file__=str(builder)
exec(compile(builder_raw,str(builder),"exec"),mod.__dict__)
assert len(mod.LIMITS)==14 and mod.LIMITS==build["limits"]
source=B/"candidate/tools/current_runtime/source"
original=read(source/"runtime.hepta",request["basis_source_sha256"])
original_manifest=read(source/"manifest.json",request["basis_manifest_sha256"])
manifest=json.loads(original_manifest);assert len(manifest["units"])==31
original_parsed=mod.parse_source(original);assert original_parsed["functions"]==3757
changes=request["changes"];helpers=request["helpers"]
assert len(changes)==3 and len(helpers)==1
assert {r["name"]for r in changes}=={"to_strided_view","f64permview_relation_v1","f64permview_gradient_v1"}
assert helpers[0]["name"]=="f64nestedview_overlap_gradient_v1" and helpers[0]["unit"]=="scan3920v1_16"
assert not({r["name"]for r in helpers}&original_parsed["definitions"].keys())
runtime=original
for row in changes:
 before=row["before"].encode();after=row["after"].encode()
 assert sha(before)==row["before_sha256"]and sha(after)==row["after_sha256"]
 assert original_parsed["definitions"][row["name"]]==before and runtime.count(before)==1
 runtime=runtime.replace(before,after)
added=b"".join(r["body"].encode()for r in helpers);runtime+=added
for row in helpers:assert sha(row["body"].encode())==row["sha256"]
parsed_runtime=mod.parse_source(runtime);assert parsed_runtime["functions"]==3758
assert sha(parsed_runtime["definitions"]["gradient_get_public"])=="df29f877dd6fe80c73337ddb538abc5ae8a9973c7bcac16f4241b8d60b01a6ed"
for name in ["f64permview_source_v1","f64reshape_alias_v1","binary","f64binaryad_node_valid","f64binaryad_saved_check","f64binaryad_backward","halfgraph2914_previous_unary","f64ad_compute","f64mmad2806_previous_f64ad_node_valid","f64mmad2806_previous_f64ad_vjp_word","typedclone2711_previous_tensor_row_release"]:
 assert parsed_runtime["definitions"][name]==original_parsed["definitions"][name]
inverse=runtime
assert inverse.endswith(added);inverse=inverse[:-len(added)]
for row in reversed(changes):
 after=row["after"].encode();before=row["before"].encode()
 assert inverse.count(after)==1;inverse=inverse.replace(after,before)
assert inverse==original
# Narrow static checks catch undefined values and edge/signature mismatches;
# the unchanged native compiler remains the HIA semantic authority.
def check_new_body(name,body):
 lines=body.decode().splitlines();blocks={};current=None
 for line in lines:
  if line.startswith("block "):
   match=re.fullmatch(r"block ([A-Za-z_][A-Za-z_0-9]*)\(([^)]*)\)",line)
   assert match,("block",name,line)
   parameters=[x.split(":")for x in match[2].split(",")]if match[2]else[]
   assert len(parameters)<=16 and len(dict(parameters))==len(parameters)
   current=[dict(parameters),[]];assert match[1]not in blocks;blocks[match[1]]=current
  elif line.startswith("  "):assert current is not None;current[1].append(line.strip())
 for label,(params,statements)in blocks.items():
  values=dict(params);terminated=False
  def types_of(text):
   args=text.split(",")if text else[]
   assert all(x in values for x in args),(name,label,"unknown",text,sorted(values))
   return tuple(values[x]for x in args)
  for statement in statements:
   assert not terminated,(name,label,"after terminator")
   assignment=re.fullmatch(r"([A-Za-z_][A-Za-z_0-9]*):([a-z0-9]+) = ([a-z0-9_.]+)\(([^)]*)\)(?: (.*))?",statement)
   if assignment:
    dest,kind,operation,args,metadata=assignment.groups();assert dest not in values,(name,label,dest)
    argument_types=types_of(args)
    if operation=="call":
     target=json.loads(metadata)["function"];signature=parsed_runtime["signatures"].get(target)
     if signature is not None:assert tuple(x.decode()for x in signature[0])==argument_types and tuple(x.decode()for x in signature[1])==(kind,),(name,label,target,argument_types,signature)
    values[dest]=kind;continue
   jump=re.fullmatch(r"jump ([A-Za-z_][A-Za-z_0-9]*)\(([^)]*)\)",statement)
   branch=re.fullmatch(r"branch ([A-Za-z_][A-Za-z_0-9]*) ([A-Za-z_][A-Za-z_0-9]*)\(([^)]*)\) ([A-Za-z_][A-Za-z_0-9]*)\(([^)]*)\)",statement)
   ret=re.fullmatch(r"ret\(([^)]*)\)",statement)
   if jump:edges=[(jump[1],jump[2])]
   elif branch:
    assert values.get(branch[1])=="bool",(name,label,branch[1])
    edges=[(branch[2],branch[3]),(branch[4],branch[5])]
   elif ret:
    assert types_of(ret[1])==("u64",);terminated=True;continue
   else:raise AssertionError((name,label,statement))
   for target,args in edges:
    assert target in blocks,(name,label,target)
    assert types_of(args)==tuple(blocks[target][0].values()),(name,label,target,args)
   terminated=True
  assert terminated,(name,label,"unterminated")
 return {"function":name,"blocks":len(blocks),"instructions":body.count(b" = "),"status":"PASS_LOCAL_EDGE_AND_CALL_CHECK"}
static_checks=[check_new_body(r["name"],r["after"].encode())for r in changes]
static_checks +=[check_new_body(r["name"],r["body"].encode())for r in helpers]
target=copy.deepcopy(manifest);target["name"]="f64_bounded_nested_view_ad_v2";target.pop("expected_native_sha256",None)
target["runtime"].update(sha256=sha(runtime),**{k:parsed_runtime[k]for k in("functions","blocks","instructions")})
files={"runtime.hepta":runtime};unit_deltas=[];envelopes=[];baseline_calls=0;candidate_calls=0
for entry in target["units"]:
 relative=entry["path"];old=read(source/relative,entry["sha256"])
 parsed_old=mod.parse_source(old,unit=True)
 baseline_calls+=sum(n.decode()not in parsed_old["definitions"]for b in parsed_old["definitions"].values()for n in mod.CALL.findall(b))
 new=old
 for row in changes:new=new.replace(row["before"].encode(),row["after"].encode())
 local_helpers=[r for r in helpers if r["unit"]==entry["name"]]
 original_exports=None;new_exports=None
 if local_helpers:
  export=re.search(rb"(?m)^exports\(([^)]*)\)\n",new);assert export
  original_exports=export[0];new_exports=b"exports("+export[1]+b","+b",".join(r["name"].encode()for r in local_helpers)+b")\n"
  new=new.replace(original_exports,new_exports,1)+b"".join(r["body"].encode()for r in local_helpers)
 removed=[];added_headers=[];missing=[]
 if new!=old:
  definitions={}
  for match in mod.HEADER.finditer(new):
   if match[5]==b"external()":continue
   finish=new.index(b"\nend\n",match.end())+5;definitions[match[1].decode()]=new[match.start():finish]
  calls={name.decode()for body in definitions.values()for name in mod.CALL.findall(body)}
  for match in list(mod.HEADER.finditer(new)):
   if match[5]==b"external()"and match[1].decode()not in calls:removed.append(match[0])
  for header in removed:assert new.count(header)==1;new=new.replace(header,b"")
  signatures={m[1].decode()for m in mod.HEADER.finditer(new)}
  missing=sorted(calls-signatures)
  for name in missing:
   provider=parsed_runtime["definitions"][name];header=mod.HEADER.match(provider)[0]
   header=re.sub(rb"entry\([A-Za-z_][A-Za-z_0-9]*\)\n$",b"external()\n",header);added_headers.append(header)
  first=next(mod.HEADER.finditer(new)).start()
  new=new[:first]+b"".join(added_headers)+new[first:]
 parsed=mod.parse_source(new,unit=True)
 candidate_calls+=sum(n.decode()not in parsed["definitions"]for b in parsed["definitions"].values()for n in mod.CALL.findall(b))
 if new!=old:
  first_old=next(m for m in mod.HEADER.finditer(old)if m[5]!=b"external()").start()
  first_new=next(m for m in mod.HEADER.finditer(new)if m[5]!=b"external()").start()
  inverse_unit=new[first_new:]
  for row in reversed(local_helpers):
   body=row["body"].encode();assert inverse_unit.count(body)==1;inverse_unit=inverse_unit.replace(body,b"")
  for row in reversed(changes):inverse_unit=inverse_unit.replace(row["after"].encode(),row["before"].encode())
  inverse_unit=old[:first_old]+inverse_unit;assert inverse_unit==old
  entry.pop("expected_object_sha256",None)
  unit_deltas.append({"name":entry["name"],"before_sha256":sha(old),"after_sha256":sha(new),"added_functions":[r["name"]for r in local_helpers],"added_imports":missing,"removed_imports":[h.decode()for h in removed],"before_prefix":old[:first_old].decode(),"after_prefix":new[:first_new].decode(),"complete_inverse":True})
 else:entry["expected_object_sha256"]=next(x["object_sha256"]for x in build["units"]if x["name"]==entry["name"])
 entry["sha256"]=sha(new);files[relative]=new
 envelopes.append({"name":entry["name"],"bytes":len(new),"functions":parsed["functions"],"signatures":len(parsed["signatures"]),"blocks":parsed["blocks"],"instructions":parsed["instructions"]})
assert baseline_calls<=32768 and candidate_calls<=32768,(baseline_calls,candidate_calls)
assert [r["name"]for r in unit_deltas]==["scan3920v1_03","scan3920v1_16","scan3920v1_27"]
files["manifest.json"]=encoded(target)
virtual=OUT/"tools/current_runtime/source"
def bind(p,expected):
 b=files[str(p.relative_to(virtual))];assert sha(b)==expected;return b
_,_,summary=mod.check_sources(target,virtual,bind)
assert summary["units_planned"]==31 and summary["functions"]==3758
OUT.mkdir()
for relative,b in sorted(files.items()):write(virtual/relative,b)
write(OUT/"tools/current_runtime/build.py",builder_raw)
inspector=read(B/"candidate/tools/stack_budget/inspect_stack.py","71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92")
write(OUT/"tools/stack_budget/inspect_stack.py",inspector)
for row in changes:
 write(OUT/"delta/before"/(row["name"]+".hepta"),row["before"].encode())
 write(OUT/"delta/after"/(row["name"]+".hepta"),row["after"].encode())
for row in helpers:write(OUT/"delta/added"/(row["name"]+".hepta"),row["body"].encode())
for p,want in list(bound.items()):
 path=pathlib.Path(p);assert ph(path)==want["physical"]and sha(path.read_bytes())==want["sha256"]
outputs={str(path.relative_to(OUT)):{"bytes":path.stat().st_size,"sha256":sha(path.read_bytes()),"physical":ph(path)}for path in sorted(OUT.rglob("*"))if path.is_file()}
report={"schema":"heptatorch.f64.nested-view.source.materialization.v1","status":"PASS_SOURCE_ENVELOPE_AND_COMPLETE_INVERSES_NATIVE_NOT_RUN","elapsed_seconds":time.monotonic()-started,"inputs":bound,"inputs_physically_unchanged":True,"outputs":outputs,"source_sha256":sha(runtime),"manifest_sha256":sha(files["manifest.json"]),"source_bytes":len(runtime),"functions":3758,"basis_source_sha256":request["basis_source_sha256"],"basis_image_sha256":request["basis_image_sha256"],"changed_functions":[r["name"]for r in changes],"added_functions":[r["name"]for r in helpers],"complete_runtime_inverse":True,"unit_deltas":unit_deltas,"static_checks":static_checks,"baseline_external_calls":baseline_calls,"external_calls":candidate_calls,"external_calls_limit":32768,"unit_envelopes":envelopes,"limits":mod.LIMITS,"summary":summary,"compiler_executed":False,"native_executed":False,"source33_qualified":False,"original35_qualified":False,"default_promoted":False}
save(OUT/"source-materialization.json",report)
print(json.dumps({k:report[k]for k in("status","elapsed_seconds","source_sha256","manifest_sha256","source_bytes","functions","external_calls","changed_functions","added_functions")},sort_keys=True))
