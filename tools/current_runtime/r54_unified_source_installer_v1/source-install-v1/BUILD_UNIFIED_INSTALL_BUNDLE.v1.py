from pathlib import Path
import ast,base64,copy,hashlib,json,types,zlib,tempfile
P=Path("/tmp/heptatorch-d5c0a953b5f8-unified-source-bridge")
OUT=P/"source-install-v1"
H="/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1"
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def save(path,b):
 path.parent.mkdir(parents=True,exist_ok=True);b=b if type(b)is bytes else enc(b)
 if path.exists():need(path.read_bytes()==b,"existing local exact output "+str(path))
 else:
  with path.open("xb")as f:f.write(b)
 need(path.read_bytes()==b,"complete local output");return b
def proofside(r):return dict(**{k:r[k]for k in("bytes","sha256")},whole_utf8=r.get("whole_utf8",r.get("text")))
old=(P/"source-parent-v5/MATERIALIZE_SOURCE27.v5.py").read_bytes();M=types.ModuleType("_original_source_install_helpers");exec(compile(old,"<original_source_install>","exec"),M.__dict__)
stage={f.name:f.read_bytes()for f in(P/"source-unified-v1/stage").iterdir()if f.is_file()}
before={f.name:f.read_bytes()for f in(P/"source-parent-v5/stage").iterdir()if f.is_file()}
need(len(stage)==len(before)==27 and set(stage)==set(before),"complete original27 and unified27")
producer={}
for name,rel in {
"Core":"precision/proofs/WHOLE_CORE_INVERSE.json","Task":"precision/proofs/WHOLE_TASK_INVERSE.json",
"Manifest":"precision/proofs/WHOLE_MANIFEST_INVERSE.json",
"Physical":"precision/prepared/WHOLE_UNIFIED_PHYSICAL_GATE_INVERSE.json",
"Shared":"source-unified-v1/shared/WHOLE_SHARED_SOURCE_INVERSE.json",
"QueryIntegration":"query-unified-v1/prepared/WHOLE_INTEGRATION_INVERSE.json",
"QueryTask":"query-unified-v1/prepared/WHOLE_TASK_INVERSE.json",
"QueryModel":"query-unified-v1/prepared/WHOLE_MODEL_INVERSE.json"}.items():producer[name]=(P/rel).read_bytes()
def sourceproof(v,edits=None):
 return dict(schema="r54.complete-normalized-source-whole-inverse.v1",before=proofside(v["before"]),after=proofside(v["after"]),edits=v["edits"]if edits is None else edits)
def verify(v):
 a=v["before"]["whole_utf8"].encode();b=v["after"]["whole_utf8"].encode();return M.install_inverse(v,a,b)
proofs={}
for n in sorted(stage):
 if stage[n]==before[n]:continue
 v=json.loads((P/"source-unified-v1/proofs"/(n+".json")).read_bytes())
 if n.endswith(".json"):
  v=M.metadata_inverse(before[n],stage[n])
 elif "edits"in v:verify(v)
 elif n in("FULL_SEMANTIC_CORE_CURRENT.py","CORE_GROUP_TASK_CURRENT.py"):
  v=sourceproof(json.loads(producer["Core"if n.startswith("FULL")else"Task"]));verify(v)
 elif n in("CURRENT_PHYSICAL_GATE.py","CURRENT_TARGET_INTEGRATION.py"):
  p=json.loads(producer["Physical"if n.startswith("CURRENT_PHYSICAL")else"Shared"])
  e=copy.deepcopy(p.get("whole_prefix_append",p.get("whole_append")));e.update(input=pin(before[n]),output=pin(stage[n]))
  v=sourceproof(p,[e]);verify(v)
 elif n in("PAGE_CURSOR_QUERY_INTEGRATION.py","PAGE_CURSOR_QUERY_GROUP_TASK.py"):
  p=sourceproof(json.loads(producer["QueryIntegration"if n.endswith("INTEGRATION.py")else"QueryTask"]))
  checked,states=verify(p);need(states[-1]==stage[n]and before[n]in states,"whole old Query state in full cumulative inverse")
  at=states.index(before[n]);v=dict(p,before=dict(**pin(before[n]),whole_utf8=before[n].decode()),edits=p["edits"][at:]);verify(v)
 else:raise ValueError("unhandled whole source relation "+n)
 need(v["before"]["whole_utf8"].encode()==before[n]and v["after"]["whole_utf8"].encode()==stage[n],"complete direct stage endpoints")
 proofs[n]=enc(v)
