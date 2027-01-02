#!/usr/bin/env python3
import hashlib
from pathlib import Path
_COMMON=Path(__file__).with_name("COMMON.py")
_RAW=_COMMON.read_bytes()
assert len(_RAW)==13318 and hashlib.sha256(_RAW).hexdigest()=="60ea03a476d0d1625006a4470ba1618adaacc91c7dcac2ac75581ec04bf7a827"
exec(compile(_RAW,str(_COMMON),"exec",dont_inherit=True,optimize=0),globals())
import codecs,zlib
_HEADER_JOIN=Path(__file__).with_name("HEADER_JOIN.py")
_HEADER_RAW=_HEADER_JOIN.read_bytes()
assert len(_HEADER_RAW)==11855 and hashlib.sha256(_HEADER_RAW).hexdigest()=="1f19888a48e8a1373f0f004edf5eb8984c0a9c844247969825f278d06a691a2a"
exec(compile(_HEADER_RAW,str(_HEADER_JOIN),"exec",dont_inherit=True,optimize=0),globals())
STAGES=("bootstrap","native","machine","paired")
def common_argv(a,file):
 return ["/usr/bin/python3","-I","-S","-B",str(a.repo/PREFIX/file),"--repo",str(a.repo),"--root",str(a.root),"--manifest-bytes",str(a.manifest_bytes),"--manifest-sha256",a.manifest_sha256,"--head",a.head]
def decode_complete(raw,want,wbits,lines=None,retain=False):
 expected=want["bytes"];need(type(expected)is int and 0<expected<=536870912,"bounded entire decoded proof")
 z=zlib.decompressobj(wbits);h=hashlib.sha256();g=hashlib.sha1(b"blob "+str(expected).encode()+b"\0");n=0;nl=0;last=None;first=bytearray();parts=[];utf=codecs.getincrementaldecoder("utf-8")("strict")
 def feed(b):
  nonlocal n,nl,last
  if not b:return
  n+=len(b);need(n<=expected,"complete decoded proof cap");h.update(b);g.update(b);utf.decode(b,False);nl+=b.count(b"\n");last=b[-1]
  if b"\n"not in first:
   take=b.split(b"\n",1)[0];need(len(first)+len(take)<=65536,"bounded complete first proof record");first.extend(take)
   if b"\n"in b:first.extend(b"\n")
  if retain:parts.append(b)
 for off in range(0,len(raw),65536):
  chunk=raw[off:off+65536]
  while chunk:
   need(not z.eof,"one compressed stream only");part=z.decompress(chunk,1048576);feed(part);chunk=z.unconsumed_tail
   need(not z.unused_data,"no bytes after compressed EOF")
 feed(z.flush());utf.decode(b"",True)
 need(z.eof and not z.unused_data and not z.unconsumed_tail and n==expected and h.hexdigest()==want["sha256"],"complete strict compressed EOF/checksum/full decoded identity")
 if "git_blob_sha"in want:need(g.hexdigest()==want["git_blob_sha"],"whole decoded Git identity")
 if lines is not None:need(nl==lines and last==10,"every full JSONL line and final newline")
 return {"bytes":n,"sha256":h.hexdigest(),"git_blob_sha":g.hexdigest(),"lines":nl,"single_stream_EOF":True,"UTF8_complete":True},b"".join(parts)if retain else None,bytes(first).rstrip(b"\n")
def bound_path(root,value):
 p=clean(Path(value));need(str(p)==value and p.is_relative_to(root),"same exact current physical output root");return p
