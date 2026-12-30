"""Focused current getter verification; no SOURCE, compiler or native execution."""
import ast,base64,copy,hashlib,json,os,re,resource,signal,stat,sys,time,traceback,types,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824))
resource.setrlimit(resource.RLIMIT_CPU,(60,60))
signal.alarm(60)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pairs(items):
 d={}
 for k,v in items:need(k not in d,"unique JSON object key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=pairs,parse_constant=lambda x:(_ for _ in()).throw(ValueError(x)))
def state(s):
 return dict(device=s.st_dev,inode=s.st_ino,mode=s.st_mode,links=s.st_nlink,uid=s.st_uid,gid=s.st_gid,
             size=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
reads={}
def read(row,remember=True):
 need(type(row)is dict and set(row)=={"path","bytes","sha256"}and type(row["path"])is str
      and Path(row["path"]).is_absolute()and os.path.normpath(row["path"])==row["path"]
      and type(row["bytes"])is int and row["bytes"]>=0 and re.fullmatch("[0-9a-f]{64}",row["sha256"]),"complete exact input row")
 path=row["path"];fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and a.st_size==row["bytes"],"ordinary unique complete input")
  chunks=[];size=0
  while True:
   b=os.read(fd,min(1048576,row["bytes"]+1-size))
   if not b:break
   chunks.append(b);size+=len(b);need(size<=row["bytes"],"bounded whole input")
  raw=b"".join(chunks);b=os.fstat(fd)
 finally:os.close(fd)
 c=os.lstat(path)
 need(state(a)==state(b)==state(c)and pin(raw)=={k:row[k]for k in("bytes","sha256")},"whole input bytes and nine stable identity fields")
 if remember:
  item=dict(row=row,identity=state(a))
  if path in reads:need(reads[path]==item,"every repeated input row and physical identity unchanged")
  else:reads[path]=item
 return raw
def put(root,name,value):
 need(type(name)is str and not Path(name).is_absolute()and ".."not in Path(name).parts,"relative output name")
 raw=value if type(value)is bytes else enc(value)
 path=root/name;path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 row=dict(path=str(path),**pin(raw));need(read(row,False)==raw,"whole create-only output readback");return row
def packed(root,name,value):
 raw=enc(value);compressed=zlib.compress(raw,9)
 z=zlib.decompressobj();decoded=z.decompress(compressed,len(raw)+1)
 need(z.eof and not z.unused_data and not z.unconsumed_tail and decoded==raw,"whole compressed proof roundtrip")
 return dict(compressed=put(root,name,compressed),decoded=pin(raw))
def load_module(name,raw,path):
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),"exec"),m.__dict__);return m
def inverse(raw,before,after,count):
 d=parse(raw);need(d["before"]["whole_utf8"].encode()==before and d["after"]["whole_utf8"].encode()==after,
                   "whole inverse source endpoints")
 need(pin(before)=={k:d["before"][k]for k in("bytes","sha256")}
      and pin(after)=={k:d["after"][k]for k in("bytes","sha256")}and len(d["edits"])==count,"all exact inverse pins and edit count")
 current=before;records=[]
 for e in d["edits"]:
  a=e["before"].encode();b=e["after"].encode()
  need(pin(current)==e["input"]and current.count(a)==1 and current.index(a)==e["offset_utf8"],"full edit preimage and offset")
  nxt=current.replace(a,b,1)
  need(pin(nxt)==e["output"]and nxt.count(b)==1 and nxt.replace(b,a,1)==current,"whole forward and immediate inverse")
  records.append(dict(label=e["label"],input=pin(current),output=pin(nxt),offset_utf8=e["offset_utf8"]));current=nxt
 need(current==after,"complete final forward endpoint")
 for e in reversed(d["edits"]):
  need(pin(current)==e["output"]and current.count(e["after"].encode())==1,"whole reverse preimage")
  current=current.replace(e["after"].encode(),e["before"].encode(),1)
  need(pin(current)==e["input"],"whole reverse output")
 need(current==before and d["complete_forward_inverse"]is True,"complete original recovered")
 return dict(before=pin(before),after=pin(after),steps=records,complete_forward_and_inverse=True)
