#!/usr/bin/env python3
"""Create independent rankN bindings; run every original source refusal and original source/reference admission."""
from pathlib import Path
import argparse,ast,copy,hashlib,importlib.util,json,os,stat,sys,textwrap,time,traceback,types
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");C=B/"continuation-inputs";T=B/"HeptaTorch/tools/current_runtime"
INDEX=C/"prepare-rankn1347-original144-146-source-v1-payload-index.json"
INDEX_SHA="0e4e79a29d5dad8f0008c74f989c81ce4ccd05049bca2c14792ded81d303674d"
CORRECTION=C/"prepare-rankn1347-original144-146-strict-bool-correction-v2.json"
CORRECTION_SHA="e6fdf441f76280347b06da7eb40421a0e9b97b33a9be6370c2f582a0c178c6c2"
WATCH={}
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise AssertionError(m)
def read(p,h=None):
 p=Path(p);a=p.lstat();b=p.read_bytes();z=p.lstat();sig=lambda q:(q.st_dev,q.st_ino,q.st_mode,q.st_nlink,q.st_size,q.st_mtime_ns,q.st_ctime_ns)
 need(p.is_absolute()and p.resolve(strict=True)==p and stat.S_ISREG(a.st_mode)and a.st_nlink==1 and sig(a)==sig(z)and len(b)==a.st_size,"stable whole physical input "+str(p))
 need(h is None or sha(b)==h,"whole pinned bytes "+str(p));r=dict(bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(a.st_mode));need(str(p)not in WATCH or WATCH[str(p)]==r,"unchanged reread");WATCH[str(p)]=r;return b
