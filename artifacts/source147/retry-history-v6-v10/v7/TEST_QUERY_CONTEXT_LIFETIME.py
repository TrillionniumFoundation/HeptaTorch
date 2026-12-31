"""Exercise real fork isolation and unchanged AliasIO context guards, not SOURCE."""
import ast,gc,hashlib,json,os,pathlib,types,weakref
ROOT=pathlib.Path(__file__).resolve().parent
STAGE=ROOT.parent/'derived-values/stage'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 raw=(STAGE/'AI_SOURCE_IO.py').read_bytes();m=types.ModuleType('_unchanged_alias_io_context_test');exec(compile(raw,str(STAGE/'AI_SOURCE_IO.py'),'exec'),m.__dict__)
 settings=json.loads((STAGE/'IO_BINDINGS.json').read_bytes());io=object.__new__(m.AliasIO);io.settings=settings;io.ci147_query_context=None
 endpoint=settings['current_endpoint'];checks=[]
 def context():return dict(ci_previous_unified_context={},ci_source_endpoint=dict(endpoint=endpoint),ci_semantic_bridge_raw=b'fixture; no SOURCE qualification')
 def reject(name,c):
  try:io.bind_current_query_context(c)
  except AssertionError:checks.append(dict(name=name,pass_=True))
  else:raise AssertionError('accepted '+name)
 reject('missing_complete_context_roles',{})
 c=context();c['ci_source_endpoint']=dict(endpoint={});reject('different_source_endpoint',c)
 original=context();rd,wr=os.pipe();pid=os.fork()
 if pid==0:
  os.close(rd)
  try:io.bind_current_query_context(original);os.write(wr,b'child-context-bound'if io.ci147_query_context is original else b'FAIL');os._exit(0)
  except BaseException:os._exit(1)
 os.close(wr);result=os.read(rd,100);os.close(rd);_,status=os.waitpid(pid,0)
 assert status==0 and result==b'child-context-bound'and io.ci147_query_context is None
 checks.append(dict(name='actual_fork_child_binding_does_not_mutate_parent',pass_=True))
 source=(STAGE/'SOURCE_CURRENT.py').read_bytes();tree=ast.parse(source)
 fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=='main')
 bindings=[n for n in ast.walk(fn)if isinstance(n,ast.Expr)and isinstance(n.value,ast.Call)and isinstance(n.value.func,ast.Attribute)and n.value.func.attr=='bind_current_query_context']
 assert len(bindings)==1
 ns=dict(AIIO=io,physical_context=original);exec(compile(ast.Module(body=[bindings[0]],type_ignores=[]),'<actual parent production binding statement>','exec'),ns)
 assert io.ci147_query_context is original
 io.bind_current_query_context(original)
 checks.append(dict(name='exact_parent_production_statement_binds_same_complete_object',pass_=True))
 reject('second_distinct_context_even_with_same_endpoint',context())
 class Witness:pass
 witness=Witness();ref=weakref.ref(witness);original['lifetime_witness']=witness
 del witness,original;ns.clear();gc.collect();assert ref()is not None
 checks.append(dict(name='reader_retains_context_until_original_parent_verification',pass_=True))
 releases=[n for n in ast.walk(fn)if isinstance(n,ast.Assign)and isinstance(n.value,ast.Constant)and n.value.value is None and any(isinstance(t,ast.Attribute)and t.attr=='ci147_query_context'for t in n.targets)]
 verifiers=[n for n in ast.walk(fn)if isinstance(n,ast.Call)and isinstance(n.func,ast.Attribute)and n.func.attr=='verify_query_record']
 assert len(releases)==len(verifiers)==1 and bindings[0].lineno<verifiers[0].lineno<releases[0].lineno
 exec(compile(ast.Module(body=[releases[0]],type_ignores=[]),'<actual post-verification release statement>','exec'),dict(AIIO=io));gc.collect();assert ref()is None and io.ci147_query_context is None
 checks.append(dict(name='exact_post_verification_statement_releases_retained_graph',pass_=True))
 before=(ROOT.parent/'original-values/stage/AI_SOURCE_IO.py').read_bytes()
 def cls(raw):
  s=raw.decode();return [ast.get_source_segment(s,n)for n in ast.parse(s).body if isinstance(n,ast.ClassDef)]
 assert cls(raw)==cls(before)
 checks.append(dict(name='all_original_reader_classes_and_query_lineage_predicates_byte_identical',pass_=True))
 main_before=next(n for n in ast.parse((ROOT.parent/'original-values/stage/SOURCE_CURRENT.py').read_bytes()).body if isinstance(n,ast.FunctionDef)and n.name=='main')
 def memory_calls(n):return [ast.dump(x,include_attributes=False)for x in ast.walk(n)if isinstance(x,ast.Call)and isinstance(x.func,ast.Name)and x.func.id=='memory_mark']
 assert memory_calls(fn)==memory_calls(main_before)and len(memory_calls(fn))==6
 checks.append(dict(name='all_six_original_fixed_memory_calls_exactly_unchanged',pass_=True))
 current_main=ast.get_source_segment(source.decode(),fn)
 original_source=(ROOT.parent/'original-values/stage/SOURCE_CURRENT.py').read_text();original_main=ast.get_source_segment(original_source,main_before)
 assert current_main.replace('  AIIO.bind_current_query_context(physical_context)\n','').replace('  AIIO.ci147_query_context=None\n','')==original_main
 checks.append(dict(name='entire_original_main_restored_by_only_two_context_lifetime_statements',pass_=True))
 out=dict(schema='heptatorch.source147.query-context-production-lifetime-tests.v1',status='PASS_PARENT_FORK_BINDING_AND_RELEASE',check_count=len(checks),checks=checks,actual_fork_used=True,reader=pin(raw),source=pin(source),fixture_scope='context lifecycle only; no endpoint or model qualification',SOURCE_executed=False,original32_executed=False)
 (ROOT/'QUERY_CONTEXT_LIFETIME_CHECKS.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(json.dumps(out,sort_keys=True))
if __name__=='__main__':main()
