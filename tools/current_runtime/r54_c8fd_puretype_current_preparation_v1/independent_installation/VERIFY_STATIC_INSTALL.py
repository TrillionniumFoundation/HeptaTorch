"""Read-only independent data/AST audit; never import or execute the installer, binder, native code, or models."""
from pathlib import Path
import ast,hashlib,json
D=Path("/workspace/scratch/d5c0a953b5f8/type54-static/prepared-route")
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def unique(items):
 d={}
 for k,v in items:need(k not in d,"unique JSON member");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in()).throw(ValueError(x)))
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def constant(raw,name="FIXED"):
 tree=ast.parse(raw);nodes=[n for n in tree.body if isinstance(n,ast.Assign)and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)and n.targets[0].id==name]
 need(len(nodes)==1,"one exact source constant");v=nodes[0].value
 need(isinstance(v,ast.Call)and isinstance(v.func,ast.Attribute)and isinstance(v.func.value,ast.Name)and v.func.value.id=="json"and v.func.attr=="loads"and len(v.args)==1,"literal JSON source constant")
 return parse(ast.literal_eval(v.args[0]))
def inverse(z):
 before=z["before"]["whole_utf8"].encode();after=z["after"]["whole_utf8"].encode()
 need(pin(before)=={k:z["before"][k]for k in("bytes","sha256")}and pin(after)=={k:z["after"][k]for k in("bytes","sha256")},"entire inverse source identities")
 if "edits"in z:
  current=before
  for e in z["edits"]:
   a,b=e["before"].encode(),e["after"].encode();at=e["offset"]
   need(pin(current)==e["whole_before"]and current.count(a)==1 and current[at:at+len(a)]==a,"complete unique inverse preimage")
   current=current[:at]+b+current[at+len(a):];need(pin(current)==e["whole_after"],"complete forward bytes")
  need(current==after,"complete final source")
  for e in z["edits"][::-1]:
   a,b=e["before"].encode(),e["after"].encode();at=e["offset"]
   need(pin(current)==e["whole_after"]and current[at:at+len(b)]==b,"complete reverse preimage")
   current=current[:at]+a+current[at+len(b):];need(pin(current)==e["whole_before"],"complete reverse bytes")
  need(current==before,"whole original source restored");return dict(kind="source",steps=len(z["edits"]),before=pin(before),after=pin(after))
 a,b=parse(before),parse(after);restored=dict(b)
 for k in z["fields"]:
  if k in a:restored[k]=a[k]
  else:restored.pop(k,None)
 need(restored==a and enc(restored)==before and all(a.get(k)!=b.get(k)or(k in a)!=(k in b)for k in z["fields"]),"complete exact metadata inverse")
 return dict(kind="metadata",steps=len(z["fields"]),before=pin(before),after=pin(after))
ledger_raw=(D/"COMPLETE_ROUTE_DELIVERY_LEDGER.json").read_bytes();need(git(ledger_raw)=="e4d3a9e5ea7b468156097a582abae3ba331a4112","entire prepared ledger")
ledger=parse(ledger_raw);rows={x["name"]:x for x in ledger["artifacts"]}
names=("INSTALL.py","INSTALL_REQUEST.ready.json","INSTALL_LAUNCH.ready.json","INSTALL_WHOLE_INVERSE.json","BIND_CURRENT_PHASE.py","RUN_BIND_PHASE.py")
read={}
for n in names:
 b=(D/n).read_bytes();r=rows[n];need(pin(b)=={k:r[k]for k in("bytes","sha256")}and git(b)==r["sha"],"entire exact local control "+n);read[n]=b
install=read["INSTALL.py"];fixed=constant(install);q=parse(read["INSTALL_REQUEST.ready.json"]);launch=parse(read["INSTALL_LAUNCH.ready.json"])
need(pin(read["INSTALL_REQUEST.ready.json"])==fixed["request"]and launch["stdin"].encode()==read["INSTALL_REQUEST.ready.json"],"exact raw request bytes and source pin")
need(q["ready"]is True and q["all_native_capture_contract_launches_unbound"]is True and q["root"]==fixed["root"]and q["input_root"]==fixed["input_root"],"fixed separate input and output roots")
budget=dict(cpu_seconds=15,wall_alarm_seconds=30,outer_timeout_seconds=35,memory_max_bytes=268435456)
need(q["resource"]==fixed["resource"]==budget and launch["timeout_seconds"]==35 and launch["memory_max_bytes"]==268435456 and launch["nice"]==19,"original installer budget")
need(launch["args"]==["-I","-S","-B",fixed["input_root"]+"/INSTALL.py"]and launch["executable"]=="/usr/bin/python3"and launch["host"]=="ai395"and launch["env"]=={},"direct exact installer argv")
need(b"resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)"in install,"actual resource statements")
files={};docs={};parts=[];syntax=[];inv={}
for doc in q["documents"]:
 rawparts=[]
 for row in doc["parts"]:
  name=Path(row["path"]).name
  need(str(Path(row["path"]).parent)==fixed["input_root"],"part source parent")
  wrapper=(D/(name+".json")).read_bytes();raw=parse(wrapper)["whole_utf8"].encode()
  need(pin(raw)=={k:row[k]for k in("bytes","sha256")}and git(raw)==rows[name]["sha"],"exact unwrapped part "+name)
  rawparts.append(raw);parts.append(dict(path=row["path"],**pin(raw),git_blob=git(raw)))
 raw=b"".join(rawparts);need(pin(raw)==doc["whole"]==fixed["document_pins"][doc["name"]],"complete two document identities")
 value=parse(raw);need(value["root"]==fixed["root"],"document root");docs[doc["name"]]=dict(value=value,identity=pin(raw),filename=doc["filename"])
 for r in value["files"]:
  path=r["path"];b=r["whole_utf8"].encode();expected=fixed["files"][path]
  need(path not in files and pin(b)=={k:r[k]for k in("bytes","sha256")}=={k:expected[k]for k in("bytes","sha256")}and git(b)==expected["git_blob"],"exact complete file closure "+path)
  need(Path(path).is_relative_to(fixed["root"])and ".."not in Path(path).parts,"all fixed payloads remain under output root")
  files[path]=b
  if path.endswith(".py"):ast.parse(b,filename=path);compile(b,path,"exec");syntax.append(path)
  elif path.endswith(".json"):
   z=parse(b)
   if isinstance(z,dict)and all(isinstance(z.get(k),dict)and"whole_utf8"in z[k]for k in("before","after"))and("edits"in z or"fields"in z):inv[path]=inverse(z)