def launch(a,stage,sr,sraw):
 la=types.SimpleNamespace(**vars(a));la.stage=stage
 path=a.repo/PREFIX/"LAUNCH_STAGE.py";mod=module(read(path)[0],path,"_disp8_final_launcher")
 base=a.root/("launch-"+stage);qraw,_=read(base/"REQUEST.json");traw,_=read(base/"TERMINAL.json");q,t=parse(qraw),parse(traw)
 same(q["argv"],mod.command(la),"exact original systemd launch argv")
 need(q["stage"]==t["stage"]==stage and q["unit"]==t["unit"]==sr["unit"]==mod.unit_name(la)and q["head"]==t["head"]==a.head and q["run_id"]==t["run_id"]==a.run_id and q["attempt"]==t["attempt"]==1,"all actual launch roles")
 need(q["uid"]==os.getuid()and q["gid"]==os.getgid()and q["stage_RuntimeMax_seconds"]==600 and q["stage_MemoryMax_bytes"]==4294967296 and q["stage_CPU_limit"]=="infinity","actual original launcher resources")
 same(t["request"],short(pin(qraw)),"entire actual launcher request")
 need(t["status"]=="PASS_EXACT_SERVICE_WAIT_AND_BOTH_STREAMS"and t["systemd_run_exit_code"]==0 and t["wait_returned"]is True and t["stdout_EOF"]is True and t["stderr_EOF"]is True and t["timed_out"]is False and t["actual_live_properties_verified"]is True and t["elapsed_seconds"]<=660,"actual complete systemd wait and both streams")
 before=parse(read(base/"MANAGER_BEFORE.json")[0]);live=parse(read(base/"MANAGER_LIVE.json")[0]);after=parse(read(base/"MANAGER_AFTER.json")[0])
 need(before["properties"]["Id"]==mod.unit_name(la)+".service"and before["properties"]["LoadState"]=="not-found","actual new unit absent before execution")
 p=mod.validate_live(la,live);need(mod.validate_dead(la,after,live)==t["final_unit_state"],"same final actual service state")
 need(p["InvocationID"]==t["live_invocation"]and int(p["MainPID"])==t["live_PID"]==sr["actual_cgroup_before"]["pid"]==sr["actual_cgroup_after"]["pid"],"actual manager PID equals original running observer")
 need("/sys/fs/cgroup"+p["ControlGroup"]==sr["actual_cgroup_before"]["root"]==sr["actual_cgroup_after"]["root"],"actual manager and both cgroup observations agree")
 stdout,_=read(base/"stdout",t["stdout"]);stderr,_=read(base/"stderr",t["stderr"]);need(not stderr,"whole successful service stderr empty")
 tail=stdout.splitlines();need(tail,"actual whole service stdout");last=parse(tail[-1]);need(last["stage"]==stage and last["status"]==sr["status"],"last actual stdout stage status");same(last["report"],pin(sraw),"whole stdout stage report identity")
 return {"request":pin(qraw),"terminal":pin(traw),"stdout":pin(stdout),"stderr":pin(stderr),"actual_invocation":p["InvocationID"],"actual_main_PID":int(p["MainPID"])}
def bootstrap(a,r):
 root=a.root/"bootstrap/result";need(r["actual_native_processes"]==r["native_process_attempts"]==len(r["processes"])==17,"entire actual17")
 result=[]
 for index,t in enumerate(r["processes"],1):
  base=bound_path(root,t["directory"]);need(base.parent==root/"processes"and base.name.startswith(str(index).zfill(2)+"-"),"exact actual bootstrap order")
  qb,_=read(base/"REQUEST.json",t["request"]);tb,_=read(base/"TERMINAL.json");q=parse(qb);same(parse(tb),t,"complete terminal equals original report entry")
  start=parse(read(base/"START.json")[0]);need(start["new_process_identity"]is True and start["pid"]==t["pid"]==start["owned_process_group"],"actual owned process identity")
  need(q["CPU_seconds"]==q["wall_seconds"]==60 and q["outer_total_seconds"]==600 and q["RLIMIT_AS_bytes"]==4294967296 and q["nice"]==19,"original actual per-tool budget")
  need(q["argv"]==[str(base/"actual-exe.bin")]and q["actual_executable"]["path"]==str(base/"actual-exe.bin")and q["stdin"]["path"]==str(base/"stdin.bin"),"complete bootstrap argv and input roles")
  same(q["actual_executable"],start["executable"],"same actual executable");same(q["stdin"],start["stdin"],"same actual stdin")
  exe=read(base/"actual-exe.bin",q["actual_executable"])[0];sin=read(base/"stdin.bin",q["stdin"])[0];sout=read(base/"stdout.bin",t["streams"]["stdout"])[0];serr=read(base/"stderr.bin",t["streams"]["stderr"])[0]
  need(t["exit_code"]==0 and t["wait_status"]==0 and t["status"]=="PASS"and t["wait_returned"]is True and t["stdout_EOF"]is True and t["stderr_EOF"]is True and t["actual_resource_pass"]is True and t["process_group_observed_absent"]is True and t["timed_out"]is False and t["resource_or_capture_failure"]is None and t["total_CPU_seconds"]<=60 and t["elapsed_seconds"]<=60 and not serr,"each complete original bootstrap terminal")
  result.append({"request":pin(qb),"terminal":pin(tb),"executable":pin(exe),"stdin":pin(sin),"stdout":pin(sout),"stderr":pin(serr)})
 for row in r["generations"]:read(bound_path(root,row["image"]["path"]),row["image"])
 need(r["self_hosted_generation1_equals_generation2"]is True and r["all_fixed_inputs_physically_unchanged"]is True and r["all_actual_CPU_seconds_including_parent"]<=600 and r["elapsed_seconds"]<=600,"entire bootstrap original whole budget")
 first=read(root/"products/rel8-generation-1-compiler",COMPILER)[0];second=read(root/"products/rel8-generation-2-compiler",COMPILER)[0];need(first==second,"two new self-hosted generations exact")
 return result
