"""Independent whole-value tests of the unchanged original parser and its scoped memo.
This executes Python parsing only. It never calls a physical gate, HIA model,
compiler, native image or SOURCE admission.
"""
import argparse,ast,copy,hashlib,json,os,resource,stat,sys,time,types
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):
 need(type(b)is bytes,"complete bytes");return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,expected=None):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"absolute ordinary file")
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link input")
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
  z=os.fstat(fd);c=p.lstat()
  need(all(getattr(a,k)==getattr(z,k)==getattr(c,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input")
 finally:os.close(fd)
 if expected is not None:need(pin(b)==ident(expected),"complete byte identity "+str(p))
 return b
def put(p,value):
 b=value if type(value)is bytes else enc(value);p=Path(p)
 need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary independent output")
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"complete durable output readback");return dict(path=str(p),**pin(b))

SOURCE={"bytes":46957,"sha256":"0c91b110f862e81b87ec960c02059ef1b4fbff6b28c102c0c083c23bd03a40d2"}
BUILDER={"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"}
MAP={"bytes":94135,"sha256":"0cf8c0a434451d9a50f5a9b25d466021b597538baeca8e3feaa1ac44351d248f"}
INDEX={"bytes":41148,"sha256":"38d66e1833ddf96197e2fd69e2da495cd771ce210c29102babdd801cc25d3b17"}
ORIGIN={"bytes":41471,"sha256":"5a34f7f0163e344186ab4c9ffc1f2ded0c8ca301ffea6ebe8749ea98c0fe2bba"}
PG={"bytes":15880,"sha256":"a725f2adf49b9b41411e73e417838132996f0fab64219985bd06269bb9bc8a13"}
COUNTS=dict(functions=4461,blocks=44272,instructions=211637,external_calls=26487,unit_count=64)
GROUPS=(("source82",82),("client14",14),("canonical_client14",14))
PREFIX="tools/current_runtime/source/"
RP=PREFIX+"runtime.hepta"
MP="tools/current_runtime/source/manifest.json"
BP="tools/current_runtime/build.py"
SYNTHETIC=b"""hia-asm.v1 hepta.hia.program.v8 memo_control_a
fn beta() -> () effects() entry(bb)
block bb()
  ret()
end
fn alpha() -> () effects() entry(bb)
block bb()
  %tmp = call() {"function":"beta"}
end
"""
class InjectedBodyError(Exception):pass
class InjectedEntryError(Exception):pass

def defs(raw):
 tree=ast.parse(raw);lines=raw.splitlines(keepends=True);result={}
 for node in tree.body:
  if isinstance(node,ast.FunctionDef):
   need(node.name not in result,"one complete function body")
   result[node.name]=b"".join(lines[node.lineno-1:node.end_lineno])
 return result

def module(raw,path,name):
 value=types.ModuleType(name);value.__file__=str(path)
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
 return value

def error_row(error):
 return dict(type=type(error).__name__,qualified_type=type(error).__module__+"."+type(error).__qualname__,message=str(error))

def capture_error(work):
 try:work()
 except BaseException as error:return error_row(error)
 raise AssertionError("expected an actual rejection")

def assert_disjoint(a,b,Memo):
 need(a is not b and tuple(a)==tuple(b)==Memo.FIELDS,"complete fresh root and original field order")
 for name in Memo.FIELDS[:5]:need(a[name]is not b[name],"fresh mutable field "+name)
 need(all(a["calls"][name]is not b["calls"][name]for name in a["calls"]),"fresh every call set")

def poison(value):
 value["definitions"]["__caller_mutation__"]=b"not HIA"
 value["imports"]["__caller_mutation__"]=((),(),())
 value["signatures"]["__caller_mutation__"]=((),(),())
 value["exports"].append("__caller_mutation__")
 for targets in value["calls"].values():targets.add("__caller_mutation__")
 value["calls"]["__caller_mutation__"]={"__caller_mutation__"}
 for name in("functions","blocks","instructions"):value[name]=-1

def inverse_control(raw,before,after):
 q=json.loads(raw)
 need(q["schema"]=="r47.current47.parser-memo-entry-regex-code-branches-whole-inverse.v4","complete memo inverse schema")
 need(q["before"]["whole_utf8"].encode()==before and pin(before)==ident(q["before"])
      and q["after"]["whole_utf8"].encode()==after and pin(after)==ident(q["after"]),"entire memo endpoints")
 result=before;rows=[]
 for index,edit in enumerate(q["edits"]):
  a,b=edit["before"].encode(),edit["after"].encode()
  need(result.count(a)==1,"unique entire forward preimage");prior=pin(result)
  result=result.replace(a,b,1);need(result.count(b)==1,"unique entire inverse image")
  rows.append(dict(index=index,before=prior,after=pin(result),removed=pin(a),inserted=pin(b)))
 need(result==after and len(rows)==8,"eight complete forward control edits")
 for row,edit in zip(reversed(rows),reversed(q["edits"])):
  a,b=edit["before"].encode(),edit["after"].encode()
  need(pin(result)==row["after"]and result.count(b)==1,"whole reverse stage")
  result=result.replace(b,a,1);need(pin(result)==row["before"],"whole reverse preimage")
 need(result==before,"whole original memo recovered")
 return dict(before=pin(before),after=pin(after),edits=rows,complete_forward=True,complete_reverse=True)

def bind_population(files,q,M):
 mapping=json.loads(files["member_map"]);source=json.loads(files["source_index"]);origin=json.loads(files["origin_index"])
 need(pin(files["member_map"])==MAP and pin(files["source_index"])==INDEX and pin(files["origin_index"])==ORIGIN,
      "both complete canonical index bytes and original member map")
 need(mapping["member_counts"]==dict(GROUPS)and len(mapping["members"])==110,"all110 original map records")
 need(ident(mapping["original_source_index"])==INDEX and ident(mapping["original_origin_index"])==ORIGIN
      and mapping["original_index_bytes"]==q["files"]["source_index"]
      and mapping["original_origin_index_bytes"]==q["files"]["origin_index"],"actual complete raw-index locators")
 need(source["limits"]==origin["limits"]==dict(M.LIMITS)and len(M.LIMITS)==14,"all14 original unchanged limits")
 need({k:source[k]for k in COUNTS}=={k:origin[k]for k in COUNTS}==COUNTS,"current aggregate and64 unit counts")
 mapped={};binding_rows=[]
 for row in mapping["members"]:
  key=(row["group"],row["name"])
  need(key not in mapped and row["original_put_fsync_and_full_readback"]is True and row["whole_utf8_roundtrip"]is True,
       "one whole materialized member record")
  group,name=key
  need(row["original"]==source[group][name]and ident(row["original"])==ident(origin[group][name])==ident(row["desktop"]),
       "exact full original row and equal desktop bytes")
  need(Path(row["desktop"]["path"]).is_absolute(),"ordinary absolute member locator")
  mapped[key]=row
  binding_rows.append(dict(group=group,name=name,original=row["original"],desktop=row["desktop"]))
 need(set(mapped)=={(g,n)for g,count in GROUPS for n in source[g]},"whole110 bijection")
 for g,count in GROUPS:
  need(len(source[g])==len(origin[g])==count and set(source[g])==set(origin[g]),"all group names/counts")
 need(mapped[("source82",BP)]["desktop"]==q["files"]["builder"]
      and mapped[("source82",MP)]["desktop"]==q["files"]["manifest"],"actual builder and manifest from current source82")
 manifest=json.loads(files["manifest"])
 need(manifest["schema"]=="heptatorch.complete-runtime-source.v1"and len(manifest["units"])==64
      and PREFIX+manifest["runtime"]["path"]==RP,"all original manifest population")
 entries=[dict(name="aggregate",path=RP,sha256=manifest["runtime"]["sha256"],unit=False)]
 entries.extend(dict(name=r["name"],path=PREFIX+r["path"],sha256=r["sha256"],unit=True)for r in manifest["units"])
 need(entries[1]["name"]=="rng03"and entries[-1]["name"]=="owners"
      and len({r["path"]for r in entries})==65,"ordered original64 owners and one aggregate")
 rows=[]
 for entry in entries:
  row=mapped[("source82",entry["path"])]
  need(row["desktop"]["sha256"]==entry["sha256"],"manifest exact source byte identity")
  rows.append(dict(name=entry["name"],member_name=entry["path"],unit=entry["unit"],source=row["desktop"],original=row["original"]))
 return rows,dict(full110_map_rows_bound=True,complete110_file_bytes_read=False,
                  purpose="Full map/index custody; actual parser diagnostic reads only aggregate plus64 units and controls.",
                  rows=binding_rows,source_index=pin(files["source_index"]),origin_index=pin(files["origin_index"]),
                  member_map=pin(files["member_map"]),limits=dict(M.LIMITS))

def actual_population(rows,M,Memo,builder_raw):
 original=M.parse_source;records=[]
 with Memo.scope(M,builder_raw)as scoped:
  for ordinal,row in enumerate(rows):
   raw=read(row["source"]["path"],row["source"])
   reference=original(raw,row["unit"])
   first=M.parse_source(raw,unit=row["unit"]);second=M.parse_source(raw,unit=row["unit"])
   need(reference==first==second and Memo.freeze_result(reference)==Memo.freeze_result(first)==Memo.freeze_result(second),
        "all original eight fields equal independent full parser result")
   assert_disjoint(first,reference,Memo);assert_disjoint(second,first,Memo)
   baseline=Memo.freeze_result(reference);poison(first)
   third=M.parse_source(raw,unit=row["unit"])
   need(Memo.freeze_result(third)==baseline and reference==second==third,
        "caller mutation of all eight returned fields cannot change cached or earlier values")
   assert_disjoint(third,reference,Memo);assert_disjoint(third,second,Memo)
   records.append(dict(ordinal=ordinal,**row,full_input=pin(raw),all_eight_reference_fields_equal=True,
                       all_return_mutable_containers_disjoint=True,all_eight_field_caller_poison_isolated=True,
                       counts={k:reference[k]for k in("functions","blocks","instructions")},
                       declarations=len(reference["signatures"]),imports=len(reference["imports"]),
                       exports=len(reference["exports"]),call_sets=len(reference["calls"])))
   del raw,reference,first,second,third,baseline
 proof=scoped.report()
 need(M.parse_source is original and len(records)==65 and proof["logical_calls"]==195
      and proof["original_parser_calls"]==65 and proof["original_parser_successes"]==65
      and proof["original_parser_failures"]==0 and proof["exact_memo_hits"]==130
      and proof["successful_unique_templates"]==65,"65 real original misses and130 exact returns; no prior result seeded")
 need(proof["status"]=="PASS_SCOPED_PARSER_VALUE_MECHANICS_ONLY","actual complete population mechanics passed")
 need(records[0]["counts"]=={k:COUNTS[k]for k in("functions","blocks","instructions")}
      and sum(r["counts"]["functions"]for r in records[1:])==4489,"entire actual aggregate and4489 unit function instances")
 return dict(reference_original_parser_calls=65,scoped=proof,records=records)

def key_and_error_controls(M,Memo,builder_raw):
 original=M.parse_source;controls=[]
 changed=SYNTHETIC.replace(b"memo_control_a\n",b"memo_control_b\n",1)
 need(len(changed)==len(SYNTHETIC)and sum(a!=b for a,b in zip(changed,SYNTHETIC))==1,"exact one-byte raw change")
 with Memo.scope(M,builder_raw)as scoped:
  a=M.parse_source(SYNTHETIC,False);b=M.parse_source(changed,False)
  need(a==original(SYNTHETIC,False)and b==original(changed,False),"two actual whole original values")
  wrong_expected=capture_error(lambda:original(SYNTHETIC,True))
  wrong_actual=capture_error(lambda:M.parse_source(SYNTHETIC,True))
  need(wrong_actual==wrong_expected,"one unit-bool change retains exact original rejection")
 proof=scoped.report()
 need(proof["original_parser_calls"]==3 and proof["exact_memo_hits"]==0
      and proof["successful_unique_templates"]==2 and proof["original_parser_failures"]==1,
      "one source byte and one bool change never hit a different key")
 controls.append(dict(name="entire_bytes_and_strict_unit_key",proof=proof,original_error=wrong_expected))
 with Memo.scope(M,builder_raw)as failed:
  raw=b"invalid whole source\n";expected=capture_error(lambda:original(raw,False))
  for _ in range(2):need(capture_error(lambda:M.parse_source(raw,False))==expected,"identical original failure type/message")
 proof=failed.report()
 need(proof["original_parser_calls"]==2 and proof["original_parser_failures"]==2
      and proof["exact_memo_hits"]==0 and proof["successful_unique_templates"]==0,"failed calls never cached")
 controls.append(dict(name="two_exact_original_parser_failures_not_cached",proof=proof,original_error=expected))
 with Memo.scope(M,builder_raw)as uncacheable:
  ref=original(SYNTHETIC,False)
  need(M.parse_source(SYNTHETIC,False)==ref,"actual bool baseline")
  need(M.parse_source(SYNTHETIC,0)==original(SYNTHETIC,0)==ref,"integer zero falls through to original")
  need(M.parse_source(SYNTHETIC,False)==ref,"bool hit remains its own template")
  mutable=bytearray(SYNTHETIC)
  need(M.parse_source(mutable,False)==original(mutable,False),"mutable bytes-like input falls through unchanged")
 proof=uncacheable.report()
 need(proof["logical_calls"]==4 and proof["original_parser_calls"]==3 and proof["exact_memo_hits"]==1
      and proof["successful_unique_templates"]==1 and proof["every_logical_argument_is_complete_cacheable_bytes_and_bool"]is False,
      "non-bool and mutable bytes input never enter the cache")
 controls.append(dict(name="nonbool_or_mutable_input_uses_original",proof=proof))
 need(M.parse_source is original,"original parser restored after all key controls")
 return controls

def dependency_controls(M,Memo,builder_raw):
 controls=[];original=M.parse_source
 altered=capture_error(lambda:Memo.scope(M,builder_raw+b"\n"))
 need(altered["type"]=="AssertionError"and M.parse_source is original,"wrong whole builder rejected before installation")
 controls.append(dict(name="changed_entire_builder_bytes",error=altered,original_parser_restored=True))
 missing=object()
 def attribute(name):
  return(lambda:getattr(M,name,missing),
         lambda value:delattr(M,name)if value is missing else setattr(M,name,value))
 def exercise(name,get,setter,bad):
  with Memo.scope(M,builder_raw)as scoped:
   M.parse_source(SYNTHETIC,False);saved=get()
   try:
    setter(bad)
    error=capture_error(lambda:scoped._wrapper(SYNTHETIC,False))
    need(error["type"]=="AssertionError","changed pure dependency rejected before serving hit")
   finally:setter(saved)
  proof=scoped.report()
  need(M.parse_source is original and proof["status"]=="FAIL_SCOPED_PARSER_VALUE_MECHANICS"
       and proof["exact_memo_hits"]==0 and proof["original_parser_calls"]==1 and proof["dependency_failures"],
       "changed dependency cannot produce cached data or success report")
  controls.append(dict(name=name,error=error,proof=proof))
 wrong_limits=dict(M.LIMITS);wrong_limits["instructions"]+=1
 for name,bad in(("LIMITS",wrong_limits),("NAME",M.NAME+b"x"),("HEADER",M.re.compile(b"x")),
                  ("CALL",M.re.compile(b"y")),("signature",lambda m:((),(),())),
                  ("require",lambda ok,message:None),("re",object()),("len",lambda x:0)):
  get,setter=attribute(name);exercise("changed_builder_dependency_"+name,get,setter,bad)
 for name,bad in(("M",0),("MULTILINE",0),("match",lambda *a,**k:None),
                  ("fullmatch",lambda *a,**k:None),("findall",lambda *a,**k:[]),("_compile",lambda *a,**k:None)):
  get=lambda name=name:getattr(Memo.re,name)
  setter=lambda value,name=name:setattr(Memo.re,name,value)
  exercise("changed_regex_dependency_"+name,get,setter,bad)
 for name in("parse_source","signature","require"):
  function=getattr(M,name)
  get=lambda function=function:function.__code__
  setter=lambda value,function=function:setattr(function,"__code__",value)
  exercise("changed_entire_function_code_"+name,get,setter,(lambda *a,**k:None).__code__)
 get=lambda:original.__defaults__;setter=lambda value:setattr(original,"__defaults__",value)
 exercise("changed_original_parser_default_bool",get,setter,(True,))
 get,setter=attribute("parse_source")
 exercise("replaced_scoped_parser_binding",get,setter,lambda *a,**k:None)
 need(M.parse_source is original,"every changed dependency restored for next independent scope")
 return controls

def lifecycle_controls(M,Memo,builder_raw):
 controls=[];original=M.parse_source
 fresh=Memo.scope(M,builder_raw)
 before=capture_error(fresh.report);need(before["type"]=="AssertionError","open report rejected")
 with fresh:
  active=capture_error(fresh.report);need(active["type"]=="AssertionError","active report rejected")
  M.parse_source(SYNTHETIC,False)
  nested=capture_error(lambda:Memo.scope(M,builder_raw))
  need(nested["type"]=="AssertionError"and M.parse_source is fresh._wrapper,"nested scope rejected without altering outer")
  M.parse_source(SYNTHETIC,False)
 proof=fresh.report()
 need(proof["status"]=="PASS_SCOPED_PARSER_VALUE_MECHANICS_ONLY"and proof["exact_memo_hits"]==1
      and M.parse_source is original,"complete normal outer scope retained")
 controls.append(dict(name="report_lifecycle_and_nested_scope",before=before,active=active,nested=nested,proof=proof))
 with Memo.scope(M,builder_raw)as separate:M.parse_source(SYNTHETIC,False)
 independent=separate.report()
 need(independent["original_parser_calls"]==1 and independent["exact_memo_hits"]==0,"new scope never inherits earlier cache")
 controls.append(dict(name="new_scope_has_no_prior_cache",proof=independent))
 caught=None
 try:
  with Memo.scope(M,builder_raw)as body:
   M.parse_source(SYNTHETIC,False);raise InjectedBodyError("original body exception")
 except InjectedBodyError as error:caught=error_row(error)
 need(caught is not None and M.parse_source is original,"body error propagated with original function restored")
 proof=body.report()
 need(proof["status"]=="FAIL_SCOPED_PARSER_VALUE_MECHANICS"and proof["body_error"]==caught
      and proof["all_scoped_templates_released"]is True,"body failure cannot create pass evidence")
 controls.append(dict(name="body_exception_finally_restore",error=caught,proof=proof))
 entry=Memo.scope(M,builder_raw);guard=entry._guard
 def rejecting_entry(active):
  guard(active)
  if active:raise InjectedEntryError("after scoped installation")
 entry._guard=rejecting_entry
 error=capture_error(entry.__enter__)
 need(error["type"]=="InjectedEntryError"and M.parse_source is original and entry._closed and entry._restored,
      "post-installation entry failure restores original parser immediately")
 proof=entry.report()
 need(proof["status"]=="FAIL_SCOPED_PARSER_VALUE_MECHANICS"and proof["exit_guard_error"]==error,
      "failed entry has closed failing proof and no templates")
 controls.append(dict(name="entry_exception_immediate_restore",error=error,proof=proof))
 guard_error=None
 try:
  with Memo.scope(M,builder_raw)as exit_guard:
   M.parse_source(SYNTHETIC,False);M.parse_source=lambda *a,**k:None
 except AssertionError as error:guard_error=error_row(error)
 need(guard_error is not None and M.parse_source is original,"exit detects changed binding and restores original")
 proof=exit_guard.report()
 need(proof["status"]=="FAIL_SCOPED_PARSER_VALUE_MECHANICS"and proof["exit_guard_error"]==guard_error,
      "exit failure cannot make a successful memo report")
 controls.append(dict(name="exit_guard_failure_finally_restore",error=guard_error,proof=proof))
 need(M.parse_source is original,"all lifecycle paths restore the actual original parser")
 return controls

def code_identity_probe(M,Memo,builder_raw):
 """Compare complete code fields before any parser population is exercised."""
 actual_functions={name:getattr(M,name)for name in Memo.FUNCTIONS}
 compiled=compile(builder_raw,M.parse_source.__code__.co_filename,"exec",dont_inherit=True,optimize=0)
 expected_codes={c.co_name:c for c in compiled.co_consts if type(c)is types.CodeType and c.co_name in Memo.FUNCTIONS}
 need(set(expected_codes)==set(actual_functions),"all three full original code objects")
 rows=[]
 for name,function in actual_functions.items():
  actual=function.__code__;expected=expected_codes[name]
  default_actual=Memo.marshal.dumps(actual);default_expected=Memo.marshal.dumps(expected)
  reference=types.FunctionType(expected,M.__dict__,name,function.__defaults__,function.__closure__)
  bound_actual=Memo.marshal.dumps(actual);bound_expected=Memo.marshal.dumps(expected)
  protocol2_actual=Memo.marshal.dumps(actual,2);protocol2_expected=Memo.marshal.dumps(expected,2)
  actual_fields=Memo.complete_code_value(actual);expected_fields=Memo.complete_code_value(expected)
  fields_equal=actual_fields==expected_fields;protocol2_equal=protocol2_actual==protocol2_expected
  default_equal=default_actual==default_expected;bound_equal=bound_actual==bound_expected
  def full(raw):return dict(**pin(raw),complete_hex=raw.hex())
  differing_top_fields=[key for key in actual_fields["fields"]
                        if actual_fields["fields"][key]!=expected_fields["fields"].get(key)]
  classification=("DEFAULT_MARSHAL_DEPENDS_ON_FUNCTION_BINDING_REFERENCES"
                  if not default_equal and bound_equal and fields_equal and protocol2_equal else
                  "DEFAULT_MARSHAL_REFERENCE_ENCODING_DIFFERS_WITH_EQUAL_COMPLETE_CODE_FIELDS"
                  if not default_equal and fields_equal and protocol2_equal else
                  "DEFAULT_ENCODING_ALREADY_EQUAL"if default_equal and fields_equal and protocol2_equal else
                  "REAL_COMPLETE_CODE_IDENTITY_DIFFERENCE")
  rows.append(dict(function=name,actual_fields=actual_fields,expected_fields=expected_fields,
                   all_recursive_fields_equal=fields_equal,differing_top_fields=differing_top_fields,
                   complete_protocol2_equal=protocol2_equal,default_marshal_equal_before_reference_function=default_equal,
                   default_marshal_equal_after_reference_function_binding=bound_equal,classification=classification,
                   default_before=dict(actual=full(default_actual),expected=full(default_expected)),
                   default_after_binding=dict(actual=full(bound_actual),expected=full(bound_expected)),
                   reference_independent_protocol2=dict(actual=full(protocol2_actual),expected=full(protocol2_expected)),
                   reference_function_has_same_code_globals_defaults_and_closure=
                   reference.__code__ is expected and reference.__globals__ is M.__dict__
                   and reference.__defaults__ is function.__defaults__ and reference.__closure__ is function.__closure__,
                   recompiled_reference_function_invoked=False,original_function_invoked_in_probe=False))
 need(all(getattr(M,name)is function for name,function in actual_functions.items()),"all original function bindings unchanged by probe")
 return dict(schema="r47.current47.complete-source-parser-code-identity-diagnostic.v1",builder=pin(builder_raw),
             rows=rows,all_recursive_fields_equal=all(r["all_recursive_fields_equal"]for r in rows),
             all_reference_independent_protocol2_equal=all(r["complete_protocol2_equal"]for r in rows),
             original_module_bindings_unchanged=True,neither_original_nor_reference_function_executed=True,
             standalone_diagnostic_not_part_of_shared_replay_proof=True,physical_gate_qualification=None,full_SOURCE_admission=None)

def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,
      "isolated original strict Python flags")
 ap=argparse.ArgumentParser();ap.add_argument("--request",required=True);ap.add_argument("--request-bytes",type=int,required=True);ap.add_argument("--request-sha256",required=True)
 args=ap.parse_args();request_raw=read(args.request,dict(bytes=args.request_bytes,sha256=args.request_sha256));q=json.loads(request_raw)
 need(q["schema"]=="r47.current47.parser-memo-diagnostic-request.v2"and q["ready"]is True
      and q["run_physical_gate"]is False and q["run_models"]is False and q["run_native"]is False
      and q["full_SOURCE_admission"]is None,"parser-only current diagnostic")
 need(q["resource"]==dict(cpu_seconds=15,timeout_seconds=30,memory_max_bytes=536870912,nice=19),"original short control budget")
 resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
 started=time.time_ns();clock=time.monotonic_ns();cpu=time.process_time_ns()
 files={name:read(row["path"],row)for name,row in q["files"].items()}
 own=read(Path(__file__).absolute(),q["controller"])
 need(pin(files["original_SOURCE"])==SOURCE and pin(files["builder"])==BUILDER
      and pin(files["physical_gate"])==PG,"complete original I/O, parser and physical-gate authorities")
 own_defs=defs(own);original_defs=defs(files["original_SOURCE"])
 for name in("need","pin","ident","enc","read","put"):need(own_defs[name]==original_defs[name],"whole original I/O helper "+name)
 for name in("memo","memo_v1","physical_gate","builder"):compile(files[name],q["files"][name]["path"],"exec",dont_inherit=True,optimize=0)
 inverse=inverse_control(files["whole_inverse"],files["memo_v1"],files["memo"])
 M=module(files["builder"],q["files"]["builder"]["path"],"_actual_original_source_builder")
 Memo=module(files["memo"],q["files"]["memo"]["path"],"_actual_parser_memo")
 need(Memo.BUILDER==BUILDER,"memo uses entire original builder")
 out=Path(q["output"]);out.mkdir(parents=True,exist_ok=False)
 code_identity=code_identity_probe(M,Memo,files["builder"])
 code_identity_pin=put(out/"COMPLETE_CODE_IDENTITY_DIAGNOSTIC.json",code_identity)
 print(json.dumps(dict(code_identity=code_identity_pin,functions=[dict(function=r["function"],classification=r["classification"],all_recursive_fields_equal=r["all_recursive_fields_equal"],complete_protocol2_equal=r["complete_protocol2_equal"])for r in code_identity["rows"]]),sort_keys=True),flush=True)
 need(code_identity["all_recursive_fields_equal"]and code_identity["all_reference_independent_protocol2_equal"],"all original recursive code fields and full protocol2 bytes identical; see complete code diagnostic")
 original=M.parse_source
 rows,population_binding=bind_population(files,q,M)
 positive=actual_population(rows,M,Memo,files["builder"])
 negatives=dict(keys_and_errors=key_and_error_controls(M,Memo,files["builder"]),
                dependencies=dependency_controls(M,Memo,files["builder"]),
                lifecycle=lifecycle_controls(M,Memo,files["builder"]))
 need(M.parse_source is original,"all diagnostics leave the original parser installed")
 Memo.scope(M,files["builder"])
 for row in rows:read(row["source"]["path"],row["source"])
 for name,row in q["files"].items():need(read(row["path"],row)==files[name],"entire fixed control input unchanged")
 need(read(Path(__file__).absolute(),q["controller"])==own and read(args.request,pin(request_raw))==request_raw,
      "whole diagnostic invocation unchanged")
 proof=put(out/"COMPLETE_PARSER_MEMO_CONTROL_PROOF.json",
           dict(schema="r47.current47.parser-memo-complete-control-proof.v2",whole_control_inverse=inverse,
                population_binding=population_binding,complete_actual_population=positive,negative_controls=negatives,
                all_actual65_inputs_read_again=True,all_control_inputs_unchanged=True,
                all_original_parser_error_records_retained=True,
                no_physical_gate_model_native_or_compiler_execution=True,full_SOURCE_admission=None,
                deterministic_proof_contains_no_resource_or_process_fields=True))
 report=dict(schema="r47.current47.parser-memo-diagnostic-report.v2",status="PASS_ORIGINAL_PARSER_MEMO_CONTROLS_ONLY",
             inputs=q["files"],controller=q["controller"],request=dict(path=args.request,**pin(request_raw)),resource=q["resource"],
             proof=proof,complete_code_identity_diagnostic=code_identity_pin,actual_sources=65,original_reference_parses=65,original_scoped_misses=65,exact_full_value_hits=130,
             aggregate_functions=4461,unit_function_instances=4489,all_eight_fields_compared=True,
             all_mutable_return_containers_fresh=True,caller_mutations_isolated=True,
             source_bytes_and_strict_unit_flag_distinct=True,original_errors_retained=True,
             failed_calls_not_cached=True,all_negative_controls_passed=True,all_dependency_mutations_rejected=True,
             original_parser_restored_on_all_paths=True,all_inputs_unchanged=True,
             original_builder_and_physical_gate_bytes_unchanged=True,physical_gate_executed=False,
             HIA_executed=False,model_executed=False,native_executed=False,HIA_compiler_executed=False,full_SOURCE_admission=None,
             actual_resource=dict(started_ns=started,elapsed_ns=time.monotonic_ns()-clock,cpu_ns=time.process_time_ns()-cpu,
                                  maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss))
 report_pin=put(out/"REPORT.json",report)
 print(json.dumps(dict(status=report["status"],report=report_pin,proof=proof),sort_keys=True),flush=True)
if __name__=="__main__":main()