need(len(proofs)==18,"all18 complete direct code/metadata inverses")
for n,b in proofs.items():save(OUT/"direct-proofs"/(n+".inverse.json"),b)
bundle=dict(stage={n:b.decode()for n,b in sorted(stage.items())},proofs={n:b.decode()for n,b in sorted(proofs.items())},
 producer_proofs={n:b.decode()for n,b in sorted(producer.items())},
 query_contract=(P/"query-unified-v1/prepared/PRODUCER_CONTRACT.json").read_text(),
 component_contract=(P/"precision/FINAL_COMPONENT_CONTRACT.json").read_text(),
 stage_declaration=(P/"source-unified-v1/LOCAL_STAGE_DECLARATIONS.json").read_text())
raw=enc(bundle);packed=zlib.compress(raw,9);b64=base64.b64encode(packed);parts=[b64[i:i+600000]for i in range(0,len(b64),600000)]
part_rows=[dict(path=H+"/r54-unified-matching-copy-phase64-source-preload-v1-part%02d/BUNDLE.part%02d.b64"%(i,i),**pin(b))for i,b in enumerate(parts)]
bundle_pin=dict(base64=pin(b64),compressed=pin(packed),decoded=pin(raw),parts=part_rows)
save(OUT/"BUNDLE.json",raw);save(OUT/"BUNDLE.base64.txt",b64);save(OUT/"BUNDLE_IDENTITIES.json",bundle_pin)
resource=dict(cpu_seconds=15,alarm_seconds=30,timeout_seconds=35,memory_max_bytes=268435456)
requests=[]
for i,b in enumerate(parts):
 r=part_rows[i];name=Path(r["path"]).name;directory=str(Path(r["path"]).parent)
 q=dict(schema="r54.unified.complete-source27.one-part-preload.v1",parent=H,directory=directory,expected_version="absent",create_only=True,no_overwrite_or_delete=True,
  files=[dict(name=name,row=r,utf8=b.decode("ascii"))],file_count=1,complete_bytes=len(b),closed_names=[name],part_index=i,part_count=len(parts),bundle=bundle_pin,
  materialization_resource=resource,SOURCE_executed=False,model_executed=False,native_executed=False,full_SOURCE_admission=None)
 requests.append(enc(q));save(OUT/"preloads"/("part%02d.REQUEST.json"%i),requests[-1]);save(OUT/"preloads"/name,b)
pre=(P/"source-parent-v5/PRELOAD_V5.py").read_text();pre0=pre
def replace_function(name,value):
 global pre
 t=ast.parse(pre);ns=[n for n in t.body if isinstance(n,ast.FunctionDef)and n.name==name];need(len(ns)==1,"one original function")
 n=ns[0];lines=pre.splitlines(keepends=True);old="".join(lines[n.lineno-1:n.end_lineno]);need(pre.count(old)==1,"unique complete old function")
 start=sum(len(x.encode())for x in lines[:n.lineno-1]);a=pre.encode();b=a[:start]+value.encode()+a[start+len(old.encode()):]
 edits.append(dict(offset=start,before=old,after=value,input=pin(a),output=pin(b)));pre=b.decode()