def native(a,r):
 root=a.root/"native/result";cold=root/"cold";br,_=read(cold/"build.json",r["build"]);j=parse(br)
 need(r["build"]["path"]==str(cold/"build.json")and r["status"]=="PASS_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC_ONLY"and r["whole_inputs_after_equal"]is True and r["aggregate_cgroup_enforced"]is False and r["hard_resource_qualification"]is False,"unchanged original conservative observer scope")
 same(j["processes"],r["products"]["actual_tool_processes"],"all65 original records");same(j["limits"],LIMITS,"all original caps")
 need(j["status"]=="PASS_NATIVE_BUILD_ONLY"and j["objects_reused"]is False and j["all_inputs_unchanged"]is True and j["link_exit"]==0 and len(j["units"])==64 and len(j["processes"])==65,"all original fresh64 plus one link")
 for k,v in COUNTS.items():need(type(j[k])is int and j[k]==v,"actual source count "+k)
 need(j["compiler_sha256"]==COMPILER["sha256"]and j["source_sha256"]==SOURCE["sha256"],"actual fixed new compiler and exact source")
 rb=read(root/"builder.stdout",r["builder_stdout"])[0];eb=read(root/"builder.stderr",r["builder_stderr"])[0];need(not eb,"whole original builder stderr")
 result=[]
 for unit,p,prod in zip(j["units"],j["processes"][:64],r["products"]["objects"]):
  name=unit["name"];need(name==p["name"]==prod["name"]and re.fullmatch("[A-Za-z0-9_]+",name),"whole actual unit ordering")
  src=read(cold/(name+".hepta"),{"bytes":p["input_bytes"],"sha256":p["input_sha256"]})[0];obj=read(cold/(name+".o"),{"bytes":p["stdout_bytes"],"sha256":p["stdout_sha256"]})[0];err=read(cold/(name+".stderr"),{"bytes":p["stderr_bytes"],"sha256":p["stderr_sha256"]})[0]
  need(p["started"]is True and p["exit_code"]==0 and p["stdout_EOF"]is True and p["stderr_EOF"]is True and p["elapsed_seconds"]<=120 and not p.get("timed_out",False)and not err,"whole original compiler terminal")
  same(short(prod["object"]),short(pin(obj)),"actual object product");same(short(prod["source"]),short(pin(src)),"actual source product");same(short(prod["stderr"]),short(pin(err)),"actual stderr product")
  need(unit["object_bytes"]==len(obj)and unit["object_sha256"]==pin(obj)["sha256"]and unit["source_sha256"]==pin(src)["sha256"]and unit["compiler_exit"]==unit["compiler_stderr_bytes"]==0,"complete unit bindings")
  result.append({"name":name,"source":pin(src),"object":pin(obj),"stderr":pin(err),"terminal":p})
 p=j["processes"][-1];need(p["name"]=="link"and p["started"]is True and p["exit_code"]==0 and p["stdout_EOF"]is True and p["stderr_EOF"]is True and p["elapsed_seconds"]<=120 and not p.get("timed_out",False),"one original linker terminal")
 lr=read(cold/"link.request.bin",{"bytes":p["input_bytes"],"sha256":p["input_sha256"]})[0];image=read(cold/"heptatorch",IMAGE)[0];err=read(cold/"link.stderr",{"bytes":p["stderr_bytes"],"sha256":p["stderr_sha256"]})[0]
 need(not err and p["stdout_bytes"]==len(image)and p["stdout_sha256"]==pin(image)["sha256"]and j["native_bytes"]==len(image)and j["native_sha256"]==pin(image)["sha256"],"whole fresh linked image")
 same(short(r["products"]["link_request"]),short(pin(lr)),"whole original link input");same(short(r["products"]["image"]),short(pin(image)),"whole original fresh image product")
 read(cold/"runtime.hepta",SOURCE);read(cold/"toolchain/stack-module-compiler",COMPILER)
 return {"build":pin(br),"all64":result,"link_request":pin(lr),"image":pin(image),"link_terminal":p,"builder_stdout":pin(rb),"builder_stderr":pin(eb)}
