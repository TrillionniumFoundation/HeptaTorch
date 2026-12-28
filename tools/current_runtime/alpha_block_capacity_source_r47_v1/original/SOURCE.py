"""Compact exact alpha-equivalent blocks under the unchanged original source gates."""
import argparse,ast,copy,hashlib,json,pathlib,sys,time,traceback,types,zlib
P=pathlib.Path
PARENT={"bytes":38745,"sha256":"41fabec959d6eb9a622b35895c9927d1c51a04d32f29ca171c6b5a9e8bb17ee0"}
BUILDER={"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"}
COMMON={"bytes":24886,"sha256":"e1392c237a7cd42d98fa8ab545dc222e023a2008d8f268b36b5dedf38e1a8a98"}
RP="tools/current_runtime/source/runtime.hepta";MP="tools/current_runtime/source/manifest.json";BP="tools/current_runtime/build.py";PREFIX="tools/current_runtime/source"
STATUS="PASS_ALPHA_EQUIVALENT_BLOCK_CAPACITY_SOURCE_ONLY"
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--base-assembly",type=P,required=True);ap.add_argument("--base-index",type=P,required=True);ap.add_argument("--output",type=P,required=True);a=ap.parse_args()
 if not(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize):raise ValueError("isolated Python")
 here=P(__file__).absolute().parent;base=a.base_assembly.absolute();ip=a.base_index.absolute();out=a.output.absolute()
 raw=(here/"COMMON_SOURCE.original.py").read_bytes()
 if len(raw)!=COMMON["bytes"]or hashlib.sha256(raw).hexdigest()!=COMMON["sha256"]:raise ValueError("fixed common input")
 U=types.ModuleType("_block_capacity_common");U.__file__=str(here/"COMMON_SOURCE.original.py");sys.modules[U.__name__]=U;exec(compile(raw,U.__file__,"exec"),U.__dict__)
 need,pin,ident,enc,parse,relative,read,write=U.need,U.pin,U.ident,U.enc,U.parse,U.relative,U.read,U.write
 need(base.is_dir()and not out.exists()and out!=base and base not in out.parents and out not in base.parents and here not in out.parents,"fresh separate output");out.mkdir(parents=True)
 R=dict(schema="r47.alpha-block-capacity.source-report.v1",status="STARTING",started_time_ns=time.time_ns(),compiler_executed=False,native_executed=False,Torch_executed=False,actual_cold=None,actual_native=None,full_SOURCE_admission=None,old_native_qualification_transferred=False);inputs={}
 def bind(path,expected=None):
  path=P(path);b=read(path)
  if expected is not None:need(pin(b)==ident(expected),"complete input "+str(path))
  need(str(path)not in inputs or inputs[str(path)]==b,"stable input");inputs[str(path)]=b;return b
 def module(name,path,expected=None):
  raw=bind(path,expected);m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(raw,m.__file__,"exec"),m.__dict__);return m
 def zwrite(name,value):
  raw=enc(value);packed=zlib.compress(raw,9);need(zlib.decompress(packed)==raw,"complete lossless proof")
  return dict(codec="zlib",file=write(out/name,packed),decoded=pin(raw))
 def audit(event,args):
  if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("source gate forbids children and network")
 sys.addaudithook(audit)
 try:
  bind(P(__file__).absolute());bind(here/"COMMON_SOURCE.original.py",COMMON)
  cfg=parse(bind(here/"FIXED_INPUTS.json"));fixed={n:bind(here/relative(n),e)for n,e in cfg["files"].items()}
  I=parse(bind(ip,PARENT));need(I["schema"]=="r47.composed-half-query-unique-ssa-source.v1"and I["unit_count"]==64 and len(I["limits"])==14,"exact41fa original64/14")
  def control(name,file):return module(name,here/file,cfg["files"][file])
  B=control("_block_alpha","BLOCK_ALPHA.py");T=control("_block_transform","BLOCK_TRANSFORM.py");C=control("_block_controls","BLOCK_CONTROLS.py")
  D=control("_all_declarations","SSA_DECLARATION_UNIQUENESS.py");SG=control("_native_ssa","NATIVE_SSA_CAPACITY_GUARD.py")
  controls=C.run(B,T);need(controls["status"]=="PASS_TYPED_ACTION_EDGE_RELATION_CONTROLS"and controls["negative_controls"]==11,"exact adversarial controls")
  before={}
  for group,directory,count in U.GROUPS:
   root=base/directory;need(len(I[group])==count and {p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(I[group]),"original complete110")
   before[group]={n:bind(root/relative(n),e)for n,e in I[group].items()}
  M=module("_frozen_builder",base/"source82"/BP,BUILDER);need(M.LIMITS==I["limits"],"all14 limits unchanged")
  manifest=parse(before["source82"][MP]);need(enc(manifest)==before["source82"][MP],"canonical whole manifest")
  def old_read(path,digest=None):
   b=bind(path)
   if digest is not None:need(pin(b)["sha256"]==digest,"parent source digest")
   return b
  runtime,units,old_summary=M.check_sources(manifest,base/"source82"/PREFIX,old_read);oldp=M.parse_source(runtime)
  need(oldp["functions"]==4455 and len(units)==64,"complete4455/64")
  exclusion=parse(fixed["EXCLUSIONS.json"]);exclude=set(exclusion["functions"]);support=set()
  for entry,raw,unit in units:
   if entry["name"]in M.SUPPORT:support.update(unit["definitions"])
  exclude.update(support);replacements={};proofs={};relations={}
  for name,body in oldp["definitions"].items():
   if name in exclude:continue
   result,proof=T.forward(body,B);relation=T.verify_relation(body,result,proof,B)
   if result!=body:
    need(relation["blocks_removed"]>0,"actual block reduction");replacements[name]=result;proofs[name]=proof;relations[name]=relation
  need(replacements and not(set(replacements)&exclude),"nonempty disjoint pure capacity change")
  def rewrite(raw):
   parsed=M.parse_source(raw,unit=raw.splitlines()[1].startswith(b"exports("));parts=[];pos=0
   for match in M.HEADER.finditer(raw):
    name=match[1].decode()
    if match[5]==b"external()"or name not in replacements:continue
    body=parsed["definitions"][name];need(body==oldp["definitions"][name],"original whole owner body")
    at=match.start();end=at+len(body);need(raw[at:end]==body and at>=pos,"whole defined range")
    parts.extend((raw[pos:at],replacements[name]));pos=end
   parts.append(raw[pos:]);return b"".join(parts)
  after={g:dict(v)for g,v in before.items()};after["source82"][RP]=rewrite(runtime)
  newp=M.parse_source(after["source82"][RP])
  need(newp["signatures"]==oldp["signatures"]and newp["calls"]==oldp["calls"]and set(newp["definitions"])==set(oldp["definitions"]),"all4455 signatures and callee sets unchanged")
  for name,body in oldp["definitions"].items():need(newp["definitions"][name]==replacements.get(name,body),"every whole function")
  m=copy.deepcopy(manifest);need("expected_native_sha256"not in m,"no transferred native")
  m["name"]="current97_alpha_equivalent_block_capacity_r47_v1"
  m["runtime"].update(sha256=pin(after["source82"][RP])["sha256"],**{k:newp[k]for k in("functions","blocks","instructions")})
  unit_rows=[];external=0;changed_units=[]
  for e,raw,parsed_unit in units:
   path=PREFIX+"/"+e["path"];new=raw if e["name"]in M.SUPPORT else rewrite(raw);after["source82"][path]=new;nu=M.parse_source(new,unit=True)
   for key in("signatures","imports","exports","calls"):need(nu[key]==parsed_unit[key],"all64 ABI and callees "+key)
   if new!=raw:changed_units.append(e["name"])
   external+=sum(x.decode()in nu["imports"]for x in M.CALL.findall(new))
   unit_rows.append(dict(name=e["name"],before=pin(raw),after=pin(new),functions=nu["functions"],signatures=len(nu["signatures"]),blocks_before=parsed_unit["blocks"],blocks_after=nu["blocks"],instructions_before=parsed_unit["instructions"],instructions_after=nu["instructions"],ABI_imports_exports_callees_unchanged=True))
  for e in m["units"]:
   path=PREFIX+"/"+e["path"];need("expected_object_sha256"not in e,"no transferred object");e["sha256"]=pin(after["source82"][path])["sha256"]
  after["source82"][MP]=enc(m)
  need(newp["functions"]==I["functions"]and newp["blocks"]<I["blocks"]and newp["instructions"]<I["instructions"],"only reduced complete counts")
  candidate=out/"candidate";endpoints={}
  for group,directory,count in U.GROUPS:
   endpoints[group]={}
   for n,b in after[group].items():
    if group!="source82":need(b==before[group][n],"all28 unchanged");ast.parse(b,n)
    endpoints[group][n]=write(candidate/directory/relative(n),b)
  def new_read(path,digest=None):
   b=read(path)
   if digest is not None:need(pin(b)["sha256"]==digest,"candidate digest")
   return b
  final_runtime,final_units,summary=M.check_sources(m,candidate/"source82"/PREFIX,new_read)
  need(final_runtime==after["source82"][RP]and summary["module_dependencies"]==old_summary["module_dependencies"],"unchanged complete module DAG")
  parent_ssa=SG.verify(M,runtime,units,fixed["SSA_CHECK.original.py"],fixed["SSA_PROFILE.json"])
  next_ssa=SG.verify(M,final_runtime,final_units,fixed["SSA_CHECK.original.py"],fixed["SSA_PROFILE.json"])
  need(parent_ssa["status"]==next_ssa["status"]=="PASS_ORIGINAL_NATIVE_SSA_CAPACITY"and next_ssa["maximum_highest_slot"]<=2047,"original native SSA capacity")
  declarations=D.scan(M,final_runtime,final_units);need(declarations["status"]=="PASS_COMPLETE_DECLARATION_UNIQUENESS"and declarations["aggregate_functions"]==4455 and declarations["unit_function_instances"]==4483,"complete unique4455/4483")
  index=dict(schema="r47.alpha-equivalent-block-capacity-source.v1",status=STATUS,**{k:newp[k]for k in("functions","blocks","instructions")},external_calls=external,unit_count=64,limits=M.LIMITS,parent_index=dict(path=str(ip),**PARENT),actual_source=True,actual_cold=None,actual_native=None,**endpoints)
  relation_file=zwrite("COMPLETE_TYPED_BLOCK_RELATIONS.json.zlib",dict(schema="r47.complete-function-block-bisimulations.v1",functions=proofs,relations=relations,all4455_function_population=sorted(oldp["definitions"]),excluded_functions=sorted(exclude),unchanged_function_count=4455-len(replacements),controls=controls))
  sp=zwrite("ORIGINAL_NATIVE_SSA_ALL_FUNCTIONS.json.zlib",dict(parent=parent_ssa,candidate=next_ssa));dp=zwrite("COMPLETE_DECLARATION_UNIQUENESS.json.zlib",declarations)
  up=write(out/"ORIGINAL64_ABI_AND_DAG_PROOF.json",dict(units=unit_rows,before=old_summary,after=summary,limits=M.LIMITS))
  inverse=dict(schema="r47.alpha-block-capacity.complete110-inverse.v1",before_index=I,after_index=index,whole_forward_inverse=True,groups={})
  for group,directory,count in U.GROUPS:
   inverse["groups"][group]={}
   for n,b in before[group].items():
    a=after[group][n];restored=a
    if group=="source82"and n==MP:restored=enc(manifest)
    elif group=="source82"and b!=a:
     parsed_file=M.parse_source(a,unit=n!=RP);pieces=[];pos=0
     for match in M.HEADER.finditer(a):
      name=match[1].decode()
      if match[5]==b"external()"or name not in replacements:continue
      body=parsed_file["definitions"][name];at=match.start();end=at+len(body);need(body==replacements[name]and a[at:end]==body and at>=pos,"inverse exact source range")
      pieces.extend((a[pos:at],oldp["definitions"][name]));pos=end
     pieces.append(a[pos:]);restored=b"".join(pieces)
    need(restored==b,"all110 byte inverse")
    inverse["groups"][group][n]=dict(before=pin(b),after=pin(a),before_utf8=b.decode(),after_utf8=a.decode())
  iv=zwrite("COMPLETE_SOURCE82_CLIENT28_INVERSE.json.zlib",inverse)
  for group,directory,count in U.GROUPS:
   for n,e in endpoints[group].items():need(read(e["path"])==after[group][n],"all110 output readback")
  for path,b in inputs.items():need(read(path)==b,"all original inputs unchanged")
  need(not any(n=="torch"or n.startswith("torch.")for n in sys.modules),"no Torch import")
  ix=write(out/"STATIC_SOURCE_INDEX.json",index)
  R.update(status=STATUS,source_index=ix,assembly=str(candidate),parent_index=dict(path=str(ip),**PARENT),full_source_inverse=iv,block_relation_proof=relation_file,unit_proof=up,declaration_uniqueness_proof=dp,native_ssa_proof=sp,
   native_ssa_counts=dict(parent_functions=parent_ssa["aggregate_functions"],candidate_functions=next_ssa["aggregate_functions"],parent_unit_instances=parent_ssa["unit_function_instances"],candidate_unit_instances=next_ssa["unit_function_instances"],parent_max=parent_ssa["maximum_highest_slot"],candidate_max=next_ssa["maximum_highest_slot"]),
   all64_original14_passed=True,all_functions_and64_native_ssa_passed=True,all_declarations_unique=True,original_native_ssa_limit=2047,complete82_forward_inverse=True,complete28_forward_inverse=True,all28_clients_unchanged=True,
   changed_functions=sorted(replacements),new_functions=[],unchanged_function_count=4455-len(replacements),excluded_functions=sorted(exclude),active_feature_bodies_unchanged=True,pinned_support_units_unchanged=True,changed_units=changed_units,
   changed_files=sorted(n for n in before["source82"]if before["source82"][n]!=after["source82"][n]),
   counts_before={k:I[k]for k in("functions","blocks","instructions","external_calls","unit_count")},counts_after={k:index[k]for k in("functions","blocks","instructions","external_calls","unit_count")},
   typed_block_relations=len(relations),blocks_removed=sum(r["blocks_removed"]for r in relations.values()),all_retained_action_bytes_unchanged=True,all_typed_actions_and_terminal_edges_related=True,
   negative_controls=controls["negative_controls"],limits=M.LIMITS,all_inputs={p:pin(b)for p,b in inputs.items()},all_inputs_unchanged=True,estimated_native_size=None)
 except BaseException as e:R.update(status="FAIL_ALPHA_EQUIVALENT_BLOCK_CAPACITY_SOURCE_ONLY",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()))
 finally:
  R["finished_time_ns"]=time.time_ns();rp=write(out/"REPORT.json",R)
  hp=write(out/"HANDOFF.json",dict(schema="r47.alpha-block-capacity.source-handoff.v1",status=R["status"],report=rp,source_index=R.get("source_index"),assembly=R.get("assembly"),full_source_inverse=R.get("full_source_inverse"),block_relation_proof=R.get("block_relation_proof"),unit_proof=R.get("unit_proof"),declaration_uniqueness_proof=R.get("declaration_uniqueness_proof"),native_ssa_proof=R.get("native_ssa_proof"),counts_before=R.get("counts_before"),counts_after=R.get("counts_after"),changed_functions=R.get("changed_functions"),actual_cold=None,actual_native=None,full_SOURCE_admission=None))
  print(json.dumps(dict(status=R["status"],handoff=hp,report=rp),sort_keys=True),flush=True)
 return 0 if R["status"]==STATUS else 1
if __name__=="__main__":raise SystemExit(main())
