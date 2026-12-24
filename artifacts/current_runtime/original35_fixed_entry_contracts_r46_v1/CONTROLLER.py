import ast,copy,hashlib,json,os,pathlib,stat
P=pathlib.Path;O=P(q["output"]);O.mkdir(parents=True,exist_ok=False);F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");seen={}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p,e=None):
 p=P(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents));ph={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert ph=={k:str(getattr(p.lstat(),k))for k in F}
 if e:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 r=dict(**pin(b),physical=ph);assert str(p)not in seen or seen[str(p)]==r,str(p);seen[str(p)]=r;return b
def put(name,b):
 p=O/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
put("CONTROLLER.py",q["code"].encode());put("REQUEST.json",enc(q))
A=json.loads(read(q["analysis"]["path"],q["analysis"]));M=json.loads(read(q["manifest"]["path"],q["manifest"]));pre=json.loads(read(q["preflight"]["path"],q["preflight"]))
original=read(A["files"]["qualifier"]["path"],A["files"]["qualifier"]).decode();entry=read(A["files"]["entry"]["path"],A["files"]["entry"]).decode();verify=read(A["files"]["verify_result"]["path"],A["files"]["verify_result"])
C=P(M["repository"]);B=P(M["build_directory"]);root=P(M["original_native_root"])
assert pin(read(C/"tests/qualify_current_runtime.py"))==pin(original.encode())
put("original/qualify_current_runtime.py",original.encode());put("original/run_original35_scoped.py",entry.encode());put("original/verify_result.py",verify)
tree=ast.parse(original);etree=ast.parse(entry);lines=original.splitlines(keepends=True)
def assigned(tree,name):
 n=next(n for n in tree.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id==name for t in n.targets));return ast.literal_eval(n.value)
literal_constants={}
for n in tree.body:
 if isinstance(n,ast.Assign):
  try:value=ast.literal_eval(n.value)
  except (ValueError,TypeError):continue
  for target in n.targets:
   if isinstance(target,ast.Name):literal_constants[target.id]=value
groups=assigned(tree,"GROUPS");counts=dict(assigned(etree,"GROUPS"));timeouts=assigned(tree,"SUITE_TIMEOUT_SECONDS")
assert len(groups)==35 and list(counts)==list(groups)and sum(counts.values())==16365
main=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=="main")
chain=next(n for n in ast.walk(main)if isinstance(n,ast.If)and n.body and isinstance(n.body[0],ast.Assign)and isinstance(n.body[0].value,ast.Call)and isinstance(n.body[0].value.func,ast.Name)and n.body[0].value.func.id=="qualify_historical")
nodes={}
for n in tree.body:
 if isinstance(n,(ast.FunctionDef,ast.ClassDef)):nodes[n.name]=n
bodypins={}
for name in("runner_command","Fixtures","build_binding","save_physical_qualification","observer_intent","check_observer_intent","public_f64_view_binding"):
 n=nodes[name];body="".join(lines[n.lineno-1:n.end_lineno]);bodypins[name]=put("original/"+name+".py",body.encode())
imports={}
for n in tree.body:
 if isinstance(n,ast.ImportFrom)and n.module:
  for v in n.names:imports[v.asname or v.name]=(n.module,v.name)
 for v in n.names if isinstance(n,ast.Import)else[]:imports[v.asname or v.name]=(v.name,None)