def machine(a,r,n):
 root=a.root/"machine-controls/result";p=r["complete_machine_proof"];need(p["compressed"]["path"]==str(root/"COMPLETE64_MACHINE_STACK_PROOF.json.zlib"),"same complete machine proof role")
 compressed=read(root/"COMPLETE64_MACHINE_STACK_PROOF.json.zlib",p["compressed"])[0];decoded,body,_=decode_complete(compressed,p["decoded"],15,retain=True);j=parse(body)
 need(len(j["units"])==64 and len(j["original_processes"])==65 and len(j["original_computation_blocks"])==5 and j["all64_call_matrices_recomputed"]is True and j["all64_machine_frames_decoded"]is True,"whole original machine proof population")
 same(j["original_limits"],LIMITS,"whole machine proof original caps");same(j["original_processes"],[x["terminal"]for x in n["all64"]]+[n["link_terminal"]],"entire proof original65 terminals")
 same(short(j["native"]),IMAGE,"entire proof fresh image");same(j["complete_stack"]["required_stack_bytes"],471744,"complete fixed stack")
 need(r["all113_package_versions_rechecked"]is True and r["original65_process_records_fully_verified"]is True and r["imported_call_occurrences"]==27476 and r["image_headroom_bytes"]==524288,"complete113 physical source and all imported call occurrences")
 header=read(bound_path(root,r["complete_current_image_startup_stack"]["path"]),r["complete_current_image_startup_stack"])[0]
 return {"original_supervisor_terminal":machine_terminal(a,r),"compressed":pin(compressed),"decoded":decoded,"whole_startup":pin(header),"complete_header_evidence":parse(header),"all64":True,"all65":True}

def machine_terminal(a,r):
 base=a.root/"machine-process";qb=read(base/"REQUEST.json")[0];tb=read(base/"TERMINAL.json")[0];q,t=parse(qb),parse(tb)
 argv=["/usr/bin/python3","-I","-S","-B",str(a.root/"machine-controls/RUN_MACHINE64.py")]
 same(q["argv"],argv,"entire actual MACHINE child argv")
 need(q["cpu_seconds"]is None and q["observed_RLIMIT_CPU"]==[-1,-1]and q["wall_seconds"]==600 and q["RLIMIT_AS_bytes"]==4294967296 and q["nice"]==19,"original actual MACHINE child resources")
 same(q["wrapper"],short(pin(role(a,"machine_supervisor")[1])),"whole unchanged original MACHINE supervisor")
 same(t["request"],short(pin(qb)),"whole actual MACHINE request")
 need(t["status"]=="PASS"and t["spawned"]is True and t["exit_code"]==0 and t["wait_returned"]is True and t["stdout_EOF"]is True and t["stderr_EOF"]is True and t["timed_out"]is False and t["actual_resources_pass"]is True and t["elapsed_seconds"]<=600,"actual MACHINE complete terminal")
 need(q["native_started"]is False and t["native_started"]is False and q["aggregate_cgroup_qualification"]is False and t["aggregate_cgroup_qualification"]is False,"original conservative child scope retained")
 out=read(base/"stdout",t["stdout"])[0];err=read(base/"stderr",t["stderr"])[0];need(not err and out,"whole actual MACHINE streams")
 last=parse(out.splitlines()[-1]);need(last["status"]==r["status"],"actual MACHINE stdout status")
 return {"request":pin(qb),"terminal":pin(tb),"stdout":pin(out),"stderr":pin(err),"original_supervisor":pin(role(a,"machine_supervisor")[1])}
