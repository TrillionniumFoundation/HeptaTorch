import ast,copy,hashlib,json,os,stat,struct,subprocess,sys,time,traceback,types
from pathlib import Path
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=Path(p);assert p.is_absolute() and not any(x.is_symlink()for x in(p,*p.parents)),str(p)
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  st=os.fstat(f.fileno());assert stat.S_ISREG(st.st_mode)and st.st_nlink==1,str(p);ph={k:str(getattr(st,k))for k in F};b=f.read();assert ph=={k:str(getattr(os.fstat(f.fileno()),k))for k in F}
 assert ph=={k:str(getattr(p.lstat(),k))for k in F},str(p)
 if isinstance(e,str):assert pin(b)["sha256"]==e,str(p)
 elif e:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 v=dict(**pin(b),physical=ph);assert str(p)not in watch or watch[str(p)]==v,str(p);watch[str(p)]=v;return b
def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert read(p)==b;return dict(path=str(p),**pin(b))
def finish_watch():
 for p,v in list(watch.items()):read(p,v)
import collections,re
q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);directory_watch={}
cp=put(O/"CONTROLLER.py",q["program"].encode());qp=put(O/"REQUEST.json",enc({k:v for k,v in q.items()if k!="program"}))
def audit(event,args):
 if event.startswith(("subprocess.","socket.","os.exec","os.spawn"))or event in("os.system","os.fork","os.forkpty"):raise AssertionError(("readonly-intake",event))
 if event=="open":
  p,m,f=args;w=isinstance(f,int)and bool(f&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND))or isinstance(m,str)and any(c in m for c in"wax+")
  if w:assert isinstance(p,(str,bytes,os.PathLike))and Path(os.fsdecode(p)).absolute().is_relative_to(O)