need(len(parts)==18 and len(docs["assets"]["value"]["files"])==99 and len(docs["supplemental"]["value"]["files"])==29 and len(files)==128 and set(files)==set(fixed["files"])and len(syntax)==63 and len(inv)==11,"entire declared populations")
need(q["copy_files"]==docs["assets"]["value"]["copy_files"]and len(q["copy_files"])==2,"exact two copies")
for c in q["copy_files"]:need(c["destination"].startswith(fixed["root"]+"/")and c["destination"]not in files,"copy target domains")
unbound=[]
for path,b in files.items():
 if path.endswith("LAUNCH.unbound.json"):need(parse(parse(b)["stdin"])["ready"]is False,"unbound launch");unbound.append(path)
 if path.endswith("REQUEST.unbound.json"):need(parse(b)["ready"]is False,"unbound request");unbound.append(path)
installer_inverse=inverse(parse(read["INSTALL_WHOLE_INVERSE.json"]));need(installer_inverse["steps"]==3,"all three installer edits")
def funcs(raw):
 s=raw.decode();return{n.name:ast.get_source_segment(s,n)for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
old=parse(read["INSTALL_WHOLE_INVERSE.json"])["before"]["whole_utf8"].encode();a,b=funcs(old),funcs(install)
need(len(a)==7 and all(b[k]==v for k,v in a.items()),"all original seven installer helper bodies")
binder=constant(read["BIND_CURRENT_PHASE.py"]);runner=constant(read["RUN_BIND_PHASE.py"])
need(binder["root"]==runner["root"]==fixed["root"]and binder["profile"]==ledger["current_profile"],"complete binder current profile")
need(binder["copy_files"]==q["copy_files"],"binder exact copies")
need(binder["assets"]==dict(path=fixed["root"]+"/"+docs["assets"]["filename"],**docs["assets"]["identity"]),"binder whole assets document")
for name,row in binder["templates"].items():need(row["path"]in files and pin(files[row["path"]])=={k:row[k]for k in("bytes","sha256")},"all binder template identities "+name)
need(runner["factory"]["path"]in files and files[runner["factory"]["path"]]==read["BIND_CURRENT_PHASE.py"]and pin(files[runner["factory"]["path"]])=={k:runner["factory"][k]for k in("bytes","sha256")},"runner complete factory")
need(runner["resource"]==dict(cpu_seconds=30,wall_alarm_seconds=60,outer_timeout_seconds=65,memory_max_bytes=536870912),"phase runner original budget")
phase={}
for name in("native","capture","contract"):
 request=parse(files[binder["templates"][name+"_request"]["path"]]);la=parse(files[binder["templates"][name+"_launch"]["path"]])
 need(request["ready"]is False,"unbound next phase "+name)
 if name!="contract":need(la["stdin"].encode()==files[binder["templates"][name+"_request"]["path"]],"same unbound raw phase request "+name)
 phase[name]=dict(request=pin(files[binder["templates"][name+"_request"]["path"]]),launch=pin(files[binder["templates"][name+"_launch"]["path"]]),outer_timeout_seconds=la["timeout_seconds"],memory_max_bytes=la["memory_max_bytes"],request_top_keys=sorted(request))
need(phase["native"]["outer_timeout_seconds"]==1800 and phase["native"]["memory_max_bytes"]==4294967296 and phase["capture"]["outer_timeout_seconds"]==65 and phase["capture"]["memory_max_bytes"]==536870912 and phase["contract"]["outer_timeout_seconds"]==2100 and phase["contract"]["memory_max_bytes"]==2147483648,"all original downstream outer budgets")
report=dict(schema="r54.c8fd.puretype.independent-install-static-audit.v1",status="PASS_EXACT_STATIC_INSTALL_CLOSURE_AND_BINDER_IDENTITIES",ledger=dict(git_blob=git(ledger_raw),**pin(ledger_raw)),controls={n:dict(git_blob=git(v),**pin(v))for n,v in read.items()},parts=parts,documents={k:v["identity"]for k,v in docs.items()},fixed_files=128,python_AST_compile_count=63,whole_payload_inverses=inv,installer_inverse=installer_inverse,original_seven_helpers=sorted(a),copy_sources=q["copy_files"],phase_templates=phase,unbound_request_and_launch_count=len(unbound),installer_resource=budget,original_populations=ledger["original_populations"],runtime_execution_assessed=False,H_operations=0,project_inputs_modified=False,native_or_model_executed=False,full_contract_qualification=False,execution_preconditions=["19 input files use18 decoded raw fragments plus the exact INSTALL.py","current output root must not exist","both exact original source and supervised native copy inputs must exist and remain stable","after installation each phase requires its own actual report and bound request"],source_reader_scope="Original7-field identity helpers preserved; no claim of descriptor-walk or9-field original32 reader equivalence")
print(enc(report).decode(),end="")
