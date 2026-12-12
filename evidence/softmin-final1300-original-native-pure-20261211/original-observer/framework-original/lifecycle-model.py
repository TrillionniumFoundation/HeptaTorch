#!/usr/bin/env python3
"""Full HIA entry model for explicit Softmin mode and same-edge seed references.
No native, compiler, Torch, OS allocation pressure or host transaction rollback
is claimed. Refusal trials preserve their entire raw mutated Owner separately.
"""
import ast,copy,hashlib,importlib.util,json,struct,sys,time,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
O=B/"softmin-autograd-protocol-complete-lifecycle-model-v2"
ENGINE=B/"continuation-inputs/model-rrelu-saved-order-entry-v4.py"
ENGINE_SHA="9d28371731ef4310ef5c43fe2e86d7da043abbc2ffa19e18555f37bb61a80894"
P=B/"common1217-composition-draft-v1/aggregate.hepta"
PSHA="00c1e41e006c12cd4807a5513a0a2e50f0e5030bcf22a095f4ca736c2c11b084"
C=B/"softmin-autograd-protocol-draft-v2/aggregate.hepta"
CSHA="ca97b9fc21a28a2e6cf8bd3fe6b53c92f68ba79c5f23ba667bb29f3b6a8137ea"
def sha(v):return hashlib.sha256(v).hexdigest()
def need(v,m):
 if not v:raise AssertionError(m)
