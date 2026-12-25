import ast,copy,hashlib,json,os,re,sys,traceback
from pathlib import Path
q=json.load(sys.stdin);O=Path(q["output"]);assert not O.exists();O.mkdir(parents=True);inputs=[]
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(e):
 b=Path(e["path"]).read_bytes();assert pin(b)=={k:e[k]for k in("bytes","sha256")},e["path"];inputs.append(dict(e));return b
def js(e):return json.loads(read(e))
def put(rel,b):
 p=O/rel;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 return dict(path=str(p),**pin(b))
def dump(rel,x):return put(rel,enc(x))
def audit(event,args):
 if event=="subprocess.Popen"or event.startswith(("socket.","os.exec","os.spawn"))or event in("os.system","os.fork","os.forkpty"):raise AssertionError(event)
 if event=="open":
  p,m,f=args;writing=isinstance(f,int)and f&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND)or isinstance(m,str)and any(c in m for c in"wax+")
  if writing:assert isinstance(p,(str,bytes,os.PathLike))and Path(os.fsdecode(p)).absolute().is_relative_to(O),(event,p)
 if event in("os.mkdir","os.remove","os.rmdir","os.rename","os.link","os.symlink","os.chmod"):assert Path(os.fsdecode(args[0])).absolute().is_relative_to(O),(event,args[0])
sys.addaudithook(audit)
def functions(t):return {n.name:ast.get_source_segment(t,n)for n in ast.parse(t).body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
def diff(a,b,p=()):
 if type(a)is dict and type(b)is dict and a.keys()==b.keys():return [r for k in a for r in diff(a[k],b[k],p+(k,))]
 if type(a)is list and type(b)is list and len(a)==len(b):return [r for i,(x,y)in enumerate(zip(a,b))for r in diff(x,y,p+(i,))]
 return []if a==b else[dict(path=list(p),before=a,after=b)]
def apply(v,rows,reverse=False):
 out=copy.deepcopy(v)
 for r in reversed(rows)if reverse else rows:
  at=out
  for k in r["path"][:-1]:at=at[k]
  k=r["path"][-1];a=r["after"]if reverse else r["before"];b=r["before"]if reverse else r["after"];assert at[k]==a;at[k]=copy.deepcopy(b)
 return out
def parser(raw,path):
 wanted={"SUPPORT","LIMITS","NAME","HEADER","CALL","COMPILER"};fns={"require","sha","signature","parse_source"};ns=[]
 for n in ast.parse(raw.decode()).body:
  if isinstance(n,ast.Assign)and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)and n.targets[0].id in wanted:ns.append(n)
  elif isinstance(n,ast.FunctionDef)and n.name in fns:ns.append(n)
 assert {n.targets[0].id for n in ns if isinstance(n,ast.Assign)}==wanted and {n.name for n in ns if isinstance(n,ast.FunctionDef)}==fns
 E={"re":re,"hashlib":hashlib};exec(compile(ast.Module(body=ns,type_ignores=[]),path+"#pure_parser_only","exec"),E);return E
