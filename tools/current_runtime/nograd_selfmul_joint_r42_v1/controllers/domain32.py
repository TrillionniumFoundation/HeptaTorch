import hashlib,json,os,stat,struct,subprocess,sys,time,traceback
from pathlib import Path
q=json.load(sys.stdin);F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def need(v,m):
 if not v:raise AssertionError(m)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def bind(p,expected=None):
 p=Path(p);s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary input");b=p.read_bytes();ph={k:str(getattr(s,k))for k in F};need(ph=={k:str(getattr(p.lstat(),k))for k in F},"stable bytes")
 if expected:need(pin(b)=={k:expected[k]for k in("bytes","sha256")},"bound complete file "+str(p))
 v={**pin(b),"physical":ph}
 if str(p)in watch:need(watch[str(p)]==v,"all nine input fields unchanged")
 watch[str(p)]=v;return b
def record(p,expected=None):
 raw=bind(p,expected);return json.loads(raw),{"path":str(p),**pin(raw)}
O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
def put(n,b):
 p=O/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"complete write");f.flush();os.fsync(f.fileno())
 need(bind(p)==b,"complete readback");return{"path":str(p),**pin(b)}
put("controller.py",q["controller"].encode());put("request.json",enc(q));bind(q["image"]["path"],q["image"])
frozen,fp=record(q["original154"]["path"],q["original154"]);need(frozen["status"]=="FAILURES_PRESERVED"and frozen["original_focused_cases"]==154 and frozen["image"]==q["image"],"preserved whole original154 execution")
original76,sp=record(q["original76"]["path"],q["original76"]);need(original76["status"]=="FAILURES_PRESERVED"and original76["cases"]==76 and original76["image"]==q["image"],"preserved whole original76 execution")
expected_phases={"owned16","protocol16","highaxis","all76","core","transaction","regression"};need({x["phase"]for x in frozen["phases"]}==expected_phases,"all original phase receipts")
for row in frozen["phases"]:
 if row["phase"]=="regression":need(row["status"]=="NOT_RUN_PRIOR154_FAILURE","broad phase not run past original known failure")
 elif row["phase"]=="all76":need(row["status"]=="FAIL"and row["exit_code"]==2,"original76 not relabeled")
 else:
  need(row["status"]=="PASS"and row["exit_code"]==0,"all other original phases pass");rr,rp=record(row["phase_report"]["path"],row["phase_report"]);need(rr["status"].startswith("PASS"),"whole original phase report")
phase76={x["name"]:x for x in original76["phases"]};need(len(phase76)==7 and sum(x["cases"]for x in phase76.values())==76,"complete76")
need({n for n,x in phase76.items()if x["status"]!="PASS"}=={"selfmul16-v1","leafmul16-v1"},"only scoped old no-grad refusal populations differ")
for n,row in phase76.items():
 if n not in{"selfmul16-v1","leafmul16-v1"}:need(row["passed"]==row["cases"]and row["failed"]==0 and row["exit_code"]==0,"original remaining44 unchanged")
positive,pp=record(q["positive20"]["path"],q["positive20"]);retained,rp=record(q["retained16"]["path"],q["retained16"])
for report,cases in((positive,20),(retained,16)):
 need(report["status"]=="PASS"and report["cases"]==report["passed"]==cases and report["failed"]==0 and report["complete_population"]and report["image"]=={k:q["image"][k]for k in("bytes","sha256")}and report["client"]==q["client_modules"],"complete independent original new populations")
 need(all(x["lifetime"]["status"]=="PASS"and x["wire_replay"]is True for x in report["results"]),"new population lifetime and full wire")
torch_compare,tp=record(q["torch_comparison"]["path"],q["torch_comparison"]);need(torch_compare["status"]=="PASS20_VALUES_MODE_OWNER_VERSION_WITH_LAYOUT_OPEN"and torch_compare["cases"]==torch_compare["passed"]==20 and not torch_compare["failures"]and torch_compare["native_report"]==q["positive20"],"independent actual Torch values/mode/owner/Version evidence")
need(torch_compare["owned_torch_creation_records"]==40 and torch_compare["independent_version_mutation_cases"]==10,"actual independent owner/version controls")
torch4,torch4_pin=record(q["torch4"]["path"],q["torch4"]);torch4_capture,torch4_capture_pin=record(q["torch4_capture"]["path"],q["torch4_capture"]);need(torch4["status"]=="PASS_ACTUAL_TORCH_ORIGINAL4"and torch4["cases"]==torch4["passed"]==4 and torch4["failed"]==0 and torch4["torch_executed"]and torch4_capture["process"]["exit_code"]==0 and torch4_capture["reference"]==q["torch4"],"fresh actual Torch exact original four inputs")
actual4_comparisons=[]
def frames(raw):
 result=[];at=0
 while at<len(raw):
  need(len(raw)-at>=16,"complete frame envelope");n=16+struct.unpack_from("<Q",raw,at+8)[0];need(n<=len(raw)-at,"complete frame body");result.append(raw[at:at+n]);at+=n
 return result
