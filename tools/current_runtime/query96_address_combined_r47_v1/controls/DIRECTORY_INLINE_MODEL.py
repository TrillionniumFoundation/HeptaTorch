"""Execute complete namespaced original HIA directory/canonical/address-inlined bodies."""
import copy,hashlib,re,types
MASK=(1<<64)-1
HIGH=1<<63
BASE=139264
VM_PIN=dict(bytes=16098,sha256="cb9740d5d275e52399b8c7a82809b6069138617bfca3acf2ab336f02f04fccf3")
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def verify(S,U,vm_raw):
 need(pin(vm_raw)==VM_PIN,"unchanged original whole VM")
 V=types.ModuleType("_directory_original_vm");exec(compile(vm_raw,"SOURCE_MODEL.original.py","exec"),V.__dict__)
 methods={n:getattr(V.VM,n)for n in vars(V.VM)if type(getattr(V.VM,n))is types.FunctionType};primitives=copy.deepcopy(V.PRIMITIVES)
 deps={n:e["whole_utf8"]for n,e in U["dependencies"].items()};deps["getw"]=U["canonical"]["whole_utf8"];deps["dptr"]=S["directory_function"]["whole_utf8"]
 deps[S["reader_name"]]=U["functions"][S["reader_name"]]["after"]["whole_utf8"]
 prefix='fn directory_cut(life_owner_scan_l_s:mutbuf,life_owner_scan_l_i:u64) -> (u64) effects(read,write,trap) entry(b0)\nblock b0(life_owner_scan_l_s:mutbuf,life_owner_scan_l_i:u64)\n'
 suffix='  ret(life_owner_scan_x46)\nend\n'
 old_cut=prefix+S["exact_edits"][0]["before_utf8"]+suffix;new_cut=prefix+S["exact_edits"][0]["after_utf8"]+suffix
 def namespace(cut,prefix):
  source=dict(deps);source["directory_cut"]=cut;answer={};projection={}
  for name,body in source.items():
   changed=body.replace("fn "+name+"(","fn "+prefix+name+"(",1)
   for target in source:changed=changed.replace('"function":"'+target+'"','"function":"'+prefix+target+'"')
   need(set(re.findall(r'"function":"(\w+)"',changed))<={prefix+n for n in source},"complete call closure")
   need(prefix+name not in V.PRIMITIVES and not(prefix+name).startswith("r43_local_getw_"),"no abstracted HIA calls")
   back=changed.replace("fn "+prefix+name+"(","fn "+name+"(",1)
   for target in source:back=back.replace('"function":"'+prefix+target+'"','"function":"'+target+'"')
   need(back==body,"whole namespace inverse")
   answer[prefix+name]=changed;projection[name]=dict(before=dict(whole_utf8=body,**pin(body.encode())),after=dict(whole_utf8=changed,**pin(changed.encode())),whole_inverse=True)
  return answer,projection
 A,pa=namespace(old_cut,"baseline_");B,pb=namespace(new_cut,"candidate_")
 class Trace(bytearray):
  def __init__(self,*a):super().__init__(*a);self.read_addresses=[]
  def __getitem__(self,k):
   if type(k)is int:self.read_addresses.append(k)
   return super().__getitem__(k)
 size=180000;initial=bytearray((37*i+13)%256 for i in range(size));initial[8:16]=(118).to_bytes(8,"little");initial[BASE+16:BASE+24]=(64).to_bytes(8,"little");initial=bytes(initial)
 last_page=(size-4096-8)//8
 indices=sorted(set([0,1,7,8,127,128,254,255,256,257,511,512,65535,65536,262143,262144,HIGH-1,HIGH,HIGH+1,MASK-255,MASK-1,MASK]+[(p<<8)+low for p in(last_page-1,last_page,last_page+1,last_page+2)for low in(0,1,127,255)]))
 values=(0,1,4096,HIGH-1,HIGH,MASK-171360,MASK-671,MASK)
 cases=[(i,value,None)for i in indices for value in values]
 cases += [(i,MASK,4096+8*(i>>8)+j)for i in(0,255,256,(last_page<<8)+255)for j in range(8)]
 cases += [(0,0,0),(MASK,MASK,0)]
 need(len(cases)==len(set(cases)),"all finite boundary cases unique")
 def execute(functions,target,index,value,limit):
  v=V.VM(functions,initial);v.memory=Trace(v.memory);at=4096+8*(index>>8)
  if at+8<=size:v.memory[at:at+8]=value.to_bytes(8,"little")
  if limit is not None:
   need(0<=limit<=size,"explicit bounded truncation");del v.memory[limit:]
  before=bytes(v.memory)
  try:outcome=dict(value=v.call(target,[1,index]))
  except (AssertionError,IndexError,KeyError,TypeError,ValueError)as e:outcome=dict(error=type(e).__name__,message=str(e))
  need(bytes(v.memory)==before,"full memory remains read-only")
  return v,outcome,pin(before)
 records=[]
 for index,value,limit in cases:
  a,av,state=execute(A,"baseline_directory_cut",index,value,limit);b,bv,newstate=execute(B,"candidate_directory_cut",index,value,limit)
  at=4096+8*(index>>8);length=size if limit is None else limit;trace=[]
  for j in range(8):
   if at+j>=length:break
   trace.append(at+j)
  failure=len(trace)!=8
  need(av==bv and state==newstate,"whole HIA value/error and memory")
  need(a.memory.read_addresses==b.memory.read_addresses==trace and a.reads==b.reads==len(trace),"all physical byte reads and exact trap prefix")
  need(("error"in av)==failure,"independent complete range oracle")
  if not failure:need(av["value"]==((value+672*(index&255))&MASK),"independent u64 descriptor formula")
  need(at < HIGH,"all u64 directory addresses take the plain reader branch")
  removed=20 if not failure else 2*len(trace)+4
  need(a.steps-b.steps==removed,"original canonical reader blocks and inline dptr delta")
  ac={n.removeprefix("baseline_"):c for n,c in a.calls.items()};bc={n.removeprefix("candidate_"):c for n,c in b.calls.items()}
  expected=dict(ac);need(expected.pop("dptr")==1 and expected.pop("getw")==1,"one full original dptr and read")
  need(expected.pop("object_address")==1,"one complete plain address helper inlined")
  expected[S["reader_name"]]=1;need(bc==expected,"remaining complete dynamic call closure")
  records.append(dict(index_decimal=str(index),directory_word_decimal=str(value),memory_limit=limit,directory_address_decimal=str(at),outcome={k:str(v)if type(v)is int else v for k,v in av.items()},whole_state=state,read_addresses=trace,reads=a.reads,before_steps=a.steps,after_steps=b.steps,removed_blocks=removed,before_calls=ac,after_calls=bc))
 original=new_cut
 mutations=[("wrong page base",original.replace('{"value":4096}','{"value":4104}',1)),("wrong page shift",original.replace('{"value":8}','{"value":7}',1)),("wrong row mask",original.replace('{"value":255}','{"value":127}',1)),("wrong row stride",original.replace('{"value":672}','{"value":664}',1)),("wrong directory pointer",original.replace("call(life_owner_scan_l_s,query96_dptr_v6)","call(life_owner_scan_l_s,life_owner_scan_l_i)",1)),("missing displacement",original.replace("int.add.wrap(query96_dptr_v7,query96_dptr_v11)","int.add.wrap(query96_dptr_v7,query96_dptr_v2)",1))]
 negative=[]
 for name,cut in mutations:
  need(cut!=original,"explicit mutant differs");M,mp=namespace(cut,"mutant_");detected=None
  for index in(1,255,256,511):
   a,av,_=execute(A,"baseline_directory_cut",index,MASK,None);b,bv,_=execute(M,"mutant_directory_cut",index,MASK,None)
   if av!=bv or a.memory.read_addresses!=b.memory.read_addresses:
    detected=dict(index=index,baseline=av,mutant=bv,baseline_reads=a.memory.read_addresses,mutant_reads=b.memory.read_addresses);break
  need(detected is not None,"dynamic mutant detected "+name);negative.append(dict(name=name,detected=detected,whole_body=cut))
 need(all(getattr(V.VM,n)is f for n,f in methods.items())and V.PRIMITIVES==primitives,"whole original VM and primitives unchanged")
 return dict(schema="r47.query96.directory-inline-full-HIA-boundaries.v1",status="PASS_COMPLETE_DIRECTORY_HIA_COMPONENT_ONLY",original_VM=VM_PIN,cases=len(records),successful=sum("value"in r["outcome"]for r in records),trapping=sum("error"in r["outcome"]for r in records),controls=records,negative_controls=negative,namespace_projections=dict(before=pa,after=pb),actual_original_dptr_and_read_bodies_executed=True,all_full_memory_values_errors_and_byte_traces_equal=True,original_VM_methods_and_primitive_whitelist_unchanged=True,initial_layout_validation_precedes_explicit_directory_or_length_mutation=True,finite_component_scope=True,full_query_owner_lifecycle_executed=False,full_SOURCE_qualification=None,native_qualification=None)