edits=[]
replace_function("validate_preload",'''def validate_preload(q):
 need(q["schema"]=="r54.unified.complete-source27.one-part-preload.v1"and q["expected_version"]=="absent"and q["create_only"]is True and q["no_overwrite_or_delete"]is True,"exact create-only one-part authority")
 need(q["materialization_resource"]==dict(cpu_seconds=15,alarm_seconds=30,timeout_seconds=35,memory_max_bytes=268435456),"original bounded preload resources")
 need(all(q[k]is False for k in("SOURCE_executed","model_executed","native_executed"))and q["full_SOURCE_admission"]is None,"unqualified transport bytes only")
 parent=ordinary(q["parent"]);target=ordinary(q["directory"]);staging=ordinary(str(target)+".staging");audit=ordinary(str(target)+"-materialization")
 need(parent.is_dir()and target.parent==staging.parent==audit.parent==parent and len({parent,target,staging,audit})==4,"one ordinary parent and three new sibling directories")
 need(all(not os.path.lexists(p)for p in(target,staging,audit)),"fresh create-only part/staging/audit paths")
 need(len(q["files"])==q["file_count"]==1 and type(q["part_index"])is int and 0<=q["part_index"]<q["part_count"]==len(q["bundle"]["parts"]),"one complete member of finite ordered parts")
 value=q["files"][0];need(set(value)=={"name","row","utf8"},"complete one-part payload")
 name=relative(value["name"]);need("/"not in name,"simple part filename");b=value["utf8"].encode("ascii");r=row(value["row"])
 need(name=="BUNDLE.part%02d.b64"%q["part_index"]and 0<len(b)<=600000 and len(b)%4==0,"bounded complete base64 block")
 need(r==q["bundle"]["parts"][q["part_index"]]==dict(path=str(target/name),**pin(b))and q["closed_names"]==[name]and q["complete_bytes"]==len(b),"exact ordered part identity and complete closed membership")
 import base64
 base64.b64decode(b,validate=True)
 need(len({r["path"]for r in q["bundle"]["parts"]})==q["part_count"]and all(row(r)for r in q["bundle"]["parts"]),"all distinct exact bundle part rows")
 return parent,target,staging,audit,{name:b},{name:r}
''')
oldmaterial=[n for n in ast.parse(pre).body if isinstance(n,ast.FunctionDef)and n.name=="materialize_preload"][0]
body=ast.get_source_segment(pre,oldmaterial)+"\n"
body=body.replace("schema='r54.matching-inspection.exact-source-preload-materialization.v5',status='PASS_FOURTEEN_EXACT_PRELOAD_INPUTS_ONLY'","schema='r54.unified.complete-source27.one-part-preload-report.v1',status='PASS_ONE_EXACT_SOURCE_BUNDLE_PART_ONLY'")
body=body.replace("file_count=14","file_count=1").replace("all14_complete_readbacks=readbacks","all1_complete_readbacks=readbacks").replace("all_original_MCP_utf8_bytes_preserved=True","all_complete_part_utf8_bytes_preserved=True,part_index=q['part_index'],part_count=q['part_count'],complete_bundle=q['bundle'],entire_bundle_decoded=False")
replace_function("materialize_preload",body)
pins={str(i):pin(b)for i,b in enumerate(requests)}
newmain='''def preload_main():
 resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));resource.setrlimit(resource.RLIMIT_CPU,(15,15));signal.alarm(30)
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated unoptimized exact part preload")
 raw=sys.stdin.buffer.read(1048577);need(len(raw)<=1048576,"complete part request below one MiB")
 q=parse(raw);expected=UNIFIED_PART_REQUEST_PINS.get(str(q.get("part_index")));need(expected is not None and pin(raw)==expected,"entire one frozen part request")
 need(q["parent"]==PRELOAD_PARENT and q["directory"]==PRELOAD_PARENT+"/r54-unified-matching-copy-phase64-source-preload-v1-part%02d"%q["part_index"],"exact new part namespace")
 result=materialize_preload(q,raw);signal.alarm(0);print(json.dumps(result,sort_keys=True),flush=True)
'''
replace_function("preload_main",newmain)
guard="if __name__=='__main__':preload_main()";replacement="UNIFIED_PART_REQUEST_PINS="+repr(pins)+"\n\n"+guard
need(pre.count(guard)==1,"one whole original entry guard")
at=pre.encode().index(guard.encode());a=pre.encode();pre=pre.replace(guard,replacement);edits.append(dict(offset=at,before=guard,after=replacement,input=pin(a),output=pin(pre.encode())))
ast.parse(pre);compile(pre,"<unified_part_preloader>","exec")
inverse=dict(schema="r54.unified.one-part-preload.complete-source-inverse.v1",before=dict(**pin(pre0.encode()),whole_utf8=pre0),after=dict(**pin(pre.encode()),whole_utf8=pre),edits=edits)
M.install_inverse(inverse,pre0.encode(),pre.encode())
save(OUT/"preloads/PRELOAD_PARTS.py",pre.encode());save(OUT/"preloads/WHOLE_PRELOADER_INVERSE.json",inverse)
mod=types.ModuleType("_actual_preload_fixture");exec(compile(pre,"<actual_preloader_fixture>","exec"),mod.__dict__)
unchanged=[]
for n in ast.parse(pre0).body:
 if isinstance(n,ast.FunctionDef)and n.name not in{"validate_preload","materialize_preload","preload_main"}:
  a=ast.get_source_segment(pre0,n);nn=next(x for x in ast.parse(pre).body if isinstance(x,ast.FunctionDef)and x.name==n.name);need(a==ast.get_source_segment(pre,nn),"original complete preload helper "+n.name);unchanged.append(dict(name=n.name,**pin(a.encode())))
