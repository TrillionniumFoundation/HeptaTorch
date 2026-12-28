def install_lexical_cache(ctx):
 """Memoize only the original interpreter's pure lexical functions.
 HIA evaluation, state access, instruction validation, calls, and steps are unchanged.
 """
 import functools
 source=ctx["vm_derived"];C=ctx["C"];original_call=C.VM.call
 original_module=dict(C.__dict__);original_vm=dict(C.VM.__dict__);original_primitives=copy.deepcopy(C.PRIMITIVES)
 original_functions={key:dict(ctx[key])for key in("old","new")}
 need(globals().get("_ACTIVE_LEXICAL_RESTORE")is None,"one isolated lexical rebinding")
 need(pin(source.encode())==ctx["interpreter_extension"]["derived"],"complete original interpreter before lexical cache")
 edits=[]
 def change(before,after):
  nonlocal source
  need(source.count(before)==1,"one exact lexical control span")
  edits.append(dict(before=before,after=after));source=source.replace(before,after,1)
 change("import copy,hashlib,json,re\n","import copy,hashlib,json,re\nfrom functools import lru_cache\n")
 original_pin='def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())\n'
 cached_pin='''_lexical_definition_pins={}
def pin(b):
 if type(b)is bytes and b in _lexical_definition_pins:
  length,digest=_lexical_definition_pins[b]
  return dict(bytes=length,sha256=digest)
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
'''
 change(original_pin,cached_pin)
 caches='''_lexical_fullmatch=lru_cache(maxsize=32768)(re.fullmatch)
_lexical_search=lru_cache(maxsize=1024)(re.search)
_lexical_sub=lru_cache(maxsize=256)(re.sub)
'''
 change("class VM:\n",caches+"class VM:\n")
 lines=[line for line in source.splitlines(keepends=True)if any(word in line for word in("re.fullmatch(","re.search(","re.sub("))]
 need(len(lines)==7 and sum(x.count("re.fullmatch(")for x in lines)==6 and sum(x.count("re.search(")for x in lines)==1 and sum(x.count("re.sub(")for x in lines)==1,"exact original seven lexer sites")
 for line in lines:
  changed=line.replace("re.fullmatch(","_lexical_fullmatch(").replace("re.search(","_lexical_search(").replace("re.sub(","_lexical_sub(")
  change(line,changed)
 back=source
 for e in reversed(edits):
  need(back.count(e["after"])==1,"unique whole lexical inverse")
  back=back.replace(e["after"],e["before"],1)
 need(back==ctx["vm_derived"],"complete interpreter lexical cache inverse")
 F=types.ModuleType("_highcomplex_original_lexer_cache")
 exec(compile(source,"SOURCE_MODEL.lexical-cache.py","exec"),F.__dict__)
 need(F.PRIMITIVES==C.PRIMITIVES and F.MASK==C.MASK and F.DBASE==C.DBASE,"unchanged primitive constants")
 definition_pins={};definition_sources={}
 for name,expected in C.PRIMITIVES.items():
  body=ctx["old"][name].encode()
  need(pin(body)==expected,"whole immutable primitive definition "+name)
  definition_pins[body]=(len(body),expected["sha256"]);definition_sources[name]=dict(whole_utf8=body.decode(),**expected)
 need(len(definition_pins)==3,"exact original three primitive definitions")
 F._lexical_definition_pins=types.MappingProxyType(definition_pins)
 functions=("cast_unsigned","split")
 for name in functions:
  need(getattr(F,name).__code__.co_code==getattr(C,name).__code__.co_code,"unchanged scalar helper code "+name)
 for name in("parse","physical","address","get","word","byte","node_pointer","__init__"):
  need(getattr(F.VM,name).__code__.co_code==getattr(C.VM,name).__code__.co_code,"all non-evaluator methods unchanged "+name)
 proof=dict(schema="r47.highcomplex196.exact-interpreter-lexical-cache.v1",
  before=dict(whole_utf8=ctx["vm_derived"],**pin(ctx["vm_derived"].encode())),
  after=dict(whole_utf8=source,**pin(source.encode())),exact_edits=edits,whole_inverse=True,
  cache_limits=dict(fullmatch=32768,search=1024,sub=256,pin_entries=3),complete_immutable_definition_domain=definition_sources,
  cached_values="Immutable regex Match objects/strings and three exact complete primitive definition pins only. Pin returns a new dictionary each call. No Owner bytes/state/results/errors are cached.",
  HIA_functions_abstracted_or_replaced=[],state_and_result_memoization=False,
  original_HIA_steps_calls_reads_writes_depth_checks_unchanged=True,comparisons=[])
 def set_mode(fast):
  need(type(fast)is bool,"explicit lexical mode")
  C.VM.call=F.VM.call if fast else original_call
 def statistics():
  def row(f):
   x=f.cache_info();return dict(hits=x.hits,misses=x.misses,maxsize=x.maxsize,current_entries=x.currsize)
  return dict(fullmatch=row(F._lexical_fullmatch),search=row(F._lexical_search),sub=row(F._lexical_sub),definition_pins=dict(entries=len(F._lexical_definition_pins),fixed_names=sorted(definition_sources)))
 def restore():
  C.VM.call=original_call
  need(C.VM.call is original_call and dict(C.VM.__dict__)==original_vm,"restore complete original VM class namespace")
  need(dict(C.__dict__)==original_module and C.PRIMITIVES==original_primitives,"restore complete original interpreter module namespace")
  need(ctx["vm_derived"]==proof["before"]["whole_utf8"]and all(ctx[key]==original_functions[key]for key in("old","new")),"all original complete source definitions unchanged")
  proof["restoration"]=dict(status="PASS_ORIGINAL_INTERPRETER_RESTORED",original_call_identity_restored=True,complete_class_and_module_namespaces_equal=True,all_original_source_definitions_unchanged=True,scope="Normal Python return/exception finally. No restoration qualification is claimed after external process termination.")
 globals()["_ACTIVE_LEXICAL_RESTORE"]=restore
 proof["execution_boundary"]="C.VM.call is explicitly rebound to F.VM.call for cached evaluation. The complete original method and source stay retained and are restored by finally."
 set_mode(True)
 return dict(set_mode=set_mode,statistics=statistics,proof=proof)
