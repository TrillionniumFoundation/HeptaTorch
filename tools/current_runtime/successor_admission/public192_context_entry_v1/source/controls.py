"""Execute the exact old/new public192 callback and exact unchanged stage function."""
import ast,copy,contextlib,hashlib,io,json,pathlib,sys,time,traceback,types
ROOT=pathlib.Path(__file__).resolve().parents[1]
def save(p,v):
 with p.open('x') as f:json.dump(v,f,indent=2,sort_keys=True);f.write('\n')
def functions(raw,path,globals_):
 tree=ast.parse(raw);main=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='main')
 selected=[copy.deepcopy(n) for n in main.body if isinstance(n,ast.FunctionDef) and n.name in ('stage','public192')]
 assert len(selected)==2
 exec(compile(ast.fix_missing_locations(ast.Module(body=selected,type_ignores=[])),str(path),'exec'),globals_)
 return globals_
class ProbeAbort(BaseException):pass
def main():
 out=ROOT/'controls-v1';out.mkdir(exist_ok=False)
 sources={n:(ROOT/'source'/(n+'.py')).read_bytes() for n in ['before','after']}
 results=[]
 kinds=['success','enter-error','exit-error','finally-error','no-yield','two-yields','base-exception','non-context']
 for version,raw in sources.items():
  for kind in kinds:
   events=[];case=out/(version+'-'+kind);case.mkdir();result={'stages':[],'failures':[]}
   prior_path=sys.path[:];prior_bytecode=sys.dont_write_bytecode;key='_heptatorch_source33_context_probe';sentinel=object();absent=object();previous=sys.modules.get(key,absent)
   @contextlib.contextmanager
   def manager(repository,inputs):
    events.append('enter');sys.path.append('__source33_context_probe__');sys.modules[key]=sentinel;sys.dont_write_bytecode=True
    try:
     if kind=='enter-error':raise ValueError('controlled error before yield')
     if kind=='base-exception':raise ProbeAbort('controlled BaseException before yield')
     if kind=='no-yield':return
     events.append('yield');yield object();events.append('resumed_after_yield')
     if kind=='exit-error':raise ValueError('controlled error after yield')
     if kind=='two-yields':events.append('second_yield');yield object()
    finally:
     sys.path[:]=prior_path;sys.dont_write_bytecode=prior_bytecode
     if previous is absent:sys.modules.pop(key,None)
     else:sys.modules[key]=previous
     events.append('finally')
     if kind=='finally-error':raise RuntimeError('controlled finally error')
   observer=types.SimpleNamespace(frozen_reader=(lambda *_:object()) if kind=='non-context' else manager)
   ns={'ROOT':ROOT,'inputs':object(),'result':result,'output':case,'load':lambda *_:observer,'time':time,'traceback':traceback,'json':json,'hashlib':hashlib,'save':lambda p,v:p.write_text(json.dumps(v,indent=2,sort_keys=True)+'\n')}
   functions(raw,ROOT/'source'/(version+'.py'),ns);buf=io.StringIO()
   with contextlib.redirect_stdout(buf):ns['stage']('public192-complete-reader-source',ns['public192'])
   (case/'stdout.txt').write_text(buf.getvalue());(case/'stderr.txt').write_text('')
   restored=sys.path==prior_path and sys.dont_write_bytecode==prior_bytecode and sys.modules.get(key,absent) is previous
   assert restored,(version,kind)
   row=result['stages'][-1]
   if version=='before':
    assert row['status']=='PASS_SOURCE_ADMISSION_ONLY' and events==[]
    if kind!='non-context':assert row['result_type']=='_GeneratorContextManager'
   elif kind=='success':
    assert row['status']=='PASS_SOURCE_ADMISSION_ONLY'
    assert events==['enter','yield','resumed_after_yield','finally']
    value=json.loads((case/'public192-complete-reader-source.json').read_text())
    assert value==dict(reader_context_entered=True,reader_context_exited=True,native_execution_performed=False)
   else:
    assert row['status']=='FAIL' and result['failures']==['public192-complete-reader-source']
    if kind!='non-context':assert events[0]=='enter' and events[-1]=='finally'
   observation={'version':version,'case':kind,'events':events,'stage':row,'interpreter_state_restored':restored,'legacy_stage_status_is_not_admission':version=='before','actual_native_executed':False}
   save(case/'observation.json',observation);results.append(observation)
 report={'status':'PASS_EXACT_CONTEXT_ENTRY_AND_EXCEPTION_CONTROLS','executed_callbacks':len(results),'cases':len(kinds),'results':results,'original_stage_unchanged':True,'original_numeric_assertions_unchanged':True,'source33_qualified':False,'original35_qualified':False,'native_executed':False,'Torch_executed':False}
 save(out/'report.json',report);print(json.dumps({'status':report['status'],'executed_callbacks':len(results),'old_lazy_false_admissions':8,'new_successes':1,'new_required_rejections':7,'native_executed':False},sort_keys=True))
if __name__=='__main__':main()
