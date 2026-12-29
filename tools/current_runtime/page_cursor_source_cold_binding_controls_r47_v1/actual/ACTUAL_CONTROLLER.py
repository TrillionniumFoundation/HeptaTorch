"""Bounded AST, complete derivation and synthetic data controls for the SOURCE/cold binder.
This does not execute SOURCE, any semantic model, the physical gate, a compiler,
a linker or native code. The original32 integration-control plan stays unexecuted.
"""
import ast,copy,hashlib,json,os,resource,signal,stat,sys,time,traceback,types
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(15,15))
resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
signal.alarm(30)
def need(value,message):
 if not value:raise AssertionError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def ident(row):return {k:row[k]for k in("bytes","sha256")}
def pairs(rows):
 result={}
 for key,value in rows:need(key not in result,"unique complete JSON key");result[key]=value
 return result
def parse(raw):return json.loads(raw,object_pairs_hook=pairs)
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(row):
 path=Path(row["path"]);need(path.is_absolute()and not any(p.is_symlink()for p in(path,*path.parents)),"absolute ordinary input")
 fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link input")
  with os.fdopen(fd,"rb",closefd=False)as f:raw=f.read()
  b=os.fstat(fd);c=path.lstat()
  need(all(getattr(a,k)==getattr(b,k)==getattr(c,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"entire stable input")
 finally:os.close(fd)
 need(pin(raw)==ident(row),"entire immutable input "+str(path));return raw
def put(path,value):
 raw=value if type(value)is bytes else enc(value);path=Path(path)
 need(path.is_absolute()and not any(p.is_symlink()for p in path.parents),"absolute ordinary output")
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 need(path.read_bytes()==raw,"entire newly written control output");return dict(path=str(path),**pin(raw))
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated strict diagnostic")
q=parse(sys.stdin.buffer.read())
need(q["schema"]=="r47.page-cursor.source-cold-binder-pure-controls-request.v1"and set(q)=={"schema","controller","files","output"},"complete diagnostic request")
need(set(q["files"])=={"binding","original_binding","whole_inverse","unbound_templates","negative_plan"},"all five frozen control inputs")
controller=read(q["controller"]);need(q["controller"]["path"]==str(Path(__file__).absolute()),"actual diagnostic controller")
raws={k:read(v)for k,v in q["files"].items()}
out=Path(q["output"]);need(out.is_absolute()and not out.exists(),"new diagnostic output only");out.mkdir(parents=True)
wall=time.monotonic_ns();cpu=time.process_time_ns();checks=[];negative=[]
R=dict(schema="r47.page-cursor.source-cold-binder-pure-controls.v1",status="STARTING",
 synthetic_data_controls_only=True,actual_SOURCE_executed=False,physical_gate_executed=False,
 semantic_models_executed=False,compiler_executed=False,linker_executed=False,native_executed=False,
 original32_integration_controls_executed=False,full_SOURCE_admission=None,full3043_qualification=None)
def reject(name,fn,expected=(ValueError,)):
 try:fn()
 except BaseException as error:
  need(isinstance(error,expected),"expected rejection "+name+": "+type(error).__name__)
  row=dict(name=name,rejected=True,type=type(error).__name__,message=str(error));negative.append(row);return row
 raise AssertionError("missing rejection "+name)
try:
 tree=ast.parse(raws["binding"]);compile(tree,q["files"]["binding"]["path"],"exec")
 ast.parse(raws["original_binding"])
 allowed=(ast.Import,ast.ImportFrom,ast.Assign,ast.FunctionDef,ast.ClassDef)
 for node in tree.body:
  if isinstance(node,ast.Expr):need(isinstance(node.value,ast.Constant)and type(node.value.value)is str,"top-level documentation only")
  else:need(isinstance(node,allowed),"definitions and fixed constants only")
 inv=parse(raws["whole_inverse"])
 need(inv["schema"]=="r47.page-cursor.complete-source-cold-binding.whole-derivation.v1"
      and inv["before"]["whole_utf8"].encode()==raws["original_binding"]and ident(inv["before"])==pin(raws["original_binding"])
      and inv["after"]["whole_utf8"].encode()==raws["binding"]and ident(inv["after"])==pin(raws["binding"]),"whole original and current derivation endpoints")
 value=raws["original_binding"];steps=[]
 for edit in inv["edits"]:
  before,after=edit["before"].encode(),edit["after"].encode();offset=edit["offset"]
  need(pin(value)==edit["whole_before"]and value.count(before)==1 and value.find(before)==offset,"entire unique forward edit")
  value=value[:offset]+after+value[offset+len(before):]
  need(pin(value)==edit["whole_after"],"entire forward identity");steps.append(dict(offset=offset,before=pin(before),after=pin(after)))
 need(value==raws["binding"]and len(steps)==3,"all complete current derivation")
 for edit in reversed(inv["edits"]):
  before,after=edit["before"].encode(),edit["after"].encode();offset=edit["offset"]
  need(value[offset:offset+len(after)]==after,"entire inverse replacement")
  value=value[:offset]+before+value[offset+len(after):]
 need(value==raws["original_binding"],"entire original recovered")
 common=inv["preserved_common"];body=common["whole_utf8"].encode()
 need(len(body)==614 and pin(body)==ident(common)
      and raws["original_binding"][common["before_offset"]:common["before_offset"]+614]==body
      and raws["binding"][common["after_offset"]:common["after_offset"]+614]==body,"entire original614 primitive block")
 B=types.ModuleType("_current_source_binder_pure_controls");B.__file__=q["files"]["binding"]["path"];sys.modules[B.__name__]=B
 exec(compile(tree,B.__file__,"exec"),B.__dict__)
 templates=parse(raws["unbound_templates"]);plan=parse(raws["negative_plan"])
 need(templates["status"]==plan["status"]=="PREPARED_NOT_EXECUTED"
      and templates["request_template"]["ready"]is False and templates["request_template"]["source_contract"]is None
      and templates["source_contract_template"]["ready"]is False,"complete unbound templates remain unbound")
 need(plan["control_count"]==len(plan["controls"])==32 and [r["id"]for r in plan["controls"]]==list(range(1,33))
      and all(r["status"]=="PREPARED_NOT_EXECUTED"for r in plan["controls"]),"all original32 integration controls retained and unexecuted")
 for key in("source_controller","source_outer_runner","source_outer_inputs","source_supervisor","source_control_manifest","current_input_manifest",
            "source_report","static_handoff","actual_local_source_index","actual_source_report","actual_source_handoff","actual_source_artifacts"):
  need(templates["source_contract_template"][key]is None,"all actual SOURCE control/output rows explicitly absent")
 checks.append(dict(name="complete_AST_and_whole_three_step_derivation",steps=steps,common=pin(body),all_original32_integration_controls_unexecuted=True))
 calls=[]
 def forbidden_read(row):
  calls.append(row);raise AssertionError("unbound request must not read an actual input")
 reject("unbound request refuses before any read",lambda:B.verify(forbidden_read,templates["request_template"]))
 need(calls==[],"zero read for unbound request")
 bad=dict(templates["request_template"],schema="old",ready=True)
 reject("wrong request schema refuses before any read",lambda:B.verify(forbidden_read,bad))
 need(calls==[],"zero read for wrong schema")
 base="/synthetic-r47-source-binder-controls"
 def row(name,raw):return dict(path=base+"/"+name,**pin(raw))
 contract_raw=enc(templates["source_contract_template"]);contract_row=row("UNBOUND.json",contract_raw);one=[]
 def one_read(item):
  one.append(item);need(item==contract_row,"only the complete unbound template may be read");return contract_raw
 reject("unbound actual contract refuses before module import",lambda:B.verify(one_read,dict(schema="r47.page-cursor.complete-source-original65-binding.v1",ready=True,source_contract=contract_row)))
 need(one==[contract_row],"only one template read and no actual input")
 checks.append(dict(name="unbound_requests_are_fail_closed",request_reads=0,contract_reads=1,actual_SOURCE_started=False))
 sc=copy.deepcopy(templates["source_contract_template"]);sc["ready"]=True;sc["source_controls"]=base+"/current"
 names={"source_controller":("SOURCE_CURRENT.py",B.SOURCE),"source_outer_runner":("RUN_SOURCE_CURRENT.py",B.RUNNER),
  "source_outer_inputs":("RUN_SOURCE_INPUTS.json",pin(b"")),"source_supervisor":("ORIGINAL_SOURCE_SUPERVISOR.py",B.SUPERVISOR),
  "source_control_manifest":("CONTROL_MANIFEST.json",pin(b"")),"current_input_manifest":("CURRENT_INPUTS.json",pin(b""))}
 for key,(name,p)in names.items():sc[key]=dict(path=sc["source_controls"]+"/"+name,**p)
 for key in("source_report","static_handoff","actual_local_source_index","actual_source_report","actual_source_handoff","actual_source_artifacts"):
  sc[key]=dict(path=base+"/metadata-only/"+key+".json",**pin(b""))
 sc["source_authority"]=dict(receipt=dict(path=base+"/metadata-only/RECEIPT.json",**pin(b"")),
  observer=dict(path=sc["source_controls"]+"/LOCAL_STAGE_ENTRY.py",**B.OBSERVER))
 sc["source_expected"].update(controller=sc["source_controller"],cwd=sc["source_controls"],
  command=["/usr/bin/python3","-I","-S","-B",sc["source_controller"]["path"]])
 need(len(B.require_actual_source(sc))==14,"synthetic metadata shape only accepted; no authority or SOURCE execution")
 metadata_changes=[
  (("schema",),"old"),(("ready",),False),(("source_counts","functions"),4460),
  (("machine_binding","sha256"),"0"*64),(("source_controller","sha256"),"0"*64),
  (("source_outer_runner","sha256"),"0"*64),(("source_supervisor","sha256"),"0"*64),
  (("operator_records","sha256"),"0"*64),(("source_authority","observer","sha256"),"0"*64),
  (("source_authority","receipt"),None),(("source_expected","task_kind"),"cold"),
  (("source_expected","controller"),dict(sc["source_controller"],path=base+"/other.py")),
  (("source_expected","timeout_seconds"),181),(("source_expected","memory_max_bytes"),2147483649),
  (("source_expected","exit_code"),1),(("source_expected","stdin"),""),
  (("source_expected","unit"),"old.service"),(("source_expected","env","EXTRA"),"forbidden"),
  (("source_expected","cwd"),base+"/wrong"),(("source_outer_inputs","path"),base+"/wrong-inputs.json"),
  (("source_authority","observer","path"),base+"/wrong-observer.py")]
 for route,value in metadata_changes:
  bad=copy.deepcopy(sc);target=bad
  for key in route[:-1]:target=target[key]
  target[route[-1]]=value
  reject("metadata "+"/".join(route),lambda bad=bad:B.require_actual_source(bad))
 checks.append(dict(name="synthetic_contract_shape_predicates_only",positive_shape=True,negative_shapes=len(metadata_changes),
  authority_verified=False,full_SOURCE_admission=None,actual_records_fabricated=False))
 a,b=row("a.bin",b"alpha"),row("b.bin",b"beta");values={a["path"]:b"alpha",b["path"]:b"beta"};observed=[]
 def fixture_read(item):
  observed.append(dict(item));return values[item["path"]]
 E=B.Evidence(fixture_read)
 need(E.complete(a)==b"alpha"and E.complete(b)==b"beta","entire synthetic bytes")
 need(E.final()==[a,b]and E.calls==4 and observed==[a,b,a,b],"every complete row reread in sorted final population")
 checks.append(dict(name="complete_reader_and_final_stability",input_rows=[a,b],read_calls=4,entire_values_compared=True))
 for name,changed in(
  ("relative path",dict(a,path="a.bin")),("parent traversal",dict(a,path=base+"/../escape")),
  ("negative size",dict(a,bytes=-1)),("boolean size",dict(a,bytes=True)),("text size",dict(a,bytes="5")),
  ("short digest",dict(a,sha256="0"*63)),("nonhex digest",dict(a,sha256="g"*64))):
  reject("full identity "+name,lambda changed=changed:B.full(changed))
 reject("reader must return bytes not text",lambda:B.Evidence(lambda item:"alpha").complete(a))
 reject("reader must return immutable bytes not bytearray",lambda:B.Evidence(lambda item:bytearray(b"alpha")).complete(a))
 reject("entire read digest mismatch",lambda:B.Evidence(lambda item:b"changed").complete(a))
 changed_reader=B.Evidence(lambda item:b"alpha"if item["sha256"]==a["sha256"]else b"changed")
 changed_reader.complete(a)
 reject("one actual identity per path",lambda:changed_reader.complete(dict(path=a["path"],**pin(b"changed"))))
 counter=[0]
 def changes_at_final(item):
  counter[0]+=1;return b"alpha"if counter[0]==1 else b"changed"
 changing=B.Evidence(changes_at_final);changing.complete(a)
 reject("late whole input change during final reread",changing.final)
 missing=B.Evidence(lambda item:b"alpha")
 reject("unknown unpinned original read argument",lambda:missing.fread(a["path"]))
 missing.note(a);need(missing.fread(a["path"])==b"alpha","exact unique full row resolves original unpinned argument")
 ambiguous=B.Evidence(lambda item:b"alpha");ambiguous.note(a);ambiguous.note(dict(path=a["path"],**pin(b"other")))
 reject("ambiguous unpinned original read argument",lambda:ambiguous.fread(a["path"]))
 need(ambiguous.fread(a["path"],a)==b"alpha","explicit original expected bytes resolve a version without changing the read path")
 original_expected=dict(a,path=base+"/ignored-expected-path")
 need(B.Evidence(lambda item:b"alpha").fread(a["path"],original_expected)==b"alpha","original read expected metadata binds bytes while actual path is the explicit argument")
 reject("duplicate JSON record keys",lambda:B.parse(b'{"x":1,"x":2}'))
 need(B.parse(b'{"value":18446744073709551615}')["value"]==18446744073709551615,"entire unsigned64 decimal value retained")
 nested=enc(dict(child=a,nested=[dict(other=b)]));nrow=row("nested.json",nested)
 catalog=B.Evidence(lambda item:nested if item["path"]==nrow["path"]else values[item["path"]])
 need(catalog.record(nrow)==parse(nested)and catalog.fread(a["path"])==b"alpha"and catalog.fread(b["path"])==b"beta","all nested complete reference identities discovered")
 duplicate_row=row("duplicate.json",b'{"x":1,"x":2}')
 reject("complete JSON read rejects duplicate keys",lambda:B.Evidence(lambda item:b'{"x":1,"x":2}').complete(duplicate_row))
 checks.append(dict(name="whole_reader_negative_paths_and_nested_reference_catalog",duplicate_keys_rejected=True,entire_u64_preserved=True,
  late_input_change_rejected=True,ambiguous_unpinned_read_rejected=True))
 root=Path(base)/"closed";code_a=b"VALUE = 1\n";code_b=b"VALUE = 2\n"
 members={"a.py":pin(code_a),"b.py":pin(code_b)}
 manifest=enc(dict(files=members));manifest_row=dict(path=str(root/"CONTROL_MANIFEST.json"),**pin(manifest))
 member_bytes={str(root/"a.py"):code_a,str(root/"b.py"):code_b,manifest_row["path"]:manifest}
 complete=[]
 def closed_read(item):
  complete.append(item);return member_bytes[item["path"]]
 got,files=B.closure(B.Evidence(closed_read),manifest_row,root,dict(members))
 need(got==parse(manifest)and len(files)==2 and len(complete)==3,"whole closed manifest and every member read")
 def bad_closure(value,required=None,manifest_path=None):
  raw=enc(value);entry=dict(path=manifest_path or str(root/"CONTROL_MANIFEST.json"),**pin(raw))
  return B.closure(B.Evidence(lambda item:raw if item["path"]==entry["path"]else member_bytes[item["path"]]),
   entry,root,dict(members)if required is None else required)
 reject("closed manifest exact locator",lambda:bad_closure(dict(files=members),manifest_path=str(root/"OTHER.json")))
 reject("closed manifest relative traversal",lambda:bad_closure(dict(files={"../escape":pin(b"")})))
 reject("closed manifest absolute member",lambda:bad_closure(dict(files={base+"/escape":pin(b"")})))
 reject("closed manifest noncanonical relative name",lambda:bad_closure(dict(files={"a//b":pin(b"")})))
 reject("closed manifest missing required member",lambda:bad_closure(dict(files={"a.py":pin(code_a)})))
 reject("closed manifest changed required complete identity",lambda:bad_closure(dict(files=members),required={"a.py":pin(b"changed")}))
 module_raw=b"VALUE = 7\n";module_row=row("module.py",module_raw)
 m=B.module(lambda item:module_raw,module_row,"_r47_control_only_module",pin(module_raw))
 need(m.VALUE==7,"original module helper compiles complete declared harmless synthetic module")
 reject("module expected whole bytes differ",lambda:B.module(lambda item:module_raw,module_row,"_r47_bad_control_module",pin(b"changed")))
 reject("module syntax error retained",lambda:B.module(lambda item:b"def :",row("invalid.py",b"def :"),"_r47_syntax_control_module",pin(b"def :")),(SyntaxError,))
 checks.append(dict(name="complete_closed_manifests_and_original_module_helper",members=files,read_calls=3,all_members_read=True))
 source_tree=ast.parse(raws["binding"]);defs={n.name:n for n in source_tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 need(set(defs)=={"need","pin","ident","unique","parse","module","encode","full","Evidence","closure","require_actual_source","source","verify"},"complete current callable population")
 def call_names(node):return [ast.unparse(x.func)for x in ast.walk(node)if isinstance(x,ast.Call)]
 source_calls=call_names(defs["source"]);verify_calls=call_names(defs["verify"])
 required=("OR.verify","runner.current_endpoint","runner.verify_read_roles","runner.verify_core_collection",
  "runner.verify_query_collection","runner.verify_legacy_reference","runner.verify_current_construction",
  "runner.verify_extra_reads","runner.verify_current_corners","CT.verify_static_endpoint")
 need(all(source_calls.count(name)==1 for name in required)and verify_calls.count("MB.verify_machine_only")==1,"every exact retained external verifier invoked once")
 need(not any(name.endswith((".Popen",".run_bounded",".start",".mkdir",".write_bytes",".open"))or name in("open","execfile")
              for name in source_calls+verify_calls),"orchestrator starts no process and performs no direct output I/O")
 checks.append(dict(name="complete_retained_verifier_call_graph",source_verifiers=list(required),machine_verifier="MB.verify_machine_only",
  direct_process_or_output_calls=False))
 need(len(negative)==len({n["name"]for n in negative})and all(n["rejected"]for n in negative),"all distinct pure negative controls rejected")
 for name,entry in q["files"].items():need(read(entry)==raws[name],"every complete diagnostic input remains unchanged "+name)
 need(read(q["controller"])==controller,"entire diagnostic controller remains unchanged")
 proof=put(out/"COMPLETE_PURE_CONTROL_PROOF.json",dict(schema="r47.page-cursor.source-cold-binder-complete-pure-control-proof.v1",
  input_rows=q["files"],checks=checks,negative_controls=negative,original_integration_plan=q["files"]["negative_plan"],
  integration_control_count=32,integration_controls_executed=False,synthetic_data_controls_only=True,
  actual_SOURCE_executed=False,physical_gate_executed=False,semantic_models_executed=False,
  compiler_executed=False,linker_executed=False,native_executed=False,full_SOURCE_admission=None,full3043_qualification=None))
 R.update(status="PASS_BINDER_AST_WHOLE_INVERSE_AND_PURE_DATA_CONTROLS_ONLY",proof=proof,
  full_AST=True,whole_forward_inverse=True,original614_primitives_unchanged=True,complete_inputs_reread=True,
  pure_negative_controls=len(negative),all_pure_negative_controls_rejected=True)
except BaseException as error:R.update(status="FAIL_BINDER_PURE_CONTROLS",error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
R.update(controller=q["controller"],elapsed_ns=time.monotonic_ns()-wall,cpu_ns=time.process_time_ns()-cpu,
 maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,resource=dict(cpu_seconds=15,timeout_seconds=30,memory_max_bytes=536870912))
report=put(out/"REPORT.json",R);put(out/"REQUEST.json",q);put(out/"CONTROLLER.py",controller)
print(json.dumps(dict(status=R["status"],report=report),sort_keys=True),flush=True)
raise SystemExit(0 if R["status"]=="PASS_BINDER_AST_WHOLE_INVERSE_AND_PURE_DATA_CONTROLS_ONLY"else 1)