sys.addaudithook(audit)
RR="tools/current_runtime/source/runtime.hepta";MR="tools/current_runtime/source/manifest.json";PRE="tools/current_runtime/source/";BR="tools/current_runtime/build.py"
def j(e):return json.loads(read(e["path"],e))
try:
 src=read(q["utility"]["path"],q["utility"]).decode();astsrc=ast.parse(src)
 names={"members","own","calls","source_bytes","checkmem","unit_callers","unit_records","count_caps"}
 fns={n.name:ast.get_source_segment(src,n)+"\n"for n in astsrc.body if isinstance(n,ast.FunctionDef)and n.name in names}
 assert set(fns)==names
 for text in fns.values():exec(compile(text,"frozen-readonly-utilities","exec"),globals())
 P=j(q["base_plan"]);PR=j(q["base_report"]);VP=j(P["frozen_V8_plan"])
 frame=read(VP["original_framing_functions"]["path"],VP["original_framing_functions"]);ft=ast.parse(frame)
 assert all(isinstance(n,ast.FunctionDef)for n in ft.body)and {n.name for n in ft.body}=={"frame","render","source_frames","mapped_forward","mapped_inverse"}
 exec(compile(frame,"frozen-whole-framing","exec"),globals())
 CS,common,clients=source_bytes(P["actual_common4392"]);assert pin(common[BR])==q["builder"]
 M=types.ModuleType("frozen_parser");M.__file__=str(Path(CS["candidate"])/BR);exec(compile(common[BR],M.__file__,"exec"),M.__dict__)
 base,bc,defs=mapped_forward(M,common,clients,P["whole_actual_common_to_final_inverse"],RR,PRE)
 assert bc==clients and {r:pin(b)for r,b in base.items()}==P["final82"]and {r:pin(b)for r,b in bc.items()}==P["clients14"]
 back,backc,backdefs=mapped_inverse(M,base,bc,P["whole_actual_common_to_final_inverse"],RR,PRE);assert back==common and backc==clients
 BP,BU,BS,BO=checkmem(M,base,"fixed4396-readonly");assert BP["functions"]==4396 and calls(M,BU)==24165 and defs==BP["definitions"]
 assert M.LIMITS==q["limits"]and len(M.LIMITS)==14
 units=unit_records(BU);selected={};callers={};guards={};support={};providers={}
 for owner,(entry,raw,parsed)in units.items():
  if owner in M.SUPPORT:assert pin(raw)["sha256"]==M.SUPPORT[owner]
  for target in parsed["exports"]:
   assert target not in providers
   providers[target]=(owner,parsed["definitions"][target],parsed["signatures"][target])
 assert all(providers[n][0]==BO[n]and providers[n][1]==b and providers[n][2]==BP["signatures"][n]for n,b in BP["definitions"].items())
 template=q["template"];oldc=read(template["controller"]["path"],template["controller"]).decode();oldq=read(template["request"]["path"],template["request"])
 revised=oldc
 for a,b in template["exact_controller_edits"]:assert revised.count(a)==1;revised=revised.replace(a,b,1)
 assert revised==q["program"]
 for a,b in reversed(template["exact_controller_edits"]):assert revised.count(b)==1;revised=revised.replace(b,a,1)
 assert revised==oldc
 history=put(O/"INTAKE_TEMPLATE_COMPLETE_INVERSE.json",enc(dict(template=template,whole_controller_before=oldc,whole_controller_after=q["program"],whole_request_before=oldq.decode(),whole_request_after=enc({k:v for k,v in q.items()if k!="program"}).decode(),all_HIA_unchanged=True)))
 for n in q["selected"]:
  b=BP["definitions"][n];assert pin(b)==q["expected"][n]and BO[n]==q["expected_owners"][n]
  direct_f32_guard=b'"function":"valid_f32"'in b
  f=put(O/"functions"/"selected"/(n+".hepta"),b)
  cr=unit_callers(M,BU,n)
  for key,r in cr.items():
   owner,fn=key.split("::",1);bd=units[owner][2]["definitions"][fn]
   assert pin(bd)==r["whole"]
   if key not in callers:callers[key]=dict(r,file=put(O/"functions"/"callers"/(owner+"--"+fn+".hepta"),bd),owner=owner,name=fn,whole_body=bd.decode(),not_changed_or_executed=True)
  actual=M.parse_source(common[RR])["definitions"][n];ctx=P["whole_actual_common_to_final_inverse"]["changed_functions"].get(n)
  if actual==b:assert ctx is None
  else:assert ctx["whole_before"].encode()==actual and ctx["whole_after"].encode()==b
  opaque={}
  for target in sorted(set(x.decode()for x in M.CALL.findall(b))):
   ownunit=units[BO[n]][2]
   assert target in ownunit["signatures"],(n,target,"undeclared in actual caller unit")
   if target in ownunit["definitions"]:
    provider_owner=BO[n];body=ownunit["definitions"][target];abi=ownunit["signatures"][target];resolution="same_unit_definition"
   else:
    assert target in ownunit["imports"]and target in providers,(n,target,"missing exact imported export")
    provider_owner,body,abi=providers[target];resolution="exact_imported_export"
    assert provider_owner!=BO[n]and abi==ownunit["imports"][target]
   assert abi==ownunit["signatures"][target]
   if target in BP["definitions"]:
    assert provider_owner==BO[target]and body==BP["definitions"][target]and abi==BP["signatures"][target]
   else:
    assert provider_owner in M.SUPPORT,(n,target,provider_owner,"not fixed support export")
    key=provider_owner+"::"+target
    if key not in support:support[key]=dict(file=put(O/"functions"/"support"/(provider_owner+"--"+target+".hepta"),body),whole_body=body.decode(),provider_unit=pin(units[provider_owner][1]),owner=provider_owner,ABI=repr(abi),not_changed_or_executed=True)
   opaque[target]=dict(owner=provider_owner,ABI=repr(abi),pin=pin(body),resolution=resolution,aggregate_definition=target in BP["definitions"],opaque_not_expanded=True)
  selected[n]=dict(file=f,whole_body=b.decode(),owner=BO[n],ABI=repr(BP["signatures"][n]),actual_callers=cr,opaque_callees=opaque,existing_context=ctx,direct_valid_f32_call_present=direct_f32_guard,scope_still_unproven=True)
 for n in q["guard_names"]:
  b=BP["definitions"][n];guards[n]=dict(file=put(O/"functions"/"guards"/(n+".hepta"),b),owner=BO[n],ABI=repr(BP["signatures"][n]),whole_body=b.decode())
 scope=put(O/"WHOLE_CURRENT_FUNCTIONS_CALLERS_AND_GUARDS.json",enc(dict(selected=selected,callers=callers,guards=guards,exact_support_exports=support)))
 boundary=put(O/"COMPLETE82_CLIENT14_PARENT_ROUNDTRIP.json",enc(dict(actual_common=P["actual_common4392"],frozen4396=q["base_plan"],
  original82={r:pin(b)for r,b in common.items()},frozen82={r:pin(b)for r,b in base.items()},client14={r:pin(b)for r,b in clients.items()},
  original_complete_map=P["whole_actual_common_to_final_inverse"],whole_forward_and_inverse_replayed=True,source_summary=BS,unit_caps=count_caps(BU),no_source_admission_or_cold=True)))
 for root,rows in list(directory_watch.items()):members(root,{r for r,v in rows.items()if stat.S_ISREG(int(v["st_mode"]))})
 finish_watch();ap=put(O/"ALL_INPUTS.json",enc(watch))
 report=dict(status="READONLY_CURRENT_BATCHNORM_LAYERNORM_AFFINE_TAIL_INTAKE",controller=cp,request=qp,base_report=q["base_report"],base_plan=q["base_plan"],
  scope=scope,whole_source_boundary=boundary,repair_history=history,selected={n:{k:v for k,v in r.items()if k in("file","owner","ABI","actual_callers")}for n,r in selected.items()},
  all_inputs=ap,source_files=82,clients=14,functions=4396,external_calls=24165,
  no_candidate_no_transform_no_new_helper=True,no_source_cold_native_Torch=True,no_scope_or_gain_claim=True)
 rp=put(O/"REPORT.json",enc(report));print(json.dumps(dict(report=rp,scope=scope,source_boundary=boundary,selected=report["selected"]),sort_keys=True),flush=True)
except Exception as e:
 fp=put(O/"FAILURE.json",enc(dict(status="FAIL_READONLY_BATCHNORM_LAYERNORM_INTAKE",error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc(),no_source_cold_native_Torch=True)))
 put(O/"FAILURE_INPUTS.json",enc(watch));print(json.dumps(dict(failure=fp),sort_keys=True),file=sys.stderr,flush=True);raise
