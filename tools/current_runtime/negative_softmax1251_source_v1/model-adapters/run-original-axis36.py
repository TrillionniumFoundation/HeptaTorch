#!/usr/bin/env python3
"""Full HIA entry model for explicit Softmin mode and same-edge seed references.
No native, compiler, Torch, OS allocation pressure or host transaction rollback
is claimed. Refusal trials preserve their entire raw mutated Owner separately.
"""
import ast,copy,hashlib,importlib.util,json,struct,sys,time,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
O=B/"negative-softmax1251-fixed36-axis-model-v1"
ENGINE=B/"continuation-inputs/model-rrelu-saved-order-entry-v4.py"
ENGINE_SHA="9d28371731ef4310ef5c43fe2e86d7da043abbc2ffa19e18555f37bb61a80894"
P=B/"common1217-composition-draft-v1/aggregate.hepta"
PSHA="00c1e41e006c12cd4807a5513a0a2e50f0e5030bcf22a095f4ca736c2c11b084"
C=B/"negative-softmax1251-composition-v1/aggregate.hepta"
CSHA="c5e448bb4ad371ba6290ce73069bf9fa4a4faa65445f0446f705dc612777f0ca"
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

def _composition():
 path=B/"negative-softmax1251-model-adapters-v3/admission.py";raw=path.read_bytes();need(sha(raw)=="b558eec4e1f17e5da5d1dcfbefe1a9d7d3cf2239b983f069a3665ae4a1b9dd78","whole model admission")
 spec=importlib.util.spec_from_file_location("negative_softmax_adapter_source",path);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;exec(compile(raw,str(path),"exec"),m.__dict__);return m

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
   complete_original_function_AST_inverse=True,only_change="mandatory explicit exact expected_functions count",counts={"parent":1217,"candidate":1251},
   diagnostic_budget_1000000_unchanged=True,all_byte_boundaries_and_actual_HIA_dispatch_unchanged=True))

  candidate=m.read(C,CSHA);_composition().admit(candidate)
  dispatcher=m.read(B/"softmax-axis-wire-review-v1/softmin_protocol_previous_command.hepta","346633b753de8861a2c01c6f6c2ef045331a75368c13a9d44376a0b96358bc2a")
  need(candidate.count(dispatcher)==1,"entire actual public softmax wire21 dispatcher")
  m.read(B/"softmax-exact-fixed36-axis-model-v1/report.json","6d9a3d63729c81d45d35e98bee603bfe51ff5a27e9c5f2ca5e9a60fb22c46b49")
  original=m.transcript();before=m.owner(original[17][0],"before");template=original[17][1]
  reference=json.loads(m.read(B/"softmax-normalization-axis-reference-v1/observations.json","cd82dae641277b6d6ce195a89c229e33d75f54a5f47270c2bd9ea542be0934d0"))
  m.read(B/"softmax-normalization-axis-reference-v1/report.json","11dbd23b492189313cd51b31761fd0a2ecd82bc13f4b638226015b20d63ace9c")
  need(len(reference)==36,"all original ordered36 additional axis fixtures")
  original_model=m.read(B/"continuation-inputs/model-softmin-autograd-protocol-complete150-v2.py","022e8ccebda2f67ce4408d1f0e1675b2d6591d786d1fbeabbfd34e459cbc3825")
  old_main=next(x for x in ast.parse(original_model).body if isinstance(x,ast.FunctionDef)and x.name=="main")
  old_class=next(x for x in ast.walk(old_main)if isinstance(x,ast.ClassDef)and x.name=="Session")
  current_main=next(x for x in ast.parse(Path(__file__).read_bytes()).body if isinstance(x,ast.FunctionDef)and x.name=="main")
  current_class=next(x for x in ast.walk(current_main)if isinstance(x,ast.ClassDef)and x.name=="Session")
  class_inverse=copy.deepcopy(current_class)
  count_sites=[n for n in ast.walk(class_inverse)if isinstance(n,ast.Constant)and type(n.value)is int and n.value==1251]
  need(len(count_sites)==1,"one mandatory candidate function-count site");count_sites[0].value=1233
  need(ast.dump(old_class,include_attributes=False)==ast.dump(class_inverse,include_attributes=False),"entire original Session AST inverse; raw words, metadata and whole Owner predicates unchanged")
  save(O/"model-origin.json",dict(original_model_sha256=sha(original_model),complete_Session_AST_unchanged=True,original_reference36_unchanged=True,coverage="all36 additional axis forwards, input/output rawF32 and physical metadata, public graph topology and actual wrong-branch negative control; no backward matrix qualification",source_sha256=CSHA,native_executed=False))
  class Session:
   def __init__(self,label):
    self.d=O/label;self.d.mkdir();self.e=m.make_engine(candidate,before,template,self.d,1251);self.frames=[];self.handles=set();self.numeric=0;self.refusals=0;self.direct=[]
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
  failures=[];rows=[];graph_checks=0
  def graph(s,y,x,operation):
   yn=s.node(y);req=bool(s.w(yn,32));op=s.w(yn,40)
   if not req:
    need(op==0,"non-differentiable output graph absent");return dict(is_leaf=True,root=None)
   need(op==20,"actual SoftmaxBackward root")
   leaf=dict(id=1 if operation=="softmax"else 2,name="AccumulateGrad",next_functions=[])
   if operation=="softmax":
    need(s.w(yn,48)==s.node(x),"actual softmax input parent")
    child=leaf
   else:
    parent=s.w(yn,48);need(parent>0 and s.w(parent,40)==6 and s.w(parent,48)==s.node(x),"actual SoftmaxBackward -> NegBackward -> input")
    child=dict(id=1,name="NegBackward0",next_functions=[dict(node=leaf,output_nr=0)])
   return dict(is_leaf=False,root=dict(id=0,name="SoftmaxBackward0",next_functions=[dict(node=child,output_nr=0)]))
  for index,row in enumerate(reference):
   spec=row["specification"];s=None
   try:
    need(spec["index"]==index and spec["op"]in("softmax","softmin"),"complete ordered fixed axis record")
    shape=spec["shape"];rank=max(1,len(shape));axis=spec["dim"]%rank
    inner=1
    for extent in shape[axis+1:]:inner*=extent
    need(row["effective_rank"]==rank and row["normalized_axis"]==axis and row["inner_size"]==inner and row["last_axis"]==(axis+1==rank),"actual rank and axis semantics")
    s=Session("axis-%02d-%s-%s"%(index,spec["name"],spec["op"]))
    meta=row["input"]["metadata"];x=s.shaped("input",shape,meta["strides"],meta["offset"],spec["input_words"],spec["requires_grad"])
    s.equal(x,row["input"],"input")
    request=(21,20,x,spec["dim"]&((1<<64)-1))if spec["op"]=="softmax"else(3,65563,x,spec["dim"]&((1<<64)-1))
    y=s.tensor("axis-forward",request)
    s.equal(y,row["output"],"output");s.equal(x,row["input_after"],"input-after")
    observed_graph=graph(s,y,x,spec["op"]);need(observed_graph==row["graph"],"complete reference public graph topology");graph_checks+=1
    s.end();rows.append(dict(index=index,status="PASS_AXIS_CASE",actual_graph=observed_graph,report_sha256=done[-1]["report_sha256"]))
   except BaseException:
    fail=dict(index=index,status="FAIL_AXIS_CASE",stage=stage,traceback=traceback.format_exc(),specification=spec)
    if s is not None:
     save(s.d/"failure.json",fail);save(s.d/"failure-engine.json",m.engine_record(s.e));(s.d/"failure-owner.bin").write_bytes(s.e["buffers"][1])
    failures.append(fail);rows.append(dict(index=index,status="FAIL_AXIS_CASE",stage=stage))
  need(len(rows)==36,"all original additional36 cases attempted")
  negative=None
  if not failures:
   correct=candidate
   before_condition=b"  v96:bool = compare.eq(v95,v28)\n"
   wrong_condition=b"  v96:bool = compare.eq(v29,v94)\n"
   need(candidate.count(before_condition)==1,"unique complete rank-axis predicate")
   candidate=candidate.replace(before_condition,wrong_condition,1)
   need(candidate.count(wrong_condition)==1 and candidate.replace(wrong_condition,before_condition,1)==correct,"entire wrong-inner-size candidate inverse")
   (O/"wrong-inner-one-is-last.hepta").write_bytes(candidate)
   target=reference[4];spec=target["specification"]
   need(spec["shape"]==[2,3,1]and spec["dim"]==1 and spec["op"]=="softmax"and not spec["requires_grad"]and target["inner_size"]==1 and not target["last_axis"],"fixed nonlast singleton-tail negative case")
   s=Session("negative-inner-one-is-last");meta=target["input"]["metadata"]
   x=s.shaped("input",spec["shape"],meta["strides"],meta["offset"],spec["input_words"],False)
   y=s.tensor("axis-forward",(21,20,x,1));actual=s.cap(y)
   need(actual["metadata"]==target["output"]["metadata"],"negative retains exact physical metadata")
   differences=[dict(index=i,actual=a,expected=b)for i,(a,b)in enumerate(zip(actual["words"],target["output"]["words"]))if a!=b]
   need(len(actual["words"])==len(target["output"]["words"])and differences,"wrong inner-size last-axis branch actually rejected by original strict words")
   s.equal(x,target["input_after"],"input-after");s.audit("audit-before-cleanup")
   for i,h in enumerate(sorted(s.handles)):s.drop("cleanup-"+str(i),h)
   s.audit("audit-final")
   negative=dict(status="PASS_SEMANTIC_NEGATIVE_CONTROL_ONLY",original_source_sha256=CSHA,corrupted_source_sha256=sha(candidate),before=before_condition.decode(),after=wrong_condition.decode(),whole_source_inverse=True,fixture_index=4,actual=actual,expected=target["output"],differences=differences,frames=s.frames,engine=m.engine_record(s.e),native_executed=False)
   save(s.d/"report.json",negative);candidate=correct
  for p,v in list(m.watched.items()):m.read(p,v["sha256"])
  report=dict(status="PASS_COMPLETE_FIXED36_AXIS_HIA_MODEL_ONLY"if not failures else"FAIL_COMPLETE_FIXED36_AXIS_HIA_MODEL_ONLY",source_sha256=CSHA,functions=1251,cases=len(rows),graph_checks=graph_checks,strict_successes=36-len(failures),failures=failures,rows=rows,wrong_inner_one_as_last_axis_control=negative,complete_inputs=m.watched,all_reference_cases_and_exact_raw_words_preserved=True,native_executed=False,Torch_executed=False,backward_matrix_qualification=False,seconds=time.monotonic()-started)
  save(O/"report.json",report);print(json.dumps(dict(status=report["status"],cases=len(rows),failed=len(failures),semantic_refusals=1 if negative else 0,report_sha256=sha((O/"report.json").read_bytes()))),flush=True)
  if failures:raise AssertionError("complete fixed36 axis model failed "+str(len(failures))+" cases")
 except BaseException:
  if not (O/"failure.json").exists():save(O/"failure.json",dict(status="FAIL_PURE_HIA_MODEL_ONLY",stage=stage,traceback=traceback.format_exc(),native_executed=False))
  raise
if __name__=="__main__":main()
