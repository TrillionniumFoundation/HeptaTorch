"""Per-invocation memo of the unchanged original source parser, never of a gate.
Only exact immutable bytes and an actual bool unit flag are cacheable.
Every returned mutable container is fresh; no earlier-run result can be seeded.
"""
import ast,builtins,copy,dis,hashlib,marshal,re,types
BUILDER={"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"}
FIELDS=("definitions","imports","signatures","exports","calls","functions","blocks","instructions")
FUNCTIONS=("parse_source","signature","require")
CONSTANTS=("LIMITS","NAME","HEADER","CALL")
def need(value,message):
 if not value:raise AssertionError(message)
def pin(raw):
 need(type(raw)is bytes,"entire immutable source bytes")
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def global_names(code):
 names={i.argval for i in dis.get_instructions(code)if i.opname=="LOAD_GLOBAL"}
 for value in code.co_consts:
  if type(value)is types.CodeType:names.update(global_names(value))
 return names
def regions(raw):
 tree=ast.parse(raw);lines=raw.splitlines(keepends=True);result={}
 for node in tree.body:
  if isinstance(node,ast.FunctionDef)and node.name in FUNCTIONS:
   need(node.name not in result,"unique entire original parser function")
   result[node.name]=b"".join(lines[node.lineno-1:node.end_lineno])
 need(set(result)==set(FUNCTIONS),"all three entire original parser functions")
 return tree,result
def signature_value(value):
 return(type(value)is tuple and len(value)==3
        and all(type(part)is tuple and all(type(x)is bytes for x in part)for part in value))
def freeze_result(value):
 need(type(value)is dict and tuple(value)==FIELDS,"all eight original parsed fields in original order")
 definitions,imports,signatures,exports,calls=(value[k]for k in FIELDS[:5])
 need(all(type(x)is dict for x in(definitions,imports,signatures,calls))and type(exports)is list,
      "all original parsed mutable container kinds")
 need(all(type(k)is str and type(v)is bytes for k,v in definitions.items()),"all complete immutable function bodies")
 need(all(type(k)is str and signature_value(v)for table in(imports,signatures)for k,v in table.items()),
      "all complete immutable imported and declared signatures")
 need(all(type(x)is str for x in exports),"ordered complete export names")
 need(all(type(k)is str and type(v)is set and all(type(x)is str for x in v)for k,v in calls.items()),
      "every complete call set")
 need(set(calls)==set(definitions)and all(type(value[k])is int for k in FIELDS[5:]),"all original function and count fields")
 return(tuple(definitions.items()),tuple(imports.items()),tuple(signatures.items()),tuple(exports),
        tuple((k,frozenset(v))for k,v in calls.items()),value["functions"],value["blocks"],value["instructions"])
def thaw_result(frozen):
 need(type(frozen)is tuple and len(frozen)==8,"entire immutable parsed template")
 value=dict(definitions=dict(frozen[0]),imports=dict(frozen[1]),signatures=dict(frozen[2]),
            exports=list(frozen[3]),calls={k:set(v)for k,v in frozen[4]},
            functions=frozen[5],blocks=frozen[6],instructions=frozen[7])
 need(freeze_result(value)==frozen,"every field of the fresh result equals the actual original parsed template")
 return value
def complete_code_value(value):
 """Retain every public code field and every recursively nested constant."""
 if type(value)is types.CodeType:
  fields={}
  for name in sorted(n for n in dir(value)if n.startswith("co_")):
   item=getattr(value,name)
   if callable(item):
    need(name in("co_lines","co_positions","co_branches"),"known complete code-derived iterator "+name)
    fields[name]=complete_code_value(tuple(item()))
   else:fields[name]=complete_code_value(item)
  return dict(kind="code",fields=fields)
 if value is None:return dict(kind="none")
 if value is Ellipsis:return dict(kind="ellipsis")
 if type(value)is bool:return dict(kind="bool",value=value)
 if type(value)is int:return dict(kind="int",value=value)
 if type(value)is float:return dict(kind="float",value=value.hex())
 if type(value)is complex:return dict(kind="complex",real=value.real.hex(),imag=value.imag.hex())
 if type(value)is str:return dict(kind="str",value=value)
 if type(value)is bytes:return dict(kind="bytes",complete_hex=value.hex())
 if type(value)is tuple:return dict(kind="tuple",items=[complete_code_value(v)for v in value])
 if type(value)is frozenset:
  items=[complete_code_value(v)for v in value]
  return dict(kind="frozenset",items=sorted(items,key=repr))
 raise AssertionError("unsupported complete original code field: "+type(value).__name__)
