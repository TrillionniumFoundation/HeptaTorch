"""Normalize the exact prepared R54 complete110 into the canonical SOURCE shape.
The selected 18-field index, full preparation evidence and two actual original65
executions are bound as their real independent inputs. The complete original builder64/14, SSA2047,
declarations, CFG and whole client/source relations remain fully recomputed.
Both original cold populations and their complete64 equality are retained.
No archive is invented. No SOURCE/native admission transfers.
"""
import argparse,ast,copy,hashlib,json,os,re,resource,signal,stat,sys,time,types,zlib
from pathlib import Path,PurePosixPath
GROUPS=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))
RP="tools/current_runtime/source/runtime.hepta"
MP="tools/current_runtime/source/manifest.json"
BP="tools/current_runtime/build.py"
IP="tools/stack_budget/inspect_stack.py"
LIMITS={"source_bytes":1048576,"object_bytes":1048576,"functions":256,"blocks":2560,
 "blocks_per_function":256,"instructions":8192,"parameters":16,"results":3,"objects":64,
 "link_bytes":33554432,"image_bytes":16777216,"stack_path_bytes":8384512,"stack_bytes":8388608,"stack_reserve_bytes":4096}
RESOURCE=dict(timeout_seconds=180,memory_max_bytes=2147483648)
BASELINE=dict(bytes=41148,sha256="38d66e1833ddf96197e2fd69e2da495cd771ce210c29102babdd801cc25d3b17")
BUILDER=dict(bytes=18797,sha256="7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46")
INSPECTOR=dict(bytes=4962,sha256="71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92")
CONTROL_PINS={
 "ssa":{"bytes":3996,"sha256":"20480b5205a4bbce56182b97c389f8fe8dec176e60716b6f47e0229c9cb9337f"},
 "checker":{"bytes":3762,"sha256":"512b3ae595821ba00ad3229407495352390ae18e96e29189baa057a95fdedae7"},
 "profile":{"bytes":12361,"sha256":"c09ea156d0c5f52c4e71ed2dd8d5457acb34339575b174fcb8ca993d633bbcd3"},
 "declarations":{"bytes":6089,"sha256":"327c9000da85b879589a2553f80bb96a3050bfa881950228797c2a94cfa99ba3"},
 "cfg":{"bytes":7827,"sha256":"ffdb77de03e9f1c25380d86dfe10fae242b5ce4b5fe7a9a3444b7c6df81940fd"}}
CANONICAL_KEYS={"schema","source82","client14","canonical_client14","functions","blocks","instructions",
 "external_calls","unit_count","limits","composition","original_index","parent_index","qualification","full_SOURCE_admission","actual_native"}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def pairs(items):
 out={}
 for k,v in items:need(k not in out,"duplicate JSON key "+k);out[k]=v
 return out
def parse(raw):return json.loads(raw,object_pairs_hook=pairs)
def encode(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def plain(v):
 if isinstance(v,bytes):return v.decode("ascii")
 if isinstance(v,dict):return {str(k):plain(x)for k,x in v.items()}
 if isinstance(v,(tuple,list)):return [plain(x)for x in v]
 if isinstance(v,set):return [plain(x)for x in sorted(v)]
 return v
def path(value):
 need(type(value)is str and value.startswith("/")and str(Path(value))==value
      and ".."not in Path(value).parts,"normalized absolute path")
 return Path(value)
def row(value):
 need(type(value)is dict and set(value)=={"path","bytes","sha256"}
      and type(value["bytes"])is int and value["bytes"]>=0
      and type(value["sha256"])is str and re.fullmatch("[0-9a-f]{64}",value["sha256"]),"whole immutable row")
 path(value["path"]);return value
class Reader:
 def __init__(self):self.rows={};self.calls=0
 def read(self,e):
  row(e);p=path(e["path"])
  need(p.resolve(strict=True)==p,"no symlinked input path")
  fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
  with os.fdopen(fd,"rb")as f:
   a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode),"regular complete input");raw=f.read();b=os.fstat(f.fileno())
  need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(b.st_dev,b.st_ino,b.st_size,b.st_mtime_ns,b.st_ctime_ns)
       and pin(raw)==ident(e),"stable full input bytes "+str(p))
  need(str(p)not in self.rows or self.rows[str(p)]==e,"one complete identity per input path")
  self.rows[str(p)]=dict(e);self.calls+=1;return raw
 def finish(self):
  rows=[self.rows[k]for k in sorted(self.rows)]
  for e in rows:self.read(e)
  need(rows==[self.rows[k]for k in sorted(self.rows)],"complete stable final input population");return rows
def module(raw,e,name):
 ast.parse(raw);m=types.ModuleType(name);m.__file__=e["path"];sys.modules[name]=m
 exec(compile(raw,e["path"],"exec"),m.__dict__);return m
