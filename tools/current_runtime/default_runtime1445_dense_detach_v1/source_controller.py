"""Both complete original prepare gates and explicit observer SOURCE controls."""
from pathlib import Path
import contextlib,hashlib,io,json,sys,traceback,types

ROOT=Path(__file__).resolve().parent

def need(value,message):
 if not value:raise ValueError('dense detach SOURCE controller: '+message)

def run(expected):
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
      and not sys.flags.optimize and sys.version_info[:2]==(3,12),'unchanged isolated Python3.12')
 contract_raw=(ROOT/'source-contract.json').read_bytes()
 need(hashlib.sha256(contract_raw).hexdigest()==expected,'whole fixed source contract before loading')
 c=json.loads(contract_raw);pin=c['local_inputs']['support.py'];raw=(ROOT/'support.py').read_bytes()
 need(len(raw)==pin['bytes']and hashlib.sha256(raw).hexdigest()==pin['sha256'],'whole exact support source')
 support=types.ModuleType('dense_detach_source_support');support.__file__=str(ROOT/'support.py')
 exec(compile(raw,support.__file__,'exec',dont_inherit=True,optimize=0),support.__dict__)
 inputs=support.Inputs();need(support.contract(ROOT,expected,inputs)==c,'same complete package after bootstrap')
 need(str(ROOT)==c['package_directory'],'only the exact reviewed package namespace')
 out=Path(c['source_output']);need(not out.exists(),'fresh SOURCE output')
 out.mkdir(parents=True,exist_ok=False)
 blocked=[]
 def no_execution(event,args):
  if event in('subprocess.Popen','os.system','os.fork','os.posix_spawn','os.spawn'):
   blocked.append(event);raise ValueError('SOURCE cannot start any subprocess: '+event)
  if event=='import'and args and isinstance(args[0],str)and args[0].split('.')[0]in('torch','numpy'):
   blocked.append(event+':'+args[0]);raise ValueError('SOURCE cannot import a numerical oracle')
 sys.addaudithook(no_execution)
 try:
  modules={}
  for name in('binding','evidence','selection','dense_detach_owner','dense_detach_case',
              'observer_controls','selection_controls','source_controls','qualify'):
   path=ROOT/(name+'.py');code=support.pinned(inputs,path,c['local_inputs'][name+'.py'])
   modules[name]=support.module(code,path,'dense_source_'+name)
  inverses=modules['binding'].verify(ROOT,c,inputs,support)
  controls=modules['source_controls'].run(ROOT,c,inputs,support,modules)
  support.write(out/'source-controls.json',support.encoded(controls))
  families={}
  for kind in('half','f64'):
   family=c['families'][kind];arguments=list(family['original_argv'][5:])
   arguments[arguments.index('--output')+1]=family['source_output'];arguments.append('--prepare-only')
   captured=io.StringIO()
   try:
    with contextlib.redirect_stdout(captured):
     value=modules['qualify'].run(kind,expected,arguments,prepare_only=True)
   finally:
    support.write(out/(kind+'-original-prepare.stdout'),captured.getvalue().encode())
   need(value['status']=='PASS_SOURCE_PREPARED_ONLY'and value['selected_native_children']==0
        and value['separate_detach_lifecycle_cases']==0 and value['all_inputs_unchanged']is True,
        'whole original '+kind+' SOURCE prepare completed, no child executed')
   families[kind]=dict(original_report=value['original_selected_report'],
    reference_job=value['actual_reference_proof']['reference_job'],
    original_entry_requests=value['original_entry_requests'],native_executed=False)
  need(not blocked and not any(n=='torch'or n.startswith('torch.')for n in sys.modules),
       'no attempted subprocess or numerical oracle import')
  need(inputs.unchanged()is True,'whole new source inputs reread after both original prepare gates')
  support.write(out/'input-inventory.json',support.encoded(inputs.rows))
  outputs={}
  for path in sorted(out.rglob('*')):
   if path.is_file():
    ledger=support.Inputs();b=ledger.bind(path)
    outputs[str(path.relative_to(out))]=dict(bytes=len(b),sha256=support.sha(b),mode=ledger.rows[str(path.absolute())]['mode'])
  report=dict(status='PASS_SOURCE_ONLY',source_contract_sha256=expected,
   candidate_source_sha256=c['source_sha256'],candidate_native_sha256=c['native_sha256'],
   families=['half','f64'],family_preparations=families,source_controls=controls['counts'],
   complete_source_inverses=inverses,outputs=outputs,all_inputs_unchanged=True,
   native_executed=False,Torch_executed=False,compiler_executed=False,
   original_full47_and48_FAIL_preserved=True,full_original_suite_PASS_claimed=False)
  encoded=support.encoded(report);support.write(out/'report.json',encoded)
  sys.stdout.write(encoded.decode());sys.stdout.flush();return 0
 except BaseException as error:
  support.write(out/'failure.json',support.encoded(dict(status='FAIL_SOURCE_ONLY',type=type(error).__name__,
   message=str(error),traceback=traceback.format_exc(),blocked_execution_events=blocked,
   native_executed=False,Torch_executed=False,full_original_suite_PASS_claimed=False)))
  raise