def error_record(error):
 return dict(type=type(error).__name__,qualified_type=type(error).__module__+"."+type(error).__qualname__,message=str(error))
class ParseSourceMemo:
 def __init__(self,builder,builder_raw):
  need(pin(builder_raw)==BUILDER,"entire unchanged original builder")
  self.builder=builder;self._entered=False;self._closed=False;self._restored=False
  self._events=[];self._cache={};self._origins=[];self._dependency_failures=[]
  self._original_calls=0;self._original_successes=0;self._original_failures=0;self._cache_hits=0
  self._body_error=None;self._exit_guard_error=None;self._entries_at_close=0
  self._original=getattr(builder,"parse_source",None)
  need(type(self._original)is types.FunctionType,"actual original Python parser function")
  tree,source_regions=regions(builder_raw)
  compiled=compile(builder_raw,self._original.__code__.co_filename,"exec",dont_inherit=True,optimize=0)
  expected_codes={c.co_name:c for c in compiled.co_consts if type(c)is types.CodeType and c.co_name in FUNCTIONS}
  need(set(expected_codes)==set(FUNCTIONS),"whole original function code objects")
  self._functions={};dependencies=set()
  for name in FUNCTIONS:
   function=getattr(builder,name,None)
   need(type(function)is types.FunctionType and function.__globals__ is builder.__dict__
        and function.__closure__ is None and function.__kwdefaults__ is None
        and((type(function.__defaults__)is tuple and len(function.__defaults__)==1 and function.__defaults__[0]is False)if name=="parse_source"else function.__defaults__ is None),
        "whole original callable binding "+name)
   need(complete_code_value(function.__code__)==complete_code_value(expected_codes[name]),
        "all recursive original code fields, filenames, flags and positions equal full source compilation "+name)
   need(marshal.dumps(function.__code__,2)==marshal.dumps(expected_codes[name],2),
        "all original code bytes equal reference-independent protocol2 full source compilation "+name)
   self._functions[name]=(function,function.__code__,function.__defaults__)
   dependencies.update(global_names(expected_codes[name]))
  assignments=[]
  for node in tree.body:
   if isinstance(node,ast.Assign)and any(isinstance(t,ast.Name)and t.id in CONSTANTS for t in node.targets):
    need(len(node.targets)==1 and isinstance(node.targets[0],ast.Name),"one original global assignment")
    assignments.append(copy.deepcopy(node))
  need(len(assignments)==len(CONSTANTS),"all complete original parser constants")
  expected=dict(__builtins__=builtins.__dict__,re=re)
  exec(compile(ast.fix_missing_locations(ast.Module(body=assignments,type_ignores=[])),
               "<fixed-original-parser-constants>","exec"),expected)
  self._limits=dict(expected["LIMITS"]);self._name=expected["NAME"]
  self._patterns={}
  for name in("HEADER","CALL"):
   actual=getattr(builder,name);want=expected[name]
   need(type(actual)is type(want)and actual.pattern==want.pattern and actual.flags==want.flags,
        "entire fixed compiled regex "+name)
   self._patterns[name]=actual
  need(type(builder.LIMITS)is dict and builder.LIMITS==self._limits and len(self._limits)==14
       and type(builder.NAME)is bytes and builder.NAME==self._name and builder.re is re,
       "all original fourteen limits, lexical name and regex module")
  owned=set(FUNCTIONS)|set(CONSTANTS)|{"re"}
  self._builtin_names=tuple(sorted(dependencies-owned))
  self._builtins={name:getattr(builtins,name)for name in self._builtin_names}
  need(re.M is re.MULTILINE and int(re.M)==8,"original multiline regex flag")
  self._regex_multiline=re.M
  self._regex_functions={name:(getattr(re,name),getattr(re,name).__code__,getattr(re,name).__defaults__)
                         for name in("match","fullmatch","findall","_compile")}
  self._wrapper=self._call
  self._source_description=dict(builder=BUILDER,whole_functions={name:pin(source_regions[name])for name in FUNCTIONS},
   frozen_constants=dict(LIMITS=dict(self._limits),NAME=dict(pin(self._name),complete_bytes_hex=self._name.hex()),
    HEADER=dict(pattern=dict(pin(expected["HEADER"].pattern),complete_bytes_hex=expected["HEADER"].pattern.hex()),flags=expected["HEADER"].flags),
    CALL=dict(pattern=dict(pin(expected["CALL"].pattern),complete_bytes_hex=expected["CALL"].pattern.hex()),flags=expected["CALL"].flags)),
   builtin_names=list(self._builtin_names),regex_callable_names=sorted(self._regex_functions),
   regex_flags=dict(M=8),
   complete_original_code_matches_this_runtime_compilation=True,
   all_recursive_code_fields_and_positions_equal=True,reference_independent_serialization_protocol=2)
  self._guard(False)
 def _ensure(self,value,message):
  if not value:
   self._dependency_failures.append(message);raise AssertionError(message)
 def _resolve_builtin(self,name):
  if name in self.builder.__dict__:return self.builder.__dict__[name]
  table=self.builder.__dict__.get("__builtins__")
  if type(table)is dict:return table.get(name)
  return getattr(table,name,None)
 def _guard(self,active):
  M=self.builder
  self._ensure(M.parse_source is(self._wrapper if active else self._original),"exact scoped parser function binding")
  for name,(function,code,defaults)in self._functions.items():
   self._ensure((name=="parse_source"or getattr(M,name,None)is function)
     and function.__code__ is code and function.__globals__ is M.__dict__
     and function.__defaults__ is defaults and function.__kwdefaults__ is None and function.__closure__ is None,
     "unchanged entire original callable dependency "+name)
  self._ensure(type(M.LIMITS)is dict and M.LIMITS==self._limits and type(M.NAME)is bytes and M.NAME==self._name,
               "unchanged complete original limits and name grammar")
  self._ensure(M.re is re,"unchanged original regex module")
  self._ensure(re.M is self._regex_multiline and re.MULTILINE is self._regex_multiline and int(re.M)==8,
               "unchanged original multiline regex flag")
  for name,pattern in self._patterns.items():
   self._ensure(getattr(M,name,None)is pattern,"unchanged fixed regex object "+name)
  for name,(function,code,defaults)in self._regex_functions.items():
   self._ensure(getattr(re,name,None)is function and function.__code__ is code and function.__defaults__==defaults,
                "unchanged original regex callable "+name)
  for name,value in self._builtins.items():
   self._ensure(self._resolve_builtin(name)is value,"unchanged original builtin dependency "+name)
 def __enter__(self):
  need(not self._entered and not self._closed and not self._cache,"one fresh empty parser-memo scope")
  self._guard(False);self.builder.parse_source=self._wrapper;self._entered=True
  try:self._guard(True)
  except BaseException as error:
   self._exit_guard_error=error_record(error)
   self.builder.parse_source=self._original;self._restored=self.builder.parse_source is self._original
   self._entries_at_close=len(self._cache);self._cache.clear();self._closed=True
   raise
  return self
 def _call(self,raw,unit=False):
  need(self._entered and not self._closed,"logical parser call inside the active physical-gate scope")
  self._guard(True)
  cacheable=type(raw)is bytes and type(unit)is bool
  row=dict(index=len(self._events),input=pin(raw)if type(raw)is bytes else None,
           input_type=type(raw).__module__+"."+type(raw).__qualname__,
           unit=unit if type(unit)is bool else None,unit_type=type(unit).__module__+"."+type(unit).__qualname__,
           cacheable=cacheable)
  self._events.append(row)
  key=(raw,unit)if cacheable else None
  if cacheable and key in self._cache:
   origin,frozen=self._cache[key]
   value=thaw_result(frozen);self._guard(True);self._cache_hits+=1
   row.update(status="EXACT_BYTES_AND_BOOL_MEMO_HIT",original_call_index=origin,
              all_eight_fields_equal_actual_original_output=True,all_mutable_return_containers_fresh=True,
              parsed_counts=dict(functions=value["functions"],blocks=value["blocks"],instructions=value["instructions"]))
   return value
  self._original_calls+=1
  try:value=self._original(raw,unit)
  except BaseException as error:
   self._original_failures+=1;row.update(status="ORIGINAL_PARSER_REJECTED_NOT_CACHED",error=error_record(error))
   self._guard(True);raise
  self._original_successes+=1;self._guard(True)
  if not cacheable:
   row.update(status="UNCACHEABLE_ORIGINAL_RESULT",original_call_index=row["index"],returned_unchanged=True)
   return value
  frozen=freeze_result(value);fresh=thaw_result(frozen)
  need(fresh==value and tuple(fresh)==tuple(value),"whole original eight-field value and order preserved")
  need(all(fresh[k]is not value[k]for k in FIELDS[:5])
       and all(fresh["calls"][k]is not value["calls"][k]for k in fresh["calls"]),
       "every mutable output container independently fresh")
  self._cache[key]=(row["index"],frozen)
  row.update(status="ACTUAL_ORIGINAL_PARSER_MISS",original_call_index=row["index"],
             all_eight_fields_equal_actual_original_output=True,all_mutable_return_containers_fresh=True,
             parsed_counts=dict(functions=fresh["functions"],blocks=fresh["blocks"],instructions=fresh["instructions"]))
  self._origins.append(dict(index=row["index"],input=row["input"],unit=unit,
                           original_complete_parser_executed=True,all_eight_fields_frozen_losslessly=True))
  return fresh
 def __exit__(self,kind,error,traceback):
  self._body_error=error_record(error)if error is not None else None
  issue=None
  try:self._guard(True)
  except BaseException as problem:issue=problem
  finally:
   self.builder.parse_source=self._original;self._restored=self.builder.parse_source is self._original
   self._entries_at_close=len(self._cache);self._cache.clear();self._closed=True
  try:self._guard(False)
  except BaseException as problem:
   if issue is None:issue=problem
  self._exit_guard_error=error_record(issue)if issue is not None else None
  if issue is not None and error is None:raise issue
  return False
 def report(self):
  need(self._entered and self._closed and self._restored and not self._cache,
       "scope closed, original parser restored and all templates released")
  success=self._body_error is None and not self._dependency_failures and self._exit_guard_error is None
  return dict(schema="r47.current47.exact-scoped-original-parser-memo.v1",
   status="PASS_SCOPED_PARSER_VALUE_MECHANICS_ONLY"if success else"FAIL_SCOPED_PARSER_VALUE_MECHANICS",
   source=copy.deepcopy(self._source_description),logical_calls=len(self._events),original_parser_calls=self._original_calls,
   original_parser_successes=self._original_successes,original_parser_failures=self._original_failures,
   exact_memo_hits=self._cache_hits,successful_unique_templates=self._entries_at_close,
   original_miss_origins=copy.deepcopy(self._origins),ordered_logical_calls=copy.deepcopy(self._events),
   full_bytes_and_strict_bool_keys=True,hash_only_lookup=False,cache_seeded_from_prior_run=False,
   every_logical_argument_is_complete_cacheable_bytes_and_bool=all(r["cacheable"]for r in self._events),
   failed_original_calls_never_cached=True,all_cacheable_returns_fresh_mutable_containers=True,
   all_eight_return_fields_retained=True,all_complete_dependencies_unchanged=not self._dependency_failures,
   dependency_failures=list(self._dependency_failures),body_error=self._body_error,exit_guard_error=self._exit_guard_error,
   original_parser_restored_in_finally=True,all_scoped_templates_released=True,
   original_builder_source_unchanged=True,original_gate_callables_replaced=False,
   gate_result_reused=False,model_result_reused=False,physical_gate_qualification=None,full_SOURCE_admission=None,
   report_contains_resource_or_process_identity=False)
def scope(builder,builder_raw):
 return ParseSourceMemo(builder,builder_raw)
