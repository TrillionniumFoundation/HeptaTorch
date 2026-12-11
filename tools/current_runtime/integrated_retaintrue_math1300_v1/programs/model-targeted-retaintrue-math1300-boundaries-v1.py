#!/usr/bin/env python3
"""Actual HIA guards, four frozen Saved-error sequences and other-error boundaries."""
import ast,copy,hashlib,importlib.util,json,lzma,stat,struct,sys,time,traceback
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
S=B/"integrated-retaintrue-math1300-draft-v1/source-v1"
O=B/"integrated-retaintrue-math1300-draft-v1/boundaries-v1"
M=B/"targeted-grad-intermediate-draft-v1/model-v1"
SOURCE="3b747a4575a14809a43025ceafa3b87330a9b60bd93ea316f493af0901cb9d79"
ENGINE=B/"continuation-inputs/model-rrelu-saved-order-entry-v4.py"
ENGINE_SHA="9d28371731ef4310ef5c43fe2e86d7da043abbc2ffa19e18555f37bb61a80894"
MAGIC=0x5447534156454431
WATCH={}
def sha(b):return hashlib.sha256(b).hexdigest()
def need(ok,why):
 if not ok:raise AssertionError(why)
def read(p,pin=None):
 p=Path(p);a=p.lstat();raw=p.read_bytes();z=p.lstat();sig=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_nlink,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
 need(p.resolve(strict=True)==p and stat.S_ISREG(a.st_mode)and a.st_nlink==1 and sig(a)==sig(z)and len(raw)==a.st_size,"stable complete input "+str(p))
 need(pin is None or sha(raw)==pin,"whole input SHA "+str(p));need(p not in WATCH or WATCH[p]==raw,"unchanged input");WATCH[p]=raw;return raw
def write(p,raw):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(raw)
 return dict(path=str(p),bytes=len(raw),sha256=sha(raw))
