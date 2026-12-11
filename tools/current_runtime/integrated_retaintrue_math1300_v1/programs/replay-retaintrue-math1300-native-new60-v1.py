#!/usr/bin/env python3
"""Actual independent1300 new60/160: unchanged full reference and complete model/native frame/Owner equality."""
import ast,collections,hashlib,importlib.util,json,lzma,os,signal,struct,sys,time,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch"
D=B/"targeted-grad-retaintrue-saved-errors-draft-v1";REF=D/"reference-v1";NEW=B/"integrated-retaintrue-math1300-draft-v1";O=NEW/"native-new60-v1";M=NEW/"new60-model-v1";CAT=NEW/"native-new60-catalog-v1"
MODEL_PLANS={};ACTUAL_COMMIT_COUNT=0;ACTUAL_ROLLBACK_COUNT=0;ACTUAL_STATUS_COUNTS=collections.Counter()
BUILD=NEW/"native-build-v1"
PARENT=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/replay-retaintrue-math1300-native-original250-v1.py")
PARENT_SHA="e9aefcc37367e19b941e43f153976161d83a25fc80b746959012066c92f8e027"
SOURCE="3b747a4575a14809a43025ceafa3b87330a9b60bd93ea316f493af0901cb9d79"
IMAGE="1d2a9172b5e34fb17ad5eda50fb290443ff9623cbd77cdbf92c9ea5b1055883a"
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(v,m):
 if not v:raise AssertionError(m)
def bootstrap(path,pin,name):
 raw=path.read_bytes();need(sha(raw)==pin,"whole bootstrap source")
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
p=bootstrap(PARENT,PARENT_SHA,"retained1271_frozen_native_observer")
p.O=O;p.WATCH={};p.OWNERS={};ACTIVE=None;COMPLETE=[];ALL_DIFFERENCES=[]
def verify_new_observer_inverse():
 now=p.read(Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/replay-targeted-retaintrue1271-native-new60-v1.py"));d=json.loads(p.read(Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/replay-targeted-retaintrue1271-native-new60-v1-derivation.json")))
 prior=Path(d["parent_path"]);original=p.read(prior,"c212e9415245714b6919c7f7f1978ad89b0c193b3b4bc121fcca74227b23e677")
 need(d["parent_sha256"]==sha(original)and d["derived_sha256"]==sha(now),"whole original new60 observer and new physical replay identities")
 inv=now.decode()
 for e in reversed(d["edits"]):
  need(inv.count(e["after"])==e["count"],"entire new60 native observer inverse");inv=inv.replace(e["after"],e["before"],e["count"])
 need(inv.encode()==original,"all original baselineV3 source restored")
 current=prior
 for version,parent_pin in((3,"083d044c2d1b3b38b0bb9185c65835a813cdb4d4bd98b1193f9ccf5c243ba9e7"),(2,"397448c4821e0265e02423e6906c3f6a7822c726095bb5e359ae6cf5efe0e95b")):
  path=current.with_name("native-retained-saved-retaintrue-baseline-v%d-derivation.json"%version);d=json.loads(p.read(path));now=p.read(current)
  need(d["parent_sha256"]==parent_pin and sha(now)==d["derived_sha256"],"complete observer identity at version %d"%version)
  inverse=now.decode()
  for e in reversed(d["edits"]):
   need(inverse.count(e["after"])==e["count"],"whole observer inverse occurrences");inverse=inverse.replace(e["after"],e["before"],e["count"])
  current=Path(d["parent_path"]);need(inverse.encode()==p.read(current,parent_pin),"whole failed observer restored")
 for name,pin in(("private_tensor","e0051951e333bfedf83de696bcfeba4a490aba7955a69b090d81ec1731ff86dd"),("gradient_binding","e4d6385dc7e140f5a7564a3b7e5f87578cfcdfc427923a3384deceb893b634ae")):
  folder="observer-binding-source-inspection-v3"if name=="private_tensor"else"observer-binding-source-inspection-v2"
  p.read(D/folder/(name+".hepta"),pin)
def derive_native_step_response():
 raw=p.read(PARENT,PARENT_SHA);tree=ast.parse(raw);node=next(z for z in tree.body if isinstance(z,ast.FunctionDef)and z.name=="native_step_expected_response")
 original=ast.get_source_segment(raw.decode(),node)+"\n"
 before='q[10:]==(0,0),"single exact142 retainFalse domain"'
 after='q[10]in(0,1)and q[11]==0,"single exact142 retain0or1 flags0 domain"'
 need(original.count(before)==1 and SOURCE==p.SOURCE and SOURCE=="3b747a4575a14809a43025ceafa3b87330a9b60bd93ea316f493af0901cb9d79","one exact source-bound native reply adapter")
 derived=original.replace(before,after,1);need(derived.replace(after,before,1)==original,"whole native response comparison function inverse")
 exec(compile(derived,"<whole-source-bound-retain0or1-native-step-observer>","exec"),p.__dict__)
 p.save(O/"native-step-response-derivation.json",dict(source_sha256=SOURCE,whole_original_function=original,whole_derived_function=derived,edits=[dict(before=before,after=after,count=1)],whole_inverse=True,single96byte142_only=True,retain_allowed=[0,1],flags_zero_only=True,Saved_status_only=[6,10],all_response_byte_comparators_unchanged=True))