dynamic={"qualify_asstrided16":("current_runtime_asstrided.qualify","qualify_asstrided16"),"qualify_cat4":("current_runtime_cat4.qualify","qualify_cat4"),"qualify_metadata10":("current_runtime_metadata10.qualify","qualify_metadata10")}
imports.update(dynamic)
prefix=json.loads(read(M["reused_prefix"]["path"],M["reused_prefix"]));assert [r["name"]for r in prefix]==list(groups[:25])and all(r["qualified"]and r["cases"]==counts[r["name"]]for r in prefix)
old=json.loads(read(M["original_qualification"]["path"],M["original_qualification"]));assert old["required_cases"]==counts and old["required_cases_total"]==16365
refmap=M["shared_references"];oracle=A["prerequisites"]["old_entry_report"]["stages"][0]["argv"];torch=oracle[oracle.index("--torch-python")+1];python=oracle[0]
actualrows={r["name"]:r for r in prefix};suite_records=[]
for index,name in enumerate(groups):
 branch=chain
 while True:
  matches=eval(compile(ast.Expression(branch.test),"<original-literal-group-dispatch>","eval"),{"__builtins__":{}},dict(literal_constants,name=name))
  if matches:body=branch.body;break
  assert branch.orelse,name
  if len(branch.orelse)==1 and isinstance(branch.orelse[0],ast.If):branch=branch.orelse[0]
  else:body=branch.orelse;break
 text="".join(lines[body[0].lineno-1:body[-1].end_lineno])
 block=put("groups/"+name+"/ORIGINAL_QUALIFICATION_BLOCK.py",text.encode())
 callnames=sorted({ast.unparse(n.func)for statement in body for n in ast.walk(statement)if isinstance(n,ast.Call)and "qualify"in ast.unparse(n.func)})
 if name in("forward_nograd","join_forward","spatial_forward"):callnames.append("qualify_"+name)
 readers=[]
 for fn in callnames:
  base=fn.split(".")[0]
  if base in nodes:
   node=nodes[base];b="".join(lines[node.lineno-1:node.end_lineno]).encode();p=put("groups/"+name+"/reader-"+base+".py",b)
   readers.append(dict(function=fn,module=M["original_qualifier"],whole_function=p,origin="whole_original_qualifier_function"))
  else:
   assert base in imports,(name,fn);module,func=imports[base];p=C/"tests"/(module.replace(".","/")+".py")
   if not p.is_file():p=C/"tests"/module.replace(".","/")/"__init__.py"
   b=read(p);readers.append(dict(function=fn,definition=func or fn.split(".")[-1],module=dict(path=str(p),**pin(b)),origin="original_imported_reader"))
 if name in actualrows:
  row=actualrows[name];argv=row["runner"]["argv"];kind="completed_original_execution";script=next(P(s)for s in argv[1:]if s.endswith(".py")and P(s).is_file())
  report=row["original_report"];reportpath=root/report["path"];read(reportpath,report)
  execution=dict(status=row["status"],qualified=row["qualified"],cases=row["cases"],runner=row["runner"],report=dict(path=str(reportpath),bytes=report["bytes"],sha256=report["sha256"]),evidence_root=row["evidence_root"])
  if name=="half47":execution.update(independent_successor=M["half_successor"],original_failure=M["half_original_failure"])
 else:
  kind="declared_original_command_not_executed_by_catalog";script=C/"tests"/name/"run.py"
  argv=[python,"-I","-S","-B",str(script),"--build-directory",str(B),"--expected-build-sha256",M["build_sha256"],"--torch-python",torch]
  if name in("half_div","public_f64_arithmetic","typed_relu"):
   e=refmap[name];argv+=["--reference-directory",e["root"],"--reference-execution",e["execution"]]
  elif name=="same_f64_arithmetic":
   rr=P(q["pending_native_root"])/"references"/"same-f64-arithmetic5088";argv+=["--reference-directory",str(rr),"--reference-execution",str(rr)+"-execution"]
  argv+=["--output",str(P(q["pending_native_root"])/name)]
  execution=dict(status="NOT_EXECUTED_BY_CATALOG",actual_result_required=True)
 scriptpin=dict(path=str(script),**pin(read(script)));localprograms={}
 for p in sorted(script.parent.glob("*.py")):localprograms[p.name]=dict(path=str(p),**pin(read(p)))
 # All direct filesystem argument bindings are derived without running a fixture or native worker.
 fileargs={};dirargs=[]
 for arg in argv:
  if not arg.startswith("/"):continue
  p=P(arg)
  if p.is_file()and not p.is_symlink():fileargs[arg]=dict(path=arg,**pin(read(p)))
  elif p.is_dir():dirargs.append(arg)
 row=dict(order=index+1,name=name,original_cases=counts[name],original_timeout_seconds=timeouts[name],script=scriptpin,argv=argv,argv_origin=kind,interpreter=argv[0],resolved_interpreter=dict(path=str(P(argv[0]).resolve(strict=True)),**pin(read(P(argv[0]).resolve(strict=True)))),fixed_local_programs=localprograms,actual_file_arguments=fileargs,directory_arguments=dirargs,original_independent_qualification_block=block,independent_readers=readers,original_semantic_scope=old.get(name+"_scope"),original_execution=execution,full_frozen_source_and_fixture_inventory=q["preflight"],new_unified_image_qualified=False)
 put("groups/"+name+"/ENTRY.json",enc(row));suite_records.append(row)
