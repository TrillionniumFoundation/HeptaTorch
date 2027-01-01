#!/usr/bin/env python3
"""Independent complete-source composition reader; no HIA VM, native, or Torch execution."""
import argparse,ast,hashlib,json,os,re,resource,signal,stat,time,zlib
from pathlib import Path
B=Path("/workspace/library-files/heptatorch-execution-cp175")
SOURCE="source82/tools/current_runtime/source/"
RUNTIME=SOURCE+"runtime.hepta"
U26=SOURCE+"units/scan3920v1_26.hepta"
U16=SOURCE+"units/scan3920v1_16.hepta"
UMATH=SOURCE+"units/integration3941_partition_r40_v1.hepta"
PINS={
 "adagrad":(146024,"66b582c314c535adab55f7d9031de32e64ed6f0b5e2d82bba8c0236c27c470a7"),
 "half":(137751,"cabc377f15f6d4ce0c30344dce7ce9969525db1b74b2dcf4359131a1c9200c5f"),
 "composed":(25681,"f39a85356b764c7862d96c49477175c76f630dfabdecba5448f29164e96cdd9c")}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode),"regular actual input")
 return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
INPUTS={}
def read(p,want=None):
 p=Path(p);before=physical(p);b=p.read_bytes();h=pin(b)
 need(physical(p)==before and len(b)==before[4],"stable full source")
 if want is not None:
  if isinstance(want,tuple):need((len(b),h["sha256"])==want,"fixed complete input "+str(p))
  else:need(all(h[k]==v for k,v in want.items()),"fixed role "+str(p))
 row=dict(path=str(p),content=h,physical=before)
 need(str(p)not in INPUTS or INPUTS[str(p)]==row,"same exact repeated role")
 INPUTS[str(p)]=row;return b
def definitions(b):
 found={}
 for m in re.finditer(rb"^fn ([A-Za-z0-9_]+)\([^\n]* entry\([^\n]*\)\n",b,re.M):
  end=b.index(b"\nend\n",m.end())+5;name=m[1].decode()
  need(name not in found,"unique complete body");found[name]=b[m.start():end]
 return found
def external(b):return{m[1].decode():m[0]for m in re.finditer(rb"^fn ([A-Za-z0-9_]+)\([^\n]* external\(\)\n",b,re.M)}
def once(b,old,new):
 need(b.count(old)==1,"unique complete relation replacement");return b.replace(old,new,1)
def package(root,role):
 p=json.loads(read(root/"PROFILE.json",PINS[role]));files=dict(p["files"])
 for key in("builder","stack_inspector"):
  x=p[key];want={k:x[k]for k in("bytes","sha256")}
  need(x["path"]not in files,"separate original helper role");files[x["path"]]=want
 need(len(files)==112 and {x.relative_to(root).as_posix()for x in root.rglob("*")if x.is_file()}==set(files)|{"PROFILE.json"},"exact113 population")
 keep={}
 for name,want in files.items():
  b=read(root/name,want)
  if name in(RUNTIME,U26,U16,UMATH,p["source_manifest"]):keep[name]=b
 return p,files,keep
def save(out,name,b):
 p=out/name
 with p.open("xb")as f:need(f.write(b)==len(b),"whole create-only output")
 need(p.read_bytes()==b,"whole output readback")