def paired_census(units,r):
 need(type(units)is list and len(units)==64,"all64 complete function summaries")
 keys={"defined_functions","imported_functions","instructions","rel8_replacements","short_jmp_replacements","short_je_replacements","branch_bytes_saved","direct_calls","imported_calls","branches","helper_instructions","helper_calls"}
 total={k:0 for k in keys};functions={};names=[]
 for u in units:
  need(type(u["name"])is str and u["name"]not in names and set(u["counts"])==keys,"unique64 and all original count fields");names.append(u["name"])
  c=u["counts"];need(all(type(v)is int and v>=0 for v in c.values()),"whole exact nonnegative count types")
  observed={k:0 for k in keys};observed["imported_functions"]=c["imported_functions"]
  for f in u["functions"]:
   key=f["id"];need(type(key)is str and key.startswith(u["name"]+"/")and key not in functions and type(f["helper"])is bool,"all unique full function roles")
   functions[key]=f;observed["defined_functions"]+=not f["helper"];observed["instructions"]+=f["instructions"]
   for k in("rel8_replacements","branch_bytes_saved","branches"):observed[k]+=f[k]
   observed["short_jmp_replacements"]+=f["short_jmp"];observed["short_je_replacements"]+=f["short_je"]
   observed["direct_calls"]+=len(f["calls"])
   for c0 in f["calls"]:
    same({k:v for k,v in c0["old"].items()if k!="operand"},{k:v for k,v in c0["new"].items()if k!="operand"},"every complete function call target")
    observed["imported_calls"]+=c0["old"]["kind"]=="import"
   if f["helper"]:observed["helper_instructions"]+=f["instructions"];observed["helper_calls"]+=len(f["calls"])
   need(f["rel8_replacements"]==f["short_jmp"]+f["short_je"]and f["branch_bytes_saved"]==3*f["short_jmp"]+4*f["short_je"]==f["old_extent"][1]-f["new_extent"][1],"each complete function exact width accounting")
  same(observed,c,"entire function rows independently sum to each unit census")
  need(u["old_text"]["bytes"]-u["new_text"]["bytes"]==c["branch_bytes_saved"],"each full executable-section size")
  for k in keys:total[k]+=c[k]
 same(total,r["counts"],"all64 complete function populations independently summed")
 need(total["defined_functions"]==4701 and total["instructions"]==2601320 and total["rel8_replacements"]==38585 and total["imported_calls"]==27476,"fixed exact-D7 whole64 population observed before RCX stage")
 need(r["all64_source_imported_call_occurrences"]==27476 and r["RCX_code_address_scope"]["functions"]==len(functions)and r["RCX_code_address_scope"]["all_reachable_RCX_reads_checked"]is True,"complete RCX function scope")
 return total,functions,names
