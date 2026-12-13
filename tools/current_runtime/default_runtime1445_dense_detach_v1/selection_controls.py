"""Source-only code-object and original finally-scope controls, no native model."""
import ast,types

def need(value,message):
 if not value:raise ValueError('dense detach selection source control: '+message)

def run(root,c,inputs,support,selection):
 positives=[];negative=[];compiled={}
 bridge_path=root/'origin/f64_bridge.py'
 bridge_raw=support.pinned(inputs,bridge_path,c['local_inputs']['origin/f64_bridge.py'])
 definition_nodes=[node for node in ast.parse(bridge_raw).body if isinstance(node,ast.FunctionDef)and node.name=='definition']
 need(len(definition_nodes)==1,'one actual original F64 text extractor')
 original_namespace={'ast':ast,'require':need}
 exec(compile(ast.Module(body=definition_nodes,type_ignores=[]),str(bridge_path),'exec',
              dont_inherit=True,optimize=0),original_namespace)
 original_definition=original_namespace['definition']
 for kind in('half','f64'):
  family=c['families'][kind]
  before=support.pinned(inputs,root/('origin/derived737_run.py'if kind=='half'else'origin/derived719_run.py'),
                        c['local_inputs']['origin/derived737_run.py'if kind=='half'else'origin/derived719_run.py'])
  after=support.pinned(inputs,root/(kind+'_selected_run.py'),c['local_inputs'][kind+'_selected_run.py'])
  namespace={'Driver':object(),'run_child':object(),'Reference':object()}
  original_code=original_definition(before,'main')if kind=='f64'else selection.function_node(before,'main')
  if kind=='f64':need(original_code==selection.definition(before,'main'),'new F64 extraction equals the actual complete original helper output')
  exec(compile(original_code,family['original_main']['path']+'::current-identity-main','exec',
               dont_inherit=True,optimize=0),namespace)
  original=namespace['main'];selected=selection.compile_main(original,before,after,str(root/(kind+'_selected_run.py')),kind=kind)
  expected_line=1 if kind=='f64'else selection.function_node(before,'main').body[0].lineno
  need(original.__code__.co_firstlineno==selected.__code__.co_firstlineno==expected_line,
       'actual F64 extracted-text line1 and actual Half whole-AST line retained separately')
  need(selected.__code__ is not original.__code__ and all(selected.__globals__[name]is namespace[name]
       for name in('Driver','run_child','Reference')),'only the whole main code changes, all original engine objects stay')
  compiled[kind]=(original,selected,before,after)
  positives.append(dict(label=kind+'-complete-main-code-object',before_sha256=support.sha(before),
                        after_sha256=support.sha(after),original_engines_identical=True,
                        actual_original_firstlineno=expected_line,original_main_body_executed=False,
                        code_fields=list(selection.CODE_FIELDS),recursive_code_constants=True,
                        line_and_position_tables_equal=True,encoding_version=2,both_code_roundtrips_equal=True,
                        original_code_encoding_sha256=support.sha(selection.marshal.dumps(original.__code__,2))))
  wrong=before.replace(b"'--prepare-only'",b"'--wrong-prepare-only'",1)
  need(wrong!=before,'real complete-main negative mutation')
  try:selection.compile_main(original,wrong,after,'wrong-parent',kind=kind)
  except ValueError as error:negative.append(dict(label=kind+'-wrong-entire-main',message=str(error),refusal_type=type(error).__name__))
  else:raise ValueError('incorrect original main code accepted')
 # The original Half wrapper's code is compiled from its complete frozen parent.
 path=root/'origin/current_runtime_half_div_successor.py'
 raw=support.pinned(inputs,path,c['local_inputs'][str(path.relative_to(root))])
 nodes=[n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)and n.name=='adapter_type']
 need(len(nodes)==1,'one original complete adapter factory')
 namespace={'require':need}
 exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec',dont_inherit=True,optimize=0),namespace)
 original,selected,before,after=compiled['half']
 class Base:
  def current_main(self):return original
 adapter=namespace['adapter_type'](Base,None,None,None,None,None,None,None,None,None)
 instance=adapter();entry=lambda driver:driver
 controls=types.SimpleNamespace(entry_controls=entry)
 instance.old={'controls':controls};instance.half_div_successor=types.SimpleNamespace(wrap_entry=lambda f:f)
 execute=instance.current_main();actual_selected=selection.select(execute,'half',before,after,'actual-selected-main')
 need(actual_selected.__code__ is execute.__code__,'whole original Half execute and finally code object')
 def controlled(call):
  cells=tuple(selection.cell(call)if name=='main'else cell
              for name,cell in zip(actual_selected.__code__.co_freevars,actual_selected.__closure__))
  return types.FunctionType(actual_selected.__code__,actual_selected.__globals__,actual_selected.__name__,
                            actual_selected.__defaults__,cells)
 marker=object()
 def returns():
  need(controls.entry_controls is not entry,'original wrapper really entered its temporary controls scope')
  return marker
 need(controlled(returns)()is marker and controls.entry_controls is entry,'actual unchanged normal finally restored')
 class DeliberateFailure(Exception):pass
 def raises():
  need(controls.entry_controls is not entry,'exception path entered original scope')
  raise DeliberateFailure('source-only inner sentinel')
 try:controlled(raises)()
 except DeliberateFailure:need(controls.entry_controls is entry,'actual unchanged exceptional finally restored')
 else:raise ValueError('original exception propagation lost')
 positives.extend([dict(label='original-Half-normal-finally',restored=True),
                   dict(label='original-Half-exception-finally',restored=True)])
 controls.entry_controls=lambda driver:None
 try:controlled(returns)()
 except ValueError as error:negative.append(dict(label='original-controls-already-changed',message=str(error),refusal_type=type(error).__name__))
 else:raise ValueError('original pristine-controls guard bypassed')
 finally:controls.entry_controls=entry
 need(len(positives)==4 and len(negative)==3,'exact selection source-only control census')
 return dict(status='PASS_SOURCE_CODE_AND_FINALLY_ONLY',positive_controls=positives,negative_controls=negative,
             native_executed=False,Torch_executed=False,original_entry_body_executed=False)