def main():
 PC=put("PREPARATION_CONTROLLER.py",q["program"].encode());PQ=dump("PREPARATION_REQUEST.json",{k:v for k,v in q.items()if k not in("program","measurement_controller")})
 oc=read(q["original_controller"]);oqr=read(q["original_request"]);olr=read(q["original_launch"]);oq=json.loads(oqr);ol=json.loads(olr)
 assert oqr==enc(oq)and olr==enc(ol)and ol["stdin"].encode()==oqr
 assert oq["controller"]==q["original_controller"]and ol["args"]==["-I","-B","-S",q["original_controller"]["path"]]
 assert ol["host"]=="HST01"and ol["executable"]=="/usr/bin/python3"and ol["cwd"]=="/PUBHOME/HeptaTorch-work"
 assert ol["timeout_seconds"]==330 and ol["memory_max_bytes"]==4294967296
 for k in("compiler","source_contract"):read(oq[k])
 R=js(q["candidate_report"]);scope=js(R["scope"]);effect=js(R["effect"]);I=js(R["whole_inverse"])
 assert R["status"]=="PASS_FINITE_STATIC_EXISTING_SHRINK_DELTA_REUSE_ONLY"and R["owner"]=="scan3920v1_16"
 assert R["selected_block_parameters_after"]==14 and R["parameter_limit"]==16 and R["instruction_delta"]==-2 and R["source_byte_delta"]==-73
 assert R["machine_text_delta"]is None and R["image_delta"]is None and not R["cold_or_native_executed"]and not R["source_admission_executed"]
 for k in("controller","request","transform","verifier"):read(R[k])
 bodies={s:read(R["unit_"+s])for s in("before","after")};fb={s:read(R["function_"+s])for s in("before","after")}
 for s in fb:assert I["whole_"+s].encode()==fb[s]
 x=fb["before"].decode()
 for e in I["three_sequential_exact_splices"]:
  i=e["start"];a=e["whole_before"];b=e["whole_after"];assert x[i:i+len(a)]==a;x=x[:i]+b+x[i+len(a):]
 assert x.encode()==fb["after"]
 for e in reversed(I["three_sequential_exact_splices"]):
  i=e["start"];a=e["whole_before"];b=e["whole_after"];assert x[i:i+len(b)]==b;x=x[:i]+a+x[i+len(b):]
 assert x.encode()==fb["before"]
 assert bodies["before"].count(fb["before"])==bodies["after"].count(fb["after"])==1
 assert bodies["before"].replace(fb["before"],fb["after"],1)==bodies["after"]and bodies["after"].replace(fb["after"],fb["before"],1)==bodies["before"]
 P=parser(read(oq["builder"]),oq["builder"]["path"]);assert P["LIMITS"]==oq["limits"]==scope["all14_limits"]and P["LIMITS"]["parameters"]==16 and P["COMPILER"]==oq["compiler"]["sha256"]
 pp={s:P["parse_source"](x,unit=True)for s,x in bodies.items()};a=pp["before"];b=pp["after"];target="capacity_f32_elu_celu_gelu_forward_r46_v1"
 assert a["signatures"]==b["signatures"]and list(a["signatures"])==list(b["signatures"])
 assert a["imports"]==b["imports"]and list(a["imports"])==list(b["imports"])and a["exports"]==b["exports"]and a["calls"]==b["calls"]
 assert {n for n in a["definitions"]if a["definitions"][n]!=b["definitions"][n]}=={target}
 for s in pp:assert pp[s]["definitions"][target]==fb[s]
 assert len(a["definitions"])==len(b["definitions"])==115 and len(a["signatures"])==len(b["signatures"])==214
 assert a["instructions"]==4097 and b["instructions"]==4095 and a["blocks"]==b["blocks"]==1076
 ex={s:next(x for x in raw.decode().splitlines(keepends=True)if x.startswith("exports("))for s,raw in bodies.items()};assert ex["before"]==ex["after"]
 slots=[dict(name=n,ordinal=i,signature=repr(a["signatures"][n]))for i,n in enumerate(a["signatures"])if n in a["imports"]]
 rel={s:sum(t.decode()in p["imports"]for raw in p["definitions"].values()for t in P["CALL"].findall(raw))for s,p in pp.items()};assert rel["before"]==rel["after"]
 co=dict(status="STATIC_UNIT_INPUTS_FOR_MEASUREMENT_ONLY",owner="scan3920v1_16",target=target,helper=None,limits=P["LIMITS"],proof_report=q["candidate_report"],complete_effect=R["effect"],whole_delta=R["whole_inverse"],scope=R["scope"],all_old_signature_ordinals_unchanged=True,old_ABIs_imports_DAG_unchanged=True,no_actual_source_or_cold=True,exports_before=ex["before"],exports_after=ex["after"],unchanged_external_import_slots=slots,external_call_sites=rel["before"])
 for s,p in pp.items():co[s]=dict(whole=pin(bodies[s]),counts=dict(functions=p["functions"],signatures=len(p["signatures"]),blocks=p["blocks"],instructions=p["instructions"],source_bytes=len(bodies[s])))
 CO=dump("SOURCE_CONTRACT.json",co);nc=q["measurement_controller"].encode();cur=oc.decode();ed=[]
 for old,new in q["controller_replacements"]:
  assert old!=new and cur.count(old)==1;i=cur.index(old);ed.append(dict(start=i,whole_before=old,whole_after=new));cur=cur[:i]+new+cur[i+len(old):]
 assert cur.encode()==nc and len(ed)==7
 for e in reversed(ed):
  i=e["start"];old=e["whole_before"];new=e["whole_after"];assert cur[i:i+len(new)]==new;cur=cur[:i]+old+cur[i+len(new):]
 assert cur.encode()==oc
 of=functions(oc.decode());nf=functions(nc.decode());assert of==nf and set(of)=={"pin","enc","read","put","finish_watch","require","sha","audit","save","run","elf_section_symbols"}
 assert nc.count(b"subprocess.run(")==oc.count(b"subprocess.run(")==1 and b"timeout=120"in nc and nc.count(b"sys.addaudithook(audit)")==1
 compile(nc,"MEASUREMENT_CONTROLLER.py","exec");C=put("MEASUREMENT_CONTROLLER.py",nc)
 nq=copy.deepcopy(oq);nq["controller"]=C;nq["output"]=q["future_output"];nq["proof_report"]=q["candidate_report"];nq["source_contract"]=CO;assert not Path(nq["output"]).exists()
 for r,s in zip(nq["requests"],("before","after")):
  assert r["label"]==s;r["stdin"]=R["unit_"+s];r["argv"]=[nq["output"]+"/toolchain/stack-module-compiler"];r["cwd"]=nq["output"];assert r["env"]=={"PATH":""}and r["timeout_seconds"]==120
 assert all(nq[k]==oq[k]for k in("builder","compiler","limits","timeout_seconds_per_tool"))and nq["timeout_seconds_per_tool"]==120
 nqr=enc(nq);Q=put("MEASUREMENT_REQUEST.json",nqr);STD=put("PREPARED_STDIN.bin",nqr)
 nl=copy.deepcopy(ol);nl["args"][-1]=C["path"];nl["stdin"]=nqr.decode();nl["idempotency_key"]="PUBIDENT0016______________________________________________"
 assert {k:v for k,v in nl.items()if k not in("args","stdin","idempotency_key")}=={k:v for k,v in ol.items()if k not in("args","stdin","idempotency_key")}
 nlr=enc(nl);L=put("PREPARED_MEASUREMENT_LAUNCH.json",nlr);qd=diff(oq,nq);ld=diff(ol,nl)
 assert apply(oq,qd)==nq and enc(apply(nq,qd,True))==oqr and apply(ol,ld)==nl and enc(apply(nl,ld,True))==olr
 assert nl["stdin"].encode()==nqr
 D=dump("COMPLETE_CONTROLLER_REQUEST_LAUNCH_INVERSE.json",dict(controller=dict(original=q["original_controller"],adapted=C,whole_original=oc.decode(),whole_adapted=nc.decode(),sequential_edits=ed),request=dict(original=q["original_request"],adapted=Q,whole_original=oqr.decode(),whole_adapted=nqr.decode(),leaf_edits=qd),launch=dict(original=q["original_launch"],adapted=L,whole_original=olr.decode(),whole_adapted=nlr.decode(),leaf_edits=ld),all_original_functions_whole_equal={n:pin(x.encode())for n,x in of.items()},all_forward_reverse_complete=True))
 V=dump("UNLAUNCHED_VALIDATION.json",dict(status="PASS_STATIC_TWO_OWNER16_OBJECT_ENTRY_PREPARATION_ONLY",original_run_audit_FIFO_read_write_ELF_whole_equal=True,all11_original_functions_whole_equal=True,controller_replacements=7,original14_limits=P["LIMITS"],requests=2,outer_timeout_seconds=330,memory_max_bytes=4294967296,per_tool_timeout_seconds=120,candidate_current_before=R["unit_before"],candidate_current_after=R["unit_after"],external_relocation_contract=rel["before"],no_actual_measurement_launch=True,no_source_cold_native=True,measurement_output_still_absent=not Path(nq["output"]).exists()))
 report=dict(status="PASS_PREPARED_SHRINK_TWO_OWNER16_OBJECT_MEASUREMENT_NOT_EXECUTED",preparation_controller=PC,preparation_request=PQ,measurement_controller=C,measurement_request=Q,prepared_launch=L,prepared_stdin=STD,source_contract=CO,candidate=q["candidate_report"],full_inverse=D,unlaunched_validation=V,original_controller=q["original_controller"],original_request=q["original_request"],original_launch=q["original_launch"],original_limits=P["LIMITS"],original11_functions_whole_equal=True,parameter_limit=16,selected_after_parameters=14,machine_delta=None,actual_measurement=None,no_link_cold_native_or_behavior=True,actual4402_source_untouched=True,input_pins=inputs)
 RP=dump("REPORT.json",report)
 print(json.dumps(dict(report=RP,controller=C,request=Q,launch=L,stdin=STD,contract=CO,inverse=D,validation=V,status=report["status"]),sort_keys=True),flush=True)
try:main()
except BaseException as e:
 dump("FAILURE.json",dict(exception=repr(e),traceback=traceback.format_exc(),input_pins=inputs,measurement_not_started=True));raise