def definitions(raw,count):
 headers=list(re.finditer(rb"(?m)^fn (\w+)\([^\n]* entry\(\w+\)\n",raw));need(len(headers)==count,"complete source definition population")
 d={}
 for i,m in enumerate(headers):
  n=m[1].decode();need(n not in d,"unique whole source definition")
  end=raw.find(b"\nend\n",m.start())
  need(end>=0 and(i+1==len(headers)or end+5<=headers[i+1].start()),"complete nonoverlapping source body")
  d[n]=raw[m.start():end+5]
 return d
def audit(event,args):
 if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):
  raise RuntimeError("focused getter has no process, network, compiler or native execution")
sys.addaudithook(audit)
qraw=sys.stdin.buffer.read(1048577);need(len(qraw)<=1048576,"whole bounded invocation")
Q=parse(qraw)
need(Q["schema"]=="r54.c8fd.current-getter-focused-preflight.v1"
     and Q["resources"]==dict(cpu_seconds=60,wall_alarm_seconds=60,address_space_bytes=1073741824),"exact original getter budget")
need(str(Path(__file__).absolute())==Q["controller"]["path"],"exact controller path")
read(Q["controller"])
request_path=Path(Q["request_path"])
need(read(dict(path=str(request_path),**pin(qraw)))==qraw,"whole frozen request equals actual stdin")
out=Path(Q["output"]);assets_root=Path(Q["assets_root"])
need(not out.exists()and not assets_root.exists()and out!=assets_root,"fresh isolated outputs and materialized controls")
out.mkdir();assets_root.mkdir()
start=time.monotonic_ns();cpu=time.process_time_ns()
R=dict(schema="r54.c8fd.current-getter-focused-actual.v1",status="FAIL_CURRENT_GETTER_FOCUSED_PREFLIGHT",
       resources=Q["resources"],controller=Q["controller"],request=dict(path=str(request_path),**pin(qraw)),
       compiler_executed=False,native_executed=False,full_SOURCE_executed=False,full_Owner_semantics_claimed=False)
