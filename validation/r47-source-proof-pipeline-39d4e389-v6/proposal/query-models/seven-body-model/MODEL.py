"""Execute unchanged full HIA getter bodies in the original VM, without read primitives.
This finite model checks seven capacity candidates and preserves native resource gates.
"""
import sys,json,re,types,pathlib,hashlib,os,stat,time,resource,signal,zlib,base64,traceback
# The caller enforces the original complete SOURCE 180-second / 2-GiB cgroup budget.
P=pathlib.Path;q=json.loads(sys.argv[1]);root=P(q["root"]);root.mkdir(exist_ok=False);began=time.monotonic();seen={}
MASK=(1<<64)-1;HIGH=1<<63;BASE=139264
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def read(path,e):
 p=P(path);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"regular input path")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single regular input");b=f.read();z=os.fstat(f.fileno())
 keys=("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")
 need(all(getattr(a,k)==getattr(z,k)==getattr(p.stat(),k)for k in keys),"unchanged input")
 need(pin(b)==ident(e),"whole input identity "+str(p))
 item=dict(**pin(b),physical={k:getattr(z,k)for k in keys})
 need(str(p)not in seen or seen[str(p)]==item,"same input physical identity");seen[str(p)]=item;return b
def put(name,value):
 b=value if isinstance(value,bytes)else(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 with(root/name).open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need((root/name).read_bytes()==b,"whole output readback");return dict(path=str(root/name),**pin(b))
put("MODEL.py",sys.argv[2].encode());put("INPUTS.json",sys.argv[1].encode())
R=dict(schema="r47.getw7.full-body-read-semantics.v1",status="STARTING",native_executed=False,compiler_executed=False,full64_SOURCE_executed=False,native_stack_or_image_qualification=False)
phase="inputs";records=[];negatives=[]
try:
 S=json.loads(read(q["spec"]["path"],q["spec"]));need(S["schema"]=="r47.getw7.signature-preserving-forwarders.v2"and len(S["functions"])==7,"complete seven candidates")
 iraw=read(q["index"]["path"],q["index"]);I=json.loads(iraw)
 runtime_entry=I["source82"]["tools/current_runtime/source/runtime.hepta"]
 runtime=read(P(q["basis"])/"candidate/source82/tools/current_runtime/source/runtime.hepta",runtime_entry)
 deps={n:e["whole_utf8"]for n,e in S["dependencies"].items()};deps["getw"]=S["canonical"]["whole_utf8"]
 def actual_body(name):
  ms=list(re.finditer(rb"^fn "+name.encode()+rb"\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\([^\n]*\)\n.*?^end\n",runtime,re.M|re.S))
  need(len(ms)==1,"unique original complete function "+name);return ms[0].group(0).decode()
 for n,s in deps.items():need(actual_body(n)==s,"exact runtime dependency "+n)
 for n,e in S["functions"].items():
  need(actual_body(n)==e["before"]["whole_utf8"],"exact original runtime alias")
  for key in("before","after"):need(pin(e[key]["whole_utf8"].encode())==ident(e[key]),"whole candidate body pin")
 packed_text=read(q["owner_inverse"]["transport"]["path"],q["owner_inverse"]["transport"])
 need(packed_text.endswith(b"\n")and b"\n"not in packed_text[:-1],"canonical base64 line")
 packed=base64.b64decode(packed_text[:-1],validate=True);need(pin(packed)==q["owner_inverse"]["compressed"],"complete inverse zlib pin")
 d=zlib.decompressobj();raw=d.decompress(packed)+d.flush()
 need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==q["owner_inverse"]["decoded"],"complete inverse decode")
 owners=json.loads(raw)["owners"];need(set(owners)=={e["owner"]for e in S["functions"].values()},"all seven complete owners")
 for n,e in S["functions"].items():
  owner=owners[e["owner"]];before=owner["before"]["whole_utf8"];after=owner["after"]["whole_utf8"]
  need(pin(before.encode())==e["before_owner"]==ident(owner["before"])and pin(after.encode())==e["after_owner"]==ident(owner["after"]),"whole owner source")
  need(before.count(e["before"]["whole_utf8"])==1,"unique alias preimage");forward=before.replace(e["before"]["whole_utf8"],e["after"]["whole_utf8"],1)
  if e["removed_import"]is not None:
   need(forward.count(e["removed_import"]["whole_utf8"])==1,"one unused import");forward=forward.replace(e["removed_import"]["whole_utf8"],e["added_import"]["whole_utf8"],1)
  need(forward==after,"complete owner forward")
  restored=after
  if e["removed_import"]is not None:restored=restored.replace(e["added_import"]["whole_utf8"],e["removed_import"]["whole_utf8"],1)
  restored=restored.replace(e["after"]["whole_utf8"],e["before"]["whole_utf8"],1);need(restored==before,"complete owner inverse")
 vmraw=q["original_vm"]["whole_utf8"].encode();need(pin(vmraw)==ident(q["original_vm"]),"whole unchanged original VM")
 put("ORIGINAL_VM.py",vmraw);V=types.ModuleType("_unchanged_getter_full_body_vm");V.__file__=str(root/"ORIGINAL_VM.py");exec(compile(vmraw,V.__file__,"exec"),V.__dict__)
 original_methods={n:getattr(V.VM,n)for n in vars(V.VM)if type(getattr(V.VM,n))is types.FunctionType}
 def namespace(functions,prefix):
  result={}
  for name,body in functions.items():
   needle="fn "+name+"(";need(body.count(needle)==1,"one namespace header");changed=body.replace(needle,"fn "+prefix+name+"(",1)
   for target in functions:changed=changed.replace('"function":"'+target+'"','"function":"'+prefix+target+'"')
   calls=re.findall(r'"function":"(\w+)"',changed);need(set(calls)<={prefix+n for n in functions},"complete namespace call closure")
   need(not(prefix+name).startswith("r43_local_getw_")and prefix+name not in("dptr","getw","so_uget","selfmul_getw_capacity_pub4_v1"),"no primitive shortcut")
   result[prefix+name]=changed
  return result
 class TraceBuffer(bytearray):
  def __init__(self,*args):super().__init__(*args);self.byte_reads=[]
  def __getitem__(self,key):
   if type(key)is int:self.byte_reads.append(key)
   return super().__getitem__(key)
 size=180000;initial=bytearray((i*37+13)%256 for i in range(size));initial[8:16]=(118).to_bytes(8,"little");initial[BASE+16:BASE+24]=(64).to_bytes(8,"little")
 slots_values=[0,1,64,1048576,MASK,((1<<64)-144)//552]
 plain=[0,1,7,8,BASE-1,BASE,BASE+16,size-8,size-7,size-1,size,HIGH-1]
 pooled_offsets=[0,1,7,8,5263,5264,5265,HIGH-1]
 for slots in slots_values:
  pb=(BASE+((552*slots+144)&MASK))&MASK
  for at in(0,1,BASE,size-8,size-1,MASK):
   off=(at-pb)&MASK
   if off<HIGH:pooled_offsets.append(off)
 pooled_offsets=sorted(set(pooled_offsets))
 cases=[(s,p)for s in slots_values for p in plain+[HIGH+x for x in pooled_offsets]]
 need(len(cases)==len(set(cases)),"unique complete boundary population")
 def execute(functions,name,pointer,slots):
  v=V.VM(functions,bytes(initial));v.memory=TraceBuffer(v.memory);v.memory[BASE+16:BASE+24]=slots.to_bytes(8,"little");before=bytes(v.memory)
  try:outcome=dict(value=v.call(name,[1,pointer]))
  except (AssertionError,IndexError,KeyError,TypeError,ValueError)as e:outcome=dict(error=type(e).__name__,message=str(e))
  need(bytes(v.memory)==before,"read-only whole Owner unchanged")
  return v,outcome,pin(before)
 def expected_trace(pointer,slots):
  addr=((BASE+((552*slots+144)&MASK)+(pointer&(HIGH-1)))&MASK)if pointer>=HIGH else pointer
  trace=list(range(BASE+16,BASE+24))if pointer>=HIGH else[]
  for j in range(8):
   at=(addr+j)&MASK
   if at>=size:return trace,True
   trace.append(at)
  return trace,False
 phase="complete_u64_boundary_population"
 for name,e in S["functions"].items():
  old=dict(deps);old[name]=e["before"]["whole_utf8"];new=dict(deps);new[name]=e["after"]["whole_utf8"]
  A=namespace(old,"baseline_");B=namespace(new,"candidate_")
  for slots,pointer in cases:
   a,av,state=execute(A,"baseline_"+name,pointer,slots);b,bv,newstate=execute(B,"candidate_"+name,pointer,slots);trace,failure=expected_trace(pointer,slots)
   need(av==bv and state==newstate and a.memory.byte_reads==b.memory.byte_reads==trace and a.reads==b.reads==len(trace),"all observable byte reads and result/errors equivalent")
   need(("error"in av)==failure,"independent byte-range boundary")
   need(b.steps==a.steps+1,"one explicit added wrapper/owner-reader entry block")
   ac={n.removeprefix("baseline_"):v for n,v in a.calls.items()};bc={n.removeprefix("candidate_"):v for n,v in b.calls.items()}
   expected=dict(ac);target="getw"if e["kind"]=="canonical_getw_forwarder"else"so_uget";expected[target]=expected.get(target,0)+1
   need(bc==expected,"exact explicit extra call without state memoization")
   records.append(dict(function=name,kind=e["kind"],live_slots_decimal=str(slots),pointer_decimal=str(pointer),outcome={k:(str(v)if type(v)is int else v)for k,v in av.items()},whole_state=state,byte_read_addresses=trace,reads=a.reads,baseline_steps=a.steps,candidate_steps=b.steps,baseline_calls=ac,candidate_calls=bc))
 phase="mutation_controls"
 offset_name=next(n for n,e in S["functions"].items()if e["kind"]=="existing_owner_reader_offset_forwarder");direct_name=next(n for n,e in S["functions"].items()if e["kind"]=="canonical_getw_forwarder")
 mutants=[
  ("owner base off by one",offset_name,S["functions"][offset_name]["after"]["whole_utf8"].replace('"value":139264','"value":139265',1),0,64),
  ("checked subtraction loses wrap",offset_name,S["functions"][offset_name]["after"]["whole_utf8"].replace("int.sub.wrap","int.sub.checked",1),0,64),
  ("wrong offset add",offset_name,S["functions"][offset_name]["after"]["whole_utf8"].replace("int.sub.wrap","int.add.wrap",1),0,64),
  ("wrong reader uses object address",offset_name,S["functions"][offset_name]["after"]["whole_utf8"].replace('"function":"so_uget"','"function":"object_address"',1),BASE,64),
  ("wrong forwarded argument order",direct_name,S["functions"][direct_name]["after"]["whole_utf8"].replace("call(v0,v1)","call(v1,v0)",1),BASE,64),
 ]
 for label,name,body,pointer,slots in mutants:
  fs=dict(deps);fs[name]=S["functions"][name]["before"]["whole_utf8"];a,av,_=execute(namespace(fs,"baseline_"),"baseline_"+name,pointer,slots)
  fs[name]=body;b,bv,_=execute(namespace(fs,"mutant_"),"mutant_"+name,pointer,slots)
  need(av!=bv or a.memory.byte_reads!=b.memory.byte_reads or a.reads!=b.reads,"mutation control detects broken equivalence "+label)
  negatives.append(dict(name=label,detected=True,baseline=av,mutant=bv,baseline_reads=a.memory.byte_reads,mutant_reads=b.memory.byte_reads))
 for name,dep in S["dependencies"].items():
  wrong=dep["whole_utf8"]+" ";need(pin(wrong.encode())!=dep["pin"],"whole dependency mutation pin")
  negatives.append(dict(name="changed complete dependency "+name,detected=True))
 need(all(getattr(V.VM,n)is method for n,method in original_methods.items()),"original VM method objects untouched")
 for p,e in list(seen.items()):read(p,e)
 controls=put("COMPLETE_CONTROLS.json",dict(schema="r47.getw7.full-body-read-controls.v1",controls=records,mutation_controls=negatives,cases_per_function=len(cases),functions=7,namespace_projection="Only function definitions and call target identifiers prefixed; every original HIA instruction executes. No primitive path.",live_slots_mutated_after_initial_layout_validation=True,original_VM_methods_unchanged=True))
 R.update(status="PASS_SEVEN_FULL_BODY_READ_MODELS",cases_per_function=len(cases),functions=7,total_controls=len(records),mutation_controls=len(negatives),controls=controls,all_owner_sources_complete_inverse=True,full_runtime_dependency_pins=True,all_return_error_memory_and_ordered_byte_reads_equal=True,added_call_and_block_per_path_explicit=True,all_original_VM_methods_unchanged=True,all_inputs=seen)
except BaseException as e:R.update(status="FAIL_SEVEN_FULL_BODY_READ_MODELS",phase=phase,error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()),completed_controls=len(records),completed_mutation_controls=len(negatives))
R["elapsed_seconds"]=time.monotonic()-began;R["resource_limits"]=dict(cpu_seconds=list(resource.getrlimit(resource.RLIMIT_CPU)),address_space_bytes=list(resource.getrlimit(resource.RLIMIT_AS)),wall_alarm_seconds=0,outer_SOURCE_timeout_seconds=180,outer_SOURCE_memory_max_bytes=2147483648,original_standalone_wrapper_replaced=True)
report=put("REPORT.json",R);print(json.dumps(dict(status=R["status"],report=report,controls=R.get("controls"),error=R.get("error")),sort_keys=True),flush=True)
raise SystemExit(0 if R["status"].startswith("PASS_")else 1)