with tempfile.TemporaryDirectory(prefix="unified-source-preload-fs-")as td:
 root=Path(td);q=json.loads(requests[0]);q["parent"]=str(root);q["directory"]=str(root/"valid")
 q["files"][0]["row"]["path"]=str(root/"valid"/q["files"][0]["name"]);q["bundle"]["parts"][0]=q["files"][0]["row"]
 result=mod.materialize_preload(q,enc(q));report=json.loads((root/"valid-materialization/REPORT.json").read_bytes())
 need(report["status"]=="PASS_ONE_EXACT_SOURCE_BUNDLE_PART_ONLY"and report["entire_bundle_decoded"]is False and (root/"valid"/q["files"][0]["name"]).read_bytes()==parts[0],"real atomic part publication and complete reread")
 refusals=[]
 mutations=[
 ("changed-byte",lambda x:x["files"][0].__setitem__("utf8","A"+x["files"][0]["utf8"][1:])),
 ("missing-file",lambda x:x.__setitem__("files",[])),
 ("extra-file",lambda x:x["files"].append(copy.deepcopy(x["files"][0]))),
 ("wrong-index",lambda x:x.__setitem__("part_index",x["part_count"])),
 ("wrong-closed-membership",lambda x:x["closed_names"].append("extra")),
 ("wrong-resource",lambda x:x["materialization_resource"].__setitem__("cpu_seconds",16)),
 ("qualification-transfer",lambda x:x.__setitem__("full_SOURCE_admission","PASS")),
 ("absolute-member",lambda x:x["files"][0].__setitem__("name","/bad")),
 ]
 for i,(label,mutate)in enumerate(mutations):
  x=copy.deepcopy(q);x["directory"]=str(root/("negative%02d"%i));x["files"][0]["row"]["path"]=x["directory"]+"/"+x["files"][0]["name"];x["bundle"]["parts"][0]=copy.deepcopy(x["files"][0]["row"]);mutate(x)
  try:mod.materialize_preload(x,enc(x));raise AssertionError("accepted "+label)
  except(ValueError,UnicodeError)as e:need(not Path(x["directory"]).exists()and not Path(x["directory"]+"-materialization").exists(),"refusal before all creation");refusals.append(dict(name=label,error_type=type(e).__name__,error=str(e),before_creation=True))
 try:mod.materialize_preload(q,enc(q));raise AssertionError("overwrote")
 except ValueError as e:refusals.append(dict(name="published-target-reuse",error=str(e),original_bytes_preserved=(root/"valid"/q["files"][0]["name"]).read_bytes()==parts[0]))
 local=dict(schema="r54.unified.source-preload.actual-local-filesystem-check.v1",status="PASS_COMPLETE_PART_FS_AND_NINE_REFUSALS",actual_materialization_result=result,actual_report=report,refusals=refusals,original_helpers=unchanged,H_process_executed=False,full_SOURCE_admission=None)
 save(OUT/"preloads/LOCAL_FILESYSTEM_CHECKS.json",local)
launches=[]
for i,request in enumerate(requests):
 args=dict(host="ai395",executable="/usr/bin/python3",args=["-I","-S","-B","-c",pre],cwd=H,env=dict(PATH="/usr/bin:/bin",LC_ALL="C.UTF-8"),stdin=request.decode(),
  timeout_seconds=35,memory_max_bytes=268435456,nice=19,cpu_quota_percent=None,idempotency_key="r54-unified-matching-copy-phase64-source-bundle-part%02d-v1-createonly"%i)
 need(len(request)<1048576 and max(len(a.encode())for a in args["args"])<131072,"actual stdin and argv bounds")
 save(OUT/"preloads"/("part%02d.LAUNCH.json"%i),args);launches.append(dict(index=i,request=pin(request),launch=pin(enc(args)),part=part_rows[i]))
proof=dict(schema="r54.unified.complete-source27.bundle-and-preload-producer.v1",status="PREPARED_ONLY",bundle=bundle_pin,stage_files=27,direct_complete_inverses=18,producer_complete_inverses=8,preload_parts=len(parts),preload_requests=launches,original_preloader=pin(pre0.encode()),preloader=pin(pre.encode()),full_preloader_inverse_steps=len(edits),original_helpers_unchanged=unchanged,materialization_resource=resource,local_real_part_filesystem_and_refusals=True,H_process_executed=False,full_SOURCE_admission=None)
save(OUT/"BUNDLE_AND_PRELOAD_PROOF.json",proof)
rows=[]
for f in sorted(OUT.rglob("*")):
 if f.is_file():
  b=f.read_bytes();rows.append(dict(name="source-install-v1/"+f.relative_to(OUT).as_posix(),local_path=str(f),**pin(b),git_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()))
save(OUT/"LOCAL_FILE_LEDGER.json",dict(schema="r54.unified.source-install.bundle.local-files.v1",files=rows,count=len(rows),bytes=sum(r["bytes"]for r in rows),H_process_executed=False,full_SOURCE_admission=None))
print(json.dumps(dict(status=proof["status"],bundle=bundle_pin,parts=len(parts),files=len(rows),preload=pin(pre.encode()),checks=len(local["refusals"]),helpers=len(unchanged)),sort_keys=True))