def first_transition(kind,case_id,old_trace,new_trace):
 paths={};arrays={}
 for side,root in(("old",old_trace),("new",new_trace)):
  for label in("requests.frames.bin","responses.frames.bin"):
   p=root/label;raw=bind(p);paths[side+"/"+label]={"path":str(p),**pin(raw)};arrays[side+"/"+label]=frames(raw)
  transport,tp=record(root/"transport.json");need(transport["clean_eof"]and transport["exit_code"]==0,"both native traces terminate cleanly");paths[side+"/transport.json"]=tp
 oldq=arrays["old/requests.frames.bin"];newq=arrays["new/requests.frames.bin"];oldr=arrays["old/responses.frames.bin"];newr=arrays["new/responses.frames.bin"]
 need(len(oldq)==len(oldr)and len(newq)==len(newr),"complete command/response correspondence")
 first=next(i for i,(a,b)in enumerate(zip(oldr,newr))if a!=b)
 need(first>0 and oldq[:first+1]==newq[:first+1]and oldr[:first]==newr[:first],"identical actual original requests and responses through pre-admission prefix")
 command=struct.unpack_from("<8Q",newq[first],48);previous=struct.unpack_from("<8Q",newq[first-1],48)
 need(previous[:2]==(60130,0)and command[:2]==(2,3)and command[2]==command[3]>0 and command[4:]==(0,0,0,0),"exact previous disabled-mode self-multiply")
 need(len(oldr[first])==48 and struct.unpack_from("<Q",oldr[first],40)[0]==7,"original exact unsupported response")
 need(len(newr[first])==80 and struct.unpack_from("<3Q",newr[first],24)==(3,1,0),"new ordinary single success")
 opcode,error,handle,payload=struct.unpack_from("<4Q",newr[first],48);need(opcode==2 and error==payload==0 and handle>0,"ordinary native output handle")
 return{"kind":kind,"id":case_id,"first_changed_frame":first+1,"command":list(command),"previous_command":list(previous),"old_status":7,"new_status":0,"original_frames":len(oldq),"candidate_frames":len(newq),"full_trace_inputs":paths,"identical_request_and_response_prefix":True,"different_post_refusal_control_flow_not_compared_as_same_oracle":True}
transitions=[];jobs=[];derivations=[];original_results=[]
for row in q["drivers"]:
 kind=row["kind"];phase=phase76[row["phase"]];old_report,op=record(phase["report"]["path"],phase["report"])
 need(old_report["status"]=="FAILURES_PRESERVED"and old_report["cases"]==16 and old_report["passed"]==14 and old_report["failed"]==2 and old_report["complete_population"],"exact complete original16 14pass2fail")
 need(old_report["image"]=={k:q["image"][k]for k in("bytes","sha256")}and old_report["client"]==q["client_modules"],"same original new image/client")
 failures=[x for x in old_report["results"]if x["status"]!="PASS"];need({x["id"]for x in failures}=={row["prefix"]+str(rank)+"-normal_backward"for rank in(5,64)},"only exact two no-grad assumptions")
 need(all(x["lifetime"]["status"]=="PASS"and x["wire_replay"]for x in old_report["results"]),"all original16 lifetimes and wire preserved")
 for x in failures:
  need(x["error"]["type"]=="AssertionError"and x["error"]["message"]==row["label"]+": operation unexpectedly succeeded","original positive-admission failure retained")
  old_trace=Path(row["qualified_parent_actual"])/"cases"/x["id"]/"native";new_trace=Path(phase["report"]["path"]).parent/"cases"/x["id"]/"native"
  transitions.append(first_transition(kind,x["id"],old_trace,new_trace))
 source_path=Path(row["source"]);original=bind(source_path,row["pin"]);need(old_report["runner"]==pin(original),"original executed exact driver")
 before=row["before_block"].encode();after=row["after_block"].encode();need(original.count(before)==1,"one exact whole admission block")
 extended=original.replace(before,after,1);need(extended.count(after)==1 and extended.replace(after,before,1)==original,"whole-program inverse and every other byte unchanged");compile(extended,str(source_path),"exec")
 inventory={}
 for path in sorted(source_path.parent.iterdir()):
  if path.is_file()and path.suffix in(".py",".json"):
   raw=bind(path);inventory[path.name]={"before":put("basis/"+kind+"/"+path.name,raw),"after":put("generated/"+kind+"/"+path.name,extended if path==source_path else raw)}
 need("run.py"in inventory and inventory["run.py"]["before"]["sha256"]==q["helper"]["sha256"],"entire unchanged rational helper")
 derivation={"kind":kind,"whole_program_before":original.decode(),"whole_program_after":extended.decode(),"before":pin(original),"after":pin(extended),"before_block":before.decode(),"after_block":after.decode(),"whole_original_byte_inverse":True,"every_other_program_byte_unchanged":True,"complete_original_population_unchanged":True,"original_helper_unchanged":q["helper"],"existing_terminal_error_observer_corrections_retained":kind=="leaf","all_companions":inventory}
 dp=put("generated/"+kind+"/DOMAIN_DERIVATION.json",enc(derivation));derivations.append(dp)
 driver=O/"generated"/kind/source_path.name;actual=O/(kind+"-extended16");logs=O/"phases"/kind;logs.mkdir(parents=True)
 args=[sys.executable,"-I","-S","-B",str(driver),"--client",q["client"],"--binary",q["image"]["path"],"--expected-image-sha256",q["image"]["sha256"],"--output",str(actual)]
 put("phases/"+kind+"/invocation.json",enc({"argv":args,"automatic_retry":False,"timeout_seconds":900}))
 jobs.append((kind,args,actual,logs,pin(extended)));original_results.append({"kind":kind,"report":op,"passed":14,"failed":2,"original_refusal_failures_not_relabeled":True})