def dump_ast(nodes):return ast.dump(ast.Module(body=nodes,type_ignores=[]),include_attributes=False)
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
 a.output.mkdir(parents=True,exist_ok=False)
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(90);os.nice(max(0,19-os.nice(0)))
 start,cpu=time.monotonic(),time.process_time()
 ar=B/"precision/adagrad-public-f32-v1/source-candidate-v1/package"
 hr=B/"owner/adam-lowprecision-admission-v1/actual-source-v7-v1/result/package"
 cr=B/"root-optimizer-composition-v1/result/package"
 apf,af,ad=package(ar,"adagrad");hpf,hf,ha=package(hr,"half");cpf,cf,co=package(cr,"composed")
 need(enc(apf["original14_limits"])==enc(hpf["original14_limits"])==enc(cpf["original14_limits"]),"all original14 exact type-sensitive caps")
 common=read(B/"root-f64-adam-rank64-v1/v2/source-v1/package"/RUNTIME,(15869210,"8b83e0a19c9142758dd3c590645e15e236c5a51871d4c4f2c91490d99e41e6fd"))
 bb,ab,hb,cb=map(definitions,(common,ad[RUNTIME],ha[RUNTIME],co[RUNTIME]))
 need([len(bb),len(ab),len(hb),len(cb)]==[4540,4547,4581,4588],"complete four runtime populations")
 need(set(bb)<=set(ab) and set(bb)<=set(hb),"no old function deletion")
 ca=[n for n in bb if ab[n]!=bb[n]];ch=[n for n in bb if hb[n]!=bb[n]]
 na=[n for n in ab if n not in bb];nh=[n for n in hb if n not in bb]
 need(len(ca)==3 and len(ch)==10 and len(na)==7 and len(nh)==41 and not(set(ca)&set(ch))and not(set(na)&set(nh)),"disjoint complete original and added populations")
 need(set(cb)==set(ab)|set(hb),"whole new definition set")
 proof=[]
 for n,body in cb.items():
  expected=hb[n]if n in ch or n in nh else ab[n]
  need(body==expected,"whole composed body equals exact origin "+n)
  if n in bb:need(bb[n].splitlines()[0]==ab[n].splitlines()[0]==hb[n].splitlines()[0]==body.splitlines()[0],"all4540 full original ABI")
  proof.append(dict(name=n,origin="half"if n in ch or n in nh else"adagrad",body=pin(body),common_body=pin(bb[n])if n in bb else None))
 appended=b"".join(hb[n]for n in nh);whole=ad[RUNTIME]
 for n in ch:whole=once(whole,bb[n],hb[n])
 need(whole+appended==co[RUNTIME],"entire runtime forward bytes including order and separators")
 inverse=co[RUNTIME][:-len(appended)]
 for n in reversed(ch):inverse=once(inverse,hb[n],bb[n])
 need(inverse==ad[RUNTIME],"entire runtime inverse")
 root=B/"root-optimizer-composition-v1/result"
 zr=read(root/"COMPLETE_COMPOSITION_RELATION.json.zlib",(1073382,"2fa0f1f277c6e5354c784b58b4bd8c02c06b324e86f2423ca851e82d808e36e5"))
 obj=zlib.decompressobj();rr=obj.decompress(zr,6507437)+obj.flush()
 need(obj.eof and not obj.unused_data and not obj.unconsumed_tail and pin(rr)["sha256"]=="e1f292d0e6a35ea68d0ff557788b944dc083a73ba4ed5e9b393079b4ead638bf"and len(rr)==6507436,"whole finite relation stream and EOF")
 rel=json.loads(rr)
 for item in rel["changed_units"]:
  name=item["path"];need(item["adagrad_before"].encode()==ad[name]and item["half_before"].encode()==ha[name]and item["after"].encode()==co[name],"complete unit origin/output bodies")
 need(co[U16]==ha[U16]and co[UMATH]==once(ha[UMATH],bb["rmsprop_math_denominator"],ab["rmsprop_math_denominator"]),"exact typed16 and one-call math composition")
 ad26,h26,c26=map(definitions,(ad[U26],ha[U26],co[U26]))
 need(set(c26)==set(h26)|set(na),"unit26 exact merged body population")
 for n,v in c26.items():need(v==(ad26[n]if n in ca or n in na else h26[n]),"unit26 exact body source")
 old_ex=external(ha[U26]);new_ex=external(co[U26])
 need(all(new_ex.get(n)==b for n,b in old_ex.items()),"all complete Half external declarations retained")
 for n,b in new_ex.items():
  if n not in old_ex:need(external(ad[U26]).get(n)==b,"every new import from complete Adagrad ABI")
 need(len(c26)+len(new_ex)<=256,"original256 full declaration bound")
 exports=lambda b:re.search(rb"^exports\(([^)]*)\)$",b,re.M)[1].decode().split(",")
 need(exports(co[U26])==exports(ha[U26])+na,"all original exports plus exact seven public helpers")
 changed_units=[n for n in af if "/units/"in n and af[n]!=cf[n]]
 need(set(changed_units)=={U26,U16,UMATH},"three exact physical unit changes relative to Adagrad")
 am,cm=map(definitions,(ad[UMATH],co[UMATH]))
 relocated=set(am)-set(cm)
 need(relocated=={"adam_scalar66_element","owned_adam_initialize","owned_amsgrad_initialize4"} and not(set(cm)-set(am)),"exact three original Half physical definition relocations")
 need(all(cm[n]==am[n] for n in cm),"every remaining full math body unchanged including repaired denominator")
 need(all(n in c26 and c26[n]==hb[n] and cb[n]==hb[n] for n in relocated),"all relocated complete Half definitions exist in unit26 and aggregate")
 need(cm["rmsprop_math_denominator"]==ab["rmsprop_math_denominator"],"exact prior single-call numerical fix retained")
 # Complete public client fields and exact suffix relation.
 acr=B/"precision/adagrad-public-f32-v1/client-candidate-v1/client/heptatorch"
 hcr=B/"owner/adam-lowprecision-admission-v1/client-exact-v1/heptatorch"
 ccr=root/"client/heptatorch";manifest=json.loads(read(root/"client/FILES.json",(2683,"90f0fde68f46ec227ff8b4930022be8bdef90ca22e0557104db9d49d7a71f93a")))
 need(len(manifest)==14 and {p.name for p in ccr.glob("*.py")}==set(manifest),"all composed14 client files")
 clients={}
 for name,want in manifest.items():
  v=read(ccr/name,want);av=read(acr/name);hv=read(hcr/name)
  if name!="optim.py":need(v==av==hv,"all13 complete unchanged client bodies")
  else:clients=dict(adagrad=av,half=hv,composed=v)
 baseclient=rel["client_original_prefix"].encode()
 need(pin(baseclient)["sha256"]=="c6e85cb582b6a213d66065d1e3dcc86cd5bdbc52a4368cf23f5b6bb160a949e0","exact original release optimizer source")
 ac,hc,cc=(clients[n]for n in("adagrad","half","composed"))
 need(ac.startswith(baseclient)and cc==hc+ac[len(baseclient):],"entire actual client inverse")
 for key,value in(("client_adagrad_before",ac),("client_half_before",hc),("client_after",cc)):need(rel[key].encode()==value,"raw relation matches actual client file")
 bn,an,hn,cn=(ast.parse(x)for x in(baseclient,ac,hc,cc))
 need(dump_ast(an.body[:len(bn.body)])==dump_ast(bn.body),"original entire prefix AST")
 need(dump_ast(cn.body[:len(hn.body)])==dump_ast(hn.body)and dump_ast(cn.body[len(hn.body):])==dump_ast(an.body[len(bn.body):]),"all original and appended class ASTs")
 def classes(tree):return{x.name:x for x in tree.body if isinstance(x,ast.ClassDef)}
 bc,hc_ast=classes(bn),classes(hn)
 def method(c,name):return next(x for x in c.body if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef))and x.name==name)
 old_method=method(bc["Adam"],"_parameter");new_method=method(hc_ast["Adam"],"_parameter")
 full_half_method=ast.get_source_segment(clients["half"].decode(),new_method)
 for i,node in enumerate(hc_ast["Adam"].body):
  if node is new_method:hc_ast["Adam"].body[i]=old_method
 def drop_docstrings(tree):
  for node in ast.walk(tree):
   if isinstance(node,(ast.Module,ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef))and node.body and isinstance(node.body[0],ast.Expr)and isinstance(node.body[0].value,ast.Constant)and isinstance(node.body[0].value.value,str):node.body.pop(0)
 drop_docstrings(bn);drop_docstrings(hn)
 need(ast.dump(bn,include_attributes=False)==ast.dump(hn,include_attributes=False),"only Adam parameter admission and explicit docstrings differ in original prefix")
 # Record every changed helper reachable from the exact public roots. This is
 # a dependency boundary, not a claim that composition transfers old application results.
 calls=lambda b:re.findall(rb'"function"\s*:\s*"([^"]+)"',b)
 roots=na;seen=set();pending=list(roots);missing=set()
 while pending:
  n=pending.pop()
  if n in seen:continue
  if n not in cb:missing.add(n);continue
  seen.add(n);pending.extend(x.decode()for x in calls(cb[n]))
 shared=[n for n in ch if n in seen]
 context={n:dict(before=bb[n].decode(),after=cb[n].decode())for n in shared}
 save(a.output,"ALL_FUNCTION_ORIGINS.json",enc(dict(schema="heptatorch.optimizer-composition.independent-all-function-origins.v1",common_runtime=pin(common),adagrad_runtime=pin(ad[RUNTIME]),half_runtime=pin(ha[RUNTIME]),composed_runtime=pin(co[RUNTIME]),rows=proof)))
 save(a.output,"SHARED_DEPENDENCY_CONTEXT.json",enc(dict(schema="heptatorch.optimizer-composition.shared-dependency-static-boundary.v1",public_roots=roots,reachable_aggregate_functions=len(seen),unresolved_aggregate_local_or_external_names=sorted(missing),changed_shared_dependencies=context,complete_actual_Half_client_parameter_method=full_half_method,application_equivalence_claimed=False,all_unresolved_names_remain_subject_to_original64_provider_checks=True)))
 initial=list(INPUTS.values())
 for x in initial:need(pin(read(Path(x["path"])))==x["content"],"every original full input final reread")
 report=dict(schema="heptatorch.optimizer-composition.independent-peer-read.v2",status="PASS_COMPLETE_SOURCE_COMPOSITION_AND_CLIENT_INVERSES_ONLY",inputs=initial,source_counts=dict(common=4540,adagrad=4547,half=4581,composed=4588),changed_original_functions=dict(adagrad_and_RMSprop=ca,half=ch),new_functions=dict(adagrad_and_RMSprop=na,half=nh),all4540_ABI_headers_unchanged=True,all4588_whole_bodies_equal_exact_origins=True,full_runtime_forward_inverse=True,unit26_complete_import_export_body_relation=True,client14_exact_suffix_relation=True,original_client_executable_AST_only_changes_Adam_parameter_admission=True,original14_limits=cpf["original14_limits"],shared_changed_dependency_names=shared,unresolved_aggregate_names=sorted(missing),source_VM_executed=False,native_executed=False,Torch_executed=False,full_Owner_qualification=False,combined_application_qualification=False,existing_parent_failures_reclassified=False,limits=dict(CPU=60,wall=90,outer=120,AS=536870912,nice=19),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
 need(report["CPU_seconds"]<=60 and report["wall_seconds"]<=90,"fixed independent reader resource bound")
 save(a.output,"REPORT.json",enc(report));print(json.dumps({k:report[k]for k in("status","CPU_seconds","wall_seconds","shared_changed_dependency_names","unresolved_aggregate_names")}),flush=True)
if __name__=="__main__":main()

