#!/usr/bin/env python3
"""Execute real HIA entry for the independent bounded F32 different-edge grad draft."""
import ast,collections,copy,hashlib,importlib.util,json,lzma,re,struct,sys,time,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime"
O=B/"negative-f32-layout-draft-v1/entry-model-v3-exact-public-gradient-fixture"
C=B/"negative-f32-layout-draft-v1/source-v2/targeted-aggregate.hepta";CSHA="ea34c83e869a5899633a01a54719a6e38a6d7e16e6cf2c0d120f7c4d6d6b6f72"
ENGINE=B/"continuation-inputs/model-rrelu-saved-order-entry-v4.py";ENGINE_SHA="9d28371731ef4310ef5c43fe2e86d7da043abbc2ffa19e18555f37bb61a80894"
ALPHA=T/"integrated_activation1119_ssa/alpha.py";ALPHA_SHA="0ca374eb37a893313e7127d73d9934f47ad5e5b9ec648853bd59e1eac147bc80"
def sha(b):return hashlib.sha256(b).hexdigest()
def need(ok,message):
 if not ok:raise AssertionError(message)
def save(p,v):
 with p.open("x")as f:json.dump(v,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def module(p,pin,name):
 raw=p.read_bytes();need(sha(raw)==pin,"entire source identity "+str(p));spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m,raw
def packet(words,payload=b""):
 return b"HTORCH03"+struct.pack("<3Q",1,96+len(payload),0)+struct.pack("<8Q",*words,*([0]*(8-len(words))))+payload
def factory(shape,words,requires=0):
 return packet((1,len(shape),requires,*shape,*([0]*(4-len(shape))),96),struct.pack("<"+"I"*len(words),*words))
def view(h,shape,strides,offset):
 return packet((111,h,96,80),struct.pack("<10Q",len(shape),*shape,*([0]*(4-len(shape))),*strides,*([0]*(4-len(strides))),offset))
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"pure isolated execution")
 O.mkdir(exist_ok=False);started=time.monotonic();stage="complete sources";active=None;done=[]
 try:
  # BEGIN V3 EXACT PUBLIC GRADIENT FIXTURE INVERSE
  _v2=(B/"continuation-inputs/model-negative-f32-full-entry-v2-marker.py").read_bytes()
  need(sha(_v2)=="55e8add2c0840846f0fb389dac017d87065430ebb44b2bbcadce00db6c4681d4","entire original fixture observer")
  _v3d=(B/"negative-f32-layout-draft-v1/model-v3-exact-public-gradient-fixture-derivation.json").read_bytes()
  need(sha(_v3d)=="71d2d55acd9d690134f2013a6493a7851955f0ab11419a9adbdc7c9056471e76","entire fixture-only derivation")
  _v3=Path(__file__).read_text();_begin=_v3.index("\n  # BEGIN V3 EXACT PUBLIC GRADIENT FIXTURE INVERSE\n")+1;_end=_v3.index("\n  # END V3 EXACT PUBLIC GRADIENT FIXTURE INVERSE\n")+len("\n  # END V3 EXACT PUBLIC GRADIENT FIXTURE INVERSE\n")
  _restored=_v3[:_begin]+_v3[_end:];_record=json.loads(_v3d);need(sha(_restored.encode())==_record["derived_core_sha256"],"complete new fixture observer core")
  for _edit in reversed(_record["edits"]):
   need(_restored.count(_edit["after"])==1,"unique full fixture inverse");_restored=_restored.replace(_edit["after"],_edit["before"])
  need(_restored.encode()==_v2,"entire old observer with failed fixture restored")
  (O/"fixture-failed-observer-v2.py").write_bytes(_v2);(O/"fixture-entire-derivation.json").write_bytes(_v3d)
  # END V3 EXACT PUBLIC GRADIENT FIXTURE INVERSE
  # BEGIN V2 NEGATIVE MARKER SOURCE ADMISSION
  _previous=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/model-negative-f32-full-entry-v1.py").read_bytes()
  need(sha(_previous)=="962a97589944a320c8579a99af1fed9cba6a754126364aab163154fdba74c6cc","whole previous failed model source")
  _derivation_bytes=Path("/home/qq/heptatorch-work/20261210-96be4b2d/negative-f32-layout-draft-v1/model-v2-marker-entire-derivation.json").read_bytes()
  need(sha(_derivation_bytes)=="ef9c1eb84dc6c9ca20ec152b92d3d2cf78370a14840062d30575dcc85a46b372","whole exact source-only model derivation")
  _derivation=json.loads(_derivation_bytes);_text=(B/"continuation-inputs/model-negative-f32-full-entry-v2-marker.py").read_text()
  _start=_text.index("\n  # BEGIN V2 NEGATIVE MARKER SOURCE ADMISSION\n")+1;_end=_text.index("\n  # END V2 NEGATIVE MARKER SOURCE ADMISSION\n")+len("\n  # END V2 NEGATIVE MARKER SOURCE ADMISSION\n")
  _inverse=_text[:_start]+_text[_end:]
  need(sha(_inverse.encode())==_derivation["derived_core_sha256"],"entire derived model core")
  for _edit in reversed(_derivation["edits"]):
   need(_inverse.count(_edit["after"])==_edit["count"],"exact complete inverse occurrence");_inverse=_inverse.replace(_edit["after"],_edit["before"])
  need(_inverse.encode()==_previous,"entire original failed model restored without predicate edits")
  (O/"immediate-original-model.py").write_bytes(_previous);(O/"entire-immediate-model-derivation.json").write_bytes(_derivation_bytes)
  # END V2 NEGATIVE MARKER SOURCE ADMISSION
  previous=(B/"continuation-inputs/model-targeted-grad-f32-entry-v5-negative.py").read_bytes()
  need(sha(previous)=="3f5e22f18c3528c33096c8e564706fd4b93e65179cbb3179af090908e555e0fd","entire fixed parent entry observer")
  previous_text=previous.decode();old_session=previous_text[previous_text.index("\n  class Session:\n")+1:previous_text.index("\n  selected=reference\n")+1]
  current=Path(__file__).read_text();new_session=current[current.index("\n  class Session:\n")+1:current.index("\n  # END COMPLETE SHARED SESSION\n")+1]
  need(new_session==old_session,"entire full entry/Owner/public-gradient/capture/release Session class byte identity")
  (O/"original-targeted-entry-observer.py").write_bytes(previous)
  (O/"shared-session.py").write_text(old_session)
  save(O/"shared-observer-derivation.json",dict(original_sha256=sha(previous),whole_Session_byte_identical=True,complete_original_engine_AST_inverse_checked_below=True,additional_physical_Storage_comparison=True,original_negative_reference_unchanged=True))
  m,raw=module(ENGINE,ENGINE_SHA,"targeted_grad_exact_full_entry_engine")
  alpha,araw=module(ALPHA,ALPHA_SHA,"targeted_grad_original_alpha_audit")
  candidate=m.read(C,CSHA);source=json.loads(m.read(B/"targeted-grad-native-draft-v1/source-v1/source-derivation.json","56ade680eb48e4a0717a71a31bfc18887df979bb718c6f8d48bb3d295c944ef1"))
  negative=json.loads(m.read(C.parent/"report.json","33a70afeaa21df9baff333b5e8818849324f9408f7f6d38928bb89025df1ad7a"))
  need(negative["results"]["targeted"]["source_sha256"]==CSHA and negative["results"]["targeted"]["functions"]==1251,"exact independent Neg composed identity")
  original_target=m.read(C.parent/"targeted-parent-aggregate.hepta","4f8345aee4dee0ab8f533a14ff301cf0237a6548d936a264da6828ec30dc5619")
  negative_added=["negative_layout_previous_unary","negative_layout_previous_incoming_describe","native_f32_negative_preserve","native_negative_incoming_layout"]
  suffix=b"".join(m.read(C.parent/"additions"/(n+".hepta"),negative["results"]["targeted"]["added"][n]["sha256"])for n in negative_added)
  need(candidate.endswith(suffix),"complete four independently derived function bodies")
  recovered=candidate[:-len(suffix)]
  for name in reversed(["unary","to_original_incoming_describe","scalar_previous_incoming_mark_preserve_targets"]):
   a=(C.parent/"after"/(name+".hepta")).read_bytes();b=(C.parent/"before"/(name+".hepta")).read_bytes()
   m.read(C.parent/"after"/(name+".hepta"),sha(a));m.read(C.parent/"before"/(name+".hepta"),sha(b))
   need(recovered.count(a)==1,"unique full changed function inverse");recovered=recovered.replace(a,b,1)
  need(recovered==original_target,"entire original targeted HIA restored; no other function body changed")
  save(O/"negative-composition-inverse.json",dict(original_sha256=sha(original_target),current_sha256=CSHA,whole_parent_bytes_restored=True,changed=negative["results"]["targeted"]["changed"],added=negative_added,original_numerical_and_public_gradient_predicates_unchanged=True,native_executed=False))
  bodies={z[1].decode():z[0]for z in re.finditer(rb"^fn (\w+)\(.*?^end\n",candidate,re.M|re.S)};need(len(bodies)==1251,"exact full candidate count")
  signatures=alpha.signature_table(bodies);audits=[]
  for name in ["command",*sorted(source["added"]),"unary","to_original_incoming_describe","scalar_previous_incoming_mark_preserve_targets",*negative_added]:
   result=alpha.audit(bodies[name],signatures,True);parsed=alpha.parse(bodies[name],signatures)
   need(max(len(b["parameters"])for b in parsed["blocks"])<=16,"original block parameter limit")
   audits.append(result)
  save(O/"complete-new-function-SSA-and-ABI.json",dict(status="PASS_COMPLETE_FUNCTION_SOURCE_AUDIT_ONLY",source_sha256=CSHA,functions=1251,audits=audits,whole_program_parser_not_executed_due_preserved_parent_draft_separator_issue=True))
  original=next(n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)and n.name=="make_engine");changed=copy.deepcopy(original)
  need([a.arg for a in changed.args.args]==["raw","before","request","O"],"complete original engine signature");changed.args.args.append(ast.arg(arg="expected_functions"))
  sites=[n for n in ast.walk(changed)if isinstance(n,ast.Compare)and ast.unparse(n)=="len(bodies) == 1177"];need(len(sites)==1,"single original function admission");sites[0].comparators[0]=ast.Name(id="expected_functions",ctx=ast.Load())
  inverse=copy.deepcopy(changed);inverse.args.args.pop();sites=[n for n in ast.walk(inverse)if isinstance(n,ast.Compare)and ast.unparse(n)=="len(bodies) == expected_functions"];need(len(sites)==1,"single inverse admission");sites[0].comparators[0]=ast.Constant(value=1177)
  need(ast.dump(inverse,include_attributes=False)==ast.dump(original,include_attributes=False),"entire original engine AST inverse")
  exec(compile(ast.fix_missing_locations(ast.Module(body=[changed],type_ignores=[])),str(O/"derived-make-engine.py"),"exec"),m.__dict__)
  (O/"engine-original.py").write_bytes(raw);(O/"derived-make-engine.py").write_text(ast.unparse(ast.fix_missing_locations(changed))+"\n")
  save(O/"engine-derivation.json",dict(original_sha256=ENGINE_SHA,complete_original_function_AST_inverse=True,only_change="mandatory explicit exact expected_functions",original_memory_arithmetic_allocation_release_and_control_flow_unchanged=True,per_function_block_budget_1000000_unchanged=True,whole_native_OS_rollback_not_claimed=True))
  refraw=m.read(B/"negative-f32-layout-draft-v1/reference-v1/observations.jsonl","19711c5a2231496e794d7631404ddd641141f154cd905e27def77a974d09ed10")
  reference=[json.loads(l)for l in refraw.splitlines()];need(len(reference)==290,"complete new fixed Neg reference denominator")
  transcript=m.transcript();before=m.owner(transcript[17][0],"before");template=transcript[17][1]
  class Session:
   def __init__(self,label):
    self.d=O/label;self.d.mkdir();self.e=m.make_engine(candidate,before,template,self.d,1251);self.handles=collections.Counter();self.frames=[];self.captures=0;self.protected_nodes=[];self.protection_checks=0
   def run(self,n,*a):return self.e["run"](n,list(a),None)
   def node(self,h):
    n=self.run("public_node",1,h);need(n>0,"actual public Tensor handle");return n
   def w(self,n,at):return self.run("getw",1,self.run("dptr",1,n)+at)
   def frame(self,label,words,payload=b"",expected=None):
    nonlocal active,stage
    active=self.e;stage=self.d.name+"/"+label;req=packet(words,payload);regions=self.protected_regions()if words[0]==142 else[];pre=bytes(self.e["buffers"][1]);response=m.run_entry(self.e,req);trial=bytes(self.e["buffers"][1]);status=m.status(response)
    stem="%04d-%s"%(len(self.frames),label)
    for suffix,data in (("request.bin",req),("response.bin",response),("before-owner.bin",pre),("trial-owner.bin",trial)):
     if "owner" in suffix:
      packed=lzma.compress(data,preset=1);need(lzma.decompress(packed)==data,"complete Owner compression roundtrip");(self.d/(stem+"."+suffix+".xz")).write_bytes(packed)
     else:(self.d/(stem+"."+suffix)).write_bytes(data)
    checks=[dict(label=n,offset=a,bytes=len(raw),before_sha256=sha(raw),trial_sha256=sha(trial[a:a+len(raw)]),equal=trial[a:a+len(raw)]==raw)for n,a,raw in regions]
    if checks:
     save(self.d/(stem+".public-gradient-protection.json"),dict(checked_before_any_modeled_rollback=True,regions=checks));self.protection_checks+=len(checks)
     need(all(z["equal"]for z in checks),"public gradient bindings, full descriptors, Storage, Version and data unchanged in actual HIA trial before any modeled rollback")
    if expected is not None:need(status==expected,"exact HIA response status "+stage+" actual "+str(status)+" expected "+str(expected))
    if status:self.e["buffers"][1]=bytearray(pre)
    self.frames.append(dict(label=label,status=status,request_sha256=sha(req),response_sha256=sha(response),before_owner_sha256=sha(pre),trial_owner_sha256=sha(trial),committed_model_owner_sha256=sha(self.e["buffers"][1]),OS_transaction_rollback_not_claimed=True))
    return response
   def tensor(self,label,words,payload=b""):
    h=m.value(self.frame(label,words,payload,0));need(h>0,"actual new public Tensor");self.handles[h]+=1;return h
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
    need(self.handles[h]>0,"one actually owned public reference released");self.frame(label,(41,h),expected=0);self.handles[h]-=1
   def cap(self,h):
    if h is None:return None
    return self.cap_node(self.node(h))
   def cap_node(self,n):
    rank=self.w(n,0);count=self.w(n,8);need(rank<=4 and self.w(n,576)==0,"bounded F32 capture")
    shape=[self.w(n,96+8*i)for i in range(rank)];strides=[self.w(n,128+8*i)for i in range(rank)];words=[]
    for flat in range(count):
     rest=flat;at=0
     for i in range(rank-1,-1,-1):at+=(rest%shape[i])*strides[i];rest//=shape[i]
     words.append(self.run("get4",1,self.w(n,16)+4*at))
    return dict(shape=shape,strides=strides,offset=self.w(n,232)//4,version=self.run("tversion",1,n),dtype="torch.float32",requires_grad=bool(self.w(n,32)),words=words)
   def equal(self,h,expected,label):
    actual=self.cap(h);wanted=None if expected is None else{k:expected[k]for k in actual}
    if actual!=wanted:save(self.d/(label+"-difference.json"),dict(actual=actual,expected=wanted,entire_original_reference=expected))
    need(actual==wanted,"complete logical words and directly observed Tensor metadata "+self.d.name+"/"+label);self.captures+=1
   def grad_state(self,h):
    n=self.node(h);present=self.w(n,360);bound=self.w(n,384);generation=self.w(n,392)
    return dict(present=present,binding=bound,generation=generation,descriptor=None if not bound else[self.w(bound,i*8)for i in range(84)],tensor=None if not bound else self.cap_node(bound))
   def protected_regions(self):
    data=bytes(self.e["buffers"][1]);regions=[]
    def region(label,at,n):
     need(type(at)is int and 0<=at<=len(data)and 0<=n<=len(data)-at,"entire protected physical extent");regions.append((label,at,data[at:at+n]))
    def physical(at):return self.run("object_address",1,at)
    slots=struct.unpack_from("<Q",data,139264+16)[0]
    for j,n in enumerate(self.protected_nodes):
     p=physical(self.run("dptr",1,n))
     for at in (360,384,392):region("target-%d-field-%d"%(j,at),p+at,8)
     bound=struct.unpack_from("<Q",data,p+384)[0]
     if not bound:continue
     gp=physical(self.run("dptr",1,bound));region("gradient-%d-full-node"%j,gp,672)
     for offset,kind in((216,2),(224,3)):
      token=struct.unpack_from("<Q",data,gp+offset)[0];slot=token&0xffffff
      need(token>>24&255==kind and 0<slot<=slots,"protected typed row identity")
      rp=139264+128+((kind-1)*slots+slot-1)*64;region("gradient-%d-kind-%d-row"%(j,kind),rp,64)
      if kind==2:
       at,size=struct.unpack_from("<2Q",data,rp+16);region("gradient-%d-whole-storage"%j,physical((1<<63)+at),size)
    return regions
   def end(self):
    self.frame("audit-before-release",(53,),expected=0)
    for h in sorted(self.handles):
     for i in range(self.handles[h]):self.drop("cleanup-%d-%d"%(h,i),h)
    self.frame("audit-after-release",(53,),expected=0)
    save(self.d/"report.json",dict(status="PASS_PURE_BOUNDED_CASE_ONLY",frames=self.frames,capture_checks=self.captures,raw_trial_public_gradient_region_checks=self.protection_checks,engine=m.engine_record(self.e),native_executed=False))
    done.append(dict(case=self.d.name,frames=len(self.frames),capture_checks=self.captures,report_sha256=sha((self.d/"report.json").read_bytes())))

  # END COMPLETE SHARED SESSION
  def full_storage(s,h,expected,label):
   data=bytes(s.e["buffers"][1]);n=s.node(h);token=s.w(n,216);slot=token&0xffffff;kind=(token>>24)&255
   slots=struct.unpack_from("<Q",data,139264+16)[0];need(kind==2 and 0<slot<=slots,"actual Storage kind and slot")
   rp=139264+128+((kind-1)*slots+slot-1)*64;at,size=struct.unpack_from("<2Q",data,rp+16)
   address=s.run("object_address",1,(1<<63)+at);need(0<=address<=len(data)and 0<=size<=len(data)-address,"entire physical Storage extent")
   actual=dict(storage_bytes=size,physical_hex=data[address:address+size].hex());wanted={k:expected[k]for k in actual}
   if actual!=wanted:save(s.d/(label+"-storage-difference.json"),dict(actual=actual,expected=wanted))
   need(actual==wanted,"whole physical Storage exactly matches original "+label);return actual
  failed=[];events=[]
  for row in reference:
   spec=row["specification"];s=Session("case-%04d"%spec["index"]);observed=[]
   try:
    def make(label,g,words,requires=False):
     return s.shaped(label,dict(shape=g["shape"],strides=g["strides"],seed_strides=g["strides"],offset=g["offset"]),words,requires)
    x=make("input",spec["input_geometry"],spec["input_words"],True);seed=make("seed",spec["seed_geometry"],spec["seed_words"]);y=s.tensor("negative",(3,6,x))
    g=row["public_gradient"];gradient_storage=bytes.fromhex(g["physical_hex"])
    need(len(gradient_storage)==g["storage_bytes"]and len(gradient_storage)%4==0,"entire fixed reference public gradient Storage")
    gradient_words=list(struct.unpack("<"+"I"*(len(gradient_storage)//4),gradient_storage))
    req=factory([len(gradient_words)],gradient_words);gradient_base=s.tensor("existing-gradient-storage",struct.unpack("<8Q",req[32:96]),req[96:])
    req=view(gradient_base,g["shape"],g["strides"],g["offset"]);gradient_view=s.tensor("existing-gradient-view",struct.unpack("<8Q",req[32:96]),req[96:])
    gh=s.tensor("existing-gradient-detach",(19,gradient_view));s.drop("existing-gradient-drop-view",gradient_view);s.drop("existing-gradient-drop-storage",gradient_base)
    s.frame("assign-existing-gradient",(92,x,gh),expected=0)
    for h,k in((x,"input"),(seed,"seed"),(y,"output"),(gh,"public_gradient")):
     s.equal(h,row[k],"initial-"+k);full_storage(s,h,row[k],"initial-"+k)
    save(s.d/"complete-original-reference.json",row);protected=s.grad_state(x);s.protected_nodes=[s.node(x)];held=None
    for index,wanted in enumerate(row["rounds"]):
     response=s.frame("negative-direct-grad-%d"%(index+1),(142,y,seed,x,0,1,int(wanted["retain_graph"]),0),expected=0)
     need(len(response)==72,"one complete owned public Tensor payload");h=struct.unpack_from("<Q",response,64)[0];need(m.value(response)==h,"nonowning header value repeats payload");s.handles[h]+=1
     s.equal(h,wanted["result"],"round-%d-gradient"%(index+1));full_storage(s,h,wanted["result"],"round-%d-gradient"%(index+1))
     need((h==seed)==wanted["is_seed"],"original seed object alias")
     need((s.w(s.node(h),216)==s.w(s.node(seed),216))==wanted["shares_seed_storage"],"original physical seed Storage alias")
     need(s.grad_state(x)==protected and wanted["public_grad_is_original"],"complete public gradient bindings/metadata/content unchanged")
     s.equal(gh,wanted["public_gradient_after"],"round-%d-existing-gradient"%(index+1));full_storage(s,gh,wanted["public_gradient_after"],"round-%d-existing-gradient"%(index+1))
     s.equal(x,wanted["input_after"],"round-%d-input"%(index+1));s.equal(seed,wanted["seed_after"],"round-%d-seed"%(index+1))
     if held is not None:
      need((h==held)==wanted["same_object_as_first"],"repeat gradient object identity")
      s.equal(held,wanted["held_first_result"],"round-%d-held-gradient"%(index+1));full_storage(s,held,wanted["held_first_result"],"round-%d-held-gradient"%(index+1))
     else:held=h
     observed.append(dict(round=index+1,result=h,words_compared=len(wanted["result"]["words"]),whole_physical_storage_equal=True,raw_public_gradient_protected=True))
    save(s.d/"observations.json",dict(specification=spec,rounds=observed));s.end()
    events.append(dict(index=spec["index"],status="PASS_EXACT_NEGATIVE_MODEL_CASE",rounds=observed))
   except BaseException as exc:
    raw_failure=bytes(s.e["buffers"][1]);(s.d/"failure-owner.bin.xz").write_bytes(lzma.compress(raw_failure,preset=1))
    fail=dict(index=spec["index"],stage=stage,exception_type=type(exc).__name__,exception=str(exc),traceback=traceback.format_exc(),rounds=observed,frames=s.frames,whole_failure_owner_sha256=sha(raw_failure),engine=m.engine_record(s.e),native_executed=False)
    save(s.d/"failure.json",fail);failed.append(dict(index=spec["index"],stage=stage,error=str(exc),failure_sha256=sha((s.d/"failure.json").read_bytes())))
    events.append(dict(index=spec["index"],status="FAIL_EXACT_NEGATIVE_MODEL_CASE",rounds=observed))
   if len(events)%10==0:print(json.dumps(dict(stage="exact-negative-entry-census",completed=len(events),passed=len(done),failed=len(failed))),flush=True)
  save(O/"all-case-results.json",dict(original_reference_cases=290,original_reference_rounds=870,cases=events,failures=failed))
  for path,info in list(m.watched.items()):m.read(path,info["sha256"])
  report=dict(status="COMPLETED_ALL_NEGATIVE_MODEL_CASES_WITH_FAILURES"if failed else"PASS_ALL_NEGATIVE_FULL_ENTRY_SOURCE_MODEL_ONLY",source_sha256=CSHA,functions=1251,standalone_negative_source_sha256="d2e8dac716b683858138388a46c93093fc6b1c369750fb746565194667eb8ede",reference_sha256=sha(refraw),original_reference_cases=290,original_reference_rounds=870,actual_successful_rounds=sum(len(r["rounds"])for r in events),forward_words=sum(len(r["output"]["words"])for r in reference),direct_gradient_reference_words=sum(len(z["result"]["words"])for r in reference for z in r["rounds"]),cases=done,failures=failed,all_case_inputs_and_expectations_unchanged=True,full_physical_Storage_compared=True,not_directly_observed_reference_fields=["is_leaf","is_view","base_is_none"],OS_transaction_rollback_not_claimed=True,native_executed=False,compiler_executed=False,Torch_executed=False,complete_inputs=m.watched,seconds=time.monotonic()-started)
  save(O/"report.json",report);print(json.dumps(dict(status=report["status"],cases=len(done),failures=len(failed),actual_successful_rounds=report["actual_successful_rounds"],report_sha256=sha((O/"report.json").read_bytes()))),flush=True)
 except BaseException:
  if active is not None:(O/"failure-owner.bin").write_bytes(active["buffers"][1]);save(O/"failure-engine.json",m.engine_record(active))
  save(O/"failure.json",dict(status="FAIL_NEGATIVE_MODEL_HARNESS",stage=stage,completed=done,traceback=traceback.format_exc(),native_executed=False));raise
if __name__=="__main__":main()