assert len(suite_records)==35 and sum(x["original_cases"]for x in suite_records)==16365
for p,e in list(seen.items()):read(p,e);assert seen[p]==e
inputs=put("ALL_READ_INPUTS.json",enc(seen))
catalog=dict(schema="heptatorch.original35.fixed-entry-contract-catalog.r46.v1",status="PASS_FIXED_ORIGINAL35_SOURCE_CATALOG_ONLY",original_group_order=list(groups),original_groups=35,original_cases=16365,groups=suite_records,source_sha256=M["source_sha256"],native_sha256=M["native_sha256"],build_sha256=M["build_sha256"],original_source_functions=3950,original_source_units=42,original_source_external_calls=32764,original_source_gate33=A["prerequisites"]["source33_wrapper"]["pin"],original_mandatory_F641124_1175=A["prerequisites"]["f64_wrapper"]["pin"],original_full_entry=M["original_entry"],original_qualifier=M["original_qualifier"],original_verify_result=A["files"]["verify_result"],original_fixture_and_runner_bodies=bodypins,original_forward_proofs=literal_constants["FORWARD_PROOFS"],original_wheel_proof=literal_constants["WHEEL_PROOF"],original_old25_and_reference_custody=q["preflight"],current_resumed_original35_request=q["resume_request"],shared_completed_reference_generators=refmap,same_f64_reference_must_be_fresh=True,all_script_reader_and_predicate_source_bytes_unchanged=True,all_declared_read_inputs_bytes_and_nine_fields_unchanged=True,new_unified_image_qualified=False,native_or_Torch_executed_by_catalog=False,default_profile_promoted=False,full_pytorch_rewrite_complete=False,inputs=inputs)
cp=put("CATALOG.json",enc(catalog))
readme="# Original 35 fixed execution contracts\n\nThis is a source and binding catalog. It grants no qualification to a new runtime image.\n\nThe 35 groups retain their fixed order, 16,365 cases, original numerical and owner predicates, independent qualification blocks and original timeouts. Each groups/<name>/ENTRY.json records the exact entry, argv, interpreter, fixed reader modules and original execution evidence. The first 25 command arrays come from actual original receipts; the remaining ten command arrays are declared from the original runner body and are explicitly not execution results. The independent Half47 successor and its original failure are both retained.\n\nThe original source is 3,950 functions / 42 units / 32,764 external calls. A new unified image needs its own complete source and actual build admission, fresh per-group native execution, fresh required Torch reference execution, source33 and F64 1,124-case / 1,175-session admission, and the unchanged original 35-group final verification. No 4148 or later image inherits these historical results. The fixed 14 compiler limits and all original case and refusal predicates remain mandatory.\n\nCATALOG.json also binds the original reference producers, original full entry, original final verifier, full frozen input inventory, and the separately running declared recovery request.\n"
rp=put("README.md",readme.encode());report=put("REPORT.json",enc(dict(status=catalog["status"],catalog=cp,readme=rp,groups=35,cases=16365,original_completed_command_arrays=25,declared_remaining_command_arrays=10,source_files_read=len(seen),inputs=inputs,native_or_Torch_executed=False,new_unified_image_qualified=False)))
print(json.dumps(dict(report=report,catalog=cp,readme=rp,inputs=inputs,groups=35,cases=16365,status=catalog["status"]),sort_keys=True),flush=True)