def audit_paired_records(raw,decoded,functions,names,counts):
 import gzip,io
 expected={"fixed-authority":1,"new-recovered-old-side-and-current-machine-binding":1,"complete-object-input":128,"entire-source-and-native65-binding":2,"whole-profile-two-field-inverse":1,"complete-active-builder-inverse":1,"function":len(functions),"RCX-code-address-dataflow":len(functions),"linked-relocation":2*counts["imported_calls"],"whole-linked-image":2,"complete-header-relation":1}
 seen={k:0 for k in expected};function_seen=set();rcx_seen=set();objects=set();bindings=set();linked=set();instruction_counts={k:0 for k in functions};changes={k:[0,0]for k in functions};lines=0
 with gzip.GzipFile(fileobj=io.BytesIO(raw),mode="rb")as stream:
  for line in stream:
   need(line.endswith(b"\n")and len(line)<=decoded["bytes"],"whole bounded JSONL record");v=parse(line);lines+=1
   if type(v)is list:
    need(len(v)==8 and v[0]in functions and type(v[1])is int and v[1]==instruction_counts[v[0]],"one exact ordered complete instruction record")
    f=functions[v[0]];need(v[0]in function_seen and v[1]<f["instructions"]and all(type(v[k])is int and v[k]>=0 for k in(2,3)),"typed complete instruction positions")
    instruction_counts[v[0]]+=1
    need(type(v[4])is str and type(v[5])is str and re.fullmatch("(?:[0-9a-f]{2})+",v[4])and re.fullmatch("(?:[0-9a-f]{2})+",v[5]),"whole original/new instruction bytes")
    relation=v[6];need(relation in("identical","same-call-target","same-branch-target","same-jmp-target-rel32-to-rel8","same-je-target-rel32-to-rel8"),"only admitted instruction relation")
    if relation=="identical":need(v[4]==v[5]and v[7]is None,"every opaque instruction unchanged")
    elif relation.startswith("same-jmp-"):changes[v[0]][0]+=1;need(len(v[4])-len(v[5])==6,"actual JMP byte saving")
    elif relation.startswith("same-je-"):changes[v[0]][1]+=1;need(len(v[4])-len(v[5])==8,"actual JE byte saving")
    continue
   need(type(v)is dict and v.get("kind")in expected,"all complete proof record kinds")
   kind=v["kind"];seen[kind]+=1;need(seen[kind]<=expected[kind],"no duplicate excess proof record")
   if kind=="function":
    key=v["id"];need(key in functions and key not in function_seen,"one complete function record");function_seen.add(key);f=functions[key]
    for k in("helper","instructions","frame","old_extent","new_extent"):same(v[k],f[k],"complete function proof/summary "+k)
   elif kind=="RCX-code-address-dataflow":
    key=v["id"];need(key in functions and key not in rcx_seen,"one complete RCX record");rcx_seen.add(key);f=functions[key]
    states=v["complete_instruction_states"];need(v["all_instructions"]==len(states)==f["instructions"]and all(type(x)is int and -1<=x<=3 for x in states),"whole original RCX state lattice")
    need(v["reachable_instructions"]==sum(x>=0 for x in states),"whole reachable-state population")
    same(v["actual_machine_calls"],sorted({x["old"]["global_id"]for x in f["calls"]}),"full RCX call graph")
   elif kind=="complete-object-input":
    key=(v["side"],v["unit"]);need(v["side"]in("old","new")and v["unit"]in names and key not in objects,"all128 original object roles");objects.add(key)
   elif kind=="entire-source-and-native65-binding":
    need(v["side"]in("old","new")and v["side"]not in bindings,"both complete source/build bindings");bindings.add(v["side"])
    same({k:v["source_summary"][k]for k in COUNTS},COUNTS,"whole pair source population");need(v["source_summary"]["source_sha256"]==SOURCE["sha256"]and v["source_summary"]["complete_core_bodies_matched"]==4671 and v["imported_call_occurrences"]==27476,"whole paired original source and imports")
   elif kind=="whole-linked-image":
    need(v["side"]in("old","new")and v["side"]not in linked,"both complete linked images");linked.add(v["side"]);need(v["relocations"]==27476,"whole image relocation census")
 same(seen,expected,"all original proof record populations")
 for key,f in functions.items():
  need(instruction_counts[key]==f["instructions"]and changes[key]==[f["short_jmp"],f["short_je"]],"each whole function instruction/replacement population")
 need(function_seen==rcx_seen==set(functions)and len(objects)==128 and bindings==linked=={"old","new"},"entire original128/CFG/RCX/two-image scope")
 expected_lines=sum(expected.values())+counts["instructions"]
 need(lines==decoded["lines"]==expected_lines and lines==2665815,"complete decoded proof record census including all RCX and relocations")
 return {"record_counts":expected,"instruction_records":counts["instructions"],"lines":lines,"all128_objects":True,"all_function_and_RCX_records":True,"all_instruction_rows":True,"all_linked_relocations":True,"single_stream_EOF":True}

