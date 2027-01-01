#!/usr/bin/env python3
"""One new full-unit shared-loop diagnostic from the fixed full113-bound parent; no new whole-runtime qualification."""
import hashlib,json,os,re,resource,signal,stat,struct,subprocess,sys,time,traceback,types
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(600,600));resource.setrlimit(resource.RLIMIT_AS,(4294967296,4294967296));signal.alarm(600);os.nice(max(0,19-os.nice(0)))
started=time.monotonic();cpu=time.process_time()
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink(),"regular complete input")
 return{k:getattr(s,"st_"+k)for k in("dev","ino","size","mtime_ns","ctime_ns","mode","uid","gid","nlink")}
def read(p,w):
 before=physical(p);b=p.read_bytes();need(physical(p)==before,"stable whole read")
 a=pin(b)
 for k in("bytes","sha256","git_blob_sha"):
  if k in w:need(a[k]==w[k],"exact input "+str(p)+" "+k)
 return b,dict(**a,physical=before)
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole output readback");return pin(b)
def once(raw,a,b):
 need(raw.count(a)==1,"unique complete source replacement");return raw.replace(a,b)
def text_symbols(raw):
 need(len(raw)>=64 and raw[:6]==b"\x7fELF\x02\x01" and struct.unpack_from("<H",raw,16)[0]==1 and struct.unpack_from("<H",raw,18)[0]==62,"original ELF64 relocatable x86_64")
 off=struct.unpack_from("<Q",raw,40)[0];width,count,names=struct.unpack_from("<HHH",raw,58);need(width==64 and count and names<count and off+width*count<=len(raw),"whole section table")
 sections=[struct.unpack_from("<IIQQQQIIQQ",raw,off+i*width)for i in range(count)]
 def body(s):
  need(s[1]!=8 and s[4]+s[5]<=len(raw),"section file extent");return raw[s[4]:s[4]+s[5]]
 strings=body(sections[names])
 def cstring(table,at):
  need(at<len(table),"string index");end=table.find(b"\0",at);need(end>=0,"full terminated symbol");return table[at:end].decode("ascii")
 labels=[cstring(strings,s[0])for s in sections];hits=[i for i,n in enumerate(labels)if n==".text"];need(len(hits)==1,"one complete text section");ti=hits[0];text=body(sections[ti]);rows=[]
 for s in sections:
  if s[1]!=2:continue
  need(s[9]==24 and s[5]%24==0 and s[6]<count,"complete static symbol table");symbols=body(s);namestr=body(sections[s[6]])
  for i in range(0,len(symbols),24):
   name,info,other,idx,value,size=struct.unpack_from("<IBBHQQ",symbols,i)
   if info&15!=2 or idx!=ti:continue
   need(value+size<=len(text),"function text extent");rows.append(dict(name=cstring(namestr,name),offset=value,bytes=size,sha256=hashlib.sha256(text[value:value+size]).hexdigest()))
 need(len({r["name"]for r in rows})==len(rows),"unique function symbols")
 return dict(text=pin(text),section_index=ti,functions=rows)
raw=sys.stdin.buffer.read(1048577);need(len(raw)<=1048576,"bounded complete input")
q=json.loads(raw);out=Path(q["output"]);out.mkdir(parents=True,exist_ok=False)
save(out/"REQUEST.json",raw);save(out/"NATIVE_SHARED_LOOPS_UNIT.py",q["controller"].encode())
report=dict(schema="heptatorch.sgd.shared_loops.original_native_one_unit.v1",status="FAIL",native_process_started=False,native_full64_qualified=False,image_qualified=False,full_SOURCE_qualified=False,Owner_qualified=False,Core_gate_grant_issued=False,linker_executed=False,application_executed=False,VM_executed=False,Torch_executed=False,original_failed_process_rerun=False,source_proofs_not_reexecuted_on_this_host=True,source_projection=q["source_projection"],new_full113_candidate_prepared=False,global_removed_helper_caller_census_pending=True)
def checkpoint():
 tmp=out/"REPORT.partial";tmp.write_bytes(enc(report));tmp.replace(out/"REPORT.json")
