"""C32 physical component only: exact bodies, root dependencies, 110 files, 64 units.
This is not a complete SOURCE gate, compilation, or native qualification.
"""
import ast,hashlib,json,os,re,resource,signal,stat,sys,time,traceback,types,zlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(180,180));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(180)
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def same(q):return{k:q[k]for k in("bytes","sha256")}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
started=time.monotonic();qr=Path(sys.argv[1]).read_bytes();need(pin(qr)["sha256"]==sys.argv[2],"frozen INPUTS exact SHA");Q=json.loads(qr);D=Path(Q["output"]);D.mkdir(parents=True,exist_ok=False);inputs={};phase="initial"
def read(q):
 p=Path(q["path"]);fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link "+str(p))
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
  z=os.fstat(fd);need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns),"stable whole input "+str(p))
 finally:os.close(fd)
 need(pin(b)==same(q),"whole input pin "+str(p));inputs[str(p)]=pin(b);return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush()
 need(p.read_bytes()==b,"whole output readback "+str(p));return dict(path=str(p),**pin(b))
def mark(s):
 global phase
 phase=s;print(json.dumps(dict(phase=s,elapsed_seconds=time.monotonic()-started),sort_keys=True),flush=True)
def edits(raw,seq,oldkey,newkey):
 for e in seq:
  a=e[oldkey].encode();b=e[newkey].encode();need(raw.count(a)==1,"unique whole-function span");raw=raw.replace(a,b,1)
 return raw
def inverse(x,oldkey="before_utf8",newkey="after_utf8",editkey="edits"):
 a=x["whole_before_utf8"].encode();b=x["whole_after_utf8"].encode()
 need(pin(a)==same(x["before"])and pin(b)==same(x["after"]),"whole inverse endpoint")
 need(edits(a,x[editkey],oldkey,newkey)==b and edits(b,list(reversed(x[editkey])),newkey,oldkey)==a,"complete forward and reverse")
 return a,b
