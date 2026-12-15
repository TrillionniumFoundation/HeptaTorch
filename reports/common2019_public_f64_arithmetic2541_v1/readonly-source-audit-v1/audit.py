import hashlib,json,re,sys,types
from pathlib import Path
p=json.load(sys.stdin);source_path=Path("/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/native/runtime.hepta");old_path=Path("/home/qian-qi/heptatorch-1b03-public192-current2019-src-v2/original800/runtime.hepta")
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path,pin):
 a=path.stat();raw=path.read_bytes();b=path.stat();assert(a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(b.st_dev,b.st_ino,b.st_size,b.st_mtime_ns,b.st_ctime_ns)and sha(raw)==pin;return raw
source=read(source_path,"0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6");old=read(old_path,"aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c")
def functions(raw,count):
 matches=list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z_0-9]*)\\([^\\n]* entry\\([A-Za-z_][A-Za-z_0-9]*\\)\\n.*?^end\\n",raw,re.M|re.S));result={m[1].decode():m[0]for m in matches};assert len(matches)==len(result)==count;assert raw[:matches[0].start()]+b"".join(result.values())==raw;return result
# Use the exact archived parser expression, avoiding a synthesized numeric evaluator.
pattern=rb"^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]* entry\([A-Za-z_][A-Za-z_0-9]*\)\n.*?^end\n"
def split(raw,count):
 matches=list(re.finditer(pattern,raw,re.M|re.S));result={m[1].decode():m[0]for m in matches};assert len(matches)==len(result)==count and raw[:matches[0].start()]+b"".join(result.values())==raw;return result
actual=split(source,2019);original=split(old,800)
def calls(body):
 names=[]
 for line in body.splitlines():
  if b" = call("in line:
   data=json.loads(line[line.index(b"{"):]);assert set(data)=={"function"};names.append(data["function"])
  else:assert b'{"function":'not in line
 assert len(names)==len(re.findall(rb"\\bcall\\(",body));return set(names)
def callset(body):
 rows=[line for line in body.splitlines()if b" = call("in line];names=set()
 for line in rows:
  data=json.loads(line[line.index(b"{"):]);assert set(data)=={"function"};names.add(data["function"])
 assert sum(b" = call("in line for line in body.splitlines())==body.count(b"call(")
 return names
def closure(mapping,name):
 seen=set();outside=set();todo=[name]
 while todo:
  current=todo.pop()
  if current in seen:continue
  if current not in mapping:outside.add(current);continue
  seen.add(current);todo.extend(callset(mapping[current]))
 return seen,outside
prior,old_external=closure(original,"public_f64_binary");now,new_external=closure(actual,"public_f64_binary")
changed=sorted(n for n in now&original.keys()if actual[n]!=original[n]);same={n:sha(actual[n])for n in sorted(now&original.keys())if actual[n]==original[n]}
assert actual["public_f64_binary"]==original["public_f64_binary"]
assert sha(p["routes"].encode())=="75cffaf9d44a16b22e582a5141d74d86f995f5c4dd3d48cc77d3298bb5d834f9"
h=types.ModuleType("fixed_readonly_actual_hia_routes");h.__file__="source_request/command_routes.py";exec(compile(p["routes"],h.__file__,"exec",dont_inherit=True,optimize=0),h.__dict__)
cases=types.ModuleType("complete_original_literal_public2541_inputs");cases.__file__="source_request/cases.py";exec(compile(p["cases"],cases.__file__,"exec",dont_inherit=True,optimize=0),cases.__dict__)
assert len(cases.CASES)==2541
pairs=sorted({(cases.dtype(x["left"]),cases.dtype(x["right"]))for x in cases.CASES});routes=[]
for pair in pairs:
 for op in (1,2,3,4):
  args=(("state",),op,("left",),("right",))
  def reader(target,operands):
   if target!="tensor_dtype":return False,None
   assert operands in ((args[0],args[2]),(args[0],args[3]));return True,pair[0]if operands[1]==args[2]else pair[1]
  new=h.trace(actual["public_f64_binary"],args,reader);prior_trace=h.trace(original["public_f64_binary"],args,reader)
  assert new==prior_trace;routes.append({"dtype_pair":pair,"operation":op,"target":new[0],"arguments":new[1],"path":new[2]})
report={"status":"PASS_READONLY_ACTUAL2019_PUBLIC2541_DEPENDENCY_AND_ROUTE_AUDIT","native_executed":False,"Torch_executed":False,"runtime_qualification_transferred":False,"complete_source_sha256":sha(source),"complete_original800_sha256":sha(old),"case_source_sha256":sha(p["cases"].encode()),"case_count":len(cases.CASES),"case_sha256":cases.CASE_SHA256,"group_counts":cases.GROUP_COUNTS,"literal_dtype_pairs":pairs,"all_current_and_old_whole_dispatch_bodies_equal":True,"all_literal_pair_route_traces_equal":True,"routes":routes,"original_dependency_count":len(prior),"actual_dependency_count":len(now),"changed_dependencies":changed,"unchanged_dependencies":same,"old_external":sorted(old_external),"actual_external":sorted(new_external),"new_dependency_names":sorted(now-original.keys()),"fault_opcode125_sites":p["run"].count("(125,")+p["run"].count("'<8Q',125,"),"original_gate_source_sha256":sha(p["run"].encode())}
assert read(source_path,sha(source))==source and read(old_path,sha(old))==old
print(json.dumps(report,sort_keys=True))