def save(p,v):return write(p,(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
def packet(words,payload=b""):
 return b"HTORCH03"+struct.pack("<3Q",1,96+len(payload),0)+struct.pack("<8Q",*words,*([0]*(8-len(words))))+payload
def engine_module(directory):
 raw=read(ENGINE,ENGINE_SHA);spec=importlib.util.spec_from_file_location("actual_saved_exception_full_entry_engine",ENGINE);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;exec(compile(raw,str(ENGINE),"exec",dont_inherit=True,optimize=0),m.__dict__)
 original=next(x for x in ast.parse(raw).body if isinstance(x,ast.FunctionDef)and x.name=="make_engine");new=copy.deepcopy(original)
 need([a.arg for a in new.args.args]==["raw","before","request","O"],"whole original engine signature");new.args.args.append(ast.arg(arg="expected_functions"))
 sites=[x for x in ast.walk(new)if isinstance(x,ast.Compare)and ast.unparse(x)=="len(bodies) == 1177"];need(len(sites)==1,"exact original count site");sites[0].comparators[0]=ast.Name(id="expected_functions",ctx=ast.Load())
 inverse=copy.deepcopy(new);inverse.args.args.pop();sites=[x for x in ast.walk(inverse)if isinstance(x,ast.Compare)and ast.unparse(x)=="len(bodies) == expected_functions"];need(len(sites)==1,"inverse count");sites[0].comparators[0]=ast.Constant(value=1177)
 need(ast.dump(inverse,include_attributes=False)==ast.dump(original,include_attributes=False),"entire original engine AST inverse")
 exec(compile(ast.fix_missing_locations(ast.Module(body=[new],type_ignores=[])),str(directory/"derived-engine.py"),"exec"),m.__dict__)
 write(directory/"complete-original-engine.py",raw);write(directory/"derived-engine.py",(ast.unparse(ast.fix_missing_locations(new))+"\n").encode())
 return m
def finish_attempt(e,request,direct_response,before):
 """Actual HIA guards/header/reply decide; OS allocation/transaction is not modeled."""
 run=lambda n,*a:e["run"](n,list(a),None)
 raw_trial=bytes(e["buffers"][1]);direct_status=struct.unpack_from("<Q",direct_response,24)[0]if len(direct_response)>=32 else None
 semantic=run("native_targeted_grad_commit_error",3,2,len(direct_response))
 checked_header=None;committed=False;response=direct_response
 if semantic:
  need(semantic in(6,10)and direct_status==0,"only exact semantic marker status")
  checked_header=run("state_header",1);need(bytes(e["buffers"][1])==raw_trial,"state_header is read-only")
  status=semantic if checked_header==0 else checked_header
  length=run("reply_error",2,status);need(length==32,"entire original error-response extent")
  response=bytes(e["buffers"][2][:length]);committed=checked_header==0
 elif direct_status not in(None,0):
  length=run("reply_error",2,direct_status);need(length==32,"ordinary original reply_error32")
  response=bytes(e["buffers"][2][:length]);committed=False
 elif direct_status==0:committed=True
 if not committed:e["buffers"][1]=bytearray(before)
 need(not any(e["read_loans"].values()),"all actual read borrows ended")
 status=struct.unpack_from("<Q",response,24)[0]if len(response)>=32 else None
 return dict(response=response,direct_response=direct_response,status=status,direct_status=direct_status,semantic_status=semantic,state_header_before_commit=checked_header,semantic_error_committed=bool(semantic and committed),committed=committed,trial_owner=raw_trial,committed_owner=bytes(e["buffers"][1]),rollback_exact=(bytes(e["buffers"][1])==before if not committed else None))
def attempt(e,request):
 before=bytes(e["buffers"][1]);e["buffers"][3]=bytearray(request)
 need(e["run"]("native_targeted_grad_error_clear_reply",[2],None)==1,"actual explicit pre-attempt reply clear")
 count=e["run"]("entry",[3,2,1,4],None)
 need(type(count)is int and 0<=count<=len(e["buffers"][2]),"actual full entry output bound")
 return finish_attempt(e,request,bytes(e["buffers"][2][:count]),before)
def capture_attempt(directory,label,request,before,result):
 items={}
 for suffix,raw in(("request.bin",request),("direct-entry-response.bin",result["direct_response"]),("response.bin",result["response"]),("before-owner.bin",before),("trial-owner.bin",result["trial_owner"]),("committed-owner.bin",result["committed_owner"])):
  if "owner" in suffix:
   packed=lzma.compress(raw,preset=1);need(lzma.decompress(packed)==raw,"entire Owner compression inverse");row=write(directory/(label+"."+suffix+".xz"),packed);row.update(uncompressed_bytes=len(raw),uncompressed_sha256=sha(raw))
  else:row=write(directory/(label+"."+suffix),raw)
  items[suffix]=row
 return dict(label=label,files=items,**{k:v for k,v in result.items()if k not in("response","direct_response","trial_owner","committed_owner")})

def extra_retention_boundaries(engine,candidate,before,request,directory):
 """Actual HIA direct guard and whole-entry checks; artificial marker tables are not execution credit."""
 extra=directory/"retaintrue-extra";extra.mkdir();e=engine.make_engine(candidate,before,request,extra,1300);run=lambda n,*a:e["run"](n,list(a),None);fresh=[]
 for prior in(1,2,(1<<64)-1):
  context=run("native_targeted_grad_context_alloc",1);hold=run("getw",1,80)
  need(context>0 and hold>0 and run("getw",1,context+72)==run("getw",1,context+80)==0,"actual fresh context starts both markers zero")
  run("memory_fill",1,context,64,0);run("putw",1,context+72,6);run("putw",1,context+80,prior)
  need(run("native_targeted_grad_error_dispose",1,context,hold)==1 and run("getw",1,0)==0,"real prior-context disposal")
  next_context=run("native_targeted_grad_context_alloc",1);next_hold=run("getw",1,80)
  actual=[run("getw",1,next_context+off)for off in(72,80)]
  need(actual==[0,0],"ctx72/ctx80 never inherited across real allocations")
  run("memory_fill",1,next_context,64,0);need(run("native_targeted_grad_error_dispose",1,next_context,next_hold)==1,"real reset context cleanup")
  fresh.append(dict(prior_effect_marker=prior,prior_context=context,new_context=next_context,new_markers=actual,owner_sha256=sha(e["buffers"][1])))
 eligibility=[];e=engine.make_engine(candidate,before,request,extra,1300);run=lambda n,*a:e["run"](n,list(a),None)
 context=run("native_targeted_grad_context_alloc",1);hold=run("getw",1,80);run("memory_fill",1,context,64,0);base=bytes(e["buffers"][1])
 for retain in(0,1,2,(1<<64)-1):
  req=bytearray(request);struct.pack_into("<Q",req,80,retain);e["buffers"][3]=req
  for status in(0,3,6,7,9,10):
   for marker in(0,1,2,(1<<64)-1):
    e["buffers"][1]=bytearray(base);run("putw",1,context+72,status);run("putw",1,context+80,marker);pre=bytes(e["buffers"][1])
    value=run("native_targeted_grad_error_eligible",1,3,32,32,context,status);wanted=int(retain<=1 and status in(6,10)and marker==1)
    need(value==wanted and bytes(e["buffers"][1])==pre,"actual error eligibility status/effect/retention conjunction")
    eligibility.append(dict(retain=retain,status=status,effect_marker=marker,actual=value,expected=wanted,owner_unchanged=True))
 e["buffers"][1]=bytearray(base);run("putw",1,context+72,6);run("putw",1,context+80,1)
 for dirty in(3,9):
  e["buffers"][3]=bytearray(request);run("putw",1,0,dirty);pre=bytes(e["buffers"][1])
  need(run("native_targeted_grad_error_eligible",1,3,32,32,context,6)==0 and bytes(e["buffers"][1])==pre,"unclean HIA state cannot commit effects")
 run("putw",1,0,0);need(run("native_targeted_grad_error_dispose",1,context,hold)==1,"eligible-table real context cleanup")
 nr=B/"integrated-retaintrue-math1300-draft-v1/new60-model-v1"
 report=json.loads(read(nr/"report.json","be6ba6b2b635c0ce51924fea98d929ae30d491f0bab373a65e480c8cf97df22c"))
 need(report["source_sha256"]==SOURCE and report["completed_cases"]==60 and report["actual_recorded_calls"]==160 and not report["failures"]and report["different_cases"]==0,"actual complete new60 own-source model evidence")
 chosen={}
 for row in report["case_results"]:
  case=nr/("case-%04d"%row["index"]);comparison=json.loads(read(case/"comparison.json",row["report_sha256"]));physical=json.loads(read(case/"report.json"))
  for index,frame in enumerate(physical["frames"]):
   if frame["label"].endswith("-targeted")and frame["status"]in(6,10):
    key=(frame["status"],frame["semantic_error_committed"])
    if key not in chosen:chosen[key]=(case,index,frame,comparison)
 need(set(chosen)=={(6,True),(10,False),(10,True)},"actual fixed new60 has48 Saved6 hooks, Saved10 with and without effects; no-effect Saved6 stays covered by four original sequences")
 save(extra/"fixed-new60-selected-frame-census.json",{str(k):dict(case=str(v[0]),frame=v[2])for k,v in chosen.items()})
 actual=[]
 for (status,committed),(case,index,frame,comparison)in sorted(chosen.items()):
  stem="%04d-%s"%(index,frame["label"]);req=read(case/(stem+".request.bin"),frame["request_sha256"]);pre=lzma.decompress(read(case/(stem+".before-owner.bin.xz")));need(sha(pre)==frame["before_owner_sha256"],"whole actual initialized before Owner")
  sub=extra/("actual-status-%d-effect-%d"%(status,committed));sub.mkdir();eng=engine.make_engine(candidate,pre,req,sub,1300);result=attempt(eng,req)
  captured=capture_attempt(sub,"original-single142",req,pre,result);need(result["status"]==status and result["semantic_error_committed"]==committed,"real full entry actual effect classification")
  need(sha(result["response"])==frame["response_sha256"]and sha(result["trial_owner"])==frame["trial_owner_sha256"]and sha(result["committed_owner"])==frame["committed_model_owner_sha256"],"entire original new60 model physical replay")
  calls=engine.engine_record(eng)["calls"];retain=struct.unpack_from("<Q",req,80)[0];need(retain==1 and calls.get("native_targeted_grad_release_saved",0)==0,"retainTrue executes no Saved release")
  need(calls.get("native_targeted_grad_context_alloc",0)==1,"one actual fresh context for each single142")
  if committed:
   need(calls.get("native_targeted_grad_retained_apply",0)>0 and calls.get("retained_apply",0)>0 and calls.get("native_targeted_grad_error_dispose",0)==1,"actual retained hook and full cleanup precede semantic commit")
  else:need(result["committed_owner"]==pre,"Saved failure with no hook effect rolls back full Owner")
  actual.append(dict(status=status,real_effect=committed,source_case=case.name,source_frame=frame["label"],frame=captured,actual_calls=calls))
  q=list(struct.unpack("<8Q",req[32:96]))
  if committed:
   for name,field,value in(("retain2",6,2),("retainMax",6,(1<<64)-1),("flags1",7,1),("targets0",5,0),("targets3",5,3)):
    words=list(q);words[field]=value;bad=packet(words);eng=engine.make_engine(candidate,pre,bad,sub,1300);r=attempt(eng,bad)
    need(r["status"]==7 and not r["semantic_error_committed"]and r["committed_owner"]==pre,"actual unsupported domain unchanged whole rollback "+name)
    actual.append(dict(status=status,real_effect=False,negative=name,frame=capture_attempt(sub,name,bad,pre,r)))
   for name,bad in(("two142",b"HTORCH03"+struct.pack("<3Q",2,160,0)+req[32:96]*2),("metadata142",b"HTORCH03"+struct.pack("<3Q",2,160,0)+struct.pack("<8Q",13,q[1],0,0,0,0,0,0)+req[32:96])):
    eng=engine.make_engine(candidate,pre,bad,sub,1300);r=attempt(eng,bad)
    need(r["status"]==status and not r["semantic_error_committed"]and r["committed_owner"]==pre,"actual multi-command error preserves whole transaction rollback "+name)
    actual.append(dict(status=status,real_effect=False,negative=name,frame=capture_attempt(sub,name,bad,pre,r)))
 save(extra/"report.json",dict(status="PASS_ACTUAL_HIA_RETAINTRUE_CONTEXT_AND_ERROR_BOUNDARIES_ONLY",fresh_context_checks=fresh,eligibility_table=eligibility,eligibility_table_is_artificial_guard_fixture_not_effect_execution=True,real_entry_cases=actual,all_real_effect_cases_have_actual_retained_hook_and_no_saved_release=True,only_single142_flags0_saved6or10_and_clean_state_can_commit=True,native_executed=False))
 return dict(report_sha256=sha((extra/"report.json").read_bytes()),fresh_contexts=len(fresh),eligibility_checks=len(eligibility)+2,real_entry_cases=len(actual))

# BEGIN RETAINTRUE MATH1300 BOUNDARY COMPLETE INVERSE
def _verify_whole_harness_inverse():
 path=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/model-targeted-retaintrue-math1300-boundaries-v1-derivation.json");raw=path.read_bytes();need(sha(raw)=="5d3229db2c29aca331b7e31e4be7b87a4497d27d9ec6955a23e0fbbdf66d6df2","entire new harness derivation");d=json.loads(raw)
 previous=Path(d["previous_path"]);old=previous.read_bytes();need(sha(old)==d["previous_sha256"],"entire original harness source");text=Path(__file__).read_text()
 a=text.index("# BEGIN RETAINTRUE MATH1300 BOUNDARY COMPLETE INVERSE\n");z=text.index("# END RETAINTRUE MATH1300 BOUNDARY COMPLETE INVERSE\n")+len("# END RETAINTRUE MATH1300 BOUNDARY COMPLETE INVERSE\n");core=text[:a]+text[z:]
 need(core==d["derived_complete_core"]and sha(core.encode())==d["derived_core_sha256"],"entire new source core")
 for e in reversed(d["edits"]):
  need(core.count(e["after"])==e["count"],"whole harness inverse occurrence");core=core.replace(e["after"],e["before"],e["count"])
 need(core.encode()==old,"whole original harness including numerical Owner and budget predicates restored")
 for filename,contents in (("complete-previous-harness.py",old),("whole-new-harness-derivation.json",raw)):
  with (O/filename).open("xb")as f:f.write(contents)
 return [(path,raw),(previous,old)]
# END RETAINTRUE MATH1300 BOUNDARY COMPLETE INVERSE
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,12),"fixed isolated Python")
 O.mkdir(exist_ok=False)
 for path,raw in _verify_whole_harness_inverse():need(read(path,sha(raw))==raw,"whole boundary harness inverse")
 # BEGIN RETAINTRUE BOUNDARY WHOLE INVERSE
 rr=read(Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/model-targeted-retaintrue-boundaries-v3-derivation.json"),"0653ca53391de0c1b427971f5a1af72366e5c52f79a6a112f297248e81d9bdde");dd=json.loads(rr);pp=read(Path(dd["previous_path"]),dd["previous_sha256"]);tt=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/model-targeted-retaintrue-boundaries-v3.py").read_text()
 aa=tt.index("\n # BEGIN RETAINTRUE BOUNDARY WHOLE INVERSE\n")+1;zz=tt.index("\n # END RETAINTRUE BOUNDARY WHOLE INVERSE\n")+len("\n # END RETAINTRUE BOUNDARY WHOLE INVERSE\n");cc=tt[:aa]+tt[zz:]
 need(cc==dd["derived_complete_core"]and sha(cc.encode())==dd["derived_core_sha256"],"complete new boundary harness core")
 ii=cc
 for ee in reversed(dd["edits"]):
  need(ii.count(ee["after"])==ee["count"],"whole original boundary inverse occurrence");ii=ii.replace(ee["after"],ee["before"],ee["count"])
 need(ii.encode()==pp,"entire old four Saved sequences, guard, reference, cleanup, other errors and real HIA interpreter boundary restored")
 write(O/"complete-original-boundary-model.py",pp);write(O/"complete-boundary-derivation.json",rr)
 # END RETAINTRUE BOUNDARY WHOLE INVERSE
 read(Path(__file__).resolve());started=time.monotonic();helper_path=Path("/home/qq/heptatorch-work/20261210-96be4b2d/continuation-inputs/model-targeted-retaintrue-math1300-new60-v1.py");helper_raw=read(helper_path,"0f35c138d0ca3f7a0d5ea14fe4c0bbf5afcb6b40d60dc6c9ce7afb2c1e5ff0df")
 spec=importlib.util.spec_from_file_location("retaintrue_boundaries_exact_source",helper_path);helper=importlib.util.module_from_spec(spec);sys.modules[spec.name]=helper;exec(compile(helper_raw,str(helper_path),"exec",dont_inherit=True,optimize=0),helper.__dict__)
 candidate=helper.admit_source(O);owners=read(S/"owners.hepta","eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e")
 need(owners.count(b'call(o8) {"function":"native_targeted_grad_error_clear_reply"}')==1 and owners.index(b'call(o8) {"function":"native_targeted_grad_error_clear_reply"}')<owners.index(b'call(s8,o8,m8,rw_execute) {"function":"entry"}'),"actual per-attempt reply marker clear retained unchanged")
 engine=engine_module(O);base=M/"case-0049";request=read(base/"0021-targeted-round-3.request.bin","77c9a9bc8eb210df92c25abf3edfaacccc3150992f6853230828db8091a185e1")
 before=lzma.decompress(read(base/"0021-targeted-round-3.before-owner.bin.xz"));need(sha(before)=="aa815dcae6044b79b7b4a58733066127c44ba51916184ce7e12427d04a593455","whole actual old failure Owner")
 guard_dir=O/"guard-controls";guard_dir.mkdir();e=engine.make_engine(candidate,before,request,guard_dir,1300);guards=[]
 def check(name,req,reply,returned,wanted):
  e["buffers"][3]=bytearray(req);e["buffers"][2]=bytearray(reply);pre=bytes(e["buffers"][1]);actual=e["run"]("native_targeted_grad_commit_error",[3,2,returned],None)
  need(actual==wanted and bytes(e["buffers"][1])==pre,"actual HIA commit guard "+name)
  guards.append(dict(name=name,request_bytes=len(req),request_sha256=sha(req),reply_bytes=len(reply),reply_sha256=sha(reply),returned=returned,expected=wanted,actual=actual,owner_unchanged=True))
 for status in(6,10):
  valid=b"HTORSP03"+struct.pack("<7Q",3,1,0,142,status,MAGIC,0);check("positive-"+str(status),request,valid,64,status)
  for at in range(0,64,8):
   bad=bytearray(valid);value=struct.unpack_from("<Q",bad,at)[0];struct.pack_into("<Q",bad,at,value^1);check("reply-word-"+str(status)+"-"+str(at),request,bad,64,0)
  for returned in(0,1,31,32,63,65,72,80,1<<32):check("returned-"+str(status)+"-"+str(returned),request,valid,returned,0)
  for size in(0,1,31,32,40,48,55,56,63):check("short-reply-"+str(status)+"-"+str(size),request,valid[:size],64,0)
  for at in(0,8,16,24,32,72,80,88):
   bad=bytearray(request);value=struct.unpack_from("<Q",bad,at)[0];struct.pack_into("<Q",bad,at,0 if at==72 else value^1);check("request-word-"+str(status)+"-"+str(at),bad,valid,64,status if at==80 else 0)
  for size in(0,31,32,95,97,160):check("request-size-"+str(status)+"-"+str(size),(request+b"\0"*160)[:size],valid,64,0)
  for cap in(0,1,31,32,40,48,55,56,63,64,65,128):
   reply=(valid+b"\xa5"*128)[:cap];e["buffers"][2]=bytearray(reply);old_owner=bytes(e["buffers"][1])
   cleared=e["run"]("native_targeted_grad_error_clear_reply",[2],None);after=bytes(e["buffers"][2])
   need(cleared==1 and len(after)==cap and after==((reply[:32]+b"\0"*32+reply[64:])if cap>=64 else reply)and bytes(e["buffers"][1])==old_owner,"actual bounded per-attempt clear")
   check("stale-marker-cleared-"+str(status)+"-"+str(cap),request,after,64,0)
 for retain in(0,1,2,(1<<64)-1):
  req=bytearray(request);struct.pack_into("<Q",req,80,retain)
  for status in(6,10):
   valid=b"HTORSP03"+struct.pack("<7Q",3,1,0,142,status,MAGIC,0);check("explicit-retain-"+str(retain)+"-status-"+str(status),req,valid,64,status if retain<=1 else 0)
 save(guard_dir/"report.json",dict(status="PASS_ACTUAL_HIA_COMMIT_BOUNDARIES_ONLY",controls=guards,engine=engine.engine_record(e),original_retain1_negative_case_explicitly_converted_to_positive=True,all_other_original_guard_cases_preserved=True))
 sequences=[]
 for index in(49,99,149,249):
  old=M/("case-%04d"%index);row=json.loads(read(old/"complete-original-reference.json"));expected=[6 if "modified by an inplace operation"in x["exception"]else 10 for x in row["rounds"]]
  need(expected==[6,6,6,10]and[x["retain_graph"]for x in row["rounds"]]==[True,True,False,False],"complete original four-round Saved reference")
  first=read(old/"0019-targeted-round-1.request.bin");initial=lzma.decompress(read(old/"0019-targeted-round-1.before-owner.bin.xz"));directory=O/("case-%04d"%index);directory.mkdir();e=engine.make_engine(candidate,initial,first,directory,1300);frames=[]
  for i in range(4):
   req=read(old/("%04d-targeted-round-%d.request.bin"%(19+i,i+1)));pre=bytes(e["buffers"][1]);result=attempt(e,req);frames.append(capture_attempt(directory,"round-%d"%(i+1),req,pre,result))
   need(result["status"]==expected[i],"new actual complete HIA Saved sequence "+str(index)+" round "+str(i+1));need(result["semantic_error_committed"]==(i==2),"only third-round semantic error committed")
   if i!=2:need(result["committed_owner"]==pre,"entire ordinary error Owner rollback")
   need(result["response"]==b"HTORSP03"+struct.pack("<3Q",3,0,expected[i]),"entire original32B reply_error")
   need(e["run"]("state_header",[1],None)==0,"clean state after boundary")
   audit=attempt(e,packet((53,)));frames.append(capture_attempt(directory,"audit-%d"%(i+1),packet((53,)),result["committed_owner"],audit))
   need(audit["status"]==0 and audit["committed_owner"]==result["committed_owner"],"actual full audit53 is successful and read-only")
  save(directory/"report.json",dict(status="PASS_FOUR_ORIGINAL_ROUNDS_AND_COMPLETE_AUDITS",index=index,frames=frames,engine=engine.engine_record(e),original_reference=row));sequences.append(dict(index=index,report_sha256=sha((directory/"report.json").read_bytes()),statuses=expected))
 e=engine.make_engine(candidate,before,request,O,1300);edge_cases=[];qwords=struct.unpack("<8Q",request[32:]);bad=list(qwords);bad[7]=1
 packets=[("invalid-flags",packet(bad),7),("two-targeted",b"HTORCH03"+struct.pack("<3Q",2,160,0)+request[32:96]*2,6),("metadata-then-targeted",b"HTORCH03"+struct.pack("<3Q",2,160,0)+struct.pack("<8Q",13,qwords[1],0,0,0,0,0,0)+request[32:96],6),("original-allocation-refusal",packet((1,1,0,131072,0,0,0,96),b"\0"*(131072*4)),3)]
 for label,req,wanted in packets:
  e["buffers"][1]=bytearray(before);pre=bytes(e["buffers"][1]);result=attempt(e,req);edge_cases.append(capture_attempt(O,label,req,pre,result))
  need(result["status"]==wanted and not result["semantic_error_committed"]and result["committed_owner"]==pre,"real complete other error rollback "+label)
 e=engine.make_engine(candidate,before,request,O,1300);run=lambda n,*a:e["run"](n,list(a),None)
 seed=qwords[2];node=run("public_node",1,seed);descriptor=run("dptr",1,node);raw_count=run("getw",1,descriptor+200)
 c=run("alloc",1,88);owner=run("getw",1,80);need(c>0 and owner>0,"real context hold")
 run("memory_fill",1,c,88,0);need(run("native_softmin_protocol_public_acquire",1,node,2)==seed,"actual two same-seed references")
 run("putw",1,c+32,seed);run("putw",1,c+40,seed);before_dispose=bytes(e["buffers"][1]);disposed=run("native_targeted_grad_error_dispose",1,c,owner);after_dispose=bytes(e["buffers"][1])
 need(disposed==1 and run("getw",1,0)==0 and run("getw",1,descriptor+200)==raw_count and run("public_node",1,seed)==node,"both returned references released while seed survives")
 write(O/"duplicate-result-before-owner.bin.xz",lzma.compress(before_dispose,preset=1));write(O/"duplicate-result-after-owner.bin.xz",lzma.compress(after_dispose,preset=1))
 duplicate=dict(original_public_flag=raw_count,final_public_flag=run("getw",1,descriptor+200),actual_drop_tensor_calls=engine.engine_record(e)["calls"].get("drop_tensor",0),seed_still_public=True,before_sha256=sha(before_dispose),after_sha256=sha(after_dispose));need(duplicate["actual_drop_tensor_calls"]==2,"exactly one drop per returned slot")
 extra=extra_retention_boundaries(engine,candidate,before,request,O)
 for path,raw in list(helper.WATCH.items()):need(read(path,sha(raw))==raw,"whole new source admission inputs")
 for p,b in list(WATCH.items()):need(read(p,sha(b))==b,"all complete original source/reference/failure inputs unchanged")
 result=dict(status="PASS_RETAINTRUE_HIA_BOUNDARIES_AND_FOUR_FROZEN_SEQUENCES_ONLY",source_sha256=SOURCE,functions=1300,mathematical_qualification_claimed=False,commit_guard_controls=len(guards),retaintrue_extra_boundaries=extra,original_failed_case_indexes=[49,99,149,249],sequences=sequences,other_error_cases=edge_cases,duplicate_result_cleanup=duplicate,all_inputs_unchanged=True,inputs=[dict(path=str(p),bytes=len(b),sha256=sha(b))for p,b in WATCH.items()],seconds=time.monotonic()-started,native_executed=False,Torch_executed=False,OS_allocation_or_transaction_boundary_not_executed=True,actual_HIA_entry_guard_state_header_reply_error_and_release_executed=True,full250_model_not_run_by_this_script=True)
 save(O/"report.json",result);print(json.dumps({k:result[k]for k in("status","source_sha256","commit_guard_controls","original_failed_case_indexes")},sort_keys=True),flush=True)
if __name__=="__main__":
 try:main()
 except BaseException as exc:
  if O.exists()and not(O/"failure.json").exists():save(O/"failure.json",dict(status="FAIL_SAVED_EXCEPTION_HIA_BOUNDARIES",type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc(),source_sha256=SOURCE,native_executed=False))
  raise