try:
 expected_assets={"CURRENT_GETTER_RELATION.py","FULL_SEMANTIC_CORE_CURRENT.getter.py","CORE_GROUP_TASK_CURRENT.getter.py",
                  "CORE_GETTER_WHOLE_INVERSE.json","CORE_TASK_GETTER_WHOLE_INVERSE.json","REPORTING_SCOPE_WHOLE_INVERSE.json"}
 need(set(Q["assets"])==expected_assets,"complete focused control membership")
 assets={};asset_rows={}
 for name,row in Q["assets"].items():
  raw=row["whole_utf8"].encode();need(pin(raw)=={k:row[k]for k in("bytes","sha256")},"whole frozen asset payload")
  actual=put(assets_root,name,raw);need(actual=={k:row[k]for k in("path","bytes","sha256")},"exact materialized asset destination")
  asset_rows[name]=actual;assets[name]=read(actual)
 need({p.name for p in assets_root.iterdir()}==expected_assets,"complete ordinary materialized control directory")
 raw_inputs={name:read(row)for name,row in Q["inputs"].items()}
 source_index=parse(raw_inputs["canonical_index"]);need(source_index["functions"]==4470 and source_index["unit_count"]==64
      and source_index["limits"]==Q["original14_limits"]and len(Q["original14_limits"])==14,"current complete source and unchanged original limits")
 current_members=[]
 for group,count in(("source82",82),("client14",14),("canonical_client14",14)):
  rows=source_index[group];need(type(rows)is dict and len(rows)==count,"complete canonical current group")
  for name,row in sorted(rows.items()):
   raw=read(row);current_members.append(dict(group=group,name=name,row=row))
   if group=="source82"and name=="tools/current_runtime/source/runtime.hepta":
    need(row==Q["inputs"]["physical_runtime"]and raw==raw_inputs["physical_runtime"],"entire current physical runtime is actual canonical source member")
 need(len(current_members)==110,"all current110 fully read")
 ast_checks=[]
 python_inputs=[("relation",assets["CURRENT_GETTER_RELATION.py"]),("Core",assets["FULL_SEMANTIC_CORE_CURRENT.getter.py"]),
   ("CoreTask",assets["CORE_GROUP_TASK_CURRENT.getter.py"]),("original_Core",raw_inputs["original_core"]),
   ("original_CoreTask",raw_inputs["original_core_task"]),("original_getter",raw_inputs["getter"]),
   ("original_VM",raw_inputs["vm"]),("original_driver",raw_inputs["original_driver"])]
 trees={}
 for name,raw in python_inputs:
  tree=ast.parse(raw,filename=name+".py");compile(tree,name+".py","exec");trees[name]=tree
  ast_checks.append(dict(name=name,**pin(raw),complete_AST_and_compile=True))
 complete_inverses={
  "Core":inverse(assets["CORE_GETTER_WHOLE_INVERSE.json"],raw_inputs["original_core"],assets["FULL_SEMANTIC_CORE_CURRENT.getter.py"],11),
  "CoreTask":inverse(assets["CORE_TASK_GETTER_WHOLE_INVERSE.json"],raw_inputs["original_core_task"],assets["CORE_GROUP_TASK_CURRENT.getter.py"],3)}
 reporting=parse(assets["REPORTING_SCOPE_WHOLE_INVERSE.json"])
 complete_inverses["module_reporting"]=inverse(assets["REPORTING_SCOPE_WHOLE_INVERSE.json"],reporting["before"]["whole_utf8"].encode(),assets["CURRENT_GETTER_RELATION.py"],1)
 constants={}
 for node in trees["Core"].body:
  if isinstance(node,ast.Assign)and len(node.targets)==1 and isinstance(node.targets[0],ast.Name)and node.targets[0].id in("CURRENT_GETTER_CONTRACT_PIN","CURRENT_GETTER_CONTRACT_TEXT","THREE_FUNCTION","THREE_RESULT_KEYS"):
   constants[node.targets[0].id]=ast.literal_eval(node.value)
 need(set(constants)=={"CURRENT_GETTER_CONTRACT_PIN","CURRENT_GETTER_CONTRACT_TEXT","THREE_FUNCTION","THREE_RESULT_KEYS"}
      and constants["CURRENT_GETTER_CONTRACT_TEXT"].encode()==assets["CURRENT_GETTER_RELATION.py"]
      and constants["CURRENT_GETTER_CONTRACT_PIN"]==pin(assets["CURRENT_GETTER_RELATION.py"]),"entire embedded production getter controller")
 ast.parse(constants["CURRENT_GETTER_CONTRACT_TEXT"],filename="embedded_current_getter.py")
 core=assets["FULL_SEMANTIC_CORE_CURRENT.getter.py"];at=core.index(b"def three_original_groups(");end=core.index(b"\ndef verify(",at)
 need(pin(core[at:end])==constants["THREE_FUNCTION"]and len(constants["THREE_RESULT_KEYS"])==11
      and constants["THREE_RESULT_KEYS"][-1]=="z_current_getter_relation","whole same-child three-group callable and full result membership")
 physical=raw_inputs["physical_runtime"];semantic=raw_inputs["semantic_runtime"];baseline=raw_inputs["original_owner_baseline"]
 current_defs=definitions(semantic,4470);physical_defs=definitions(physical,4470);old_defs=definitions(baseline,4456)
 need(set(current_defs)==set(physical_defs),"complete physical and semantic definition membership")
 Relation=load_module("_focused_current_getter_relation",assets["CURRENT_GETTER_RELATION.py"],assets_root/"CURRENT_GETTER_RELATION.py")
 binding=Relation.derive_binding(old_defs,current_defs,physical,semantic,raw_inputs["getter"],raw_inputs["spec"],raw_inputs["vm"])
 need(pin(binding["model"])==Q["derived_verifier"],"exact same-population derived getter controller")
 binding["relation"]["current_contract_controller"]=dict(pin(assets["CURRENT_GETTER_RELATION.py"]),whole_utf8=assets["CURRENT_GETTER_RELATION.py"].decode())
 extraction=parse(raw_inputs["extraction_proof"]);original_predicates=extraction["whole_original_semantic_core"].encode()
 need(raw_inputs["original_driver"].count(original_predicates)==1
      and pin(raw_inputs["original_driver"])==extraction["original"]and pin(original_predicates)==extraction["semantic_core"],"all original getter predicate core bytes")
 indented=b"".join(b" "+line if line.strip()else line for line in original_predicates.splitlines(keepends=True))
 need(raw_inputs["getter"].count(indented)==1,"original callable retains every original predicate")
 Original=load_module("_focused_original_getter",raw_inputs["getter"],Q["inputs"]["getter"]["path"])
 original_result=Original.verify(raw_inputs["spec"].decode(),raw_inputs["vm"].decode())
 original_encoded=enc(original_result);old_report=parse(raw_inputs["original_report"]);transport=raw_inputs["original_complete"]
 need(transport.endswith(b"\n")and b"\n"not in transport[:-1]and b"\r"not in transport,"complete original model transport")
 old_compressed=base64.b64decode(transport[:-1],validate=True)
 need(pin(old_compressed)==old_report["compressed"],"whole original getter compressed evidence")
 z=zlib.decompressobj();old_complete=z.decompress(old_compressed,old_report["model"]["bytes"]+1)
 need(z.eof and not z.unused_data and not z.unconsumed_tail
      and pin(old_complete)=={k:old_report["model"][k]for k in("bytes","sha256")}
      and old_complete==original_encoded,"every original4640/3 field equals complete prior evidence")
 proof=Relation.verify(binding,raw_inputs["vm"],original_result)
 need(len(proof["original_complete_result"]["states"])==len(proof["current_complete_result"]["states"])==4640
      and len(proof["original_complete_result"]["mutations"])==len(proof["current_complete_result"]["mutations"])==3
      and len(proof["current_helper_contract_controls"]["negative_controls"])==12,"complete old and new populations plus all new contract refusals")
 helper=proof["current_helper_contract_controls"]
 proofs=dict(complete_relation=packed(out,"COMPLETE_CURRENT_GETTER_RELATION.json.zlib",proof),
             complete_helper_controls=packed(out,"COMPLETE_HELPER_CONTROLS.json.zlib",helper),
             complete_source_binding=packed(out,"COMPLETE_SOURCE_BINDING.json.zlib",binding["relation"]),
             complete_control_inverses=packed(out,"COMPLETE_CONTROL_INVERSES.json.zlib",complete_inverses))
 derived_files=dict(model=put(out,"CURRENT_GETTER_SEMANTICS.py",binding["model"]),spec=put(out,"CURRENT_GETTER_SPEC.json",binding["spec"]))
 final=[]
 for path,item in sorted(reads.items()):
  need(read(item["row"],False)is not None,"entire final input reread")
  need(state(os.lstat(path))==item["identity"],"initial and final nine input identity fields")
  final.append(item)
 input_readback=put(out,"COMPLETE_INPUT_READBACK.json",dict(schema="r54.c8fd.getter-preflight-complete-input-readback.v1",
    initial_final_full_rows=final,full_current110_members=current_members,all_complete_bytes_and_nine_fields_equal=True))
 R.update(status="PASS_CURRENT_GETTER_FOCUSED_PREFLIGHT_ONLY",ast_checks=ast_checks,complete_inverse_counts=dict(Core=11,CoreTask=3,module_reporting=1),
   source_populations=dict(current_physical=4470,current_semantic=4470,original_owner_baseline=4456,current_members=110),
   original_getter_states=4640,original_getter_mutations=3,current_getter_states=4640,current_getter_mutations=3,
   complete_original_result_unchanged=pin(original_encoded),helper_states=helper["normal_state_count"],
   helper_failure_prefixes=helper["failure_prefix_count"],helper_negative_controls=12,
   added_physical_readonly_functions=binding["relation"]["physical_additional_readonly_closure"]["function_count"],
   added_physical_readonly_bytes=binding["relation"]["physical_additional_readonly_closure"]["total_function_bytes"],
   added_physical_byte_loads=len(binding["relation"]["physical_additional_readonly_closure"]["only_buffer_accesses"]),
   current_getter_call_target_changes=len(proof["all_record_call_target_changes"]),proofs=proofs,
   derived_files=derived_files,materialized_assets=asset_rows,input_readback=input_readback,
   original60_CPU_60_alarm_1GiB_retained=True,legacy_chain_bounded_contract_explicit=True,new_reads_may_trap=True,
   whole_helper_equivalence_claimed=False,SOURCE_or_Core_cgroup_execution_claimed=False)
 exit_code=0
except BaseException as e:
 R["error"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc());exit_code=1
R.update(elapsed_ns=time.monotonic_ns()-start,cpu_ns=time.process_time_ns()-cpu,
         maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,exit_code=exit_code)
report=put(out,"REPORT.json",R)
print(json.dumps(dict(status=R["status"],report=report,exit_code=exit_code),sort_keys=True),flush=True)
sys.exit(exit_code)