def admit_model(reference,initial):
 model=json.loads(p.read(M/"report.json","be6ba6b2b635c0ce51924fea98d929ae30d491f0bab373a65e480c8cf97df22c"))
 p.authority(M,"d8de0e5562172ecf4a0df2aaa29a96808e49c0f1e87bc8cbb5e9b2494cce1742","97caa8576d8d50ac1c8941ec5c071480ca051b63f4696b39c63794724408b013","1a267274706-10ced-add7")
 catalog=json.loads(p.read(CAT/"catalog.json","d440b0f5c30aa7a75190f1e5b0db969c3dd3d90a3ad9fded338b08ae38731776"))
 p.authority(CAT,"fc38aca63287c15762b885c257b7bf7cf23ecdf6b328c1dd5d819b3440a73bbe","7b0a825618555759f78b0a8aac3e8a7a1bc2460ef5f69e843f6c50e27c02b661","1a2672a96af-10ced-adfc")
 p.read(Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/prepare-retaintrue-math1300-new60-native-catalog-v1.py"),"18b519c5b4d1ddfef21d4eaef5361dfa00a554378489d14aabda15ecc58d39d1")
 p.read(Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/model-targeted-retaintrue-math1300-new60-v1.py"),"0f35c138d0ca3f7a0d5ea14fe4c0bbf5afcb6b40d60dc6c9ce7afb2c1e5ff0df")
 need(model["status"]=="PASS_FULL_NEW60_REAL_HIA_MODEL_ONLY" and model["source_sha256"]==SOURCE and model["functions"]==1300 and model["failures"]==[]and model["different_cases"]==model["difference_count"]==0,"whole same-source successful model")
 need(catalog["status"]=="PASS_COMPLETE_EXISTING_NEW60_MODEL_CATALOG_READBACK_ONLY"and catalog["source_sha256"]==SOURCE and catalog["model_executed"]is False and catalog["native_executed"]is False,"actual read-only model catalog")
 for manifest,pin in((M/"complete-inputs.json","292282a56bdb5b91d4e9ca0e1d57fcf2a1c2660df76602639ed59225eb36a826"),(CAT/"complete-inputs.json",None)):
  for path,r in json.loads(p.read(manifest,pin)).items():need(len(p.read(Path(path),r["sha256"]))==r["bytes"],"all complete model and catalog inputs")
 frames=[]
 need(len(catalog["case_catalog"])==len(model["case_results"])==len(reference)==60,"entire original case denominators")
 for i,(r,summary)in enumerate(zip(catalog["case_catalog"],model["case_results"])):
  directory=M/("case-%04d"%i);need(r["index"]==summary["index"]==i and r["directory"]==str(directory),"fixed case order and original directory")
  physical=p.read(directory/"report.json",r["physical_report_sha256"]);case=json.loads(physical);comparison=p.read(directory/"comparison.json",r["comparison_sha256"]);cmp=json.loads(comparison)
  need(len(physical)==r["physical_report_bytes"] and len(comparison)==r["comparison_bytes"]and sha(comparison)==summary["report_sha256"],"whole independent physical and comparison reports")
  need(case["status"]=="PASS_PURE_BOUNDED_CASE_ONLY"and len(case["frames"])==r["frames"]==summary["frames"]and case["frames"][0]["before_owner_sha256"]==sha(initial),"every complete model frame catalog")
  need(cmp["status"]=="PASS_PURE_HIA_FIXED_REFERENCE_CASE"and cmp["source_sha256"]==SOURCE and cmp["case"]==i and cmp["differences"]==[] and cmp["first_difference"]is None and len(cmp["rounds"])==r["calls"]==summary["rounds"],"all original complete comparison results")
  ref=p.read(directory/"complete-fixed-reference.json",r["reference_sha256"]);need(len(ref)==r["reference_bytes"]and json.loads(ref)==reference[i],"whole independent original reference")
  need(all(type(z["semantic_error_committed"])is bool for z in case["frames"]),"all exact semantic modes")
  MODEL_PLANS[i]=dict(directory=directory,frames=case["frames"]);frames.extend(case["frames"])
 targeted=[z for z in frames if z["label"].endswith("-targeted")]
 need(len(frames)==model["frames"]==catalog["model_frames"]==1716 and len(targeted)==model["actual_recorded_calls"]==160,"every recorded call and frame")
 need(sum(z["semantic_error_committed"]for z in frames)==model["semantic_error_commits"]==58 and sum(z["status"]!=0 and not z["semantic_error_committed"]for z in frames)==model["ordinary_error_rollbacks"]==38,"all selected commits and ordinary rollbacks")
 need(dict(collections.Counter(str(z["status"])for z in targeted))==model["targeted_status_counts"]=={"0":72,"6":48,"10":40},"all fixed targeted statuses")
 need(len(frames)+17*len(MODEL_PLANS)==catalog["total_native_frames_required"]==2736,"native denominator recomputed from complete catalogs")
 p.save(O/"complete-model-admission.json",dict(source_sha256=SOURCE,model_sha256="be6ba6b2b635c0ce51924fea98d929ae30d491f0bab373a65e480c8cf97df22c",catalog_sha256="d440b0f5c30aa7a75190f1e5b0db969c3dd3d90a3ad9fded338b08ae38731776",cases=60,calls=160,model_frames=1716,prelude_frames=1020,native_frames=2736,semantic_commits=58,ordinary_rollbacks=38,all_comparison_fields_preserved=True,parent_native_qualification_transferred=False))
def derive_helpers():
 raw=p.read(B/"continuation-inputs/model-targeted-grad-retained-intermediate-v11.py","aebd72c937e18f2678d9d21a8e5de5d1183432d0d8278c8ac4c092e4cf83455c")
 tree=ast.parse(raw);nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name in("packet","factory","view")]
 need([n.name for n in nodes]==["packet","factory","view"],"three exact fixed request constructors")
 exec(compile(ast.Module(body=nodes,type_ignores=[]),"<whole-original-packet-constructors>","exec"),globals())
 owner_source=p.read(R/"tests/half_logical/native.py","9c2cd19a5bb04eaa037f5905a52bce2dcc31042101f72d07e71205745160a14f")
 tree=ast.parse(owner_source);node=next(n for n in tree.body if isinstance(n,ast.ClassDef)and n.name=="Memory")
 namespace=dict(BASE=139264,MASK=(1<<64)-1,struct=struct,require=need);exec(compile(ast.Module(body=[node],type_ignores=[]),"<unchanged-complete-Memory-class>","exec"),namespace)
 globals()["Memory"]=namespace["Memory"]
 p.save(O/"observer-source-derivation.json",dict(packet_factory_view_complete_original_AST=ast.dump(ast.Module(body=nodes,type_ignores=[]),include_attributes=False),Memory_complete_original_AST=ast.dump(node,include_attributes=False),Memory_unmodified=True,only_read_actual_owners=True,no_interpreter_executed=True,parent_native_observer_sha256=PARENT_SHA))
def raw_node(memory,index):
 need(type(index)is int and 0<index<memory.q(8),"actual private descriptor index extent")
 address=memory.q(4096+(index>>8)*8);need(address>>63==1,"actual relative descriptor page")
 at=memory.start+(address&((1<<63)-1))+(index&255)*672
 need(0<=at<=len(memory.raw)-672,"complete actual 84Q descriptor bounds")
 return struct.unpack_from("<84Q",memory.raw,at)
def public_index(memory,h):
 row=memory.row(1,h);n=row[6];d=raw_node(memory,n);refs=d[25]
 need(d[24]==h and d[30]==1 and d[38]>0 and (refs==1 or refs>>32==1 and (refs&0xffffffff)>=2),"current public Tensor reference encoding and generation")
 need(list(row[2:5])==list(d[27:30]),"same actual Storage Version offset")
 return n
def full_cap(memory,n):
 if n is None:return None
 d=raw_node(memory,n);rank,count=d[:2];need(rank<=4 and d[72]==0 and d[4]in(0,1),"actual bounded F32 Tensor")
 storage,version=memory.row(2,d[27]),memory.row(3,d[28])
 need(storage[5]>0 and storage[6]>0 and storage[7]==0 and version[3]>0 and d[29]%4==0,"live actual Storage Version")
 start=memory.start+storage[2];need(start<=len(memory.raw)and storage[3]<=len(memory.raw)-start,"whole actual Storage extent")
 physical=memory.raw[start:start+storage[3]];shape=list(d[12:12+rank]);strides=list(d[16:16+rank]);words=[]
 for flat in range(count):
  rest=flat;off=d[29]
  for axis in range(rank-1,-1,-1):off+=(rest%shape[axis])*strides[axis]*4;rest//=shape[axis]
  need(0<=off<=len(physical)-4,"logical word inside complete actual Storage");words.append(struct.unpack_from("<I",physical,off)[0])
 return dict(shape=shape,strides=strides,offset=d[29]//4,version=version[2],dtype="torch.float32",requires_grad=bool(d[4]),is_leaf=d[5]==0,is_view=bool(d[51]),base_is_none=d[83]==0,storage_bytes=storage[3],physical_hex=physical.hex(),words=words)
def classes(values):
 unique=[];out=[]
 for value in values:
  if value is None:out.append(None);continue
  if value not in unique:unique.append(value)
  out.append(unique.index(value))
 return out

class NativeCase:
 def __init__(self,index):
  global ACTIVE
  self.index=index;self.directory=O/("case-%04d"%index);self.native=WIRE.Session(BUILD/"cold/heptatorch",directory=self.directory);ACTIVE=self
  self.handles=collections.Counter();self.events=[];self.differences=[];self.held_gradients=[];self.held_results=None
  p.NATIVE=self.native;p.EVENTS=(self.directory/"owner-events.jsonl").open("x")
  for number,request,response,before,after,status in PRELUDE:p.exchange("public-prelude-%02d"%number,request,response,before,after,status)
  need(self.native.owner()["bytes"]==INITIAL,"complete original public initialization")
  self.model=MODEL_PLANS[index];self.model_frames=self.model["frames"]
 def frame(self,label,words,payload=b"",expected=None):
  global ACTUAL_COMMIT_COUNT,ACTUAL_ROLLBACK_COUNT,ACTUAL_STATUS_COUNTS
  frame_index=len(self.events);need(frame_index<len(self.model_frames),"no extra native frame")
  row=self.model_frames[frame_index];need(row["label"]==label,"entire original model/native frame order")
  directory=self.model["directory"];stem="%04d-%s"%(frame_index,label)
  request=packet(words,payload);need(request==p.read(directory/(stem+".request.bin"),row["request_sha256"]),"complete same public request")
  model_response=p.read(directory/(stem+".response.bin"),row["response_sha256"]);direct=p.read(directory/(stem+".direct-entry-response.bin"),row["direct_response_sha256"])
  model_before=p.packed_owner(directory/(stem+".before-owner.bin.xz"),row["before_owner_sha256"]);trial=p.packed_owner(directory/(stem+".trial-owner.bin.xz"),row["trial_owner_sha256"])
  committed=p.packed_owner(directory/(stem+".committed-owner.bin.xz"),row["committed_model_owner_sha256"])
  model_status=struct.unpack_from("<Q",model_response,24)[0];semantic=row["semantic_error_committed"]
  need(type(semantic)is bool and model_status==row["status"]and committed==(trial if model_status==0 or semantic else model_before),"whole actual model commit or rollback")
  boundary=json.loads(p.read(directory/(stem+".actual-boundary.json")));direct_status=struct.unpack_from("<Q",direct,24)[0]
  wanted_boundary=dict(status=model_status,direct_status=direct_status,semantic_status=model_status if semantic else 0,state_header_before_commit=0 if semantic else None,semantic_error_committed=semantic,committed=bool(model_status==0 or semantic),rollback_exact=None if model_status==0 or semantic else True)
  need(boundary==wanted_boundary and row["semantic_status"]==wanted_boundary["semantic_status"]and row["state_header_before_commit"]==wanted_boundary["state_header_before_commit"],"whole exact source-derived actual boundary")
  native_expected=p.native_step_expected_response(request,direct,model_before,trial,model_status,label,semantic);need(native_expected==model_response,"whole canonical native response")
  before=self.native.owner();before_record=p.retain_owner(before);response=self.native.exchange(request);after=self.native.owner();after_record=p.retain_owner(after)
  need(len(response)>=32,"complete actual response header");status=struct.unpack_from("<Q",response,24)[0]
  checks=dict(before_owner_equal=before["bytes"]==model_before,response_equal=response==model_response,committed_owner_equal=after["bytes"]==committed,status_equal=status==model_status)
  event=dict(label=label,frame=self.native.frames,pid=self.native.pid,request_sha256=sha(request),response_sha256=sha(response),response_bytes=len(response),status=status,before=before_record,after=after_record,whole_owner_equal=before==after,checks=checks,semantic_error_committed=semantic,expected_before_owner_sha256=sha(model_before),expected_committed_owner_sha256=sha(committed),expected_response_sha256=sha(model_response))
  p.EVENTS.write(json.dumps(event,sort_keys=True)+"\n");p.EVENTS.flush();self.events.append(event)
  if not all(checks.values()):
   p.save(self.directory/"first-physical-difference.json",event);p.write(self.directory/"expected-response.bin",model_response)
   p.write(self.directory/"expected-before-owner.xz",lzma.compress(model_before,preset=1));p.write(self.directory/"expected-committed-owner.xz",lzma.compress(committed,preset=1))
  need(all(checks.values()),"whole actual response and before/after Owner equality: "+label)
  ACTUAL_COMMIT_COUNT+=semantic;ACTUAL_ROLLBACK_COUNT+=bool(status and not semantic)
  if label.endswith("-targeted"):ACTUAL_STATUS_COUNTS[str(status)]+=1
  if expected is not None:need(status==expected,"actual fixture/audit status "+label)
  return response
 def tensor(self,label,words,payload=b""):
  response=self.frame(label,words,payload,0);need(len(response)>=64,"successful public Tensor response")
  h=struct.unpack_from("<Q",response,48)[0];need(h>0,"new actual Tensor handle");self.handles[h]+=1;return h
 def shaped(self,label,g,words,requires=False,seed=False):
  shape=g["shape"];strides=g["seed_strides"]if seed else g["strides"];off=g["offset"];count=1
  for n in shape:count*=n
  span=max(1,off+1+(sum((n-1)*s for n,s in zip(shape,strides))if count else 0))
  req=factory([span],[words[i%len(words)]for i in range(span)])
  root=self.tensor(label+"-base",struct.unpack("<8Q",req[32:96]),req[96:])
  req=view(root,shape,strides,off);v=self.tensor(label+"-view",struct.unpack("<8Q",req[32:96]),req[96:])
  x=self.tensor(label+"-detach",(19,v))
  if requires:self.frame(label+"-requires",(90,x,1),expected=0)
  self.drop(label+"-drop-view",v);self.drop(label+"-drop-base",root);return x
 def drop(self,label,h):
  need(self.handles[h]>0,"release exactly one owned public reference");self.frame(label,(41,h),expected=0);self.handles[h]-=1
 def memory(self):return Memory(self.native.owner()["bytes"])
 def grad_index(self,m,h):
  d=raw_node(m,public_index(m,h));bound=d[48];need(d[45]in(0,1)and bool(d[45])==bool(bound),"actual retained gradient presence")
  if bound:
   q=raw_node(m,bound);m.row(1,q[24]);need(q[38]>0 and q[40]==d[49]and q[30]==1 and q[26]>=q[39]and q[50]>0,"whole original private_tensor and gradient_binding predicates")
  else:need(d[49]==0,"absent gradient binding generation")
  return bound or None
 def grad_caps(self,x,a):
  m=self.memory();return [full_cap(m,self.grad_index(m,h))for h in(x,a)]
 def grad_ids(self,x,a):
  m=self.memory();out=[]
  for h in(x,a):
   n=self.grad_index(m,h);out.append(None if n is None else(n,raw_node(m,n)[40]))
  return out
 def snapshot(self,x,a,y,seed,extra=()):
  m=self.memory();pairs=[("input",public_index(m,x)),("retained",public_index(m,a)),("output",public_index(m,y)),("seed",public_index(m,seed)),("input.grad",self.grad_index(m,x)),("retained.grad",self.grad_index(m,a))]
  pairs += [("held.grad.%d"%j,public_index(m,h))for j,h in enumerate(self.held_gradients)]
  if self.held_results is not None:pairs += [("held.result.%d"%j,public_index(m,h))for j,h in enumerate(self.held_results)]
  pairs += [(label,public_index(m,h))for label,h in extra]
  nodes=[n for _,n in pairs];ids=[None if n is None else(n,raw_node(m,n)[40])for n in nodes];storage=[None if n is None else raw_node(m,n)[27]for n in nodes]
  return dict(labels=[k for k,_ in pairs],tensors=[full_cap(m,n)for n in nodes],object_classes=classes(ids),storage_classes=classes(storage))
 def compare(self,label,actual,expected):
  if actual!=expected:self.differences.append(dict(label=label,actual=actual,expected=expected))
 def hold_grad(self,round_number,a):
  m=self.memory();n=self.grad_index(m,a)
  if n is None:return
  identity=(n,raw_node(m,n)[40])
  prior=[(public_index(m,h),raw_node(m,public_index(m,h))[40])for h in self.held_gradients]
  if identity not in prior:
   h=self.tensor("hold-retained-gradient-%d"%round_number,(91,a));after=self.memory();need((public_index(after,h),raw_node(after,public_index(after,h))[40])==identity,"public91 owns the exact observed retained .grad")
   self.held_gradients.append(h)
 def finish(self):
  global ACTIVE
  self.frame("audit-before-release",(53,),expected=0)
  for h in sorted(self.handles):
   for i in range(self.handles[h]):self.drop("cleanup-%d-%d"%(h,i),h)
  self.frame("audit-after-release",(53,),expected=0);p.EVENTS.close();p.EVENTS=None;self.native.finish()
  need(self.native.exit_code==0 and self.native.input is None and self.native.output is None and self.native.stderr is None,"actual process terminal and complete EOF")
  need(len(self.events)==len(self.model_frames)and self.native.frames==17+len(self.model_frames),"all exact native frame and model counts")
  ACTIVE=None

def run_case(row):
 spec=row["specification"];s=NativeCase(spec["index"]);g=spec["geometry"];rounds=[]
 x=s.shaped("input",g,spec["input_words"],True);seed=s.shaped("seed",g,spec["seed_words"],False,True)
 a=s.tensor("square",(2,3,x,x));y=a if spec["topology"]=="retained-output"else s.tensor("square-again",(2,3,a,a))
 targets=[x,a]if spec["topology"]=="retained-ancestor-and-intermediate"else[a]if spec["topology"]=="retained-stop"else[x]
 s.frame("retain-intermediate",(93,a),expected=0);s.compare("initial",s.snapshot(x,a,y,seed),row["initial"])
 p.save(s.directory/"complete-fixed-reference.json",row)
 for i,(call,expected)in enumerate(zip(spec["calls"],row["rounds"])):
  label="round-%d"%(i+1)
  if call["mutate_before"]:
   s.compare(label+"-mutation-before",s.snapshot(x,a,y,seed),expected["mutation"]["before"])
   mutation=expected["mutation"];need(mutation["status"]in("success","refusal"),"complete fixed mutation status")
   wanted_mutation=0 if mutation["status"]=="success"else 7
   if wanted_mutation:
    need(mutation["exception_type"]=="RuntimeError"and"more than one element" in mutation["exception"]and any(n>1 and stride==0 for n,stride in zip(g["shape"],g["strides"])),"exact original overlapping-write refusal")
   response=s.frame(label+"-mutation",(95,x,0x3f800000),expected=wanted_mutation)
   if wanted_mutation:need(len(response)==32 and s.events[-1]["whole_owner_equal"]is True,"complete original mutation refusal Owner rollback")
   s.compare(label+"-mutation-after",s.snapshot(x,a,y,seed),expected["mutation"]["after"])
  prior=s.snapshot(x,a,y,seed);before_caps=s.grad_caps(x,a);before_ids=s.grad_ids(x,a)
  s.compare(label+"-before",prior,expected["before"])
  response=s.frame(label+"-targeted",(142,y,seed,targets[0],targets[1]if len(targets)==2 else 0,len(targets),int(call["retain_graph"]),0))
  status=struct.unpack_from("<Q",response,24)[0];wanted=0 if expected["status"]=="success"else 6 if "modified by an inplace operation"in expected["exception"]else 10
  s.compare(label+"-status",status,wanted);result=[]
  if status==0:
   need(len(response)==64+8*len(targets),"actual whole successful targeted payload")
   result=list(struct.unpack("<"+"Q"*len(targets),response[64:]));need(struct.unpack_from("<Q",response,48)[0]==result[0],"header is nonowning duplicate")
   for h in result:s.handles[h]+=1
   if s.held_results is None:s.held_results=result
   if expected["status"]=="success":
    m=s.memory();caps=[full_cap(m,public_index(m,h))for h in result];s.compare(label+"-results",caps,expected["results"])
    ids=[(public_index(m,h),raw_node(m,public_index(m,h))[40])for h in[seed,*result]];storage=[raw_node(m,public_index(m,h))[27]for h in[seed,*result]]
    s.compare(label+"-result-object-classes",classes(ids),expected["identity_classes"]);s.compare(label+"-result-storage-classes",classes(storage),expected["storage_classes"]);s.compare(label+"-result-is-seed",[h==seed for h in result],expected["is_seed"])
  else:need(status in(6,10)and len(response)==32,"canonical actual Saved exception response")
  after=s.snapshot(x,a,y,seed,[("result.%d"%j,h)for j,h in enumerate(result)]);after_caps=s.grad_caps(x,a);after_ids=s.grad_ids(x,a)
  s.compare(label+"-after",after,expected["after"]);s.compare(label+"-gradient-caps",after_caps,expected["public_gradients_after"])
  s.compare(label+"-gradient-object-identity",[u==v for u,v in zip(before_ids,after_ids)],expected["public_gradient_identity_preserved"])
  s.compare(label+"-leaf-grad-none",after_caps[0]is None,expected["leaf_grad_is_none"])
  rounds.append(dict(round=i+1,actual_status=status,expected_status=wanted,retain_graph=call["retain_graph"],before=prior,after=after,public_gradients_before=before_caps,public_gradients_after=after_caps,actual_gradient_identities_before=before_ids,actual_gradient_identities_after=after_ids,complete_error_owner_rollback=s.events[-1]["whole_owner_equal"]if status else None))
  s.hold_grad(i+1,a)
 s.compare("final",s.snapshot(x,a,y,seed),row["final"]);s.finish()
 report=dict(status="ACTUAL_NEW60_DIFFERS_FROM_FIXED_REFERENCE"if s.differences else"PASS_ACTUAL_NEW60_FIXED_REFERENCE_AND_MODEL",case=spec["index"],source_sha256=SOURCE,native_sha256=IMAGE,pid=s.native.pid,exit_code=s.native.exit_code,frames=s.native.frames,rounds=rounds,differences=s.differences,first_difference=s.differences[0]if s.differences else None,full_physical_owners_captured=True,reference_not_modified=True,native_internal_trial_not_observed=True,all_complete_native_responses_and_owners_match_model=True,model_frames=len(s.events),semantic_error_commits=sum(e["semantic_error_committed"]for e in s.events),ordinary_error_rollbacks=sum(e["status"]!=0 and not e["semantic_error_committed"]for e in s.events))
 p.save(s.directory/"report.json",report);COMPLETE.append(dict(index=spec["index"],status=report["status"],frames=s.native.frames,rounds=len(rounds),differences=len(s.differences),report_sha256=sha((s.directory/"report.json").read_bytes())))
 ALL_DIFFERENCES.extend(dict(case=spec["index"],**z)for z in s.differences)

# BEGIN RETAINTRUE MATH1300 NATIVE60 COMPLETE INVERSE
def _verify_whole_harness_inverse():
 path=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/replay-retaintrue-math1300-native-new60-v1-derivation.json");raw=path.read_bytes();need(sha(raw)=="08488fdc6238a4a380539355f50780ffa7257f3d8beade2e702e1c8a5014a0b2","entire new harness derivation");d=json.loads(raw)
 previous=Path(d["previous_path"]);old=previous.read_bytes();need(sha(old)==d["previous_sha256"],"entire original harness source");text=Path(__file__).read_text()
 a=text.index("# BEGIN RETAINTRUE MATH1300 NATIVE60 COMPLETE INVERSE\n");z=text.index("# END RETAINTRUE MATH1300 NATIVE60 COMPLETE INVERSE\n")+len("# END RETAINTRUE MATH1300 NATIVE60 COMPLETE INVERSE\n");core=text[:a]+text[z:]
 need(core==d["derived_complete_core"]and sha(core.encode())==d["derived_core_sha256"],"entire new source core")
 for e in reversed(d["edits"]):
  need(core.count(e["after"])==e["count"],"whole harness inverse occurrence");core=core.replace(e["after"],e["before"],e["count"])
 need(core.encode()==old,"whole original harness including numerical Owner and budget predicates restored")
 for filename,contents in (("complete-previous-harness.py",old),("whole-new-harness-derivation.json",raw)):
  with (O/filename).open("xb")as f:f.write(contents)
 return [(path,raw),(previous,old)]
# END RETAINTRUE MATH1300 NATIVE60 COMPLETE INVERSE
def main():
 global WIRE,PRELUDE,INITIAL
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,12)and"torch"not in sys.modules,"fixed pure native coordinator")
 O.mkdir(exist_ok=False);(O/"owners").mkdir();started=time.monotonic();p.read(Path(__file__));p.read(PARENT,PARENT_SHA)
 for path,raw in _verify_whole_harness_inverse():need(p.read(path,sha(raw))==raw,"whole new60 native harness inverse")
 parent_O=p.O;p.O=O/"parent-new1296-native-observer-inverse";p.O.mkdir()
 for path,raw in p._verify_whole_harness_inverse():need(p.read(path,sha(raw))==raw,"entire new250 native parent harness inverse")
 p.O=parent_O
 verify_new_observer_inverse();derive_helpers();p.admit_native_error_contract();derive_native_step_response()
 build=json.loads(p.read(BUILD/"report.json","123ab8c281066ecf83679619f451b892be8f5c7767816d39019b6a82a8163972"))
 p.authority(BUILD,"ec21e3f8a8090dd130ef0408803e9bb622decb4241f5273b295a9d73858d9f69","d50c67abd8365c0801727c7ca76ebc6067efe0049b147e09c522e2e848cb32c0","1a26730deb3-10ced-ae27")
 need(build["source_sha256"]==SOURCE and build["native_sha256"]==IMAGE and build["functions"]==1300 and build["all26_complete_cold_objects_match_prior"]is True and build["status"]=="PASS_RETAINTRUE_MATH1300_INDEPENDENT_OWNERS_COLD_BUILD_AND_STACK_ONLY","own independent893e cold binding")
 for path,entry in build["inputs"].items():need(len(p.read(Path(path),entry["sha256"]))==entry["bytes"],"every frozen cold input unchanged")
 p.read(BUILD/"cold/heptatorch",IMAGE);p.read(BUILD/"cold/build.json",build["actual_build_report_sha256"])
 refreport=json.loads(p.read(REF/"report.json","2f97851fc40767fe387528338c37db2a78f21cd5c6a9de749373a88d44c5c327"))
 need(refreport["status"]=="PASS_FIXED_REFERENCE_STUDY_ONLY"and refreport["cases"]==60 and refreport["rounds"]==160 and all(refreport["original_eleven_checks"].values())and refreport["installed_before_members"]==refreport["installed_after_members"]==12567,"actual fresh fixed reference provenance")
 authority=json.loads(p.read(REF/"actual-authority-raw-v1.json","1b0b27635235d20d2061bfbdb40838f8000d9340402e2862fea494c987755d48"))
 status=json.loads(authority["status"]["content"][0]["text"]);output=json.loads(authority["output"]["content"][0]["text"])
 need(status["job_id"]==output["job_id"]=="1a26699fe79-10ced-a719"and status["state"]=="succeeded"and status["exit_code"]==0 and status["output_complete"]is True and status["output_durable"]is True and status["timed_out"]is False,"actual independent reference job")
 for key in("stdout","stderr"):
  q=output[key];raw=bytes.fromhex(q["bytes_hex"]);need(q["offset"]==0 and q["eof"]is True and q["next_offset"]==q["size"]==len(raw)and raw==q["text"].encode()and status["log_bytes"][key]["stored"]==status["log_bytes"][key]["seen"]==len(raw),"whole raw reference output")
 need(output["stderr"]["size"]==0,"empty reference stderr")
 for path,entry in refreport["source_inputs"].items():need(len(p.read(Path(path),entry["sha256"]))==entry["bytes"],"unchanged reference source")
 reference=[json.loads(line)for line in p.read(REF/"observations.jsonl","fbd96777472d872ae0b4e9b46bfc8a8713e20ee29c936189b85d5e28e16837f1").splitlines()]
 cases=json.loads(p.read(REF/"cases.json","64024b95e149349af0999acf57508b584d259c1627f54b01b53509d77c40b495"))
 need(len(reference)==len(cases)==60 and sum(len(x["rounds"])for x in reference)==160 and [x["specification"]for x in reference]==cases,"entire fixed new60/160 reference")
 p.read(B/"targeted-grad-native-draft-v1/reference-study-v1/observations.jsonl","820100aa122ec93e56b44a5b03b5b8dbe80b4357bedddf3e83e48754b18609da")
 WIRE=p.module(R/"tests/integer_tensor_review/wire/protocol.py","7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9","new_retaintrue_fixed_wire")
 p.read(R/"tests/integer_tensor_review/wire/owner_client.py","dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b");need(WIRE.Session.read_exact.__defaults__==(120,),"original Session120 deadline")
 engine=p.module(B/"continuation-inputs/model-rrelu-saved-order-entry-v4.py","9d28371731ef4310ef5c43fe2e86d7da043abbc2ffa19e18555f37bb61a80894","fixed_public_initialization_only")
 transcript=engine.transcript();need(len(transcript)==25,"complete original fixed public transcript");PRELUDE=[]
 for index,(row,request,response)in enumerate(transcript[:17]):PRELUDE.append((index,request,response,p.original_owner(row,"before"),p.original_owner(row,"after"),struct.unpack_from("<Q",response,24)[0]))
 INITIAL=p.original_owner(transcript[17][0],"before");need(len(INITIAL)==699024 and sha(INITIAL)=="68db141a96221458a51bbcb9e5297fd358d0d6652f2077d63e119d2baeb2b10f","complete original public initialization")
 for path,entry in engine.watched.items():need(len(p.read(Path(path),entry["sha256"]))==entry["bytes"],"whole original transcript sources")
 admit_model(reference,INITIAL)
 p.save(O/"admission.json",dict(source_sha256=SOURCE,native_sha256=IMAGE,reference_sha256=refreport["observations_sha256"],cases=60,calls=160,new_cold_started=False,old250_rerun=False,only_public_requests_create_state=True))
 for row in reference:
  run_case(row)
  if len(COMPLETE)%10==0:print(json.dumps(dict(stage="actual-new60-fixed-reference-and-complete-model",completed=len(COMPLETE),different_cases=sum(x["differences"]>0 for x in COMPLETE))),flush=True)
 need(len(COMPLETE)==60 and sum(x["rounds"]for x in COMPLETE)==160,"complete independent native denominator")
 need(sum(x["frames"]for x in COMPLETE)==2736 and ACTUAL_COMMIT_COUNT==58 and ACTUAL_ROLLBACK_COUNT==38 and dict(ACTUAL_STATUS_COUNTS)=={"0":72,"6":48,"10":40},"all actual frame/error transitions and targeted status counts")
 for path,entry in list(p.WATCH.items()):need(len(p.read(Path(path),entry["sha256"]))==entry["bytes"],"all complete reference and source inputs unchanged")
 p.save(O/"owners.json",p.OWNERS);p.save(O/"complete-inputs.json",p.WATCH);p.save(O/"all-differences.json",ALL_DIFFERENCES);p.save(O/"native-response-derivations.json",p.RESPONSE_DERIVATIONS)
 report=dict(status="FAIL_ACTUAL_NEW60_COMPLETE_REFERENCE"if ALL_DIFFERENCES else"PASS_ACTUAL_NEW60_COMPLETE_REFERENCE_AND_MODEL_OWNER_ONLY",source_sha256=SOURCE,native_sha256=IMAGE,cases=60,calls=160,case_results=COMPLETE,different_cases=sum(x["differences"]>0 for x in COMPLETE),difference_count=len(ALL_DIFFERENCES),native_frames=sum(x["frames"]for x in COMPLETE),owners=len(p.OWNERS),all_inputs_unchanged=True,reference_report_sha256=sha((REF/"report.json").read_bytes()),raw_reference_all_fields_preserved=True,complete_cap_fields_compared=True,absolute_addresses_not_cross_process_comparators=True,original250_unchanged=True,new_cold_started=False,interpreter_executed=False,Torch_executed=False,native_internal_pre_rollback_trial_observed=False,broader_qualification_transferred=False,model_frames=1716,public_prelude_frames=1020,semantic_error_commits=ACTUAL_COMMIT_COUNT,ordinary_error_rollbacks=ACTUAL_ROLLBACK_COUNT,targeted_status_counts=dict(ACTUAL_STATUS_COUNTS),all_native_responses_and_before_committed_Owners_equal=True,source_sha256_model_matched=SOURCE,functions=1300,mathematical_case171_historical_parent_failure_preserved=True,mathematical_qualification_claimed=False,seconds=time.monotonic()-started)
 p.save(O/"report.json",report);print(json.dumps({k:report[k]for k in("status","source_sha256","cases","calls","different_cases","difference_count","native_frames","owners","semantic_error_commits","ordinary_error_rollbacks","targeted_status_counts","seconds")}),flush=True)
 need(not ALL_DIFFERENCES and report["different_cases"]==0,"all complete original fixed reference fields and object/storage identities")
if __name__=="__main__":
 try:main()
 except BaseException:
  failure=dict(status="FAIL_RETAINTRUE_NEW60_HARNESS_OR_ACTUAL_NATIVE",traceback=traceback.format_exc(),completed=COMPLETE,native_internal_trial_not_observed=True)
  if ACTIVE is not None:
   failure["case"]=ACTIVE.index
   if p.EVENTS is not None:p.EVENTS.close();p.EVENTS=None
   try:ACTIVE.native.finish();failure["native_exit_code"]=ACTIVE.native.exit_code
   except BaseException:failure["finish_traceback"]=traceback.format_exc()
  if O.exists():
   p.save(O/"failure.json",failure)
   if not(O/"owners.json").exists():p.save(O/"owners.json",p.OWNERS)
   if not(O/"complete-inputs.json").exists():p.save(O/"complete-inputs.json",p.WATCH)
  raise