def paired(a,r,m):
 root=a.root/"paired/result";raw=read(root/"COMPLETE_INSTRUCTION_RELATION.jsonl.gz",r["complete_proof"])[0];w={"bytes":r["proof_decoded"]["decoded_bytes"],"sha256":r["proof_decoded"]["decoded_sha256"]}
 decoded,_,first=decode_complete(raw,w,31,r["proof_decoded"]["lines"])
 authority=parse(first);control=read(a.root/"paired-controls/READ_COMPLETE_REL8_RELATION.py")[0];same(authority["controller"],pin(control),"complete proof exact executed paired controller");same(authority["original14"],LIMITS,"whole proof original14")
 functions=None;units=None
 names={"full_function_relations":"COMPLETE_ALL64_FUNCTION_RELATIONS.json","full_linked_image_relations":"COMPLETE_LINKED_IMAGES.json","full_header_relation":"COMPLETE_HEADER_RELATION.json","full_source_relation":"COMPLETE_SOURCE_PAIR_BINDING.json"};bodies={};linked=None;header_join=None
 for key,name in names.items():
  b=read(root/name,r[key])[0];v=parse(b);bodies[key]=pin(b)
  if key=="full_function_relations":
   units=v;counts,functions,unitnames=paired_census(v,r)
  elif key=="full_linked_image_relations":need(set(v)=={"old","new"},"entire two linked images");linked=v
  elif key=="full_header_relation":
   h=m["complete_header_evidence"];need(linked is not None,"whole two-image relation read before header join")
   model_path=a.root/"machine-controls/CHECK_COMPLETE_ORIGINAL_HEADER.py"
   need(h["complete_original_model"]["path"]==str(model_path),"exact actual MACHINE HIA model role")
   original_inputs={"header_model":read(model_path,h["complete_original_model"])[0]}
   frozen_paths={"header_parent_source":ORIGINAL_ARTIFACT/"toolchain/build/sources/parent-linker.hepta","header_candidate_source":ORIGINAL_ARTIFACT/"toolchain/build/sources/candidate-linker.hepta","header_source_derivation":ORIGINAL_ARTIFACT/"toolchain/build/sources/page_stack_source.py"}
   need(set(h["complete_actual_linker_sources"])==set(frozen_paths),"all original actual linker roles")
   for role,path in frozen_paths.items():
    want=h["complete_actual_linker_sources"][role];need(want["path"]==str(path),"exact complete original linker source role");original_inputs[role]=read(path,want)[0]
   old_image=read(OLD_NATIVE/"cold/heptatorch",r["old_image"])[0];new_image=read(a.root/"native/result/cold/heptatorch",IMAGE)[0]
   header_join=verify_complete_header_evidence(v,h,linked,old_image,new_image,original_inputs)
  else:
   need(v["all112_nonprofile_roles_compared"]is True and v["all64_HIA_source_bytes_equal"]is True and v["only_changed_nonprofile_members"]==["tools/current_runtime/build.py"],"whole exact source pair and compiler-only change")
   same(v["all14_caps"],LIMITS,"paired source all14")
 need(functions is not None and units is not None,"entire function evidence read")
 record_audit=audit_paired_records(raw,decoded,functions,unitnames,counts)
 need(r["completed_units"]==64 and r["all128_objects_whole_read"]is True and r["all_function_symbols_relocations_compared"]is True and r["all_instructions_compared"]is True and r["full_two_image_bytes_reconstructed"]is True and r["all_current_input_physical_versions_unchanged"]is True,"whole pair complete raw proof and predicates")
 same(short(r["new_image"]),IMAGE,"whole paired new image");need(r["image_saved_bytes"]==131072 and r["new_image_headroom"]==524288,"actual measured exact image saving")
 need(header_join is not None,"complete actual MACHINE-HIA and paired-header evidence join")
 return {"compressed":pin(raw),"decoded":decoded,"all_auxiliary_complete_files":bodies,"counts":counts,"complete_record_audit":record_audit,"complete_header_evidence_join":header_join}