def put(p,raw):
 need(type(raw)is bytes,"only complete original or canonically encoded bytes")
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 with p.open("rb")as f:need(f.read()==raw,"complete create-only fsync readback")
 fd=os.open(p.parent,os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(fd)
 finally:os.close(fd)
 return dict(path=str(p),**pin(raw))
def compressed(p,value):
 encoder=json.JSONEncoder(sort_keys=True,indent=2,allow_nan=False)
 compressor=zlib.compressobj(9);dh=hashlib.sha256();total=0
 with p.open("xb")as f:
  for chunk in encoder.iterencode(value):
   b=chunk.encode();dh.update(b);total+=len(b);f.write(compressor.compress(b))
  dh.update(b"\n");total+=1;f.write(compressor.compress(b"\n"));f.write(compressor.flush());f.flush();os.fsync(f.fileno())
 raw=p.read_bytes();decoder=zlib.decompressobj();check=hashlib.sha256();size=0
 for off in range(0,len(raw),65536):
  pending=raw[off:off+65536]
  while pending:
   part=decoder.decompress(pending,1048576);pending=decoder.unconsumed_tail;check.update(part);size+=len(part)
 tail=decoder.flush();check.update(tail);size+=len(tail)
 need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
      and size==total and check.hexdigest()==dh.hexdigest(),"entire independent compressed proof readback")
 fd=os.open(p.parent,os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(fd)
 finally:os.close(fd)
 return dict(compressed=dict(path=str(p),**pin(raw)),decoded=dict(bytes=total,sha256=dh.hexdigest()))
def flat(index):
 out={}
 for group,directory,count in GROUPS:
  need(type(index[group])is dict and len(index[group])==count,"entire canonical group "+group)
  for name,e in index[group].items():
   rel=PurePosixPath(name)
   need(not rel.is_absolute()and str(rel)==name and ".."not in rel.parts,"normalized canonical member")
   need(directory+"/"+name not in out,"one complete canonical member");out[directory+"/"+name]=ident(e)
 return out
SELECTED_KEYS={"schema","status","actual_source","actual_cold","actual_native","components",
 "composition_controller","composition_recipe","extension","files","full_pytorch_rewrite_complete",
 "limits","original_SOURCE_gate_qualified","parent_index","reference_indices","runtime_qualified","source","unit_count"}
def check_package(selected,baseline,target):
 need(set(target)=={"schema","name","source_index_identity","source_index_schema","native",
      "source_counts","source_total_bytes","unit_count","unit_function_instances","member_counts",
      "changed_members_from_comparison_baseline","client_changed_files"}
      and target["schema"]=="heptatorch.prepared110-canonical-target.v1"
      and set(target["native"])=={"bytes","sha256"}and set(target["source_counts"])=={"functions","blocks","instructions"}
      and target["unit_count"]==64 and target["member_counts"]=={g:c for g,d,c in GROUPS},"complete explicitly pinned prepared110 target")
 need(set(selected)==SELECTED_KEYS and selected["schema"]==target["source_index_schema"]
      and selected["schema"]=="heptatorch.integrated-compat.source110.r53.v1"
      and selected["status"]=="PASS_INTEGRATED_SOURCE_ONLY"and selected["actual_source"]is True,
      "exact original prepared18 index shape and source-only status")
 need(selected["actual_native"]is None and selected["actual_cold"]is None
      and selected["runtime_qualified"]is False and selected["original_SOURCE_gate_qualified"]is False
      and selected["full_pytorch_rewrite_complete"]is False,"selected input does not claim unexecuted SOURCE or native admission")
 need(type(target["native"]["bytes"])is int and 0<target["native"]["bytes"]<=LIMITS["image_bytes"]
      and re.fullmatch("[0-9a-f]{64}",target["native"]["sha256"]),"selected actual native inside original16MiB")
 need(selected["limits"]==LIMITS and selected["unit_count"]==64,"original fourteen limits and complete64")
 old=flat(baseline);need(set(old)==set(selected["files"])and len(old)==110,"same complete110 member names")
 need(sum(e["bytes"]for e in selected["files"].values())==target["source_total_bytes"],"entire selected source byte population")
 for name,e in selected["files"].items():
  p=PurePosixPath(name);need(not p.is_absolute()and str(p)==name and ".."not in p.parts
      and set(e)=={"bytes","sha256"}and type(e["bytes"])is int and e["bytes"]>=0
      and re.fullmatch("[0-9a-f]{64}",e["sha256"]),"exact normalized prepared member")
 need(set(baseline)==CANONICAL_KEYS and baseline["limits"]==LIMITS,"unchanged original canonical schema and fourteen limits")
 need({k:selected["source"][k]for k in("functions","blocks","instructions")}==target["source_counts"]
      and selected["source"]["sha256"]==selected["files"]["source82/"+RP]["sha256"]
      and selected["source"]["path"]=="runtime.hepta","fixed selected complete physical population")
 actual_changes={g:sorted(n for n,r in baseline[g].items()if ident(r)!=selected["files"][d+"/"+n])for g,d,c in GROUPS}
 need(actual_changes==target["changed_members_from_comparison_baseline"]
      and target["client_changed_files"]=={g:actual_changes[g]for g in("client14","canonical_client14")},"every selected source/client delta exactly enumerated")
 return old
def closed_tree(root,expected):
 need(root.is_dir()and root.resolve(strict=True)==root,"real input root")
 found=[]
 for p in root.rglob("*"):
  need(not p.is_symlink(),"no symlinked source member")
  if p.is_file():found.append(p.relative_to(root).as_posix())
  else:need(p.is_dir(),"only real source files/directories")
 need(sorted(found)==sorted(expected),"complete actual110 directory membership "+str(root))
 return found
def members(R,root,entries):
 closed_tree(root,entries);data={};rows={}
 for name,e in sorted(entries.items()):
  actual=dict(path=str(root/name),**ident(e));raw=R.read(actual)
  need(raw.decode("utf-8").encode()==raw,"every whole source member UTF8")
  data[name]=raw;rows[name]=actual
 return data,rows
def groups(flat_data):
 return {g:{name[len(d)+1:]:raw for name,raw in flat_data.items()if name.startswith(d+"/")}for g,d,c in GROUPS}
def gate(M,data,root):
 G=groups(data);manifest=parse(G["source82"][MP]);source_root=root/"source82"/"tools/current_runtime/source"
 def bind(p,digest=None):
  relative=p.relative_to(root).as_posix();need(relative in data,"complete original builder read membership")
  raw=data[relative];need(digest is None or pin(raw)["sha256"]==digest,"original builder expected source digest");return raw
 raw,units,summary=M.check_sources(manifest,source_root,bind)
 need(len(units)==64 and M.LIMITS==LIMITS and raw==G["source82"][RP],"all original64, fourteen limits, complete runtime")
 physical=M.parse_source(raw);need({k:physical[k]for k in("functions","blocks","instructions")}==
  {k:manifest["runtime"][k]for k in("functions","blocks","instructions")},"entire original aggregate parser")
 return G,manifest,raw,units,summary,physical

CLIENT_RELATION=dict(bytes=6534,sha256="9b65cfb9ee0fc740eca390e3d4d01b4aca7b9d4f4e07820eb1ec488e2bf3a559")
def function_record(M,parsed,name):
 body=parsed["definitions"][name];ordered=[x.decode("ascii")for x in M.CALL.findall(body)]
 need(set(ordered)==parsed["calls"][name],"whole ordered calls equal complete original parser")
 return dict(source=pin(body),whole_header=body.split(b"\n",1)[0].decode(),ABI=plain(parsed["signatures"][name]),
  calls_in_order=ordered,callees=sorted(parsed["calls"][name]),
  blocks=len(re.findall(rb"^block ",body,re.M)),instructions=body.count(b" = "))
def physical_relation(M,old,new):
 og,om,ob,ou,osummary,op=old;ng,nm,nb,nu,nsummary,np=new
 need([e["name"]for e,b,p in ou]==[e["name"]for e,b,p in nu],"original64 ordered owner names retained")
 def owners(units):
  out={}
  for e,b,p in units:
   if e["name"]in M.SUPPORT:continue
   for n in p["definitions"]:need(n not in out,"unique whole aggregate owner");out[n]=e["name"]
  return out
 old_owners,new_owners=owners(ou),owners(nu);rows=[];changed=[];added=[];removed=[];same=[]
 for name in sorted(set(op["definitions"])|set(np["definitions"])):
  a=function_record(M,op,name)if name in op["definitions"]else None
  b=function_record(M,np,name)if name in np["definitions"]else None
  entry=dict(function=name,before=a,after=b,owner_before=old_owners.get(name),owner_after=new_owners.get(name))
  if a is None:added.append(name);entry["whole_after_utf8"]=np["definitions"][name].decode()
  elif b is None:removed.append(name);entry["whole_before_utf8"]=op["definitions"][name].decode()
  elif op["definitions"][name]!=np["definitions"][name]:
   changed.append(name);entry.update(whole_before_utf8=op["definitions"][name].decode(),whole_after_utf8=np["definitions"][name].decode(),
    ABI_equal=a["ABI"]==b["ABI"],ordered_calls_equal=a["calls_in_order"]==b["calls_in_order"])
  else:same.append(name);need(a==b,"all unchanged full function attributes")
  rows.append(entry)
 need(len(rows)==len(set(op["definitions"])|set(np["definitions"]))and len(same)+len(changed)+len(removed)==op["functions"]
      and len(same)+len(changed)+len(added)==np["functions"],"complete function partition without sampling")
 unit_rows=[];old_ext=new_ext=0
 for (oe,orb,opr),(ne,nrb,npr)in zip(ou,nu):
  a=sum(t.decode()in opr["imports"]for t in M.CALL.findall(orb))
  b=sum(t.decode()in npr["imports"]for t in M.CALL.findall(nrb));old_ext+=a;new_ext+=b
  unit_rows.append(dict(name=ne["name"],before=dict(entry=oe,source=pin(orb),definition_order=list(opr["definitions"]),
    definitions={n:function_record(M,opr,n)for n in opr["definitions"]},signatures=plain(opr["signatures"]),imports=plain(opr["imports"]),
    exports=opr["exports"],external_calls=a,blocks=opr["blocks"],instructions=opr["instructions"]),
   after=dict(entry=ne,source=pin(nrb),definition_order=list(npr["definitions"]),
    definitions={n:function_record(M,npr,n)for n in npr["definitions"]},signatures=plain(npr["signatures"]),imports=plain(npr["imports"]),
    exports=npr["exports"],external_calls=b,blocks=npr["blocks"],instructions=npr["instructions"]),
   whole_unit_bytes_equal=orb==nrb))
 return dict(schema="r54.current7679-to-selected4470-physical-functions-ABI-calls.v1",
  status="PASS_COMPLETE_SOURCE_PARSE_AND_RELATION_ONLY",before_runtime=pin(ob),after_runtime=pin(nb),
  before_counts={k:op[k]for k in("functions","blocks","instructions")},
  after_counts={k:np[k]for k in("functions","blocks","instructions")},
  before_definition_order=list(op["definitions"]),after_definition_order=list(np["definitions"]),
  complete_function_rows=rows,unchanged_functions=same,changed_functions=changed,added_functions=added,removed_functions=removed,
  all64_complete_unit_rows=unit_rows,external_calls_before=old_ext,external_calls_after=new_ext,
  unit_function_instances_before=sum(p["functions"]for e,b,p in ou),
  unit_function_instances_after=sum(p["functions"]for e,b,p in nu),
  original_builder_summaries=dict(before=osummary,after=nsummary),
  all_function_ABI_and_call_graph_rows_recomputed=True,semantic_equivalence=None,full_SOURCE_admission=None)
def member_relation(before,after,old_rows,new_rows,original_old_rows,target):
 need(set(before)==set(after)==set(old_rows)==set(new_rows)==set(original_old_rows),"all complete110 relation members")
 changed=[];unchanged=[];recovered_old={};recovered_new={}
 for name in sorted(before):
  a,b=before[name],after[name]
  entry=dict(name=name,original_before=original_old_rows[name],actual_before=old_rows[name],actual_after=new_rows[name],
             before=pin(a),after=pin(b))
  if a==b:unchanged.append(entry);recovered_old[name]=b;recovered_new[name]=a
  else:
   entry.update(whole_before_utf8=a.decode(),whole_after_utf8=b.decode());changed.append(entry)
   recovered_old[name]=entry["whole_before_utf8"].encode();recovered_new[name]=entry["whole_after_utf8"].encode()
   need(pin(recovered_old[name])==entry["before"]and pin(recovered_new[name])==entry["after"],"whole changed file inverse")
 expected={d+"/"+n for g,d,c in GROUPS for n in target["changed_members_from_comparison_baseline"][g]}
 need(recovered_old==before and recovered_new==after and {r["name"]for r in changed}==expected
      and len(unchanged)==110-len(expected),"all110 complete forward and inverse")
 return dict(schema="r54.complete-current7679-to-selected-source-member-relation.v1",
  changed_files=changed,unchanged_files=unchanged,complete_forward_inverse=True,
  before_total_bytes=sum(map(len,before.values())),after_total_bytes=sum(map(len,after.values())),
  changed_count=len(changed),unchanged_count=len(unchanged),source_bytes_modified=False,
  semantic_equivalence=None,full_SOURCE_admission=None,native3043_qualification=None)

def recorded_cold(R,bindings,current,loader,target):
 NATIVE=target["native"]
 G,manifest,raw,units,summary,parsed=current;out=[]
 need(type(bindings)is list and len(bindings)==2,"two exact independent already completed cold records")
 seen=set()
 for c in bindings:
  need(set(c)=={"report","native","candidate"}and c["report"]["path"]not in seen,"distinct complete recorded cold")
  seen.add(c["report"]["path"]);report=parse(R.read(c["report"]));candidate=path(c["candidate"])
  image=R.read(c["native"]);need(pin(image)==NATIVE and len(image)<=LIMITS["image_bytes"],"whole recorded native bytes inside original16MiB")
  need(report["schema"]=="heptatorch.complete-runtime-build.v1"and report["status"]=="PASS_NATIVE_BUILD_ONLY"
       and report["limits"]==LIMITS and report["objects_reused"]is False and report["all_inputs_unchanged"]is True
       and report["units_planned"]==64 and len(report["units"])==64 and len(report["processes"])==65,"original64+1 recorded population")
  need(report["source_sha256"]==pin(raw)["sha256"]and report["manifest_sha256"]==pin(G["source82"][MP])["sha256"]
       and report["native_sha256"]==NATIVE["sha256"]and report["native_bytes"]==NATIVE["bytes"]
       and report["compiler_sha256"]=="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
       and report["linker_sha256"]=="63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68","fixed recorded source and tool identities")
  need(report["stack_inspector_sha256"]==INSPECTOR["sha256"]and report["link_exit"]==0,"complete recorded inspector and linker fields")
  need(all(report[k]is False for k in("historical_runtime_executed","result_executable_executed","torch_executed","runtime_qualified","full_pytorch_rewrite_complete")),"original build-only qualification boundary")
  need(all(report[k]==summary[k]for k in summary),"all actual source summary fields equal new complete parser")
  for (e,b,p),u,process in zip(units,report["units"],report["processes"]):
   need(u["name"]==process["name"]==e["name"]and u["source_sha256"]==pin(b)["sha256"]
        and all(u[k]==p[k]for k in("functions","blocks","instructions")),"all64 complete actual source/unit records")
   need(u["compiler_exit"]==0 and u["compiler_stderr_bytes"]==0 and u["object_bytes"]<=LIMITS["object_bytes"]
        and process["input_bytes"]==len(b)and process["input_sha256"]==pin(b)["sha256"]
        and process["stdout_bytes"]==u["object_bytes"]and process["stdout_sha256"]==u["object_sha256"],"whole original compiler record identities")
  for process in report["processes"]:
   need(process["started"]is True and process["exit_code"]==0 and process["stdout_EOF"]is True
        and process["stderr_EOF"]is True and process["stderr_bytes"]==0
        and process["stderr_sha256"]==hashlib.sha256(b"").hexdigest()
        and process.get("timed_out",False)is False,"every recorded original65 terminal is complete")
  link=report["processes"][-1]
  need(link["name"]=="link"and link["input_bytes"]<=LIMITS["link_bytes"]
       and link["stdout_bytes"]==NATIVE["bytes"]and link["stdout_sha256"]==NATIVE["sha256"],"same original recorded linked native")
  stack=report["stack"];need(stack["maximum_path_bytes"]<=LIMITS["stack_path_bytes"]
    and stack["reserved_helper_and_startup_bytes"]==LIMITS["stack_reserve_bytes"]
    and stack["required_stack_bytes"]==stack["maximum_path_bytes"]+LIMITS["stack_reserve_bytes"]
    and stack["required_stack_bytes"]<=LIMITS["stack_bytes"],"all original recorded stack limits")
  closed_tree(candidate,loader["files"]);source_rows=[]
  for name,e in loader["files"].items():
   actual=dict(path=str(candidate/name),**ident(e));b=R.read(actual)
   need(b==G[next(g for g,d,n in GROUPS if name.startswith(d+"/"))][name.split("/",1)[1]],"entire110 actual cold candidate equals fresh canonical source")
   source_rows.append(actual)
  expected_source_inputs={}
  for name in [BP,MP,IP,RP]+[str(PurePosixPath("tools/current_runtime/source")/e["path"])for e,b,p in units]:
   p=str(candidate/"source82"/name);expected_source_inputs[p]=pin(G["source82"][name])
   need(report["inputs"].get(p)==expected_source_inputs[p],"exact original builder input record")
  remainder={p:r for p,r in report["inputs"].items()if p not in expected_source_inputs}
  need(len(expected_source_inputs)==68 and len(report["inputs"])==70 and len(remainder)==2
       and {r["sha256"]for r in remainder.values()}=={report["compiler_sha256"],report["linker_sha256"]},"exact complete70 source/tool inputs")
  complete_inputs=[]
  for p,r in report["inputs"].items():
   e=dict(path=p,**r);R.read(e);complete_inputs.append(e)
  out.append(dict(report=c["report"],native=c["native"],candidate=str(candidate),all110_source_rows=source_rows,
   all70_recorded_input_rows=complete_inputs,recorded65_processes=report["processes"],complete64_recorded_units=report["units"],
   complete_report_read=True,whole_native_read=True,all110_source_bytes_equal=True,
   original65_reexecuted=False,machine_reconstruction_executed=False,complete_cold_operator_authority_verified=False,
   cold_qualification=None,native3043_qualification=None))
 need(out[0]["complete64_recorded_units"]==out[1]["complete64_recorded_units"],"two actual independent cold builds have identical complete64 object identities")
 return out

def negative_controls(selected,baseline,client_module,client_proof,old_clients,new_clients,old_rows,new_rows,target):
 rows=[]
 def reject(label,call):
  try:call()
  except (ValueError,KeyError,TypeError)as e:rows.append(dict(name=label,rejected=True,error_type=type(e).__name__,error=str(e)))
  else:raise ValueError("negative control accepted: "+label)
 def package(label,which,mutation):
  a,b=copy.deepcopy(selected),copy.deepcopy(baseline)
  mutation({"selected":a,"baseline":b}[which]);reject(label,lambda:check_package(a,b,target))
 package("selected-schema","selected",lambda x:x.update(schema="wrong"))
 package("selected-extra-field","selected",lambda x:x.update(unrecorded=True))
 package("selected-missing-member","selected",lambda x:x["files"].pop(next(iter(x["files"]))))
 package("selected-member-byte-count","selected",lambda x:x["files"][next(iter(x["files"]))].update(bytes=0))
 package("selected-unexecuted-native-qualification","selected",lambda x:x.update(actual_native=True))
 package("selected-unexecuted-SOURCE-qualification","selected",lambda x:x.update(original_SOURCE_gate_qualified=True))
 package("selected-full-runtime-identity","selected",lambda x:x["files"]["source82/"+RP].update(sha256="0"*64))
 package("selected-original-limit","selected",lambda x:x["limits"].update(image_bytes=33554432))
 package("selected-original64","selected",lambda x:x.update(unit_count=63))
 package("baseline-current-group","baseline",lambda x:x["client14"].pop(next(iter(x["client14"]))))
 package("baseline-limits","baseline",lambda x:x["limits"].update(objects=65))
 reject("duplicate-JSON-key",lambda:parse(b'{"source":1,"source":2}'))
 def bad_proof(label,which):
  p=dict(client_proof);p["changed_files"]=[dict(x)for x in p["changed_files"]]
  if not p["changed_files"]:
   group=client_module.GROUPS[0];name=next(iter(old_clients[group]));b=old_clients[group][name]
   p["changed_files"]=[dict(group=group,name=name,before=dict(**pin(b),whole_utf8=b.decode()),after=dict(**pin(b),whole_utf8=b.decode()))]
  p["changed_files"][0][which]=dict(p["changed_files"][0][which])
  p["changed_files"][0][which]["whole_utf8"]+=" "
  reject(label,lambda:client_module.restore(p,old_clients,"forward",old_rows,new_rows,target["client_changed_files"]))
 bad_proof("changed-client-before-byte","before");bad_proof("changed-client-after-byte","after")
 p=dict(client_proof);p["changed_files"]=p["changed_files"][:-1]if p["changed_files"]else[{}]
 reject("alter-selected-client-change-count",lambda:client_module.restore(p,old_clients,"forward",old_rows,new_rows,target["client_changed_files"]))
 bad={g:dict(v)for g,v in new_clients.items()};same=client_proof["unchanged_files"][0]if client_proof["unchanged_files"]else dict(group=client_module.GROUPS[0],name=next(iter(new_clients[client_module.GROUPS[0]])))
 bad[same["group"]][same["name"]]+=b" "
 reject("mutate-frozen-current-client-bytes",lambda:client_module.restore(client_proof,bad,"inverse",old_rows,new_rows,target["client_changed_files"]))
 need(len(rows)==16,"complete fixed16 adapter input/byte negative controls")
 return dict(schema="r53.canonical-input-adapter.negative-controls.v1",status="PASS_ALL16_INPUT_AND_BYTE_RELATION_REJECTIONS",
  controls=rows,count=16,full_model_population_controls=False,original32_binding_controls_executed=False,
  semantic_model_executed=False,native_executed=False)
def prepare(q):
 global OUT_CREATED
 need(set(q)=={"schema","resource","output","controller","client_relation","source_index","preparation_report",
      "restored_source_root","baseline_index","baseline_source_root","cold_bindings","fixed_controls","target"}and
      q["schema"]=="r54.complete-canonical110-source-input-preparation.v1"and q["resource"]==RESOURCE,"exact frozen preparation request")
 need(set(q["fixed_controls"])==set(CONTROL_PINS)and all(ident(q["fixed_controls"][n])==p for n,p in CONTROL_PINS.items()),"all original unmodified source gates")
 target=q["target"]
 need(set(q["baseline_index"])=={"canonical","local_copy"},"complete comparison input relocation")
 row(q["baseline_index"]["canonical"]);row(q["baseline_index"]["local_copy"])
 need(ident(q["source_index"])==target["source_index_identity"]
      and ident(q["baseline_index"]["canonical"])==ident(q["baseline_index"]["local_copy"])==BASELINE
      and ident(q["client_relation"])==CLIENT_RELATION,"exact complete endpoint and new client relation controls")
 R=Reader();controller=R.read(q["controller"]);need(path(q["controller"]["path"])==Path(__file__).resolve(),"exact actually invoked controller")
 relation_raw=R.read(q["client_relation"]);CR=module(relation_raw,q["client_relation"],"_r53_complete_eight_client_relation")
 raw_indexes=dict(selected=R.read(q["source_index"]),baseline=R.read(q["baseline_index"]["local_copy"]))
 loader=composition=parse(raw_indexes["selected"]);baseline=parse(raw_indexes["baseline"])
 # Legacy local variable names refer to the one actual prepared18 index, never a fabricated loader.
 baseline_files=check_package(loader,baseline,target)
 preparation_raw=R.read(q["preparation_report"]);preparation=parse(preparation_raw)
 need(preparation["status"]=="PASS_CURRENT110_ORIGINAL64_SOURCE_CANDIDATE_ONLY"
      and preparation["source_index"]==q["source_index"]
      and preparation["candidate"]==q["restored_source_root"]
      and preparation["all110_inverse_exact"]is True
      and preparation["whole_input_and_output_readbacks"]is True
      and preparation["complete_client_files_unchanged"]==28,"whole actual preparation endpoint and complete110 result")
 need(all(preparation[k]is False for k in("compiler_executed","native_executed","runtime_qualified",
      "original_SOURCE_gate_executed","original_SOURCE_gate_qualified","full_pytorch_rewrite_complete"))
      and preparation["actual_cold"]is None and preparation["actual_native"]is None,
      "preparation is only a source result, with no transferred qualification")
 need(set(preparation["all110_after"])==set(loader["files"])
      and all(preparation["all110_after"][n]==dict(path=str(path(q["restored_source_root"])/n),**e)
      for n,e in loader["files"].items()),"all110 exact recorded after rows")
 preparation_sources={k:dict(row=preparation[k],whole_utf8=R.read(preparation[k]).decode())
                      for k in("controller","request","patch","controls")}
 need(ident(preparation["controller"])==loader["composition_controller"]
      and ident(preparation["patch"])==loader["composition_recipe"],"exact producer and full cumulative patch")
 preparation_binding=dict(report=q["preparation_report"],whole_utf8=preparation_raw.decode(),
                          complete_sources=preparation_sources,complete_producer_rows_bound=True,
                          full_SOURCE_admission=None,actual_native=None)

 root=path(q["restored_source_root"]);old_root=path(q["baseline_source_root"]);out=path(q["output"])
 need(root!=old_root and out!=root and out!=old_root and not out.is_relative_to(root)and not out.is_relative_to(old_root),"distinct fresh output and complete immutable inputs")
 out.mkdir(parents=True,exist_ok=False);OUT_CREATED=True
 actual,actual_rows=members(R,root,loader["files"]);old,old_rows=members(R,old_root,baseline_files)
 need(pin(actual["source82/"+BP])==BUILDER==pin(old["source82/"+BP])
      and pin(actual["source82/"+IP])==INSPECTOR,"unchanged original parser and stack inspector")
 M=module(actual["source82/"+BP],actual_rows["source82/"+BP],"_r53_original_complete_builder")
 need(M.LIMITS==LIMITS,"original14 complete limits")
 controls={n:R.read(e)for n,e in q["fixed_controls"].items()}
 mods={n:module(controls[n],q["fixed_controls"][n],"_r53_original_"+n)for n in("ssa","declarations","cfg")}
 before=gate(M,old,old_root);after=gate(M,actual,root)
 need({k:after[-1][k]for k in("functions","blocks","instructions")}==
      {k:composition["source"][k]for k in("functions","blocks","instructions")}
      and composition["source"]["sha256"]==pin(after[2])["sha256"]
      and composition["source"]["path"]==after[1]["runtime"]["path"],"full selected aggregate count, bytes and manifest path")
 need(preparation["source"]==after[4] and preparation["original_fourteen_limits"]==LIMITS,"every recorded preparation summary field equals the fresh original64 parse")
 physical=physical_relation(M,before,after)
 need(physical["external_calls_before"]==baseline["external_calls"],"independently recomputed old imported-call census")
 function_summary={k:physical[k]for k in("before_counts","after_counts","external_calls_before","external_calls_after",
  "unit_function_instances_before","unit_function_instances_after","unchanged_functions","changed_functions","added_functions","removed_functions")}
 proofs={}
 proofs["preparation_input_binding"]=compressed(out/"COMPLETE_PREPARATION_INPUT_BINDING.json.zlib",preparation_binding)
 del preparation_binding,preparation_sources,preparation_raw,preparation
 proofs["physical_relation"]=compressed(out/"COMPLETE_PHYSICAL_FUNCTION_RELATION.json.zlib",physical)
 del physical,before
 G,manifest,runtime,units,summary,parsed=after
 need("expected_native_sha256"not in manifest or manifest["expected_native_sha256"]==target["native"]["sha256"],"original optional native expectation matches selected target")
 instance_count=sum(p["functions"]for e,b,p in units);need(instance_count==target["unit_function_instances"],"complete selected unit function population")
 ssa=mods["ssa"].verify(M,runtime,units,controls["checker"],controls["profile"])
 need(ssa["status"]=="PASS_ORIGINAL_NATIVE_SSA_CAPACITY"and ssa["maximum_highest_slot"]<=2047
      and ssa["aggregate_functions"]==parsed["functions"] and ssa["unit_function_instances"]==instance_count,"all original native SSA2047 predicates")
 proofs["ssa"]=compressed(out/"COMPLETE_ORIGINAL_SSA2047.json.zlib",ssa)
 ssa_summary={k:ssa[k]for k in("status","aggregate_functions","unit_function_instances","maximum_highest_slot","limit_highest_slot")}
 del ssa
 declarations=mods["declarations"].scan(M,runtime,units)
 need(declarations["status"]=="PASS_COMPLETE_DECLARATION_UNIQUENESS"and declarations["aggregate_functions"]==parsed["functions"]
      and declarations["unit_count"]==64 and declarations["unit_function_instances"]==instance_count,"all original complete declaration predicates")
 proofs["declarations"]=compressed(out/"COMPLETE_ORIGINAL_DECLARATIONS.json.zlib",declarations)
 del declarations
 cfg=mods["cfg"].all_cfg(M,runtime,units)
 need(cfg["status"]=="PASS_ALL_NATIVE_CFG_REACHABILITY"and cfg["aggregate_functions"]==parsed["functions"]
      and cfg["units"]==64 and cfg["unit_function_instances"]==instance_count,"all original complete CFG predicates")
 proofs["cfg"]=compressed(out/"COMPLETE_ORIGINAL_CFG.json.zlib",cfg)
 del cfg
 cold=recorded_cold(R,q["cold_bindings"],after,loader,target)
 proofs["recorded_cold_inputs"]=compressed(out/"COMPLETE_RECORDED_COLD_INPUT_BINDING.json.zlib",cold)
 old_clients={g:groups(old)[g]for g in CR.GROUPS};new_clients={g:G[g]for g in CR.GROUPS}
 old_client_rows={g:{n:old_rows[d+"/"+n]for n in old_clients[g]}for g,d,c in GROUPS if g in CR.GROUPS}
 new_client_rows={g:{n:actual_rows[d+"/"+n]for n in new_clients[g]}for g,d,c in GROUPS if g in CR.GROUPS}
 client=CR.bind(old_clients,new_clients,old_client_rows,new_client_rows,target["client_changed_files"])
 negatives=negative_controls(loader,baseline,CR,client,old_clients,new_clients,old_client_rows,new_client_rows,target)
 proofs["negative_controls"]=put(out/"COMPLETE_ADAPTER_NEGATIVE_CONTROLS.json",encode(negatives))
 proofs["client_input_relation"]=compressed(out/"COMPLETE_CLIENT_INPUT_RELATION.json.zlib",client)
 client_summary=dict(changed_files=[dict(group=r["group"],name=r["name"],before=ident(r["before"]),after=ident(r["after"]))for r in client["changed_files"]],
  unchanged_files=client["unchanged_files"],changed_count=len(client["changed_files"]),unchanged_count=len(client["unchanged_files"]),whole28_syntax_parsed=True,
  complete_forward_inverse=True,semantic_population_executed=False,semantic_behavioral_equivalence=None)
 del client,old_clients,new_clients
 original_old_rows={d+"/"+n:dict(r)for g,d,c in GROUPS for n,r in baseline[g].items()}
 relation=member_relation(old,actual,old_rows,actual_rows,original_old_rows,target)
 proofs["member_relation"]=compressed(out/"COMPLETE110_BEFORE_AFTER_INVERSE.json.zlib",relation)
 del relation
 candidate=out/"candidate";candidate.mkdir()
 materialized={}
 from concurrent.futures import ThreadPoolExecutor
 jobs=list(sorted(actual.items()))
 def write_member(job):
  name,raw=job;return name,put(candidate/name,raw)
 with ThreadPoolExecutor(max_workers=4)as pool:
  for name,e in pool.map(write_member,jobs):materialized[name]=e
 need(len(materialized)==110 and all(ident(materialized[n])==loader["files"][n]for n in loader["files"]),"all110 exact materialized source rows")
 closed_tree(candidate,loader["files"])
 for n,e in materialized.items():need(R.read(e)==actual[n],"whole materialized candidate readback")
 # The actual prepared18 and comparison canonical16 JSON bytes remain intact.
 raw_copy_rows={}
 for label,key in(("selected","source_index"),("baseline",None)):
  raw_copy_rows[label]=put(out/("ORIGINAL_"+label.upper()+"_INDEX.json"),raw_indexes[label])
  source=q[key]if key else q["baseline_index"]["canonical"]
  need(ident(raw_copy_rows[label])==ident(source),"entire original-index bytes, never reserialized")
 provenance=dict(schema="r54.canonical-input.full-original-index-binding.v1",
  selected=dict(row=q["source_index"],local_copy=raw_copy_rows["selected"],whole_utf8=raw_indexes["selected"].decode(),parsed=loader),
  comparison_baseline=dict(row=q["baseline_index"]["canonical"],actual_read=q["baseline_index"]["local_copy"],
   local_copy=raw_copy_rows["baseline"],whole_utf8=raw_indexes["baseline"].decode(),parsed=baseline),
  actual_preparation=q["preparation_report"],preparation_input_binding=proofs["preparation_input_binding"],
  source_archive_used=False,archive_reextracted=False,
  canonical_parent_field_means_immediate_prepared_input=True,
  normalized_origin_original_field_means_exact_prepared18_input=True,
  comparison_baseline_is_not_asserted_to_be_selected_lineage_parent=True)
 proofs["original_index_binding"]=compressed(out/"COMPLETE_ORIGINAL_INDEX_BINDING.json.zlib",provenance)
 for e in raw_copy_rows.values():R.read(e)
 for e in proofs.values():R.read(e["compressed"]if "compressed"in e else e)
 final_rows=R.finish()
 counts=dict(functions=parsed["functions"],blocks=parsed["blocks"],instructions=parsed["instructions"],
  external_calls=function_summary["external_calls_after"],unit_count=64)
 whole_readback=dict(schema="r54.canonical-source110.complete-input-readback.v1",
  status="PASS_INPUT_MATERIALIZATION_AND_FULL_PHYSICAL_GATE_ONLY",resource=RESOURCE,
  original_selected_index=q["source_index"],original_preparation_report=q["preparation_report"],
  comparison_baseline=q["baseline_index"],all_original_index_bytes=proofs["original_index_binding"],
  before_members=old_rows,restored_members=actual_rows,materialized_members=materialized,
  complete_read_rows=final_rows,read_calls=R.calls,counts=counts,original14_limits=LIMITS,
  unit_function_instances=instance_count,source_bytes=target["source_total_bytes"],complete64_original_builder=summary,selected_target=target,
  full_physical_relation=function_summary,ssa=ssa_summary,client_input_relation=client_summary,
  proofs=proofs,complete110_before_after_inverse=True,all110_materialized_bytes_equal_original_restored=True,
  all64_original14_checked=True,all_original_SSA2047_declarations_CFG_checked=True,
  original65_recorded_inputs_bound_without_reexecution=True,
  recorded_cold_qualification_transferred=False,original_semantic_populations_executed=False,
  SOURCE_executed=False,compiler_executed=False,linker_executed=False,native_executed=False,
  full_SOURCE_admission=None,actual_native=None,native3043_qualification=None,full_PyTorch_qualification=None)
 readback=put(out/"COMPLETE_INPUT_READBACK.json",encode(whole_readback))
 canonical=dict(schema="r54.canonical110.physical-source-input-index.v1",**counts,limits=LIMITS,
  composition=readback,original_index=q["source_index"],parent_index=q["source_index"],
  qualification=None,full_SOURCE_admission=None,actual_native=None)
 canonical.update({g:{n[len(d)+1:]:e for n,e in materialized.items()if n.startswith(d+"/")}for g,d,c in GROUPS})
 need(set(canonical)==CANONICAL_KEYS and flat(canonical)==loader["files"],"all16 canonical SOURCE fields with exact110 original bytes")
 origin=dict(canonical);origin["schema"]="r54.normalized110.original-source-input-index.v1"
 origin_row=put(out/"ORIGIN_SOURCE_INDEX.json",encode(origin))
 canonical["original_index"]=origin_row
 index=put(out/"CANONICAL_SOURCE_INDEX.json",encode(canonical))
 need(flat(origin)==flat(canonical)==loader["files"]and origin["original_index"]==q["source_index"]
      and origin["parent_index"]==canonical["parent_index"]==q["source_index"],"complete normalized origin and canonical source chain")
 inverse_loader=dict(loader,files=flat(canonical))
 need(inverse_loader==loader and parse(raw_indexes["selected"])==inverse_loader,"entire normalization restores all18 original prepared fields")
 mapping=dict(schema="r54.canonical110.complete-path-identity-map.v1",
  original_source_index=index,original_index_bytes=index,original_origin_index=origin_row,original_origin_index_bytes=origin_row,
  candidate=str(candidate),member_counts={g:c for g,d,c in GROUPS},
  members=[dict(group=g,name=n,original=e,desktop=e,original_put_fsync_and_full_readback=True,whole_utf8_roundtrip=True)
           for g,d,c in GROUPS for n,e in sorted(canonical[g].items())],
  complete_input_readback=readback,normalization_preserves_all110_member_bytes=True,
  full_SOURCE_admission=None,actual_native=None)
 map_row=put(out/"MEMBER_PATH_MAP.json",encode(mapping))
 endpoint=dict(source_index=index,original_index=origin_row,member_path_map=map_row)
 normalization=dict(schema="r54.canonical16.complete-forward-inverse.v1",
  original_selected_index=q["source_index"],actual_preparation=q["preparation_report"],complete_original_raw_indexes=proofs["original_index_binding"],
  normalized_origin=origin_row,canonical_source_index=index,member_path_map=map_row,current_endpoint=endpoint,
  original_selected_field_names=sorted(loader),canonical_field_names=sorted(canonical),
  added_fields=sorted(CANONICAL_KEYS-set(loader)),selected_only_fields_preserved_in_full_inverse=sorted(set(loader)-CANONICAL_KEYS),all110_rows_roundtrip=True,
  inverse_selected_object=inverse_loader,complete_original_selected_raw_preserved=raw_copy_rows["selected"],
  raw_originals_never_reserialized=True,full_SOURCE_admission=None,actual_native=None)
 proofs["normalization"]=put(out/"COMPLETE_CANONICAL16_NORMALIZATION.json",encode(normalization))
 need(len(normalization["original_selected_field_names"])==18 and len(normalization["canonical_field_names"])==16,"complete original18 to canonical16 field sets and all18 inverse")
 return dict(schema="r54.canonical-input-preparation.result.v1",status="PASS_COMPLETE_CANONICAL_INPUTS_SOURCE_PENDING",
  canonical_source_index=index,original_index=origin_row,member_path_map=map_row,current_endpoint=endpoint,
  complete_input_readback=readback,counts=counts,source_bytes=target["source_total_bytes"],selected_target=target,
  unit_function_instances=instance_count,complete_function_delta=function_summary,client_input_relation=client_summary,
  full64_original14_and_SSA2047_declarations_CFG=True,all110_materialized_source_bytes_unchanged=True,
  original32_binding_controls_executed=False,original_semantic_populations_executed=False,
  actual_SOURCE=False,full_SOURCE_admission=None,actual_native=None,native3043_qualification=None,full_PyTorch_qualification=None,
  proofs=proofs)

OUT_CREATED=False
def main():
 global OUT_CREATED
 started=time.monotonic();cpu=time.process_time();q=None
 resource.setrlimit(resource.RLIMIT_CPU,(180,180));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
 def timeout(sig,frame):raise TimeoutError("original180-second preparation wall budget")
 signal.signal(signal.SIGALRM,timeout);signal.alarm(180)
 try:
  request_raw=sys.stdin.buffer.read(4194305);need(len(request_raw)<=4194304,"bounded complete request")
  q=parse(request_raw);result=prepare(q);out=path(q["output"])
  actual_request=put(out/"REQUEST.actual.json",request_raw)
  controller=path(q["controller"]["path"]).read_bytes();need(pin(controller)==ident(q["controller"]),"complete controller remains unchanged")
  actual_controller=put(out/"CONTROLLER.actual.py",controller)
  result.update(actual_request=actual_request,actual_controller=actual_controller,
   resource=RESOURCE,elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,
   maximum_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
  report=put(out/"REPORT.json",encode(result))
  handoff=put(out/"HANDOFF.json",encode(dict(schema="r54.canonical-input-preparation.handoff.v1",
   status=result["status"],report=report,canonical_source_index=result["canonical_source_index"],
   full_SOURCE_admission=None,actual_native=None,native3043_qualification=None)))
  print(json.dumps(dict(status=result["status"],report=report,handoff=handoff,
   counts=result["counts"],full_SOURCE_admission=None),sort_keys=True));return 0
 except BaseException as e:
  failure=dict(schema="r54.canonical-input-preparation.failure.v1",status="FAIL_R54_CANONICAL_INPUT_PREPARATION",
   error_type=type(e).__name__,error=str(e),resource=RESOURCE,
   elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,
   full_SOURCE_admission=None,actual_native=None,native3043_qualification=None)
  if OUT_CREATED:put(path(q["output"])/"FAILURE.json",encode(failure))
  print(json.dumps(failure,sort_keys=True),file=sys.stderr);return 1
 finally:signal.alarm(0)
if __name__=="__main__":raise SystemExit(main())