try:
 read(Q["controller"]);need(read(dict(path=sys.argv[1],**pin(qr)))==qr,"complete frozen INPUTS readback")
 need(Q["schema"]=="r47.complex32.physical64-component-inputs.v1"and Q["budget"]==dict(cpu_seconds=180,address_space_limit_bytes=2147483648,wall_seconds=180,cgroup_claimed=False),"exact component scope and budget")
 put(D/"OBSERVED_BUDGET.json",enc(dict(pid=os.getpid(),cpu_limit=resource.getrlimit(resource.RLIMIT_CPU),address_space_limit=resource.getrlimit(resource.RLIMIT_AS),wall_alarm_seconds=180,cgroup_limit_claimed=False,controller=Q["controller"],inputs=dict(path=sys.argv[1],**pin(qr)))))
 mark("all110 exact original c6d8 inputs")
 ir=read(Q["source_index"]);I=json.loads(ir);mr=read(Q["physical_inputs"]);mapping=json.loads(mr);raws={}
 need(set(mapping)=={"source82","client14","canonical_client14"},"exact input groups")
 for g,count in(("source82",82),("client14",14),("canonical_client14",14)):
  need(len(mapping[g])==count and set(mapping[g])==set(I[g]),"complete original group")
  raws[g]={}
  for n,q in mapping[g].items():need(same(q)==same(I[g][n]),"unchanged original identity");raws[g][n]=read(q)
 prefix="tools/current_runtime/source/";builder_raw=raws["source82"]["tools/current_runtime/build.py"]
 need(pin(builder_raw)==Q["builder_pin"],"complete original builder")
 B=types.ModuleType("original_complete_builder");B.__file__=mapping["source82"]["tools/current_runtime/build.py"]["path"];exec(compile(builder_raw,B.__file__,"exec"),B.__dict__)
 SROOT=Path(mapping["source82"][prefix+"manifest.json"]["path"]).parent;manifest=json.loads(raws["source82"][prefix+"manifest.json"])
 bound={mapping[g][n]["path"]:raws[g][n]for g in raws for n in raws[g]}
 def bind(p,sha):
  b=bound[str(p)];need(pin(b)["sha256"]==sha,"source binding");return b
 parent,units,parent_summary=B.check_sources(manifest,SROOT,bind);need(len(units)==64 and len(B.LIMITS)==14,"original64 and14")
 original=B.parse_source(parent);P=json.loads(read(Q["product"]));spec_raw=read(Q["original_component_spec"]);CS=json.loads(spec_raw)
 need(pin(spec_raw)==same(P["whole_component_spec"])and P["functions"]==CS["functions"]and P["new_helpers"]==CS["new_helpers"],"complete original C32 SPEC and product relation")
 root_to=json.loads(read(Q["root_to_tensor_inverse"]));need(root_to==P["root_dependencies"]["to_tensor"]["whole_inverse"],"whole independently frozen root to_tensor inverse")
 old_product=read(P["previous_owner_model_product"])
 oldP=json.loads(old_product)
 need(P["functions"]==oldP["functions"]and P["new_helpers"]==oldP["new_helpers"]and P["public_dispatch_dependency"]==oldP["public_dispatch_dependency"],"C32 model product retained")
 need(set(P["root_dependencies"])==set(oldP["root_dependencies"])|{"to_tensor"}and all(P["root_dependencies"][n]==oldP["root_dependencies"][n]for n in oldP["root_dependencies"]),"sole new root to_tensor dependency")
 need(same(P["parent_index"])==pin(ir)and P["parent_runtime"]==pin(parent),"complete product parent")
 mark("all exact product and root HIA inverses")
 defs=dict(original["definitions"]);changes=[]
 def replace(name,a,b,label):
  need(defs.get(name)==a,"exact complete function before "+name);defs[name]=b;changes.append(dict(name=name,before=a.decode(),after=b.decode(),label=label))
 a,b=inverse(P["public_dispatch_dependency"]);replace("cast_public_to_copy_r48_v1",a,b,"root public dispatch")
 for n,x in P["root_dependencies"].items():
  a,b=inverse(x["whole_inverse"]);replace(n,a,b,"root exact dependency")
 for n,x in P["functions"].items():
  X=dict(before=x["before"],after=x["after"],whole_before_utf8=x["before"]["whole_utf8"],whole_after_utf8=x["after"]["whole_utf8"],exact_edits=x["exact_edits"])
  a,b=inverse(X,"before","after","exact_edits");replace(n,a,b,"C32 exact component")
 for n,x in P["new_helpers"].items():
  need(n not in defs and pin(x["whole_utf8"].encode())==same(x),"fresh exact helper");defs[n]=x["whole_utf8"].encode()
 candidate=parent
 for x in changes:
  a=x["before"].encode();b=x["after"].encode();need(candidate.count(a)==1,"whole aggregate before");candidate=candidate.replace(a,b,1)
 for n,x in P["new_helpers"].items():candidate+=x["whole_utf8"].encode()
 C=B.parse_source(candidate);need(C["definitions"]==defs and C["functions"]==4461,"complete aggregate definitions")
 undo=candidate
 for n,x in reversed(list(P["new_helpers"].items())):
  b=x["whole_utf8"].encode();need(undo.endswith(b),"exact new helper tail");undo=undo[:-len(b)]
 for x in reversed(changes):
  a=x["before"].encode();b=x["after"].encode();need(undo.count(b)==1,"whole aggregate after");undo=undo.replace(b,a,1)
 need(undo==parent,"complete original aggregate restored")
 changed={n for n in original["definitions"]if defs[n]!=original["definitions"][n]}
 need(changed==set(P["functions"])|set(P["root_dependencies"])and len(changed)==14,"exact14 changed existing bodies")
 mark("complete client two-order composition and original Python AST")
 outgroups={g:dict(v)for g,v in raws.items()};clientproof={}
 for g in("client14","canonical_client14"):
  X=json.loads(read(Q["clients"][g]));n=X["relative_path"];a=raws[g][n]
  need(X["c32_edits"]==CS["clients"][g]["exact_edits"]and X["common_before"]==CS["clients"][g]["before"]and X["c32_intermediate"]==CS["clients"][g]["after"],"complete client C32 SPEC relation")
  need(a==X["common_before"]["whole_utf8"].encode()and pin(a)==same(X["common_before"]),"whole current client before")
  c32=edits(a,X["c32_edits"],"before","after");root=edits(a,X["root_edits"],"before_utf8","after_utf8")
  need(c32==X["c32_intermediate"]["whole_utf8"].encode()and root==X["root_intermediate"]["whole_utf8"].encode(),"whole intermediate clients")
  ab=edits(c32,X["root_edits"],"before_utf8","after_utf8");ba=edits(root,X["c32_edits"],"before","after")
  need(ab==ba==X["after"]["whole_utf8"].encode()and pin(ab)==same(X["after"]),"two complete client orders")
  need(edits(edits(ab,list(reversed(X["root_edits"])),"after_utf8","before_utf8"),list(reversed(X["c32_edits"])),"after","before")==a,"whole client reverse")
  ast.parse(ab,filename=g+"/"+n);outgroups[g][n]=ab
  clientproof[g]=dict(relative_path=n,before=pin(a),after=pin(ab),whole_two_orders_equal=True,whole_reverse=True,client_execution=False,scope=X["scope"])
 mark("exact body relocation with original declaration order")
 layout=json.loads(read(Q["layout"]));target=layout["target"];helper=layout["helper"];move=set(layout["moved_functions"])
 need(target=="f64_normalization_low_r46_v1"and helper=="normalization_cast_complex32_leaf_r47_v1"and len(move)==13 and not(move&changed),"frozen exact layout")
 owners={n:e["name"]for e,raw,u in units for n in u["definitions"]if e["name"]not in B.SUPPORT}
 providers={n:e["name"]for e,raw,u in units for n in u["exports"]}
 for n,x in layout["moved_functions"].items():need(owners[n]==x["from_unit"]and pin(defs[n])==same(x)and defs[n]==original["definitions"][n],"whole relocated original body")
 unitdefs={e["name"]:{n:defs.get(n,v)if e["name"]not in B.SUPPORT else v for n,v in u["definitions"].items()}for e,raw,u in units}
 for n in sorted(move):del unitdefs[owners[n]][n]
 for n in sorted(move):unitdefs[target][n]=defs[n]
 unitdefs[target][helper]=defs[helper]
 def external(n):
  b=defs.get(n)
  if b is None:
   options=[u["definitions"][n]for e,raw,u in units if n in u["exports"]];need(len(options)==1,"one global provider");b=options[0]
  mt=B.HEADER.match(b);need(mt and mt[5].startswith(b"entry("),"whole exported signature")
  return mt[0][:mt.start(5)]+b"external()\n"
 sourceproof={};rendered={}
 for e,raw,u in units:
  name=e["name"];ud=unitdefs[name]
  if name in B.SUPPORT:rendered[name]=raw;continue
  oldimports={mt[1].decode():mt[0]for mt in B.HEADER.finditer(raw)if mt[5]==b"external()"}
  need(set(oldimports)==set(u["imports"]),"all original external declarations")
  removed=set(oldimports)&set(ud);calls=set().union(*[{x.decode()for x in B.CALL.findall(v)}for v in ud.values()])
  added=calls-set(ud)-set(oldimports);first_end=raw.index(b"\n")+1;export_end=raw.index(b")\n",first_end)+2
  need(raw[first_end:export_end].startswith(b"exports("),"original whole export record")
  ordered=[n for n in u["exports"]if n in ud]+[n for n in ud if n not in u["exports"]]
  export_raw=("exports("+",".join(ordered)+")\n").encode()
  cursor=export_end;pieces=[];original_order=[];kept_order=[]
  while cursor<len(raw):
   mt=B.HEADER.match(raw,cursor);need(mt is not None,"original top-level span")
   n=mt[1].decode();original_order.append(n)
   if mt[5]==b"external()":
    part=mt[0];cursor=mt.end()
    if n not in removed:pieces.append(part);kept_order.append(n)
   else:
    part=u["definitions"][n];need(raw[cursor:cursor+len(part)]==part,"whole original body span");cursor+=len(part)
    if n in ud:pieces.append(ud[n]);kept_order.append(n)
  newdefs=[n for n in ud if n not in u["definitions"]]
  result=raw[:first_end]+export_raw+b"".join(external(n)for n in sorted(added))+b"".join(pieces)+b"".join(ud[n]for n in newdefs)
  parsed=B.parse_source(result,unit=True)
  need(parsed["definitions"]==ud and set(parsed["imports"])==(set(oldimports)-removed)|added,"complete declarations")
  removed_original=set(u["definitions"])-set(ud)|removed
  need(kept_order==[n for n in original_order if n not in removed_original],"all retained original top-level order")
  for n in set(oldimports)-removed:need(oldimports[n]in result,"whole original import header retained")
  if not(set(ud)&changed or newdefs or removed_original or added):need(result==raw,"unrelated unit byte-for-byte unchanged")
  rendered[name]=result
  if result!=raw:sourceproof[name]=dict(before=pin(raw),after=pin(result),moved_out=sorted(set(u["definitions"])&move),moved_in=sorted(move)if name==target else[],added_imports=sorted(added),removed_imports=sorted(removed),retained_top_level_order_exact=True,functions=len(ud),signatures=len(parsed["signatures"]),blocks=parsed["blocks"],instructions=parsed["instructions"])
 need(set(sourceproof)==set(layout["expected_changed_units"]),"only exact eight physical units change")
 for e,raw,u in units:outgroups["source82"][prefix+e["path"]]=rendered[e["name"]]
 outgroups["source82"][prefix+manifest["runtime"]["path"]]=candidate
 newmanifest=json.loads(json.dumps(manifest));newmanifest["name"]="complex32_strict_leaf_owner_physical_component_r47_v1"
 newmanifest["runtime"]={**newmanifest["runtime"],"sha256":pin(candidate)["sha256"],**{k:C[k]for k in("functions","blocks","instructions")}}
 for e in newmanifest["units"]:e["sha256"]=pin(rendered[e["name"]])["sha256"]
 outgroups["source82"][prefix+"manifest.json"]=enc(newmanifest)
 in_memory={str(SROOT/newmanifest["runtime"]["path"]):candidate,**{str(SROOT/e["path"]):rendered[e["name"]]for e in newmanifest["units"]}}
 def current_bind(p,sha):
  b=in_memory[str(p)];need(pin(b)["sha256"]==sha,"candidate whole binding");return b
 _,candidate_units,candidate_summary=B.check_sources(newmanifest,SROOT,current_bind)
 need(len(candidate_units)==64 and B.LIMITS==Q["original_limits"],"all64 original limits exact")
 original27=next(raw for e,raw,u in units if e["name"]=="scan3920v1_27")
 need(rendered["scan3920v1_27"]==original27,"scan27 whole untouched")
 p27=B.parse_source(original27,unit=True);need(len(p27["signatures"])==256 and p27["instructions"]==8106,"scan27 frozen capacity")
 mark("identity of every V6 executed HIA body in the physical candidate")
 owner_report_raw=read(Q["owner_report"]);owner_report=json.loads(owner_report_raw)
 packed=read(owner_report["proof"]["compressed"]);payload=zlib.decompress(packed);need(pin(payload)==owner_report["proof"]["decoded"],"full original Owner proof identity")
 proof=json.loads(payload);model=proof["model"];need(model["counts"]["visited_functions"]==363 and model["counts"]["original_backward_steps"]==3,"original model-only population")
 contexts={"runtime":defs,**{e["name"]:u["definitions"]for e,raw,u in units if e["name"]in B.SUPPORT}}
 for alias,x in model["complete_visited_bodies"].items():
  src=x["source"];need(contexts[src["context"]][src["name"]]==src["whole_before_utf8"].encode(),"every executed whole body retained "+alias)
 model_identity=dict(report=pin(owner_report_raw),proof=owner_report["proof"],visited_full_bodies=363,all_visited_bodies_exact=True,model_reexecuted=False,qualification_transferred=False)
 del proof,model,payload,packed
 mark("create-only110 outputs and whole readback")
 roots={"source82":"source82","client14":"client14","canonical_client14":"canonical-client14"};jobs=[]
 for g in outgroups:
  for n,b in outgroups[g].items():jobs.append((g,n,D/"candidate"/roots[g]/n,b))
 need(len(jobs)==110 and len({str(x[2])for x in jobs})==110,"unique complete output paths")
 with ThreadPoolExecutor(max_workers=4)as pool:written=list(pool.map(lambda x:put(x[2],x[3]),jobs))
 afterI=dict(schema="r47.complex32.physical64-component-index.v1",functions=C["functions"],blocks=C["blocks"],instructions=C["instructions"],external_calls=len(B.CALL.findall(candidate)),unit_count=64,parent_index=Q["source_index"],full_SOURCE_admission=None,compiler=None,native=None)
 for g in roots:afterI[g]={}
 for item,pinrow in zip(jobs,written):
  g,n,path,b=item;afterI[g][n]=pinrow;need(read(pinrow)==b,"all110 actual output bytes")
 actual_bound={str((D/"candidate"/"source82"/prefix/e["path"])):rendered[e["name"]]for e in newmanifest["units"]}
 actual_root=D/"candidate"/"source82"/prefix
 def output_bind(p,sha):
  b=Path(p).read_bytes();need(pin(b)["sha256"]==sha,"actual physical source bytes");return b
 _,written_units,written_summary=B.check_sources(newmanifest,actual_root,output_bind);need(written_summary==candidate_summary and len(written_units)==64,"actual written64 all original checks")
 mark("complete source82 and client28 inverse")
 groups={};changed_members=[]
 for g in outgroups:
  groups[g]={}
  for n,b in outgroups[g].items():
   old=raws[g][n];groups[g][n]=dict(before=pin(old),after=pin(b),before_utf8=old.decode(),after_utf8=b.decode())
   if old!=b:changed_members.append(g+"/"+n)
 need(len(changed_members)==12,"ten source and two client files changed")
 complete_inverse=dict(schema="r47.complex32.physical64.complete110-inverse.v1",before_index=I,after_index=afterI,groups=groups,whole_forward_inverse=True,changed_members=changed_members,unit_layout=sourceproof,all_relocated_bodies_whole_unchanged=True)
 inverse_raw=enc(complete_inverse);inverse_packed=zlib.compress(inverse_raw,1);need(zlib.decompress(inverse_packed)==inverse_raw,"complete single-stream inverse codec")
 inv=put(D/"COMPLETE_SOURCE82_CLIENT28_INVERSE.json.zlib",inverse_packed)
 indexpin=put(D/"STATIC_SOURCE_INDEX.json",enc(afterI))
 for g in raws:
  for n,q in mapping[g].items():need(read(q)==raws[g][n],"original110 final readback")
 R=dict(schema="r47.complex32.physical64-component-report.v1",status="PASS_C32_PHYSICAL110_EXACT_BODY_LAYOUT_AND_ORIGINAL64_CHECKS_COMPONENT_ONLY",elapsed_seconds=time.monotonic()-started,source_index=indexpin,parent_index=Q["source_index"],original_counts={k:original[k]for k in("functions","blocks","instructions")},candidate_counts={k:C[k]for k in("functions","blocks","instructions")},original_limits=B.LIMITS,all64_original_checker=True,all110_output_and_parent_readback=True,changed_existing_functions=sorted(changed),new_functions=list(P["new_helpers"]),unit_layout=sourceproof,model_body_identity=model_identity,client_composition=clientproof,full_source_inverse=dict(compressed=inv,decoded=pin(inverse_raw)),inputs=inputs,whole_aggregate_inverse=True,complete_SOURCE_gate_executed=False,ssa_and_cfg_full_guards_executed=False,owner_model_reexecuted=False,client_methods_executed=False,compiler_executed=False,native_executed=False,limits=dict(cpu=resource.getrlimit(resource.RLIMIT_CPU),address_space=resource.getrlimit(resource.RLIMIT_AS),wall_seconds=180,cgroup_claimed=False))
 reportpin=put(D/"REPORT.json",enc(R));handoff=put(D/"HANDOFF.json",enc(dict(schema="r47.complex32.physical64-component-handoff.v1",status=R["status"],source_index=indexpin,report=reportpin,assembly=str(D/"candidate"),full_source_inverse=R["full_source_inverse"],full_SOURCE_admission=None,compiler=None,native=None)))
 print(json.dumps(dict(status=R["status"],elapsed_seconds=R["elapsed_seconds"],handoff=handoff,report=reportpin,source_index=indexpin),sort_keys=True),flush=True)
except BaseException as e:
 R=dict(schema="r47.complex32.physical64-component-failure.v1",phase=phase,error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()),inputs=inputs,elapsed_seconds=time.monotonic()-started,complete_SOURCE_gate_executed=False,compiler_executed=False,native_executed=False)
 q=put(D/"FAILURE.json",enc(R));print(json.dumps(dict(status="FAIL_C32_PHYSICAL_COMPONENT",phase=phase,report=q),sort_keys=True),flush=True);raise
