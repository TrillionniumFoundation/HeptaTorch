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
 caches="_LEXICAL_PREFIXES=((\"jump \",\"jump\",r\"jump (\\w+)\\((.*)\\)\"),(\"branch \",\"branch\",r\"branch (\\w+) (\\w+)\\(([^)]*)\\) (\\w+)\\(([^)]*)\\)\"),(\"ret(\",\"ret\",r\"ret\\((.*)\\)\"),(\"_ = buffer.\",\"buffer\",r\"_ = buffer\\.(store|fill_range)\\(([^)]*)\\)\"))\n_LEXICAL_MULTI=r\"(\\w+:\\w+(?:,\\w+:\\w+)+) = call\\(([^)]*)\\) (.*)\"\n_LEXICAL_INSTRUCTION=r\"(\\w+):(\\w+) = ([\\w.]+)\\(([^)]*)\\)(?: (.*))?\"\n_lexical_line_memo={}\n_lexical_line_hits=0\n_lexical_line_misses=0\n_lexical_line_fallback=0\n_lexical_search=lru_cache(maxsize=1024)(re.search)\n_lexical_sub=lru_cache(maxsize=256)(re.sub)\ndef _lexical_original_decode(line):\n for prefix,kind,pattern in _LEXICAL_PREFIXES:\n  if line.startswith(prefix):return(kind,re.fullmatch(pattern,line),None)\n multi=re.fullmatch(_LEXICAL_MULTI,line)\n if multi:return(\"multi\",multi,None)\n match=re.fullmatch(_LEXICAL_INSTRUCTION,line)\n return(\"instruction\",match,None if match is None else match.groups())\ndef _lexical_signature(value):\n kind,match,groups=value\n return dict(kind=kind,match=None if match is None else dict(group0=match.group(0),groups=match.groups(),span=match.span(),regs=match.regs),instruction_groups=groups)\ndef _lexical_instruction(line):\n global _lexical_line_hits,_lexical_line_misses,_lexical_line_fallback\n if type(line)is str and len(line)<=65536:\n  try:value=_lexical_line_memo[line]\n  except KeyError:pass\n  else:_lexical_line_hits+=1;return value\n  value=_lexical_original_decode(line)\n  if len(_lexical_line_memo)<32768:_lexical_line_memo[line]=value;_lexical_line_misses+=1;return value\n _lexical_line_fallback+=1\n return _lexical_original_decode(line)\n"
 change("class VM:\n",caches+"class VM:\n")
 line_edits=json.loads("[{\"before\":\"   for line in lines:\\n\",\"after\":\"   for line in lines:\\n    _lexical_kind,_lexical_match,_lexical_groups=_lexical_instruction(line)\\n\"},{\"before\":\"    if line.startswith(\\\"jump \\\"):\\n\",\"after\":\"    if _lexical_kind==\\\"jump\\\":\\n\"},{\"before\":\"    if line.startswith(\\\"branch \\\"):\\n\",\"after\":\"    if _lexical_kind==\\\"branch\\\":\\n\"},{\"before\":\"    if line.startswith(\\\"ret(\\\"):\\n\",\"after\":\"    if _lexical_kind==\\\"ret\\\":\\n\"},{\"before\":\"    if line.startswith(\\\"_ = buffer.\\\"):\\n\",\"after\":\"    if _lexical_kind==\\\"buffer\\\":\\n\"},{\"before\":\"     m=re.fullmatch(r\\\"jump (\\\\w+)\\\\((.*)\\\\)\\\",line);need(m is not None,\\\"jump syntax\\\")\\n\",\"after\":\"     m=_lexical_match;need(m is not None,\\\"jump syntax\\\")\\n\"},{\"before\":\"     m=re.fullmatch(r\\\"branch (\\\\w+) (\\\\w+)\\\\(([^)]*)\\\\) (\\\\w+)\\\\(([^)]*)\\\\)\\\",line);need(m is not None,\\\"branch syntax\\\")\\n\",\"after\":\"     m=_lexical_match;need(m is not None,\\\"branch syntax\\\")\\n\"},{\"before\":\"     m=re.fullmatch(r\\\"ret\\\\((.*)\\\\)\\\",line);need(m is not None,\\\"ret syntax\\\");v=take(m[1]);decl=re.search(r\\\" -> \\\\(([^)]*)\\\\)\\\",self.functions[name])[1].split(\\\",\\\");need(len(v)==len(decl),\\\"exact declared return arity\\\");return v[0] if len(v)==1 else tuple(v)\\n\",\"after\":\"     m=_lexical_match;need(m is not None,\\\"ret syntax\\\");v=take(m[1]);decl=re.search(r\\\" -> \\\\(([^)]*)\\\\)\\\",self.functions[name])[1].split(\\\",\\\");need(len(v)==len(decl),\\\"exact declared return arity\\\");return v[0] if len(v)==1 else tuple(v)\\n\"},{\"before\":\"     em=re.fullmatch(r\\\"_ = buffer\\\\.(store|fill_range)\\\\(([^)]*)\\\\)\\\",line);need(em is not None,\\\"modeled exact byte write\\\")\\n\",\"after\":\"     em=_lexical_match;need(em is not None,\\\"modeled exact byte write\\\")\\n\"},{\"before\":\"    multi=re.fullmatch(r\\\"(\\\\w+:\\\\w+(?:,\\\\w+:\\\\w+)+) = call\\\\(([^)]*)\\\\) (.*)\\\",line)\\n\",\"after\":\"    multi=_lexical_match if _lexical_kind==\\\"multi\\\" else None\\n\"},{\"before\":\"    m=re.fullmatch(r\\\"(\\\\w+):(\\\\w+) = ([\\\\w.]+)\\\\(([^)]*)\\\\)(?: (.*))?\\\",line);need(m is not None,\\\"instruction syntax \\\"+line)\\n\",\"after\":\"    m=_lexical_match;need(m is not None,\\\"instruction syntax \\\"+line)\\n\"},{\"before\":\"    dest,typ,op,aa,attr=m.groups();a=take(aa);q=json.loads(attr) if attr else {}\\n\",\"after\":\"    dest,typ,op,aa,attr=_lexical_groups;a=take(aa);q=json.loads(attr) if attr else {}\\n\"}]")
 for e in line_edits:change(e["before"],e["after"])
 remaining=[line for line in source.splitlines(keepends=True)if "re.search("in line or "re.sub("in line]
 need(len(remaining)==2 and sum(x.count("re.search(")for x in remaining)==1 and sum(x.count("re.sub(")for x in remaining)==1,"only original return declaration and canonical read-name lexical sites")
 for line in remaining:change(line,line.replace("re.search(","_lexical_search(").replace("re.sub(","_lexical_sub("))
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
  cache_limits=dict(reached_lines=32768,search=1024,sub=256,pin_entries=3),complete_immutable_definition_domain=definition_sources,
  cached_values="Immutable reached-line classification, original regex Match objects/capture tuples, return/read-name strings, and three exact complete primitive definition pins only. Each reached line is fully re-parsed before normal Python return/exception restoration. JSON attributes and all dynamic operands are still evaluated at their original points. No Owner bytes/state/results/errors are cached.",
  HIA_functions_abstracted_or_replaced=[],state_and_result_memoization=False,
  original_HIA_steps_calls_reads_writes_depth_checks_unchanged=True,comparisons=[])
 def set_mode(fast):
  need(type(fast)is bool,"explicit lexical mode")
  C.VM.call=F.VM.call if fast else original_call
 def statistics():
  def row(f):
   x=f.cache_info();return dict(hits=x.hits,misses=x.misses,maxsize=x.maxsize,current_entries=x.currsize)
  return dict(reached_lines=dict(hits=F._lexical_line_hits,misses=F._lexical_line_misses,fallback=F._lexical_line_fallback,maxsize=32768,current_entries=len(F._lexical_line_memo)),search=row(F._lexical_search),sub=row(F._lexical_sub),definition_pins=dict(entries=len(F._lexical_definition_pins),fixed_names=sorted(definition_sources)))
 def restore():
  C.VM.call=original_call
  reached=[]
  for line,value in F._lexical_line_memo.items():
   fresh=F._lexical_original_decode(line)
   need(F._lexical_signature(value)==F._lexical_signature(fresh),"every complete reached line matches the original parser")
   reached.append(dict(whole_line_utf8=line,exact_original_parse=F._lexical_signature(fresh)))
  proof["reached_line_classification"]=dict(complete_original_reparse=True,entries=reached,statistics=statistics())
  need(C.VM.call is original_call and dict(C.VM.__dict__)==original_vm,"restore complete original VM class namespace")
  need(dict(C.__dict__)==original_module and C.PRIMITIVES==original_primitives,"restore complete original interpreter module namespace")
  need(ctx["vm_derived"]==proof["before"]["whole_utf8"]and all(ctx[key]==original_functions[key]for key in("old","new")),"all original complete source definitions unchanged")
  proof["restoration"]=dict(status="PASS_ORIGINAL_INTERPRETER_RESTORED",original_call_identity_restored=True,complete_class_and_module_namespaces_equal=True,all_original_source_definitions_unchanged=True,scope="Normal Python return/exception finally. No restoration qualification is claimed after external process termination.")
 globals()["_ACTIVE_LEXICAL_RESTORE"]=restore
 proof["execution_boundary"]="C.VM.call is explicitly rebound to F.VM.call for cached evaluation. The complete original method and source stay retained and are restored by finally."
 set_mode(True)
 return dict(set_mode=set_mode,statistics=statistics,proof=proof)