def save(p,v):
 with p.open("x") as f:json.dump(v,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def packet(words,payload=b""):
 need(1<=len(words)<=8,"one full bounded record")
 return b"HTORCH03"+struct.pack("<3Q",1,96+len(payload),0)+struct.pack("<8Q",*words,*([0]*(8-len(words))))+payload
def factory(shape,words,requires=0):
 need(len(shape)<=4,"rank four bound")
 return packet((1,len(shape),requires,*shape,*([0]*(4-len(shape))),96),struct.pack("<"+"I"*len(words),*words))
def view(handle,shape,strides,offset):
 cfg=struct.pack("<10Q",len(shape),*shape,*([0]*(4-len(shape))),*strides,*([0]*(4-len(strides))),offset)
 return packet((111,handle,96,80),cfg)
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"pure isolated model")
 O.mkdir(exist_ok=False);stage="engine";started=time.monotonic();active=None;done=[]
 try:
  raw=ENGINE.read_bytes();need(sha(raw)==ENGINE_SHA,"complete original full-entry engine identity")
  spec=importlib.util.spec_from_file_location("softmin_exact_original_entry_engine",ENGINE);m=importlib.util.module_from_spec(spec)
  exec(compile(raw,str(ENGINE),"exec",dont_inherit=True,optimize=0),m.__dict__)
  original=next(x for x in ast.parse(raw).body if isinstance(x,ast.FunctionDef) and x.name=="make_engine")
  changed=copy.deepcopy(original)
  need([x.arg for x in changed.args.args]==["raw","before","request","O"],"exact engine signature")
  changed.args.args.append(ast.arg(arg="expected_functions"))
  sites=[x for x in ast.walk(changed) if isinstance(x,ast.Compare) and ast.unparse(x)=="len(bodies) == 1177"]
  need(len(sites)==1,"single complete-count admission site")
  sites[0].comparators[0]=ast.Name(id="expected_functions",ctx=ast.Load())
  inverse=copy.deepcopy(changed);inverse.args.args.pop()
  back=[x for x in ast.walk(inverse) if isinstance(x,ast.Compare) and ast.unparse(x)=="len(bodies) == expected_functions"]
  need(len(back)==1,"single inverse count admission")
  back[0].comparators[0]=ast.Constant(value=1177)
  need(ast.dump(inverse,include_attributes=False)==ast.dump(original,include_attributes=False),"complete original make_engine AST restored")
  exec(compile(ast.fix_missing_locations(ast.Module(body=[changed],type_ignores=[])),str(O/"derived-make-engine.py"),"exec"),m.__dict__)
  derived=ast.unparse(ast.fix_missing_locations(changed))+"\n"
  (O/"engine-original.py").write_bytes(raw);(O/"derived-make-engine.py").write_text(derived)
  save(O/"engine-derivation.json",dict(original_sha256=ENGINE_SHA,original_function=ast.unparse(original),derived_function=derived,
   complete_original_function_AST_inverse=True,only_change="mandatory explicit exact expected_functions count",counts={"parent":1217,"candidate":1233},
   diagnostic_budget_1000000_unchanged=True,all_byte_boundaries_and_actual_HIA_dispatch_unchanged=True))

  candidate=m.read(C,CSHA)
  original=m.transcript();before=m.owner(original[17][0],"before");template=original[17][1]
  reference=json.loads(m.read(B/"softmin-native-draft-v1/targeted-return-reference-execution-v1/observations.json","99f3064ed6a95c6e99b33b9b59bfaacfff14072a207ffac3bf7a9baafd5af76d"))
  lifecycle=json.loads(m.read(B/"softmin-native-draft-v1/reference-execution-v1/lifecycle-observations.json","f272a2362e45019e76fec538c9305ee697378074483a1e38aac8320e492f36c5"))
  need(len(reference)==40 and len(lifecycle)==110,"complete original reference denominators")
  # BEGIN EXPLICIT WIRE OBSERVER CORRECTION
  old_path=B/"continuation-inputs/model-softmin-autograd-protocol-complete150-v1.py"
  old_model=m.read(old_path,"79292cbc69635c32c9def13b6266a492b296fdfd2d06ea8d197fe4737a692694")
  current=Path(__file__).read_text()
  begin=current.index("\n  # BEGIN EXPLICIT WIRE OBSERVER CORRECTION")+1
  end=current.index("\n  # END EXPLICIT WIRE OBSERVER CORRECTION")+len("\n  # END EXPLICIT WIRE OBSERVER CORRECTION")+1
  inverse=current[:begin]+current[end:]
  inverse=inverse.replace('O=B/"softmin-autograd-protocol-complete-lifecycle-model-v2"','O=B/"softmin-autograd-protocol-complete-lifecycle-model-v1"')
  inverse=inverse.replace('return self.frame(label,(57,y,seed,int(retain)),expected)','return self.frame(label,(58,y,seed,int(retain)),expected)')
  need(inverse.encode()==old_model,"entire old failed observer restored; no case, capture or numerical predicate edits")
  actual_response=m.read(B/"softmin-autograd-protocol-complete-lifecycle-model-v1/alias-03-contiguous-release-original/0019-first-alias-after-shared-consumption.response.bin","4d5f0ae46d037b5b8917bfe703f04541e91418191d482574e4797948daed460c")
  need(len(actual_response)==96 and m.status(actual_response)==0 and m.value(actual_response)==10 and struct.unpack("<4Q",actual_response[64:])==(10,0,0,20),"original partial58 correctly refused SavedFreed in value and payload")
  for name,pin in (("backward_command","1bc1514c6f27d4f26573bd439be8f668fb034a593f6d8e6f03923d7640e74738"),("view_previous_backward_command","46dc8a03627fde958147091ea917c77e2143b730fbb7785f94cc3f4906a37626"),("backward_execute","45172329db00132bc2722a14e9776bdd86e8de8ce69c89c4fa6506b45fb41787"),("dtype_original_object_command","e5411d52e33affceab21facbeecab40504e2b0fee8b5856573eb8d15d34cbc0e")):
   body=m.read(B/"softmin-protocol-reference-field-closure-v4/bodies"/(name+".hepta"),pin)
   need(candidate.count(body)==1,"complete actual ordinary backward wire and source identity "+name)
  (O/"failed-observer-origin.py").write_bytes(old_model)
  (O/"original-partial58-saved-freed-response.bin").write_bytes(actual_response)
  save(O/"observer-correction.json",dict(status="EXPLICIT_WIRE_OBSERVER_CORRECTION_ONLY",old_model_sha256=sha(old_model),new_model_sha256=sha(current.encode()),whole_old_script_inverse=True,old_job="1a264c5cc80-10ced-894b",old_failure_class="observer read header status of partial58 and ignored correctly reported SavedFreed value10/payload",old_full_response_sha256=sha(actual_response),old_full_response_hex=actual_response.hex(),old_partial_status=0,old_partial_value=10,old_partial_payload=[10,0,0,20],new_wire57="backward_command(output,seed,retain_graph) -> backward_execute with ordinary refusal status",production_HIA_changed=False,complete40_and110_reference_and_all_capture_predicates_unchanged=True))
  # END EXPLICIT WIRE OBSERVER CORRECTION
  class Session:
   def __init__(self,label):
    self.d=O/label;self.d.mkdir();self.e=m.make_engine(candidate,before,template,self.d,1233);self.frames=[];self.handles=set();self.numeric=0;self.refusals=0;self.direct=[]
   def w(self,n,off):return self.e["run"]("getw",[1,self.e["run"]("dptr",[1,n],None)+off],None)
   def node(self,h):
    n=self.e["run"]("public_node",[1,h],None);need(n>0,"actual public Tensor");return n
   def frame(self,label,words,expected="success",payload=b""):
    nonlocal active,stage
    active=self.e;stage=self.d.name+"/"+label;req=packet(words,payload);pre=bytes(self.e["buffers"][1]);response=m.run_entry(self.e,req);trial=bytes(self.e["buffers"][1]);status=m.status(response)
    for suffix,data in (("request.bin",req),("response.bin",response),("before-owner.bin",pre),("trial-owner.bin",trial)):(self.d/("%04d-%s.%s"%(len(self.frames),label,suffix))).write_bytes(data)
    need((status==0)==(expected=="success"),"exact reference success/refusal phase "+stage+" status "+str(status))
    # This explicitly models only the host commit decision. The raw trial is
    # retained; no actual native or OS transaction rollback is claimed here.
    if status:self.e["buffers"][1]=bytearray(pre);self.refusals+=1
    self.frames.append(dict(label=label,status=status,request_sha256=sha(req),response_sha256=sha(response),before_owner_sha256=sha(pre),trial_owner_sha256=sha(trial),committed_model_owner_sha256=sha(self.e["buffers"][1]),host_commit_boundary_modeled_not_executed=True))
    return response
   def tensor(self,label,req,payload=b""):
    h=m.value(self.frame(label,req,payload=payload));need(h>0,"new actual Tensor handle");self.handles.add(h);return h
   def factory(self,label,shape,words,requires=0):
    req=factory(shape,words,requires);return self.tensor(label,struct.unpack("<8Q",req[32:96]),req[96:])
   def shaped(self,label,shape,strides,offset,words,requires=False):
    count=1
    for d in shape:count*=d
    span=max(1,offset+1+(sum((d-1)*s for d,s in zip(shape,strides))if count else 0))
    root=self.factory(label+"-base",[span],[words[i%len(words)]for i in range(span)])
    req=view(root,shape,strides,offset);v=self.tensor(label+"-view",struct.unpack("<8Q",req[32:96]),req[96:])
    x=self.tensor(label+"-detach",(19,v))
    if requires:self.frame(label+"-requires",(90,x,1))
    self.drop(label+"-drop-view",v);self.drop(label+"-drop-root",root);return x
   def drop(self,label,h):self.frame(label,(41,h));self.handles.discard(h)
   def cap(self,h):
    if h is None:return None
    n=self.node(h);rank=self.w(n,0);count=self.w(n,8);need(rank<=4,"capture rank bound")
    shape=[self.w(n,96+8*i)for i in range(rank)];strides=[self.w(n,128+8*i)for i in range(rank)];words=[]
    for flat in range(count):
     rest=flat;at=0
     for i in range(rank-1,-1,-1):at+=(rest%shape[i])*strides[i];rest//=shape[i]
     words.append(self.e["run"]("get4",[1,self.w(n,16)+4*at],None))
    need(self.w(n,576)==0,"observed F32 dtype")
    return dict(metadata=dict(shape=shape,strides=strides,offset=self.w(n,232)//4,version=self.e["run"]("tversion",[1,n],None),dtype="torch.float32",requires_grad=bool(self.w(n,32))),words=words)
   def equal(self,h,expected,label):
    actual=self.cap(h)
    if actual!=expected:save(self.d/(label+"-difference.json"),dict(actual=actual,expected=expected))
    need(actual==expected,"complete captured physical metadata and raw F32 words "+self.d.name+"/"+label);self.numeric+=1
   def grad(self,h,label):
    g=m.value(self.frame("read-grad-"+label,(91,h)))
    if g:self.handles.add(g);return g
    return None
   def gradients(self,x,y,a,b,expected,label):
    for name,h in (("root",x),("y",y),("alias",a),("other",b)):
     self.equal(self.grad(h,label+"-"+name)if h is not None else None,expected[name],label+"-"+name)
   def retain(self,h):
    pre=bytes(self.e["buffers"][1]);r=self.e["run"]("retained_enable",[1,h],None);need(r!=0,"actual retained hook registration")
    self.direct.append(dict(function="retained_enable",handle=h,before_sha256=sha(pre),after_sha256=sha(self.e["buffers"][1])))
   def backward(self,label,y,seed,retain,expected="success"):return self.frame(label,(57,y,seed,int(retain)),expected)
   def audit(self,label):self.frame(label,(53,))
   def end(self):
    self.audit("audit-before-cleanup")
    for i,h in enumerate(sorted(self.handles)):self.drop("cleanup-"+str(i),h)
    self.audit("audit-final")
    save(self.d/"report.json",dict(status="PASS_PURE_REFERENCE_CASE_ONLY",frames=self.frames,direct_actual_HIA_calls=self.direct,numerical_capture_checks=self.numeric,refusals=self.refusals,engine=m.engine_record(self.e),native_executed=False,OS_rollback_not_claimed=True))
    done.append(dict(case=self.d.name,frames=len(self.frames),captures=self.numeric,refusals=self.refusals,report_sha256=sha((self.d/"report.json").read_bytes())))
  for index,row in enumerate(reference):
   spec=row["specification"];s=Session("alias-%02d-%s-%s"%(index,spec["name"],spec["role"]))
   x=s.shaped("input",spec["shape"],spec["strides"],spec["offset"],[0xc0000000,0xbf800000,0x80000000,0,0x3f800000,0x40000000],True)
   y=s.tensor("softmin",(3,65563,x,(1<<64)-1));a=s.tensor("saved-alias",(107,y,2));b=s.tensor("saved-other",(107,y,2))
   numel=1
   for size in spec["shape"]:numel*=size
   seed=s.factory("seed",spec["shape"],[0x3f800000]*numel)
   for name,h in (("x",x),("y",y),("alias",a),("other",b)):s.equal(h,row["initial"][name],"initial-"+name)
   ns=[s.node(h)for h in (y,a,b)];origins=[s.e["run"]("native_softmin_saved_alias_origin",[1,n],None)for n in ns]
   need(len(set(origins))==1 and origins[0]>0 and len(set(ns))==3,"real shared SoftmaxBackward node with three distinct public Tensor objects")
   role=spec["role"]
   if role=="shared-retain-hooks":
    for h in (y,a,b):s.retain(h)
    s.backward("backward-original",y,seed,True);s.gradients(x,y,a,b,row["after_original"],"after-original")
    s.backward("backward-alias",a,seed,False);s.gradients(x,y,a,b,row["after_alias"],"after-alias")
   elif role=="detach-only-alias":
    s.frame("detach-alias-in-place",(101,a))
    for name,h in (("y",y),("alias",a),("other",b)):s.equal(h,row["after_detach"][name],"after-detach-"+name)
    s.backward("backward-detached-alias",a,seed,False,"refusal");s.backward("backward-original",y,seed,False)
    s.gradients(x,y,a,b,row["after_original"],"after-original")
   elif role=="partial-target-alias":
    for i,(out,targets) in enumerate(((y,[a]),(a,[y]),(y,[a,b]))):
     r=s.frame("identity-grad-"+str(i),(141,out,seed,targets[0],targets[1]if len(targets)==2 else 0,len(targets),1,0))
     hs=list(struct.unpack("<"+"Q"*len(targets),r[64:]));need(hs==[seed]*len(targets),"same Tensor object result")
     for j,h in enumerate(hs):s.equal(h,row["events"][i]["value"][j],"identity-result-%d-%d"%(i,j));s.frame("drop-result-%d-%d"%(i,j),(41,h))
     need(s.w(s.node(seed),200)==1,"raw1 after returned references released")
   elif role=="release-original":
    s.drop("release-original",y);y=None
    s.backward("surviving-alias-first",a,seed,True);s.gradients(x,y,a,b,row["after_first"],"after-first")
    s.backward("other-alias-final",b,seed,False);s.gradients(x,y,a,b,row["after_final"],"after-final")
    s.backward("first-alias-after-shared-consumption",a,seed,False,"refusal")
   elif role=="all-three-join":
    for h in(y,a,b):s.retain(h)
    join0=s.tensor("join-first",(2,1,y,a));joined=s.tensor("join-second",(2,1,join0,b));s.equal(joined,row["joined"],"joined")
    s.backward("joined-backward",joined,seed,False);s.gradients(x,y,a,b,row["after_join"],"after-join")
   elif role=="saved-getter-after-consumption":
    s.backward("final-original",y,seed,False)
    s.frame("saved-getter-after-consumption",(107,y,2),"refusal")
    s.backward("held-alias-after-consumption",a,seed,False,"refusal")
   elif role=="independent-requires-leaf-refusal":
    s.frame("disable-nonleaf-alias",(90,a,0),"refusal")
    for name,h in(("y",y),("alias",a),("other",b)):s.equal(h,row["after_refusal"][name],"after-refusal-"+name)
    s.backward("original-backward",y,seed,False);s.gradients(x,y,a,b,row["after_original"],"after-original")
   elif role=="alias-no-grad-mutation":
    s.frame("alias-mutation",(95,a,0x3f800000))
    for name,h in(("y",y),("alias",a),("other",b)):s.equal(h,row["after_mutation"][name],"after-mutation-"+name)
    s.backward("original-version-refusal",y,seed,False,"refusal");s.backward("other-version-refusal",b,seed,False,"refusal")
    s.gradients(x,y,a,b,row["after_refusals"],"after-refusals")
   else:raise AssertionError("unlisted frozen alias role")
   s.end()
   if(index+1)%8==0:print(json.dumps(dict(stage="alias",completed=index+1,total=40)),flush=True)
  for index,row in enumerate(lifecycle):
   spec=row["specification"];s=Session("life-%03d-%s-%s"%(index,spec["geometry"],spec["kind"]));shape=spec["shape"];strides=spec["strides"];off=spec["offset"];count=1
   for size in shape:count*=size
   span=max(1,off+1+(sum((d-1)*st for d,st in zip(shape,strides))if count else 0))
   x=s.factory("root",[span],[spec["input_words"][i%len(spec["input_words"])]for i in range(span)],1)
   q=view(x,shape,strides,off);v=s.tensor("view",struct.unpack("<8Q",q[32:96]),q[96:]);s.retain(v)
   seed=s.shaped("seed",shape,spec["seed_strides"],spec["seed_offset"],spec["seed_words"])
   for h,key in((x,"root"),(v,"input"),(seed,"seed")):s.equal(h,row[key],"initial-"+key)
   y=s.tensor("softmin",(140,v,spec["dimension_u64"],0)if spec["kind"]=="no-grad"else(3,65563,v,spec["dimension_u64"]));s.equal(y,row["output"],"output")
   saved=None
   if spec["kind"]!="no-grad":
    saved=s.tensor("saved-result",(107,y,2));s.equal(saved,row["saved_result"],"saved-result")
   def snap(expected,label):
    s.equal(x,expected["root"],label+"-root");s.equal(seed,expected["seed"],label+"-seed")
    s.equal(s.grad(x,label+"-root-grad"),expected["root_gradient"],label+"-root-grad")
    s.equal(s.grad(v,label+"-retained")if v is not None else None,expected["retained_gradient"],label+"-retained")
   def event(i,target,retain):
    e=row["events"][i];snap(e["before"],"event%d-before"%i);s.backward(e["label"],target,seed,retain,e["status"]);snap(e["after"],"event%d-after"%i)
   role=spec["kind"]
   if role in("input-version","metadata-after-input-mutation","gradfn-after-input-mutation","same-view-reforward"):
    s.frame("root-mutation",(95,x,0x3f800000));s.equal(x,row["mutated_root"],"mutated-root")
    if role=="metadata-after-input-mutation":s.frame("read-view-metadata",(13,v,0));s.equal(v,row["metadata_read_after_mutation"],"metadata-after-mutation")
    if role=="gradfn-after-input-mutation":s.frame("read-view-gradfn",(13,v,1))
    if role=="same-view-reforward":
     newer=s.tensor("new-softmin",(3,65563,v,spec["dimension_u64"]));s.equal(newer,row["new_output"],"new-output");event(0,y,True);event(1,newer,False)
    else:event(0,y,False)
   elif role in("output-version","saved-result-version"):
    s.frame("saved-output-mutation",(95,y if role=="output-version"else saved,0x3f800000));s.equal(y,row["mutated_output"],"mutated-output");s.equal(saved,row["mutated_saved"],"mutated-saved");event(0,y,False)
   elif role=="retained-repeat":
    event(0,y,True);oldroot=s.grad(x,"held-root");oldview=s.grad(v,"held-view")
    event(1,y,True);s.equal(oldroot,row["held_first_root_gradient"],"held-root-after-repeat");s.equal(oldview,row["held_first_view_gradient"],"held-view-after-repeat")
    need((s.grad(x,"repeat-root") == oldroot)==row["root_gradient_identity_preserved"],"root grad public object identity")
    need((s.grad(v,"repeat-view") == oldview)==row["view_gradient_identity_preserved"],"view grad public object identity")
    event(2,y,False)
   elif role=="freed-graph":event(0,y,False);event(1,y,False)
   elif role=="release-input":s.drop("release-view",v);v=None;event(0,y,False)
   elif role=="release-output-saved":s.drop("release-output",y);y=None;event(0,saved,False)
   elif role=="no-grad":
    yn=s.node(y);need(s.w(yn,32)==0 and s.w(yn,40)==0 and s.w(yn,296)==0,"no-grad produced no graph or Saved, input requires unchanged")
    need(s.w(s.node(v),32)==1,"no-grad does not toggle input requires")
    event(0,y,False)
   else:raise AssertionError("unlisted frozen lifecycle role")
   snap(row["final"],"final");s.end()
   if(index+1)%11==0:print(json.dumps(dict(stage="lifecycle",completed=index+1,total=110)),flush=True)
  for p,v in list(m.watched.items()):m.read(p,v["sha256"])
  save(O/"report.json",dict(status="PASS_COMPLETE_SOFTMIN40_AND110_PURE_HIA_MODEL_ONLY",source_sha256=CSHA,functions=1233,alias_cases=40,lifecycle_cases=110,cases=done,all_complete_inputs=m.watched,native_executed=False,compiler_executed=False,Torch_executed=False,OS_transaction_rollback_not_claimed=True,seconds=time.monotonic()-started))
  print(json.dumps(dict(status="PASS_COMPLETE150_MODEL_ONLY",report_sha256=sha((O/"report.json").read_bytes()),cases=len(done))),flush=True)
 except BaseException:
  if active is not None:(O/"failure-owner.bin").write_bytes(active["buffers"][1]);save(O/"failure-engine.json",m.engine_record(active))
  save(O/"failure.json",dict(status="FAIL_PURE_HIA_MODEL_ONLY",stage=stage,completed=done,traceback=traceback.format_exc(),native_executed=False))
  raise
if __name__=="__main__":main()
