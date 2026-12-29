import ast, hashlib, json, os, resource, signal, sys, time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(60,60))
resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
signal.alarm(60)
def pin(raw): return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def enc(x): return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def need(v,m):
 if not v: raise AssertionError(m)
def read(row):
 p=Path(row["path"]);need(p.is_file()and not any(x.is_symlink()for x in(p,*p.parents)),"regular pinned input")
 raw=p.read_bytes();need(pin(raw)=={k:row[k]for k in("bytes","sha256")},"full input pin "+str(p));return raw
def put(p,raw):
 p.parent.mkdir(parents=True,exist_ok=True)
 need(not any(x.is_symlink()for x in(p,*p.parents)),"no symlink output")
 if p.exists(): need(p.read_bytes()==raw,"existing exact control")
 else:
  with p.open("xb")as f:f.write(raw)
 need(p.read_bytes()==raw,"full materialized output")
 return {"path":str(p),**pin(raw)}
started=time.monotonic();rawq=sys.stdin.buffer.read();q=json.loads(rawq)
base=Path(q["base"]);need(str(base)=="/home/qq/HeptaTorch-work/r47-complex-rankn-fill-on-wide-integer-numeric-v1","new isolated root")
out=base/"preparation-v1";out.mkdir(parents=True,exist_ok=False)
put(out/"REQUEST.raw.json",rawq)
rows={}
for name,row in q["files"].items():
 p=Path(name);need(not p.is_absolute()and".."not in p.parts and str(p)==name,"safe relative control")
 raw=row["whole_utf8"].encode();need(pin(raw)=={k:row[k]for k in("bytes","sha256")},"whole transported control")
 rows[name]=put(base/"controls-v1"/name,raw)
 if name.endswith(".py"):ast.parse(raw,filename=name)
for filename in("WHOLE_INTEGRATE_CONTROL_INVERSE.json","WHOLE_NATIVE52_CONTROL_INVERSE.json"):
 r=json.loads(read(rows[filename]));a=r["before"]["whole_utf8"].encode();b=r["after"]["whole_utf8"].encode()
 need(pin(a)=={k:r["before"][k]for k in("bytes","sha256")}and pin(b)=={k:r["after"][k]for k in("bytes","sha256")},"whole control identities")
 cur=a
 for e in r["edits"]:
  x,y=e["before_utf8"].encode(),e["after_utf8"].encode();at=e["offset"]
  need(cur[at:at+len(x)]==x and cur.count(x)==1,"exact forward offset and span")
  cur=cur[:at]+y+cur[at+len(x):]
 need(cur==b,"whole forward controller")
 for e in reversed(r["edits"]):
  x,y=e["before_utf8"].encode(),e["after_utf8"].encode();at=e["offset"]
  need(cur[at:at+len(y)]==y,"exact reverse offset and span")
  cur=cur[:at]+x+cur[at+len(y):]
 need(cur==a,"whole reverse controller")
manifest=json.loads(read(rows["CONTROL_MANIFEST.json"]))
need(manifest["files"]=={k:{x:rows[k][x]for x in("bytes","sha256")}for k in manifest["files"]},"complete manifest identities")
I=json.loads(read(rows["PARENT_SOURCE_INDEX.json"]));actual={}
for g,n in(("source82",82),("client14",14),("canonical_client14",14)):
 need(len(I[g])==n,"whole110 group")
 for name,row in I[g].items(): actual[g+"/"+name]={"path":row["path"],**pin(read(row))}
need(len(actual)==110,"whole110 actual inputs")
for file in("COMPLEX_FILL_INVERSE.json","HALF_FILL_AUDIT_INVERSE.json","NOGRAD_FILL_INVERSE.json"):
 r=json.loads(read(rows[file]));owner=read(I["source82"][r["owner"]]);before=r["before"]["text"].encode()
 need(pin(before)=={k:r["before"][k]for k in("bytes","sha256")}and owner.count(before)==1,"current whole physical before")
Q=json.loads(read(rows["canonical/REQUEST.template.json"]))
plan_raw=read(Q["plan"]);plan=json.loads(plan_raw);reference=json.loads(read(Q["reference"]))
expected_raw=read(reference["observations"]);expected=json.loads(expected_raw)
need(len(plan["cases"])==len(expected)==3043,"complete original plan and reference")
S=json.loads(read(rows["ORIGINAL52_SELECTION.json"]));ids=S["case_ids"]
need(len(ids)==len(set(ids))==52 and ids==sorted(ids)==Q["case_ids"],"frozen original52 IDs")
need([c["id"]for c in plan["cases"]if c["id"]in ids]==ids,"original order")
need(all(plan["cases"][n]["id"]==expected[n]["case_id"]==n for n in ids),"original exact case/reference association")
need(S["original_reference_batches"]==sorted({n//128 for n in ids})and S["expected_native_capture_and_replay_children"]==14,"original seven batch boundaries")
original_sources={k:read(Q[k])for k in("original_controller","fixed_reference_controller","strict_comparer","common")}
custody={}
for key,names in(("fixed_reference_controller",("need","atom","scalar","error","warnrows","observe")),("strict_comparer",("diff",)),("original_controller",("terminal","replay","NativeAPI","release_since","open_batch","close_batch"))):
 text=original_sources[key].decode();tree=ast.parse(text);lines=text.splitlines(keepends=True)
 for name in names:
  found=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name==name]
  need(len(found)==1,"one whole original definition")
  n=found[0];body="".join(lines[n.lineno-1:n.end_lineno]).encode();custody[name]={"source":Q[key],**pin(body),"whole_utf8":body.decode()}
need(len(custody)==13,"all13 complete original definitions")
for row in Q["owner_dependencies"].values():read(row)
for role in("canonical","matching"):
 t=json.loads(read(rows[role+"/REQUEST.template.json"]))
 need(t["case_ids"]==ids and t["resource"]=={"timeout_seconds":1200,"memory_max_bytes":4294967296},"original52 native limits")
 need(t["ready"]is False and all(t[k]is None for k in("source_index","cold_report","native")),"not prematurely executable")
report={"schema":"r47.complex-rankn-fill-controls.preparation.v1","status":"PASS_COMPLETE_CONTROLS_AST_INVERSES_PARENT110_AND_ORIGINAL52_REFERENCE_ONLY","controls":rows,"parent110_actual_inputs":actual,"complete_original13":custody,"common":Q["common"],"plan":Q["plan"],"reference_report":Q["reference"],"reference_observations":reference["observations"],"selected52":S,"case_identities":[{"id":n,"case":pin(enc(plan["cases"][n])),"expected":pin(enc(expected[n]))}for n in ids],"whole_control_inverses":True,"source_compiled":False,"HIA_or_native_executed":False,"complete_SOURCE_admission":None,"budget":{"cpu_seconds":60,"wall_seconds":60,"address_space_bytes":2147483648},"elapsed_seconds":time.monotonic()-started}
p=put(out/"REPORT.json",enc(report));put(out/"HANDOFF.json",enc({"status":report["status"],"report":p,"controls":len(rows),"parent110":110,"selected52":52,"native_children":14,"elapsed_seconds":report["elapsed_seconds"]}))
print(json.dumps({"status":report["status"],"report":p,"controls":len(rows),"elapsed_seconds":report["elapsed_seconds"]},sort_keys=True),flush=True)