def enc(x):return(json.dumps(x,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode()
def write(p,b,mode=0o644):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 os.chmod(p,mode);need(p.read_bytes()==b,"complete create readback")
 return dict(path=str(p),bytes=len(b),sha256=sha(b),mode=mode)
def dump(p,x):return write(p,enc(x))
def module(p,h,name):
 raw=read(p,h);m=types.ModuleType(name);m.__file__=str(p);sys.modules[name]=m;exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def functions(raw):
 t=raw.decode();tree=ast.parse(t);return {n.name:ast.get_source_segment(t,n)for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def inverse(raw,old,edits):
 cur=old
 for e in edits:
  a,b=e["before"].encode(),e["after"].encode();need(cur.count(a)==e["count"],"forward literal count "+e.get("label",""));cur=cur.replace(a,b,e["count"])
 need(cur==raw,"complete forward bytes")
 for e in reversed(edits):
  a,b=e["before"].encode(),e["after"].encode();need(cur.count(b)==e["count"],"inverse literal count "+e.get("label",""));cur=cur.replace(b,a,e["count"])
 need(cur==old,"complete reverse original bytes")
def payload():
 idx=json.loads(read(INDEX,INDEX_SHA));parts=[]
 for row in idx["parts"]:
  raw=read(row["path"],row["sha256"]);need(len(raw)==row["bytes"],"all complete transport pieces");parts.append(raw)
 full=b"".join(parts);need(len(full)==idx["bytes"]and sha(full)==idx["sha256"],"complete original unexecuted payload")
 p=Path(idx["target"])
 if p.exists():need(read(p,idx["sha256"])==full,"existing original payload exact")
 else:write(p,full)
 obj=json.loads(full);corr=json.loads(read(CORRECTION,CORRECTION_SHA));need(corr["original_payload_sha256"]==sha(full)and corr["no_native_or_source_job_executed"]is True,"unexecuted correction identity")
 for gid,g in obj["gates"].items():
  e=corr["gates"][gid];raw=g["files"]["qualify.py"];need(sha(raw.encode())==e["original_qualifier_sha256"]and raw.count(e["before"])==e["count"],"only strict bool projection correction")
  raw=raw.replace(e["before"],e["after"],e["count"]);g["files"]["qualify.py"]=raw
  d=json.loads(g["files"]["rankn-binding-derivation.json"]);changed=0
  for edit in d["edits"]:
   if e["before"]in edit["after"]:
    need(edit["after"].count(e["before"])==1,"unique correction inside original whole inverse");edit["after"]=edit["after"].replace(e["before"],e["after"]);changed+=1
  need(changed==1,"one corrected complete-body edit");d["derived_sha256"]=sha(raw.encode());g["files"]["rankn-binding-derivation.json"]=enc(d).decode()
  c=json.loads(g["files"]["input-contract.json"]);c["qualifier_sha256"]=sha(raw.encode());c["rankn_derivation_sha256"]=sha(g["files"]["rankn-binding-derivation.json"].encode());g["files"]["input-contract.json"]=enc(c).decode();g["contract_sha256"]=sha(g["files"]["input-contract.json"].encode())
  need(c["qualifier_sha256"]==e["derived_qualifier_sha256"]and c["rankn_derivation_sha256"]==e["derived_derivation_sha256"]and g["contract_sha256"]==e["derived_contract_sha256"],"all corrected whole file pins")
 derived=enc(obj);need(sha(derived)==corr["derived_payload_sha256"],"entire corrected payload exact")
 p=C/"prepare-rankn1347-original144-146-source-v2-payload.json"
 if p.exists():need(read(p,corr["derived_payload_sha256"])==derived,"existing corrected payload exact")
 else:write(p,derived)
 return obj
def inherited144(g,O,new_admission):
 old=Path(g["original_directory"]);source=C/"prepare-is-contiguous1317-qualification-v1.py";raw=read(source,"91bf0e2e9d5f71229c96f13d9f4ab19ccb813d1c57ee06dd96bdabae3b3b9b43");text=raw.decode()
 start=text.index(" results=[]\n",text.index("def main"));end=text.index(" for path,row in list(q.WATCH.items()):",start);block=text[start:end]
 need(block.count("len(results)==56")==1 and block.count("len(results)==42")==1,"complete original42+14 refusal block")
 pre=module(source,sha(raw),"rankn144_entire_previous_source_preparer");q=module(old/"qualify.py","ff0b60896402dbbc7a7b5ac9e784348faad4133221364a299c09aa8a6834f279","rankn144_original_source_controls_qualifier");contract=json.loads(read(old/"input-contract.json",g["original_contract_sha256"]))
 O.mkdir(parents=True,exist_ok=False);proof=read(new_admission/"original1317-source-reference-admission/admission.json");write(O/"source-admission/admission.json",proof)
 write(O/"whole-original-control-block.py",textwrap.dedent(block).encode())
 env=dict(pre.__dict__);cold=B/"is-set-to1317-draft-v1/native-build-v1"
 env.update(q=q,contract=contract,O=O,COLD=cold,additions={str(cold/"actual-authority-raw-v1.json"):"e8d9abd6e78777c6c0de0adde6d561279fabe5cc125bb9bf7e12772862e21e73"})
 exec(compile(textwrap.dedent(block),str(source)+"::whole-original-controls","exec",dont_inherit=True,optimize=0),env)
 report=json.loads(read(O/"source-controls.json"));need(report["refusals"]==56 and report["inherited_refusals"]==42 and report["new_previous_refusals"]==14 and len(report["fixture_sequences"])==2,"all original actual controls executed")
 for path,row in pre.WATCH.items():read(path,row["sha256"])
 for path,row in q.WATCH.items():read(path,row["sha256"])
 return dict(report_sha256=sha(read(O/"source-controls.json")),original_preparer_sha256=sha(raw),complete_block_sha256=sha(textwrap.dedent(block).encode()),refusals=56,fixture_sequences=2)
def inherited146(g,O):
 old=Path(g["original_directory"]);script=old/"source_controls.py";m=module(script,"54d6410af591c1e789457ec6b09602aafb1a255994583614b84d50a2148bd6a8","rankn146_complete_original_source_controls")
 m.main(types.SimpleNamespace(output=O,contract_sha256=g["original_contract_sha256"]))
 report=json.loads(read(O/"report.json"));need(report["source_refusals"]==34 and report["whole_original_framework_inverse"]is True and report["native_executed"]is False,"all original34 source controls executed")
 return dict(report_sha256=sha(read(O/"report.json")),original_source_controls_sha256=sha(read(script)),refusals=34)
def new_controls(q,c,proof,O,gid):
 results=[]
 def reject(label,fn,x):
  try:fn(x)
  except(AssertionError,ValueError,KeyError,TypeError)as e:results.append(dict(label=label,rejected=True,error_type=type(e).__name__));return
  raise AssertionError("accepted new source damage "+label)
 boolkey="model_qualification_transferred"if gid=="144"else"parent_native_qualification_transferred"
 edits=[("schema","wrong"),("source_sha256","0"*64),("native_sha256","0"*64),("build_sha256","0"*64),("functions",1317),("functions",True),("source_cases",c["source_cases"]-1),("query_calls",c["query_calls"]-1),("qualifier_sha256","0"*64),("rankn_derivation_sha256","0"*64),("rankn_admit_sha256","0"*64),("rankn_previous_qualifier_sha256","0"*64),("rankn_previous_contract_sha256","0"*64),("rankn_candidate_sha256","0"*64),("original_session_timeout_seconds",121),("outer_actual_timeout_seconds",7201),("pure_replay_native_launch",True),("pure_replay_native_launch",0),(boolkey,True),(boolkey,0)]
 for key,value in edits:
  x=copy.deepcopy(c);x[key]=value;reject("binding/"+key+"/"+repr(value),q.binding,x)
 for key in("source_sha256","native_sha256","build_sha256","source_contract_sha256","project_sha256"):
  x=copy.deepcopy(c);x["rankn_candidate"][key]="0"*64;reject("complete-candidate/"+key,q.binding,x)
 x=copy.deepcopy(c);x["undeclared_field"]=True;reject("binding/extra-field",q.binding,x)
 for key in("rankn_candidate","rankn_previous_contract_sha256"):
  x=copy.deepcopy(c);del x[key];reject("binding/missing-"+key,q.binding,x)
 for key,value in[("source_sha256","0"*64),("functions",1317),("functions",True),("source_contract_sha256","0"*64),("previous_source_sha256","0"*64),("previous_functions",1313),("previous_functions",True),("whole_previous_parent_byte_inverse",False),("whole_previous_parent_byte_inverse",1),("all1308_other_previous_functions_unchanged",False),("native_qualification_transferred",True),("native_qualification_transferred",0)]:
  x=copy.deepcopy(proof);x[key]=value;reject("proof/"+key+"/"+repr(value),q.combined_proof,x)
 for key,value in[("source_sha256","0"*64),("functions",1313),("functions",True),("whole_previous_parent_byte_inverse",False),("native_qualification_transferred",True),("native_qualification_transferred",0)]:
  x=copy.deepcopy(proof);x["complete_previous1317_source_proof"][key]=value;reject("complete-original-proof/"+key+"/"+repr(value),q.combined_proof,x)
 for kind,path,pin,job in[
  ("source",B/"tensor-rankn-geometry-draft-v1/source-validation-v2/actual-authority-raw-v1.json","362c24f333a436e3c2bde708b0e1e50838219055e6168eee8a3974b4189bf5fd","1a268357125-10ced-b8b8"),
  ("cold",B/"tensor-rankn-geometry-draft-v1/native-build-v2/actual-authority-raw-v1.json","d11286e3d57479e29e643c4c89c7cfc36caee8644775f7d89947d6f75c61f4e3","1a268369b3f-10ced-b8f1")]:
  raw=read(path,pin);q.wrapped_authority(raw,job)
  for role in("failed","nonzero","undurable","incomplete","timeout","cancel","bad-job","wrong-output-job","short-output","missing-eof","changed-text","unsynced","truncated"):
   x=json.loads(raw);st=json.loads(x["status"]["content"][0]["text"]);out=json.loads(x["output"]["content"][0]["text"])
   if role=="failed":st["state"]="failed"
   elif role=="nonzero":st["exit_code"]=1
   elif role=="undurable":st["output_durable"]=False
   elif role=="incomplete":st["output_complete"]=False
   elif role=="timeout":st["timed_out"]=True
   elif role=="cancel":st["cancelled"]=True
   elif role=="bad-job":st["job_id"]="wrong"
   elif role=="wrong-output-job":out["job_id"]="wrong"
   elif role=="short-output":out["stdout"]["next_offset"]-=1
   elif role=="missing-eof":out["stdout"]["eof"]=False
   elif role=="changed-text":out["stdout"]["text"]+="x"
   elif role=="unsynced":st["log_synced"]["stdout"]=False
   elif role=="truncated":st["log_truncated"]["stdout"]=True
   x["status"]["content"][0]["text"]=json.dumps(st);x["output"]["content"][0]["text"]=json.dumps(out)
   reject("actual-"+kind+"-authority/"+role,lambda v:q.wrapped_authority(v,job),enc(x))
 need(len(results)==72,"all new current-source/whole-ancestor/actual-authority refusals")
 return dump(O/"new-source-controls.json",dict(status="PASS_RANKN1347_NEW_COMPLETE_SOURCE_IDENTITY_CONTROLS_ONLY",refusals=len(results),controls=results,native_executed=False,Torch_executed=False))
def gate(gid,g):
 old=Path(g["original_directory"]);Q=Path(g["new_directory"]);O=Path(g["output"])/"source-preparation-v1";Q.mkdir(parents=True,exist_ok=False);O.mkdir(parents=True,exist_ok=False);started=time.monotonic()
 old_contract=read(old/"input-contract.json",g["original_contract_sha256"]);files=g["files"];d=json.loads(files["rankn-binding-derivation.json"]);oldraw=read(d["original_path"],d["original_sha256"]);need(oldraw==d["complete_original_qualifier"].encode()and old_contract==d["complete_original_contract"].encode(),"whole old qualifier/contract literal")
 raw=files["qualify.py"].encode();need(sha(raw)==d["derived_sha256"],"whole new qualifier pin");inverse(raw,oldraw,d["edits"]);a,b=functions(oldraw),functions(raw)
 need(set(a)==set(b),"same complete old functions/classes");changed={n for n in a if a[n]!=b[n]};need(changed=={"binding","combined_proof","admission","main"},"only source admission and report identities differ")
 untouched=sorted(n for n in a if a[n]==b[n]);required=("API","read","terminal","wrapped_authority","run_worker","initialize","final_counts")+(("capture_tensor","create_input")if gid=="144"else("physical_node","decode_tensor","capture_pair","create_pair"));need(all(n in untouched for n in required),"complete actual original Owner/packet/worker boundaries retained")
 copied=[]
 for p in sorted(old.rglob("*")):
  need(not p.is_symlink(),"no original symlink")
  if p.is_file():
   rel=p.relative_to(old).as_posix();data=read(p)
   if rel in files:continue
   copied.append(write(Q/rel,data,stat.S_IMODE(p.stat().st_mode)))
 for name,text in files.items():
  path=Path(name);need(not path.is_absolute()and ".."not in path.parts,"normalized source relative path")
  data=text.encode()
  if name.endswith(".py"):compile(data,str(Q/name),"exec",dont_inherit=True,optimize=0)
  copied.append(write(Q/name,data))
 c=json.loads(read(Q/"input-contract.json",g["contract_sha256"]));need(c["qualifier_sha256"]==sha(raw)and c["rankn_derivation_sha256"]==sha(read(Q/"rankn-binding-derivation.json")),"new whole input pins")
 if "model"in d:
  md=d["model"];original=read(md["original_path"],md["original_sha256"]);derived=read(Q/"model.py",md["derived_sha256"]);inverse(derived,original,md["edits"]);need(c["model_sha256"]==sha(derived),"entire new HIA observer")
 q=module(Q/"qualify.py",sha(raw),"rankn"+gid+"_complete_new_qualification");rows,ctx,half,metadata=q.admission(O/"admission",g["contract_sha256"])
 need(len(rows)==c["source_cases"],"all complete unchanged reference rows")
 admitted=json.loads(read(O/"admission/admission.json"));proof=admitted["source_inverse"]
 inherited=inherited144(g,O/"original-source-controls",O/"admission")if gid=="144"else inherited146(g,O/"original-source-controls")
 current=new_controls(q,c,proof,O,gid)
 for path,row in list(q.WATCH.items()):read(path,row["sha256"])
 for path,row in list(WATCH.items()):read(path,row["sha256"])
 dump(O/"input-inventory.json",WATCH);dump(O/"production-manifest.json",copied)
 report=dict(status="PASS_RANKN1347_ORIGINAL"+gid+"_SOURCE_ADMISSION_AND_COMPLETE_CONTROLS_ONLY",source_sha256=q.SOURCE,functions=1347,native_sha256=q.ELF,contract_sha256=g["contract_sha256"],qualifier_sha256=sha(raw),source_cases=len(rows),query_calls=c["query_calls"],entire_original_qualifier_inverse=True,entire_original_contract_projection=True,unchanged_complete_functions=untouched,changed_functions=sorted(changed),original_controls=inherited,new_controls_sha256=current["sha256"],new_source_refusals=72,whole_actual_source_and_cold_admission=True,all_original_source_reference_predicates_executed=True,all_inputs_unchanged=True,model_executed=False,native_executed=False,Torch_executed=False,parent_qualification_transferred=False,seconds=time.monotonic()-started)
 dump(O/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True);return report
def completed144(p):
 g=p["gates"]["144"];old=Path(g["original_directory"]);Q=Path(g["new_directory"]);O=Path(g["output"])/"source-preparation-v1"
 raw=read(O/"report.json","37a536cc6dd4a046bf268142f7b0cd5f31cd834642bc8bea4ceeada5c3e1d87c");report=json.loads(raw)
 history=json.loads(read(B/"rankn1347-original144-146-source-preparation-v1/actual-authority-raw-v1.json","f4fe7a359e5e5f3d83d6977172e5cc4fca67659c717561553fa45ae9d4f24620"))
 def event(key):return json.loads(history[key]["content"][0]["text"])
 st,out=event("status"),event("output");need(st["job_id"]==out["job_id"]=="1a268669591-10ced-bfa4"and st["state"]=="failed"and st["exit_code"]==1 and st["output_complete"]is True and st["output_durable"]is True and st["terminal_publication_confirmed"]is True and st["timed_out"]is False and st["cancelled"]is False,"original source-preparer failure preserved as actual failure")
 for channel in("stdout","stderr"):
  row=out[channel];data=bytes.fromhex(row["bytes_hex"]);need(row["offset"]==0 and row["eof"]is True and row["size"]==row["next_offset"]==len(data)and data==row["text"].encode()and st["log_bytes"][channel]==dict(seen=len(data),stored=len(data))and st["log_synced"][channel]is True and st["log_truncated"][channel]is False and st["log_errors"][channel]is None,"entire failed-container original log")
 lines=out["stdout"]["text"].splitlines();need(len(lines)==3 and json.loads(lines[1])==report and json.loads(lines[0])==dict(stage="prepare-rankn-original144",started=True)and json.loads(lines[2])==dict(stage="prepare-rankn-original146",started=True),"entire separately completed144 emission before146 checker failure")
 need("capture_tensor"in out["stderr"]["text"]and out["stderr"]["text"].rstrip().endswith("AssertionError: complete original Owner/packet/worker boundaries retained"),"exact preparer-only146 function-name failure")
 need(report["status"]=="PASS_RANKN1347_ORIGINAL144_SOURCE_ADMISSION_AND_COMPLETE_CONTROLS_ONLY"and report["source_cases"]==2730 and report["query_calls"]==5460 and report["new_source_refusals"]==72 and report["original_controls"]["refusals"]==56 and report["native_executed"]is report["Torch_executed"]is False,"all separately completed144 source controls retained")
 for name,text in g["files"].items():need(read(Q/name,sha(text.encode()))==text.encode(),"all completed144 new source bytes unchanged")
 expected=set(g["files"])
 for path in sorted(old.rglob("*")):
  need(not path.is_symlink(),"no old source symlink")
  if path.is_file():
   name=path.relative_to(old).as_posix();expected.add(name)
   if name not in g["files"]:need(read(Q/name)==read(path)and stat.S_IMODE((Q/name).stat().st_mode)==stat.S_IMODE(path.stat().st_mode),"every unchanged copied144 source and mode")
 need({x.relative_to(Q).as_posix()for x in Q.rglob("*")if x.is_file()}==expected,"complete frozen144 source census")
 for path,pin in[(O/"new-source-controls.json",report["new_controls_sha256"]),(O/"original-source-controls/source-controls.json",report["original_controls"]["report_sha256"])]:read(path,pin)
 return report
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"fixed isolated source preparation")
 current=read(Path(__file__).resolve());derivation=json.loads(read(C/"prepare-rankn1347-original146-source-v3-derivation.json"));need(derivation["original_sha256"]=="6879b24653a978a298c30f0d86a01f4d07e59bffb460dde6f5eb523dd080203c"and sha(current)==derivation["derived_sha256"],"entire explicit corrected preparer identity");inverse(current,read(derivation["original_path"],derivation["original_sha256"]),derivation["edits"]);p=payload();reports=[completed144(p)];p["gates"]["146"]["new_directory"]=str(T/"tensor_is_set_to_rankn_v2");p["gates"]["146"]["output"]=str(B/"is-set-to-rankn1347-qualification-v2")
 for gid in("146",):
  print(json.dumps(dict(stage="prepare-rankn-original"+gid,started=True)),flush=True);reports.append(gate(gid,p["gates"][gid]))
 out=B/"rankn1347-original144-146-source-preparation-v2";out.mkdir(parents=True,exist_ok=False);dump(out/"report.json",dict(status="PASS_BOTH_RANKN1347_ORIGINAL_QUERY_SOURCE_BINDINGS_ONLY",gates=reports,no_native_or_Torch_executed=True))
if __name__=="__main__":main()