def main():
 a=args(("run-id","attempt"));bounded(90,120,2147483648);begin=time.monotonic();cpu=time.process_time();need(a.attempt=="1"and re.fullmatch("[0-9]+",a.run_id),"one actual new first attempt")
 _,mh=checkout(a);e,c,_=package(a)
 for file,name,budget,status in(("RESTORE_INPUTS.py","restore-process",(60,90,536870912),"PASS_COMPLETE_ORIGINAL_INPUTS_AND_EXACT_NEW113"),("CHECK_SOURCE.py","source-process",(10,15,268435456),"PASS_EXACT_CURRENT113_SOURCE")):preceding_process(a,name,common_argv(a,file),*budget,status)
 sg=parse(read(a.root/"source/SOURCE_CHECK_REPORT.json")[0]);need(sg["head"]==a.head and sg["all113_bytes_and_versions_rechecked"]is True,"same whole actual source gate")
 reports={};stages={}
 for stage in STAGES:
  sr,_=prior_stage(a,stage,a.run_id,a.attempt);sraw=read(a.root/stage/"CI_STAGE_REPORT.json")[0];expected=a.root/"machine-controls/result/REPORT.json"if stage=="machine"else a.root/stage/"result/REPORT.json"
  need(sr["original_report_path"]==str(expected),"fixed complete original report role")
  raw=read(expected,sr["original_report"])[0];reports[stage]=parse(raw);stages[stage]={"actual_service":pin(sraw),"original_report":pin(raw),"launch":launch(a,stage,sr,sraw)}
 binding_process=preceding_process(a,"recovery-bind-process",common_argv(a,"BIND_RECOVERED.py"),10,15,268435456,"PASS_COMPLETE_NEW348_INPUT_BINDING")
 admission=parse(read(a.root/"recovery-controls/BIND_ADMISSION.json")[0]);need(admission["all348_checked"]is True and admission["head"]==a.head,"same actual348 recovery binding")
 read(RECOVERY/"controls/RECOVERED_NATIVE_IMAGE_BINDING.json",admission["binding"])
 oldscope=types.SimpleNamespace(**vars(a));oldscope.root=RECOVERY/"controls"
 oldsource=preceding_process(oldscope,"source-process-v1",["/usr/bin/python3","-I","-S","-B",str(RECOVERY/"release-carrier/ENTRY.py"),"--package",str(OLD_PACKAGE),"check"],10,15,268435456,"PASS_COMPLETE110_SOURCE_ONLY")
 boots=bootstrap(a,reports["bootstrap"]);n=native(a,reports["native"]);m=machine(a,reports["machine"],n);p=paired(a,reports["paired"],m)
 e.recheck(c);recheck();r={"schema":"heptatorch.rel8-exact-D7.formal-ci.complete-original17-65-64-paired.v1","status":"PASS_COMPLETE_NEW_BOOTSTRAP17_NATIVE65_MACHINE64_PAIRED_AND_ACTUAL_CGROUPS","head":a.head,"run_id":a.run_id,"attempt":1,"manifest":mh,"source":SOURCE,"profile":PROFILE,"source_counts":COUNTS,"new_compiler":COMPILER,"new_image":IMAGE,"all14_original_caps":LIMITS,"stage_reports":stages,"all17_original_processes":boots,"all65_original_processes_and_products":n,"complete_machine_proof":m,"complete_paired_proof":p,"whole_source_gate":sg,"old_source_process":oldsource,"actual348_binding":admission,"binding_process":binding_process,"all_physical_inputs_rechecked":True,"old_original_reports_rewritten":False,"old_actual_invocations_reused":False,"applications_executed":False,"SOURCE_Core_admission":False,"whole_PyTorch_qualification":False,"runtime_default_promoted":False,"CPU_seconds":time.process_time()-cpu,"elapsed_seconds":time.monotonic()-begin}
 need(r["CPU_seconds"]<=90 and r["elapsed_seconds"]<=120,"original final90CPU120wall2GiB")
 rr=put(a.root/"final/REPORT.json",r);signal.alarm(0);print(json.dumps({"status":r["status"],"report":short(rr)},sort_keys=True))
if __name__=="__main__":main()