try:
 inputs={};report["inputs"]={}
 roles=("parent_unit","parent_profile","parent_source_report","builder","inspector","compiler","prior4512_unit","prior4512_object","previous_shared_unit","previous_shared_object")
 for role in roles:
  inputs[role],report["inputs"][role]=read(Path(q[role]["path"]),q[role]);save(out/"fixed-inputs"/(role+".bin"),inputs[role])
 B=types.ModuleType("original_complete_builder");B.__file__=q["builder"]["path"];exec(compile(inputs["builder"],B.__file__,"exec"),B.__dict__)
 S=types.ModuleType("original_stack_inspector");exec(compile(inputs["inspector"],"<fixed4962-inspector>","exec"),S.__dict__)
 need(B.LIMITS==q["original14_limits"],"original14 exact")
 P=json.loads(inputs["parent_profile"]);R=json.loads(inputs["parent_source_report"])
 need(P["original14_limits"]==B.LIMITS and P["expected_native_sha256"]is None,"full113 candidate exact caps and no inherited image")
 need(R["status"]=="PASS_COMPLETE_SHARED_SOURCE_PROFILE_ORIGINAL64_GATES_ONLY"and R["whole_old64_and_new64_source_checks"]is True,"actual complete original source gate")
 need(R["candidate_profile"]==pin(inputs["parent_profile"])and R["retained_runtime_ABIs"]==4503 and R["all_other_complete_function_bodies_unchanged"]==4496,"exact complete source report role")
 parent=inputs["parent_unit"];actual=pin(parent);up="source82/tools/current_runtime/source/units/scan3920v1_24.hepta"
 need(R["unit24"]==actual and P["files"][up]=={k:actual[k]for k in("bytes","sha256")},"unit bound to complete prepared113 source profile")
 need(P["source_counts"]=={k:R["source_summary"][k]for k in("functions","blocks","instructions","units_planned")}and P["source_counts"]["functions"]==4523,"exact whole runtime population")
 before=B.parse_source(parent,unit=True)
 need(len(before["definitions"])==95 and len(before["imports"])==89 and len(before["signatures"])==184,"complete95 parent unit")
 old=q["before"];new=q["after"];removed=q["removed"]
 need(len(old)==16 and len(new)==16 and len(removed)==7 and set(removed)<=old.keys(),"fixed16-to16 whole source population")
 need(set(old)==(set(new)&set(old))|set(removed) and len(set(new)-set(old))==7,"nine retained plus seven replaced private definitions")
 candidate=parent;whole_edits=[]
 for name,text in old.items():
  a=text.encode();need(before["definitions"][name]==a,"whole actual parent selected body")
  b=new[name].encode()if name in new else b""
  if b:need(B.signature(B.HEADER.match(a))==B.signature(B.HEADER.match(b)),"all retained original public ABI")
  candidate=once(candidate,a,b);whole_edits.append(dict(kind="whole_function",name=name,before=a.decode(),after=b.decode()))
 added=[n for n in new if n not in old];addition="".join(new[n]for n in added).encode()
 need(candidate.endswith(b"\nend\n")and addition.startswith(b"fn "),"exact complete append boundary")
 candidate+=addition
 export_match=re.search(rb"^exports\([^\n]*\)\n",parent,re.M);need(export_match,"complete old export line")
 export_before=export_match[0];export_after=b"exports("+b",".join(n.encode()for n in [x for x in before["exports"]if x not in removed]+added)+b")\n"
 candidate=once(candidate,export_before,export_after)
 need(pin(candidate)==q["candidate_expected"],"exact frozen full candidate unit")
 reverse=once(candidate,export_after,export_before);need(reverse.endswith(addition),"whole inverse addition suffix");reverse=reverse[:-len(addition)]
 for e in reversed(whole_edits):
  a=e["before"].encode();b=e["after"].encode()
  if b:reverse=once(reverse,b,a)
  else:
   anchor=parent.index(a);prefix=parent[:anchor];following=parent[anchor+len(a):]
   prior=next((entry for entry in before["definitions"].values()if prefix.endswith(entry)),None)
   if prior is not None:
    need(reverse.count(prior)==1,"exact preceding full function insertion anchor");reverse=reverse.replace(prior,prior+a)
   else:
    first=next(iter(before["definitions"].values()));need(first==a,"first definition inverse");header=parent[:anchor];need(reverse.startswith(header),"exact unit header inverse");reverse=header+a+reverse[len(header):]
 need(reverse==parent,"complete whole-unit inverse")
 relation=save(out/"COMPLETE_UNIT_INVERSE.json",enc(dict(before=parent.decode(),after=candidate.decode(),edits=whole_edits,added_functions=added,complete_addition=addition.decode(),export_before=export_before.decode(),export_after=export_after.decode(),whole_inverse_equal=True,all_retained_ABIs_preserved=True,new_physical_exports_not_independently_qualified=True)))
 after=B.parse_source(candidate,unit=True)
 need(after["imports"]==before["imports"]and all(after["signatures"][n]==s for n,s in before["signatures"].items()if n not in removed),"all retained declarations and original89 imports unchanged")
 need(all(after["definitions"][n]==body for n,body in before["definitions"].items()if n not in old),"all79 other original complete bodies unchanged")
 need(all(after["definitions"][n]==text.encode()for n,text in new.items()),"all16 exact complete new bodies")
 need(all(n not in after["signatures"]and b'{"function":"'+n.encode()+b'"}'not in candidate for n in removed),"removed private names not declared or called in this unit")
 report["complete_unit_inverse"]=relation

 need(len(after["definitions"])==95 and len(after["imports"])==89 and len(after["signatures"])==184 and set(after["exports"])==after["definitions"].keys(),"complete95/89/184 declared and exported source")
 for name,body in after["definitions"].items():
  header=B.HEADER.match(body);entry=re.search(rb"entry\((\w+)\)\n",header[0]);first=re.search(rb"^block "+entry[1]+rb"\(([^\n]*)\)$",body,re.M);need(first and header[2]==first[1],"all95 exact named entry tuples")
  names=[]
  for x in re.findall(rb"^block \w+\(([^\n]*)\)$",body,re.M):names.extend(p.split(b":")[0]for p in x.split(b",")if p)
  names.extend(re.findall(rb"^  (\w+):\w+ = ",body,re.M));need(len(names)==len(set(names)),"all95 global typed SSA names unique")
 source=save(out/"candidate/input.hepta",candidate)
 prior_sizes={}
 for label in("prior4512","previous_shared"):
  prior_machine=S.inspect(inputs[label+"_unit"],inputs[label+"_object"]);save(out/label/"MACHINE.json",enc(prior_machine));sizes=text_symbols(inputs[label+"_object"]);save(out/label/"TEXT_SYMBOLS.json",enc(sizes));prior_sizes[label]=sizes
  need(set(r["name"]for r in sizes["functions"])==B.parse_source(inputs[label+"_unit"],unit=True)["definitions"].keys(),"complete prior function symbol population "+label)
 tool=out/"fixed-original-compiler";save(tool,inputs["compiler"]);tool.chmod(0o500)
 report.update(original14_limits=B.LIMITS,candidate_unit=source,parent_complete_profile=pin(inputs["parent_profile"]),parent_actual_source_report=pin(inputs["parent_source_report"]),source_counts={k:after[k]for k in("functions","blocks","instructions")},prior4512_object=pin(inputs["prior4512_object"]),prior4512_text=prior_sizes["prior4512"]["text"],previous_shared_object=pin(inputs["previous_shared_object"]),previous_shared_text=prior_sizes["previous_shared"]["text"],compiler_child_timeout_seconds=120)
 checkpoint();st=time.monotonic();report["native_process_started"]=True;checkpoint()
 try:
  process=subprocess.run([str(tool)],input=candidate,capture_output=True,cwd=out/"candidate",env={"PATH":""},timeout=120)
  stdout,stderr=process.stdout,process.stderr
  terminal=dict(exit_code=process.returncode,timed_out=False,child_reaped=True,stdout_EOF=True,stderr_EOF=True)
 except subprocess.TimeoutExpired as e:
  stdout,stderr=e.stdout or b"",e.stderr or b"";terminal=dict(exit_code=None,timed_out=True,child_reaped=True,stdout_EOF=False,stderr_EOF=False)
  terminal.update(stdout=save(out/"candidate/stdout.original",stdout),stderr=save(out/"candidate/stderr.original",stderr),elapsed_seconds=time.monotonic()-st)
  save(out/"candidate/TERMINAL.json",enc(terminal));report["native_terminal"]=terminal;checkpoint();raise
 terminal.update(stdout=save(out/"candidate/stdout.original",stdout),stderr=save(out/"candidate/stderr.original",stderr),elapsed_seconds=time.monotonic()-st)
 save(out/"candidate/TERMINAL.json",enc(terminal));report["native_terminal"]=terminal;checkpoint()
 need(terminal["exit_code"]==0 and not stderr and 64<=len(stdout)<=B.LIMITS["object_bytes"],"original full-unit native compiler")
 machine=S.inspect(candidate,stdout);report["machine"]=save(out/"candidate/MACHINE.json",enc(machine));sizes=text_symbols(stdout);report["text_symbols"]=save(out/"candidate/TEXT_SYMBOLS.json",enc(sizes))
 need(set(r["name"]for r in sizes["functions"])==after["definitions"].keys(),"complete95 function symbol population")
 report.update(actual_text=sizes["text"],text_delta_against_prior4512=sizes["text"]["bytes"]-prior_sizes["prior4512"]["text"]["bytes"],text_delta_against_previous_shared=sizes["text"]["bytes"]-prior_sizes["previous_shared"]["text"]["bytes"],comparison_scope="Whole actual text sections. Prior4512 is the original fixed F32-only unit; previous_shared is the95-definition mode/width parent. The current unit shares all four legacy/v4 loop pairs with mode-first accessors. No new full113 composition or global caller admission is claimed.",all95_original_machine_inspector_passed=True)
 for role in inputs:read(Path(q[role]["path"]),q[role])
 report["status"]="PASS_COMPLETE_SHARED_LOOPS_UNIT_ORIGINAL_NATIVE_DIAGNOSTIC_ONLY"
except BaseException as e:report.update(error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc())
finally:
 report.update(elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,children_cpu_seconds=resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime+resource.getrusage(resource.RUSAGE_CHILDREN).ru_stime,observed=dict(CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),AS=list(resource.getrlimit(resource.RLIMIT_AS)),nice=os.nice(0),maxrss_native_units=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss))
 checkpoint();signal.alarm(0);print(json.dumps(dict(status=report["status"],error=report.get("error"),native_terminal=report.get("native_terminal"),report=pin(enc(report)),actual_text=report.get("actual_text"),text_delta_against_prior4512=report.get("text_delta_against_prior4512"),text_delta_against_previous_shared=report.get("text_delta_against_previous_shared")),sort_keys=True))
sys.exit(0 if report["status"].startswith("PASS_")else 1)