need(len(transitions)==4,"complete four observed domain transitions");put("WIRE_TRANSITIONS.json",enc(transitions));put("inputs-before.json",enc(watch))
results=[]
for kind,args,actual,logs,driver_pin in jobs:
 start=time.monotonic()
 with(logs/"stdout").open("xb")as so,(logs/"stderr").open("xb")as se:p=subprocess.run(args,stdout=so,stderr=se,timeout=900)
 report,reportpin=record(actual/"report.json");passed=p.returncode==0 and report["status"]=="PASS"and report["cases"]==report["passed"]==16 and report["failed"]==0 and report["complete_population"]and report["runner"]==driver_pin and report["client"]==q["client_modules"]and report["image"]=={k:q["image"][k]for k in("bytes","sha256")}and all(x["lifetime"]["status"]=="PASS"and x["wire_replay"]for x in report["results"])
 if passed:
  selected=[x for x in torch4["results"]if x["case"]["parent"]==kind];need(len(selected)==2,"exact two original Torch cases")
  for tr in selected:
   case_path=actual/"cases"/tr["case"]["id"]/"result.json";case_result,case_pin=record(case_path)
   events=[x["disabled_gradmode_positive"]for x in case_result["observation"]["events"]if "disabled_gradmode_positive"in x];need(len(events)==1,"one complete new admission observation")
   observed=events[0];expected=tr["output"];fields=("shape","strides","dtype","requires_grad","is_leaf","version","offset_bytes","storage_bytes","raw_hex")
   differences=[{"field":f,"native":observed[f],"torch":expected[f]}for f in fields if observed[f]!=expected[f]]
   need(tr["status"]=="PASS"and tr["output_grad_is_none"]and tr["independent_input_mutation_version"]and tr["input_weakrefs_dead"]and tr["restored_gradient_mode"]and expected["base_is_none"],"actual Torch complete ownership and Version semantics")
   actual4_comparisons.append({"id":tr["case"]["id"],"status":"PASS"if not differences else"FAIL","fields":list(fields),"differences":differences,"native_case":case_pin,"native":observed,"torch":expected})
   if differences:passed=False
 result={"kind":kind,"status":"PASS"if passed else"FAILURES_PRESERVED","exit_code":p.returncode,"report":reportpin,"cases":report["cases"],"passed":report["passed"],"failed":report["failed"],"seconds":time.monotonic()-start,"stdout":pin((logs/"stdout").read_bytes()),"stderr":pin((logs/"stderr").read_bytes())};results.append(result);put("phases/"+kind+"/PROCESS.json",enc(result));print(json.dumps(result),flush=True)
for path in list(watch):bind(path)
put("inputs-after.json",enc(watch))
passed=all(x["status"]=="PASS"for x in results)and len(actual4_comparisons)==4 and all(x["status"]=="PASS"for x in actual4_comparisons)
report={"schema":"heptatorch.nograd.explicit-domain-transition.r42.v1","status":"PASS_DOMAIN_EXTENSION_WITH_PRESERVED_ORIGINAL4_REFUSALS"if passed else"FAILURES_PRESERVED","original154_status":"FAILURES_PRESERVED","original154_passed":150,"original154_failed":4,"original122_outside_both16_passed":122,"original32_passed":28,"original32_failed":4,"qualified_previous_population":154 if passed else None,"qualified_previous_population_composition":"122 original unchanged cases plus both complete 16-case programs with one exact no-grad admission-block extension each","external2457_session_qualification_inherited":False,"actual_torch_comparison":tp,"actual_torch_original4":torch4_pin,"actual_torch_original4_capture":torch4_capture_pin,"actual_torch_original4_comparisons":actual4_comparisons,"forward_layout_open":torch_compare["forward_layout_mismatches"],"original_fresh_trace_prefix_comparison":transitions,"original16_results":original_results,"extended16_results":results,"whole_program_derivations":derivations,"independent_original20":pp,"independent_original16_retained":rp,"all_input_bytes_and_nine_fields_unchanged":True,"image":q["image"],"client":q["client_modules"],"full_pytorch_rewrite_complete":False}
p=put("REPORT.json",enc(report));print(json.dumps({"status":report["status"],"report":p,"original_failed":4,"extended32_passed":sum(x["passed"]for x in results)}),flush=True);raise SystemExit(0 if passed else 2)
